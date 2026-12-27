// 개요의 '이번 분기에 달라진 것'과 회사 소개 한 줄. 상황 장부(projb)가 없는 회사도 우리 자료만으로 만든다: 재무, 공시 제목과 금액, 업종 견주기, 계절.
// 셈으로 나온 사실만 적고 까닭은 적지 않는다. 회사가 적은 까닭은 원문 줄이 있을 때만(지난해 사업보고서) 따로 붙인다. 시험: node tools/test_delta.mjs
import {saidOf} from './mktday.js';
import {alive} from './live.js';
import {bigAfter, capOf, won as wonB} from './bigafter.js';
import {season, among, back} from './prodrive.js';
import {BIZ} from './prohold.js';
import {enough} from './projb.js';
import NIB from './nibelow.js';
import {agoOf, agoRaw, noAgo, mix, prevOf, reOf, y0} from './prowas.js';
import {fixAmt} from './profix.js';
import {rateOf} from './evline.js';
import {nowStops, verdict, owed} from './nowbig.js';
import {buys, bigBuys, mixOf, kindOf, newKin} from './newco.js';
import {opWhere, niWhere} from './proopw.js';
import {insSay, landSay, equitySay} from './pronote.js';
import {bigSay, oweSay} from './pronote.js';
import {splitOf, splitSay, cutNow, away, again, NOWD} from './prosplit.js';

export const LQ = '2026Q3';
export const FIN = /은행|증권|보험|금융|투자·신탁/, NM = {rev: '매출', op: '영업이익', ni: '순이익', inv: '재고자산', ar: '매출채권', cash: '현금성자산', liab: '부채', capex: '설비투자(CAPEX)', cfo: '영업현금흐름', sga: '판관비'};
const bat = s => { const c = s.replace(/\([^)]*\)$|[^가-힣A-Za-z0-9]+$/g, '').trim().at(-1)?.charCodeAt(0); return c >= 0xac00 && c <= 0xd7a3 ? (c - 0xac00) % 28 : /[lmnr136780]$/i.test(s) ? 1 : 0; };
export const iga = s => s + (bat(s) ? '이' : '가'), eun = s => s + (bat(s) ? '은' : '는'), ro = s => { const b = bat(s); return s + (b && b !== 8 ? '으로' : '로'); };
export const won = v => { if (Math.abs(v) < .05) return '0원'; const a = Math.abs(v), n = Math.round(a), j = Math.floor(n / 1e4), r = n % 1e4; return `${v < 0 && a >= .05 ? '−' : ''}${a < 10 ? a.toFixed(1) : j >= 10 ? `${(a / 1e4).toFixed(1)}조` : j ? `${j}조${r ? ` ${r.toLocaleString('ko-KR')}` : ''}` : n.toLocaleString('ko-KR')}${j && (j >= 10 || !r) ? '' : '억'} 원`; };
const sg = v => (Math.abs(v) < .05 ? '0원' : `${v > 0 ? '+' : '−'}${won(Math.abs(v))}`), pc = v => `${Math.abs(v) >= 1000 ? Math.round(Math.abs(v)).toLocaleString('ko-KR') : Math.abs(v).toFixed(1)}%`, md = d => `${+d.slice(4, 6)}월 ${+d.slice(6, 8)}일`, qn = q => `${+q[5]}분기`;

/* ── 소개 ── o = {s: [[이름, 비중]], n: [이름], q: 원문 줄, r: 접수번호} */
const same = (a, b) => { const f = s => s.replace(/[\s·,()/]/g, ''); return f(a).includes(f(b)) || f(b).includes(f(a)); };
/* 공장 자리나 나라 이름은 물건이 아니다. 물건과 섞여 있으면 뺀다 */
const SPOT = /(?:캠퍼스|공장|사업장|본사|법인)$|^(?:서울|부산|대구|인천|대전|울산|세종|경기|강원|제주|수원|용인|안산|안양|시흥|시화|반월|평택|화성|이천|안성|김포|파주|오산|군포|광양|여수|포항|구미|경주|경산|김해|창원|마산|진주|양산|거제|천안|아산|당진|서산|청주|진천|음성|충주|군산|익산|전주|완주|김천|칠곡|온산|오창|오송|향남|발안|남동|송도|부평)(?:시|군|구|읍)?\d*$/, LAND = /^(?:국내|해외|내수|수출|한국|대한민국|미국|중국|일본|베트남|인도|인도네시아|유럽|북미|미주|아메리카|아시아|동남아|남미|중남미|중동|러시아|독일|영국|프랑스|태국|대만|멕시코|브라질|폴란드|체코|슬로바키아|헝가리|터키|튀르키예|말레이시아|싱가포르|필리핀|호주|캐나다|아프리카|오세아니아|홍콩)(?: ?(?:지역|등|외))?$/;
export const spot = x => SPOT.test(x.trim()) || LAND.test(x.trim());
export function intro(P, t, o0) {
  const z = intro0(P, t, o0), e = z && splitOf(P, t).find(e => e.d >= '20260101' && e.d <= NOWD && (away(e) || e.k === 'born' || ['in', 'buy'].includes(e.k) && e.eff && (e.rv || e.a))); if (!e) return z;
  return {...z, s: `${z.s.replace(/ 제품별 매출 비중은 사업보고서에서 확실하게 읽지 못해 적지 않았어요\./, e.k === 'born' ? '' : '$&')} ${splitSay(e)}${z.k === 's' && !z.now && away(e) ? ' 이 비중은 떼어 내기 전이에요.' : ''}`, sp: e};
}
/* 소개 자료에는 비중이 없는데 제품 탭에는 매출 표가 있는 곳(fact 의 sold): 같은 표를 쓴다. k 는 표의 합 ÷ 회사 전체 매출. 1에 가까울 때만 비중을 말하고, 아니면 제품 탭에 있다고만 한다 */
export function soldOf(z) {
  if (!z?.r?.length) return null; if (z.gp) return {s: `이 회사는 매출 대신 ${z.gp}을 나눠 적었어요. 그 표는 제품 탭에 있어요.`, q: z.r.slice(0, 3).map(r => r[6]).filter(Boolean), k: ''}; const name = r => { const f = x => (x || '').replace(/^[\s.\-]+|\([^)]*\)/g, '').replace(/(?<=^|\s)([가-힣]) (?=[가-힣](?:\s|$))/g, '$1').replace(/\s+/g, ' ').trim(), plain = /^(?:제품|상품|용역|기타|공사|서비스|임대)?(?:매출액?|수익|등)?$/, n = f(r[1]), g = f(r[0]); return !n || plain.test(n.replace(/\s|및|,/g, '')) ? (g && !plain.test(g.replace(/\s|및|,/g, '')) ? g : n) : n; }, m = new Map();
  z.r.forEach(r => { if (r[4] >= 0) { const n = name(r), o = m.get(n) || [0, []]; o[0] += r[4]; o[1].push(r[6]); m.set(n, o); } }); const L = [...m].sort((x, y) => y[1][0] - x[1][0]).filter(x => x[1][0] >= 1).slice(0, 3), good = L.length > 0 && L.every(([n]) => n.length > 1 && n.length <= 30 && !/^(?:제품|상품|용역|기타|종속|자회사)/.test(n));
  if (z.k >= .9 && z.k <= 1.1 && good) return {s: `2025년 매출 비중은 ${L.map(([n, v]) => `${n.replace(/\s*,\s*/g, '·')} ${v[0].toFixed(1)}%`).join(', ')}예요.`, q: L.flatMap(x => x[1][1]).filter(Boolean).slice(0, 4), k: 's'};
  /* 비중은 못 적어도 무엇을 파는지는 말한다 */ const N = [...m].sort((x, y) => y[1][0] - x[1][0]).map(([n]) => n.replace(/\s*,\s*/g, '·')).filter(n => n.length > 1 && n.length <= 30 && !/^(?:제품|상품|용역|기타|종속|자회사|연결|내부|조정|수수료|임대|서비스|공사|매출)|조정|제거|^(?:국내|해외|내수|수출|본사)$/.test(n)).slice(0, 3), sum = z.k && (z.k < .9 || z.k > 1.1);
  if (N.length) return {s: `사업보고서의 매출 표에 적은 것은 ${N.join(', ')}${bat(N.at(-1)) ? '이에요' : '예요'}.${sum ? (z.k < .6 ? ` 이 표는 회사 매출의 ${Math.max(1, Math.round(z.k * 100))}%만 담고 있어서 비중은 제품 탭에만 적었어요.` : ' 표의 합이 회사 전체 매출과 달라서 비중은 제품 탭에만 적었어요.') : ''}`, q: z.r.slice(0, 3).map(r => r[6]).filter(Boolean), k: ''};
  return {s: sum ? '제품별 매출 표는 제품 탭에 있어요. 표의 합이 회사 전체 매출과 달라서 여기에는 비중을 적지 않았어요.' : '제품별 매출 표는 제품 탭에 있어요.', q: z.r.slice(0, 3).map(r => r[6]).filter(Boolean), k: ''};
}
/* 품목 자리에 고객을 가린 이름('D사 등')이 든 줄은 같은 줄의 다른 글 칸을 쓴다 (코스메카코리아) */
const CN = /^[A-Z] ?(?:사|社)(?: ?등)?$/, uncust = (n, q) => (CN.test(n) ? String(q || '').split('|').map(z => z.trim()).find(z => z.length > 2 && /[가-힣]/.test(z) && !CN.test(z) && !/\d{2}|^(?:화장품|제 ?품|상 ?품|용 ?역|기 ?타|내 ?수|수 ?출)$/.test(z)) || n : n);
/* 소개가 고른 줄보다 더 큰데 빠진 줄. 이름이 '용역', '상품', '기타'라 뺐던 것이 첫 줄에서 사라져 비중을 잘못 알게 했다 (인터엠 용역 12.4%, 카스 상품 37.7%, 두산 39.4%)
   ① 소개의 원문 줄(q)에 비중까지 있는 것은 제자리에 넣고 ② 제품 탭의 매출 표가 회사 전체와 맞으면 거기서 빠진 큰 줄을 뒤에 덧붙인다 */
