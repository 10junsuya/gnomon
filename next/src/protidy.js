// 개요의 되풀이를 줄이고 첫 줄을 만든다. 숫자를 새로 만들지 않는다: 이미 적은 금액을 빼거나, 같은 문장을 한 번만 남기거나, 방향만 말한다. 시험: node tools/test_tidy.mjs
import {niName, niFrom, netOf, backSga} from './nicname.js';
import {fair, hedged} from './proniask.js';
import {HEDGE} from './proopw.js';
import {won} from './proopw.js';
const ok = (...a) => a.every(v => v != null && isFinite(v)), bat = s => { const c = String(s).replace(/(?:\([^)]*\))+$|[^가-힣A-Za-z0-9]+$/g, '').trim().at(-1)?.charCodeAt(0); return c >= 0xac00 && c <= 0xd7a3 ? (c - 0xac00) % 28 : 0; };
const eun = s => s + (bat(s) ? '은' : '는'), iga = s => s + (bat(s) ? '이' : '가'), yeyo = s => s + (bat(s) ? '이에요' : '예요'), sq = s => String(s).replace(/[^가-힣A-Za-z0-9.%−]/g, '');
const AM = '(?:−?(?:\\d+조 ?)?[\\d,]+(?:\\.\\d+)?억|−?[\\d.]+조|\\d+조) 원', PAIR = new RegExp(`(${AM})(?: (?:이익|손실))?에서 (${AM})(?: (?:이익|손실))?(?:으로|로) (늘어|줄어|바뀌어)(?= [\\d−]| )`, 'g'), cut = a => a.replace(/[−\s]/g, '');
/* 줄 묶음 G: [{h, a: [{id, s}]}]. ① 똑같은 문장은 처음 것만 ② 앞에서 이미 적은 '얼마에서 얼마로'는 뒤에서 되풀이하지 않는다 (영업이익이 8,396억 원에서 4,520억 원으로 줄어 → 영업이익이 줄어) ③ 순이익 묶음에서 셈으로 나눈 줄이 이미 말한 몫이나 항목을 또 말하는 줄은 뺀다 */
const num = s => { const t = s.replace(/[−\s원]/g, ''), j = /([\d.]+)조/.exec(t), e = /([\d,.]+)억/.exec(t); return (j ? +j[1] * 1e4 : 0) + (e ? +e[1].replace(/,/g, '') : 0); };
const wn = v => { const n = Math.round(Math.abs(v)); return `${n >= 1e4 ? `${Math.floor(n / 1e4)}조${n % 1e4 ? ' ' : ''}` : ''}${n < 1e4 || n % 1e4 ? `${(n % 1e4).toLocaleString('ko-KR')}억` : ''} 원`; };
/* 순이익 묶음: 영업이익에 이미 든 줄(매출, 매출원가, 급여)은 빼고, 어긋난 금액을 남은 줄로 다시 셈한다. 셈으로 나눈 줄이 있으면 그 속의 총액 줄(기타비용, 금융수익)도 뺀다 */
const EF = new RegExp(`순이익을 (${AM}) (줄였|늘렸)어요`), OPS = /^(?:수익|매출액?|영업수익|매출원가|영업비용|판매비와 ?관리비|판관비|급여|원재료|종업원급여|감가상각비|경상연구개발비|연구개발비)(?:\([^)]*\))?(?: 가운데 [^ ]+)?(?:은|는) /, SUB = /^(?:기타|금융|영업외)(?:영업외)?(?:수익|비용|원가|이익|손실)(?:은|는) /;
/* 화면에는 짧은 말만 적은 줄의 셈 전체(l) */
const cal = x => x.l || x.s;
function net(a, r, y) {
  const w = a.some(x => /셈으로 나누면/.test(cal(x))), op = a.op, cutn = a.filter(x => EF.test(x.s) && (op && OPS.test(x.s) || w && SUB.test(x.s))); if (!cutn.length) return a; let b = a.filter(x => !cutn.includes(x)); const k = b.findIndex(x => /순이익이 움직인 금액과 .* 어긋나요/.test(x.s)); if (k < 0 || !ok(r?.ni, y?.ni, r?.op, y?.op)) return b;
  const T = r.ni - y.ni, left = T - (r.op - y.op) - b.reduce((s, x) => { const m = EF.exec(x.s); return s + (m ? num(m[1]) * (m[2] === '늘렸' ? 1 : -1) : 0); }, 0), any = b.some(x => EF.test(x.s)); if (Math.abs(left) > Math.max(10, Math.abs(T) * .5)) b[k] = {...b[k], s: `영업이익${any ? '과 위 항목' : ''}을 더해도 순이익이 움직인 금액과 ${wn(left)} 어긋나요. 나머지 줄은 보고서의 표에서 확실하게 읽지 못했어요.`.replace('영업이익을 더해도', '영업이익이 움직인 것만으로는')}; else b = b.filter((_, i) => i !== k); return b; }
