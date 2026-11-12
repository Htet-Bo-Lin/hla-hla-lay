import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        ivory: {
          50: "#FDFCF9",
          100: "#FAF7F2",
          200: "#F4EFE6",
          300: "#EAE2D5",
          400: "#DDD1BF",
        },
        gold: {
          300: "#F3DC9B",
          400: "#E5C378",
          500: "#D4AF37",
          600: "#C5A059",
          700: "#9B7B38",
          800: "#755D28",
        },
        rose: {
          200: "#F5D4D7",
          300: "#E8B4B8",
          400: "#D98880",
          500: "#C27D7D",
          600: "#A75F5F",
        },
        charcoal: {
          700: "#414743",
          800: "#2D312E",
          900: "#1F2421",
          950: "#151816",
        },
      },
      fontFamily: {
        burmese: ["var(--font-noto-myanmar)", "Padauk", "Pyidaungsu", "sans-serif"],
        sans: ["Inter", "var(--font-noto-myanmar)", "sans-serif"],
      },
    },
  },
  plugins: [],
};

export default config;
