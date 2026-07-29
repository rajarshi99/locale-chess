from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.game.rules import checkmate
from app.game.state import get_initial_game_state

state = None

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class ClickRequest(BaseModel):
    row: int
    col: int

@app.get("/state")
def get_state():
    global state
    state = get_initial_game_state()
    return state.get_scene()

@app.post("/click")
def click(req: ClickRequest):
    global state
    coord = (req.row, req.col)
    if state is None:
        state = get_initial_game_state()

    state.move(coord)
    scene = state.get_scene()
    scene["highlighted"] = [
            {"row":r, "col":c} for (r,c) in state.moves
            ]
    if checkmate(state):
        for piece in scene["pieces"]:
            piece["type"] = state.turn[0]

    return scene