const cellP = q => { const z = String(q || '').split('|').map(x => x.trim()), v = z.map(x => (/^\d{1,3}(?:\.\d+)?%?$/.test(x) ? parseFloat(x) : null)); const i = v.findLastIndex(x => x != null && x <= 100); return i > 0 ? [z, v[i]] : null; };
export function skipped(L, o) {
  const has = p => L.some(x => Math.abs(x[1] - p) < .15); if (L.length < 2 || !(o.q || []).length) return; const ok = o.q.map(cellP), hit = ok.filter(z => z && has(z[1])).length; if (hit < 2) return;
  for (const z of ok) { if (!z || has(z[1]) || z[1] <= Math.min(...L.map(x => x[1])) || L.reduce((s, x) => s + x[1], 0) + z[1] > 100.5) continue; const n = z[0].slice(0, -1).find(x => /^(?:용역|상품|제품|서비스|임대|공사|기타)(?: ?매출)?$/.test(x)); if (n) L.push([n.replace(/ ?매출$/, ''), z[1]]); }
  L.sort((x, y) => y[1] - x[1]);
}
export function leftOut(L, z) {
  if (!z?.r?.length || !(z.k >= .97 && z.k <= 1.03)) return ''; const m = new Map(); z.r.forEach(r => { const n = (r[1] || r[0] || '').replace(/\s+/g, ' ').trim(); if (r[4] > 0 && n) m.set(n, (m.get(n) || 0) + r[4]); }); if ([...m.keys()].some(n => /제거|조정|내부 ?거래/.test(n))) return ''; const all = [...m], sum = all.reduce((s, x) => s + x[1], 0), S = L.reduce((s, x) => s + x[1], 0); if (sum < 98 || sum > 102) return '';
  const lo = L.length >= 3 ? Math.min(...L.map(x => x[1])) : 0, sn = x => x.replace(/[^가-힣A-Za-z0-9]/g, ''), miss = all.filter(([n, p]) => p > Math.max(lo, 5) + .7 && !L.some(x => Math.abs(p - x[1]) < .7 || sn(n) === sn(x[0]))).sort((a, b) => b[1] - a[1]).slice(0, 2); if (!miss.length || S + miss.reduce((s, x) => s + x[1], 0) > 101) return '';
  const nm = n => { const k = n.replace(/ /g, ''); return /^(?:기타|그외|그밖)(?:매출|수익|등|제품|상품|부문)?$/.test(k) ? '기타로 묶은 것' : /^(?:상품|제품|용역|임대)(?:매출|수익)?$/.test(k) ? k.replace(/매출|수익/, '') : n.length > 26 ? n.split(/,\s*/)[0].slice(0, 24) + ' 등' : n.replace(/\s*,\s*/g, '·'); }, T = miss.map(([n, p]) => `${nm(n)} ${p.toFixed(1)}%`).join(', '); return ` 이 밖에 ${T}도 있어요.`;
}
/* 올해 1~9월에 무엇으로 벌었나: 3분기보고서의 제품 표(PROFACT 의 now, tools/prosaleq.py). 합이 매출과 맞는 표만 들어 있다. 별도 매출의 표(sep)는 별도로 보는 회사만 쓴다
   이름: 품목 이름을 쓰고, '제품'이나 '상품'뿐이면 묶음 이름, 'HA'나 "LATCH ASS'Y류"처럼 알 수 없는 이름에는 원문 줄의 설명을 붙인다. 이름이 같은 줄은 더한다 */
