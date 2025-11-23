import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx}",
    "./components/**/*.{js,ts,jsx,tsx}",
    "./styles/**/*.{css,scss}",
  ],
  theme: {
    extend: {
      colors: {
        specwerkRed: "#E50012",
        specwerkBlack: "#111111",
        specwerkBg: "#F5F5F5",
        specwerkLine: "#D4D4D4",
        specwerkOk: "#00D66B",
      },
      fontFamily: {
        display: ['var(--font-display)', "system-ui", "sans-serif"],
        body: ['var(--font-body)', "system-ui", "sans-serif"],
        mono: ['var(--font-mono)', "ui-monospace", "SFMono-Regular", "Menlo", "Monaco", "Consolas", '"Liberation Mono"', '"Courier New"', "monospace"],
      },
      boxShadow: {
        panel: "0 6px 20px rgba(0,0,0,0.06)",
      },
      borderRadius: {
        panel: "0.75rem",
      },
    },
  },
  plugins: [],
};

export default config;
