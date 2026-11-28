import { defineConfig, devices } from "@playwright/test";

// End-to-end tests: the real built app in a real browser, with the backend mocked in tests/e2e.
export default defineConfig({
  testDir: "tests/e2e",
  timeout: 30000,
  use: {
    baseURL: "http://127.0.0.1:4173",
    launchOptions: process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {},
  },
  projects: [
    { name: "desktop", use: { ...devices["Desktop Chrome"] } },
    { name: "phone", use: { ...devices["Pixel 7"] } },
  ],
  webServer: {
    command: "npm run build && npm run preview -- --port 4173 --host 127.0.0.1",
    url: "http://127.0.0.1:4173",
    env: { VITE_BACKEND_URL: "http://api.test" },
    reuseExistingServer: false,
    timeout: 60000,
  },
});
