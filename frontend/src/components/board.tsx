// src/components/board.tsx

type Piece = {
  type: string;
  row: number;
  col: number;
};

type BoardProps = {
  pieces: Piece[];
};

export default function Board({ pieces }: BoardProps) {
  const rows = 5;
  const cols = 5;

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

        return (
          <div
            key={`${row}-${col}`}
            style={{
              width: "80px",
              height: "80px",
              border: "1px solid black",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              backgroundColor: hasTile
								? ((row + col) % 2 === 0 ? "#f0d9b5" : "#b58863")
								: "transparent",
              fontSize: "32px",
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
