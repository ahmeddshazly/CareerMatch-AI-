import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
	title: "CareerMatch AI",
	description: "CareerMatch AI development status",
};

export default function RootLayout({
	children,
}: Readonly<{ children: React.ReactNode }>) {
	return (
		<html lang="en">
			<body>{children}</body>
		</html>
	);
}
