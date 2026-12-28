// 순이익(과 영업이익)을 가장 크게 바꾼 것의 이름과 금액. 개요, 예상 질문, 대본이 같은 이름으로 말하도록 여기서만 정한다. 자료는 상황 장부의 niw (tools/proopw.py). 시험: node tools/test_nicname.mjs
//   niName(N, r, y) → {k, n 쉬운 이름, raw 보고서의 이름, a 이번, b 1년 전 (순이익에 준 몫, 억 원. 손실과 비용은 −), d 바뀐 몫, T 순이익이 바뀐 금액, say '해요', da '습니다'} 또는 null
//     k: op 영업이익, tax 세금, eq 지분법, stop 그만둔 사업, item 주석의 한 줄, fx 환율, grp 묶음까지만 앎(어느 줄인지 못 읽음)
//   N = PROJB[종목].niw, r 과 y 는 이번과 1년 전 분기의 {op, ni}. 묶음을 다 더해 순이익 변화와 맞지 않으면 null. 새 숫자를 만들지 않는다
import {won} from './proopw.js';
const ok = (...a) => a.every(v => v != null && isFinite(v)), bat = s => { const c = String(s).replace(/(?:\([^)]*\))+$|[^가-힣A-Za-z0-9]+$/g, '').trim().at(-1)?.charCodeAt(0); return c >= 0xac00 && c <= 0xd7a3 ? (c - 0xac00) % 28 : 0; }, ro = s => { const b = bat(s); return s + (b && b !== 8 ? '으로' : '로'); }, yeyo = s => s + (bat(s) ? '이에요' : '예요');
const W = v => (Math.abs(v) < .05 ? '0원' : won(Math.abs(v))), SD = v => (Math.abs(v) < .05 ? '0원' : `${W(v)} ${v > 0 ? '이익' : '손실'}`);
/* 회계 이름을 쉬운 말로. 모르는 이름은 보고서 이름 그대로 */
const MK = '당기손익|공정가치|FVPL|단기매매|금융자산|금융상품|투자자산|비유동금융|매도가능';
const EASY = [[/종속(?:기업|회사).*처분/, e => `자회사를 판 ${e}`], [/(?:관계|공동)(?:기업|회사|사).*처분|지분법(?:적용)?(?:투자)?.*처분/, e => `투자한 회사의 지분을 판 ${e}`], [/(?:관계|공동|종속)(?:기업|회사).*손상/, () => '투자한 회사의 값을 깎은 손실'],
  [/파생|통화선도|통화스왑|이자율스왑|선물/, (e, n) => (/평가|관련/.test(n) ? `파생상품 값이 바뀌어 생긴 ${e}` : `파생상품을 거래해 생긴 ${e}`)], [/금융부채.*평가/, e => `금융부채의 값이 바뀌어 생긴 ${e}`],
  [new RegExp(`(?:${MK}).*평가`), e => (e === '손실' ? '가진 금융자산의 값이 내려 생긴 손실' : e === '이익' ? '가진 금융자산의 값이 올라 생긴 이익' : '가진 금융자산의 값이 바뀌어 생긴 손익')], [new RegExp(`(?:${MK}).*처분`), e => `금융자산을 판 ${e}`],
  [/확정계약.*평가/, e => `환율을 묶어 둔 계약의 값이 바뀌어 생긴 ${e}`], [/매각예정.*처분/, e => `팔기로 해 둔 자산을 판 ${e}`], [/투자부동산.*처분/, e => `세놓던 부동산을 판 ${e}`], [/(?:유형|고정)자산.*처분/, e => `땅과 건물, 설비를 판 ${e}`], [/영업권.*손상/, () => '영업권의 값을 깎은 손실'], [/유형자산.*손상/, () => '공장과 설비의 값을 깎은 손실'], [/무형자산.*손상/, () => '무형자산의 값을 깎은 손실'],
  [/염가매수|부의 ?영업권/, () => '회사를 제값보다 싸게 사서 생긴 이익'], [/채무(?:면제|조정)/, e => `빚을 덜어 받아 생긴 ${e}`], [/사채상환/, e => `사채를 갚으며 생긴 ${e}`], [/소송충당부채환입/, () => '소송에 대비해 쌓은 돈을 되돌린 이익'], [/소송충당부채전입/, () => '소송에 대비해 쌓은 비용'], [/기타의 ?대손상각비$/, () => '빌려준 돈 같은 받을 돈을 못 받을 것으로 본 비용'], [/^이자비용$|이자 ?비용$|차입금 이자$/, () => '빚의 이자'], [/^이자수익$/, () => '받은 이자']];
