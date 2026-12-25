// 회사가 지난해 값을 다시 적었을 때 무엇과 견줄지. 흐름(옛 칸)은 그대로 두고, 1년 전과 견줄 때만 다시 적은 값을 쓴다.
// P.was[종목코드] = {q, v, no, say, cut, y} (tools/prokr.py 의 prior)
export const y0 = q => `${+q.slice(0, 4) - 1}${q.slice(4)}`;
const next = q => `${+q.slice(0, 4) + 1}${q.slice(4)}`, IS = ['rev', 'cogs', 'gp', 'sga', 'op', 'ni'];
export const wasOf = (P, c) => P.was?.[c] || null;
/* 새 기준과 옛 기준이 섞이는 분기: cut 다음 분기부터 새 기준이다 */
export const cutOf = (P, c) => { const w = wasOf(P, c); return w?.say ? w.cut : null; };
/* 분기 q 와 견줄 1년 전 값(다시 적은 것). 없으면 null */
export function agoRaw(P, c, q) { const w = wasOf(P, c); if (!w || next(w.q) !== q) return null; const o = {}; P.cols.forEach((k, i) => { if (w.v[i] != null) o[k] = w.v[i]; }); return o; }
/* 옛 줄 y 에 다시 적은 손익을 얹는다. 매출이나 원가가 5% 넘게 바뀌었으면 옛 재고, 외상과 짝이 안 맞으므로 그 비율은 비운다 */
export function mix(y, a) { if (!a) return y; const o = {...y, ...a}, far = k => a[k] != null && y?.[k] && Math.abs(a[k] / y[k] - 1) > .05; if (far('rev') || far('cogs')) { o.inv = o.ar = null; } return o; }
/* 새 기준 분기인데 견줄 1년 전 값은 옛 기준뿐인 때: 증감을 비운다 */
export const noAgo = (P, c, q) => { const w = wasOf(P, c); return !!w?.say && q > w.cut && q !== next(w.q) && y0(q) <= w.cut; };
/* 네 분기 합. 1년 값을 따로 알면 그것을, 두 기준이 한 해 안에서 섞이면 비운다 */
export function year4(P, c, q, k, sum) { const w = wasOf(P, c); if (!w?.y || !IS.includes(k)) return sum; const y = w.q.slice(0, 4), Y = +y + 1; if (q === `${y}Q4`) return w.y[P.cols.indexOf(k)] ?? null; return q === `${Y}Q1` || q === `${Y}Q2` ? null : sum; }
/* 네 분기 합끼리의 증감: 다시 적은 회사는 앞 한 해가 옛 기준이라 견주지 않는다 */
export const mixed4 = (P, c, q) => { const w = wasOf(P, c); return !!w?.say && q > w.q; };
/* 분기 표 D 에서 1년 전 줄 */
export const agoOf = (D, q) => { const r = D?.[q]; return r && 'ago' in r ? r.ago || undefined : D?.[y0(q)]; };
/* 1년 전 칸을 다시 적은 값으로 바꾼 표. 질문, 대본, 회사 찾기처럼 D[1년 전] 을 바로 읽는 곳에 준다 */
export const asAgo = (D, q) => (D?.[q]?.ago ? {...D, [y0(q)]: D[q].ago} : D);
