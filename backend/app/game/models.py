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

class TileGraph:
    """
    Tile graph of a patch
    """

    def __init__(self, patch, id_bias=0) -> None:
        self.count = 0

        self.rows = len(patch)
        self.cols = len(patch[0])

        color_list = ["black", "white"]

        self.coord2tile_id = {}
        self.tile_id2tile = {}

        for i,row in enumerate(patch):
            for j,col in enumerate(row):
                if col == ".":
                    continue
                global_id = self.count + id_bias
                self.coord2tile_id[(i,j)] = global_id
                tile = Tile(col, color_list[(i+j)%2], [-1]*8, i, j)
                self.tile_id2tile[global_id] = tile
                self.count += 1

        for (i,j), tile_id in self.coord2tile_id.items():
            tile = self.tile_id2tile[tile_id]
            for d,(dr,dc) in enumerate(directions):
                nbr_coords = (i+dr,j+dc)
                if nbr_coords in self.coord2tile_id:
                    tile.neigh[d] = self.coord2tile_id[nbr_coords]

    def joining_edges(self, tg):
        edge_list = []

        if self.rows < tg.rows:
            offset = (tg.rows - self.rows) // 2
            for r1 in range(self.rows):
                for dr in [-1,0,+1]:
                    r2 = r1+offset+dr

                    coord1 = (r1,self.cols-1)
                    coord2 = (r2,0)
                    if coord1 in self.coord2tile_id and coord2 in tg.coord2tile_id:
                        t1_id = self.coord2tile_id[coord1]
                        t2_id = tg.coord2tile_id[coord2]

                        e_id = directions.index((dr,1))
                        edge_list.append((t1_id, t2_id, e_id))
                        e_id = (e_id + 4) % 8
                        edge_list.append((t2_id, t1_id, e_id))

        else:
            offset = (self.rows - tg.rows) // 2
            for r2 in range(tg.rows):
                for dr in [-1,0,+1]:
                    r1 = r2+offset+dr

                    coord1 = (r1,self.cols-1)
                    coord2 = (r2,0)
                    if coord1 in self.coord2tile_id and coord2 in tg.coord2tile_id:
                        t1_id = self.coord2tile_id[coord1]
                        t2_id = tg.coord2tile_id[coord2]

                        e_id = directions.index((-dr,1))
                        edge_list.append((t1_id, t2_id, e_id))
                        e_id = (e_id + 4) % 8
                        edge_list.append((t2_id, t1_id, e_id))

        return edge_list

