import uuid

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from typing import Optional
from pydantic import BaseModel

from app.game.state import get_initial_game_state

games = {}

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "https://locale-chess.vercel.app",  # Your main Vercel domain
    ],
    # allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ClickRequest(BaseModel):
    game_id: str
    row: int
    col: int

@app.get("/state")
def get_state(game_id: Optional[str] = None):
    if game_id:
        state = games.get(game_id, None)
        if state:
            scene = state.get_scene()
            scene["highlighted"] = [
                    {"row":r, "col":c} for (r,c) in state.moves
                    ]
            scene["game_over"] = state.game_over
            return scene
    state = get_initial_game_state()
    return state.get_scene()

@app.post("/new-game")
def new_game():
    game_id = str(uuid.uuid4())
    state = get_initial_game_state()
    games[game_id] = state
    return {
            "game_id": game_id,
            "scene": state.get_scene(),
    }

@app.post("/click")
def click(req: ClickRequest):
    state = games.get(req.game_id, None)
    if state is None:
        raise HTTPException(status_code=404, detail="Game session not found")
    coord = (req.row, req.col)

    state.move(coord)
    scene = state.get_scene()
    scene["highlighted"] = [
            {"row":r, "col":c} for (r,c) in state.moves
            ]
    scene["game_over"] = state.game_over

    return scene
