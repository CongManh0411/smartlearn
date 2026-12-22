import { fileURLToPath, URL } from 'node:url'

import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// Backend FastAPI chạy ở cổng 8000. Khi dev, mọi request /api và /static
// được proxy sang đó để trình duyệt coi như cùng origin -> session cookie
// hoạt động bình thường, không cần CORS hay JWT.
const BACKEND_URL = process.env.SMARTLEARN_BACKEND_URL ?? 'http://127.0.0.1:8000'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), tailwindcss()],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url)),
    },
  },
  server: {
    port: 5173,
    strictPort: true,
    proxy: {
      '/api': { target: BACKEND_URL, changeOrigin: false },
      // pyodide_worker.js và tài nguyên tĩnh cũ vẫn do FastAPI phục vụ
      '/static': { target: BACKEND_URL, changeOrigin: false },
    },
  },
  build: {
    outDir: 'dist',
    sourcemap: false,
    rolldownOptions: {
      output: {
        codeSplitting: {
          groups: [
            { name: 'vendor-react', test: /node_modules[\\/](react|react-dom|react-router)/ },
            { name: 'vendor-query', test: /node_modules[\\/]@tanstack/ },
            { name: 'vendor-codemirror', test: /node_modules[\\/](@codemirror|@uiw|codemirror)/ },
            { name: 'vendor-charts', test: /node_modules[\\/](recharts|d3-)/ },
            { name: 'vendor-flow', test: /node_modules[\\/]@xyflow/ },
            { name: 'vendor-markdown', test: /node_modules[\\/](react-markdown|rehype|remark|highlight\.js)/ },
          ],
        },
      },
    },
  },
})
