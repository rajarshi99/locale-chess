import { useEffect, useState } from 'react'

function App() {
  const [state, setState] = useState<any>(null);

	useEffect(() => {
		fetch("http://localhost:8000/state")
		.then((response) => response.json())
		.then(setState)
		.catch(console.error)
	}, []);

  return (
    <div style={{ padding: "2em" }}>
		<h1>Locale</h1>
		<pre>
			{JSON.stringify(state, null, 2)}
		</pre>
		</div>
  );
}

export default App
