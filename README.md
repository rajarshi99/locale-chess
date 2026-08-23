# locale-chess

Is a funky chess variant, it goes by the name: Locale.

The world is very big and we see what is around us.
The visible board is a 5 X 5 grid around the special piece with the **eye**.

Each player has a king, a queen and some rooks, bishops, knights and pawns.
In the beginning of the game the queen posses the **eye**,
so one can see and control the pieces around the queen.
The dimensions, geometry and initial setup of black and white pieces
are identical, but interestingly, only partially visible to the players.
The **eye** shifts to the king whenever it is under check,
or when the **eye** piece is captured.
Also, when the king has the eye and is not under check,
the **eye** may be passed to any other piece on the visible board.
This voluntary movement of the **eye**
from the king to another piece
is counted as a move or turn.

Other than that the only thing different from chess is that castling is not allowed.
The goal is that,
if you play chess this variant should feel like chess on shrooms.

## Documentation

- [Rulebook](docs/rules.md)
- [Contribute](docs/contribute.md)

## TODO

1. Shift gameplay from `main.py` to `game.py`
1. Arrow keys to navigate history
1. Solo Puzzling: Tutorial 
1. Publish first version
