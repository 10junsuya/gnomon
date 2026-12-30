// 질문과 대본에 더한 큰 공시의 문장: '해요'가 남거나 물음이 비지 않았나, 자료의 공시가 끝난 일은 아닌가.   node tools/test_evtop.mjs
import fs from 'fs'; import {leftTop} from '../src/evtop.js'; import {alive} from '../src/live.js'; const E = JSON.parse(fs.readFileSync(new URL('../src/evtop.json', import.meta.url))); let n = 0, bad = [];
for (const t in E.co) for (const z of leftTop(t)) { n++; const o = z.s.replace(/‘[^’]*’/g, ''); if (/[가-힣]요(?:[.(\s]|$)/.test(o) || !/니까\?$/.test(z.q) || !/^\d{14}$/.test(z.no)) bad.push([t, z.s]); if (!alive(z.no) && !/거둬들였|취소하는 판결/.test(z.s)) bad.push([t, '끝난 일', z.s]); }
console.log(`큰 공시 ${n}건, 틀림 ${bad.length}`); bad.slice(0, 5).forEach(b => console.log(...b)); process.exitCode = bad.length ? 1 : 0;
