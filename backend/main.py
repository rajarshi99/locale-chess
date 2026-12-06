import os
import secrets
import uuid

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from typing import Optional
from pydantic import BaseModel
from supabase import create_client, Client

from app.game.state import get_initial_game_state, State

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
    token: Optional[str] = None

class JoinRequest(BaseModel):
    game_id: str
    token: Optional[str] = None

class NewGameRequest(BaseModel):
    # Solo puzzling: the creator plays both colours.
    solo: bool = False

games = {}

def fetch_game_state(game_id):
    if use_supabase:
        res = supabase.table("games").select("state").eq("id", game_id).execute()
        if res.data and len(res.data) > 0:
            state_dict = res.data[0]["state"]
            return State(state_dict)
        else:
            return None
    return games.get(game_id, None)

def save_game_state(game_id, state):
    if use_supabase:
        supabase.table("games").upsert(
                {"id": game_id, "state": state.get_as_dict()}
                ).execute()
    else:
        games[game_id] = state
        
@app.get("/state")
def get_state(game_id: Optional[str] = None):
    if game_id:
        state = fetch_game_state(game_id)
        if state:
            return state.get_scene()
    state = get_initial_game_state()
    return state.get_scene()

def colors_of(state, token):
    return [color for color, seat in state.seats.items() if token and seat == token]

@app.post("/new-game")
def new_game(req: Optional[NewGameRequest] = None):
    game_id = str(uuid.uuid4())
    state = get_initial_game_state()
    # The creator holds white; black is claimed by the next device to join.
    token = secrets.token_urlsafe(16)
    state.seats = {"white": token, "black": token if req and req.solo else None}
    save_game_state(game_id, state)
    return {
            "game_id": game_id,
            "scene": state.get_scene(),
            "token": token,
            "colors": colors_of(state, token),
    }

@app.post("/join")
def join(req: JoinRequest):
    state = fetch_game_state(req.game_id)
    if state is None:
        raise HTTPException(status_code=404, detail="No such game")

    colors = colors_of(state, req.token)
    if colors:
        return {"token": req.token, "colors": colors}

    for color in ("white", "black"):
        if state.seats.get(color) is None:
            token = secrets.token_urlsafe(16)
            state.seats[color] = token
            save_game_state(req.game_id, state)
            return {"token": token, "colors": [color]}

    # Both seats are taken: watch.
    return {"token": None, "colors": []}

@app.post("/click")
def click(req: ClickRequest):
    coord = (req.row, req.col)
    state = fetch_game_state(req.game_id)
    if state is None:
        print("Stuck?")
        return {}

    seat = state.seats.get(state.turn)
    if seat is not None and seat != req.token:
        raise HTTPException(status_code=403, detail=f"It is {state.turn}'s move")

    state.move(coord)
    scene = state.get_scene()
    save_game_state(req.game_id, state)
    return scene

