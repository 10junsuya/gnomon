/* 같은 뜻의 숫자를 두 화면이 다르게 말하나. 회사마다 개요, 질문, 대본의 글에서 '이름 + 금액'을 뽑아, 이름과 때가 같은데 금액이 반올림 폭 밖으로 다른 것을 모두 센다.  node tools/test_cross.mjs <묶음 파일> [-v] */
import path from 'path'; const V = process.argv.includes('-v'), F = path.resolve(process.argv[2]); process.argv = [process.argv[0], process.argv[1], F, '000000']; const {ctxOf, P, L, ld} = await import('./test_ir.mjs'); const {bigSay, oweSay} = await import('../src/pronote.js'); const {niWhere, opWhere} = await import('../src/proopw.js');
const AM = '(−?(?:[\\d,.]+조(?: [\\d,]+억)?|[\\d,.]+억(?: [\\d,]+[만천])?(?:만)?|[\\d,]+만))(?: ?원)?', val = s => { const n = s.startsWith('−') ? -1 : 1, t = s.replace('−', ''), m = /^(?:([\d,.]+)조)?(?: ?([\d,.]+)억)?$/.exec(t); const h = /^([\d,]+)억 ([\d,]+)(천?)만$/.exec(t); if (h) return [n * (+h[1].replace(/,/g, '') + +h[2].replace(/,/g, '') * (h[3] ? 1e3 : 1) / 1e4), .1]; if (/만$/.test(t)) return [n * parseFloat(t.replace(/,/g, '')) / 1e4, 1e-4]; const j = m?.[1], e = m?.[2], w = z => z ? (z.includes('.') ? 10 ** -(z.split('.')[1].length) : 1) : 0; return [n * ((j ? parseFloat(j.replace(/,/g, '')) * 1e4 : 0) + (e ? parseFloat(e.replace(/,/g, '')) : 0)), e ? w(e) : w(j) * 1e4]; };
/* [이름, 개요의 꼴, 질문과 대본의 꼴]. 꼴의 첫 묶음이 금액 */
const T = [
  ['갚을 빚', new RegExp(`1년 안에 갚을 (?:차입금과 사채|(?:단기|유동)금융부채)는 (?:적어도 )?${AM}`), new RegExp(`1년 안에 갚을 (?:차입금과 사채|(?:단기|유동)?금융부채|빚)[은는] (?:적어도 )?${AM}`)],
  ['바로 쓸 돈', new RegExp(`현금과 단기 금융자산은 ${AM}`), new RegExp(`(?:바로 쓸 돈|현금과 단기 금융자산)은 ${AM}인데`)],
  ['과징금', new RegExp(`과징금 ${AM}`), new RegExp(`과징금 ${AM}`)],
  ['매출', new RegExp(`^매출[은이] (?:1년 전 \\S+ \\S+에서 )?${AM}(?:으로|이)`), new RegExp(`(?:3분기|이번 분기|이번 석 달) 매출은 ${AM}`)],
  ['영업이익', new RegExp(`^영업(?:이익|손실)[은이] 1년 전 .*?에서 ${AM}(?:으로|이)`), new RegExp(`영업(?:이익|손실)[은이] 1년 전 ${AM.replace('(−', '(?:−')}에서 ${AM}(?:으로|로)`), /보조금/],
  ['순이익', new RegExp(`^순(?:이익|손실)[은이] 1년 전 .*?에서 ${AM}(?:으로|이)`), new RegExp(`순(?:이익|손실)[은이] 1년 전 ${AM.replace('(−', '(?:−')}에서 ${AM}(?:으로|로)`)],
];
const st = {}, bad = [];
for (const t of Object.keys(P.co).filter(c => P.co[c][7])) {
  const x = ctxOf(t), J = ld('jb', 'PROJB', t), A = ld('ask', 'PROASK', t), E = ld('evx', 'PROEVX', t), one = ld('one', 'PROONE', t), D = x.D; let O = [], Q = [];
  try { O = L.delta.delta({P, t, D, X: E?.i, one, W: J?.opw, N: J?.niw}).flatMap(g => g.a).map(a => a.s).concat((J?.tie || []).map(z => z.say || ''), oweSay(P, t) || []); } catch (e) { bad.push([t, '개요가 깨짐', String(e).slice(0, 90)]); }
  try { Q = L.ask.asks({P, t, D, f: x.f || {}, A, J}).concat(L.ask.bigAsks(t, '2026Q3', P, D)).map(z => z.q); const S = L.script({P, t, D, f: x.f || {}, A, J, X: E?.i}); (S?.length ? S : S?.s || []).forEach(z => (z.s || []).forEach(q => typeof q === 'string' && Q.push(q))); } catch (e) { bad.push([t, '질문이나 대본이 깨짐', String(e).slice(0, 90)]); }
  const near = (a, b) => Math.abs(Math.abs(a[0]) - Math.abs(b[0])) <= Math.max(a[1], b[1]) * .51 + .051;
  for (const [n, ra, rb, skip] of T) { const a = O.map(s => ra.exec(s)).filter(Boolean).map(m => val(m[1])), b = Q.filter(s => !skip?.test(s)).map(s => rb.exec(s.replace(/ 원/g, ' 원'))).filter(Boolean).map(m => val(m[1])); if (!a.length || !b.length) continue; (st[n] ??= [0, 0])[0]++; const miss = b.find(z => !a.some(y => near(y, z))); if (miss) { st[n][1]++; bad.push([t, n, '개요', a.map(z => z[0]).join('/'), '질문이나 대본', b.map(z => z[0]).join('/'), Q.find(s => rb.test(s))?.slice(0, 90)]); } }
  /* 환율: 개요의 묶음 안 합과 질문의 묶음 안 합 */
  const Z = L.ask.fitOf(t)?.s, fx = J?.niw?.i?.find(z => Z && z[0] === `${Z[2]} 안의 환율 이익과 손실`) || (Z && J?.niw?.fx?.[Z[2]] ? [Z[2], ...J.niw.fx[Z[2]]] : null); if (Z && /환율로 난/.test(Z[0])) { (st['환율'] ??= [0, 0, 0])[0]++; if (fx) { st['환율'][2]++; if (Math.abs(Math.abs(fx[1]) - Z[1]) > .11) { st['환율'][1]++; bad.push([t, '환율', fx.slice(0, 3), Z]); } } }
}
console.log('두 화면이 같이 말한 회사 / 다른 곳', JSON.stringify(st), '떨어짐', bad.length); bad.slice(0, V ? 200 : 14).forEach(b => console.log(...b)); process.exit(bad.length ? 1 : 0);
