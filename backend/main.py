from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.game.state import get_initial_game_state

state = get_initial_game_state()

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
    return state.get_scene()

@app.post("/click")
def click(req: ClickRequest):
    print(req.row, req.col)

    scene = state.update_scene()
    get_scene = state.get_scene(scene)
    if (req.row, req.col) in scene:
        get_scene["highlighted"] = [
                {"row":req.row, "col":req.col},
                ]

    return get_scene