const VOID = /^(?:제ㆍ?품|상 ?품|제 ?품|용 ?역|기 ?타|서비스|임대|제\/상품|상품\/제품|제품\/상품|제품 ?및 ?상품|매출|수 ?출|내 ?수|공사|기타매출|제품매출|상품매출)(?: ?(?:매출|수익|등|외))?$/, HOLD = /배당 ?금?|로열티|상표|브랜드|경영 ?자문|지주/, FOG = n => !/[가-힣]{2}/.test(n) || /^[A-Z]{1,5}$/.test(n);
const clip = s => s.replace(/\s+/g, ' ').split(/(?:,|\/| 및 |·|ㆍ)/)[0].trim().slice(0, 16).trim();
export function nowRows(t) {
  const z = globalThis.window?.PROFACT?.[t]?.now; if (!z?.r?.length) return null; const m = new Map(), fog = [];
  for (const [g0, n0, , a, p, , q] of z.r) { if (!(p > 0)) continue; const g = String(g0 || '').split(',').map(x => x.trim()).filter(x => x && !VOID.test(x)).at(-1) || '', n = String(n0 || '').replace(/(?:제 품|상 품)(?= ?\S)/g, '').replace(/시 공/g, '시공').replace(/\s+/g, ' ').trim(); let k = n && !VOID.test(n) && n.length <= 24 ? n : g || (VOID.test(n) ? n : clip(n)); if (/^기 ?타/.test(n) && !g || /^(?:제품|상품|용역|기타|매출|및|외|\/|,)+$/.test(k.replace(/\s/g, '')) && k.length > 3) k = '기타'; else if (/^기 ?타(?:제품|상품|매출)?$/.test(n) && g) k = `${g} 기타`;
    if (FOG(k)) { const c = String(q || '').split('//')[0].split('|').map(x => x.trim()).find(x => x !== k && /[가-힣]{2}/.test(x) && !VOID.test(x) && !/수 ?출|내 ?수|합 ?계|:|특징/.test(x) && !/^[\d,.% ]+$/.test(x)); if (c) { const w = clip(c); if (w.length > 1) { fog.push(w); k = `${k}(${w}${c.length > w.length ? ' 등' : ''})`; } } }
    m.set(k, (m.get(k) || 0) + p); }
  const L = [...m].sort((x, y) => (x[0].endsWith('기타') ? 1 : 0) - (y[0].endsWith('기타') ? 1 : 0) || y[1] - x[1]), S = L.reduce((s, x) => s + x[1], 0); return L.length && S > 90 && S < 112 ? {L, sep: z.sep, no: z.no, q: z.r.slice().sort((x, y) => y[4] - x[4]).slice(0, 4).map(r => r[6]).filter(Boolean)} : null;
}
function introNow(P, t) {
  const z = nowRows(t), ind = BIZ[t]?.x ? BIZ[t].i[0] : P.co[t]?.[2]; if (!z || FIN.test(ind || '')) return null; const own = P.co[t]?.[3] !== '연결' || P.own?.includes(t); if (z.sep && !own) return null;
  const top = z.L.filter(x => x[1] >= 5).slice(0, 3); if (!top.length || top.every(x => VOID.test(x[0]) || /기타$/.test(x[0]) || spot(x[0]))) return null; if (z.L.some(x => (VOID.test(x[0]) || /기타$/.test(x[0])) && x[1] >= 45) || /^(?:직접|간접|직판|대리점|온라인|오프라인|통신판매|계열|비계열|계열사)$/.test(top[0][0]) || top[0][1] > 101) return null;   /* 가장 큰 쪽이 '기타'면 아무것도 알려 주지 못한다 */ if (!z.sep && top.every(x => HOLD.test(x[0]))) return null; const P1 = v => `${+v.toFixed(1)}%`, a = ind && ind !== '기타' ? `${ind} 업종이에요. ` : '', left = z.L.reduce((s, x) => s + x[1], 0) - top.reduce((s, x) => s + x[1], 0), ds = top.map(x => /\(([^()]*)\)$/.exec(x[0])?.[1]), all1 = top.length > 1 && ds[0] && ds.every(d => d === ds[0]); if (all1) top.forEach((x, i) => { top[i] = [x[0].replace(/\([^()]*\)$/, ''), x[1]]; });
  return {s: `${a}올해 1~9월 매출${top.length === 1 && top[0][1] >= 90 ? `의 ${P1(top[0][1])}가 ${ro(top[0][0])}에서`.replace(/(?:으로|로)에서$/, '에서') + ' 나왔어요.' : `은 ${top.map(x => `${x[0].replace(/\s*,\s*/g, '·')} ${P1(x[1])}`).join(', ')}${left >= 1 ? `, 그 밖 ${P1(left)}` : ''}예요.${all1 ? ` 앞의 ${['', '', '둘', '셋'][top.length]}은 모두 ${ds[0]}${bat(ds[0]) ? '이에요' : '예요'}.` : ''}`}`, q: z.q, r: z.no, k: 's', now: 1};
}
/* 지주회사: 표에 지주회사가 직접 받은 배당금과 로열티만 있을 때, 그것이 연결 매출의 얼마인지를 말한다 */
function holdSay(P, t, z, a) { const L = (z?.r || []).filter(r => r[4] >= 5), n = P.co[t]; if (n[3] !== '연결' || !(z?.k < .3) || !L.length || !L.every(r => HOLD.test(`${r[0]} ${r[1]}`) || /임대|용역|기타|영업수익/.test(`${r[0]} ${r[1]}`)) || !L.some(r => HOLD.test(`${r[0]} ${r[1]}`))) return null; return {s: `${a} 지주회사라 2025년 연결 매출의 ${Math.min(99, Math.round((1 - z.k) * 100))}%는 자회사들이 벌었어요. 이 회사가 직접 번 것은 ${[...new Set(L.map(r => (r[1] || r[0]).replace(/\s+/g, ' ').trim()))].slice(0, 2).join(', ')}예요.`.replace(/(수익|료|금)예요\.$/, (_, w) => `${w}${w === '료' ? '예요' : '이에요'}.`).trim(), q: L.slice(0, 3).map(r => r[6]).filter(Boolean), r: globalThis.window.PROFACT[t].r, k: ''}; }
function intro0(P, t, o0) {
  const nw = introNow(P, t); if (nw) return nw;
  const ind = BIZ[t]?.x ? BIZ[t].i[0] : P.co[t]?.[2], a = ind && ind !== '기타' ? `${ind} 업종이에요.` : '', S0 = (o0?.s || []).filter(x => x[1] >= 1), land = S0.length > 0 && S0.every(x => LAND.test(x[0].trim())), o = o0 && {...o0, s: S0.length && !land && spot(S0[0][0]) ? [] : S0.filter(x => land || !spot(x[0])), n: (o0.n || []).filter(x => !spot(x)), m: (o0.m || []).filter(x => !spot(x))}, L = o?.s || [];
  if (land) return {s: `${a} 2025년 매출은 지역별로 ${L.map(x => `${x[0]} ${x[1]}%`).join(', ')}예요. 제품별 매출은 찾지 못했어요.`.trim(), q: o.q, r: o.r, k: 's'};
  if (L.length) skipped(L, o);
  if (L.length) { L.forEach((x, i) => { L[i] = [uncust(x[0], o.q?.[i]).replace(/\s*,\s*/g, '·'), x[1]]; }); const top = L[0], w = L.length === 1 || top[1] >= 90 && L.reduce((s, x) => s + x[1], 0) <= 101 ? `${o.y || '2025년'} 매출의 ${top[1]}%가 ${ro(top[0]).slice(0, top[0].length)}에서 나왔어요.` : `${o.y || '2025년'} 매출 비중은 ${L.map(x => `${x[0]} ${x[1]}%`).join(', ')}예요.${L.reduce((s, x) => s + x[1], 0) > 101 ? ' 부문끼리 판 것을 빼기 전이라 더하면 100%가 넘어요.' : ''}`; const left = leftOut(L, globalThis.window?.PROFACT?.[t]?.sold); return {s: `${a} ${w}${left}${o.g ? ` ${o.g}` : ''}`.trim(), q: o.q, r: o.r, k: 's'}; }
  if (FIN.test(ind || '')) return {s: a, q: [], k: ''}; const hs = holdSay(P, t, globalThis.window?.PROFACT?.[t]?.sold, a); if (hs) return hs; const h = soldOf(globalThis.window?.PROFACT?.[t]?.sold); if (h) return {...h, s: `${a} ${h.s}`.trim(), r: globalThis.window.PROFACT[t].r}; return {s: `${a} 제품별 매출 비중은 사업보고서에서 확실하게 읽지 못해 적지 않았어요.`.trim(), q: [], r: o?.r, k: ''};
}

