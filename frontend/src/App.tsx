import Board from "./components/board"
import { useEffect, useState } from 'react'

function App() {
  const [state, setState] = useState<any>(null);

	useEffect(() => {
		fetch("http://localhost:8000/state")
		.then((response) => response.json())
		.then(setState)
		.catch(console.error)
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
				gap: "1rem",
			}}
		>
		<h1>Locale</h1>
		<Board pieces={state.pieces} />
		</div>
  );
}

export default App
