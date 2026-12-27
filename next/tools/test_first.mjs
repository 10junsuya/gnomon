// 개요 첫 줄(무엇으로 매출을 올리나)이 더 큰 품목을 건너뛰지 않나. 모든 회사. node tools/test_first.mjs [보여줄 수]
import fs from 'fs'; import {intro, leftOut} from '../src/prodelta.js'; globalThis.window = globalThis; const R = new URL('../public/', import.meta.url).pathname, js = (f, k) => { try { const s = fs.readFileSync(R + f, 'utf8'); return JSON.parse(s.slice(s.indexOf(k) + k.length).replace(/;?\s*$/, '')); } catch { return null; } };
(0, eval)(fs.readFileSync(R + 'prokr.js', 'utf8')); const P = globalThis.PROKR, F = globalThis.PROFACT = {}, bad = [], show = +process.argv[2] || 0; let n = 0, add = 0, k = 0, dup = 0;
for (const t in P.co) { const one = js(`one/${t}.js`, '"]='); F[t] = js(`fact/${t}.js`, '"]='); if (!one) continue; const z = intro(P, t, one); if (!z) continue; n++; const s = z.s;
  if (/undefined|NaN|null/.test(s)) bad.push([t, s]); const m = / 비중은 (.*?)예요\./.exec(s); if (m && !/지역별/.test(s)) { const v = [...m[1].matchAll(/ (\d+(?:\.\d+)?)%/g)].map(x => +x[1]); if (v.some((x, i) => i && x > v[i - 1] + .01) && one.s?.every((x, i, a) => !i || x[1] <= a[i - 1][1])) bad.push([t, '큰 차례가 아님', s]); }
  if (/이 밖에 .*%도 있어요/.test(s)) { add++; if (k++ < show) console.log(P.co[t][0], '|', s); } delete F[t]; }
/* 아래 셋은 사업보고서 표의 시험이라 올해 표(now)를 빼고 본다 */
const at = (c, r) => { F[c] = js(`fact/${c}.js`, '"]='); if (F[c]) F[c].now = null; const s = intro(P, c, js(`one/${c}.js`, '"]=')).s; if (!r.test(s)) bad.push([c, P.co[c][0], s]); };
at('017250', /45\.3%.*27\.6%.*용역 12\.4%.*8\.9%/); at('000150', /39\.4%/); at('016920', /상품 37\.7%/);
console.log('첫 줄', n, '덧붙인 곳', add, '떨어짐', bad.length); bad.slice(0, 12).forEach(b => console.log(...b)); process.exit(bad.length ? 1 : 0);
