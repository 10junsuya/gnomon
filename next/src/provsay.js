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

/* 영업이익률이 가장 높은 곳(지금 회사가 가장 높으면 둘째로 높은 곳)과의 차이가 원가율인지 판관비율인지. 원가를 안 나눠 적는 회사는 말하지 않는다. get(회사, 'opm' | 'gpm' | 'sgam'), name(회사) */
export function vsWhy(L, get, name) {
  const V = L.map(c => ({c, o: get(c, 'opm'), g: get(c, 'gpm'), s: get(c, 'sgam')})).filter(x => x.o != null && isFinite(x.o)).sort((a, b) => b.o - a.o), me = V.find(x => x.c === L[0]); if (!me || V.length < 2) return '';
  const top = V[0] === me ? V[1] : V[0], hi = V[0] === me ? me : top, lo = hi === me ? top : me; if ([hi.g, hi.s, lo.g, lo.s].some(v => v == null || !isFinite(v))) return '';
  const r1 = v => Math.round(v * 10) / 10, d = r1(hi.o) - r1(lo.o), S = r1(lo.s - hi.s), rest = (hi.o - lo.o) - (hi.g - lo.g) - (lo.s - hi.s), far = Math.abs(rest) >= .3, C = r1(far ? hi.g - lo.g : d - S), R = far ? r1(d - C - S) : 0; if (d < .15) return '';
  const p = v => `${Math.abs(v).toFixed(1)}%p`, A = [['원가율', C], ['판관비율', S], ...(R ? [['그 밖의 비용', R]] : [])].filter(x => Math.abs(x[1]) >= .05), up = A.filter(x => x[1] > 0).sort((a, b) => b[1] - a[1]), dn = A.filter(x => x[1] < 0), n = name(top.c), k = n.charCodeAt(n.length - 1), wa = k >= 0xac00 && k <= 0xd7a3 ? ((k - 0xac00) % 28 ? '과' : '와') : '와'; if (!up.length) return '';
  const h = `${top === hi ? '가장' : '둘째로'} 높은 ${n}(${top.o < 0 ? '−' : ''}${Math.abs(top.o).toFixed(1)}%)${wa}의 영업이익률 차이 ${p(d)}`;
  if (!dn.length) return up.length === 1 ? `${h}는 ${up[0][0]}에서 났어요.` : `${h} 가운데 ${up.map(x => `${p(x[1])}는 ${x[0]}`).join(', ')}에서 났어요.`;
  return `${h}는 ${up.map(x => `${x[0]}에서 ${p(x[1])}`).join(', ')} 벌어지고 ${dn.map(x => `${x[0]}에서 ${p(x[1])}`).join(', ')} 좁혀진 결과예요.`;
}
