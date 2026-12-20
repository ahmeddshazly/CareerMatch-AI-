import { defineConfig, devices } from "@playwright/test";

export default defineConfig({
	testDir: "./tests/e2e",
	fullyParallel: false,
	forbidOnly: Boolean(process.env.CI),
	retries: 0,
	workers: 1,
	use: {
		baseURL: "http://127.0.0.1:3000",
		trace: "retain-on-failure",
		screenshot: "only-on-failure",
	},
	projects: [{ name: "chromium", use: { ...devices["Desktop Chrome"] } }],
	webServer: [
		...(process.env.E2E_EXTERNAL_API === "1"
			? []
			: [
					{
						command:
							"uv run --locked uvicorn app.main:create_app --factory --host 127.0.0.1 --port 8000 --no-access-log",
						cwd: "../backend",
						url: "http://127.0.0.1:8000/api/v1/health",
						reuseExistingServer: false,
						timeout: 30_000,
					},
				]),
		{
			command: "npm run start",
			url: "http://127.0.0.1:3000",
			reuseExistingServer: false,
			timeout: 30_000,
		},
	],
});
