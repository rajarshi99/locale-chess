# game/state.py
"""
Locale game state.

Board Representation
--------------------

Each surface patch is an ASCII grid.

Symbols:
    . : no tile
    # : empty tile
    K,Q,R,B,N,P : white pieces
    k,q,r,b,n,p : black pieces
"""

import pickle
import base64

from pydantic import validate_call_decorator

from app.game.maps import Maps

from app.game.models import Tile
from app.game.models import directions

from app.game.rules import raw_moves
from app.game.rules import is_check

import random
from copy import deepcopy

piece_info_dict = {
        "p": "bP",
        "n": "bN",
        "b": "bB",
        "r": "bR",
        "q": "bQ",
        "k": "bK",
        "P": "wP",
        "N": "wN",
        "B": "wB",
        "R": "wR",
        "Q": "wQ",
        "K": "wK",
        "#": "",
        ".": None
        }

class State:
    def __init__(self, map_dict):
        self.game_over = False
        self.color_list = ["black", "white"]
        self.turn = self.color_list[1]
        self.moves = []
        self.captured = []
        self.last_capture_tile_id = None

        self.moved_pawn_tile_ids = set()
        self.en_pass_route = None

        patches = map_dict["patches"]
        inter_patch_edge_list = map_dict.get("inter_patch_edge_list", None)

        if len(patches) == 1 and inter_patch_edge_list is None:
            self.tiles = self.get_tile_graph_from_patch(patches[0])
        else:
            print("Makeshift geometry loaded")
            self.tiles = self.get_tile_graph_from_patch(patches[0])

        self.eye_ids = {}
        for tile_id, tile in enumerate(self.tiles):
            if tile.piece == "q":
                self.eye_ids["black"] = tile_id
            elif tile.piece == "Q":
                self.eye_ids["white"] = tile_id

        self.update_scene()

    def get_tile_graph_from_patch(self, patch):
        tiles = []

        coord2tile_id = {}
        for i,row in enumerate(patch):
            for j,col in enumerate(row):
                if col == ".":
                    continue
                coord2tile_id[(i,j)] = len(tiles)
                tile = Tile(col, self.color_list[(i+j)%2], [-1]*8, i, j)
                tiles.append(tile)

        for (i,j), title_id in coord2tile_id.items():
            for d,(dr,dc) in enumerate(directions):
                nbr_coords = (i+dr,j+dc)
                if nbr_coords in coord2tile_id:
                    tiles[title_id].neigh[d] = coord2tile_id[nbr_coords]

        return tiles

    def update_scene(self):
        nhops = 4
        eye_tile_id = self.eye_ids[self.turn]
        self.eye_tile = self.tiles[eye_tile_id]

        self.scene = {}
        def add2list(coord, tile_id, n):
            if n < 1:
                print("Num items", len(list(self.scene.items())))
                return

            if self.turn == "black":
                self.scene[(2*nhops-coord[0]-2, 2*nhops-coord[1]-2)] = tile_id
            else:
                self.scene[coord] = tile_id

            for d,(dr,dc) in enumerate(directions):
                tile_nbr_id = self.tiles[tile_id].neigh[d]
                if tile_nbr_id > -1:
                    coord_nbr = (coord[0]+dr,coord[1]+dc)
                    add2list(coord_nbr, tile_nbr_id, n-1)

        add2list((nhops-1,nhops-1), eye_tile_id, nhops)

    def get_scene(self):
        return {
                "turn": self.turn,
                "center_square": self.eye_tile.color,
                "pieces": [
                    { "type": piece_info_dict[self.tiles[t_id].piece], "row": r, "col": c }
                    for (r,c), t_id in self.scene.items()
                    ],
                "highlighted": [
                    {"row":r, "col":c} for (r,c) in self.moves
                    ],
                "game_over": self.game_over
                }

    def get_tile(self, coord):
        if coord in self.scene:
            return self.tiles[self.scene[coord]]
        return None

    def move_eye2king(self, king_color):
        opp_king = "K" if king_color == "white" else "k"
        for tile_id, tile in enumerate(self.tiles):
            if tile.piece == opp_king:
                self.eye_ids[king_color] = tile_id
                break

    def move(self, coord2, validate=True):
        if coord2 not in self.moves:
            self.moves = [coord2]
            candidate_moves = raw_moves(coord2, self)
            for coord3 in candidate_moves[1:]:
                state = deepcopy(self)
                state.moves = candidate_moves
                state.move(coord3, validate=False)
                if not is_check(state, self.turn):
                    self.moves.append(coord3)
            return

        coord1 = self.moves[0]
        if coord1 == coord2:
            self.moves = []
            return

        tile1_id = self.scene[coord1]
        tile2_id = self.scene[coord2]

        # Move the eye with the piece
        if self.eye_ids[self.turn] == tile1_id:
            self.eye_ids[self.turn] = tile2_id

        tile1 = self.tiles[tile1_id]
        tile2 = self.tiles[tile2_id]

        opp_color = self.color_list[0] if self.turn == self.color_list[1] \
                else self.color_list[1]
        if tile2.piece != "#":
            pieces = "kqrbnp"
            if self.turn == "white":
                pieces = pieces.upper()
            if tile1.piece in pieces and tile2.piece in pieces:
                # Handle eye move
                self.eye_ids[self.turn] = tile2_id
                self.moves = []
                self.turn = opp_color
                self.update_scene()
                return

            # Handle captured piece
            self.captured.append(tile2.piece)
            self.last_capture_tile_id = tile2_id

            # Move eye to King in case of eye capture
            if self.eye_ids[opp_color] == tile2_id:
                self.move_eye2king(opp_color)

            tile2.piece = "#"

        prev_en_pass_route = self.en_pass_route
        self.en_pass_route = None
        if prev_en_pass_route is not None:
            if tile1.piece.lower() == "p" and tile2_id == prev_en_pass_route[0]:
                # En-pass capture condition
                self.captured.append(tile2.piece)
                self.last_capture_tile_id = tile2_id
                self.tiles[prev_en_pass_route[1]].piece = "#"

        if tile1.piece.lower() == "p":
            # Handle pawn state
            self.moved_pawn_tile_ids.discard(tile1_id)
            self.moved_pawn_tile_ids.add(tile2_id)
            if tile2_id not in tile1.neigh:
                # Two step pawn move
                up_dir = 2 if self.turn == "white" else 6
                self.en_pass_route = (tile1.neigh[up_dir], tile2_id)

        tile1.piece, tile2.piece = tile2.piece, tile1.piece

        self.update_scene()
        pot_checkmate = False
        if is_check(self, opp_color):
            self.move_eye2king(opp_color)
            pot_checkmate = True

        self.moves = []
        self.turn = opp_color
        self.update_scene()

        if validate:
            pot_stalemate = True
            for coord2 in self.scene:
                self.moves = [coord2]
                candidate_moves = raw_moves(coord2, self)
                for coord3 in candidate_moves[1:]:
                    state = deepcopy(self)
                    state.moves = candidate_moves
                    state.move(coord3, validate=False)
                    if not is_check(state, self.turn):
                        pot_stalemate = False
                        break
            self.moves = []

            if pot_checkmate and pot_stalemate:
                if self.turn == "white":
                    self.game_over = "Black wins by checkmate"
                else:
                    self.game_over = "White wins by checkmate"
            elif pot_stalemate:
                self.game_over = "Game draws by stalemate"

def get_initial_game_state():
    mp = Maps()
    map_name = random.choice(mp.get_map_names())
    return State(mp.get_map_dict(map_name))

def serialize_state(obj):
    raw_bytes = pickle.dumps(obj)
    return base64.b64encode(raw_bytes).decode("utf-8")

def deserialize_state(encoded_str):
    raw_bytes = base64.b64decode(encoded_str.encode("utf-8"))
    return pickle.loads(raw_bytes)
