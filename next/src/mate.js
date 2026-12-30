// 금융손익과 기타손익이 서로 거꾸로 움직여 반 넘게 지웠는데 한쪽만 '가장 크다'고 말한 글에, 다른 쪽과 둘을 더한 값을 바로 뒤에 붙인다 (HD한국조선해양 기타 −5조 4,797억, 금융 +5조 302억)
// 값은 상황 장부의 niw.g (손익계산서의 묶음, 억 원, 이익은 +). 시험: node tools/test_mate.mjs, 감사 F2a
import {won} from './proopw.js';
const SIDE = {금융손익: /금융(?:손익|손실|이익|수익|비용|원가)/, 기타손익: /기타(?:영업외)?(?:손익|손실|이익|수익|비용)/};
/* lv 1 이번 석 달의 크기로, 0 1년 전보다 바뀐 몫으로 */
export function pairOf(t, lv) {
  const g = globalThis.PROJB?.[t]?.niw?.g || [], f = k => { const z = g.find(x => x[0] === k); return z ? (lv ? z[1] : z[1] - z[2]) : null; }, a = f('금융손익'), b = f('기타손익');
  return a == null || b == null || a * b >= 0 || Math.abs(a + b) >= .5 * Math.max(Math.abs(a), Math.abs(b)) || Math.min(Math.abs(a), Math.abs(b)) < 1 ? null : {금융손익: a, 기타손익: b, s: a + b};
}
const W = v => won(Math.abs(v)), cut = s => s.split(/(?<=[가-힣][.?]) /);
export const sideOf = s => { const k = Object.keys(SIDE).filter(k => SIDE[k].test(s)); return k.length === 1 ? k[0] : null; };
export function mateSay(t, k, lv, da) { const p = pairOf(t, lv); if (!p) return ''; const o = k === '금융손익' ? '기타손익' : '금융손익', z = p.s; return `거꾸로 ${o}은 ${lv ? '이익' : '순이익'}을 ${W(p[o])} ${p[o] > 0 ? '늘려서' : '줄여서'}, 둘을 더하면 ${Math.abs(z) < .05 ? `거의 0원${da ? '입니다' : '이에요'}` : `${W(z)} ${z > 0 ? '늘린' : '줄인'} ${da ? '것입니다' : '거예요'}`}.${lv ? '' : restSay(t, z, da)}`; }
/* 둘을 더한 방향이 순이익이 움직인 방향과 다르면, 그 방향으로 가장 크게 움직인 다른 묶음을 말한다 (NAVER 지분법 2,762억 → 398억) */
function restSay(t, s, da) {
  const N = globalThis.PROJB?.[t]?.niw, T = N?.p?.length === 2 ? N.p[0] - N.p[1] : 0; if (!T || s * T >= 0) return ''; const x = (N.g || []).filter(g => !SIDE[g[0]] && (g[1] - g[2]) * T > 0).sort((a, b) => Math.abs(b[1] - b[2]) - Math.abs(a[1] - a[2]))[0]; if (!x || Math.abs(x[1] - x[2]) < Math.abs(T) * .2) return '';
  const V = v => (Math.abs(v) < .05 ? '0원' : `${W(v)} ${v < 0 ? '손실' : '이익'}`), n = x[0] === '지분법과 관계기업' ? '투자한 회사의 손익 가운데 이 회사 몫(지분법)' : x[0] === '법인세' ? '세금' : x[0]; return ` 순이익이 ${T > 0 ? '늘어난' : '줄어든'} 데는 ${n}도 ${x[0] === '법인세' ? '한몫' : `${V(x[2])}에서 ${V(x[1])}으로 바뀐 것이 한몫`}${da ? '했습니다' : '했어요'}.`;
}
/* 앞에서 말한 묶음의 속을 이어 말하는 문장: 이 뒤에 붙여야 '그 안에서'가 어느 묶음인지 흐려지지 않는다 */
const INNER = /^(?:1년 전|그 안에서|여기에는|(?:금융|기타)손익(?:에는|에도|을 모두 더해)|환율로 난)/;
function place(L, t, da) {
  const i = L.findIndex(x => /가장/.test(x) && !/모두 더해 보면|그 안에서/.test(x) && sideOf(x)); if (i < 0) return null; const k = sideOf(L[i]);
  if (L.some((x, n) => n !== i && sideOf(x) && sideOf(x) !== k)) return null;
  const lv = /사이에서|깎은 것은|차이가 납니다/.test(L.slice(0, i + 1).join(' ')) && !/바뀐|1년 전보다|1년 전과/.test(L[i]) ? 1 : 0, m0 = mateSay(t, k, lv, da), at9 = m0.indexOf(' 순이익이 '), m = at9 > 0 && /지분법|세금/.test(L.join(' ')) ? m0.slice(0, at9) : m0; if (!m) return null;   /* 이미 지분법이나 세금을 말한 글에는 되풀이하지 않는다 (메타케어) */
  let j = i + 1; while (j < L.length && !/[?]$/.test(L[j]) && (INNER.test(L[j]) || /에서 .*(?:바뀌었|늘었|줄었)/.test(L[j]) && !/^그|^이 /.test(L[j]))) j++; return [...L.slice(0, j), m, ...L.slice(j)];
}
/* s 는 한 문단. da 1 습니다, 0 해요 */
export function mate(t, s, da = 1) { if (!s || !/가장/.test(s) || !sideOf(s)) return s; const L = place(cut(s), t, da); return L ? L.join(' ') : s; }
/* 대본처럼 문장이 나뉜 것 */
export const mateAll = (t, a) => place(a, t, 1) || a;