export function easy(raw, a = 0) { const n = raw.replace(/\((?:금융|기타)[^)]*\)$/, '').trim(), e = /손익|손실과 이익|차손과 환입/.test(n) ? (a > 0 ? '이익' : a < 0 ? '손실' : '손익') : /손실|차손|비용/.test(n) ? '손실' : '이익', z = EASY.find(([r]) => r.test(n.replace(/\s/g, ''))); return z ? z[1](e, n) : n; }
const REAL = /손실|이익|손익|비용|수익|차익|차손|환입|전입|이자|상각비|기부금|과징금|벌금|배상/, VAGUE = /^(?:[IVX]+\. ?)?(?:기타(?!의 ?대손)|그 ?밖|차감|순금융|금융(?:수익|비용|원가|손익)$)/;
const GRP = {'법인세': ['tax', '세금'], '지분법과 관계기업': ['eq', '투자한 회사들에서 가져온 이익(지분법)'], '중단영업': ['stop', '그만두었거나 팔기로 한 사업의 손익']};
const GN2 = {'지분법과 관계기업': '투자한 회사들과 관련한 손익'};
/* 주석 표로 나눈 갈래(tools/proof.py 의 niw.th). 이익 줄과 손실 줄, 두 묶음에 나뉜 환율을 이미 더한 값이다. 이름이 한 줄에서 왔고 부호가 이름과 맞으면 그 줄의 쉬운 이름, 여럿을 더했으면 갈래의 이름 */
const TH = {fx: '환율', firm: '환율을 묶어 둔 계약의 값이 바뀌어 생긴', retire: '사채를 갚으며 생긴', land: '투자 부동산의 값이 바뀌어 생긴', stake: '투자한 회사의 지분을 판', sell: '땅과 건물, 설비 같은 자산을 판', imp: '자산의 값을 깎은', fsell: '금융자산을 판', val: '가진 금융상품의 값이 바뀌어 생긴', dsell: '파생상품을 거래해 생긴', dmix: '파생상품에서 생긴', fmix: '금융상품에서 생긴', eq: '투자한 회사들의 실적을 반영한'};
const named = z => TH[z[0]] || ['int', 'got', 'div'].includes(z[0]) || z[4] === '지분법과 관계기업' || REAL.test(z[1]) && !VAGUE.test(z[1]);
/* 말로 옮길 이름이 없는 갈래도 '못 읽은 것'으로 친다 (유라테크 '관계,공동기업투자지분' 14억을 빼고 환율 8억을 꼽았다) */
export const unOf = N => Math.max(N.un ?? 1e9, ...(N.th || []).filter(z => !named(z)).map(z => Math.abs(z[2] - z[3])));
export const thOf = N => (N.th || []).filter(named).map(([t, r0, a, b, g, src, mix]) => {
  const raw = t === 'fx' ? '외환차이와 외화환산' : r0, sg = a * b < 0 ? 0 : Math.sign(a || b), rs = /손익|손실과 이익|차손과 환입/.test(r0) ? 0 : /손실|차손|비용|손상/.test(r0) ? -1 : 1, e = sg > 0 ? '이익' : sg < 0 ? '손실' : '손익';
  const own = !TH[t] && !['int', 'got', 'div'].includes(t) && g === '지분법과 관계기업', n = t === 'fx' ? '환율' : own ? GN2[g] : t === 'eq' ? `${TH.eq} 몫(지분법)` : t === 'int' ? '빚의 이자' : t === 'got' ? '받은 이자' : t === 'div' ? '받은 배당' : t === 'imp' && (mix || rs !== sg) ? (sg > 0 ? '깎았던 자산의 값을 되돌린 이익' : sg < 0 ? '자산의 값을 깎은 손실' : '자산의 값을 깎거나 되돌린 손익') : TH[t] && (mix || rs && rs !== sg) ? `${TH[t]} ${e}` : rs && rs !== sg ? r0.replace(/(?:이익|손실|차익|차손)$/, '손익') : easy(r0, sg);
  return {k: t === 'fx' ? 'fx' : t === 'eq' || own ? 'eq' : 'item', t, g, n, raw, a, b, d: a - b, src};
});
export function niName(N, r, y) {
  if (!N?.g?.length || !ok(r?.op, y?.op, r?.ni, y?.ni)) return null; const T = r.ni - y.ni, L = [{g: 'op', n: '영업이익', a: r.op, b: y.op}, ...N.g.map(([g, a, b]) => ({g, n: g, a, b}))].map(x => ({...x, d: x.a - x.b})); if (Math.abs(T) < 1 || Math.abs(T - L.reduce((s, x) => s + x.d, 0)) > Math.max(2, Math.abs(T) * .02)) return null;
  const same = a => a.filter(x => x.d * T > 0).sort((p, q) => Math.abs(q.d) - Math.abs(p.d)), top = same(L)[0], big = x => x && Math.abs(x.d) >= Math.abs(T) * .35; if (!big(top)) return null; let x;
  if (top.g === 'op') x = {...top, k: 'op', n: '영업이익', raw: '영업이익'}; else if (GRP[top.g] && top.g !== '지분법과 관계기업') x = {...top, k: GRP[top.g][0], n: GRP[top.g][1], raw: top.g};
  else { const C = same([...thOf(N), ...L.filter(z => GRP[z.g] && z.g !== '지분법과 관계기업').map(z => ({...z, k: GRP[z.g][0], n: GRP[z.g][1], raw: z.g}))])[0];
    /* 증명: 속을 못 읽은 줄(un)이 말하려는 항목의 절반보다 작을 때만 그 항목을 '가장 크게'라고 한다. 더 크게 움직인 묶음이 따로 있거나 그 묶음의 절반도 안 되는 한 줄이면 묶음까지만 말한다(아이씨디, 카카오). 한미반도체는 환율 414억을 못 읽은 채 금융자산 209억을 꼽았다 */
    const pf = C && (['tax', 'stop'].includes(C.k) || unOf(N) <= Math.abs(C.d) * .5), low = C && (['tax', 'stop', 'eq'].includes(C.k) ? Math.abs(C.d) < Math.abs(top.d) - .1 : Math.abs(C.d) < Math.abs(top.d) * .5); x = big(C) && pf && !low ? C : {...top, k: 'grp', n: GN2[top.g] || top.n, raw: top.n}; }
  const {k, n, raw, a, b, d} = x, up = T > 0, one = a <= .05 && b <= .05 || a >= -.05 && b >= -.05, v = Math.abs(a), w = Math.abs(b), none = Math.max(1, v) * .1 >= w; let s;
  if (k === 'op') s = [`영업이익이 ${up ? '늘어난' : '줄어든'} 것이에요`, `영업이익이 ${up ? '늘어난' : '줄어든'} 것입니다`];
  else if (k === 'tax') { const f = z => (z > 0 ? `${W(z)} 돌려받는 것` : `${W(z)} 내는 것`), g = `세금이${b > 0 ? ` ${W(b)} 돌려받던` : ` ${W(b)} 내던`} 것에서 ${ro(f(a))} 바뀐 것`; s = [`${g}이에요`, `${g}입니다`]; }
  else if (k === 'fx' || !one || k === 'eq' || k === 'stop' || k !== 'grp' && /손익$/.test(n)) s = [`${yeyo(n)}. ${SD(b)}에서 ${ro(SD(a))} ${one && v > .05 && w > .05 ? (v > w ? '늘었어요' : '줄었어요') : '바뀌었어요'}`, `${n}입니다. ${SD(b)}에서 ${ro(SD(a))} ${one && v > .05 && w > .05 ? (v > w ? '늘었습니다' : '줄었습니다') : '바뀌었습니다'}`];
  else if (k === 'grp') s = [`${n}이에요. 그 속의 어느 줄 때문인지는 보고서의 표만으로 가릴 수 없어요`, `${n}입니다`];
  else if (none) s = [`${n} ${W(a)}이에요`, `${n} ${W(a)}입니다`]; else s = [`${yeyo(n)}. ${W(b)}에서 ${ro(W(a))} ${v > w ? '늘었어요' : '줄었어요'}`, `${n}입니다. ${W(b)}에서 ${ro(W(a))} ${v > w ? '늘었습니다' : '줄었습니다'}`];
  const j = /^잡/.test(raw) ? [' 무엇인지는 보고서의 이 표에 안 적혀 있어요.', ' 무엇인지는 보고서의 이 표에 적혀 있지 않습니다.'] : ['', ''], los = r.ni < 0 && y.ni < 0, pre = los ? `손실을 가장 크게 ${up ? '줄인' : '키운'} 것은 ` : `가장 크게 ${up ? '늘린' : '줄인'} 것은 `;
  return {k, n, raw, a, b, d, T, say: `${pre}${s[0]}.${j[0]}`, da: `${los ? '' : '순이익을 '}${pre}${s[1]}.${j[1]}`};
}
/* 순이익이 얼마에서 얼마로 */
export const niFrom = (r, y, da) => { const a = r.ni, b = y.ni, V = v => (v < 0 ? `순손실 ${W(v)}` : W(v)), g = b > 0 && a > 0 ? a / b - 1 : null, E = da ? ['늘었습니다', '줄었습니다', '바뀌었습니다', '거의 그대로입니다'] : ['늘었어요', '줄었어요', '바뀌었어요', '거의 그대로예요']; if (!ok(a, b)) return ''; if (g != null && Math.abs(g) < .005) return `순이익은 ${W(b) === W(a) ? '' : `${W(b)}에서 `}${ro(W(a))} ${E[3]}.`; if (a < 0 && b < 0) return `순손실은 ${W(a) === W(b) ? `${Math.abs(b).toFixed(1)}억 원` : W(b)}에서 ${ro(W(a) === W(b) ? `${Math.abs(a).toFixed(1)}억 원` : W(a))} ${a < b ? E[0] : E[1]}.`; if (V(a) === V(b)) { const n1 = v => `${Math.abs(v).toFixed(1)}억 원`; return `순이익은 ${n1(b)}에서 ${ro(n1(a))} ${g > 0 ? E[0] : E[1]}.`; } return `순이익은 ${V(b)}에서 ${ro(V(a))} ${g == null ? E[2] : g > 0 ? E[0] : E[1]}.`; };
