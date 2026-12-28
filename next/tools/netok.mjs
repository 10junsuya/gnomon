// 시험이 쓰는 것: '거꾸로 움직인 …까지 더하면'과 '…에서 거꾸로 움직인 것을 더한 손익'을 화면의 셈과 따로 다시 센다 (niw.th 의 줄). 부호가 다른 줄이 섞여 있고, 그 줄들의 합이 말한 값과 같아야 한다
const DER = /파생|선도|스왑|선물|옵션/, num = c => +String(c).replace(/[^\d]/g, '') || 0;
export const derShare = z => { const V = (z[5] || []).map(q => { const c = q.split(' | '); return [DER.test(c[0]) || DER.test(z[1]), Math.max(0, ...c.slice(1).map(num))]; }), T = V.reduce((s, x) => s + x[1], 0); return T ? V.reduce((s, x) => s + (x[0] ? x[1] : 0), 0) / T : 0; };
const kind = z => (z[0] === 'fx' ? '환율' : z[0] === 'firm' ? '환율을 묶어 둔 계약' : ['dsell', 'dmix'].includes(z[0]) || ['val', 'fmix'].includes(z[0]) && derShare(z) >= .5 ? '파생상품' : '');
/* [이번, 1년 전] 또는 null */
export function netRow(N) { const M = (N?.th || []).filter(kind); if (new Set(M.map(kind)).size < 2) return null; const opp = i => M.some(z => z[i] > .05) && M.some(z => z[i] < -.05); return opp(2) || opp(3) || M.some(z => z[2] > z[3]) && M.some(z => z[2] < z[3]) ? [M.reduce((s, z) => s + z[2], 0), M.reduce((s, z) => s + z[3], 0), M.map(kind)] : null; }
export const netOk = (N, names, w, v, is) => { const R = netRow(N); return !!R && names.split(', ').every(n => R[2].includes(n)) && (Math.abs(R[0]) < .05 || (w === '손실') === R[0] < 0) && is(v, Math.abs(R[0])); };
export const ADD = '^거꾸로 움직인 (.+?)까지 더하면 (손실|이익) ';
/* 다른 주석에서 찾은 까닭(tools/niwhy.txt)과 묶음 속의 가장 큰 줄(tools/inrow.py)의 문장은 만들 때 원문과 맞췄다. 그 문장을 뗀다. 묶음 속의 줄은 자료의 두 값이 문장에 그대로 있는지 본다 */
export const bareWy = (N, s) => { for (const z of N?.wy || []) s = s.split(/(?<=다\.) /).filter(x => { const k = x.replace(/[^가-힣0-9]/g, '').slice(0, 8); return !z[1].replace(/[^가-힣0-9]/g, '').includes(k); }).join(' '); return s; };
/* '거꾸로 금융손익은 순이익을 N 늘려서, 둘을 더하면 M 줄인 것입니다': 화면이 쓰는 niw 가 아니라 손익계산서 다리(below.js 의 b)로 다시 센다. '이익을'이면 이번 석 달의 크기, '순이익을'이면 1년 전보다 바뀐 몫 */
export const MATE = '^거꾸로 (금융|기타)손익은 (이익|순이익)을 ';
export const mateOk = (t, g, how, v, w, rest, is) => { const b = globalThis.BELOW?.co?.[t]?.b || [], f = k => { const z = b.find(x => x[0] === k + '손익'); return z ? (how === '이익' ? z[1] : z[1] - z[2]) : null; }, a = f(g), c = f(g === '금융' ? '기타' : '금융'); if (a == null || c == null || a * c >= 0 || (w === '늘려서') !== a > 0 || !is(v, Math.abs(a))) return false; const s = a + c, m = /^(.+) (늘린|줄인) 것입니다$/.exec(rest); return m ? (m[2] === '늘린') === s > 0 && is(m[1].replace(/ 원$/, ''), Math.abs(s)) : /^거의 0원입니다$/.test(rest) && Math.abs(s) < .06; };
