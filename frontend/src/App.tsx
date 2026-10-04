import Board from "./components/board"
import { useEffect, useState } from 'react'

const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

function App() {
  const [state, setState] = useState<any>(null);
	const [mode, setMode] = useState<string | null>(null);
	const [gameId, setGameId] = useState<string | null>(null);

	async function handleSquareClick(
		row: number,
		col: number,
		urlGameId?: string,
	) {
		const activeId = urlGameId || gameId;
		if (!activeId) return;

		const response = await fetch(
			`${API_BASE_URL}/click`,
			{
				method: "POST",
				headers: {
					"Content-Type": "application/json",
				},
				body: JSON.stringify({ game_id: activeId, row: row, col: col }),
			}
		);

		if (!response.ok) {
        throw new Error(`Click failed with status ${response.status}`);
    }

		const scene = await response.json();

		setState(scene);
	}

	function loadPreviewState() {
		fetch(`${API_BASE_URL}/state`)
		.then((response) => response.json())
		.then(setState)
		.catch(console.error)
	}

	function newGame() {
		fetch(`${API_BASE_URL}/new-game`, {method: "POST"})
		.then((response) => response.json())
		.then((data) => {
			setGameId(data.game_id);
			setState(data.scene);

			const newUrl = new URL(window.location.href);
			newUrl.searchParams.set("game", data.game_id);
			window.history.pushState({}, "", newUrl.toString());
		})
		.catch(console.error)
	}

	useEffect(() => {
			// Read game_id from URL parameter on initial load
			const params = new URLSearchParams(window.location.search);
			const urlGameId = params.get("game");

			if (!urlGameId) {
				loadPreviewState();
				return;
			}

			(async () =>{
				try{
					setGameId(urlGameId);
					setMode("otb")
					const response = await fetch(`${API_BASE_URL}/state?game_id=${urlGameId}`);

					const freshScene = await response.json();
					setState(freshScene);
				}
				catch (err){
					setMode(null);
					setGameId(null);

					window.history.pushState({}, "", window.location.pathname);
					loadPreviewState();
				}
			})();
		}, []);

	useEffect(() => {
	// Periodic Polling Hook (runs continuously while in an active game)
  if (!gameId || state?.game_over) return;

  const intervalId = setInterval(async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/state?game_id=${gameId}`);

      if (response.status === 404) {
        // Handle session drop or expiration
        setMode(null);
        setGameId(null);
        window.history.pushState({}, "", window.location.pathname);
        loadPreviewState();
        return;
      }

      if (response.ok) {
        const freshScene = await response.json();
        setState(freshScene);
      }
    } catch (err) {
      console.error("Polling error:", err);
    }
  }, 1000);

  // Clears timer when mode, gameId, or game_over changes, or component unmounts
  return () => clearInterval(intervalId);
}, [gameId, state?.game_over]);

	if (!state) {
		return <div>Loading ... {API_BASE_URL}</div>;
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
			width: "560px",
			height: "560px",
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
				onClick={() => {
					setMode("otb");
					newGame();
				}}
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
				onClick={() => {
					setMode("puzzle");
					newGame();
				}}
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
					setGameId(null);

					window.history.pushState({}, "", window.location.pathname);
					loadPreviewState();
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
