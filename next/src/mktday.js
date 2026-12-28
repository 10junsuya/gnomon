// 다가오는 날과 거래소 글의 한 문장. 오늘, 공시, 개요, 회사의 처지가 같이 쓴다. 자료는 mktdate.json (tools/mktdate.py: 거래소 안내 본문에서 읽은 날짜와 결과)과 공시 줄(evx)의 끝나는 날
//   saidOf(접수번호) → 거래소 글의 한 문장 또는 ''    marks(t) → [{d, z 끝, w 무슨 날, s 문장, no, k}] 다가올 거래소 날    comeOf(t, X) → 공시 줄까지 더한 다가올 날, 날짜 차례    firstDay(t, X) → 개요에 적을 하나
// 시험: node tools/test_mktday.mjs
import M from './mktdate.json' with {type: 'json'}; import {recOf, isGift} from './evmore.js';
import MG from './mergedate.json' with {type: 'json'};
import {stops} from './nowbig.js';
import {alive, leftOf, partOf, unkOf} from './live.js';
export const ASOF = M.asof; export const saidOf = no => M.no[no] || '', hurtOf = no => M.hurt?.[no] || '';
export const md = (d, b = ASOF) => `${d.slice(0, 4) === b.slice(0, 4) ? '' : `${d.slice(0, 4)}년 `}${+d.slice(4, 6)}월 ${+d.slice(6, 8)}일`;
const ms = d => Date.UTC(+d.slice(0, 4), +d.slice(4, 6) - 1, +d.slice(6, 8)); export const left = d => Math.round((ms(d) - ms(ASOF)) / 864e5);
export const LAW = ['liq', 'dec', 'sub', 'imp', 'stop'];
export const marks = t => (M.up[t] || []).map(([k, a, z, no, w, d]) => ({k, d: a, z, no, w: k === 'liq' ? '정리매매' : w, on: d, s: k === 'liq' ? `정리매매가 ${md(a)}부터 ${md(z, a)}까지예요.` : `${md(a)}, ${w}${/기$/.test(w) ? '예요' : '이에요'}.`}));
export const liqOf = t => marks(t).find(x => x.k === 'liq') || null;
/* 공시 줄에서: 이 갈래의 끝나는 날이 무슨 날인가. [무슨 날, 급한 차례] */
const DAY = {burn: ['자기 주식을 없애는 날', 1], paid: ['새 주식 값이 들어오는 날', 1], cb: ['사채 만기', 5], raise: ['돈이 들어오는 날', 2], merge: ['합치거나 나누는 날', 1], free: ['새 주식이 상장되는 날', 1], red: ['새 주식이 상장되는 날', 1], ma: ['지분을 넘겨받는 날', 2], sell: ['지분을 넘기는 날', 2], div: ['배당금을 주는 날', 2], buy: ['자기 주식 사기가 끝나는 날', 3], give: ['자기 주식 넘기기가 끝나는 날', 3], inv: ['투자가 끝나는 날', 4], con: ['계약이 끝나는 날', 4], guar: ['보증이 끝나는 날', 6]};
const dname = i => (isGift(i.no) ? '자기 주식을 돈 없이 받기로 한 마지막 날' : DAY[i.ty][0]);
export const dayName = ty => DAY[ty]?.[0] || '';
/* 사채는 끝나는 날이 만기라서, 돈이 들어오는 날은 원문 칸에서 따로 읽는다 (알지노믹스 2027년 1월 20일) */
export const payOf = i => { if (i.ty !== 'cb' || i.off || !alive(i.no)) return ''; const m = /(\d{4})[년.-] ?(\d{1,2})[월.-] ?(\d{1,2})/.exec((i.raw || []).find(x => x[0] === '납입일')?.[1] || ''), d = m ? m[1] + m[2].padStart(2, '0') + m[3].padStart(2, '0') : ''; return d >= ASOF ? d : ''; };
/* 합병, 주식교환, 분할, 감자에서 주주가 움직여야 하는 날과 매매가 멈추는 날, 상장이 폐지되는 날 (tools/mergedate.py) */
export const mgOf = (t, X) => (MG.co[t] || []).filter(z => z[0] >= ASOF && alive(z[3]) && !(X || []).some(i => i.off && (i.no === z[3] || (i.fix || []).some(f => f[1] === z[3])))).map(([d, z, w, no, r]) => ({k: 'mg', d, z, no, w, r, amt: 0}));
/* 멈춘 생산을 다시 시작할 날, 영업정지와 입찰 제한이 끝나는 날. 법원이 멈춰 둔 처분은 뺀다 (동국제강 1월 10일, 한컴라이프케어 2월 26일) */
export const stopEnd = t => stops(t).filter(x => ['now', 'next'].includes(x.st) && !x.re && x.e > ASOF && alive(x.no)).map(x => ({k: 'reop', d: x.e, no: x.no, r: 1, amt: 0, w: `${x.sub ? `자회사 ${x.sub === '자회사' ? '' : `${x.sub}의 `}` : ''}${x.k === 'bid' ? '공공 입찰 제한이 끝나는 날' : x.k === 'make' ? '생산을 다시 시작하는 날로 적은 날' : x.k === 'sell' ? '영업정지가 끝나는 날' : '거래를 다시 여는 날로 적은 날'}`, x: x.k === 'make' ? x.w : ''}));
export function comeOf(t, X) { return [...stopEnd(t), ...mgOf(t, X), ...(X || []).filter(i => recOf(i) >= ASOF).map(i => ({k: 'rec', d: recOf(i), no: i.no, w: '배당 기준일(이날 주주로 적혀 있어야 배당을 받는 날)', r: 2, i, amt: 0})), ...(X || []).filter(payOf).map(i => ({k: 'pay', d: payOf(i), no: i.no, w: `${i.sub ? `자회사${i.sub === '자회사' ? '' : ` ${i.sub}`}의 ` : ''}사채 돈이 들어오는 날`, r: i.sub ? 2 : 1, i, amt: i.amt || 0})), ...marks(t).map(x => ({...x, r: x.k === 'liq' || x.k === 'stop' ? 0 : 1})), ...(X || []).filter(i => i.end && i.end >= ASOF && DAY[i.ty] && !i.off && alive(i.no)).map(i => ({k: i.ty, d: i.end, no: i.no, w: i.sub ? `자회사${i.sub === '자회사' ? '' : ` ${i.sub}`}의 ${dname(i)}` : dname(i) + (unkOf(i.no) ? ' (처음 낸 금액)' : ''), r: DAY[i.ty][1] + (i.sub ? 1 : 0), i, amt: partOf(i.no) ? 0 : leftOf(i.no) ?? (i.amt || 0), left: leftOf(i.no) != null}))].sort((a, b) => (a.d < b.d ? -1 : a.d > b.d ? 1 : a.r - b.r)); }
/* 보고서 내는 날: 사업보고서는 결산 뒤 90일, 분기와 반기보고서는 45일. o 는 prokr 의 회사 줄 */
import FD from './filed.json' with {type: 'json'};   // 마감 전에 이미 낸 보고서 (tools/filed.py)
export const due = (o, asof = ASOF, t = '') => { const fm = +o[4] || 12, y = +asof.slice(0, 4), out = []; for (let i = -4; i < 6; i++) { const e = new Date(Date.UTC(y, fm + i * 3, 0)), z = ((i % 4) + 4) % 4, x = new Date(+e + (z ? 45 : 90) * 864e5); while ([0, 6].includes(x.getUTCDay())) x.setUTCDate(x.getUTCDate() + 1); const d = x.toISOString().slice(0, 10).replace(/-/g, ''); if (d > asof && !(FD[t] && e.toISOString().slice(0, 7).replace('-', '') <= FD[t])) out.push([d, ['사업보고서', '1분기보고서', '반기보고서', '3분기보고서'][z]]); } return out[0]; };
/* 넉 달 안의 것 가운데 급한 갈래에서 가장 이른 날. 계약과 투자가 끝나는 날은 다른 것이 없을 때만 */
export function firstDay(t, X, co, won = v => v) {
  /* 계약, 투자, 보증, 사채가 끝나는 날은 투자자가 기다리는 날이 아니라 공시 탭에만 둔다. 자기 주식 기간의 끝은 다른 날이 없을 때만 */
  const L = comeOf(t, X).filter(x => left(x.d) <= 120), A = L.filter(x => x.r <= 2), x = A.find(z => z.r === 0) || A[0] || L.find(z => z.r === 3), n = L.length - 1, T = i => i && (['ma', 'sell', 'merge'].includes(i.ty) ? (i.t.length > 34 ? `${i.t.slice(0, 33)}…` : i.t) : '');
  const more = n > 0 ? ' 다른 날은 공시 탭의 ‘다가올 날짜’에 있어요.' : '';
  if (x) return {id: `day${x.no}`, no: x.no, s: (x.k === 'liq' ? (x.d > ASOF ? `${md(x.d)}에 정리매매가 시작돼요. 끝나는 날은 ${md(x.z, x.d)}이에요.` : `${md(x.z)}에 정리매매가 끝나요.`) : `${md(x.d)}, ${x.w}${/기$/.test(x.w) ? '예요' : '이에요'}${x.i ? [T(x.i), x.amt && won(x.amt)].filter(Boolean).join(', ').replace(/^(.+)$/, ' ($1)') : ''}.`) + more};
  const e = co && due(co, ASOF, t); return e ? {id: 'due', s: `${md(e[0])}, ${e[1]}를 내야 하는 마지막 날이에요.${L.length ? more : ''}`} : null;
}
