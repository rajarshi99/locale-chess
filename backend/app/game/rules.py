from app.game.models import directions

def legal_moves(coord, state):
    # Placeholder for legal moves
    scene = state.scene
    if coord not in scene:
        return []

    tile = state.tiles[scene[coord]]
    if tile.piece == "#":
        return []
    if state.turn == "white" and tile.piece.islower():
        return []
    if state.turn == "black" and tile.piece.isupper():
        return []

    coords = [coord]
    for d in directions:
        nbr_coord = (coord[0]+d[0], coord[1]+d[1])
        if nbr_coord in scene:
            coords.append(nbr_coord)
    
    return coords

def checkmate(state):
    # Placeholder for checkmate
    # Checkmate if king is gone! Lol
    king = "K" if state.turn == "white" else "k"
    return len(state.captured) > 0 and state.captured[-1] == king

