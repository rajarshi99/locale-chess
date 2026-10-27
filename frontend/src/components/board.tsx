// src/components/board.tsx

type Piece = {
  type: string;
  row: number;
  col: number;
};

type Highlighted = {
	row: number;
	col: number;
};

type BoardProps = {
  pieces: Piece[];
	eye_moves: Highlighted[];
	normal_moves: Highlighted[];
	centerSquare: string;
	onSquareClick: (row: number, col: number) => void;
};

export default function Board(
	{ pieces, eye_moves, normal_moves, centerSquare, onSquareClick }: BoardProps
	) {
  const rows = 7;
  const cols = 7;

	const eye_color = "#147fb4";
	const white_color = "#f0d9b5";
	const black_color = "#b58863";

  return (
    <div
      style={{
				width: "min(95vw, 560px)",
        display: "grid",
        gridTemplateColumns: `repeat(${cols}, 1fr)`,
        gap: 0,
      }}
    >
      {Array.from({ length: rows * cols }, (_, idx) => {
        const row = Math.floor(idx / cols);
        const col = idx % cols;

        const piece = pieces.find(
          (p) => p.row === row && p.col === col,
        );
				const hasTile = piece !== undefined;
				const isEyeMove = eye_moves.some(
					(h) => h.row === row && h.col === col
				);
				const isNormalMove = normal_moves.some(
					(h) => h.row === row && h.col === col
				);
				const outlineColor = isEyeMove ? eye_color : isNormalMove ? "red" : undefined;
				const parity = (row + col) % 2;
				const tileColor = centerSquare === "black" ?
					(parity === 0 ? "black" : "white") : (parity === 0 ? "white" : "black");

        return (
          <div
            key={`${row}-${col}`}
						onClick={() => onSquareClick(row, col)}
            style={{
              width: "100%",
              aspectRatio: "1",
							outline: outlineColor ? `4px solid ${outlineColor}` : "none",
							outlineOffset: "-6px",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              backgroundColor: (row === 3 && col === 3)
								? eye_color
								: hasTile
									? (tileColor === "white" ? white_color : black_color)
									: "transparent",
              fontSize: "32px",
							cursor: "pointer",
            }}
          >
            {
							piece?.type && (
								<img
								src={`/piece/spatial/${piece.type}.svg`}
								alt={piece.type}
								style={{
									width: "70%",
									height: "70%"
								}}
								/>
							)
						}
          </div>
        );
      })}
    </div>
  );
}
