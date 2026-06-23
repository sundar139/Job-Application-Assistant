import type { Config } from "tailwindcss";

export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        surface: {
          base: "#0d1117",
          panel: "#161b22",
          border: "#30363d",
          muted: "#21262d",
        },
        accent: {
          primary: "#2f81f7",
          subtle: "#1f6feb",
        },
      },
    },
  },
  plugins: [],
} satisfies Config;
