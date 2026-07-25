patch_1 = [
        "...##b##...",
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

class Maps:
    def __init__(self):
        self.maps = {
                "rec1": [patch_1],
                "rec2": [patch_2],
                }

    def get_map_names(self):
        return list(self.maps.keys())
    
    def get_map_dict(self, map_name):
        return {
                "patches": self.maps[map_name],
                # "inter_patch_edge_list": None # For more complicated maps
                }