export function tidy(G, r, y) {
  const seen = new Set(), had = new Set(), out = [];
  for (const g of G) {
    const a = []; for (const x of g.a) {
      { const q = /이렇게 적었어요\. “(.{20,}?)”/.exec(String(x.s))?.[1]; if (q) { const k = '“' + q.replace(/[^가-힣A-Za-z0-9%]/g, ''); if (seen.has(k)) continue; seen.add(k); } }   // 회사가 적은 같은 문장을 두 번 옮기지 않는다 (제룡전기)
      const parts = (/[“”]/.test(x.s) ? [String(x.s)] : String(x.s).split(/(?<=[요다]\.) /)).filter(z => { const k = sq(z); if (k.length > 14 && seen.has(k)) return false; seen.add(k); return true; }); if (!parts.length) continue;
      let s = parts.join(' '); if (/셈으로 나누면/.test(s)) s = s.replace(PAIR, (m, p, q, v) => (had.has(cut(p) + '|' + cut(q)) ? (v === '바뀌어' ? m : v) : m));
      for (const m of s.matchAll(new RegExp(`(${AM})(?: (?:이익|손실))?에서 (${AM})`, 'g'))) had.add(cut(m[1]) + '|' + cut(m[2]));
      a.push(s === x.s ? x : {...x, s});
    }
    if (g.h === '순이익') { a.op = G.some(q => q.a.some(x => /opw$/.test(x.id))); const b = net(a, r, y); if (b !== a) a.splice(0, a.length, ...b); if (!a.some(x => /어긋나요/.test(x.s))) { let k = 0; for (let i = 0; i < a.length; i++) if (EF.test(a[i].s) && !/셈으로 나누면/.test(cal(a[i])) && ++k > 3) a.splice(i--, 1); } const w = a.find(x => /셈으로 나누면/.test(cal(x))); if (w) for (let i = a.length - 1; i > 0; i--) { const x = a[i], e = x !== w && new RegExp(`순이익을 (${AM}) (?:줄였|늘렸)어요\\.$`).exec(x.s); if (e && cal(w).includes(e[1])) { a.splice(i, 1); continue; } const m = /big\d$/.test(x.id) && /^(?:3분기|올해|한 해|1~9월)[^.]*?순이익에 (.+?) (?:[\d,]+조 ?)?[\d,.]+억 원/.exec(x.s); if (m && a.some((y, j) => j !== i && y.s.includes(m[1]) && /크게 움직인/.test(y.s))) a.splice(i, 1); } }
    if (g.h === '순이익') { const pr = x => new RegExp(`(${AM}|0원)(?: (?:이익|손실|손해))?(?:에서| →) (?:순?(?:이익|손실) )?(${AM}|0원)`, 'g'), all = x => [...String(x.s).matchAll(pr())].map(m => cut(m[1]) + '|' + cut(m[2])); /* 위 줄이 같은 두 금액으로 이미 말한 항목 하나뿐이면 되풀이하지 않는다 (한진칼 2,833억) */ for (let i = a.length - 1; i > 0; i--) if (/^(?:주석|손익계산서)에서 순이익을/.test(a[i].s)) { const k = all(a[i]); if (k.length === 1 && a.slice(0, i).some(x => all(x).includes(k[0]))) a.splice(i, 1); } }
    if (a.length) out.push(a.length === g.a.length && a.every((x, i) => x === g.a[i]) ? g : {...g, a});
  }
  return out;
}
/* ── 첫 줄 ── 그래서 무엇이 바뀌었나. 금액은 바로 아래에 있으므로 방향과 가장 큰 까닭만 */
const dir = (a, b) => (!ok(a, b) ? '' : b > 0 && a > 0 ? (Math.abs(a / b - 1) < .005 ? 'eq' : Math.abs(a / b - 1) < .03 ? (a > b ? 'up1' : 'dn1') : a > b ? (a >= b * 1.5 ? 'up2' : 'up') : a <= b * .5 ? 'dn2' : 'dn') : b > 0 ? 'red' : a > 0 ? 'blk' : Math.abs(a - b) < Math.max(.5, Math.abs(b) * .03) ? 'los' : a < b ? 'los+' : 'los-');
const MID = {up1: n => `${eun(n)} 조금 늘고`, dn1: n => `${eun(n)} 조금 줄고`, eq: n => `${eun(n)} 거의 그대로고`, up: n => `${eun(n)} 늘고`, up2: n => `${eun(n)} 크게 늘고`, dn: n => `${eun(n)} 줄고`, dn2: n => `${eun(n)} 절반 넘게 줄고`, red: n => `${eun(n)} 적자로 바뀌고`, blk: n => `${eun(n)} 흑자로 바뀌고`, los: n => `${eun(n)} 비슷한 적자고`, 'los+': n => `${eun(n)} 적자가 커지고`, 'los-': n => `${eun(n)} 적자가 줄고`};
const FIN = {up1: n => `${eun(n)} 조금 늘었어요`, dn1: n => `${eun(n)} 조금 줄었어요`, eq: n => `${eun(n)} 거의 그대로예요`, up: n => `${eun(n)} 늘었어요`, up2: n => `${eun(n)} 크게 늘었어요`, dn: n => `${eun(n)} 줄었어요`, dn2: n => `${eun(n)} 절반 넘게 줄었어요`, red: n => `${eun(n)} 적자로 바뀌었어요`, blk: n => `${eun(n)} 흑자로 바뀌었어요`, los: n => `${eun(n)} 비슷한 적자예요`, 'los+': n => `${eun(n)} 적자가 커졌어요`, 'los-': n => `${eun(n)} 적자가 줄었어요`};
const good = d => /^(?:up|blk|los-)/.test(d), poor = d => /^(?:dn|red|los\+)/.test(d);
const top = x => { if (!x?.L?.length || !ok(x.T) || Math.abs(x.T) < 1) return null; const z = x.L.filter(q => ok(q.d) && q.d < 0 === x.T < 0).sort((a, b) => Math.abs(b.d) - Math.abs(a.d))[0]; return z && Math.abs(z.d) >= Math.abs(x.T) * .35 ? z : null; };
const NAME = {vol: '매출', rev: '매출', rate: '원가율(매출에서 원가가 차지하는 몫)', cogs: '매출원가', sga: '판관비', cost: '영업비용', op: '영업이익'};
/* 영업이익을 가장 크게 바꾼 것 하나와 그 금액 */
const opSay = x => { const z = top(x); if (!z || x.L.some(q => q.k === 'cost') || z.k === 'crate') return '';   /* 매출과 비용만 아는 적자 회사는 매출 전체를 까닭이라고 하지 않는다 */ const w = (NAME[z.k] || z.n || '').replace(/\(매출에서.*\)$/, ''); if (!w || w.length > 34) return ''; const los = x.los, up = z.a > z.b, adj = z.mix ? '' : /rate$/.test(z.k) ? (up ? '오른 ' : '내린 ') : up ? '늘어난 ' : '줄어든 '; return `${los ? '영업손실' : '영업이익'}을 가장 크게 ${los ? (x.T > 0 ? '줄인' : '키운') : x.T > 0 ? '늘린' : '줄인'} 것은 ${adj}${yeyo(w)}(${won(Math.abs(z.d))}).${z.k === 'sga' && x.W ? backSga(x.W, up) : ''}`; };
/* r 이번, y 1년 전, G 줄 묶음(opw 의 L 을 쓴다), mix 새로 합친 회사, N 상황 장부의 niw (순이익을 바꾼 것의 이름은 nicname.js) */
const N0 = (r, y) => ok(r.ni, y.ni) && Math.abs(r.ni - y.ni) >= .1;
/* 늘린 것과 줄인 것이 서로 크게 지웠으면 양쪽에서 가장 큰 묶음을 하나씩 */
const GRN = {'영업이익': '영업이익', '금융손익': '금융손익', '기타손익': '기타손익', '법인세': '세금', '지분법과 관계기업': '지분법 이익', '중단영업': '그만두기로 한 사업'};
const both = (W, r, y) => { const L = [['영업이익', r.op, y.op], ...(W?.g || [])].map(([n, a, b]) => ({n: GRN[n] || n, d: a - b})), up = L.filter(x => x.d > 0).sort((a, b) => b.d - a.d)[0], dn = L.filter(x => x.d < 0).sort((a, b) => a.d - b.d)[0]; return !(up && dn) ? '' : r.ni < y.ni ? `순이익을 가장 크게 줄인 것은 ${dn.n}(${won(-dn.d)}), 늘린 것은 ${up.n}(${won(up.d)})이에요.` : `순이익을 가장 크게 늘린 것은 ${up.n}(${won(up.d)}), 줄인 것은 ${dn.n}(${won(-dn.d)})이에요.`; };
/* 환율과 파생상품이 서로 메우는 회사: 하나를 떼어 까닭이라고 하지 않고, 재무 탭과 같은 자리에서 가장 크게 움직인 묶음과 두 손익이 거꾸로 움직인 것을 함께 말한다 (LIG디펜스앤에어로스페이스: 기타손익 66억 → 1,063억 손실) */
const SDW = v => (Math.abs(v) < .05 ? '0원' : `${wn(v)} ${v < 0 ? '손실' : '이익'}`), HGEN = '환율과 파생상품 손익은 서로 메우는 쪽으로 움직여서 하나만 까닭으로 꼽지 않았어요.';
export function hedgeSay(W, r, y) {
  const T = r.ni - y.ni, L = [['영업이익', r.op, y.op], ...(W?.g || [])].map(([n, a, b]) => ({n: GRN[n] || n, a, b, d: a - b})), g0 = L.filter(x => x.d * T > 0).sort((p, q) => Math.abs(q.d) - Math.abs(p.d))[0]; if (!g0 || Math.abs(g0.d) < Math.abs(T) * .35) return HGEN;
  const los = r.ni < 0 && y.ni < 0, H = (W?.th || []).filter(z => z[0] === 'fx' || HEDGE.test(z[1])), leg = f => H.filter(f).reduce((s, z) => [s[0] + z[2], s[1] + z[3]], [0, 0]), F = leg(z => z[0] === 'fx'), D = leg(z => z[0] !== 'fx'), pr = Math.abs(F[0] - F[1]) >= 1 && Math.abs(D[0] - D[1]) >= 1 && (F[0] - F[1]) * (D[0] - D[1]) < 0;
  return `${los ? `손실을 가장 크게 ${T > 0 ? '줄인' : '키운'}` : `가장 크게 ${T > 0 ? '늘린' : '줄인'}`} 것은 ${yeyo(g0.n)}(${g0.n === '세금' ? `${wn(g0.b)} → ${wn(g0.a)}` : `${g0.a * g0.b > 0 ? wn(g0.b) : SDW(g0.b)} → ${SDW(g0.a)}`}). ${pr ? '환율과 파생상품은 거꾸로 움직였어요.' : '환율과 파생상품 손익은 서로 메우는 쪽으로 움직였어요.'}`;
}
export function gist(r, y, G, mix, W) {
  if (!r || !y) return ''; const R = dir(r.rev, y.rev), O = dir(r.op, y.op), N = dir(r.ni, y.ni), all = G.flatMap(g => g.a), A = [];
  if (R && O) A.push(good(R) && good(O) && R[0] === 'u' && O[0] === 'u' ? `매출과 영업이익이 모두 늘었어요.` : /^dn/.test(R) && /^dn/.test(O) ? `매출과 영업이익이 모두 줄었어요.` : `${MID[R]('매출')}, ${FIN[O]('영업이익')}.`); else if (R) A.push(`${FIN[R]('매출')}.`); else if (O) A.push(`${FIN[O]('영업이익')}.`);
  const ow = all.find(x => /opw$/.test(x.id)), n0 = niName(W, r, y), nn = fair(W, n0); if (N0(r, y)) A.push(niFrom(r, y));
  if (!A.length) return ''; if (nn) A.push(nn.say); else if (n0) A.push(hedged(W, n0) || n0.k !== 'op' && netOf(W) ? hedgeSay(W, r, y) : n0.k === 'op' ? '' : both(W, r, y)); if (!A.at(-1)) A.pop(); if ((!nn || nn.k === 'op') && O && O !== 'eq' && !/1$/.test(O)) { const s = ow && opSay({...ow, los: r.op < 0 && y.op < 0}); if (s) { if (nn) A.pop(); A.push(s); } }
  if (mix) A.push(`${iga(mix.head)} 섞인 숫자예요.`); return A.join(' ').replace(/에서 (?:순손실 |순이익 )?0원으로/, '에서 거의 0원으로').replace(/ 그 속의 어느 줄 때문인지는 보고서의 표만으로 가릴 수 없어요\./, m => (all.some(x => /^주석에서 순이익을/.test(x.s)) ? '' : m)).replace(/매출은 비슷한 적자고/, '매출은 아직 거의 없고').replace(/매출은 비슷한 적자예요/, '매출은 아직 거의 없어요').replace(/매출(은|이) 적자로 바뀌/, '매출$1 마이너스로 바뀌').replace(/매출은 흑자로 바뀌고/, y.rev < 0 ? '매출은 플러스로 바뀌고' : '1년 전에는 거의 없던 매출이 생기고').replace(/매출은 흑자로 바뀌었어요/, y.rev < 0 ? '매출은 플러스로 바뀌었어요' : '1년 전에는 거의 없던 매출이 생겼어요');
}
