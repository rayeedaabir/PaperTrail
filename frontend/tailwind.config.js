/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        // PaperTrail palette — calm, paper-like neutrals with a slate accent.
        ink: "#1f2733",
        paper: "#f7f6f3",
        accent: "#3b6ea5",
      },
    },
  },
  plugins: [],
};
