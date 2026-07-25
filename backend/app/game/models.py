from dataclasses import dataclass

directions = [ (0,1), (-1,1), (-1,0), (-1,-1), (0,-1), (1,-1), (1,0), (1,1)]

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

