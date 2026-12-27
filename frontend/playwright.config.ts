import { defineConfig, devices } from "@playwright/test";

const ci = Boolean(process.env.CI);

/** Runs against the production build and the real API with a trained model. */
export default defineConfig({
  testDir: "e2e",
  fullyParallel: true,
  forbidOnly: ci,
  retries: ci ? 1 : 0,
  reporter: ci ? [["github"], ["html", { open: "never" }]] : "list",
  use: { baseURL: "http://127.0.0.1:3100", locale: "en-US", trace: "on-first-retry" },
  projects: [
    { name: "desktop", use: { ...devices["Desktop Chrome"] } },
    { name: "mobile", use: { ...devices["Pixel 7"] } },
  ],
  webServer: [
    {
      command:
        "python -m uv run --no-sync uvicorn --factory shelfmate.api.app:create_app --port 8100",
      cwd: "../backend",
      url: "http://127.0.0.1:8100/health",
    },
    {
      command: "npm run start -- --port 3100",
      url: "http://127.0.0.1:3100/en",
      env: { API_URL: "http://127.0.0.1:8100" },
    },
  ],
});
