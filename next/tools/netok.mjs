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
