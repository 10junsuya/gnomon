/* 비교 표 위 한 줄: 지금 회사가 고른 회사들과 무엇이 다른지. 표에 있는 숫자만 쓰고 좋다 나쁘다는 말하지 않는다 (시험: tools/test_vs.mjs)
   첫 문장은 고른 항목에서 몇째인지, 둘째 문장은 가장 높거나 가장 낮은 항목 가운데 다른 회사들과 가장 벌어진 것 */
const KEY = ['revg', 'gpm', 'sgam', 'opm', 'nim', 'roe', 'invd', 'ard', 'cfom', 'capm', 'debt', 'cur'], NTH = ['', '첫째', '둘째', '셋째', '넷째', '다섯째', '여섯째', '일곱째', '여덟째'];
export const med = a => { const s = [...a].sort((x, y) => x - y), n = s.length; return !n ? null : n % 2 ? s[(n - 1) / 2] : (s[n / 2 - 1] + s[n / 2]) / 2; };
const eun = w => { const s = w.replace(/\s*\(.*?\)|, 연환산/g, ''), c = s.charCodeAt(s.length - 1); return s + (c >= 0xac00 && c <= 0xd7a3 ? ((c - 0xac00) % 28 ? '은' : '는') : /[EY]$/.test(s) ? '는' : '은'); };
/* get(회사, 항목) → 값 또는 null. L 의 첫째가 지금 회사. show 는 표와 같은 꼴 */
export function rankOf(L, get, m) { const v = L.map(c => get(c, m)), a = v[0]; if (a == null || !isFinite(a)) return null; const o = v.slice(1).filter(x => x != null && isFinite(x)); return !o.length ? null : {m, a, o, n: o.length + 1, up: o.filter(x => x > a).length + 1, tie: o.includes(a), md: med(o)}; }
export function vsSay(L, get, ALL, m, show, cut) {
  const say = r => show(r.a, r.m[2]), ref = r => (r.o.length === 1 ? `다른 한 곳은 ${show(r.o[0], r.m[2])}` : `다른 ${r.o.length}곳의 중앙값 ${show(r.md, r.m[2])}`), same = r => say(r) === show(r.md, r.m[2]);
  const pos = r => (r.tie || same(r) ? '' : r.n === 2 ? (r.up === 1 ? '더 높아요' : '더 낮아요') : r.up === 1 ? `${r.n}곳 가운데 가장 높아요` : r.up === r.n ? `${r.n}곳 가운데 가장 낮아요` : `${r.n}곳 가운데 높은 쪽에서 ${NTH[r.up]}예요`);
  const big = r => (r.m[2] ? pos(r) : pos(r).replace('높은 쪽', '큰 쪽').replace('높아요', '커요').replace('낮아요', '작아요')), line = r => `${eun(r.m[1])} ${say(r)}로 ${big(r)} (${ref(r)}).`.replace(/억로/, '억으로').replace(/일로/, '일로');
  const out = [], a = rankOf(L, get, m); if (a && pos(a) && !(cut && /g$/.test(m[0]))) out.push(line(a));
  const far = ALL.filter(x => KEY.includes(x[0]) && x[0] !== m[0] && !(cut && x[0] === 'revg')).map(x => rankOf(L, get, x)).filter(r => r && pos(r) && (r.up === 1 || r.up === r.n) && (L.length < 3 || r.n >= 3)).map(r => { const w = med(r.o.map(x => Math.abs(x - r.md))) || 0; return [Math.abs(r.a - r.md) / Math.max(w, Math.abs(r.md) * .15, 1), r]; }).sort((x, y) => y[0] - x[0])[0];
  if (far) out.push(line(far[1])); return out.join(' ');
}
