from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.game.state import get_initial_game_state

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/state")
def get_state():
    return get_initial_game_state()
