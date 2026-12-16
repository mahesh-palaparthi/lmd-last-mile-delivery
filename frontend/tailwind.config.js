/** @type {import('tailwindcss').Config} */
const sage = {
  50: '#f0f5ed',
  100: '#dce8d6',
  200: '#c2d7b8',
  300: '#a7c79b',
  400: '#8eaf81',
  500: '#759a68',
  600: '#5d8053',
  700: '#496542',
  800: '#374d34',
  900: '#273a27',
  950: '#182719',
};

export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        slate: {
          50: '#f4f3ec',
          100: '#e5e5d9',
          200: '#cfcebf',
          300: '#b4b4a3',
          400: '#929688',
          500: '#818779',
          600: '#545d52',
          700: '#3b463d',
          800: '#29352e',
          900: '#1d2923',
          950: '#121b17',
        },
        cyan: sage,
        blue: sage,
        indigo: sage,
        sky: sage,
        teal: sage,
        quantum: sage,
      },
    },
  },
  plugins: [],
};
