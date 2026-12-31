import type { Config } from "tailwindcss";

/** A light page with black bands, black like the tent. The only colour is what glows inside the pictures. The values are in globals.css. */
const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}", "./lib/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: { page: "rgb(var(--page) / <alpha-value>)", ink: "rgb(var(--ink) / <alpha-value>)", quiet: "rgb(var(--quiet) / <alpha-value>)", line: "rgb(var(--ink) / 0.16)" },
      fontFamily: {
        sans: ["var(--text)", "system-ui", "sans-serif"],
        display: ["var(--display)", "system-ui", "sans-serif"], // round and heavy, like the tent's tubes
      },
    },
  },
  plugins: [],
};

export default config;
