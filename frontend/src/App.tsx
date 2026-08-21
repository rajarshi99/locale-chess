import Board from "./components/board"
import { useEffect, useState } from 'react'


function App() {
  const [state, setState] = useState<any>(null);
	const [mode, setMode] = useState<string | null>(null);

	async function handleSquareClick(
		row: number,
		col: number,
	) {
		const response = await fetch(
			"http://localhost:8000/click",
			{
				method: "POST",
				headers: {
					"Content-Type": "application/json",
				},
				body: JSON.stringify({ row, col }),
			}
		);

		const scene = await response.json();

		setState(scene);
	}

	function loadInitialState() {
		fetch("http://localhost:8000/state")
		.then((response) => response.json())
		.then(setState)
		.catch(console.error)
	}

	useEffect(() => {
		loadInitialState();
	}, []);

	if (!state) {
		return <div>Loading ...</div>;
	}

	return (
		<div
			style={{
				minHeight: "100vh",
				display: "flex",
				flexDirection: "column",
				justifyContent: "center",
				alignItems: "center",
			}}
		>

		 <h1> Locale </h1>

		<div
		style={{
			position: "relative",
			width: "400px",
			height: "400px",
		}}
		>

		<Board
		pieces={state.pieces}
		highlighted={state.highlighted ?? []}
		centerSquare={state.center_square}
		onSquareClick={handleSquareClick}
		/>

		{mode === null && (
			<div
			style={{
				position: "absolute",
				inset: 0,

				display: "flex",
				flexDirection: "column",
				justifyContent: "center",
				alignItems: "stretch",
				gap: "1rem",

				backgroundColor: "rgba(255,255,255,0.3)",
				backdropFilter: "blur(4px)",
			}}
			>

			<button
				style={{
					width: "90%",
					padding: "1rem",
					fontSize: "1.2rem",
					alignSelf: "center",
				}}
				onClick={() => setMode("otb")}
			>
				Over the Board
			</button>

			<button
				style={{
					width: "90%",
					padding: "1rem",
					fontSize: "1.2rem",
					alignSelf: "center",
				}}
				onClick={() => setMode("puzzle")}
			>
				Solo Puzzling
			</button>
			</div>
		)}

		{state.game_over && (
			<div
			style={{
				position: "absolute",
				inset: 0,

				display: "flex",
				flexDirection: "column",
				justifyContent: "center",
				alignItems: "stretch",
				gap: "1rem",

				backgroundColor: "rgba(255,255,255,0.3)",
				backdropFilter: "blur(4px)",
			}}
			>

			<h2> {state.game_over} </h2>

			<button
				style={{
					width: "90%",
					padding: "1rem",
					fontSize: "1.2rem",
					alignSelf: "center",
				}}
				onClick={() => {
					setMode(null);
					loadInitialState();
				}}
			>
				Main Menu
			</button>

			</div>
		)}

		</div></div>
	);
}

export default App