/* ── 큰 공시 ── X = evx 의 줄. 이번 분기 첫날 뒤의 것. 고친 공시는 금액이 바뀐 계약만, 처음 금액과 함께 적는다 */
const RANK = {own: 0, reorg: 0, fraud: 0, merge: 1, red: 1, mkt: 2, end: 2, stop: 2, halt: 2, paid: 3, cb: 3, raise: 3, free: 4, sell: 3, ma: 3, inv: 3, con: 3, guar: 3, lend: 3, law: 2, loss: 3, loan: 5, ceo: 5};
const QUIET = /병합|전자등록|액면|신주인수권증서|단기과열|시간외|결산 관련|투자유의안내 \(투자경고|투자경고종목|투자주의종목|공매도|기타 시장 안내 \((추가상장|변경상장|매매거래정지 해제)|해제|자율공시|권리락|배당락/, WORD = {own: '최대주주 관련', reorg: '회생, 부도', fraud: '횡령, 배임', merge: '합병, 분할', red: '감자', mkt: '거래소 조치', end: '계약 해지', stop: '영업정지, 사고', halt: '영업정지, 사고', paid: '유상증자', cb: '전환사채', raise: '증자, 사채', free: '무상증자', sell: '자산 처분', ma: '지분 취득', burn: '자기 주식 소각', inv: '시설투자', guar: '채무보증', lend: '금전 대여', con: '공급계약', law: '소송, 제재', loss: '손실', loan: '단기차입', ceo: '대표이사'};
const base = s => s.replace(/\(.*?\)|\)|\s|결정$|발행/g, '').slice(0, 12), N = s => { const x = String(s || '').replace(/[,\s]/g, ''); return /^\d+(\.\d+)?$/.test(x) ? +x : null; };
/* '25,131,559,824 6.24' 처럼 금액과 비율이 한 칸에 있는 고친 값에서 금액만 */
export const amtIn = s => { const m = /\d{1,3}(?:,\d{3}){2,}|\d{7,}/.exec(String(s || '')); return m ? +m[0].replace(/,/g, '') : null; };
export function bigEv(I, {from = '20260701', sales = null, liq = 0} = {}) {
  const out = [], seen = {}, A = I || [];
  for (const i of A) {
    if (!(i.ty in RANK) || i.off) continue; const f = (i.fix || []).filter(x => x[0] >= from && (x[1] !== (i.no0 || i.no) || i.old));
    if (i.d < from || i.old && (i.old !== 1 && +String(i.old).slice(0, 8) < +from || i.old === 1 && i.ty === 'con' && !i.u)) {   // 앞서 낸 것을 이번에 고침: 금액이 바뀐 것만. 이번 분기의 첫 고침 앞 값에서 마지막 값으로
      const Z = f.map(([d, no, rs = []]) => ({d, no, r: rs.map(x => [x, amtIn(x[1]), amtIn(x[2])]).find(([x, a, b]) => /계약금액|투자금액|취득금액|양수금액|처분금액|양도금액/.test(x[0].replace(/\s/g, '')) && a && b)})).filter(z => z.r).sort((x, y) => (x.d + x.no > y.d + y.no ? 1 : -1));
      const x = Z.length && fixAmt(i); if (x) { const b = x.v, z = Z.at(-1), kin = A.find(x => x !== i && x.ty === i.ty && x.t === i.t && String(x.old || '').length === 8); if ((Math.abs(b / Z[0].r[1] - 1) >= .01 || Math.abs(b / x.p - 1) >= .01) && !out.some(o => o.fix && o.t === i.t && o.b === b / 1e8)) out.push({no: z.no, d: z.d, ty: i.ty, fix: 1, t: i.t, a: x.p / 1e8, b: b / 1e8, pd: x.pd, why: x.why, a0: x.f && Math.abs(x.f / x.p - 1) > .001 ? x.f / 1e8 : null, d0: i.old ? (String(i.old).length === 8 ? i.old : kin?.old || '') : i.d, r: 3, sz: Math.abs(b - x.p) / 1e8, src: i}); }
      continue;
    }
    if (QUIET.test(i.t) || i.ty === 'mkt' && /안내/.test(i.t) && !/정지|불성실|관리종목|상장폐지|실질심사/.test(i.t)) continue;
    const k = i.ty + base(i.t) + (i.sub || '') + (i.amt || ''), p = i.u ? seen[i.ty + (i.sub || '') + base(i.t)] : seen[k + (i.who || '')]; if (p) { p.n++; continue; }
    if (i.u && i.old === 1 && A.some(z => z !== i && z.ty === i.ty && !z.sub === !i.sub && base(z.t) === base(i.t) && z.d <= i.d && z.no !== i.no)) { const z = A.find(x => x !== i && x.ty === i.ty && !x.sub === !i.sub && base(x.t) === base(i.t) && x.d <= i.d); if (z.d < from) continue; }   // 앞 분기에 낸 공시를 고친 것
    else if (i.u && i.old === 1 && ['ma', 'sell', 'inv', 'paid', 'cb', 'merge', 'con', 'end'].includes(i.ty)) continue;   // 처음 낸 때를 모르는 정정
    const amt = i.amt ? i.amt / 1e8 : null, lend = i.ty === 'guar' && /^금전/.test(i.t), big = i.ty === 'guar' ? (i.pct >= 10 || i.pct >= 5 && i.amt >= 1e11) && (lend || /^채무보증/.test(i.t)) : amt == null || sales == null || !(sales > 0) || amt >= sales * .02 || amt >= 1000, o = {no: i.no, d: i.d, ty: lend ? 'lend' : i.ty, t: i.t, a: amt, pct: i.pct, of: i.of, who: i.who, n: 1, sub: i.sub || '', r: big ? RANK[i.ty] + (i.sub ? 1 : 0) : 6, sz: amt || 0, src: i, low: !big}; seen[i.u ? i.ty + (i.sub || '') + base(i.t) : k + (i.who || '')] = o; out.push(o);
  }
  /* 한 갈래에 여럿이면 가장 큰(없으면 최근) 하나와 건수 */
  const by = {}; out.forEach(o => { const g = o.fix ? 'fix' + o.no : o.ty + (o.sub ? '+' : ''); (by[g] ||= []).push(o); });
  const LQ1 = o => (liq && /^정리매매가/.test(saidOf(o.no)) ? 0 : 1);
  return Object.values(by).map(a => { a.sort((x, y) => LQ1(x) - LQ1(y) || x.r - y.r || y.sz - x.sz || (y.d > x.d ? 1 : -1)); return {...a[0], all: a.reduce((s, x) => s + (x.n || 1), 0), sum: a.length > 1 && a.every(x => x.a != null) ? a.reduce((s, x) => s + x.a, 0) : null}; }).sort((x, y) => x.r - y.r || y.sz - x.sz || (y.d > x.d ? 1 : -1));
}
const yeyo = s => s + (bat(s) ? '이에요' : '예요'), cutT = s => (s.length > 40 ? s.slice(0, 38) + '…' : s), am = v => (v < 1 ? `${Math.round(v * 1e4).toLocaleString('ko-KR')}만 원` : won(v));
/* 고쳐 낸 공시에서 바뀐 칸의 이름. 값이 정말 달라진 칸만, 짧고 읽히는 이름만 둘까지 */
const FIXN = [[/납입일/, '돈 넣는 날'], [/전환가액|교환가액|행사가액/, '주식으로 바꾸는 값'], [/발행가액|기준주가/, '주식 발행 값'], [/(취득|처분|양수|양도) ?(금액|가액)|계약 ?금액|보증 ?금액|투자 ?금액/, '금액'], [/취득 ?예정|양수 ?(기준|예정)|잔금/, '사기로 한 날'], [/변경 ?예정 ?일/, '바뀔 날'], [/종료일|계약 ?기간|보증 ?기간/, '기간'], [/계약 ?상대/, '계약 상대'], [/채권자/, '돈 빌려준 곳'], [/주주총회/, '주주총회 날'], [/상장 ?예정|교부 ?예정|교부일/, '새 주식 나오는 날'], [/주식 ?수|주식의 ?종류와 ?수/, '주식 수'], [/자금 ?조달의? ?목적|자금 ?목적/, '돈 쓸 곳']];
const fixAt = i => { const N = [...new Set(((i?.fix || []).at(-1)?.[2] || []).filter(x => x[1] !== x[2] && x[2] && x[2] !== '-').map(x => FIXN.find(([r]) => r.test(x[0]))?.[1]).filter(x => x && (x !== '사기로 한 날' || /^(ma|inv|asset)$/.test(i.ty)) && (x !== '주식으로 바꾸는 값' || i.ty === 'cb')))].slice(0, 3); return N.length ? ` 고친 칸은 ${N.slice(0, -1).map(x => x + ', ').join('')}${yeyo(N.at(-1))}.` : ''; };
/* 보증이 남의 빚이 아닌 것: 갈래는 tools/guar.py */
const GKS = {ship: a => `새로 들여올 배의 값 ${a}에 보증을 섰어요. 남의 빚이 아니라 이 회사가 쓸 배에 드는 돈이에요.`, pre: a => `분양받은 사람들의 중도금 대출 ${a}에 보증을 섰어요.`, site: a => `공사 현장의 사업비 대출 ${a}에 보증을 섰어요.`, deal: (a, w) => `${w || '다른 회사'}의 계약 대금과 의무 ${a}에 보증을 섰어요. 빌린 돈이 아니라 계약에 대한 보증이에요.`, lease: (a, w) => `${w || '다른 회사'}의 비행기나 배 리스료 ${a}에 보증을 섰어요.`};
/* 제목만 있는 거래소 안내를 문장으로. 모르는 제목이면 빈 말(제목 그대로 보인다) */
const mktSay = t0 => { const t = String(t0 || '').replace(/\s+/g, ' '), why = (/(시가총액|주가|거래량|매출액?|자기자본)[ ]?([\d,]+ ?억? ?원)? ?미달/.exec(t) || []), w = why[1] ? `${why[1]}${why[2] ? ` ${why[2].replace(/억 ?원/, '억 원')}` : ''} 미달` : '';
  if (!/^기타 시장 ?안내/.test(t)) return ''; if (/관리종목 ?지정 ?사유 ?추가/.test(t)) return `거래소가 관리종목으로 둘 까닭이 하나 더 생길 수 있다고 알렸어요${w ? `(${w})` : ''}.`; if (/관리종목 ?지정 ?우려/.test(t)) return `거래소가 관리종목이 될 수 있다고 알렸어요${w ? `(${w})` : ''}.`;
  if (/상장폐지 ?우려/.test(t)) return `거래소가 상장폐지가 될 수 있다고 알렸어요${w ? `(${w})` : ''}.`; if (/실질심사 ?대상 ?제외/.test(t)) return '거래소가 상장폐지 심사(상장적격성 실질심사)를 하지 않기로 했다고 알렸어요.'; if (/실질심사 ?사유 ?발생/.test(t)) return '거래소가 상장폐지 심사(상장적격성 실질심사)를 할지 따질 사유가 생겼다고 알렸어요.'; return ''; };
/* 반올림하면 같은 말이 되는 두 금액은 소수 둘째 자리까지 */
const am2 = (a, b) => (am(a) === am(b) ? [a, b].map(v => `${v.toLocaleString('ko-KR', {minimumFractionDigits: 2, maximumFractionDigits: 2})}억 원`) : [am(a), am(b)]);
export function evSay(o) {
  if (o.fix) { const ym = d => `${d.slice(0, 4)}년 ${+d.slice(4, 6)}월`, kid = o.src.sub ? (o.src.sub === '자회사' ? '자회사의 ' : `자회사 ${o.src.sub}의 `) : '', w = String(o.why || '').replace(/\s+/g, ' ').trim(), why = w.length > 8 && w.length <= 60 && w.replace(/공사|도급|계약|투자|금액|기간|내용|체결|변경|정정|기재|공시|공급|증액|감액|따른|인한|대한|으로|종료일|종료|일정|시점|현황|이행|최종|확정|일부|조건|기존|상기|[에및등의과와로를을 ,·().]/g, '').length >= 2;
    return `${md(o.d)}, ${kid}‘${cutT(o.t)}’의 금액이 ${am2(o.a, o.b)[0]}${o.pd ? `(${ym(o.pd)} 값)` : ''}에서 ${ro(am2(o.a, o.b)[1])} 바뀌었어요.${o.a0 ? ` ${o.d0 ? `${ym(o.d0)}에 ` : ''}처음 낸 금액은 ${yeyo(am(o.a0))}.` : ''}${why ? ` 공시에 적은 까닭: ${w.replace(/\.$/, '')}.` : ''} 새 ${o.ty === 'con' ? '계약' : '일'}이 아니라 고친 공시예요.`; }
  const RW = k => (o.src?.raw || []).find(x => x[0] === k)?.[1] || '', newOwn = o.ty === 'own' && /^최대주주 변경$/.test(o.t) && RW('바뀌기 전') && RW('바뀐 뒤');   // 빈칸이던 새 최대주주를 나중에 채운 정정은 새 소식이다(듀오백)
  if (o.src?.old && !o.src.u && !newOwn) { const p = (o.src.raw || []).find(x => x[0] === '기간')?.[1], y = String(o.src.old).length === 8 ? `${String(o.src.old).slice(0, 4)}년 ${+String(o.src.old).slice(4, 6)}월에 처음` : '앞서'; return `${md(o.d)}, ${y} 낸 ${o.sub ? (o.sub === '자회사' ? '자회사의 ' : `자회사 ${o.sub}의 `) : ''}‘${cutT(o.t).replace(/\.$/, '')}’ 공시를 고쳐 냈어요. 새 일이 아니에요.${fixAt(o.src)}${o.a ? ` 금액은 ${am(o.a)}이에요.` : ''}${p && o.ty === 'reorg' ? ` 관리 기간은 ${p}이에요.` : ''}`; }
  const raw = k => (o.src?.raw || []).find(x => x[0] === k)?.[1] || '', kid = o.sub ? (o.sub === '자회사' ? '자회사의 ' : `자회사 ${o.sub}의 `) : '', more = o.all > 1 ? ` 7월 뒤 ${kid ? '자회사 ' : ''}${WORD[o.ty]} 공시가 모두 ${o.all}건이에요.` : '';
  if (o.ty === 'own' && /^최대주주 변경$/.test(o.t) && raw('바뀌기 전') && raw('바뀐 뒤')) { const H = s => cutT(s.replace(/外/g, '외')).replace(/ ([\d.]+%)$/, '($1)'); return `${md(o.d)}, ${kid}최대주주가 ${H(raw('바뀌기 전'))}에서 ${ro(H(raw('바뀐 뒤')).replace(/\([\d.]+%\)$/, ''))} 바뀌었어요${/\(([\d.]+%)\)$/.test(H(raw('바뀐 뒤'))) ? `. 새 최대주주 쪽 지분율은 ${/\(([\d.]+%)\)$/.exec(H(raw('바뀐 뒤')))[1]}예요` : ''}.${o.src?.old ? ' 앞서 낸 공시를 고쳐 이렇게 적었어요.' : ''}${more}`; }
  if (o.ty === 'mkt' && !saidOf(o.no) && mktSay(o.t)) return `${md(o.d)}, ${mktSay(o.t)}${more}`;
  if (o.ty === 'mkt' && saidOf(o.no)) return `${md(o.d)}, ${saidOf(o.no)}${more}`;
  if (o.ty === 'stop' && /^중대재해/.test(o.t)) return `${md(o.d)}, ${kid}중대재해가 났다고 공시했어요.${raw('다치거나 숨진 사람') ? ` ${raw('다치거나 숨진 사람')}이에요.` : ''}${more}`;
  const vd = o.ty === 'law' && verdict(o.no); if (vd && !raw('법원이 한 일')) { const n = cutT(o.t.replace(/^판결(?: \([^)]*\))?, ?/, '')); return `${md(o.d)}, ${kid}${n && n !== '판결' ? `‘${n}’` : '소송'} 판결. ${vd}.${o.who ? ` 낸 쪽은 ${yeyo(cutT(o.who))}.` : ''}${owed(o.no) ? ` 이 회사가 물 돈은 이자를 빼고 ${am(owed(o.no))}이에요.` : o.a ? ` 공시에 적힌 금액은 ${am(o.a)}이에요.` : ''}${more}`; }
  if (o.ty === 'law' && raw('법원이 한 일')) return `${md(o.d)}, ${kid}${raw('법원이 한 일')}했다고 공시했어요.${o.who ? ` 상대는 ${yeyo(cutT(o.who))}.` : ''}${more}`;   // 없어진 판결의 금액을 물 돈처럼 보이지 않는다 (이오플로우 994억)
  const ban = o.ty === 'stop' && /입찰 ?참가 ?자격/.test(raw('내용')) && /(\d+) ?(개월|년|일)/.exec(raw('내용').replace(/\([^)]*\)/g, '')); if (ban) return `${md(o.d)}, ${o.sub ? (o.sub === '자회사' ? '자회사가' : `자회사 ${iga(o.sub)}`) : '회사가'} ${ban[1]}${ban[2]} 동안 공공기관 입찰에 들어가지 못하게 됐어요.${o.a ? ` 관련 매출은 ${am(o.a)}${rateOf(o) ? `, ${rateOf(o)}` : ''}예요.` : ''}${more}`;
  if (o.ty === 'lend') { const to = o.who ? cutT(o.who) : '다른 회사'; return `${md(o.d)}, ${o.sub ? (o.sub === '자회사' ? '자회사가 ' : `자회사 ${iga(o.sub)} `) : ''}${to}에 ${/만기 ?연장|기간 ?연장|재대여|연장/.test(raw('대여 목적')) ? `빌려준 ${am(o.a)}의 갚을 날을 늦춰 주기로` : `${am(o.a)}을 빌려주기로`} 했어요(금전 대여${rateOf(o) ? `, ${rateOf(o)}` : ''}).${more}`; }
  if (o.ty === 'guar' && GKS[o.src?.gk] && o.a) return `${md(o.d)}, ${o.sub ? (o.sub === '자회사' ? '자회사가 ' : `자회사 ${iga(o.sub)} `) : ''}${GKS[o.src.gk](am(o.a), o.who ? cutT(o.who) : '')}${rateOf(o) ? ` (${rateOf(o)})` : ''}${more}`;
  if (o.ty === 'guar' || o.src?.rent === 1) { const by = o.sub ? (o.sub === '자회사' ? '자회사가 ' : `자회사 ${iga(o.sub)} `) : '', P = rateOf(o) ? `, ${rateOf(o)}` : '', Y = o.src.end?.length === 8 ? `${o.src.end.slice(0, 4)}년 ${+o.src.end.slice(4, 6)}월까지 ` : ''; return `${md(o.d)}, ${by}${o.ty === 'guar' ? `${o.who ? `${cutT(o.who)}의` : '다른 회사의'} 빚${o.a ? ` ${am(o.a)}` : ''}을 대신 갚겠다고 약속했어요(채무보증${P}).` : `${/ (?:임차|리스)$/.test(o.t) ? `${cutT(o.t.replace(/ (?:임차|리스)$/, ''))}${bat(o.t.replace(/ (?:임차|리스)$/, '')) ? '을' : '를'} ${Y}빌리기로 했어요` : `‘${cutT(o.t)}’에 합의했어요${Y ? `(${Y.trim()})` : ''}`}.${o.a ? ` 빌리는 값은 ${am(o.a)}이고, 시설투자로 공시했어요${P ? `(${P.slice(2)})` : ''}.` : ''}`}${o.all > 1 ? ` 7월 뒤 ${by ? '자회사 ' : ''}${WORD[o.ty]} 공시가 모두 ${o.all}건이에요.` : ''}`; }
  const kn = o.ty === 'ma' ? {more: newKin(o.no) ? ' 올해 새로 그룹에 든 회사예요.' : ' 이미 같은 그룹에 든 회사예요.', new: ' 새로 세우는 회사에 넣는 돈이에요.'}[kindOf(o.no)] || '' : '';
  const w = WORD[o.ty], t = cutT(o.t).replace(/\.$/, ''), nm = o.src.u || !o.a || w.split(', ').some(x => o.t.replace(/\s/g, '').includes(x.replace(/\s/g, ''))) ? t : `${w} ‘${t}’`; const who = o.sub ? (o.sub === '자회사' ? '자회사의 ' : `자회사 ${o.sub}의 `) : ''; return `${md(o.d)}, ${who}${nm}${o.a ? `, ${am(o.a)}` : ''}${rateOf(o) ? ` (${rateOf(o)})` : ''}.${kn}${o.ty === 'law' && /(제조|생산|판매)[^.]{0,16}(?:하여서는|해서는|금지)/.test(raw('청구 내용')) && /^소송 제기/.test(o.t) ? ' 물건을 만들거나 팔지 못하게 해 달라는 요구도 들어 있어요.' : ''}${o.all > 1 ? ` 7월 뒤 ${who ? '자회사 ' : ''}${w} 공시가 모두 ${o.all}건이에요.` : ''}`;
}

