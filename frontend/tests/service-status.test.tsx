import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { ServiceStatus } from "../components/service-status";

describe("service status", () => {
	it("announces loading and prevents duplicate retries", () => {
		vi.stubGlobal(
			"fetch",
			vi.fn(() => new Promise<Response>(() => {})),
		);
		render(<ServiceStatus />);
		expect(screen.getByRole("status")).toHaveTextContent(
			"Checking service availability",
		);
		expect(screen.getByRole("button")).toBeDisabled();
	});

	it("shows readiness from the configured API", async () => {
		vi.stubEnv("NEXT_PUBLIC_API_BASE_URL", "http://api.example");
		const fetch = vi.fn().mockResolvedValue(Response.json({ status: "ok" }));
		vi.stubGlobal("fetch", fetch);
		render(<ServiceStatus />);
		await waitFor(() =>
			expect(screen.getByRole("status")).toHaveTextContent("Service is ready."),
		);
		expect(fetch).toHaveBeenCalledWith(
			"http://api.example/api/v1/health",
			expect.objectContaining({ cache: "no-store" }),
		);
	});

	it.each([
		[
			"HTTP failure",
			() =>
				Promise.resolve(
					Response.json({ error: "unavailable" }, { status: 503 }),
				),
		],
		["network failure", () => Promise.reject(new TypeError("Failed to fetch"))],
		[
			"invalid response",
			() => Promise.resolve(Response.json({ status: "unknown" })),
		],
		["invalid JSON", () => Promise.resolve(new Response("not-json"))],
	])("offers a retry after %s", async (_label, response) => {
		vi.stubGlobal("fetch", vi.fn(response));
		render(<ServiceStatus />);
		expect(await screen.findByRole("button", { name: "Retry" })).toBeEnabled();
		expect(screen.getByRole("status")).toHaveTextContent(
			"temporarily unavailable",
		);
	});

	it("recovers when the user retries", async () => {
		const fetch = vi
			.fn()
			.mockRejectedValueOnce(new TypeError("Offline"))
			.mockResolvedValueOnce(Response.json({ status: "ok" }));
		vi.stubGlobal("fetch", fetch);
		const user = userEvent.setup();
		render(<ServiceStatus />);
		await user.click(await screen.findByRole("button", { name: "Retry" }));
		await waitFor(() =>
			expect(screen.getByRole("status")).toHaveTextContent("Service is ready."),
		);
		expect(fetch).toHaveBeenCalledTimes(2);
	});

	it("cancels the request when the component unmounts", () => {
		const fetch = vi.fn<typeof globalThis.fetch>(
			() => new Promise<Response>(() => {}),
		);
		vi.stubGlobal("fetch", fetch);
		const { unmount } = render(<ServiceStatus />);
		const options = fetch.mock.calls[0]?.[1] as RequestInit | undefined;
		unmount();
		expect(options?.signal?.aborted).toBe(true);
	});
});
