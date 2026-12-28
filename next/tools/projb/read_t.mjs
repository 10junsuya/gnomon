/* 읽는 함수의 시험.  node tools/projb/read_t.mjs   (장부가 있는 모든 회사) */
import * as U from './read.mjs'; import fs from 'fs'; import vm from 'vm';
const PB = new URL('../../public/', import.meta.url), g = c => { const s = fs.readFileSync(new URL(`jb/${c}.js`, PB), 'utf8'); return JSON.parse(s.slice(s.indexOf(']={') + 2)); }, I = Object.keys(JSON.parse(fs.readFileSync(new URL('jb/index.js', PB), 'utf8').slice(14)));
let ok = 0, bad = 0; const T = (n, c) => { c ? ok++ : (bad++, console.log('떨어짐', n)); }, BAD = /undefined|NaN|null|\[object|Infinity|  |−−/, NO = /매수|매도|목표가|저평가|전망/; const t0 = performance.now(); let w = 0, q = 0;
for (const c of I) {
  const J = g(c), G = U.news(J), A = G.flatMap(x => x.a);
  const K0 = ['rev', 'op', 'ni'].filter(k => J.head[k]);   /* 매출 줄이 없고(금융, 지주) 속 줄도 못 읽은 곳은 가진 칸이 모두 나오면 된다 */
  T(c + ' 개요', K0.every(k => A.some(x => x.id === `h:${k}`)) && (A.length > 2 || K0.length < 3 && !J.where.some(x => x.k !== '영업이익')) && new Set(A.map(x => x.id)).size === A.length && A.every(x => !BAD.test(x.s)));
  T(c + ' 줄마다 원문', A.every(x => /^[hnpr]:/.test(x.id) || U.srcs(J, U.lineOf(J, x.id)).length > 0 || U.lineOf(J, x.id)?.t === 'half'));
  T(c + ' 때만 맞은 일은 안 나옴', !J.near.some(n => A.some(x => x.id === n.id || (n.pro || []).some(p => x.s.includes(p)))));
/* 까닭: 자료(why)에 있으면 그 글이 모두 나오고, 하나도 없으면 '찾지 못했어요'를 정확히 한 번 말한다. 자료를 여기서 바로 읽는다. 화면까지 본 것은 tools/test_why.mjs */
  const rev9 = x => { const h = J.head[x.of]; return !!h && h[0] != null && h[1] != null && !!x.amt && (h[0] - h[1]) * x.amt < 0; };   /* 금액의 방향이 석 달의 방향과 거꾸로면 까닭이 아니다: 나오면 떨어진다 */
  const z = G.find(x => x.h === '까닭'), CA = J.why.filter(x => x.kind === 'cause' && ['rev', 'op'].includes(x.of) && J.head[x.of] && (x.fit == null || x.fit === 1) && !rev9(x)), nof = A.filter(x => /까닭은(?: 보고서에서)? 찾지 못했어요/.test(x.s)), hv = ['rev', 'op'].filter(k => J.head[k]), lack = hv.filter(k => !CA.some(x => x.of === k));
  T(`${c} 거꾸로인 까닭이 나옴`, !J.why.some(x => x.kind === 'cause' && rev9(x) && z?.a.some(y => y.id === x.id)));
  T(`${c} 있는 까닭이 안 나옴`, CA.every(x => z?.a.some(y => y.id === x.id && /[“ ]/.test(y.s) && y.s.length > 20))); T(`${c} 못 찾았다는 말 ${nof.length}번`, nof.length === (hv.length && lack.length ? 1 : 0)); if (CA.length) w++;
  for (const of of ['rev', 'op']) if (J.head[of]) { const h = J.head[of][0] - J.head[of][1], g = A.filter(x => { const l = U.lineOf(J, x.id); return l?.k === '부문' && l.of === of; }); T(`${c} 부문 설명이 거꾸로 ${of}`, g.every(x => /늘어난 곳/.test(x.s) === /줄어든 곳/.test(x.s) || /늘어난 곳/.test(x.s) === h > 0)); }
  const Q = U.jbAsks(J, []); q += Q.length; for (const x of Q) { T(`${c} 질문 ${x.q}`, /\?$/.test(x.q) && !BAD.test(x.q + JSON.stringify(x.ev)) && !NO.test(x.q) && x.src.length && x.src.every(s => x.docs[s[0]])); }
  T(c + ' 대본', U.scriptAid(J, [{id: 'rev', n: []}, {id: 'op', n: []}, {id: 'ni', n: []}]).every(x => !BAD.test(x.n.map(r => r.slice(0, 4).join('|')).join('|'))));
}
T('없는 장부', U.jbAsks(null, []).length === 0 && U.because(null, 'op') === null && U.answered(null, []).length === 0 && U.jbOf('없음') === null); globalThis.PROJB = {a: {q: '2026Q2'}, b: {q: '2026Q3'}}; T('다른 분기, 깨진 장부', U.jbOf('a') === null && U.jbOf('b') === null);
console.log(ok, '통과', bad, '떨어짐', `까닭 있는 곳 ${w}, 질문 ${q}개`, Math.round(performance.now() - t0), 'ms'); process.exit(bad ? 1 : 0);
