"use client";

import { useEffect, useState } from "react";
import { checkReadiness } from "../lib/health";

type Status = "checking" | "ready" | "unavailable";

export function ServiceStatus() {
	const [status, setStatus] = useState<Status>("checking");
	const [attempt, setAttempt] = useState(0);

	useEffect(() => {
		const controller = new AbortController();
		let active = true;
		checkReadiness(controller.signal).then(
			() => {
				if (active) setStatus("ready");
			},
			() => {
				if (active) setStatus("unavailable");
			},
		);
		return () => {
			active = false;
			controller.abort();
		};
	}, [attempt]);

	const messages: Record<Status, string> = {
		checking: "Checking service availability…",
		ready: "Service is ready.",
		unavailable: "Service is temporarily unavailable. Please try again.",
	};

	return (
		<section className="status" aria-labelledby="service-status-heading">
			<h2 id="service-status-heading">Service status</h2>
			<p role="status" aria-live="polite" aria-atomic="true">
				{messages[status]}
			</p>
			<button
				type="button"
				disabled={status === "checking"}
				onClick={() => {
					setStatus("checking");
					setAttempt((value) => value + 1);
				}}
			>
				{status === "unavailable" ? "Retry" : "Check again"}
			</button>
		</section>
	);
}
