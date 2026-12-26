/* 화면 글 전체에서: ① 보이는 값이 같은데 바뀌었다고 하는 말 ② 현금흐름표 줄을 이익의 까닭으로 댄 말 ③ 과징금: 개요, 질문, 대본의 금액이 한 표와 같나, 면제된 것을 말하지 않나.  node tools/test_same.mjs <묶음 파일> */
import path from 'path'; import fs from 'fs';
const F = path.resolve(process.argv[2]); process.argv = [process.argv[0], process.argv[1], F, '000000']; const {ctxOf, P, L, ld} = await import('./test_ir.mjs'); const {bigSay} = await import('../src/pronote.js');
const W = globalThis.WHYQ.co, bad = [], S = /(?<![\d,.−-])([−-]?\d[\d,]*(?:\.\d+)?(?:조(?: [\d,]+억)?|억|만|%|일|배)?(?: ?원)?)에서 (?:이번에는 |이번 )?\1(?:으로|로|이)(?![\d가-힣])/, CF = /의 증감|감소\(증가\)|증가\(감소\)|현금흐름$|창출된 현금|순이익 ?조정/; let n = 0, f = 0;
const strs = (o, k = '') => (typeof o === 'string' ? (k === 'src' || k === 'ev' || k === 'docs' ? [] : [o]) : Array.isArray(o) ? (k === 'src' ? [] : o.flatMap(x => strs(x, k))) : o && typeof o === 'object' ? Object.entries(o).flatMap(([a, x]) => strs(x, a)) : []);
for (const t of Object.keys(P.co).filter(c => P.co[c][7])) {
  const x = ctxOf(t), J = ld('jb', 'PROJB', t), A = ld('ask', 'PROASK', t), D = x.D, fa = x.f || {}; let q = [], s = [];
  try { q = L.ask.asks({P, t, c: t, D, f: fa, A, J}).concat(L.ask.bigAsks(t, '2026Q3', P, D)); } catch (e) { bad.push([t, '질문이 깨짐', String(e).slice(0, 80)]); }
  const T = [...strs(q.map(z => z.q)), ...strs(J?.move?.map(z => z.say)), ...strs(J?.where?.map(z => z.say)), ...bigSay(P, t).map(z => z.s)];
  for (const z of T) { n++; const m = S.exec(z); if (m) bad.push([t, '같은 값', z.slice(0, 120)]); }
  for (const z of J?.niw?.i || []) if (CF.test(z[0].trim()) || (z[0] === '감가상각비' && /현금흐름/.test(z[4]))) bad.push([t, '현금흐름표 줄', z.slice(0, 3)]);
  const w = W[t]?.f, o = P.big?.[t]?.find(z => z.n === '과징금'); if (o) { f++; if (!w || Math.abs(w[0] - o.c) > .06 || JSON.stringify(w[3] || 0) !== JSON.stringify(o.k || 0)) bad.push([t, '과징금이 표와 다름', o.c, o.k, w?.[0], w?.[3]]); if (/면제/.test(o.s[0])) bad.push([t, '면제된 과징금']); }
}
if (P.big['213500']?.some(z => z.n === '과징금') || !(P.big['001680']?.find(z => z.n === '과징금')?.k?.[0] === 6)) bad.push(['한솔제지나 대상', P.big['213500'], P.big['001680']]);
console.log('글', n, '과징금', f, '떨어짐', bad.length); bad.slice(0, 14).forEach(b => console.log(...b)); process.exit(bad.length || n < 20000 ? 1 : 0);
