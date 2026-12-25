import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'
import postcss from 'postcss'

// 서버 없이 폴더의 index.html 을 두 번 눌러도 열리게: 코드는 한 파일, 모듈이 아닌 보통 스크립트로
const plainScript = {name: 'plain-script', enforce: 'post', transformIndexHtml: h => h.replace(/<script type="module" crossorigin/g, '<script defer').replace(/<link rel="stylesheet" crossorigin/g, '<link rel="stylesheet"').replace(/<script defer src="([^"]+)"><\/script>/, '<script defer src="./boot.js" data-main="$1"></script>')}   // boot.js 가 Desk 면 pro.js, 아니면 본 앱 묶음을 부른다
// Pro 화면의 모양(proco.css)은 .term 안에서만 먹게 가둔다. 한 파일로 묶여서 그냥 두면 회사 페이지 같은 일반 화면까지 바뀐다. :where 라서 규칙의 세기는 그대로다
const proOnly = {name: 'pro-only', enforce: 'pre', transform(code, id) {
  if (!/\/proco\.css$/.test(id.split('?')[0])) return null
  const root = postcss.parse(code)
  root.walkRules(r => { if (/keyframes$/.test(r.parent.name || '')) return; r.selectors = r.selectors.map(x => (/\.term(?![\w-])/.test(x) ? x : `:where(.term) ${x}`)) })
  return {code: root.toString(), map: null}
}}
export default defineConfig({
  base: './',
  plugins: [proOnly, react(), plainScript],
  build: {chunkSizeWarningLimit: 9000, rolldownOptions: {output: {format: 'iife', codeSplitting: false}}},
})
