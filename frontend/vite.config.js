import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig(({ mode }) => ({
  plugins: [react(), tailwindcss()],
  resolve: { dedupe: ['preact', 'react', 'react-dom'] },
  server: { port: 5173, strictPort: true, proxy: {
    '/api': { target: process.env.SGA_UI_PREVIEW_PROXY || loadEnv(mode, process.cwd(), '').SGA_UI_PREVIEW_PROXY || 'http://127.0.0.1:8000', changeOrigin: false, ws: true },
  } },
}))
