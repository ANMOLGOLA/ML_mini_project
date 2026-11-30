/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        'gov-navy': '#0A2540',
        'gov-blue': '#003366',
        'gov-saffron': '#FF9933',
        'gov-green': '#138808',
        'gov-accent': '#0284C7',
        'gov-bg': '#F8FAFC',
      },
      fontFamily: {
        sans: ['"Public Sans"', '-apple-system', 'BlinkMacSystemFont', '"Segoe UI"', 'Roboto', 'sans-serif'],
        serif: ['"Merriweather"', 'Georgia', 'Cambria', 'serif'],
        heading: ['"Merriweather"', 'Georgia', 'serif'],
        mono: ['"IBM Plex Mono"', 'Consolas', 'monospace'],
        devanagari: ['"Noto Serif Devanagari"', '"Noto Sans Devanagari"', 'serif'],
      },
    },
  },
  plugins: [],
}