/* ── 업종 ── 같은 업종 12월 결산 회사의 매출 증감 */
const memo = new WeakMap();
export function indRev(P, t) {
  const g = P.co[t][2]; let m = memo.get(P); if (!m) memo.set(P, m = {}); if (!(g in m)) { const j = P.cols.indexOf('rev'), L = []; for (const c in P.co) { const o = P.co[c]; if (o[2] !== g || o[4] !== '12') continue; const i = P.Q.indexOf(LQ) - o[6], a = o[7][i]?.[j]; if (a == null || noAgo(P, c, LQ)) continue; const w = agoRaw(P, c, LQ), b = w && 'rev' in w ? w.rev : o[7][i - 4]?.[j]; if (b > 0) L.push([c, (a / b - 1) * 100]); } m[g] = L; }
  return P.co[t][4] === '12' ? among(m[g], t) : null;
}

/* 두 값의 말. 앞 숫자가 아주 작으면 %를 쓰지 않는다 */
const n1 = v => `${v.toLocaleString('ko-KR', {minimumFractionDigits: 1, maximumFractionDigits: 1})}억 원`;
const move = (k, a, b, when = '1년 전') => { const n = NM[k], up = a > b; if (b > 0 && a > 0) { const g = (a / b - 1) * 100; return Math.abs(g) < .5 ? `${eun(n)} ${won(a)}으로 ${when}과 거의 같아요.` : `${iga(n)} ${when} ${won(a) === won(b) ? n1(b) : won(b)}에서 ${won(a) === won(b) ? n1(a) : won(a)}으로 ${b < 5 || g > 900 ? '' : `${pc(g)} `}${up ? '늘었어요' : '줄었어요'}.`; } if (k === 'cfo') return `${iga(n)} ${when} ${won(b)}에서 ${won(a)}으로 바뀌었어요.`; if (b <= 0 && a > 0) return `${iga(n)} ${when} ${won(b)}에서 ${won(a)}으로 ${k === 'rev' ? '늘었어요' : '흑자가 됐어요'}.`; if (b > 0) return `${iga(n)} ${when} ${won(b)}에서 ${won(a)}으로 적자가 됐어요.`; const L = n.replace('이익', '손실'); return Math.abs(a - b) < Math.max(.5, Math.abs(b) * .005) ? `${iga(L)} ${won(-a)}으로 ${when}과 거의 같아요.` : `${iga(L)} ${when} ${won(-b)}에서 ${won(-a)}으로 ${a < b ? '커졌어요' : '줄었어요'}.`; };
export {move as moveSay};
/* 모두 모으기. D 분기 표(ProCo table), X evx 줄, o 소개 재료. → [{h, a: [{id, s, big, dim, k: 재무 칸, no: 공시 번호, drv, it}]}] */
/* 까닭 문장을 못 찾은 회사(열에 여덟 넘게)는 줄을 따로 두지 않고 영업이익 줄 끝에 */
export const NOWHY = ' 회사가 적은 까닭은 찾지 못했어요.';
export function delta({P, t, D, X, one, W, N: NW}) {
  const r = D?.[LQ], out = []; if (!r) return out; const y = agoOf(D, LQ), put = (h, a) => a.length && out.push({h, a}), ok = (...a) => a.every(v => v != null && isFinite(v)), fin = FIN.test(P.co[t][2]), bs = D[y0(LQ)] || {};
  const c0 = cutNow(P, t), cut0 = c0 && c0.k !== 'born' && !again(P, t) ? c0 : null; const A = [], main = ['rev', 'op', 'ni'].filter(k => ok(r[k])), lone = main.filter(k => !ok(y?.[k]));
  for (const k of main) {
    if (!ok(y?.[k])) continue; const a = r[k], b = y[k]; let s = move(k, a, b);
const ow = k === 'op' && !fin ? opWhere(r, y, W, P.etc?.[t]) : [];
    if (k === 'ni' && ok(r.op, y.op)) { const d = a - b, o = r.op - y.op, e = d - o; if (Math.abs(e) >= Math.max(1, Math.abs(d) * .5) && Math.abs(e) >= Math.abs(o)) s += ` 영업이익보다 영업 밖 손익과 세금이 더 크게 움직였어요(${sg(e)}).`; }
    if (k === 'rev' && cut0) s += ` ${away(cut0) ? '떼어 낸 사업의 매출이 1년 전에는 들어 있어서' : '합친 회사의 매출이 1년 전에는 없어서'} 그대로 견줄 수 없어요.`;
    const mx = k !== 'ni' ? mixOf(t, {rev: r.rev, was: y.rev}) : null; A.push({id: k, k, s, big: 1}, ...(k === 'rev' && equitySay(P, t) ? [{id: 'eqr', s: equitySay(P, t)}] : []), ...(k === 'rev' && mx ? [{id: 'nbr', s: mx.rev, nb: mx.L}] : []), ...ow.map(cut1), ...(k === 'op' && mx && ow.some(x => /원가/.test(x.s)) ? [{id: 'nbc', dim: 1, s: mx.cost, nb: mx.L}] : []));
    /* 영업이익과 순이익 사이의 줄 (tools/proni.py). 1년 전 숫자가 화면과 같을 때만, 순이익 변화가 설명될 때까지 */
    const N = k === 'ni' && NIB[t], near = (u, v) => ok(u, v) && Math.abs(u - v) <= Math.max(1, Math.abs(v) * .005);
    const nw = k === 'ni' && NW ? niWhere(r, y, NW) : []; A.push(...nw.map(cut1));
    if (k === 'ni') A.push(...bigSay(P, t, nw, NW?.i).map((z, i) => ({id: `big${i}`, s: z.s, one: z.o})));
    if (!nw.length && N && near(N.p[1], b) && near(N.p[0], y.op)) enough(N.b.map(([n, p, q]) => ({n, p, q, d: p - q})).filter(x => Math.abs(x.d) >= Math.max(1, Math.abs(a - b) * .05)).sort((p, q) => Math.abs(q.d) - Math.abs(p.d)), a - b, ok(r.op) ? r.op - y.op : 0).forEach((x, i) => { const minus = /비용|손실|원가/.test(x.n) && !/이익|수익|손익/.test(x.n), m = minus ? -1 : 1; A.push({id: `ni${i}`, k: 'ni', s: `${eun(x.n)} ${won(m * x.q)}에서 ${ro(won(m * x.p))} 바뀌어 순이익을 ${won(Math.abs(x.d))} ${x.d > 0 ? '늘렸어요' : '줄였어요'}.`}); });
  }
  const iz = insSay(P, t); if (iz) A.unshift(...[iz.now, iz.sum].filter(Boolean).map((s, i) => ({id: `ins${i}`, s, ...(i ? {dim: 1} : {big: 1})}))); if (iz) { const j = A.findIndex(a => a.id === 'rev'); if (j >= 0) A.splice(j, 1); }
  if (lone.length) A.push({id: 'lone', dim: 1, s: reOf(P, t)?.b?.['2026'] || P.was?.[t] ? `회사가 지난해 숫자를 다시 적어 ${lone.map(k => NM[k]).join(', ')}은 1년 전과 견주지 않았어요.` : `1년 전 같은 분기의 ${lone.map(k => NM[k]).join(', ')} 숫자가 없어 견주지 못했어요.`});
  if (ok(r.op) && r.ni == null && A.length) A.push({id: 'noni', dim: 1, s: '3분기 순이익은 보고서에서 확실하게 읽지 못해 비웠어요.'});   // 말없이 사라지지 않게 (대한제강)
  put('실적', A);
  /* 그 밖에 크게 움직인 것: 1년 전과의 차이가 큰 순서로 셋. 석 달 매출의 5%(없으면 자산의 1%)도 안 되면 적지 않는다 */
  const floor = Math.max(1, r.rev > 0 ? r.rev * .05 : (r.assets || 0) * .01), L = (fin ? ['cash', 'liab', 'cfo'] : ['inv', 'ar', 'cash', 'liab', 'capex', 'cfo', 'sga']).filter(k => ok(r[k]) && ok((['inv', 'ar', 'cash', 'liab', 'capex', 'cfo'].includes(k) ? bs : y || {})[k])).map(k => { const b = (k === 'sga' ? y : bs)[k]; return {k, a: r[k], b, d: r[k] - b}; }).filter(x => Math.abs(x.d) >= floor && !(x.b === 0 || x.a === 0 && x.b < 1 || x.k === 'capex' && (x.a < 0 || x.b < 0))).sort((p, q) => Math.abs(q.d) - Math.abs(p.d)).slice(0, 3);
  put('그 밖에 크게 움직인 것', L.map(x => { let s = move(x.k, x.a, x.b, ['inv', 'ar', 'cash', 'liab'].includes(x.k) ? '1년 전' : '1년 전'); if (x.k === 'inv' && r.rev > 0 && y?.rev > 0) { const g = (x.a / x.b - 1) * 100, v = (r.rev / y.rev - 1) * 100; if (g > 5 && g > v + 10) s += ` 매출${v >= 0 ? `이 ${pc(v)} 늘어난 것보다 빨라요` : `은 ${pc(v)} 줄었어요`}.`; } if (x.k === 'inv' && x.d > 0) { const m = mixOf(t); if (m) s += ` ${m.inv}`; } if (x.k === 'ar' && r.rev > 0 && y?.rev > 0) { const g = (x.a / x.b - 1) * 100, v = (r.rev / y.rev - 1) * 100; if (g > 5 && g > v + 10) s += ` 매출${v >= 0 ? `이 ${pc(v)} 늘어난 것보다 빨라요` : `은 ${pc(v)} 줄었어요`}.`; } return {id: x.k, k: x.k, s}; }).concat(landSay(P, t) ? [{id: 'land', s: landSay(P, t)}] : [], oweSay(P, t) ? [{id: 'owe', s: oweSay(P, t), owe: P.owe[t]}] : []));
  /* 계절과 업종 */
  const B = [], S = reOf(P, t)?.b && Object.values(reOf(P, t).b).some(b => b.includes('rev')) ? null : season(D, LQ, 'rev'), p = prevOf(P, t, D, LQ, back(LQ, 1));
  if (!P.ins?.[t] && ok(r.rev, p?.rev) && r.rev > 0 && p.rev > 0) { const g = (r.rev / p.rev - 1) * 100, w = `이번에는 ${Math.abs(g) < .5 ? '거의 그대로예요' : `${pc(g)} ${g > 0 ? '늘었어요' : '줄었어요'}`}`; if (S?.s) B.push({id: 'sea', k: 'rev', s: `3분기 매출은 해마다 2분기보다 ${pc(S.s.pct)}쯤 ${S.s.pct > 0 ? '늘어요' : '줄어요'}. ${w}.`}); else if (S?.n >= 3 && (S.up === 0 || S.up === S.n)) B.push({id: 'sea', k: 'rev', s: `지난 ${S.n}년은 3분기 매출이 모두 2분기보다 ${S.up ? '늘었어요' : '줄었어요'}. ${w}.`}); else B.push({id: 'sea', k: 'rev', s: `2분기와 견주면 매출이 ${Math.abs(g) < .5 ? '거의 그대로예요' : `${pc(g)} ${g > 0 ? '늘었어요' : '줄었어요'}`}.${S?.n >= 3 ? ` 지난 ${S.n}년 3분기는 ${S.up}번 늘고 ${S.n - S.up}번 줄어 뚜렷한 계절은 없어요.` : ''}`}); }
  const I = P.ins?.[t] ? null : indRev(P, t); if (I) B.push({id: 'ind', s: `같은 업종(${P.co[t][2]}) ${I.n}곳 가운데 매출이 늘어난 곳은 ${I.up}곳이에요. 중앙값은 ${I.md >= 0 ? '+' : '−'}${pc(I.md)}, 이 회사는 ${I.me >= 0 ? '+' : '−'}${pc(I.me)}로 증가율이 높은 순서로 ${I.rank}번째예요.`});
  put('계절과 업종', B);
  const T = ev(P, t, D, X); if (T.length) put('큰 공시', top4(T)); else if (X) out.push({h: '큰 공시', a: [{id: 'noev', dim: 1, s: '7월 뒤에 난 큰 계약, 증자, 최대주주 변경, 거래소 조치 공시는 없어요.'}]});
  const C = Object.entries(one?.w || {}).map(([k, s]) => ({id: 'w' + k, dim: 1, s: `지난해 ${NM[k]}을 두고 회사가 사업보고서에 적은 말: “${s}”`, q: s})); put('까닭', C.length ? [...C, {id: 'nw', dim: 1, s: '지난해 이야기예요. 이번 분기의 까닭은 보고서에서 찾지 못했어요.'}] : []);
  if (!C.length) { const z = A.find(x => x.id === 'op') || A.find(x => x.id === 'rev'); if (z) z.s += NOWHY; }
  return out;
}
/* 화면에는 가장 큰 몫 하나(b), 셈 전체(l)는 옆 칸에 */
export const cut1 = x => (x.b ? {...x, s: x.b, l: x.s} : x);
/* 네 갈래까지 적고, 남은 갈래는 이름만 알려 준다 */
export const top4 = T0 => { const old = x => !x.fix && / 새 (?:일|계약)이 아니/.test(x.s), T1 = [...T0.filter(x => !old(x)), ...T0.filter(old)], T = [...T1.slice(0, 4), ...T1.slice(4).filter(x => x.big).slice(0, 4)], m = [...new Set(T1.filter(x => !T.includes(x)).map(x => (x.spl ? '사업을 나누거나 합친 일' : x.fix ? '금액을 고친 계약' : (x.sub ? '자회사 ' : '') + (WORD[x.ty] || SMALL[x.ty] || '')).trim()))].filter(Boolean); return m.length ? [...T, {id: 'more', dim: 1, s: `이 밖에 ${m.join('; ').replace(/; /g, ' / ')} 공시도 있어요. 공시 탭에서 모두 볼 수 있어요.`}] : T; };
/* 큰 공시만 (상황 장부가 있는 회사의 개요에도 쓴다) */
/* 남의 회사를 산 일 (표는 newco.js): 7월 뒤에 끝났거나 앞으로 끝날 것. 4월에 공시하고 8월에 끝난 것도 나온다 (KG스틸). 같은 일의 공시 줄은 뺀다 */
const nbRows = t => bigBuys(t).filter(z => z.st === 'plan' || z.st === 'late' || (z.f || z.e || '') >= '20260701' || z.st === 'in' && !z.f && (z.d || '') >= '20260601').slice(0, 3).map((z, i) => ({id: `nb${i}`, no: z.no, ty: 'ma', nb: [z], s: z.s}));
/* 7월 뒤에 정한 큰 소각: 발행한 주식의 5%를 넘는 것 (여러 번이면 더해서) */
const burns = (X, from = '20260701', min = 5) => { const L = X.filter(i => i.ty === 'burn' && !i.off && !i.u && i.d >= from && i.pct > 0 && /발행/.test(i.of || '') && !(String(i.old || '').length === 8 && i.old < from)), A = L.filter(i => !i.sub), sum = A.reduce((s, i) => s + i.pct, 0); if (sum < min) return []; const a = [...A].sort((x, y) => y.pct - x.pct)[0], one = A.length === 1, n = (a.raw || []).find(r => r[0] === '소각할 보통주')?.[1], had = (a.raw || []).find(r => r[0] === '취득 방법')?.[1] || '', w = A.every(i => i.amt > 0) ? A.reduce((s, i) => s + i.amt, 0) / 1e8 : null, end = a.end?.length === 8 ? md(a.end) : '';
  return [{id: 'burn', no: a.no, ty: 'burn', s: `${md(a.d)}, ${/기취득/.test(had) ? '이미 가지고 있던 ' : ''}자기 주식${one && n ? ` ${n}를` : '을'} ${one && end ? `${end}에 ` : ''}없애기로 했어요(소각). ${one ? '' : `${from > '20260701' ? '석 달 사이' : '7월 뒤'}에 정한 것이 ${A.length}번이고, 더하면 `}발행한 주식의 ${pc(sum)}${w ? `, 공시에 적은 금액은 ${won(w)}` : ''}이에요.`}]; };
