// Pro 만 따로 묶기: dist/pro.js. 본 앱을 만든 다음에 돌린다 (npm run build 가 차례로 한다)
import base from './vite.config.js'
export default {...base, publicDir: false, build: {...base.build, emptyOutDir: false, rolldownOptions: {input: 'src/pro-entry.jsx', output: {format: 'iife', codeSplitting: false, entryFileNames: 'pro.js'}}}}
