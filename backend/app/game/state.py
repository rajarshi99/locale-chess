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

import random
from dataclasses import dataclass

patch_1 = [
        "...#rbr#...",
        "##pn#k#np##",
        "#p#ppqpp#p#",
        "p##..p..##p",
        "P##..P..##P",
        "#P#PPQPP#P#",
        "##PN#K#NP##",
        "...#RBR#...",
        "...##B##...",
        ]

patch_2 = [
        "...##b##...",
        "...#rbr#...",
        "p##n#k#n##p",
        "###ppqpp###",
        "ppp..p..ppp",
        "PPP..P..PPP",
        "###PPQPP###",
        "P##N#K#N##P",
        "...#RBR#...",
        "...##B##...",
        ]

patches = [
        patch_1,
        patch_2,
        ]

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

@dataclass
class Tile:
    """
    Single board tile.

    piece:
        Piece occupying this tile.
        '#': empty tile
        Any chess letter otherwise.

    color:
        "white" or "black"

    neigh:
        List of neighbor tile ids.
        neigh[d] gives the tile id in direction d.
        -1 means no neighbor exists.
    """
    piece: str
    color: str
    neigh: list[int]
    # Only for inter_patch
    row_id: int
    col_id: int

class State:
    def __init__(self, patches, desc="grid", inter_patch=None):
        self.color_list = ["black", "white"]
        self.turn = self.color_list[1]

        if len(patches) == 1 and desc == "grid" and inter_patch is None:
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

    def get_scene(self):
        turn = self.turn
        eye = self.eye[turn]

        self.scene = {(2,2): eye}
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

        return {
                "turn": turn,
                "center_square": eye.color,
                "pieces": [{
                    "type": piece_info_dict[t.piece], "row": r, "col": c
                    } for (r,c), t in self.scene.items()]
                }


def get_initial_game_state():
    patch = random.choice(patches)
    state = State([patch])
    return state.get_scene()
