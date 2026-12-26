// 오늘 화면의 한 줄: 이 공시를 그 회사의 숫자에 견주면 얼마인지. 셈한 사실만 적고 좋다 나쁘다는 말하지 않는다. 시험: node tools/test_today.mjs
import {ltm} from './prowas.js';
import {again, cutNow} from './prosplit.js';
const FIN = /은행|증권|보험|금융|리츠|신탁/, LQ = '2026Q3';
const w = v => { const a = Math.abs(v), n = Math.round(a), j = Math.floor(n / 1e4), r = n % 1e4; return `${v < 0 ? '−' : ''}${a < 10 ? +a.toFixed(1) : `${j ? `${j.toLocaleString('ko-KR')}조${r ? ' ' : ''}` : ''}${r || !j ? r.toLocaleString('ko-KR') : ''}`}${j && !r ? '' : '억'}`; };
const times = x => (x >= 10 ? `${Math.round(x).toLocaleString('ko-KR')}배` : x >= 1.95 ? `${x.toFixed(1)}배` : `${x >= .1 ? Math.round(x * 100) : (x * 100).toFixed(1)}%`);
const yrs = (a, b) => (a && b && b > a ? (Date.UTC(+b.slice(0, 4), +b.slice(4, 6) - 1, +b.slice(6)) - Date.UTC(+a.slice(0, 4), +a.slice(4, 6) - 1, +a.slice(6))) / 864e5 / 365 : 0);
/* 회사의 지금 숫자 (억 원) */
export function nums(P, t) {
  const o = P.co[t], i = P.Q.indexOf(LQ) - o?.[6], r = o?.[7]?.[i], g = k => (r ? r[P.cols.indexOf(k)] : null); if (!r) return null;
  const D = {}; o[7].forEach((x, j) => { D[P.Q[o[6] + j]] = Object.fromEntries(P.cols.map((k, n) => [k, x ? x[n] : null])); });
  return {cash: g('cash'), eq: g('eq'), cl: g('cl'), rev: FIN.test(o[2]) || P.ins?.[t] || cutNow(P, t) && !again(P, t) ? null : ltm(P, t, D, LQ, 'rev'), ni: ltm(P, t, D, LQ, 'ni'), op: ltm(P, t, D, LQ, 'op')};
}
/* r = today.js 의 한 줄, k 는 갈래. 자회사의 일이면 말하지 않는다 */
export function factOf(P, r) {
  const e = r[6], k = r[3], n = nums(P, r[0]); if (!n || r[4] & 1) return ''; const a = e?.[0] > 0 ? e[0] / 1e8 : null, fin = FIN.test(P.co[r[0]][2]), rate = e?.[1];
  const cash = lead => (a >= 1 && n.cash > 1 && !fin ? `${lead ? `${lead} ` : ''}가진 현금 ${w(n.cash)}의 ${times(a / n.cash)}` : '');
  const debt = () => { const z = P.owe?.[r[0]]; return z ? `가진 현금과 단기 금융자산 ${w(z[0])}, 1년 안에 갚을 빚 ${w(z[1])}` : n.cash > 0 && n.cl > 0 ? `가진 현금 ${w(n.cash)}, 유동부채 ${w(n.cl)}` : ''; };
  if (k === 'con') { const y = yrs(e?.[5], e?.[6]); if (e?.[6] && yrs(r[1], e[6]) * 365 <= 31) return `계약 기간은 ${e[6].slice(0, 4)}년 ${+e[6].slice(4, 6)}월 ${+e[6].slice(6)}일까지예요`; if (a && n.rev > 0 && y >= 1.3) return `기간 ${+y.toFixed(1)}년. 고르게 나누면 한 해 ${w(a / y)}, 최근 1년 매출 ${w(n.rev)}의 ${times(a / y / n.rev)}`; return a && n.rev > 0 ? `최근 1년 매출 ${w(n.rev)}의 ${times(a / n.rev)}` : ''; }
  if (k === 'end') return a && n.rev > 0 ? `최근 1년 매출 ${w(n.rev)}의 ${times(a / n.rev)}` : '';
  if (['fac', 'acq', 'lend', 'guar', 'cbback', 'buy', 'loss'].includes(k)) return cash();
  if (['paid', 'cb', 'bw', 'eb', 'coco'].includes(k)) return cash('들어올 돈은');
  if (k === 'disp') return cash('받을 돈은');
  if (k === 'div') return a && n.ni > 0 ? `최근 1년 순이익 ${w(n.ni)}의 ${times(a / n.ni)}` : '';
  if (k === 'law') return a && n.eq > 0 && !/자기자본/.test(e[9] || '') ? `자본총계 ${w(n.eq)}의 ${times(a / n.eq)}` : cash();
  if (k === 'reorg' || k === 'miss') return debt();
  if (k === 'red') return n.eq != null ? `자본총계 ${w(n.eq)}${n.ni < 0 ? `, 최근 1년 순손실 ${w(-n.ni)}` : ''}` : '';
  if (k === 'stop') return a && n.rev > 0 && rate == null ? `최근 1년 매출 ${w(n.rev)}의 ${times(a / n.rev)}` : '';
  if (k === 'fraud') return a && n.eq > 0 && !/자기자본/.test(e[9] || '') ? `자본총계 ${w(n.eq)}의 ${times(a / n.eq)}` : '';
  return '';
}
