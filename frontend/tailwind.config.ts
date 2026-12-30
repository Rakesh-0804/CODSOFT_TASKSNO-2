import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        saffron: {
          50: "#fff8eb",
          100: "#feebc6",
          200: "#fdd588",
          300: "#fcb94a",
          400: "#fb9d20",
          500: "#f57c07",
          600: "#d95a02",
          700: "#b43d06",
          800: "#922f0c",
          900: "#78280d",
        },
        basil: {
          50: "#f1f8f4",
          100: "#ddeee4",
          500: "#2e8b57",
          600: "#216e44",
          700: "#1b5737",
        },
      },
    },
  },
  plugins: [],
};

export default config;
