// 개요의 '이번 분기에 달라진 것'과 회사 소개 한 줄. 상황 장부(projb)가 없는 회사도 우리 자료만으로 만든다: 재무, 공시 제목과 금액, 업종 견주기, 계절.
// 셈으로 나온 사실만 적고 까닭은 적지 않는다. 회사가 적은 까닭은 원문 줄이 있을 때만(지난해 사업보고서) 따로 붙인다. 시험: node tools/test_delta.mjs
import CFO0 from './cfo0.json' with {type: 'json'};   // 이번 보고서가 고쳐 적은 1년 전 1~9월 영업현금 (tools/bigmove.py)
import {season, among, back} from './prodrive.js';
import {BIZ} from './prohold.js';
import {enough} from './projb.js';
import NIB from './nibelow.js';
import {agoOf, agoRaw, noAgo, mix, prevOf, reOf, y0} from './prowas.js';
import {mixOf} from './newco.js';
import {opWhere, niWhere} from './proopw.js';
import {insSay, landSay, equitySay} from './pronote.js';
import {bigSay, oweSay} from './pronote.js';
import {splitOf, splitSay, cutNow, away, again, NOWD} from './prosplit.js';

import {topEv, sizeOf, bigAmt, capItem, RULE, NONE, NONEBUT} from './topev.js';
/* 큰 공시가 없을 때의 말: 자가 무엇인지 말하고, 못 미쳐도 금액이 가장 큰 것은 적는다. 받아 둔 공시가 없으면 없다고 하지 않는다 */
export const noEv = (P, t, X, from = '20260701') => { if (!X?.length) { const c = capItem(t); return `받아 둔 공시 목록에 이 회사의 주요 공시가 없어요.${c ? ` 다만 보고서를 보면, ${c.s}` : ''}`; } const b = bigAmt(P, t, X, from, []); return NONE + (b ? ` ${NONEBUT} ${b.s}` : ''); };
export const LQ = '2026Q3';
export const FIN = /은행|증권|보험|금융|투자·신탁/, NM = {rev: '매출', op: '영업이익', ni: '순이익', inv: '재고자산', ar: '매출채권', cash: '현금성자산', liab: '부채', capex: '설비투자(CAPEX)', cfo: '영업현금흐름', sga: '판관비'};
const bat = s => { const c = s.replace(/(?:\([^)]*\))+$|[^가-힣A-Za-z0-9]+$/g, '').trim().at(-1)?.charCodeAt(0); return c >= 0xac00 && c <= 0xd7a3 ? (c - 0xac00) % 28 : /[lmnr136780]$/i.test(s) ? 1 : 0; };
export const iga = s => s + (bat(s) ? '이' : '가'), eun = s => s + (bat(s) ? '은' : '는'), ro = s => { const b = bat(s); return s + (b && b !== 8 ? '으로' : '로'); };
export const won = v => { if (Math.abs(v) < .05) return '0원'; const a = Math.abs(v), n = Math.round(a), j = Math.floor(n / 1e4), r = n % 1e4; return `${v < 0 && a >= .05 ? '−' : ''}${a < 10 ? a.toFixed(1) : j >= 10 ? `${(a / 1e4).toFixed(1)}조` : j ? `${j}조${r ? ` ${r.toLocaleString('ko-KR')}` : ''}` : n.toLocaleString('ko-KR')}${j && (j >= 10 || !r) ? '' : '억'} 원`; };
const sg = v => (Math.abs(v) < .05 ? '0원' : `${v > 0 ? '+' : '−'}${won(Math.abs(v))}`), pc = v => `${Math.abs(v) >= 1000 ? Math.round(Math.abs(v)).toLocaleString('ko-KR') : Math.abs(v).toFixed(1)}%`, md = d => `${+d.slice(4, 6)}월 ${+d.slice(6, 8)}일`, qn = q => `${+q[5]}분기`;

