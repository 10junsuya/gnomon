// 오늘 화면의 한 줄: 이 공시를 그 회사의 숫자에 견주면 얼마인지. 셈한 사실만 적고 좋다 나쁘다는 말하지 않는다. 시험: node tools/test_today.mjs
import {ltm} from './prowas.js';
import {again, cutNow} from './prosplit.js';
import LIQ from './liq.json' with {type: 'json'};
const FIN = /은행|증권|보험|금융|리츠|신탁/, LQ = '2026Q3';
const w = v => { const a = Math.abs(v), n = Math.round(a), j = Math.floor(n / 1e4), r = n % 1e4; return `${v < 0 ? '−' : ''}${a < 10 ? +a.toFixed(1) : `${j ? `${j.toLocaleString('ko-KR')}조${r ? ' ' : ''}` : ''}${r || !j ? r.toLocaleString('ko-KR') : ''}`}${j && !r ? '' : '억'}`; };
const times = x => (x >= 10 ? `${Math.round(x).toLocaleString('ko-KR')}배` : x >= 1.95 ? `${x.toFixed(1)}배` : `${x >= .1 ? Math.round(x * 100) : (x * 100).toFixed(1)}%`);
const yrs = (a, b) => (a && b && b > a ? (Date.UTC(+b.slice(0, 4), +b.slice(4, 6) - 1, +b.slice(6)) - Date.UTC(+a.slice(0, 4), +a.slice(4, 6) - 1, +a.slice(6))) / 864e5 / 365 : 0);
/* 회사의 지금 숫자 (억 원) */
export function nums(P, t) {
  const o = P.co[t], i = P.Q.indexOf(LQ) - o?.[6], r = o?.[7]?.[i], g = k => (r ? r[P.cols.indexOf(k)] : null); if (!r) return null;
  const D = {}; o[7].forEach((x, j) => { D[P.Q[o[6] + j]] = Object.fromEntries(P.cols.map((k, n) => [k, x ? x[n] : null])); });
  return {cash: g('cash'), eq: g('eq'), cl: g('cl'), rev: FIN.test(o[2]) || P.ins?.[t] || (z => z && z.k !== 'in' && !again(P, t))(cutNow(P, t)) ? null : ltm(P, t, D, LQ, 'rev'), ni: ltm(P, t, D, LQ, 'ni'), op: ltm(P, t, D, LQ, 'op')};
}
/* r = today.js 의 한 줄, k 는 갈래. 자회사의 일이면 말하지 않는다 */
export function factOf(P, r) {
  const e = r[6], k = r[3], n = nums(P, r[0]); if (!n || r[4] & 1) return ''; const a = e?.[0] > 0 ? e[0] / 1e8 : null, fin = FIN.test(P.co[r[0]][2]), rate = e?.[1];
  if (r[4] & 2 && k !== 'con' && k !== 'end' && !(e?.[7] && e[0] && e[7] !== e[0])) return '';   // 금액은 그대로 두고 날짜나 조건만 고친 공시. 예전 금액을 지금 현금에 견주면 새 돈이 오가는 것처럼 읽힌다 (젠큐릭스)
  const L = LIQ[r[0]], cash = lead => (a >= 1 && L > 1 && !fin ? `${lead ? `${lead} ` : ''}가진 현금과 단기 금융자산 ${w(L)}의 ${times(a / L)}` : '');   // 예금과 단기 금융상품까지. 모르면 말하지 않는다
  const debt = () => { const z = P.owe?.[r[0]]; return z ? `가진 현금과 단기 금융자산 ${w(z[0])}, 1년 안에 갚을 빚 ${z[6] ? '적어도 ' : ''}${w(z[1])}` : L > 0 && n.cl > 0 ? `가진 현금과 단기 금융자산 ${w(L)}, 1년 안에 치를 돈(유동부채) ${w(n.cl)}` : ''; };
  if (k === 'con') { const y = yrs(e?.[5], e?.[6]); if (e?.[6] && yrs(r[1], e[6]) * 365 <= 31) return `계약 기간은 ${e[6].slice(0, 4)}년 ${+e[6].slice(4, 6)}월 ${+e[6].slice(6)}일까지예요`; if (a && n.rev > 0 && y >= 1.3) return `기간 ${+y.toFixed(1)}년. 고르게 나누면 한 해 ${w(a / y)}, 최근 1년 매출 ${w(n.rev)}의 ${times(a / y / n.rev)}`; return a && n.rev > 0 ? `최근 1년 매출 ${w(n.rev)}의 ${times(a / n.rev)}` : ''; }
  if (k === 'end') return a && n.rev > 0 ? `최근 1년 매출 ${w(n.rev)}의 ${times(a / n.rev)}` : '';
  if (k === 'cbback' && /되팔기|매도|재매각/.test(e?.[2] || '')) return cash('받을 돈은');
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
/* 한 회사의 여러 공시 가운데 늘 맨 앞에 세울 일: 회생, 부도, 원리금 미지급, 횡령, 매매거래 정지, 상장폐지. 기각이나 해제, 우려 안내, 자회사의 일, 거둬들인 것은 아니다. 2 새 공시, 1 고친 공시 */
export function grave(k, flag, title) {
  const t = String(title || '').replace(/\s/g, ''); if (flag & 5 || /기각|종결|피보증|출자법인|해제|해소|취하|제외|미진행|미지정|우려|예고|이의신청기간/.test(t) || !['reorg', 'miss', 'fraud', 'halt', 'mgmt', 'late'].includes(k)) return 0;
  const hit = k === 'fraud' || (k === 'reorg' || k === 'miss' ? /회생|파산|미지급|부도|관리절차|기한이익/.test(t) : k === 'late' ? false : /상장폐지|실질심사|회생|파산|부도|횡령|투자자보호|감사의견/.test(t) || /매매거래정지$/.test(t));
  return hit ? (flag & 10 ? 1 : 2) : 0;
}
export const score = r => r[7]?.[0] ?? -3;
/* 묶음마다 [차례 값, 보일 줄부터 세운 공시들, 급한 일인가]. byCo 면 회사마다 한 묶음, 아니면 갈래마다. 급한 일은 원문을 못 읽었어도 앞에 서고, 그 밖에는 원문을 읽은 줄을 앞에 보인다 */
const ten = r => (r[6]?.[1] >= 10 && !['perf', 'rep', 'x'].includes(r[3]) ? 1 : 0);   // 한 회사에 여럿이면 10% 넘는 것이 앞에 (동원모빌리티: 보증 101억보다 483억), 그 가운데서는 금액이 큰 것 (앱튼 117억보다 200억)
export function packs(L, byCo, T) {
  const m = new Map(), g = r => grave(r[3], r[4], T.T[r[5]]); L.forEach(r => { const k = byCo ? r[0] : r[0] + r[3] + (r[4] & 1 ? 's' : '') + (r[3] === 'x' ? r[5] : ''); m.has(k) ? m.get(k).push(r) : m.set(k, [r]); });
  return [...m.values()].map(a => { const L = [...a].sort((x, y) => g(y) - g(x) || (g(x) && x[1] !== y[1] ? (x[1] < y[1] ? 1 : -1) : 0) || ten(y) - ten(x) || (ten(x) ? (y[6]?.[0] || 0) - (x[6]?.[0] || 0) : 0) || score(y) - score(x) || (x[2] < y[2] ? 1 : -1)), q = g(L[0]) || L[0][6]?.[2] ? 0 : Math.max(0, L.findIndex(r => r[6]?.[2])); return [Math.max(...a.map(score)), [L[q], ...L.filter((_, i) => i !== q)], g(L[0])]; }).sort((a, b) => (byCo ? 0 : b[2] - a[2]) || b[0] - a[0] || (a[1][0][2] < b[1][0][2] ? 1 : -1));
}
/* 고친 공급계약이 '바뀐' 것인지 '끝난' 것인지. 회사가 적은 까닭에 끝남, 만료, 정산이 있고 끝나는 날이 공시한 날 언저리이거나 지났을 때만 끝난 계약이라고 한다 (캐스텍코리아, 엑시큐어하이트론) */
export function closed(r) {
  const e = r[6], w = String(e?.[11] || '').replace(/\s/g, ''); if (r[3] !== 'con' || !(r[4] & 2) || !w || /연장|유보|수정계약|변경계약|종료일(?!.*(?:이행|정산))|예정/.test(w)) return ''; const end = e[6] || '', near = end && end <= String(+r[1].slice(0, 4) + (r[1] > r[1].slice(0, 4) + '1224' ? 1 : 0)) + (r[1].slice(4) > '1224' ? '0107' : String(+r[1].slice(4) + 7).padStart(4, '0'));
  return /종료통보|해지통보|중도종료|중도해지|타절/.test(w) ? '끝내기로 한 계약' : near && /계약(?:기간|이행)?(?:의)?(?:종료|만료|완료)|공사(?:종료|완료|준공)|공급(?:계약)?(?:종료|완료)|기간(?:종료|만료)|납품완료|정산|이행완료|준공/.test(w) ? '끝난 계약' : '';
}
/* '로'와 '으로' */
export const to = s => { const c = String(s).replace(/\([^)]*\)$/, '').trim().at(-1)?.charCodeAt(0), b = c >= 0xac00 && c <= 0xd7a3 ? (c - 0xac00) % 28 : 0; return s + (b && b !== 8 ? '으로' : '로'); };
