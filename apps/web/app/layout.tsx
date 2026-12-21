import "./globals.css";
import "./tracking.css";
import type { ReactNode } from "react";
export const metadata = { title: "CareerOps AI · Local workspace" };
export default function Layout({ children }: { children: ReactNode }) {
	return (
		<html lang="en">
			<body>
				<header>
					<strong>
						<span>↗</span> CareerOps AI
					</strong>
					<small>Local workspace</small>
				</header>
				{children}
			</body>
		</html>
	);
}
