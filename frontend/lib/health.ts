export async function checkReadiness(signal: AbortSignal): Promise<void> {
	const baseUrl =
		process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://127.0.0.1:8000";
	const response = await fetch(`${baseUrl}/api/v1/health`, {
		cache: "no-store",
		signal: AbortSignal.any([signal, AbortSignal.timeout(10_000)]),
	});
	if (!response.ok) throw new Error("Service unavailable");
	const body: unknown = await response.json();
	if (
		typeof body !== "object" ||
		body === null ||
		!("status" in body) ||
		body.status !== "ok"
	) {
		throw new Error("Invalid service response");
	}
}
