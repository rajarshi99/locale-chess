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
        display: "grid",
        gridTemplateColumns: `repeat(${cols}, 80px)`,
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
              width: "80px",
              height: "80px",
              // border: "1px solid black", // Looks better without borders
							boxShadow: isHighlighted ? "0 0 0 4px red inset" : "none",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              backgroundColor: hasTile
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
