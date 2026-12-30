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
  [/확정계약.*평가/, e => `환율을 묶어 둔 계약의 값이 바뀌어 생긴 ${e}`], [/매각예정.*처분/, e => `팔기로 해 둔 자산을 판 ${e}`], [/투자부동산.*처분/, e => `세놓던 부동산을 판 ${e}`], [/(?:유형|고정)자산.*처분/, e => `땅과 건물, 설비를 판 ${e}`], [/영업권.*손상/, () => '영업권의 값을 깎은 손실'], [/유형자산.*손상/, () => '공장과 설비의 값을 깎은 손실'], [/무형자산.*손상/, () => '무형자산의 값을 깎은 손실'], [/무형자산.*처분/, e => `무형자산을 판 ${e}`], [/^보험(?:차익|금수익|금수입)/, () => '보험금을 받아 생긴 이익'], [/^재해손실|^화재손실/, () => '재해로 생긴 손실'],
  [/염가매수|부의 ?영업권/, () => '회사를 제값보다 싸게 사서 생긴 이익'], [/채무(?:면제|조정)/, e => `빚을 덜어 받아 생긴 ${e}`], [/사채상환/, e => `사채를 갚으며 생긴 ${e}`], [/소송충당부채환입/, () => '소송에 대비해 쌓은 돈을 되돌린 이익'], [/소송충당부채전입/, () => '소송에 대비해 쌓은 비용'], [/기타의 ?대손상각비$/, () => '빌려준 돈 같은 받을 돈을 못 받을 것으로 본 비용'], [/^이자비용$|이자 ?비용$|차입금 이자$/, () => '빚의 이자'], [/^이자수익$/, () => '받은 이자']];
