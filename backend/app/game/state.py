# game/state.py

INITIAL_PIECES = [
    {"type": "K", "row": 0, "col": 2},
    {"type": "k", "row": 4, "col": 2},
    # Add other initial variant pieces here
]

def get_initial_game_state():
    return {
        "turn": "white",
        "center_square": "black",
        "pieces": INITIAL_PIECES
    }