/* 무거운 차례: 존속과 주인이 바뀌는 일, 산 회사와 나눈 사업과 크기가 10% 넘는 일, 큰 계약, 그 밖. 거둬들인 소송, 지정하지 않기로 한 것, 우려 안내, 대표이사 변경은 맨 뒤 */
const softEv = x => /거둬들였|관리종목이 될 수 있다고|관리종목으로 둘 까닭|지정 안 함|지정유예|우려종목|받아들이지 않|대표이사 변경|투자유의|투자주의/.test(x.s), hardEv = x => ['own', 'reorg', 'fraud'].includes(x.ty) || /정리매매|상장폐지|개선기간|거래정지|횡령|배임/.test(x.s), rankEv = x => (softEv(x) ? 4 : hardEv(x) ? 0 : x.nb || x.spl || x.big && (x.ty !== 'con' || x.w >= 50) ? 1 : x.big ? 2 : 3);
export const evRank = L => L.map((x, i) => [rankEv(x), i, x]).sort((a, b) => a[0] - b[0] || (a[0] === 1 && (b[2].w || 0) - (a[2].w || 0)) || a[1] - b[1]).map(x => x[2]);
/* 공시 탭의 '지난 석 달의 큰일': 개요의 큰 공시와 같은 고르기를 석 달로. 고친 공시와 앞서 낸 일은 뺀다. 셋까지 */
export function big3(P, t, D, X, asof) { const m = +asof.slice(4, 6), from = m > 3 ? `${asof.slice(0, 4)}${String(m - 3).padStart(2, '0')}${asof.slice(6)}` : `${+asof.slice(0, 4) - 1}${m + 9}${asof.slice(6)}`; const N = evRank(ev(P, t, D, X, from).filter(x => !/ 새 (?:일|계약)이 아니/.test(x.s) && (!x.fix || x.big))), L = [...N.slice(0, 3), ...N.slice(3).filter(x => x.big).slice(0, 2)].map(x => ({...x, s: x.s.replace(/7월 뒤 /g, '석 달 사이 ')})); if (L.length) return L;
  /* 큰 것이 없으면 금액이 가장 큰 것 하나를 크지 않다고 밝히고 (피에이치에이의 자기 주식 70억) */
  const z = (X || []).filter(i => i.d >= from && i.amt > 0 && !i.off && !i.sub && alive(i.no) && SMALL[i.ty]).sort((a, b) => b.amt - a.amt)[0]; return z ? [{id: 'small', no: z.no, ty: z.ty, small: 1, s: `${md(z.d)}, 회사 크기에 견줘 큰 공시는 없어요. 금액이 가장 큰 것은 ${SMALL[z.ty]} ${won(z.amt / 1e8)}이에요.`}] : [];
}
const SMALL = {buy: '자기 주식 취득', burn: '자기 주식 소각', give: '자기 주식 처분', guar: '보증이나 대여', con: '공급계약', inv: '시설과 부동산 투자', ma: '지분 취득', sell: '지분이나 자산 처분', paid: '증자', cb: '전환사채', loan: '단기차입금', div: '배당'};
/* 큰일 표(bigafter.js)에 있는데 위에서 안 골라진 것을 더한다. 증자, 부동산, 합병을 고쳐 낸 것도 여기서 들어온다. 표에 있는 것은 넷을 넘어도 남긴다(top4) */
export function ev(P, t, D, X, from) {
  const A = bigAfter(t).filter(x => (!from || (x.f || x.d) >= from) && (x.d >= '20260701' || x.done >= '20260701' || ['paid', 'merge'].includes(x.k) && !x.sub && x.e >= '20260701' || x.e >= NOWD && ['paid', 'ma', 'sell', 'merge', 'inv'].includes(x.k))),   /* 7월 앞에 낸 것은 돈이 들어오거나 끝나는 날이 7월 뒤일 때만 */ K = Object.fromEntries(A.map(x => [x.no, x])), nm = A.some(x => x.k === 'merge' && (x.who || /,/.test(x.t))), wt = x => (x.k === 'merge' ? 1e4 : Math.max(x.pe || 0, (x.pq || 0) / 4)), L = ev0(P, t, D, (X || []).filter(i => alive(i.no) && !(nm && i.ty === 'merge' && i.u && !i.sub && !/,/.test(i.t))), from).map(x => (x.nb || x.spl ? {...x, w: 1e5} : K[x.no] ? {...x, big: 1, w: wt(K[x.no]), ...(['merge', 'red'].includes(x.ty) ? {s: K[x.no].s} : {})} : x)), has = new Set(L.flatMap(x => [x.no, ...(x.nb || []).map(z => z.no)])), sq = s => String(s).replace(/[^가-힣A-Za-z0-9]/g, ''), said = x => L.some(z => x.a > 0 && (z.s.includes(wonB(x.a)) || z.s.includes(won(x.a))) || z.nb?.some(b => sq(x.t).includes(sq(b.name))));
  const M = A.filter(x => !has.has(x.no) && !said(x)).map(x => ({id: `ba${x.no}`, no: x.no, ty: x.k, sub: x.sub, big: 1, w: wt(x), s: x.s})), c = capOf(t), cap = c && !from && !A.some(x => x.k === 'paid' && Math.abs(x.a - c.a) < c.a * .05) ? [{id: 'cap', ty: 'paid', big: 1, s: c.s, own: 1}] : [];
  return [...L, ...M, ...cap];
}
function ev0(P, t, D, X, from) { const NB = nbRows(t).filter(x => !from || [x.nb[0].f, x.nb[0].e, x.nb[0].d].some(d => d && d >= from && d <= NOWD)), nbn = new Set(buys(t).flatMap(z => [z.no]).filter(Boolean)), nbt = NB.map(x => x.nb[0].name.replace(/[^가-힣A-Za-z0-9]/g, '')), isNB = o => o.ty === 'ma' && NB.length && (nbn.has(o.no) || nbt.some(n => String(o.t).replace(/[^가-힣A-Za-z0-9]/g, '').includes(n))); const s = [0, 1, 2, 3].map(i => D[back(LQ, i)]?.rev), sales = s.every(v => v > 0) ? s.reduce((a, b) => a + b, 0) : null; const Z = splitOf(P, t).filter(e => e.d >= '20260601' && e.d <= NOWD && e.k !== 'kin' && !(e.k === 'drop' && !e.eff && e.d < '20260701') && (!from || e.d >= from)), had = new Set(Z.map(e => e.no));
  const V = Z.map((e, i) => ({id: `spl${i || ''}`, s: `${splitSay(e)}${e.k !== 'born' && e.rv ? ` 그 사업의 최근 한 해 매출은 ${won(e.rv)}이에요.` : ''}${e.na && e.k === 'spin' ? ` 함께 넘어간 순자산은 ${won(e.na)}이에요.` : ''}`, spl: e})), B = bigEv(X.filter(i => !isNB(i)), {sales, ...(from ? {from, liq: 1} : {})}).filter(o => !o.low && !had.has(o.no)).map(o => ({id: 'e' + o.no, no: o.no, ty: o.ty, fix: o.fix, sub: o.sub, s: evSay(o)})); /* 멈춤과 막힘은 nowbig 의 표로: 매출의 몇 %, 언제부터 언제까지, 지금도인지. 같은 일의 공시 줄은 뺀다 */ const NS = nowStops(t).filter(x => !from || x.d >= from), SN = NS.map(x => ({id: 'st' + x.no, no: x.no, ty: 'stop', stop: x, s: x.s})); if (SN.length) for (let i = B.length - 1; i >= 0; i--) if (B[i].ty === 'stop' && !/중대재해/.test(X.find(z => z.no === B[i].no)?.t || '')) B.splice(i, 1); const top = SN.filter((x, i) => i < 2 && (x.stop.st !== 'held' || x.stop.p >= 10)), rest = SN.filter(x => !top.includes(x)); const pr = globalThis.PROEVX?.[t]?.p, up = pr ? [{id: 'par', s: `최대주주 ${pr[1]}(지분율 ${pr[2]}%)이 ${md(pr[3])}에 ‘${pr[5]}’ 공시를 냈어요. 이 회사가 낸 공시는 아니에요.`}] : []; return [...up, ...V.filter(x => x.spl.eff), ...top, ...NB, ...(from ? burns(X, from, 1) : burns(X)), ...B, ...rest, ...V.filter(x => !x.spl.eff)]; }
