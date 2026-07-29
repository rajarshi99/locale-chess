from app.game.models import directions

def is_pin(coord, state):
    # Placeholder for pin condition
    return False

def is_available(nbr_tile, state):
    if nbr_tile is None:
        return False
    if nbr_tile.piece == "#":
        return True
    if nbr_tile.piece.islower() and state.turn == "white":
        return True
    if nbr_tile.piece.isupper() and state.turn == "black":
        return True
    return False

def king_moves(coord, state):
    coords = [coord]
    for d in directions:
        nbr_coord = (coord[0]+d[0], coord[1]+d[1])
        nbr_tile = state.get_tile(nbr_coord)
        if is_available(nbr_tile, state):
            coords.append(nbr_coord)
    return coords

def queen_moves(coord, state):
    coords = [coord]
    for d in directions:
        nbr_coord = coord
        is_empty = True
        while is_empty:
            nbr_coord = (nbr_coord[0]+d[0], nbr_coord[1]+d[1])
            nbr_tile = state.get_tile(nbr_coord)
            if is_available(nbr_tile, state):
                coords.append(nbr_coord)
            else:
                break
            is_empty = nbr_tile.piece == "#"
    return coords

def rook_moves(coord, state):
    coords = [coord]
    for d in directions[0::2]:
        nbr_coord = coord
        is_empty = True
        while is_empty:
            nbr_coord = (nbr_coord[0]+d[0], nbr_coord[1]+d[1])
            nbr_tile = state.get_tile(nbr_coord)
            if is_available(nbr_tile, state):
                coords.append(nbr_coord)
            else:
                break
            is_empty = nbr_tile.piece == "#"
    return coords

def bishop_moves(coord, state):
    coords = [coord]
    for d in directions[1::2]:
        nbr_coord = coord
        is_empty = True
        while is_empty:
            nbr_coord = (nbr_coord[0]+d[0], nbr_coord[1]+d[1])
            nbr_tile = state.get_tile(nbr_coord)
            if is_available(nbr_tile, state):
                coords.append(nbr_coord)
            else:
                break
            is_empty = nbr_tile.piece == "#"
    return coords

def knight_moves(coord, state):
    coords = [coord]
    for x_val,y_val in zip([2, 1], [1, 2]):
        for x_sign in [1, -1]:
            for y_sign in [1, -1]:
                new_coord = (coord[0] + x_sign*x_val, coord[1] + y_sign*y_val)
                new_tile = state.get_tile(new_coord)
                if is_available(new_tile, state):
                    coords.append(new_coord)
    return coords

def legal_moves(coord, state):
    # Placeholder for legal moves
    tile = state.get_tile(coord)
    if tile is None:
        return []
    if tile.piece == "#":
        return []
    if state.turn == "white" and tile.piece.islower():
        return []
    if state.turn == "black" and tile.piece.isupper():
        return []
    if is_pin(coord, state):
        return []

    if tile.piece.lower() == "k":
        return king_moves(coord, state)
    elif tile.piece.lower() == "q":
        return queen_moves(coord, state)
    elif tile.piece.lower() == "r":
        return rook_moves(coord, state)
    elif tile.piece.lower() == "b":
        return bishop_moves(coord, state)
    elif tile.piece.lower() == "n":
        return knight_moves(coord, state)
    else:
        # Placeholder will add other pieve moves soon
        return king_moves(coord, state)

def checkmate(state):
    # Placeholder for checkmate
    # Checkmate if king is gone! Lol
    king = "K" if state.turn == "white" else "k"
    return len(state.captured) > 0 and state.captured[-1] == king

