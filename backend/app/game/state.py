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

import random

directions = [ (0,1), (-1,1), (-1,0), (-1,-1), (0,-1), (1,-1), (1,0), (1,1)]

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

        patches = map_dict["patches"]
        inter_patch_edge_list = map_dict.get("inter_patch_edge_list", None)

        if len(patches) == 1 and inter_patch_edge_list is None:
            self.tiles = self.get_tile_graph_from_patch(patches[0])
        else:
            print("Makeshift geometry loaded")
            self.tiles = self.get_tile_graph_from_patch(patches[0])

        self.eye = {}
        for tile in self.tiles:
            if tile.piece == "q":
                self.eye["black"] = tile
            elif tile.piece == "Q":
                self.eye["white"] = tile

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
        eye = self.eye[self.turn]

        self.scene = {(2,2): self.eye}
        for d,(dr,dc) in enumerate(directions):
            tile_id = eye.neigh[d]
            if tile_id > -1:
                tile = self.tiles[tile_id]
                coord = (2+dr,2+dc)
                self.scene[coord] = tile
                for d,(dr,dc) in enumerate(directions):
                    tile_id2 = tile.neigh[d]
                    if tile_id2 > -1:
                        tile2 = self.tiles[tile_id2]
                        self.scene[(coord[0]+dr,coord[1]+dc)] = tile2

        return self.scene

    def get_scene(self, scene=None):
        if scene is None:
            scene = self.update_scene()

        return {
                "turn": self.turn,
                "center_square": self.eye[self.turn].color,
                "pieces": [{
                    "type": piece_info_dict[t.piece], "row": r, "col": c
                    } for (r,c), t in scene.items()]
                }

def get_initial_game_state():
    mp = Maps()
    map_name = random.choice(mp.get_map_names())
    return State(mp.get_map_dict(map_name))
