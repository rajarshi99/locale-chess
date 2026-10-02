import os

from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

from app.game.state import get_initial_game_state

state = None

# --- Static Frontend Serving ---
frontend_dist = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "frontend", "dist")
)

if os.path.exists(frontend_dist):
    assets_dir = os.path.join(frontend_dist, "assets")
    if os.path.exists(assets_dir):
        app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

    @app.get("/{catchall:path}")
    async def serve_react_app(catchall: str):
        file_path = os.path.join(frontend_dist, catchall)
        if os.path.isfile(file_path):
            return FileResponse(file_path)
        return FileResponse(os.path.join(frontend_dist, "index.html"))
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
    scene["game_over"] = state.game_over

    return scene
