// 회사 자료(fact)의 계약과 투자를 지금 값으로: 고쳐 낸 공시의 금액과 끝나는 날로 바꾸고(dealfix.json, tools/dealfix.py), 해지되거나 거둬들인 것은 살아 있지 않은 것으로(live.js). 질문과 대본이 쓴다
import J from './dealfix.json' with {type: 'json'};
import {alive, wasOf, wasSay} from './live';
/* 처음 금액(억)과, 바뀐 날과 지금 금액을 말하는 문장 (앞에 한 칸). d 는 fact 의 계약이나 투자 한 줄 */
export const firstOf = d => { const w = wasOf(d.no); return w?.a0 && !w.k && Math.abs(d.a / 1e8 - w.a) <= Math.max(.1, w.a * .01) ? w.a0 : d.a / 1e8; };
export const wasMore = (d, m) => { const w = wasOf(d.no), S = w && (!w.a0 || w.k || firstOf(d) !== d.a / 1e8) ? wasSay(d.no, d.k, m) : []; return S.length ? ` ${S.join(' ')}` : ''; };
const X = J.fix;
/* 7월 뒤에 맺은, 매출의 10%를 넘는 계약의 [수, 합 억 원]. 둘 이상일 때만 */
export const manyOf = t => J.many[t] || null;
const M = new WeakMap(), one = d => { const z = X[d.no], n = z ? {...d, no: z[0], ...(z[2] && d.a ? {a: z[2], ...(d.p > 0 ? {p: +(d.p * z[2] / d.a).toFixed(2)} : {})} : {}), ...(z[3] ? {e: z[3]} : {})} : d; return n.live && n.k !== 'end' && !(alive(d.no) && alive(n.no)) ? {...n, live: 0} : n; };
export function fresh(f) { if (!f?.deal?.length) return f; if (!M.has(f)) { const L = f.deal.map(one); M.set(f, L.every((d, i) => d === f.deal[i]) ? f : {...f, deal: L}); } return M.get(f); }
/* 손으로 쓴 글의 '12월에만 네 건, 7,998억 원'은 쓴 날까지의 셈이다. 공시 줄에서 그달의 공급계약을 다시 세어, 더 나왔으면 그날까지라고 적고 지금 수와 합을 덧붙인다 (LIG디펜스앤에어로스페이스: 네 건 → 여섯 건, 1조 1,265억 원) */
const HN = ['', '한', '두', '세', '네', '다섯', '여섯', '일곱', '여덟', '아홉', '열'];
export function monthFix(t, s, tail = 0) {
  const m = /(1?\d)월에만 (한|두|세|네|다섯|여섯|일곱|여덟|아홉|열|\d+) ?건/.exec(String(s || '')); if (!m) return s; const n = HN.indexOf(m[2]) > 0 ? HN.indexOf(m[2]) : +m[2], ym = `2026${m[1].padStart(2, '0')}`, L = (globalThis.PROEVX?.[t]?.i || []).filter(i => i.ty === 'con' && !i.off && !i.old && i.amt && i.d.startsWith(ym)).sort((a, b) => (a.d + a.no < b.d + b.no ? -1 : 1)); if (!(L.length > n)) return s;
  const e = Math.round(L.reduce((x, i) => x + i.amt, 0) / 1e8), w = `${e >= 1e4 ? `${Math.floor(e / 1e4)}조 ` : ''}${(e % 1e4).toLocaleString('ko-KR')}억 원`; return `${s.replace(m[0], `${+m[1]}월 ${+L[n - 1].d.slice(6)}일까지 ${m[2]} 건`)}${tail ? ` 그 뒤에 나온 것까지 ${+m[1]}월에 맺은 계약은 모두 ${L.length}건, ${w}이에요.` : ''}`;
}
