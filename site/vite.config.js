import { defineConfig } from 'vite'

// 纯前端静态站：相对 base，dist 可直接丢进任意静态目录/本地打开预览
export default defineConfig({
  base: './',
  server: { port: 5173, host: '127.0.0.1' },
  build: { outDir: 'dist', assetsDir: 'assets' },
})
