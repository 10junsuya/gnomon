/* 읽는 함수의 시험.  node tools/projb/read_t.mjs   (장부가 있는 모든 회사) */
import * as U from './read.mjs'; import fs from 'fs'; import vm from 'vm';
const PB = new URL('../../public/', import.meta.url), g = c => { const s = fs.readFileSync(new URL(`jb/${c}.js`, PB), 'utf8'); return JSON.parse(s.slice(s.indexOf(']={') + 2)); }, I = Object.keys(JSON.parse(fs.readFileSync(new URL('jb/index.js', PB), 'utf8').slice(14)));
let ok = 0, bad = 0; const T = (n, c) => { c ? ok++ : (bad++, console.log('떨어짐', n)); }, BAD = /undefined|NaN|null|\[object|Infinity|  |−−/, NO = /매수|매도|목표가|저평가|전망/; const t0 = performance.now(); let w = 0, q = 0;
for (const c of I) {
  const J = g(c), G = U.news(J), A = G.flatMap(x => x.a);
  T(c + ' 개요', A.length > 2 && new Set(A.map(x => x.id)).size === A.length && A.every(x => !BAD.test(x.s)));
  T(c + ' 줄마다 원문', A.every(x => /^[hnpr]:/.test(x.id) || U.srcs(J, U.lineOf(J, x.id)).length > 0 || U.lineOf(J, x.id)?.t === 'half'));
  T(c + ' 때만 맞은 일은 안 나옴', !J.near.some(n => A.some(x => x.id === n.id || (n.pro || []).some(p => x.s.includes(p)))));
  const z = G.find(x => x.h === '까닭'); T(c + ' 까닭 칸', !J.head.op && !J.head.rev || z && (z.a.some(x => x.id.startsWith('n:')) || ['rev', 'op'].filter(k => J.head[k]).every(k => U.because(J, k)))); if (z?.a.some(x => !x.id.startsWith('n:'))) w++;
  for (const of of ['rev', 'op']) if (J.head[of]) { const h = J.head[of][0] - J.head[of][1], g = A.filter(x => { const l = U.lineOf(J, x.id); return l?.k === '부문' && l.of === of; }); T(`${c} 부문 설명이 거꾸로 ${of}`, g.every(x => /늘어난 곳/.test(x.s) === /줄어든 곳/.test(x.s) || /늘어난 곳/.test(x.s) === h > 0)); }
  const Q = U.jbAsks(J, []); q += Q.length; for (const x of Q) { T(`${c} 질문 ${x.q}`, /\?$/.test(x.q) && !BAD.test(x.q + JSON.stringify(x.ev)) && !NO.test(x.q) && x.src.length && x.src.every(s => x.docs[s[0]])); }
  T(c + ' 대본', U.scriptAid(J, [{id: 'rev', n: []}, {id: 'op', n: []}, {id: 'ni', n: []}]).every(x => !BAD.test(x.n.map(r => r.slice(0, 4).join('|')).join('|'))));
}
T('없는 장부', U.jbAsks(null, []).length === 0 && U.because(null, 'op') === null && U.answered(null, []).length === 0 && U.jbOf('없음') === null); globalThis.PROJB = {a: {q: '2026Q2'}, b: {q: '2026Q3'}}; T('다른 분기, 깨진 장부', U.jbOf('a') === null && U.jbOf('b') === null);
console.log(ok, '통과', bad, '떨어짐', `까닭 있는 곳 ${w}, 질문 ${q}개`, Math.round(performance.now() - t0), 'ms'); process.exit(bad ? 1 : 0);
