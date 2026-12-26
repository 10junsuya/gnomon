// 로그인과 결제 화면만 따로 묶기: dist/pro-acct.js. 누를 때만 받는다. React 와 acct.js 는 pro.js 의 것을 쓴다(src/ProGate.jsx)
import base from './vite.config.js'
import {fileURLToPath} from 'url'
const acct = fileURLToPath(new URL('./src/acct.js', import.meta.url))
export default {...base, publicDir: false, build: {...base.build, emptyOutDir: false, rolldownOptions: {input: 'src/acct-entry.jsx', external: ['react', 'react/jsx-runtime', acct], output: {format: 'iife', codeSplitting: false, entryFileNames: 'pro-acct.js', globals: {react: '__desk.React', 'react/jsx-runtime': '__desk.jsx', [acct]: '__desk.acct'}}}}}
