# locale-chess

Is a funky chess variant, it goes by the name: Locale.

The world is very big and we see what is around us.
The visible board is a 7 X 7 grid around the special piece with the **eye**,
it is marked with a teal blue tile.

Each player has a king, a queen and some rooks, bishops, knights and pawns.
In the beginning of the game the queen posses the **eye**,
so one can see and control the pieces around the queen.
After every move, a different part of the board, or scene is visible.
The dimensions, geometry and initial setup of black and white pieces are identical,
but interestingly, only partially visible to the players.
The player can pass the vision (the **eye**) to any of their pieces
and it counts as a move.
Also, it shifts to the king whenever it is under check,
or when the **eye** piece is captured.

Other than that the only thing different from chess is that
castling is not allowed and the pawns do not get promoted.
My goal is that,
if you play chess this variant should feel like chess on shrooms.

[Play locale, hosted at Arcade Games by Lokesh Mohanty.](https://www.lokeshmohanty.in/games/?page=games&tab=all&q=locale)

## Documentation

- [Rulebook](docs/rules.md)
- [Contribute](docs/contribute.md)
- [Assets](docs/assets.md)

## TODO

1. Shift gameplay from `main.py` to `game.py`
1. Arrow keys to navigate history
1. Solo Puzzling: Tutorial 
