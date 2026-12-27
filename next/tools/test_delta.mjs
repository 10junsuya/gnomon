/* '이번 분기에 달라진 것'의 시험. 모든 회사.  node tools/test_delta.mjs [보여줄 종목코드들]
 숫자가 그 줄의 말(칸, 때, 방향)과 맞는지 재무 자료로 다시 셈하고, 공시 줄은 번호의 금액과 갈래가 맞는지, 옛 계약의 정정을 새 공시처럼 적지 않았는지 본다 */
import fs from 'fs'; import {delta, intro, LQ, moveSay} from '../src/prodelta.js'; import NIB from '../src/nibelow.js'; import {agoRaw, noAgo, mix, y0} from '../src/prowas.js';
const PB = new URL('../public/', import.meta.url), rd = f => { try { const s = fs.readFileSync(new URL(f, PB), 'utf8'); return s; } catch { return null; } }, js = (f, k) => { const s = rd(f); return s && JSON.parse(s.slice(s.indexOf(k) + k.length).replace(/;?\s*$/, '')); };
const P = js('prokr.js', 'window.PROKR='); let P0 = P; const show = process.argv.slice(2);
export const table = t => { const c = P.co[t], out = {}; c[7].forEach((r, i) => { const o = {}; P.cols.forEach((k, j) => { o[k] = r ? r[j] : null; }); out[P.Q[c[6] + i]] = o; }); for (const q in out) { const a = agoRaw(P, t, q), z = out[y0(q)]; if (a) Object.defineProperty(out[q], 'ago', {value: mix(z, a), enumerable: false}); else if (noAgo(P, t, q)) Object.defineProperty(out[q], 'ago', {value: null, enumerable: false}); } return out; };
let n = 0, bad = [], st = {}, len = 0; const BAD = /undefined|NaN|null|\[object|Infinity(?! [A-Z])|  |−−|\.\.|,,/, NO = /매수|매도|목표가|저평가|전망|예상/;
for (const t of show.length ? show : Object.keys(P.co)) {
  const D = table(t), X = js(`evx/${t}.js`, '"]='), one = js(`one/${t}.js`, '"]='), G = delta({P, t, D, X: X?.i, one}), I = intro(P, t, one), L = G.flatMap(g => g.a);
  if (show.length) { console.log('\n##', t, P.co[t][0], '\n ', I?.s); G.forEach(g => { console.log(' [' + g.h + ']'); g.a.forEach(a => console.log('   ', a.s)); }); continue; }
  const T = (w, c) => { n++; if (!c) bad.push([t, P.co[t][0], w]); };
  if (!D[LQ]) { st.noq = (st.noq || 0) + 1; continue; }
  T('묶음이 없음', G.length > 1); T('소개 없음', !!I); L.forEach(a => { len++; if (!/^w/.test(a.id)) T('이상한 글자: ' + a.s, !BAD.test(a.s)); if (!/^[we]/.test(a.id)) T('권유, 전망: ' + a.s, !NO.test(a.s.replace('염가매수', ''))); }); T('되풀이', new Set(L.map(a => a.id)).size === L.length);
  if (I) T('소개 ' + I.s, !BAD.test(I.s) && I.s.length < (I.sp ? 330 : 190));
  for (const g of G) st[g.h] = (st[g.h] || 0) + (g.a.some(a => !a.dim) ? 1 : 0);
  /* 방향: '늘었어요'면 이번이 크고, 문장의 두 금액이 그 칸의 값 */
  for (const a of L.filter(a => a.k && a.id !== 'sea' && !/^ni\d/.test(a.id))) { const w = D[LQ][a.k], b = (['inv', 'ar', 'cash', 'liab', 'capex', 'cfo'].includes(a.k) ? D[y0(LQ)] : 'ago' in D[LQ] ? D[LQ].ago : D[y0(LQ)])[a.k], s = moveSay(a.k, w, b); T(`${a.k} 말과 숫자 ${a.s}`, a.s.startsWith(s) && (!/늘었어요\.$|흑자가 됐어요\.$/.test(s) || w > b) && (!/줄었어요\.$/.test(s) || (/손실/.test(s) ? w > b : w < b))); }
  /* 영업이익과 순이익 사이의 줄: 영업이익에 모두 더하면 순이익이고, 이번 순이익이 화면과 같고, 말한 방향이 셈과 같다 */
  const NL = L.filter(a => /^ni\d/.test(a.id)); if (NL.length) { const N = NIB[t], up = i => N.b.reduce((s, b) => s + b[i], 0); T('순이익 줄의 합', Math.abs(D[LQ].op + up(1) - D[LQ].ni) <= Math.max(2, Math.abs(D[LQ].ni) * .01) && Math.abs(N.p[0] + up(2) - N.p[1]) <= Math.max(2, Math.abs(N.p[1]) * .01)); for (const a of NL) T('순이익 줄 ' + a.s, N.b.some(b => a.s.startsWith(b[0]) && (b[1] > b[2]) === a.s.endsWith('늘렸어요.'))); st.ni줄 = (st.ni줄 || 0) + 1; }
  for (const a of L.filter(a => a.no)) { const i = X.i.find(z => z.no === a.no || z.fix?.some(f => f[1] === a.no)); T('공시 번호', !!i); T('자회사의 일을 회사 일처럼 ' + a.s, !i.sub || /자회사/.test(a.s)); if (i.d < '20260701') T('옛 공시를 새것처럼 ' + a.s, /고친 공시예요/.test(a.s) || a.stop && (a.stop.e || a.stop.f || a.stop.held)); }
}
/* 이름난 틀림: 빌리는 돈을 투자라고 함(제주항공), 고친 계약의 처음 금액(코오롱글로벌), 보험사의 매출 자리, 재고의 대부분이 땅, 매출에 든 지분법이익 */
if (!show.length) for (const [t, yes, no] of [['294090', /법원이 기존 판결을 취소했다고 공시했어요/, /994억/], ['089590', /건물을 2067년 4월까지 빌리기로 했어요\. 빌리는 값은 516억 원/, /시설투자 ‘건물’/], ['089590', /빚 1,751억 원을 대신 갚겠다고 약속/, null], ['003070', /5,183억 원\(2026년 8월 값\)에서 1조 150억 원으로 바뀌었어요\. 2023년 12월에 처음 낸 금액은 4,339억 원이에요/, null], ['088350', /1~9월 28조 8,852억 원/, null], ['000370', /‘매출’ 대신 보험수익/, null], ['452260', /2,495억 원은 팔 물건이 아니라 건물을 지을 땅/, null], ['210980', /15%\(442억 원\)는/, null], ['006280', /1,220억 원\(2025년 12월 값\)에서 1,421억 원으로 바뀌었어요\. 2023년 7월에 처음 낸 금액은 1,194억 원이에요\. 공시에 적은 까닭/, null], ['009580', /올해 과징금 581억 원을 부과받았어요\. 1~9월 비용에/, null], ['008870', /한 해 순이익에 유형자산손상차손 132억 원이 비용으로/, null], ['071320', /1년 안에 갚을 차입금과 사채는 1조 2,137억 원/, null], ['003470', /영업이익이 1년 전 391억 원에서 537억 원/, null], ['111770', /SCOTT SPORTS SA에 빌려준 2,593억 원의 갚을 날을 늦춰/, /17667/], ['115160', /최대주주가 변대규/, null]]) {
  const X = js(`evx/${t}.js`, '"]='), S = delta({P, t, D: table(t), X: X?.i, one: js(`one/${t}.js`, '"]=')}).flatMap(g => g.a).map(a => a.s).join('\n'); n++; if (!yes.test(S) || no?.test(S)) bad.push([t, P.co[t][0], String(yes), S.slice(0, 1500)]);
}
if (!show.length) { console.log('시험', n, '떨어짐', bad.length, '줄', len, st); bad.slice(0, 40).forEach(b => console.log(...b)); process.exit(bad.length ? 1 : 0); }
