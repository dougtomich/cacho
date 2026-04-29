/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        purple: {
          950: '#1a0533',
          900: '#2d0a52',
          800: '#4A1D6E',
          700: '#6B2FA0',
          600: '#8B5CF6',
          100: '#F3ECFF',
          50:  '#FAF8FF',
        },
        gold: {
          700: '#a07c1e',
          600: '#c09628',
          500: '#D4A843',
          400: '#E8C35A',
          300: '#F0D078',
          100: '#FDF8E8',
        },
      },
      fontFamily: {
        serif: ['"Playfair Display"', 'Georgia', 'serif'],
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
    },
  },
  plugins: [],
}
