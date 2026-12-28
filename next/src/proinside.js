// 기타손익과 금융손익의 속(public/inside.js, tools/inside.py). 질문과 대본이 "그 안에서는", "여기에는"이라고 말하는 것은 모두 여기에서 나온다. 여기에 없으면 어디 안에 있다고 말하지 않는다. 시험: tools/test_inside.mjs
const bat = s => { const c = String(s).replace(/\([^)]*\)$|[^가-힣A-Za-z0-9]+$/g, '').trim().at(-1)?.charCodeAt(0); return c >= 0xac00 && c <= 0xd7a3 ? (c - 0xac00) % 28 : 0; }, iga = s => s + (bat(s) ? '이' : '가'), eul = s => s + (bat(s) ? '을' : '를'), ro = s => { const b = bat(s); return s + (b && b !== 8 ? '으로' : '로'); };
import {netOf} from './nicname.js';
/* 갈래의 이름: [손실일 때, 이익일 때] */
export const NAMES = {잡: ['이것저것 묶은 잡손실', '이것저것 묶은 잡이익'], fx: ['환율로 난 손실', '환율로 난 이익'], firm: ['환율을 묶어 둔 계약의 평가손실', '환율을 묶어 둔 계약의 평가이익'], retire: ['사채를 갚으며 난 손실', '사채를 갚으며 난 이익'], land: ['투자 부동산의 값이 내린 몫', '투자 부동산의 값이 오른 몫'], stake: ['다른 회사 지분을 판 손실', '다른 회사 지분을 판 이익'], sell: ['땅, 건물, 설비를 판 손실', '땅, 건물, 설비를 판 이익'], imp: ['자산 손상으로 깎은 몫', '손상을 되돌린 몫'], fsell: ['금융자산을 팔아 난 손실', '금융자산을 팔아 난 이익'], val: ['금융상품의 값이 바뀌어 난 손실', '금융상품의 값이 바뀌어 난 이익'], dsell: ['파생상품 거래에서 난 손실', '파생상품 거래에서 난 이익'], dmix: ['파생상품에서 난 손실', '파생상품에서 난 이익'], fmix: ['금융상품에서 난 손실', '금융상품에서 난 이익'], div: [null, '받은 배당'], int: ['낸 이자', null], got: [null, '받은 이자']};
/* 이름을 그대로 쓰는 항목: 이름의 뜻과 부호가 맞고 짧을 때만 */
const nameOf = (k, v) => { if (NAMES[k]) return NAMES[k][v > 0 ? 1 : 0]; const n = k.replace(/\((.*?)\)/g, '').replace(/^기타의 ?(?=대손)/, '').trim(); if (/^염가매수|^부의 ?영업권/.test(n)) return v > 0 ? '다른 회사를 싸게 사서 난 이익' : null; if (n.length > 16 || /^기타$|^그밖/.test(n)) return null; return /(이익|수익|차익|환입|환입액|보험금|임대료|보조금)$/.test(n) ? (v > 0 ? n : null) : /(손실|비용|상각비|기부금|과징금|전입액?|수수료|벌과금|배상금|보상비)$/.test(n) ? (v < 0 ? n : null) : null; };
export const groupOf = n => (/금융(?!기타)/.test(n) && !/기타금융|기타손/.test(n) || /^금융|순금융/.test(n) ? '금융손익' : /기타|영업외/.test(n) ? '기타손익' : null);
const at = (t, g) => (globalThis.INSIDE?.q === '2026Q3' ? globalThis.INSIDE.co[t]?.[g] : null) || null;
/* row: 묶음이나 손익계산서 줄의 이름. d: 이익 쪽이면 +. mode 'now' 이번 석 달에 가장 큰 것, 'chg' 1년 전보다 가장 크게 달라진 것.
   {n 이름, v 억 원, k 갈래, s 문장, gone}. 말로 옮길 수 없거나 묶음의 40%를 못 말해 주면 null */
