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

from app.game.maps import Maps

from app.game.models import Tile
from app.game.models import directions

from app.game.rules import legal_moves

import random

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
        self.color_list = ["black", "white"]
        self.turn = self.color_list[1]
        self.moves = []
        self.captured = []
        self.last_capture_tile_id = None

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

    def add_coord_tileid(self, coord, tileid):
        if self.turn == "black":
            coord = (4 - coord[0], 4 - coord[1])
        self.scene[coord] = tileid 

    def update_scene(self):
        eye_tile_id = self.eye_ids[self.turn]
        self.eye_tile = self.tiles[eye_tile_id]

        self.scene = {(2,2): eye_tile_id}
        for d,(dr,dc) in enumerate(directions):
            tile_id = self.eye_tile.neigh[d]
            if tile_id > -1:
                tile = self.tiles[tile_id]
                coord = (2+dr,2+dc)
                self.add_coord_tileid(coord, tile_id)
                for d,(dr,dc) in enumerate(directions):
                    tile_id2 = tile.neigh[d]
                    if tile_id2 > -1:
                        self.add_coord_tileid((coord[0]+dr,coord[1]+dc), tile_id2)

    def get_scene(self):
        return {
                "turn": self.turn,
                "center_square": self.eye_tile.color,
                "pieces": [
                        { "type": piece_info_dict[self.tiles[t_id].piece], "row": r, "col": c }
                        for (r,c), t_id in self.scene.items()
                    ]
                }

    def get_tile(self, coord):
        if coord in self.scene:
            return self.tiles[self.scene[coord]]
        return None

    def move(self, coord2):
        if len(self.moves) == 0:
            self.moves = legal_moves(coord2, self)
            return

        coord1 = self.moves[0]
        if coord1 == coord2:
            self.moves = []
            return

        if coord2 not in self.moves:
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
        captive = tile2.piece
        if captive != "#":
            # Handle captured piece
            self.captured.append(tile2.piece)
            self.last_capture_tile_id = tile2_id

            # Move eye to King in case of eye capture
            if self.eye_ids[opp_color] == tile2_id:
                opp_king = "K" if opp_color is "white" \
                        else "k"
                for tile_id, tile in enumerate(self.tiles):
                    if tile.piece == opp_king:
                        self.eye_ids[opp_color] = tile_id
                        break

        tile2.piece = tile1.piece
        tile1.piece = "#"

        self.moves = []
        self.turn = opp_color
        self.update_scene()

def get_initial_game_state():
    mp = Maps()
    map_name = random.choice(mp.get_map_names())
    return State(mp.get_map_dict(map_name))
