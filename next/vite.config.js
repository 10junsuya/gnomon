import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// 서버 없이 폴더의 index.html 을 두 번 눌러도 열리게: 코드는 한 파일, 모듈이 아닌 보통 스크립트로
const plainScript = {name: 'plain-script', enforce: 'post', transformIndexHtml: h => h.replace(/<script type="module" crossorigin/g, '<script defer').replace(/<link rel="stylesheet" crossorigin/g, '<link rel="stylesheet"')}
export default defineConfig({
  base: './',
  plugins: [react(), plainScript],
  build: {chunkSizeWarningLimit: 9000, rolldownOptions: {output: {format: 'iife', codeSplitting: false}}},
})
