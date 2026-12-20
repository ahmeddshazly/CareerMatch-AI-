import { expect, test } from "@playwright/test";

test("the status page reaches the API and PostgreSQL", async ({
	page,
	request,
}) => {
	const apiBaseUrl =
		process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://127.0.0.1:8000";
	const response = await request.get(`${apiBaseUrl}/api/v1/health`);
	expect(response.status()).toBe(200);
	expect(await response.json()).toEqual({ status: "ok" });

	await page.goto("/");
	await expect(
		page.getByRole("heading", { name: "CareerMatch AI", exact: true }),
	).toBeVisible();
	await expect(page.getByRole("status")).toHaveText("Service is ready.");
	await page.getByRole("button", { name: "Check again" }).focus();
	await page.keyboard.press("Enter");
	await expect(page.getByRole("status")).toHaveText("Service is ready.");
});
