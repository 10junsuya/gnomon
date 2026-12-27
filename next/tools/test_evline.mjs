// 공시 한 줄(src/evline.js)의 시험. 모든 회사의 모든 공시. node tools/test_evline.mjs [evx 폴더] [보여줄 갈래]
import {saidOf} from '../src/mktday.js'; import fs from 'fs'; import {evLine, money, guess} from '../src/evline.js';
const D = process.argv[2] || new URL('../public/evx', import.meta.url).pathname, show = process.argv[3]; let n = 0, bad = []; const st = {}, S = [];
for (const f of fs.readdirSync(D)) { const s = fs.readFileSync(`${D}/${f}`, 'utf8'), J = JSON.parse(s.slice(s.indexOf(']=') + 2)); for (const i of J.i) { const l = evLine(i), o = st[i.ty] ||= [0, 0, 0]; o[0]++; o[1] += !i.u; o[2] += !!l; n++;
  const T = (w, c) => c || bad.push([f.slice(0, 6), i.no, i.ty, w, l]);
  T('이상한 글자', !/undefined|NaN|null|\[object|,,|, ,|^,|(?<!\.)\.\.(?!\.)|원 원/.test(l)); T('너무 긺', l.length < 260);
  if (l && i.amt > 0 && !['merge', 'own', 'perf', 'pledge', 'mkt', 'etc', 'plan', 'red', 'free', 'reorg', 'ceo'].includes(i.ty) && !(i.raw || []).some(x => x[0] === '정한 날')) T('금액이 다름', l.includes(money(i.amt)));
  if (i.u) T('못 읽은 공시에 내용', !l || i.ty === 'mkt' && saidOf(i.no) || l === [guess(i), l.match(/고친 까닭: .*$/)?.[0]].filter(Boolean).join('. ')); else if (show === i.ty) S.push([f.slice(0, 6), i.t, '|', l]); } }
if (show) { let q = 7; for (let k = 0; k < 14 && S.length; k++) { q = q * 7919 % 1000003; console.log(...S[q % S.length]); } }
else { console.log('갈래 [전체, 읽음, 한 줄 있음]', JSON.stringify(st)); const t = Object.values(st).reduce((a, x) => a.map((v, j) => v + x[j]), [0, 0, 0]); console.log('모두', t, `${(t[2] / t[0] * 100).toFixed(1)}%`); }
console.log('시험', n, '떨어짐', bad.length); bad.slice(0, 20).forEach(b => console.log(...b)); process.exit(bad.length ? 1 : 0);
