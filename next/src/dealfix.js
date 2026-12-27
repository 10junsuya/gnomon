// 회사 자료(fact)의 계약과 투자를 지금 값으로: 고쳐 낸 공시의 금액과 끝나는 날로 바꾸고(dealfix.json, tools/dealfix.py), 해지되거나 거둬들인 것은 살아 있지 않은 것으로(live.js). 질문과 대본이 쓴다
import J from './dealfix.json' with {type: 'json'};
import {alive} from './live';
const X = J.fix;
/* 7월 뒤에 맺은, 매출의 10%를 넘는 계약의 [수, 합 억 원]. 둘 이상일 때만 */
export const manyOf = t => J.many[t] || null;
const M = new WeakMap(), one = d => { const z = X[d.no], n = z ? {...d, no: z[0], ...(z[2] && d.a ? {a: z[2], ...(d.p > 0 ? {p: +(d.p * z[2] / d.a).toFixed(2)} : {})} : {}), ...(z[3] ? {e: z[3]} : {})} : d; return n.live && n.k !== 'end' && !(alive(d.no) && alive(n.no)) ? {...n, live: 0} : n; };
export function fresh(f) { if (!f?.deal?.length) return f; if (!M.has(f)) { const L = f.deal.map(one); M.set(f, L.every((d, i) => d === f.deal[i]) ? f : {...f, deal: L}); } return M.get(f); }
