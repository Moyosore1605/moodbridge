/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        brand: {
          bg:      '#0f1117',
          surface: '#1a1d27',
          card:    '#22263a',
          border:  '#2e3350',
          primary: '#6c63ff',
          accent:  '#00d4aa',
        },
        mood: {
          happy:     '#f59e0b',
          energetic: '#ef4444',
          sad:       '#3b82f6',
          calm:      '#10b981',
        }
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
      }
    },
  },
  plugins: [],
}
