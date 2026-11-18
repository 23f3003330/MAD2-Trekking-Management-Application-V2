import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  server: {
    port: 5173,
    // /api wali saari requests flask (port 5000) pe chali jayengi
    // isse CORS ka jhanjhat nahi hota
    proxy: {
      '/api': 'http://127.0.0.1:5000',
    },
  },
})
