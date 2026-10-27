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
	highlighted: Highlighted[];
	centerSquare: string;
	onSquareClick: (row: number, col: number) => void;
};

export default function Board(
	{ pieces, highlighted, centerSquare, onSquareClick }: BoardProps
	) {
  const rows = 7;
  const cols = 7;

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
				const isHighlighted = highlighted.some(
					(h) => h.row === row && h.col === col
				);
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
							// boxShadow: isHighlighted ? "0 0 2px 4px red inset" : "none",
							outline: isHighlighted ? "4px solid red" : "none",
							outlineOffset: "-6px",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              backgroundColor: (row === 3 && col === 3)
								? "#147fb4"
								: hasTile
									? (tileColor === "white" ? "#f0d9b5" : "#b58863")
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