/* 환율, 환율을 묶어 둔 계약, 파생상품이 서로 거꾸로 움직여 반 넘게 지웠으면 한쪽만 말하지 않고 더한 값까지 (HD현대일렉트릭 환율 −1,386억, 파생 +911억) */
const netAdd = (t, m, W) => { const T = m && !m.gone && netOf(globalThis.PROJB?.[t]?.niw), z = T && T.M.find(z => z[0] === m.k), sg = z && Math.sign(z[2]); if (!z || Math.abs(T.a) >= m.v * .9 && T.a * sg > 0) return ''; const O = [...new Set(T.M.filter(x => x[2] * sg < 0).map(x => (x[0] === 'fx' ? '환율' : x[0] === 'firm' ? '환율을 묶어 둔 계약' : '파생상품')))]; return O.length ? ` 거꾸로 움직인 ${O.join(', ')}까지 더하면 ${Math.abs(T.a) < .05 ? '거의 0원' : `${T.a < 0 ? '손실' : '이익'} ${W(Math.abs(T.a))}`}입니다.` : ''; };
export function insideOf(t, row, d, W, mode = 'now') { const m = insideOf0(t, row, d, W, mode), a = netAdd(t, m, W); return a ? {...m, s: m.s + a, net: 1} : m; }
function insideOf0(t, row, d, W, mode) {
  const g = groupOf(row), z = g && at(t, g); if (!z) return null; const [a, b, ok, I] = z, head = row === g ? '그 안에서' : `${eul(g)} 모두 더해 보면`;
  if (mode === 'now') { if (!(a * d > 0)) return null; const x = I.filter(i => i[1] * d > 0).sort((p, q) => Math.abs(q[1]) - Math.abs(p[1]))[0]; if (!x || Math.abs(x[1]) < Math.max(.5, Math.abs(a) * .4)) return null; const n = nameOf(x[0], x[1]); if (!n) return null; const v = Math.abs(x[1]); return {n, v, k: x[0], g, s: ok ? `${head === '그 안에서' ? '그 안에서는' : head} ${iga(n)} ${ro(W(v))} 가장 큽니다.` : `${g === row ? '여기에는' : `${g}에는`} ${n} ${W(v)}도 들어 있습니다.${v > Math.abs(a) * 1.1 ? ` 거꾸로 ${d > 0 ? '깎은' : '더한'} 항목도 있어, 모두 더하면 그보다 작습니다.` : ''}`}; }
  const D = a - b; if (!(D * d > 0) || !ok) return null; const x = I.map(i => [...i, i[1] - i[2]]).filter(i => i[3] * d > 0).sort((p, q) => Math.abs(q[3]) - Math.abs(p[3]))[0]; if (!x || Math.abs(x[3]) < Math.max(1, Math.abs(D) * .4)) return null;
  if (x[1] * d > 0 && Math.abs(x[1]) >= Math.max(.5, Math.abs(x[2]) * .05)) { const n = nameOf(x[0], x[1]); return n ? {n, v: Math.abs(x[1]), k: x[0], g, s: `${head} 1년 전보다 가장 크게 달라진 것은 ${n}, ${W(Math.abs(x[1]))}입니다.`} : null; }
  if (x[2] * d < 0) { const n = nameOf(x[0], x[2]); if (!n) return null; const small = Math.abs(x[1]) < Math.abs(x[2]) * .05; return x[1] * d > 0 && !small ? null : {n, v: Math.abs(x[1]), k: x[0], g, gone: 1, s: small ? `1년 전에는 ${n} ${W(Math.abs(x[2]))}이 있었지만, 이번에는 거의 없습니다.` : `${head} 1년 전보다 가장 크게 달라진 것은 ${n}입니다. 1년 전 ${W(Math.abs(x[2]))}에서 이번 석 달 ${ro(W(Math.abs(x[1])))} 줄었습니다.`}; }
  return null;
}
/* 환율은 기타손익과 금융손익 두 곳에 나뉘어 적힐 때가 많다. 말한 묶음 말고 다른 묶음의 환율도 크면(말한 것의 30%) 이어서 말한다. 더해서 방향이 바뀌면 더한 값까지 */
export function fxElse(t, m, W) {
  if (m?.k !== 'fx') return ''; const o = m.g === '금융손익' ? '기타손익' : '금융손익', f = g => at(t, g)?.[3].find(i => i[0] === 'fx')?.[1] ?? null, a = f(m.g), b = f(o); if (a == null || b == null || Math.abs(b) < Math.max(1, Math.abs(a) * .3)) return '';
  const w = v => `${v < 0 ? '손실' : '이익'} ${W(Math.abs(v))}`; return a * b > 0 ? `${o}에도 환율로 난 ${w(b)}이 따로 있습니다.` : `${o}에는 거꾸로 환율로 난 ${w(b)}이 있어, 둘을 더하면 ${w(a + b)}입니다.`;
}
/* 다른 항목이 더 커서 환율을 아직 말하지 않았을 때, 환율 몫이 어느 줄에 얼마씩 있는지. 방향이 d 와 같고 min 보다 클 때만 */
export function fxWhere(t, d, min, W) {
  const f = g => at(t, g)?.[3].find(i => i[0] === 'fx')?.[1] ?? 0, a = f('금융손익'), b = f('기타손익'), n = a + b; if (!(n * d > 0) || Math.abs(n) < min || a * b < 0) return ''; const w = n < 0 ? '손실' : '이익', S = v => W(Math.abs(v)), one = Math.abs(a) < Math.abs(b) * .03 ? '기타손익' : Math.abs(b) < Math.abs(a) * .03 ? '금융손익' : '';
  return one ? `환율로 난 ${w} ${S(one === '금융손익' ? a : b)}은 ${one}에 들어 있습니다.` : `환율로 난 ${w}은 모두 ${S(n)}으로, 금융손익에 ${S(a)}, 기타손익에 ${S(b)}입니다.`;
}
