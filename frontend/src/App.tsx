import Board from "./components/board"
import Menu from "./components/menu"
import { useEffect, useState } from 'react'

const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

// This device's seat token per game. localStorage keeps it across reloads;
// where it is unavailable (a sandboxed frame), it lives for the page.
const memoryTokens: Record<string, string> = {};

function readToken(id: string): string | null {
	try {
		const token = localStorage.getItem(`locale-token:${id}`);
		if (token) return token;
	} catch {}
	return memoryTokens[id] ?? null;
}

function writeToken(id: string, token: string) {
	memoryTokens[id] = token;
	try {
		localStorage.setItem(`locale-token:${id}`, token);
	} catch {}
}

function App() {
  const [state, setState] = useState<any>(null);
	const [mode, setMode] = useState<string | null>(null);
	const [gameId, setGameId] = useState<string | null>(null);
	// The colours this device may move: one, both (solo or one screen), or none (watching).
	const [colors, setColors] = useState<string[] | null>(null);

	async function join(id: string) {
		const response = await fetch(`${API_BASE_URL}/join`, {
			method: "POST",
			headers: { "Content-Type": "application/json" },
			body: JSON.stringify({ game_id: id, token: readToken(id) }),
		});
		if (!response.ok) return;
		const data = await response.json();
		if (data.token) writeToken(id, data.token);
		setColors(data.colors);
	}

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
				body: JSON.stringify({ game_id: activeId, row: row, col: col, token: readToken(activeId) }),
			}
		);

		// Not this device's move.
		if (response.status === 403) return;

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

	function newGame(solo = false) {
		fetch(`${API_BASE_URL}/new-game`, {
			method: "POST",
			headers: { "Content-Type": "application/json" },
			body: JSON.stringify({ solo }),
		})
		.then((response) => response.json())
		.then((data) => {
			writeToken(data.game_id, data.token);
			setColors(data.colors);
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
					await join(urlGameId);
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

		{gameId && colors && (
			<p>
				{colors.length === 2
					? "You play both sides"
					: colors.length === 1
						? `You play ${colors[0] === "white" ? "White" : "Black"}${colors[0] === state.turn ? " — your move" : ""}`
						: "Watching"}
			</p>
		)}

		<div
		style={{
			position: "relative",
			width: "min(95vw, 560px)",
			aspectRatio: "1",
		}}
		>

		<Board
		pieces={state.pieces}
		eye_moves={state.eye_moves ?? []}
		normal_moves={state.normal_moves ?? []}
		centerSquare={state.center_square}
		onSquareClick={handleSquareClick}
		/>

		{mode === null && (
			<Menu
				items={[
					"Over the Board",
					"Solo Puzzling",
					"Open Rules",
				]}
				onSelect={(index) => {
					switch (index) {
						case 0:
							setMode("otb");
							newGame();
							break;

						case 1:
							setMode("puzzle");
							newGame(true);
							break;

						case 2:
							window.open('/rules.html', '_blank', 'noopener,noreferrer');
							break;
					}
				}}
			/>
		)}

		{state.game_over && (
			<Menu
				items={[
					state.game_over,
				]}
				onSelect={(index) => {
					switch (index) {
						case 0:
							setMode(null);
							setGameId(null);
							setColors(null);

							window.history.pushState({}, "", window.location.pathname);
							loadPreviewState();
							break;
					}
				}}
			/>
		)}

		</div></div>
	);
}

export default App
