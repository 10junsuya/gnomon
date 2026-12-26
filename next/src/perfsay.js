// 원문을 아직 못 받은 실적 공시에, 그 뒤에 나온 정기보고서의 숫자를 대신 적는다. 공시에 적힌 값이 아니라 보고서의 값이라고 꼭 밝힌다. 시험: node tools/test_perfsay.mjs
import {year4, ago4, agoRaw, noAgo, mix} from './prowas.js';
const NM = {rev: '매출', op: '영업이익', ni: '순이익'}, K = ['rev', 'op', 'ni'];
const w = v => { const a = Math.abs(v), n = Math.round(a), j = Math.floor(n / 1e4), r = n % 1e4; return `${v < 0 ? '−' : ''}${a < 10 ? +a.toFixed(1) : `${j ? `${j.toLocaleString('ko-KR')}조${r ? ' ' : ''}` : ''}${r || !j ? r.toLocaleString('ko-KR') : ''}`}${j && !r ? '' : '억'}`; };
const row = (P, t, q) => { const o = P.co[t], r = o?.[7]?.[P.Q.indexOf(q) - o[6]]; return r ? Object.fromEntries(P.cols.map((k, i) => [k, r[i]])) : null; };
const four = (P, t, y) => { const R = [1, 2, 3, 4].map(n => row(P, t, `${y}Q${n}`)); return Object.fromEntries(K.map(k => [k, year4(P, t, `${y}Q4`, k, R.every(r => r?.[k] != null) ? R.reduce((s, r) => s + r[k], 0) : null)])); };
const line = (a, b) => { const p = K.filter(k => a?.[k] != null).map(k => `${NM[k]} ${w(a[k])}${b?.[k] != null ? ` (1년 전 ${w(b[k])})` : ''}`); return p.length > 1 ? p.join(', ') : ''; };
/* 며칠에 낸 실적 공시가 어느 때의 것인가. 석 달: 분기가 끝나고 50일 안(4분기는 90일 안)에 낸 것만. 한 해(30% 변동): 1~3월에 낸 것만 */
export function whenOf(d, title) {
  const y = +d.slice(0, 4), m = +d.slice(4, 6), day = +d.slice(6);
  if (/손익.*변동/.test(title)) return m <= 3 ? {y: y - 1} : null; if (!/잠정 ?실적/.test(title)) return null;
  if (m <= 3) return {q: `${y - 1}Q4`}; const n = Math.floor((m - 1) / 3), late = (m - 1) % 3 * 30 + day; return late <= 50 ? {q: `${y}Q${n}`} : null;
}
/* 한 줄. 자회사의 실적, 결산 달이 다르거나 돈이 다른 곳, 연결과 별도가 엇갈리는 것, 달마다 실적을 내는 곳(many)은 말하지 않는다 */
export function perfSay(P, t, d, title, {sub, many} = {}) {
  const o = P?.co?.[t]; if (!o || sub || many || P.fy?.[t] || P.cur?.[t] || /전망|자회사/.test(title)) return ''; const z = whenOf(d, title); if (!z) return '';
  if (/별도 잠정/.test(title) && o[3] === '연결' || /연결 잠정/.test(title) && o[3] !== '연결' || P.bas?.[t] || P.own?.includes(t)) return '';
  if (z.y) { const a = four(P, t, z.y), b = ago4(P, t, `${z.y}Q4`, four(P, t, z.y - 1)), s = line(a, b); return s && `${z.y}년 사업보고서로는 ${s}`; }
  const a = row(P, t, z.q), y = `${+z.q.slice(0, 4) - 1}${z.q.slice(4)}`, b = noAgo(P, t, z.q) ? null : mix(row(P, t, y), agoRaw(P, t, z.q)), s = line(a, b); return s && (z.q[5] === '4' ? `${z.q.slice(0, 4)}년 사업보고서로 셈한 4분기는 ${s}` : `${z.q.slice(0, 4)}년 ${z.q[5] === '2' ? '반기' : `${z.q[5]}분기`} 보고서로는${z.q[5] === '2' ? ' 2분기' : ''} ${s}`);
}
/* 한 해에 같은 실적 공시를 여섯 번 넘게 내면 달마다 내는 곳이다 */
export const manyOf = (L, d) => L.filter(i => i.ty === 'perf' && /잠정/.test(i.t || '') && !i.old && !i.fix && i.d.slice(0, 4) === d.slice(0, 4)).length > 6;
