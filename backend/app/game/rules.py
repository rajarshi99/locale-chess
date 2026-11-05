from app.game.models import directions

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

def pawn_moves(coord, state):
    coords = [coord]
    tile_id = state.scene[coord]
    tile = state.get_tile(tile_id)

    capture_coords = [(coord[0] - 1, coord[1] + 1), (coord[0] - 1, coord[1] - 1)]
    if state.turn == "white":
        opp_pieces = "kqrbnp"
    else:
        opp_pieces = "KQRBNP"

    for capture_coord in capture_coords:
        nbr_tile = state.get_tile(capture_coord)
        if nbr_tile is None:
            continue
        if nbr_tile.piece in opp_pieces:
            coords.append(capture_coord)
        elif state.en_pass_route is not None and state.en_pass_route[0] == state.scene[capture_coord]:
            coords.append(capture_coord)

    num_forward = 1 if tile_id in state.moved_pawn_tile_ids else 2
    nbr_coord = coord
    for _ in range(num_forward):
        nbr_coord = (nbr_coord[0]-1, nbr_coord[1])
        nbr_tile = state.get_tile(nbr_coord)
        if nbr_tile is not None and nbr_tile.piece == "#":
            coords.append(nbr_coord)
        else:
            break

    return coords

def raw_moves(coord, state):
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

    eye_moves = []
    if coord == (state.nhops-1,state.nhops-1): # Eye
        my_pieces = "kqrbnp"
        if state.turn == "white":
            my_pieces = my_pieces.upper()
        for coord2 in state.scene:
            if coord == coord2:
                continue # eye cant move to self
            tile2 = state.get_tile(coord2)
            if tile2.piece in my_pieces:
                eye_moves.append(coord2)

    if tile.piece.lower() == "k":
        return king_moves(coord, state) + eye_moves
    elif tile.piece.lower() == "q":
        return queen_moves(coord, state) + eye_moves
    elif tile.piece.lower() == "r":
        return rook_moves(coord, state) + eye_moves
    elif tile.piece.lower() == "b":
        return bishop_moves(coord, state) + eye_moves
    elif tile.piece.lower() == "n":
        return knight_moves(coord, state) + eye_moves
    elif tile.piece.lower() == "p":
        return pawn_moves(coord, state) + eye_moves
    return []

def is_check(state, king_color):
    king = "K"
    checkers = "kqrbnp"
    if king_color == "black":
        checkers = checkers.upper()
        king = king.lower()

    king_coord = None
    for coord in state.scene:
        if state.get_tile(coord).piece == king:
            king_coord = coord
            break
    if king_coord is None:
        return False

    # Pawn checks
    for col_dir in [-1,1]:
        coord = (king_coord[0] + 1, king_coord[1] + col_dir)
        tile = state.get_tile(coord)
        if tile is not None and tile.piece == checkers[-1]:
            return True

    # Other checks
    for coord in state.scene:
        pot_checker = state.get_tile(coord).piece
        if pot_checker in checkers[:-1] and king_coord in raw_moves(coord, state):
            return True

    return False
