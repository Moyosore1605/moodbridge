// import { defineConfig } from 'vite'
// import react from '@vitejs/plugin-react'

// export default defineConfig({
//   plugins: [react()],
//   server: {
//     port: 5173,
//     proxy: {
//       '/predict': 'http://localhost:8000',
//       '/bridge':  'http://localhost:8000',
//       '/health':  'http://localhost:8000',
//     }
//   }
// })


import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/recommend': 'http://localhost:8000',
      '/movies':    'http://localhost:8000',
      '/music':     'http://localhost:8000',
      '/bridge':    'http://localhost:8000',
      '/health':    'http://localhost:8000',
    }
  }
})