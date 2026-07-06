/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./app/**/*.{js,ts,jsx,tsx,mdx}", "./components/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: {
        planner:   "#a855f7",
        architect: "#3b82f6",
        coder:     "#22c55e",
        critic:    "#f97316",
        deployer:  "#ec4899",
        root:      "#eab308",
        bg:        "#0a0a0a",
        panel:     "#111111",
        border:    "#262626",
      },
      fontFamily: {
        sans: ["Inter", "ui-sans-serif", "system-ui"],
      },
    },
  },
  plugins: [],
};
