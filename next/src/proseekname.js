// 들은 말 그대로의 물건 이름을 회사로 푼다. 문장을 읽지 않고 이름 하나만 받는다. 두뇌가 "치매약"처럼 적어 주면 findName("치매약", X).
// 돌려줌: {name 들은 말, used 실제로 찾은 이름들, found 'goods'|'text'|'wide'|'none', goods, text: [{code, n, why}], wide: null | {name, note, c, list}, say 알림 한 줄, c 찾기에 넣을 조건(없으면 null)}
//   goods 매출 품목 표나 앱의 제품 묶음에 그 이름이 있는 곳, text 사업보고서 글에 하는 일로 적은 곳(why 는 근거 문장), wide 그 이름은 없어 한 단계 넓힌 것. 넓힌 것은 note 를 꼭 보여야 한다
// 여러 물건을 한 이름으로 섞지 않고, 못 찾으면 비슷한 것을 지어내지 않는다
import {parse, run, hasGood} from './proseek.js';
import {textOf, twins} from './proseekwhy.js';

/* 같은 물건을 다르게 부르는 말. 품목 표에는 회사마다 다르게 적혀 있다 */
export const SAME9 = [['돼지고기', '돈육', '양돈'], ['소고기', '쇠고기', '우육'], ['닭고기', '계육', '육계'], ['오리고기', '오리'], ['달걀', '계란'], ['세탁기', '드럼세탁기'], ['승강기', '엘리베이터'], ['핸드폰', '휴대폰', '스마트폰'], ['비데', '비데기'], ['차', '자동차'], ['변기', '양변기', '위생도기'], ['화재경보기', '화재감지기', '화재 감지기'], ['종이컵', '종이용기'], ['이어폰', '무선이어폰'], ['안경테', '안경'], ['낚싯대', '낚시용품', '낚시대']];
const last = w => { const c = w.charCodeAt(w.length - 1) - 44032; return c >= 0 && c < 11172 ? c % 28 : 0; }, jo = (w, a, b) => `‘${w}’${last(w) ? a : b}`;
/* 말꼬리만 다른 이름: '치매약'과 '치매 치료제', '강아지옷'과 '강아지 옷' */
const kin = w => { const z = w.replace(/\s+/g, ''), out = [], m = /^([가-힣A-Za-z]{2,}?) ?약$/.exec(w); if (m && !/^(?:한|농|치|신|화|의|예|계|제|양|보|생)$/.test(m[1])) out.push(`${m[1]} 치료제`, `${m[1]}치료제`); const e = /^([가-힣A-Za-z]{2,}?) ?치료제$/.exec(w); if (e) out.push(`${e[1]}치료제`, `${e[1]} 치료제`, `${e[1]}약`); if (z !== w) out.push(z); for (const g of SAME9) if (g.includes(w) || g.includes(z)) out.push(...g); return [...new Set([...out, ...twins(w)])].filter(x => x !== w); };
let X0 = null;
/** 자료를 한 번 건네 두면 그 뒤로는 findName(이름)만 불러도 된다 */
export const useNames = X => { X0 = X; };
export function findName(name, X = X0) {
  const w = String(name ?? '').replace(/[‘’'"“”⟪⟫⟦⟧]/g, '').replace(/\s+/g, ' ').trim().replace(/(?:을|를) ?(?:만드는|파는|만들고|팔고).*$| ?(?:만드는|파는|제조|판매)(?: ?(?:회사|곳|기업|업체|데).*)?$| (?:회사|기업|업체|관련주)$/, '').trim(), nil = {name: w, used: [], found: 'none', goods: [], text: [], wide: null, c: null};
  if (!X?.P || !X.W?.w) throw new Error('findName 에는 찾기 자료 X 가 필요해요 (useNames 로 한 번 건네거나 둘째 자리에)');
  if (w.length < 1 || w.length > 40) return {...nil, say: '물건 이름이 비어 있거나 너무 길어요'};
  const list = c => run([c], X).hit.map(h => ({code: h.code, n: X.P.co[h.code][0], why: (h.r[0].s || '').split(' | ').filter(Boolean).join(', ')})), names = [w, ...kin(w)], goods = new Map(), text = new Map(), used = [], G = [], T = [], add = (M, L) => L.forEach(z => { if (!M.has(z.code)) M.set(z.code, z); });
  /* 앱의 제품 묶음(테마)의 이름이나 다른 이름과 똑같을 때 */ const key = s => s.replace(/\s/g, '').toUpperCase(), th = X.W.w.find(a => a.some(z => names.slice(0, 1).concat(w.replace(/\s/g, '')).some(n => key(n) === key(z)))) || X.W.w.find(a => kin(w).some(n => key(n) === key(a[0])));
  if (th) { const c = {t: 'w', k: th[0], ...(X.W.t?.includes(th[0]) ? {th: 1} : {})}; add(goods, list(c)); if (goods.size) { G.push(c); used.push(th[0]); } }
  /* 업종 이름을 그대로 말했을 때: '은행' */ let ind = ''; if (!th) { const r = parse(`${w} 회사`, X), c = r.c.length === 1 && r.c[0].t === 'i' && !r.c[0].no && !r.show?.length && !r.loud?.length && !(r.how || []).length && Object.values(X.P.co).some(z => key(z[2]) === key(w)) ? r.c[0] : null; if (c) { add(goods, list(c)); G.push(c); used.push(w); ind = w; } }
  for (const n of ind ? [] : names) { if (hasGood(X, n)) { const c = {t: 'p', k: n}; add(goods, list(c)); G.push(c); used.push(n); } if (n.length > 1 && textOf(X, n).size) { const c = {t: 'p', k: n, tx: 1}; const L = list(c).filter(z => n.length > 2 || !z.why.includes(n) || new RegExp(`(?:^|[^가-힣A-Za-z])${n}`).test(z.why)); /* '스텐트'는 텐트가 아니다 */ if (L.length) { add(text, L); T.push(c); used.push(n); } } }
  const g = [...goods.values()], t = [...text.values()].filter(z => !goods.has(z.code)), U = [...new Set(used)], other = U.filter(n => key(n) !== key(w) && n !== th?.[0]), or = A => (A.length === 1 ? A[0] : {t: 'or', a: A});
  /* 넓힌 것: 이름의 끝말이 남아 있을 때만. '휴대폰 케이스'를 휴대폰으로, '비행기 부품'을 항공사로 넓히지 않는다 */
  let wide = null; if (!g.length || g.length + t.length < 3) { const head = w.split(' ').at(-1), r = parse(`${w} 만드는 회사`, X), note = (r.how || []).map(h => h[1]).find(s => /넓혀|따로 고를 수 없어|모두 넣었어요/.test(s)), left = [...(r.show || []), ...(r.loud || [])].join(' '), one = r.c.length === 1 && ['w', 'i', 'p'].includes(r.c[0].t) && !r.c[0].no ? r.c[0] : null, nm = one && (Array.isArray(one.k) ? one.nm || one.k.join(', ') : one.k);
    /* 낱말 안에서 넓히기: '두바이초콜릿' → 초콜릿 */ const tail = !one ? Array.from({length: Math.max(0, head.length - 2)}, (_, i) => head.slice(i + 1)).find(z => z.length > 1 && (hasGood(X, z) || X.W.w.some(a => a.includes(z)))) : null;
    const c = one && !left.includes(head) && !U.some(n => key(n) === key(String(nm))) && (note || left || key(String(nm)) !== key(w)) ? one : tail && tail.length * 2 >= head.length ? (z => (z ? {t: 'w', k: z[0], ...(X.W.t?.includes(z[0]) ? {th: 1} : {})} : {t: 'p', k: tail}))(X.W.w.find(a => a.includes(tail))) : null;
    if (c) { const L = list(c).filter(z => !goods.has(z.code) && !text.has(z.code)), n = Array.isArray(c.k) ? c.nm || c.k.join(', ') : c.k; if (L.length) wide = {name: n, note: `${jo(w, '이', '가')} 적힌 곳만 고를 수 없어 ${n}${c.t === 'i' ? ' 업종' : ''}까지 넓혔어요`, c, list: L}; } }
  const found = g.length ? 'goods' : t.length ? 'text' : wide ? 'wide' : 'none', as = other.length ? ` ${other.slice(0, 3).map(n => `‘${n}’`).join(', ')}도 같은 물건으로 봤어요` : '';
  return {name: w, used: U, found, goods: g, text: t, wide, c: found === 'none' ? null : found === 'wide' ? wide.c : or([...G, ...T]),
    say: (ind ? `‘${w}’ 업종의 회사예요.` : found === 'goods' && th && key(th[0]) !== key(w) && G[0].t === 'w' ? `${jo(w, '은', '는')} 앱의 ‘${th[0]}’ 제품 묶음으로 찾았어요. 묶음에는 그 둘레의 물건을 만드는 곳도 들어 있어요.` : found === 'goods' ? `${jo(w, '을', '를')} 매출 품목이나 제품에 적은 회사예요.` : found === 'text' ? `${jo(w, '은', '는')} 매출 품목에는 없고, 사업보고서 글에 하는 일로 적은 회사예요.` : found === 'wide' ? `${wide.note}.` : `${jo(w, '을', '를')} 적은 상장사를 자료에서 찾지 못했어요. 안 만든다는 뜻은 아니에요.`) + (found === 'none' ? '' : as && `${as}.`)};
}