/* ── 소개 ── o = {s: [[이름, 비중]], n: [이름], q: 원문 줄, r: 접수번호} */
const same = (a, b) => { const f = s => s.replace(/[\s·,()/]/g, ''); return f(a).includes(f(b)) || f(b).includes(f(a)); };
/* 공장 자리나 나라 이름은 물건이 아니다. 물건과 섞여 있으면 뺀다 */
const SPOT = /(?:캠퍼스|공장|사업장|본사|법인)$|^(?:서울|부산|대구|인천|대전|울산|세종|경기|강원|제주|수원|용인|안산|안양|시흥|시화|반월|평택|화성|이천|안성|김포|파주|오산|군포|광양|여수|포항|구미|경주|경산|김해|창원|마산|진주|양산|거제|천안|아산|당진|서산|청주|진천|음성|충주|군산|익산|전주|완주|김천|칠곡|온산|오창|오송|향남|발안|남동|송도|부평)(?:시|군|구|읍)?\d*$/, LAND = /^(?:국내|해외|내수|수출|한국|대한민국|미국|중국|일본|베트남|인도|인도네시아|유럽|북미|미주|아메리카|아시아|동남아|남미|중남미|중동|러시아|독일|영국|프랑스|태국|대만|멕시코|브라질|폴란드|체코|슬로바키아|헝가리|터키|튀르키예|말레이시아|싱가포르|필리핀|호주|캐나다|아프리카|오세아니아|홍콩)(?: ?(?:지역|등|외))?$/;
export const spot = x => SPOT.test(x.trim()) || LAND.test(x.trim());
import {addGloss, addEtc, addWhat, addDo} from './gloss.js';
/* 비중을 못 적은 첫 줄에: 재무제표 주석의 부문별 1~9월 매출(fact 의 div)이 있으면 부문 비중을 말한다. 합이 회사 매출과 같은 것만 들어 있다 */
function partSay9(P, t, x, s) {
  const V = globalThis.window?.PROFACT?.[t]?.div; if (/\d%/.test(s.replace(/회사 매출의 \d+%만/, '')) || !V?.r?.length || P.co[t]?.[4] !== '12' || /은행|보험|증권|투자·신탁|금융 서비스/.test(P.co[t]?.[2] || '')) return s;
  const R = V.r.filter(r => r[1] > 0).sort((a, b) => b[1] - a[1]), S = R.reduce((a, r) => a + r[1], 0); if (R.length < 2 || (V.x ? !(S / V.t > 1 && S / V.t < 1.35) : Math.abs(S / V.t - 1) > .02) || /기타|제품|상품|용역/.test(R[0][0].slice(0, 2)) || R.slice(0, 3).some(r => r[0].length > 24)) return s;
  const T = R.filter(r => r[1] / S >= .03).slice(0, 3), left = 100 - T.reduce((a, r) => a + r[1] / S * 100, 0); x.q = [...(x.q || []).slice(0, 2), ...new Set(T.map(r => r[2]))].slice(0, 4);
  return `${s.replace(/ 표의 합이 회사 전체 매출과 달라서 (?:여기에는 비중을 적지 않았어요|비중은 제품 탭에만 적었어요)\.| 이 표는 회사 매출의 \d+%만 담고 있어서 비중은 제품 탭에만 적었어요\.| 제품별 매출 비중은 사업보고서에서 확실하게 읽지 못해 적지 않았어요\.| 제품별 매출 표는 제품 탭에 있어요\./, '')} 올해 1~9월 매출을 부문으로 나누면 ${T.map(r => `${r[0].replace(/\s*,\s*/g, '·')} ${+(r[1] / S * 100).toFixed(1)}%`).join(', ')}${left >= 1 ? `, 그 밖 ${+left.toFixed(1)}%` : ''}예요.${V.x ? ' 부문끼리 사고판 것을 빼기 전 합계로 나눈 비중이에요.' : ''}`;
}
export function intro(P, t, o0) {
  const z = (x => (x?.s ? {...x, s: addDo(t, partSay9(P, t, x, addGloss(t, addWhat(t, addEtc(x.now ? globalThis.PROFACT?.[t]?.now : globalThis.PROFACT?.[t]?.sold, x.s)))))} : x))(intro0(P, t, o0)), e = z && splitOf(P, t).find(e => e.d >= '20260101' && e.d <= NOWD && (away(e) || e.k === 'born' || ['in', 'buy'].includes(e.k) && e.eff && (e.rv || e.a))); if (!e) return z;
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
const clip0 = s => { const w = s.replace(/\s+/g, ' ').split(/(?:,|\/| 및 |·|ㆍ|\()/)[0].trim(); if (w.length <= 28) return w; const k = w.slice(0, 28); return /[A-Za-z가-힣]/.test(w[28] || '') && k.includes(' ') ? k.slice(0, k.lastIndexOf(' ')) : k; }, clip = s => clip0(s).trim();
/* 화면에 쓸 이름: 앞의 점과 부호, 표의 머리글('매출유형'), 기호가 깨진 것을 걷는다. 길을 그린 글(A → B)이나 해만 적은 것은 이름이 아니다 (비피도, 티앤알바이오팹, 한신기계공업) */
const tidyN = k => k.replace(/&quot;/g, '').replace(/&amp;/g, '&').replace(/^(?:[\s.\-·ㆍ*《<◦•]|\(\d\))+/, '').replace(/^매출 ?유형 ?(?:제품|상품)?\s?(?=\S)/, '').trim(), noName = k => /→|^\$|\d·\d{3}|^\d{4}년/.test(k);
export function nowRows(t) {
  const z = globalThis.window?.PROFACT?.[t]?.now; if (!z?.r?.length) return null; const m = new Map(), fog = [];
  for (const [g0, n0, , a, p, , q] of z.r) { if (!(p > 0)) continue; const g = String(g0 || '').split(',').map(x => x.trim()).filter(x => x && !VOID.test(x)).at(-1) || '', n = String(n0 || '').replace(/(?:제 품|상 품)(?= ?\S)/g, '').replace(/시 공/g, '시공').replace(/\s+/g, ' ').trim(); let k = n && !VOID.test(n) && n.length <= 24 ? n : g || (VOID.test(n) ? n : clip(n)); if (/^기 ?타/.test(n) && !g || /^(?:제품|상품|용역|기타|매출|및|외|\/|,)+$/.test(k.replace(/\s/g, '')) && k.length > 3) k = '기타'; else if (/^기 ?타(?:제품|상품|매출)?$/.test(n) && g) k = `${g} 기타`;
    if (FOG(k)) { const c = String(q || '').split('//')[0].split('|').map(x => x.trim()).find(x => x !== k && /[가-힣]{2}/.test(x) && !VOID.test(x) && !/수 ?출|내 ?수|합 ?계|:|특징/.test(x) && !/^[\d,.% ]+$/.test(x)); if (c) { const w = clip(c.replace(/^[\s\-·*]+/, '')); if (w.length > 1 && w !== k && !k.includes(w) && (w.match(/[가-힣]/g) || []).length >= w.replace(/\s/g, '').length * .6 && !/고객|의 |에 |을 |를 |된 |위한|시스템에$|발$|냉$/.test(w)) { fog.push(w); k = noName(k) ? w : `${k}(${w}${c.length > w.length ? ' 등' : ''})`; } } }
    k = tidyN(k); if (!k || noName(k) || /^(?:others?|etc\.?)$/i.test(k)) k = '기타';
    m.set(k, (m.get(k) || 0) + p); }
  const L = [...m].sort((x, y) => (x[0].endsWith('기타') ? 1 : 0) - (y[0].endsWith('기타') ? 1 : 0) || y[1] - x[1]), S = L.reduce((s, x) => s + x[1], 0); return L.length && S > 90 && S < 112 ? {L, sep: z.sep, no: z.no, q: z.r.slice().sort((x, y) => y[4] - x[4]).slice(0, 4).map(r => r[6]).filter(Boolean)} : null;
}
function introNow(P, t) {
  const z = nowRows(t), ind = BIZ[t]?.x ? BIZ[t].i[0] : P.co[t]?.[2]; if (!z || FIN.test(ind || '')) return null; const own = P.co[t]?.[3] !== '연결' || P.own?.includes(t); if (z.sep && !own) return null;
  const T0 = z.L.filter(x => x[1] >= 5), T1 = T0.filter(x => !/^(?:기타|그 ?밖)/.test(x[0])), top = (T1.length > 1 ? T1 : T0).slice(0, 3), over = z.L.reduce((s, x) => s + x[1], 0) > 101; if (!top.length || /계약에서 생기는 수익|^수익 ?합계/.test(top[0][0]) || top.every(x => VOID.test(x[0]) || /기타$/.test(x[0]) || spot(x[0]))) return null; if (z.L.some(x => (VOID.test(x[0]) || /기타$/.test(x[0])) && x[1] >= 45) || /^(?:직접|간접|직판|대리점|온라인|오프라인|통신판매|계열|비계열|계열사)$/.test(top[0][0]) || top[0][1] > 101) return null;   /* 가장 큰 쪽이 '기타'면 아무것도 알려 주지 못한다 */ if (!z.sep && top.every(x => HOLD.test(x[0]))) return null; const P1 = v => `${+v.toFixed(1)}%`, a = ind && ind !== '기타' ? `${ind} 업종이에요. ` : '', left = z.L.reduce((s, x) => s + x[1], 0) - top.reduce((s, x) => s + x[1], 0), ds = top.map(x => /\(([^()]*)\)$/.exec(x[0])?.[1]), all1 = top.length > 1 && ds[0] && ds.every(d => d === ds[0]); if (all1) top.forEach((x, i) => { top[i] = [x[0].replace(/\([^()]*\)$/, ''), x[1]]; });
  return {s: `${a}올해 1~9월 매출${top.length === 1 && top[0][1] >= 90 ? `의 ${P1(top[0][1])}가 ${ro(top[0][0])}에서`.replace(/(?:으로|로)에서$/, '에서') + ' 나왔어요.' : `은 ${top.map(x => `${x[0].replace(/\s*,\s*/g, '·')} ${P1(x[1])}`).join(', ')}${left >= 1 ? `, 그 밖 ${P1(left)}` : ''}예요.${all1 ? ` 앞의 ${['', '', '둘', '셋'][top.length]}은 모두 ${ds[0]}${bat(ds[0]) ? '이에요' : '예요'}.` : ''}`}${over ? ' 부문끼리 판 것을 빼기 전이라 더하면 100%가 넘어요.' : globalThis.window.PROFACT[t].now.up ? ' 회사끼리 사고판 것을 빼기 전 합계로 나눈 비중이에요.' : ''}`, q: z.q, r: z.no, k: 's', now: 1};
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

/* '25,131,559,824 6.24' 처럼 금액과 비율이 한 칸에 있는 고친 값에서 금액만 */
export const amtIn = s => { const m = /\d{1,3}(?:,\d{3}){2,}|\d{7,}/.exec(String(s || '')); return m ? +m[0].replace(/,/g, '') : null; };
const yeyo = s => s + (bat(s) ? '이에요' : '예요');

/* ── 업종 ── 같은 업종 12월 결산 회사의 매출 증감 */
const memo = new WeakMap();
export function indRev(P, t) {
  const g = P.co[t][2]; let m = memo.get(P); if (!m) memo.set(P, m = {}); if (!(g in m)) { const j = P.cols.indexOf('rev'), L = []; for (const c in P.co) { const o = P.co[c]; if (o[2] !== g || o[4] !== '12') continue; const i = P.Q.indexOf(LQ) - o[6], a = o[7][i]?.[j]; if (a == null || noAgo(P, c, LQ)) continue; const w = agoRaw(P, c, LQ), b = w && 'rev' in w ? w.rev : o[7][i - 4]?.[j]; if (b > 0) L.push([c, (a / b - 1) * 100]); } m[g] = L; }
  return P.co[t][4] === '12' ? among(m[g], t) : null;
}

/* 두 값의 말. 앞 숫자가 아주 작으면 %를 쓰지 않는다 */
const n1 = v => `${v.toLocaleString('ko-KR', {minimumFractionDigits: 1, maximumFractionDigits: 1})}억 원`;
const move = (k, a, b, when = '1년 전') => { const n = NM[k], up = a > b; /* 반올림해 0억이 되는 값은 흑자도 적자도 아니다 (흥국에프엔비 67만 원) */ if (k !== 'cfo' && Math.abs(a) < .05 && Math.abs(b) >= .05) return `${eun(n)} ${when} ${won(b)}에서 거의 0원이 됐어요.`; if (k !== 'cfo' && Math.abs(b) < .05 && Math.abs(a) >= .05) return `${eun(n)} ${when} 거의 0원이었고 이번에는 ${won(a)}이에요.`; if (b > 0 && a > 0) { const g = (a / b - 1) * 100; return Math.abs(g) < .5 ? `${eun(n)} ${won(a)}으로 ${when}과 거의 같아요.` : `${iga(n)} ${when} ${won(a) === won(b) ? n1(b) : won(b)}에서 ${won(a) === won(b) ? n1(a) : won(a)}으로 ${b < 5 || g > 900 ? '' : `${pc(g)} `}${up ? '늘었어요' : '줄었어요'}.`; } if (k === 'cfo') return `${iga(n)} ${when} ${won(b)}에서 ${won(a)}으로 바뀌었어요.`; if (b <= 0 && a > 0) return `${iga(n)} ${when} ${won(b)}에서 ${won(a)}으로 ${k === 'rev' ? '늘었어요' : '흑자가 됐어요'}.`; if (b > 0) return `${iga(n)} ${when} ${won(b)}에서 ${won(a)}으로 적자가 됐어요.`; const L = n.replace('이익', '손실'); return Math.abs(a - b) < Math.max(.5, Math.abs(b) * .005) ? `${iga(L)} ${won(-a)}으로 ${when}과 거의 같아요.` : `${iga(L)} ${when} ${won(-b)}에서 ${won(-a)}으로 ${a < b ? '커졌어요' : '줄었어요'}.`; };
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
  const T = ev(P, t, D, X); if (T.length) put('큰 공시', top4(T)); else if (X) out.push({h: '큰 공시', a: [{id: 'noev', dim: 1, s: noEv(P, t, X)}]});
  const C = Object.entries(one?.w || {}).map(([k, s]) => ({id: 'w' + k, dim: 1, s: `지난해 ${NM[k]}을 두고 회사가 사업보고서에 적은 말: “${s}”`, q: s})); put('까닭', C.length ? [...C, {id: 'nw', dim: 1, s: '지난해 이야기예요. 이번 분기의 까닭은 보고서에서 찾지 못했어요.'}] : []);
  if (!C.length) { const z = A.find(x => x.id === 'op') || A.find(x => x.id === 'rev'); if (z) z.s += NOWHY; }
  return out;
}
/* 화면에는 가장 큰 몫 하나(b), 셈 전체(l)는 옆 칸에 */
export const cut1 = x => (x.b ? {...x, s: x.b, l: x.s} : x);
/* 네 갈래까지 적고, 남은 갈래는 이름만 알려 준다 */
export const top4 = T => T.slice(0, 4);
/* 큰 공시만 (상황 장부가 있는 회사의 개요에도 쓴다) */
/* 공시 탭의 '지난 석 달의 큰일': 개요의 큰 공시와 같은 표(topev.js)를 석 달로. 화면은 다섯을 먼저 보이고 몇 건이 더 있는지 적는다.
   차례는 상장, 존속, 합병, 최대주주에 걸린 일이 먼저이고 그다음은 자(매출이나 자기자본)에 견준 크기 그대로 (HL D&I 고양은평선 13.7%가 6.1%짜리에 밀리지 않게) */
const from3 = asof => { const m = +asof.slice(4, 6); return m > 3 ? `${asof.slice(0, 4)}${String(m - 3).padStart(2, '0')}${asof.slice(6)}` : `${+asof.slice(0, 4) - 1}${m + 9}${asof.slice(6)}`; };
const HARD3 = new Set(['mkt', 'reorg', 'own', 'fraud', 'merge', 'red']), size3 = (P, t, x) => { const i = x.i, Z = i && sizeOf(P, t), con = i && ['con', 'end', 'lic'].includes(i.ty), b = Z && (con ? Z.rev : Z.eq); return x.chg ? Math.max(x.w, Z?.rev ? Math.abs(x.chg[1] - x.chg[0]) / Z.rev * 100 : 0) : i?.amt && b && !HARD3.has(x.ty) && !x.fx && !x.rid ? i.amt / 1e8 / b * 100 * (i.sub ? .8 : 1) : x.w; };
export function big3All(P, t, X, asof) { return topEv(P, t, X, {from: from3(asof)}).map(x => [x, HARD3.has(x.ty) && !x.sub && x.w >= 40 ? 1e6 + x.w : size3(P, t, x)]).sort((a, b) => b[1] - a[1]).map(z => z[0]); }
export function big3(P, t, D, X, asof) { return big3All(P, t, X, asof).slice(0, 5); }
/* 그 아래 한 줄: 자(몇 %)와, 문턱에 못 미쳤지만 위의 것들보다 금액이 큰 것 {say, no, s} */
export function big3Tail(P, t, X, asof) { const from = from3(asof), all = topEv(P, t, X, {from}), b = bigAmt(P, t, X, from, all); return {n: all.length, some: (X || []).some(i => (i.fix?.at(-1)?.[0] || i.d) >= from), rule: RULE, but: NONEBUT, b}; }
/* 7월 뒤의 큰 공시: 고르기와 문장은 topev.js 하나 */
export const ev = (P, t, D, X, from) => topEv(P, t, X, from ? {from} : {});

/* 올해 1~9월 영업으로 현금이 크게 나간 곳(자기자본의 10%, 10억 원 넘게). 빠진 것을 재니 마흔 곳 가운데 네 곳에서 이 말이 없었다 (필에너지 578억, 세미파이브 555억) */
export function outflow(P, t, D) {
  if (!D || P.fy?.[t] || FIN.test(P.co[t]?.[2] || '')) return null; const S = y => { const L = ['Q1', 'Q2', 'Q3'].map(q => D[y + q]?.cfo); return L.every(v => v != null) ? L.reduce((a, b) => a + b, 0) : null; }, a = S('2026'), b = CFO0[t] ?? S('2025'), e = D['2026Q3']?.eq; if (a == null || !(e > 0) || -a < Math.max(10, e * .1)) return null;
  return {id: 'y:out9', s: `올해 1~9월 영업으로 현금 ${won(-a)}이 나갔어요.${b == null || Math.abs(b) < 1 ? '' : ` 지난해 같은 기간에는 ${won(Math.abs(b))}이 ${b < 0 ? '나갔어요' : '들어왔어요'}.`}`};
}
