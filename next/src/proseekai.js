// 말로 찾기의 둘째 읽기. 브라우저 규칙이 못 읽은 말이 남은 문장만 AI 가 옮긴 조건 글자로 읽는다. 옮긴 것은 여기서 다시 검사하고, 우리말로 되읽어 사용자가 고르게 한다.
// 자료(public/seekai.js 의 window.SEEKAI, 문장 → 답)가 없으면 아무것도 바뀌지 않는다. 시험: node tools/test_seekai.mjs
import {OLDCO} from './oldco.js';
import {canon, called, namesOf} from './proseekco.js';
import {textOf} from './proseekwhy.js';
import {hasGood, hasRaw, MT, EVT, STN, say, OPS, L4} from './proseek.js';
const F = new Set(['rate', 'cust', 'ord']), S = s => String(s || '').replace(/\s+/g, ''), num = s => (/^-?\d+(\.\d+)?$/.test(s) ? +s : NaN), money = k => ['won', 'end'].includes(MT[k]?.u);
/* 업종 묶음 말. AI 가 업종 이름 대신 이 말을 써도 알아듣는다. 화면 규칙(proseek.js 의 NICK)과 같은 묶음이다 */
const KIN = {건설사: ['건설', '전문 건설'], 조선사: ['조선'], 게임사: ['게임'], 금융사: ['은행', '보험', '증권', '금융 서비스', '투자·신탁'], 바이오: ['연구개발(바이오 등)', '제약 원료·바이오'], 제약사: ['의약품', '제약 원료·바이오'], 제약: ['의약품', '제약 원료·바이오'], 증권사: ['증권'], 보험사: ['보험'], 항공사: ['항공 운송'], 항공: ['항공 운송'], 통신사: ['통신'], 해운사: ['해운'], 철강사: ['철강'], 지주사: ['지주·투자'], 지주회사: ['지주·투자'], 화학: ['기초 화학', '기타 화학', '합성수지·고무'], 유통: ['종합 소매', '소매', '온라인 쇼핑', '도매·상사'], '자동차 부품사': ['자동차 부품'], 식품사: ['식품']};
/* 고침 6~8에서 생긴 꼴. 글자는 시험(tools/seek_test.mjs 의 dsl)과 같다. undefined 면 여기 것이 아니고, null 이면 꼴이 틀린 것
   not(조건&조건) 묶어 빼기, !조건 그 조건에 맞는 곳 빼기, !cut:항목:hi:10[조건] 상위 몇 곳 빼기, co 와 cog 다른 회사의 값과 증가율, m:항목:ih[:g][:x배 | :v폭], vs:가>나:3y | :q, vg:가>나:x2, p 매출 품목, s 지금 상태, b 매입처, e:이름:d날수 | :up */
const NOs = z => (z ? {no: 1} : {}), wide = z => { const m = /^([xv])(\d+(?:\.\d+)?)$/.exec(z || ''); return !z ? {} : m && +m[2] > 0 ? {[m[1]]: +m[2]} : null; };
const GOVS = ['num', 'ev', 'prod', 'chain', 'ask', 'script', 'sum', 'vs'], ATN = {'': '', 2025: '2025', 2026: 'yt', yt: 'yt', '3q': 'q', q: 'q', 2024: '2024', 2023: '2023', 2022: '2022', 2021: '2021'};
/* 보기, 미만, 회사 보기. 훈련 쪽 code.mjs 의 글자(see op @2025, rev < 4000)와 시험의 글자(see:op@2025, m:rev:lt:4000)를 둘 다 읽는다
   go:회사[+회사]:화면[:항목+항목]  화면은 num 재무, ev 공시, prod 제품, chain 공급망, ask 예상 질문, script 대본, sum 개요, vs 비교 */
