import os
import uuid

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from typing import Optional
from pydantic import BaseModel
from supabase import create_client, Client

from app.game.state import get_initial_game_state, serialize_state, deserialize_state

app = FastAPI()

# Initialize Supabase Client using env vars injected by Vercel Integration
SUPABASE_URL = os.environ.get("SUPABASE_URL") or os.environ.get("NEXT_PUBLIC_SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_SERVICE_ROLE_KEY")

use_supabase = False
supabase: Client | None = None

if SUPABASE_URL and SUPABASE_KEY:
    try:
        supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
        use_supabase = True
    except:
        use_supabase = False
        print("Failed to load supabase")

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

games = {}

def fetch_game_state(game_id):
    state = games.get(game_id, None)
    if state is None and use_supabase:
        res = supabase.table("games").select("state").eq("id", game_id).execute()
        print(len(res.data))
        if res.data and len(res.data) > 0:
            state = deserialize_state(res.data[0]["state"])
            games[game_id] = state
    return state

def save_game_state(game_id, state):
    games[game_id] = state
    if use_supabase:
        supabase.table("games").upsert(
                {"id": game_id, "state": serialize_state(state)}
                ).execute()
        
@app.get("/state")
def get_state(game_id: Optional[str] = None):
    if game_id:
        state = fetch_game_state(game_id)
        if state:
            return state.get_scene()
    state = get_initial_game_state()
    return state.get_scene()

@app.post("/new-game")
def new_game():
    game_id = str(uuid.uuid4())
    state = get_initial_game_state()
    save_game_state(game_id, state)
    return {
            "game_id": game_id,
            "scene": state.get_scene(),
    }

@app.post("/click")
def click(req: ClickRequest):
    coord = (req.row, req.col)
    state = fetch_game_state(req.game_id)
    if state is None:
        print("Stuck?")
        return {}

    state.move(coord)
    scene = state.get_scene()
    save_game_state(req.game_id, state)
    return scene