export function easy(raw, a = 0) { const n = raw.replace(/\((?:금융|기타)[^)]*\)$/, '').trim(), e = /손익|손실과 이익|차손과 환입/.test(n) ? (a > 0 ? '이익' : a < 0 ? '손실' : '손익') : /손실|차손|비용/.test(n) ? '손실' : '이익', z = EASY.find(([r]) => r.test(n.replace(/\s/g, ''))); return z ? z[1](e, n) : n; }
const REAL = /손실|이익|손익|비용|수익|차익|차손|환입|전입|이자|상각비|기부금|과징금|벌금|배상/, VAGUE = /^(?:[IVX]+\. ?)?(?:기타(?!의 ?대손)|그 ?밖|차감|순금융|금융(?:수익|비용|원가|손익)$)/;
const GRP = {'법인세': ['tax', '세금'], '지분법과 관계기업': ['eq', '투자한 회사들에서 가져온 이익(지분법)'], '중단영업': ['stop', '그만두었거나 팔기로 한 사업의 손익']};
const GN2 = {'지분법과 관계기업': '투자한 회사들과 관련한 손익'};
/* 주석 표로 나눈 갈래(tools/proof.py 의 niw.th). 이익 줄과 손실 줄, 두 묶음에 나뉜 환율을 이미 더한 값이다. 이름이 한 줄에서 왔고 부호가 이름과 맞으면 그 줄의 쉬운 이름, 여럿을 더했으면 갈래의 이름 */
const TH = {fx: '환율', firm: '환율을 묶어 둔 계약의 값이 바뀌어 생긴', retire: '사채를 갚으며 생긴', land: '투자 부동산의 값이 바뀌어 생긴', stake: '투자한 회사의 지분을 판', sell: '땅과 건물, 설비 같은 자산을 판', imp: '자산의 값을 깎은', fsell: '금융자산을 판', val: '가진 금융상품의 값이 바뀌어 생긴', dsell: '파생상품을 거래해 생긴', dmix: '파생상품에서 생긴', fmix: '금융상품에서 생긴', eq: '투자한 회사들의 실적을 반영한'};
const named = z => z[0] === 'net' || TH[z[0]] || ['int', 'got', 'div'].includes(z[0]) || z[4] === '지분법과 관계기업' || REAL.test(z[1]) && !VAGUE.test(z[1]);
/* 말로 옮길 이름이 없는 갈래도 '못 읽은 것'으로 친다 (유라테크 '관계,공동기업투자지분' 14억을 빼고 환율 8억을 꼽았다) */
export const unOf = N => Math.max(N.un ?? 1e9, ...(N.th || []).filter(z => !named(z)).map(z => Math.abs(z[2] - z[3])));
const DER = /파생|선도|스왑|선물|옵션/, isD = z => ['dsell', 'dmix'].includes(z[0]) || ['val', 'fmix'].includes(z[0]) && derIn(z) >= .5, derIn = z => { const V = (z[5] || []).map(q => [DER.test(q.split(' | ')[0]), q.split(' | ').slice(1).reduce((m, c) => Math.max(m, +c.replace(/[^\d]/g, '') || 0), 0)]), T = V.reduce((s, x) => s + x[1], 0); return T ? V.reduce((s, x) => s + (x[0] ? x[1] : 0), 0) / T : 0; }, NW = z => (z[0] === 'fx' ? '환율' : z[0] === 'firm' ? '환율을 묶어 둔 계약' : '파생상품');
/* 서로 지우는 손익: 환율, 환율을 묶어 둔 계약(확정계약), 파생상품 가운데 하나가 이익이고 다른 하나가 손실이라 반 넘게 지워지면 한쪽만 말하지 않고 더한 값으로 말한다 (효성중공업 파생상품 평가 +6,544억, 확정계약 평가 −6,509억). 이어져 있다고 보고서가 적은 것은 아니라 '거꾸로 움직였다'고만 한다 */
export function netOf(N) {
  const M = (N?.th || []).filter(z => z[0] === 'fx' || z[0] === 'firm' || isD(z)), op = (u, v) => u * v < 0 && Math.abs(u + v) < .5 * Math.max(Math.abs(u), Math.abs(v)), big = z => Math.max(Math.abs(z[2]), Math.abs(z[3]));
  if (!M.some((x, i) => M.slice(i + 1).some(y => NW(x) !== NW(y) && Math.max(big(x), big(y)) >= 1 && (op(x[2] - x[3], y[2] - y[3]) || op(x[2], y[2]))))) return null;
  const a = M.reduce((s, z) => s + z[2], 0), b = M.reduce((s, z) => s + z[3], 0), w = ['환율', '환율을 묶어 둔 계약', '파생상품'].filter(k => M.some(z => NW(z) === k));
  return {M, a, b, w, z: ['net', '환율과 파생상품에서 거꾸로 움직인 것을 더한 손익', a, b, M[0][4], M.flatMap(z => (z[5] || []).slice(0, 2)).slice(0, 6), 1]};
}
const nets = N => { const T = netOf(N); return T ? [T.z, ...(N.th || []).filter(z => !T.M.includes(z))] : N.th || []; };
export const thOf = N => nets(N).filter(named).map(([t, r0, a, b, g, src, mix]) => {
  const raw = t === 'fx' ? '외환차이와 외화환산' : r0, sg = a * b < 0 ? 0 : Math.sign(a || b), rs = /손익|손실과 이익|차손과 환입/.test(r0) ? 0 : /손실|차손|비용|손상/.test(r0) ? -1 : 1, e = sg > 0 ? '이익' : sg < 0 ? '손실' : '손익';
  const own = !TH[t] && !['int', 'got', 'div'].includes(t) && g === '지분법과 관계기업', n = t === 'net' ? `${netOf(N).w.join(netOf(N).w.length > 2 ? ', ' : '과 ')}에서 거꾸로 움직인 것을 더한 손익` : t === 'val' && derIn([t, r0, a, b, g, src]) >= .95 ? `파생상품의 값이 바뀌어 생긴 ${e}` : t === 'fx' ? '환율' : own ? GN2[g] : t === '잡' ? (mix ? '잡이익과 잡손실을 더한 손익' : r0.replace(/\([^)]*\)/g, '').trim()) : t === 'eq' ? `${TH.eq} 몫(지분법)` : t === 'int' ? '빚의 이자' : t === 'got' ? '받은 이자' : t === 'div' ? '받은 배당' : t === 'imp' && (mix || rs !== sg) ? (sg > 0 ? '깎았던 자산의 값을 되돌린 이익' : sg < 0 ? '자산의 값을 깎은 손실' : '자산의 값을 깎거나 되돌린 손익') : TH[t] && (mix || rs && rs !== sg) ? `${TH[t]} ${e}` : rs && rs !== sg ? r0.replace(/(?:이익|손실|차익|차손)$/, '손익') : easy(r0, sg);
  return {k: t === 'fx' ? 'fx' : t === 'eq' || own ? 'eq' : 'item', t, g, n, raw, a, b, d: a - b, src};
});
/* 그 줄이 무엇 때문인지 보고서의 다른 주석에 적힌 것 (tools/niwhy.txt) */
export const wyOf = (N, raw) => (N?.wy || []).find(z => new RegExp(z[0]).test(String(raw).replace(/\s/g, ''))) || null;
const da9 = s => s.replace(/이에요\./g, '입니다.').replace(/예요\./g, '입니다.').replace(/했어요\./g, '했습니다.').replace(/있어요\./g, '있습니다.').replace(/없어요\./g, '없습니다.').replace(/커요\./g, '큽니다.');
/* 못 받을 돈에 쓴 비용(대손)은 판매비와 관리비와 영업이익 아래에 나뉘어 적힌다. 아래 것만 말하면 방향이 거꾸로 읽힐 수 있어, 판매비와 관리비에 든 것과 더한 값을 바로 이어 말한다 (HL D&I: 아래 175억→34억, 위 67억→222억) */
const BAD = /대손|기대신용|채권.*손상|손실충당금/, opwOf = N => Object.values(globalThis.PROJB || {}).find(z => z?.niw === N)?.opw;
function badSay(N, raw, a, b) {
  if (!BAD.test(raw) || !(a <= .05 && b <= .05)) return ['', '']; const z = (opwOf(N)?.i || []).find(x => BAD.test(x[0])), p = z?.[1], q = z?.[2]; if (!ok(p, q) || Math.abs(p - q) < Math.max(1, Math.abs(a - b) * .1)) return ['', '']; const A = p - a, B = q - b, same = Math.abs(A - B) < Math.max(1, Math.abs(B) * .03), up = A > B;
  const f = (x, y, e) => `판매비와 관리비에 따로 든 못 받을 돈의 비용(대손)은 ${SG9(q)}에서 ${ro(SG9(p))} ${p > q ? x : y}${e} 둘을 더하면 ${W(B)}에서 ${ro(W(A))} `; if (!(A > 0 && B > 0)) return ['', '']; return [` ${f('늘었어요', '줄었어요', '.')}${same ? '거의 그대로예요' : up ? '늘었어요' : '줄었어요'}.`, ` ${f('늘었습니다', '줄었습니다', '.')}${same ? '거의 그대로입니다' : up ? '늘었습니다' : '줄었습니다'}.`];
}
/* 판관비가 움직인 몫의 3할 넘게가 못 받을 돈의 비용이 되돌아온 것(또는 1년 전에 되돌아왔던 것)이면 '판관비가 줄었다'로 끝내지 않는다 (KCC건설 143억 비용 → 142억 되돌림) */
export function backSga(o, up) {
  const z = o?.k === 'sga' && o.i.find(x => BAD.test(x[0]) && !/기타의 ?대손/.test(x[0]) && Math.min(x[1], x[2]) < -.95 && (x[1] - x[2]) * (o.t[0] - o.t[1]) > 0 && Math.abs(x[1] - x[2]) >= Math.abs(o.t[0] - o.t[1]) * .3); if (!z || (z[1] > z[2]) !== up) return '';
  const w = v => (Math.abs(v) < .05 ? '0원' : v < 0 ? `되돌아온 이익 ${W(v)}` : `비용 ${W(v)}`); return ` 그 가운데 ${W(z[1] - z[2])}은 못 받을까 봐 잡아 두는 비용(대손)이 1년 전 ${w(z[2])}에서 이번 ${ro(w(z[1]))} 바뀐 몫이에요.`;
}
const SG9 = v => (v < 0 ? `되돌린 이익 ${W(v)}` : W(v));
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
  else if (k === 'grp' && N.inr) { const [q, a1, b1, per] = N.inr, e = easy(q, a1 || b1), m = /^환율/.test(q) || q === '파생상품' ? `${q} 이익과 손실` : /손실$/.test(e) && a1 - b1 > 0 && a1 > 0 || /이익$/.test(e) && a1 < 0 ? e.replace(/(?:손실|이익)$/, '손익') : e, h = per === '9' ? '1~9월 숫자로 보면 그 속에서는' : '그 속에서는'; s = [`${n}이에요. ${h} ${m}의 몫이 가장 컸어요(${SD(b1)} → ${SD(a1)})`, `${n}입니다. ${h} ${m}의 몫이 가장 컸습니다(${SD(b1)} → ${SD(a1)})`]; }
  else if (k === 'grp') s = [wyOf(N, raw) ? `${n}이에요` : `${n}이에요. 그 속의 어느 줄 때문인지는 보고서의 표만으로 가릴 수 없어요`, `${n}입니다`];
  else if (none) s = [`${n} ${W(a)}이에요`, `${n} ${W(a)}입니다`]; else s = [`${yeyo(n)}. ${W(b)}에서 ${ro(W(a))} ${v > w ? '늘었어요' : '줄었어요'}`, `${n}입니다. ${W(b)}에서 ${ro(W(a))} ${v > w ? '늘었습니다' : '줄었습니다'}`];
  const wy = wyOf(N, raw), j = wy ? [` ${wy[1]}`, ` ${da9(wy[1])}`] : /^잡/.test(raw) ? [' 무엇인지는 보고서의 이 표에 안 적혀 있어요.', ' 무엇인지는 보고서의 이 표에 적혀 있지 않습니다.'] : ['', ''], bd = k === 'item' ? badSay(N, raw, a, b) : ['', ''], los = r.ni < 0 && y.ni < 0, pre = los ? `손실을 가장 크게 ${up ? '줄인' : '키운'} 것은 ` : `가장 크게 ${up ? '늘린' : '줄인'} 것은 `;
  return {k, n, raw, a, b, d, T, say: `${pre}${s[0]}.${j[0]}${bd[0]}`, da: `${los ? '' : '순이익을 '}${pre}${s[1]}.${j[1]}${bd[1]}`};
}
/* 어쩌다 한 번 있는 손익(회사나 땅을 판 것, 자산의 값을 깎은 것, 소송, 싸게 산 차익)이 이번 석 달에 얼마나 들었나. 있으면 이름과 금액, 주석을 거의 다 읽었는데 없으면 없다고, 못 읽은 몫이 크면 아무 말도 하지 않는다. said 는 같은 묶음에서 이미 한 말 */
const RARE = /소송|부의 ?영업권|염가매수|채무(?:면제|조정)|보험금|보험차익|위약금|과징금|합의금|손해배상|추징|종속.*처분|지배력/;
export function rareSay(N, ni, said = '') {
  if (!N?.th?.length || !ok(ni) || Math.abs(ni) < 3) return ''; const L = (N.th || []).filter(z => ['stake', 'sell', 'imp', 'retire'].includes(z[0]) || RARE.test(z[1])).map(z => [z, thOf({th: [z]})[0]?.n || easy(z[1], z[2])]), stop = (N.g || []).find(g => g[0] === '중단영업'), v = Math.abs(ni), big = L.filter(([z]) => Math.abs(z[2]) >= Math.max(3, v * .1)).sort((a, b) => Math.abs(b[0][2]) - Math.abs(a[0][2]));
  if (big.length) { /* 이름은 이익인데 값이 손실이면(앞 분기에 적은 것을 줄여 적은 것) 말하지 않는다 (한국유니온제약 채무면제이익 −21억) */ const odd = z => /이익|차익|환입/.test(z[1]) && !/손실|손익/.test(z[1]) && z[2] < 0 || /손실|손상|전입/.test(z[1]) && !/이익|손익|환입/.test(z[1]) && z[2] > 0; const A = big.filter(([z]) => !['stake', 'sell', 'imp', 'retire'].includes(z[0]) ? !odd(z) : true).filter(([z, n]) => !said.includes(n) && !said.includes(z[1].replace(/\([^)]*\)/g, '').trim())).slice(0, 2); return A.length ? `어쩌다 한 번 있는 항목으로는 ${A.map(([z, n]) => `${n.replace(/ ?(?:이익|손실|손익)$/, '').replace(/손상차손$/, '값을 깎은')} ${SD(z[2])}`).join(', ')}이 들어 있어요.` : ''; }
  /* n1: 기타손익 표의 줄을 모두 더해 맞춘 뒤 그런 항목이 없는 것을 본 곳 (tools/inrow.py) */ if (!N.n1 || stop && Math.abs(stop[1]) >= Math.max(1, v * .05) || unOf(N) > Math.max(1, v * .05) || L.some(([z]) => Math.abs(z[2]) >= Math.max(1, v * .05)) || /한 번에 크게|크게 들어간|비용으로 들어|이 들어 있어요/.test(said)) return '';
  return '영업이익 아래에 회사나 땅을 판 이익, 자산의 값을 깎은 손실처럼 어쩌다 한 번 있는 큰 항목은 없었어요.';
}
/* 순이익이 얼마에서 얼마로 */
export const niFrom = (r, y, da) => { const a = r.ni, b = y.ni, V = v => (v < 0 ? `순손실 ${W(v)}` : W(v)), g = b > 0 && a > 0 ? a / b - 1 : null, E = da ? ['늘었습니다', '줄었습니다', '바뀌었습니다', '거의 그대로입니다'] : ['늘었어요', '줄었어요', '바뀌었어요', '거의 그대로예요']; if (!ok(a, b)) return ''; if (g != null && Math.abs(g) < .005) return `순이익은 ${W(b) === W(a) ? '' : `${W(b)}에서 `}${ro(W(a))} ${E[3]}.`; if (a < 0 && b < 0) return `순손실은 ${W(a) === W(b) ? `${Math.abs(b).toFixed(1)}억 원` : W(b)}에서 ${ro(W(a) === W(b) ? `${Math.abs(a).toFixed(1)}억 원` : W(a))} ${a < b ? E[0] : E[1]}.`; if (V(a) === V(b)) { const n1 = v => `${Math.abs(v).toFixed(1)}억 원`; return `순이익은 ${n1(b)}에서 ${ro(n1(a))} ${g > 0 ? E[0] : E[1]}.`; } return `순이익은 ${V(b)}에서 ${ro(V(a))} ${g == null ? E[2] : g > 0 ? E[0] : E[1]}.`; };