function looks(s, X) {
  let m; const met = k => MT[k] && !F.has(k);
  if ((m = /^see[: ](\w+)(?: ?@(\w*))?$/.exec(s))) return MT[m[1]] && (m[2] || '') in ATN ? {t: 'see', k: m[1], at: ATN[m[2] || '']} : null;
  if ((m = /^m:(\w+):lt:(\d+(?:\.\d+)?)$/.exec(s)) || (m = /^(\w+) < (\d+(?:\.\d+)?)$/.exec(s))) return MT[m[1]] ? {t: 'm', k: m[1], op: 'le', v: +m[2], lt: 1} : null;
  if ((m = /^(n?)g:(.+)$/.exec(s))) { const k = m[2].split('+').map(w => one(w, X)); return k.every(Boolean) ? {t: 'g', n: k.map(c => X.P.co[c][0]).join(', '), k, ...NOs(m[1])} : null; }
  if ((m = /^go[: ]([^:]+?)[: ](num|ev|prod|chain|ask|script|sum|vs)(?:[: ]([\w+]+))?$/.exec(s))) { const k = m[1].split('+').map(w => one(w, X)), ks = m[3] ? m[3].split('+') : null; if (!k.every(Boolean) || ks && !ks.every(z => MT[z]) || (m[2] === 'vs') !== k.length > 1 || m[2] === 'num' && !ks || k.length > 8) return null; return {t: 'go', co: k[0], n: X.P.co[k[0]][0], v: m[2], ...(ks ? {ks} : {}), ...(m[2] === 'vs' ? {cs: k} : {})}; }
}
const one = (w, X) => { w = w.trim(); if (X.P.co[w]) return w; const a = namesOf(X).m.get(canon(w)); return a?.length === 1 ? a[0] : null; };
function fresh(s, X) {
  const {P, W, F: D} = X, met = k => MT[k] && !F.has(k); let m;
  if (s[0] === '!') { const z = und(s.slice(1), X); return z && !z.no && z.t !== 'top' && z.t !== 'e' ? {...z, no: 1} : null; }
  if ((m = /^not\((.+)\)$/.exec(s))) { const a = m[1].split('&').map(z => und(z, X)); return a.every(z => z && z.t !== 'top' && z.t !== 'not') ? {t: 'not', a} : null; }
  if ((m = /^cut:(\w+)(:g)?:(hi|lo):(\d+)(?:\[(.+)\])?$/.exec(s))) { const a = m[5] ? m[5].split('&').map(z => und(z, X)) : []; return met(m[1]) && +m[4] > 0 && a.every(z => z && !['top', 'cut'].includes(z.t)) ? {t: 'cut', k: m[1], n: +m[4], d: m[3] === 'lo' ? -1 : 1, ...(m[2] ? {g: 1} : {}), ...(a.length ? {in: a} : {})} : null; }
  if ((m = /^co(g?):(\w+):(hi|lo):([^:]+)(?::([^:]+))?$/.exec(s))) { const b = P.co[m[4]] ? m[4] : Object.keys(P.co).find(z => S(P.co[z][0]) === S(m[4])), w = wide(m[5]); return b && met(m[2]) && w && !(w.v && money(m[2]) && !m[1]) && !(w.x && m[1]) ? {t: 'co', k: m[2], b, n: P.co[b][0], d: m[3] === 'lo' ? -1 : 1, ...(m[1] ? {g: 1} : {}), ...w} : null; }
  if ((m = /^m:(\w+):(ih|il)(:g)?(?::([xv].*))?$/.exec(s)) && (m[3] || m[4])) { const w = wide(m[4]); return met(m[1]) && w ? {t: 'm', k: m[1], op: m[2], v: null, ...(m[3] ? {g: 1} : {}), ...w} : null; }
  if ((m = /^m:(\w+):(hi|lo):ly$/.exec(s))) return met(m[1]) ? {t: 'm', k: m[1], op: m[2], v: null, ly: 1} : null;
  if ((m = /^vs:(\w+)>(\w+):(?:([2-5])y|q)$/.exec(s))) return met(m[1]) && met(m[2]) && m[1] !== m[2] && (MT[m[1]].u === MT[m[2]].u || money(m[1]) && money(m[2])) ? {t: 'vs', k: m[1], b: m[2], ...(m[3] ? {n: +m[3]} : {q: 1})} : null;
  if ((m = /^vg:(\w+)>(\w+):x(\d+(?:\.\d+)?)$/.exec(s))) return met(m[1]) && met(m[2]) && m[1] !== m[2] && +m[3] > 0 ? {t: 'vg', k: m[1], b: m[2], x: +m[3]} : null;
  if ((m = /^(n?)([psbrx]):([^:]+)$/.exec(s))) return m[2] === 'x' ? (textOf(X, m[3]).size || hasGood(X, m[3]) || !W.tx ? {t: 'p', k: m[3], tx: 1, ...NOs(m[1])} : null) : m[2] === 'r' ? (hasRaw(X, m[3]) ? {t: 'p', k: m[3], rm: 1, ...NOs(m[1])} : null) : m[2] === 'p' ? (W.pr && !hasGood(X, m[3]) ? null : {t: 'p', k: m[3], ...NOs(m[1])}) : m[2] === 's' ? (Object.hasOwn(STN, m[3]) ? {t: 's', k: m[3], ...NOs(m[1])} : null) : D?.su?.[m[3]] ? {t: 'b', k: m[3], n: P.co[m[3]]?.[0] || m[3], ...NOs(m[1])} : null;
  if ((m = /^(e|no):([\w+]+):(?:d(\d+)|up)$/.exec(s))) { const k = m[2].split('+'); return k.every(x => Object.hasOwn(EVT, x)) && (!m[3] || +m[3] > 0 && +m[3] < 100) ? {t: 'e', k, ...(m[3] ? {d: +m[3]} : {m: 12, up: 1}), ...NOs(m[1] === 'no')} : null; }
}
/* 조건 글자 → 화면이 쓰는 꼴. 꼴이 틀리거나 모르는 말이면 null */
export function und(s, {P, W, F: D}) {
  s = String(s || '').trim(); const IN = und.IN?.P === P ? und.IN.s : (und.IN = {P, s: new Set(Object.values(P.co).map(c => c[2]))}).s; let m; const f7 = looks(s, {P, W, F: D}); if (f7 !== undefined) return f7; const f8 = fresh(s, {P, W, F: D}); if (f8 !== undefined) return f8;
  if ((m = s.match(/^(vs|vg):(\w+)[>:](\w+)$/))) return MT[m[2]] && MT[m[3]] && m[2] !== m[3] && !F.has(m[2]) && !F.has(m[3]) && (m[1] === 'vg' || MT[m[2]].u === MT[m[3]].u || money(m[2]) && money(m[3])) ? {t: m[1], k: m[2], b: m[3]} : null;
  if ((m = s.match(/^rt:(\w+)\/(\w+):(ge|le):(\d+(?:\.\d+)?)$/))) return money(m[1]) && money(m[2]) && m[1] !== m[2] ? {t: 'rt', k: m[1], b: m[2], op: m[3], v: +m[4]} : null;
  if ((m = s.match(/^ord:(\d+)$/))) s = `m:ord:ge:${m[1]}`;
  const a = s.split(':'), t = a[0], k = a[1]; if (!k) return null;
  if ((m = t.match(/^(top|bot)(g?)$/))) return MT[k] && num(a[2]) > 0 && !(m[2] && F.has(k)) ? {t: 'top', k, n: num(a[2]), d: m[1] === 'bot' ? -1 : 1, ...(m[2] ? {g: 1} : {})} : null;
  if (t === 'k' || t === 'nk') return ['코스피', '코스닥', '코넥스'].includes(k) ? {t: 'k', k, ...(t === 'nk' ? {no: 1} : {})} : null;
  if ((t === 'i' || t === 'ni') && !IN.has(k) && !KIN[k] && W.w.some(w => w[0] === k)) return {t: 'w', k, ...(t === 'ni' ? {no: 1} : {})};
  if (t === 'i' || t === 'ni') { const v = [...new Set(k.split('+').flatMap(x => (IN.has(x) ? [x] : KIN[x] || [x])))]; return v.every(x => IN.has(x) || x === '금융지주') ? {t: 'i', k: v, ...(t === 'ni' ? {no: 1} : {})} : null; }
  if (t === 'w' || t === 'nw') return W.w.some(w => w[0] === k) ? {t: 'w', k, ...(t === 'nw' ? {no: 1} : {})} : null;
  if (t === 'c') { const c = P.co[k] ? k : Object.keys(P.co).find(z => S(P.co[z][0]) === S(k)) || k; return D?.cu?.[c] ? {t: 'c', k: c, n: P.co[c]?.[0] || OLDCO[c] || c} : null; }
  if ((t === 'e' || t === 'no') && a.length === 2) a.push('12'); if (t === 'e' || t === 'no') { const v = k.split('+'), y = /^y(202[56])$/.exec(a[2] || ''), n = /^x(\d+)$/.exec(a[3] || ''); return v.every(x => EVT[x]) && (y || num(a[2]) > 0 && num(a[2]) <= 24) ? {t: 'e', k: v, ...(y ? {y: +y[1]} : {m: num(a[2])}), ...(n && +n[1] > 1 ? {n: +n[1]} : {}), ...(t === 'no' ? {no: 1} : {})} : null; }
  if (!MT[k]) return null;
  if (t === 'run') return ['ge', 'le'].includes(a[2]) && !isNaN(num(a[3])) && num(a[4]) > 1 && !F.has(k) ? {t: 'm', k, op: 'r' + a[2], v: num(a[3]), n: num(a[4])} : null;
  if (t === 'yr') return ['up', 'dn'].includes(a[2]) && num(a[3]) > 0 && !F.has(k) ? {t: 'm', k, op: a[2] === 'up' ? 'yu' : 'yd', v: num(a[3])} : null;
  if (t !== 'm') return null; const op = a[2], O = new Set(OPS(k).map(o => o[0])); if (!O.has(op) || ['rge', 'rle', 'yu', 'yd', 'nq'].includes(op)) return null;
  if (['hi', 'lo', 'tb', 'tl', 'ih', 'il', 'nar', 'wid'].includes(op)) return a.length === 3 ? {t: 'm', k, op, v: null} : null;
  const w = /^(-?\d+(?:\.\d+)?)억$/.exec(a[3] || ''), v = w ? +w[1] : num(a[3]); if (isNaN(v) || w && !(money(k) && ['yup', 'ydn'].includes(op))) return null; const f = a[4]; if (f && !(MT[k].u === 'won' && ['ge', 'le'].includes(op) && ['ly', 'yt'].includes(f)) && !(f === 'l4' && ['yup', 'ydn'].includes(op) && L4(k) && !['roe', 'roa'].includes(k))) return null;
  return {t: 'm', k, op, v, ...(w ? {w: 1} : {}), ...(f ? {[f]: 1} : {})};
}
/* 문장에 있는 수. 두 배, 절반, 두 자릿수 같은 말도 수로 */
const KN = {한: 1, 두: 2, 세: 3, 네: 4, 석: 3, 넉: 4, 다섯: 5, 여섯: 6, 일곱: 7, 여덟: 8, 아홉: 9, 열: 10, 스무: 20, 서른: 30, 이: 2, 삼: 3};
export function nums(t) {
  const N = new Set(), T = t.replace(/,/g, ''), add = (...a) => a.forEach(v => N.add(+(+v).toFixed(2))); let m;
  for (const r = /(\d+(?:\.\d+)?) ?조 ?(?:(\d+) ?(천)? ?억)?/g; (m = r.exec(T));) add(m[1] * 1e4 + (m[2] ? m[2] * (m[3] ? 1000 : 1) : 0));
  for (const r = /(\d+(?:\.\d+)?) ?(천|백)? ?억/g; (m = r.exec(T));) add(m[1] * ({천: 1000, 백: 100}[m[2]] || 1));
  for (const r = /(\d+(?:\.\d+)?|한|두|세|네|다섯|여섯|일곱|여덟|아홉|열) ?배/g; (m = r.exec(T));) { const v = KN[m[1]] || +m[1]; add(v, v * 100, (v - 1) * 100); }
  for (const r = /(\d+(?:\.\d+)?|한|두|석|세|넉|네|다섯|여섯|일곱|여덟|아홉|열|스무|서른) ?(년|해|개월|달|분기|개 ?분기|번|차례|건|곳|개|군데|위|회|%|일|등)?/g; (m = r.exec(T));) { const v = KN[m[1]] || +m[1]; add(v); if (/년|해/.test(m[2] || '')) add(v * 12); }
  if (/절반|반토막|반으로|갑절|곱절|따블|배로/.test(T)) add(50, 100, 200); if (/반년/.test(T)) add(6); if ((m = /(\d|한|두) ?년 ?반/.exec(T))) add((KN[m[1]] || +m[1]) * 12 + 6); if (/보다 ?(?:더 ?)?(?:큰|많|크|높)/.test(T)) add(100); if (/3분의 ?1/.test(T)) add(66.7, 33.3); if (/두 ?자릿수/.test(T)) add(10, 100); if (/한 ?자릿수/.test(T)) add(10, 0); if (/천억/.test(T)) add(1000); if (/백억/.test(T)) add(100);
  return N;
}
/* 셀 자료가 없는 말. AI 가 무엇이라 하든 못 읽은 말로 남긴다 */
const NOPE = /시가 ?총액|시총|(?<!주)주가|목표 ?주?가|PER|PBR|PSR|EBITDA|EPS|배당 ?(?:수익률|성향|률)|배당금|외국인|기관|지분율|내부자|거래량|직원|임직원|연봉|1인당|전망|좋아질|나빠질|유망|수혜|추천|저평가|고평가|연구 ?개발비|점유율|수출|해외 ?매출|(?:중국|미국|일본|국내|내수|유럽) ?매출|무차입|(?<!단기 ?)차입금|빚 ?없는|이자(?=[도를는]| ?보상| ?비용)|신용 ?등급|본사|소재지|설립|상장한 ?지|임상|회사채|감사 ?의견|환원율|신제품|꾸준|제자리|비슷한|처음으로|역대급|자본 ?잠식|평균 ?보다|경쟁사|내년|앞으로|향후|하반기|상반기|오너|총수|공장이 ?있는|1인 ?당/;
const LEAD = /^(?:요즘|최근|올해|작년|지난해|그리고|하지만|매우|아주|정말|꽤|좀|여전히|아직|들어|안에|사이|중|중에|중에서|가운데|관련|관련주|회사|기업|곳|데|업체|상장사|종목|주식|순서|순서로|순서대로|순위|순으로|순|하는|만드는|있는|찾아줘|보여줘|알려줘|모두|둘|다|인|인데|이면서|이고|한|또|및|이상|넘는|넘게|이하|밑|아래|새|만에|동안|공시|공시한|낸|난|난데|들|개|가장|제일|큰|많은|높은|낮은|좋은|나쁜|작은|적은|된|되는|나온|기준|현재|지금|이번|분기|년|개월|달|대비|보다|전|같은|이상인|이하인|사업|사업을|하고|나서|뒤|뒤에|함께|동시에|까지|에서|부터|씩|정도|약|쯤|한번도|번도|적|적이|것|수)$/, JO = /(?:에서는|에게서|이면서|이지만|에서|에게|한테|으로|까지|부터|보다|이나|인데|이고|이며|들은|들이|들을|은|는|이|가|을|를|의|도|에|로|만|과|와|랑|인|나|들|주|사)$/;
const names = P => (names.P === P ? names.a : ((names.P = P), (names.a = [...new Set(Object.values(P.co).map(v => S(v[0].replace(/^\(주\)/, ''))))].filter(n => n.length > 3 && !Object.values(P.co).some(c => c[2] === n)))));
/* 답 하나를 검사한다. out = {c: [{s: 조건, q: 문장 속 말}], lost: [못 옮긴 말]}. 돌려줌: {c, lost, why} */
export function check(text, out, X) {
  const SEE = [], GO = [], T = S(text), N = nums(text), C = [], lost = new Set(), why = [], left = new Set(); let rest = T; const lose = (q, w) => { why.push(w); const z = S(q); if (z && T.includes(z)) lost.add(String(q).trim()); else lost.add(text.trim()); };
  if (!out || !Array.isArray(out.c)) return {c: [], lost: [text], why: ['답의 꼴이 틀림']};
  for (const o of out.c) {
    let c = und(o?.s, X); const q = S(o?.q);
    /* 보기와 회사 보기: 말이 문장에 있고, 부른 회사가 정말 적혀 있을 때만 */
    if (c && ['see', 'go', 'g'].includes(c.t)) { const cs = c.t === 'go' ? c.cs || [c.co] : c.t === 'g' ? c.k : []; if (!q || !T.includes(q) || !cs.every(k => called(text, k, X)) || c.t === 'see' && c.at && !/작년|지난|올해|분기|20\d\d|년/.test(text)) { lose(o.q, `문장에 없는 회사나 때 ${o.s}`); continue; } left.add(q); cs.forEach(k => { const n = S(X.P.co[k][0]); if (T.includes(n)) left.add(n); }); if (c.t === 'see') SEE.push({k: c.k, at: c.at}); else if (c.t === 'g') { if (!C.some(z => JSON.stringify(z) === JSON.stringify(c))) C.push(c); } else { const {t, ...g} = c; GO.push(g); if (!C.some(z => z.t === 'g')) C.push({t: 'g', n: cs.map(k => X.P.co[k][0]).join(', '), k: cs}); } continue; }
    if (c?.t === 'm' && ['ge', 'le'].includes(c.op) && c.v === 0 && ['op', 'ni', 'cfo'].includes(c.k) && /(?:흑자|적자)(?:로|가)? ?(?:돌아|전환|바뀌|바뀐)/.test(o.q || '')) c = {t: 'm', k: c.k, op: c.op === 'le' ? 'tl' : 'tb', v: null};   // '적자로 돌아선' 은 그냥 적자가 아니라 바뀐 것
    if (c?.t === 'm' && c.k === 'ard' && /외상|매출채권/.test(o.q || '') && !/\d ?일|일수|날|기간|걸리/.test(o.q || '')) c = {...c, k: 'ar'};
    if (c?.t === 'm' && ['up', 'dn'].includes(c.op) && c.v === 1 && !/분기|연속|째|내리/.test(o.q || '')) c = {...c, op: c.op === 'up' ? 'yup' : 'ydn', v: 0};
    if (c && 'vg' === c.t) for (const z of ['k', 'b']) if (/매출채권|외상|재고(?!.{0,6}(?:일수|날))/.test(o.q || '') && !/일수|날|기간/.test(o.q || '')) c[z] = {ard: 'ar', invd: 'inv'}[c[z]] || c[z];   // 매출채권 증가율은 날짜가 아니라 금액
    if (c?.t === 'm' && ['yup', 'ydn'].includes(c.op) && c.v && /(?:전|앞|직전|지난) ?분기/.test(o.q || '')) { lose(o.q, '앞 분기와 견준 폭은 셀 수 없음'); continue; }
    /* 꼴만 헷갈린 것을 그 말에 적힌 단위로 바로잡는다: 10%p 좋아진 → 폭, 200억 줄어든 → 금액, 6분기째 → 분기, 세 번 → 횟수, 수를 안 적은 말 → 0 */
    if (c?.t === 'm') { const g = o.q || ''; if (['up', 'dn'].includes(c.op) && c.v > 4 && /%|배/.test(g)) c = {...c, op: c.op === 'up' ? 'yup' : 'ydn'}; if (['yup', 'ydn'].includes(c.op) && c.v && !c.w && money(c.k) && /억|조/.test(g) && !/%|배/.test(g)) c = {...c, w: 1}; if (['yp', 'yn'].includes(c.op) && /분기/.test(g) && !/년/.test(g)) c = {t: 'm', k: c.k, op: c.op === 'yp' ? 'rge' : 'rle', v: 0, n: c.v}; if (['yup', 'ydn'].includes(c.op) && c.v && !nums(g).size) c = {...c, v: 0}; }
    if (c?.t === 'e' && c.m && !c.n && nums(o.q || '').has(c.m) && /(?:번|차례|건|회) ?(?:이상|넘|이나)?/.test(o.q) && !/달|개월|년/.test(o.q)) c = {...c, n: c.m, m: 12};
    /* 업종과 사업 낱말은 문장에 그 이름이나 같은 뜻의 말이 있어야 한다. '엔터'를 공연·예술로, '회사'를 기타 제조로 짐작한 것을 막는다 */
    if (c && (c.t === 'i' || c.t === 'w')) { const W0 = c.t === 'w' ? X.W.w.find(w => w[0] === c.k) || [c.k] : [...c.k.flatMap(n => [n, ...n.split(/[·()\s]+/)]), ...Object.keys(KIN).filter(n => KIN[n].every(z => c.k.includes(z)) && KIN[n].length === c.k.length)], ok = W0.map(S).filter(n => n.length > 1 && !/^(소재|부품|기타|제조|서비스|투자|전문|장비|회사|기기)$/.test(n)).some(n => q.includes(n) || n.length > 2 && q.includes(n.slice(0, -1)) || n.length === 2 && q.includes(n)); if (!ok && !(c.k === '김')) { lose(o.q, `문장에 없는 업종이나 낱말 ${o.s}`); continue; } }
    /* 새 꼴은 그 회사, 물건, 상태, 빼는 말이 문장에 있어야 한다 */
    if (c) { const nm = n => T.includes(S(n)) || T.includes(S(n).slice(0, -1)) && S(n).length > 3, Z = c.t === 'not' ? c.a : [c]; if (Z.some(z => z.t === 'co' && !nm(z.n) || z.t === 'b' && !nm(z.n || z.k) || z.t === 'p' && !T.includes(S(z.k))) || Z.some(z => z.t === 's') && !/정지|멈|상장폐지|상폐|관리종목|회생|법정관리|채권단|워크아웃|감사|의견|한정|계속기업|부도|못 ?갚|미지급|풀린/.test(text) || (c.t === 'not' || o.s[0] === '!') && !/빼|뺀|제외|말고|피하|피할|싫|거르|걸러|아닌/.test(text)) { lose(o.q, `문장에 없는 이름 ${o.s}`); continue; } }
    if (!c) { lose(o?.q, `모르는 조건 ${o?.s}`); continue; } if (q.length < 1 || !T.includes(q)) { lose('', `문장에 없는 말 ${o?.q}`); continue; }
    if (NOPE.test(['ih', 'il'].includes(c.op) ? o.q.replace(/평균 ?보다/g, '') : o.q) && !(c.t === 'e' && c.k.includes('loan')) && c.t !== 's' && !(c.t === 'p' && S(c.k).length > 1 && NOPE.test(c.k))) { lose(o.q, '셀 자료가 없는 말'); continue; }
    /* 숫자는 문장에 있던 수여야 한다. 정해 둔 기본값만 예외 */
    const V = []; for (const z of c.t === 'not' ? c.a : [c]) { if (typeof z.v === 'number' && z.v !== 0) V.push([Math.abs(z.v), ['up', 'dn'].includes(z.op) && z.v === 1 || z.lt && /(?:억|조|원|%|퍼센트) ?대/.test(text)]); if (z.t === 'e' && !z.y) V.push(z.d ? [z.d, z.d === 7 && /이번 ?주|일주일|한 ?주/.test(text) || z.d === 15 && /보름/.test(text) || z.d === 10 && /열흘/.test(text)] : [z.m, z.m === 12]); if (z.n && typeof z.n === 'number') V.push([z.n, z.t === 'top' && (z.n === 10 || z.n === 1 && /어디|누구|하나|한 ?곳|제일|가장/.test(text))]); if (z.x) V.push([z.x, z.x < 1 && (N.has(+(1 / z.x).toFixed(2)) || N.has(+(z.x * 100).toFixed(2)) || z.x === .5 && /절반|반도|반이/.test(text)) || N.has(+((z.x - 1) * 100).toFixed(2))]); }
    const badv = V.find(([v, ok]) => !ok && !N.has(+v.toFixed(2)) && !N.has(+(v / 100).toFixed(2))); if (badv) { lose(o.q, `문장에 없는 수 ${badv[0]}`); continue; }
    if (c.y && !(c.y === 2026 ? /올해|2026|26년/ : /작년|지난해|2025|25년|전년/).test(text)) { lose(o.q, '문장에 없는 해'); continue; } if (c.ly && !/작년|지난해|2025|25년/.test(text) || c.yt && !/올해|2026|들어/.test(text)) { lose(o.q, '문장에 없는 해'); continue; }
    if (!C.some(z => JSON.stringify(z) === JSON.stringify(c))) C.push(c); if (out.c.length === 1 || q.length <= Math.max(16, T.length * .7)) left.add(q);
  }
  for (const l of out.lost || []) { const z = S(l); if (z && T.includes(z) && !/^(?:회사|기업|곳|주|종목|상장사|업체|데)$/.test(z)) lost.add(String(l).trim()); }
  const no = text.match(new RegExp(NOPE.source, 'g')); if (no) no.filter(w => !(/평균/.test(w) && C.some(c => ['ih', 'il'].includes(c.op)) || /감사/.test(w) && C.some(c => c.t === 's'))).forEach(w => { if (![...lost].some(z => S(z).includes(S(w)))) lost.add(w); });
  /* 문장에 적힌 수가 어느 조건에도 안 쓰였으면 말해 준다 */
  const VS = C.flatMap(c => (c.t === 'not' ? c.a : [c])).flatMap(c => [c.v, c.n, c.m, c.d, c.x, c.x && 1 / c.x, c.x && c.x * 100, c.x === .1 ? 1 : null, c.op === 'yup' || c.op === 'ydn' ? c.v / 100 + 1 : null, c.v / 100].filter(v => v != null).map(Math.abs)); for (const m of text.matchAll(/\d[\d,.]*(?: ?조(?: ?\d[\d,]*천? ?억)?| ?[천백]? ?억| ?(?:%p?|배|일|곳|개(?! ?분기)|위|번|건|명|주|원|살))/g)) { if ([...nums(m[0])].some(v => VS.some(z => Math.abs(z - v) < .02)) && left.add(S(m[0])) || [...lost].some(z => S(z).includes(S(m[0])))) continue; lost.add(m[0]); why.push(`쓰지 않은 수 ${m[0]}`); }
  /* 납품처로 쓰이지 않은 회사 이름 */
  const WS = text.split(/\s+/); for (const n of names(X.P)) if (WS.some((w, i) => w.startsWith(n) || (w + (WS[i + 1] || '')).startsWith(n) && w.length > 1 && n.startsWith(w)) && !C.flatMap(c => (c.t === 'not' ? c.a : [c])).some(c => ['c', 'co', 'b'].includes(c.t) && S(c.n || c.k) === n || c.t === 'g' && c.k.some(k => S(X.P.co[k][0]) === n)) && ![...lost].some(z => S(z).includes(n))) { lost.add(n); why.push(`쓰지 않은 회사 이름 ${n}`); }
  /* 쓰지도 않고 못 읽었다고도 안 한 낱말이 남으면 말해 준다 */
  const used = [...left, ...[...lost].map(S)]; for (const w0 of text.split(/[\s,.?!·]+/).filter(Boolean)) { const w = S(w0); if (LEAD.test(w) || used.some(u => u.includes(w) || w.includes(u) && u.length >= 2)) continue; const b = w.replace(JO, ''); if (!b || LEAD.test(b) || used.some(u => u.includes(b))) continue; lost.add(w0); why.push(`쓰지 않은 말 ${w0}`); }
  /* '가장 나쁜 다섯 곳' 을 순위와 '2021년 이후 가장 낮다' 로 두 번 옮긴 것은 순위만 */
  const CC = C.filter(c => !(c.t === 'e' && c.m === 12 && C.some(z => z !== c && z.t === 'e' && !z.no === !c.no && String(z.k) === String(c.k) && (z.y || z.m !== 12)))).filter(c => !(c.t === 'm' && ['hi', 'lo'].includes(c.op) && C.some(z => z.t === 'top' && z.k === c.k)));
  return {c: CC, lost: [...lost].filter(l => !LEAD.test(S(l))), why, ...(SEE.length ? {see: SEE} : {}), ...(GO.length ? {go: GO} : {})};
}
/* 규칙이 이미 읽은 조건을 AI 답이 말없이 빠뜨렸으면 되살린다. 업종, 시장, 사업 낱말, 납품처는 규칙이 이름을 보고 읽은 것이라 그대로 합치고, 나머지(숫자, 공시)는 못 읽은 말로 알린다 */
export function join(r, z) {
  const ri = r.c.filter(c => c.t === 'i' && !c.no); if (ri.length === 1) z = {...z, c: z.c.map(a => (a.t === 'i' && !a.no && a.k.every(k => ri[0].k.includes(k)) ? ri[0] : a))};   // 업종 묶음은 규칙이 더 넓게 안다
  const has = c => z.c.some(a => JSON.stringify(a) === JSON.stringify(c) || a.t === 'not' && a.a.some(y => y.k === c.k && y.t === c.t) || ('iw'.includes(c.t) && 'iw'.includes(a.t)) || (a.t === c.t && 'kc'.includes(c.t)) || (a.t === 'e' && c.t === 'e' && c.k.some(k => a.k.includes(k))) || (['m', 'top', 'vs', 'vg', 'rt', 'co'].includes(c.t) && ([a.k, a.b].some(k => k && (k === c.k || k === c.b)) || ['tb', 'tl', 'nar', 'wid'].includes(c.op) && a.op === c.op))), told = c => z.lost.some(l => say(c).split(/[\s,·()]+/).some(w => w.length > 1 && S(l).includes(w)));
  const C = [...z.c], L = [...z.lost]; for (const c of r.c) { if (has(c) || told(c)) continue; if ('ikwc'.includes(c.t)) C.push(c); else L.push(say(c)); } return {...z, c: C, lost: L};
}
export const key = t => String(t || '').replace(/[\s,.?!]+/g, '').slice(0, 200);
/* 규칙이 작은 알림으로만 남긴 말(제지, 빙과)도 못 읽은 말이다 */
export const full = r => (r.note?.length ? {...r, lost: [...r.lost, ...r.note.filter(w => !LEAD.test(S(w)))]} : r);
/* 규칙이 다 읽었으면 그대로, 남은 말이 있을 때만 AI 가 읽어 둔 답을 본다. 더 많이 읽은 때만 내놓는다 */
export function second(text, r, X, book = globalThis.SEEKAI) {
  if (r) r = full(r);
  if (!r?.lost?.length || !book) return null; const o = book[key(text)]; if (!o) return null; const z = join(r, check(text, o, X)); if (!z.c.length || z.lost.length > r.lost.length || JSON.stringify(z.c) === JSON.stringify(r.c) && z.lost.length === r.lost.length) return null;
  return {...z, say: back(z.c)};
}
/* 되읽어 주기: 읽은 조건을 우리말 한 줄씩 */
export const back = C => C.map(say);
