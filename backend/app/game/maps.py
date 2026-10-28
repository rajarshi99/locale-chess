from app.game.models import TileGraph

classic = [
        "rnbqkbnr",
        "pppppppp",
        "########",
        "########",
        "########",
        "########",
        "PPPPPPPP",
        "RNBQKBNR",
        ]

delta = [
        "#.",
        "##",
        "##",
        "#.",
        ]

cave = [
        "#..",
        "##N",
        "##n",
        "#..",
        ]

def joining_edges(tg1, tg2):
    return tg1.joining_edges(tg2)

class Maps:
    def __init__(self):
        self.patches = {
                "classic": classic,
                "delta": delta,
                "cave": cave,
                }

        self.operations = {
                "J": joining_edges,
                # "FJ": flip_join,
                }

        self.recipes = []
        for left in ["R cave J", "R delta J", ""]:
            for right in ["J cave ", "J delta ", ""]:
                for wrap in ["J", ""]:
                    self.recipes.append(left + " classic " + right + wrap)

    def get_tile_graph(self, recipe):
        total_tiles = 0
        tiles = []
        tile_graph_list = []
        operation_sequence = []

        reverse_flag = False
        for comp in recipe.split():
            if comp in self.patches:
                patch = self.patches[comp]
                if reverse_flag:
                    # Mirror image (left-right)
                    patch = [t[::-1] for t in patch]
                    reverse_flag = False
                tile_graph = TileGraph(patch, id_bias=total_tiles)
                for i in range(tile_graph.count):
                    tiles.append(tile_graph.tile_id2tile[i+total_tiles])
                total_tiles += tile_graph.count
                tile_graph_list.append(tile_graph)
            elif comp == "R":
                reverse_flag = True
            elif comp in self.operations:
                operation_sequence.append(self.operations[comp])

        for i,operation in enumerate(operation_sequence):
            tg1 = tile_graph_list[i]
            tg2 = tile_graph_list[(i+1)%len(tile_graph_list)]
            for (t1_id, t2_id, e_id) in operation(tg1, tg2):
                tiles[t1_id].neigh[e_id] = t2_id

        return tiles
