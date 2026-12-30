import { defineConfig } from "vitest/config";
import path from "path";

export default defineConfig({
  plugins: [await import("@vitejs/plugin-react").then(m => m.default())],
  test: {
    environment: "jsdom",
    setupFiles: ["./tests/setup.ts"],
    include: ["**/*.test.{ts,tsx}"],
    coverage: {
      provider: "v8",
      reporter: ["text", "json", "html"],
    },
  },
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "."),
    },
  },
});