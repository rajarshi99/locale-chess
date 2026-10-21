// src/components/menu.tsx

type MenuProps = {
	items: string[];
	onSelect: (index: number) => void;
};

export default function Menu({
	items,
	onSelect,
}: MenuProps){
	return(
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

		{items.map((item, index) => (
			<button
				key={index}
				style={{
					width: "90%",
					padding: "1rem",
					fontSize: "1.2rem",
					alignSelf: "center",
				}}
				onClick={() => onSelect(index)}
			>
				{item}
			</button>
		))}
							
		</div>
	);
}
