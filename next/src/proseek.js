// 회사 찾기: 숫자의 흐름, 공시로 난 사건, 사업보고서에 적힌 말을 한 질문에 섞는다. 점수도 추천도 없고, 걸린 까닭만 남긴다.
const LQ = '2026Q3';
export const EVT = {cb: '전환사채 발행', bw: '신주인수권부사채 발행', eb: '교환사채 발행', paid: '유상증자', both: '유무상증자', free: '무상증자', buy: '자사주 취득', burn: '주식 소각', sell: '자사주 처분', red: '감자', refix: '전환가액 조정', div: '배당 결정', merge: '합병', split: '분할이나 주식 교환', acq: '다른 회사 지분이나 영업 취득', disp: '다른 회사 지분이나 영업 처분', own: '최대주주 변경', ceo: '대표이사 변경', fac: '시설투자나 부동산 취득', con: '공급계약 체결', end: '공급계약 해지', stop: '영업정지나 생산중단', loan: '단기차입금 증가', guar: '다른 회사 빚보증', law: '소송', fraud: '횡령이나 배임 (혐의 포함)', late: '불성실공시법인 지정', mgmt: '관리종목이나 상장폐지 안내', halt: '주권 매매거래정지', reorg: '회생이나 부도'};
export const EVG = [['자금 조달', ['cb', 'bw', 'eb', 'paid', 'both', 'loan']], ['자본 변동', ['free', 'buy', 'burn', 'sell', 'red', 'refix', 'div']], ['지배구조·M&A', ['merge', 'split', 'acq', 'disp', 'own', 'ceo']], ['사업', ['con', 'end', 'fac', 'stop', 'guar']], ['다툼과 시장 조치', ['law', 'fraud', 'late', 'mgmt', 'halt', 'reorg']]];
export const MET = [['rev', '매출', 'won'], ['op', '영업이익', 'won'], ['opm', '영업이익률', '%'], ['gpm', '매출총이익률', '%'], ['ni', '순이익', 'won'], ['cfo', '영업현금흐름', 'won'], ['fcf', '잉여현금흐름 (FCF)', 'won'], ['capex', 'CAPEX', 'won'], ['cash', '현금성자산', 'end'], ['invd', '재고일수 (DIO)', '일'], ['ard', '매출채권일수 (DSO)', '일'], ['debt', '부채비율', '%'], ['roe', 'ROE', '%'], ['rate', '공장 가동률', 'f%'], ['cust', '가장 큰 고객 비중', 'f%'], ['ord', '공시한 계약 금액 ÷ 매출 (수주잔고 아님)', 'f%']];
export const MT = Object.fromEntries(MET.map(m => [m[0], {t: m[1], u: m[2]}])), fact = k => MT[k]?.u === 'f%', money = k => ['won', 'end'].includes(MT[k]?.u);
export const OPS = k => (fact(k) ? [['ge', '이상'], ['le', '이하']] : [['up', '내리 늘었다'], ['dn', '내리 줄었다'], ['yup', '1년 전보다 늘었다'], ['ydn', '1년 전보다 줄었다'], ['ge', '이상'], ['le', '이하'], ['hi', '2021년 이후 가장 높다'], ['lo', '2021년 이후 가장 낮다'], ...(['op', 'ni', 'cfo'].includes(k) ? [['tb', '1년 전 적자에서 흑자로'], ['tl', '1년 전 흑자에서 적자로']] : [])]);
export const unitOf = c => (c.op === 'up' || c.op === 'dn' ? '개 분기' : ['yup', 'ydn'].includes(c.op) ? (money(c.k) ? '%' : MT[c.k].u === '일' ? '일' : '%p') : ['ge', 'le'].includes(c.op) ? (money(c.k) ? '억 원' : MT[c.k].u.replace('f', '')) : '');
export const START = (k, op) => ({t: 'm', k, op, v: op === 'up' || op === 'dn' ? 3 : op === 'yup' || op === 'ydn' ? (money(k) ? 30 : MT[k].u === '일' ? 20 : 5) : op === 'ge' || op === 'le' ? ({rev: 1000, cash: 1000, opm: 10, gpm: 30, debt: 200, invd: 100, ard: 100, roe: 10, rate: 90, cust: 30, ord: 100}[k] ?? 0) : null});

const won = v => { const a = Math.abs(v), s = v < 0 ? '−' : ''; return a >= 1e4 ? `${s}${(a / 1e4).toFixed(1)}조` : `${s}${a >= 10 ? Math.round(a).toLocaleString('ko-KR') : a.toFixed(1)}억`; };
export const show = (k, v) => (v == null ? '–' : money(k) ? won(v) : MT[k].u === '일' ? `${Math.round(v)}일` : `${v < 0 ? '−' : ''}${Math.abs(v).toFixed(1)}%`);
const jo = d => `${d.slice(2, 4)}.${d.slice(4, 6)}.${d.slice(6)}`;

/* 회사마다 분기 표를 한 번만 셈해 둔다 */
const memo = new Map(); export const tab = (P, c, table) => { if (!memo.has(c)) memo.set(c, table(P, c)); return memo.get(c); };
const seq = (P, c, k, T) => { const D = tab(P, c, T); return P.Q.slice(0, P.Q.indexOf(LQ) + 1).map(q => D[q]?.[k] ?? null); };
const odd = (k, v) => (k === 'invd' || k === 'ard') && v > 730;   // 원가나 매출이 아주 작아 튀는 값

/* 조건 하나를 회사 하나에: null = 자료가 없어 못 셈, false = 아님, 아니면 까닭 */
export function test(c, code, {P, F, W, table}) {
  if (c.t === 'i') return c.k.includes(P.co[code][2]) ? {s: P.co[code][2]} : false;
  if (c.t === 'k') return P.co[code][1] === c.k ? {s: c.k} : false;
  if (c.t === 'e') { const from = back(F.asof, c.m), a = c.k.flatMap(k => (F.ev[code]?.[k] || []).filter(e => e[0] >= from).map(e => [e[0], e[1], e[2], k])).sort((x, y) => (x[0] < y[0] ? 1 : -1)); return c.no ? (a.length ? false : {s: '없음'}) : a.length ? {s: `${jo(a[0][0])}${a.length > 1 ? `, ${a.length}건` : ''}`, x: a, o: +a[0][0]} : false; }
  if (c.t === 'w') { const i = W.w.findIndex(w => w[0] === c.k), h = W.x[i]?.[code]; return h && h[0] >= (c.any ? 1 : 3) ? {s: h[2], q: 1, o: h[1]} : false; }
  if (fact(c.k)) { const f = F.f[code]; let v = f?.[c.k]?.[0], n = f?.[c.k]?.[2] ?? f?.[c.k]?.[1]; if (c.k === 'ord') { const r = seq(P, code, 'rev', table).slice(-4); if (v == null || r.some(z => z == null)) return null; v = v / r.reduce((a, b) => a + b, 0) * 100; n = `${f.ord[1]}건`; if (!isFinite(v)) return null; } if (v == null) return null; return (c.op === 'ge' ? v >= c.v : v <= c.v) ? {s: `${v.toFixed(1)}%`, n, o: v} : false; }
  const a = seq(P, code, c.k, table), L = a.length, v = a[L - 1], y = a[L - 5]; if (v == null || odd(c.k, v)) return null;
  const S = z => show(c.k, z);
  if (c.op === 'up' || c.op === 'dn') { const z = a.slice(L - 1 - c.v); if (z.length < c.v + 1 || z.some(x => x == null)) return null; return z.every((x, i) => !i || (c.op === 'up' ? x > z[i - 1] : x < z[i - 1])) ? {s: z.map((x, i, w) => (MT[c.k].u === '일' ? (w.some((q, j) => j && Math.round(q) === Math.round(w[j - 1])) ? x.toFixed(1) : `${Math.round(x)}`) : S(x))).join(' → ') + (MT[c.k].u === '일' ? '일' : ''), o: money(c.k) && z[0] > 0 ? z.at(-1) / z[0] : z.at(-1) - z[0], k: c.k} : false; }
  if (c.op === 'yup' || c.op === 'ydn') { if (y == null || (money(c.k) && y <= 0)) return null; const g = money(c.k) ? (v / y - 1) * 100 : v - y; return (c.op === 'yup' ? g >= c.v : g <= -c.v) ? {s: `${S(y)} → ${S(v)}`, o: g, k: c.k} : false; }
  if (c.op === 'hi' || c.op === 'lo') { const z = a.filter(x => x != null); if (z.length < 12) return null; const m = c.op === 'hi' ? Math.max(...z) : Math.min(...z); return v === m && z.filter(x => x === m).length === 1 ? {s: S(v), o: v, k: c.k} : false; }
  if (c.op === 'tb' || c.op === 'tl') { if (y == null) return null; return (c.op === 'tb' ? y < 0 && v > 0 : y > 0 && v < 0) ? {s: `${S(y)} → ${S(v)}`, o: v, k: c.k} : false; }
  let x = v; if (MT[c.k].u === 'won') { const z = a.slice(-4); if (z.some(q => q == null)) return null; x = z.reduce((p, q) => p + q, 0); } return (c.op === 'ge' ? x >= c.v : x <= c.v) ? {s: S(x), o: x, k: c.k} : false;
}
const back = (d, m) => { const n = +d.slice(0, 4) * 12 + +d.slice(4, 6) - 1 - m; return `${Math.floor(n / 12)}${String(n % 12 + 1).padStart(2, '0')}${d.slice(6)}`; };
export function run(C, X) {
  const codes = Object.keys(X.P.co), each = C.map(() => 0), miss = new Set(), hit = [], less = C.map(() => 0);
  codes.forEach(code => { const r = C.map(c => test(c, code, X)); r.forEach((z, i) => { if (z) each[i]++; }); if (r.filter(z => !z).length === 1) less[r.findIndex(z => !z)]++; if (r.every(Boolean)) hit.push({code, r}); else if (r.every(z => z !== false)) miss.add(code); });
  return {hit, each, less: less.map(n => n + hit.length), miss: miss.size, all: codes.length};
}
export const say = c => (c.t === 'i' ? `${c.k.join(', ')} 업종` : c.t === 'k' ? c.k : c.t === 'e' ? `최근 ${c.m}개월 ${c.k.map(k => EVT[k]).join(' 또는 ')} ${c.no ? '없음' : '공시'}` : c.t === 'w' ? `${c.k}, ${c.any ? '보고서 어디든' : '제품이나 매출에 적힘'}` : `${MT[c.k].t} ${c.op === 'up' || c.op === 'dn' ? `${c.v}개 분기 ` : ''}${OPS(c.k).find(o => o[0] === c.op)[1].replace(/^(이상|이하)$/, `${c.v?.toLocaleString('ko-KR')}${unitOf(c)} $1`)}${['yup', 'ydn'].includes(c.op) && c.v ? ` (${c.v}${unitOf(c)} 넘게)` : ''}`);

/* 말로 쓴 질문을 조건으로. 못 알아들은 말은 버리지 않고 돌려준다 */
const NUM = {한: 1, 두: 2, 세: 3, 네: 4, 다섯: 5, 여섯: 6, 일곱: 7, 여덟: 8};
const MW = [['invd', '재고 ?일수(?: ?\\(DIO\\))?|재고|DIO'], ['ard', '매출채권 ?일수(?: ?\\(DSO\\))?|외상 ?일수|외상|매출채권|DSO'], ['gpm', '매출총이익률|총이익률'], ['opm', '영업이익률|이익률|마진'], ['op', '영업이익|영업손실|영업손익'], ['ni', '순이익|순손실'], ['ord', '수주잔고|남은 ?일감|일감'], ['cust', '(?:한|큰|최대) ?고객|고객 ?비중|고객 ?의존'], ['rate', '가동률'], ['rev', '매출'], ['fcf', '쓰고 ?남은 ?현금|잉여현금'], ['cfo', '영업현금흐름|현금흐름'], ['capex', '설비투자'], ['cash', '현금'], ['debt', '부채비율|부채'], ['roe', 'ROE|자기자본이익률'], ['op', '적자|흑자']];
const EW = [['cb', '전환사채|CB'], ['bw', '신주인수권부사채|BW'], ['eb', '교환사채|EB'], ['paid', '유상증자|유증'], ['free', '무상증자|무증'], ['burn', '(?:자사주|자기주식|주식)?[을를]? ?(?:소각|태[운우워])'], ['loan', '단기 ?차입'], ['sell', '자사주 ?처분|자기주식 ?처분'], ['buy', '자사주|자기주식'], ['red', '감자'], ['refix', '전환가액?|리픽싱'], ['div', '배당'], ['merge', '합병'], ['split', '분할'], ['own', '(?:최대 ?|대)주주|주인이? ?바'], ['ceo', '대표이?사?가? ?(?:바뀌|변경|교체)|대표이사'], ['fac', '시설 ?투자|증설|공장을? ?(?:짓|지)|신공장'], ['end', '계약 ?해지|해지'], ['con', '공급 ?계약|수주|계약'], ['stop', '영업 ?정지|생산 ?중단'], ['guar', '빚보증|채무 ?보증'], ['law', '소송'], ['fraud', '횡령|배임'], ['late', '불성실 ?공시'], ['mgmt', '관리종목|상장 ?폐지'], ['halt', '거래 ?정지'], ['reorg', '회생|부도|파산'], ['acq', '지분 ?(?:취득|인수)|인수'], ['disp', '지분 ?매각|매각']];
export function parse(text, {P, W}) {
  const out = [], lost = [], IN = [...new Set(Object.values(P.co).map(c => c[2]))], WW = W.w.flatMap(w => w.map(z => [z, w[0]])).sort((a, b) => b[0].length - a[0].length);
  text = text.replace(/(\d+) ?조 ?(\d+) ?천 ?억/g, (_, a, b) => `${a * 10000 + b * 1000}억`).replace(/(\d+) ?천 ?억/g, (_, a) => `${a * 1000}억`).replace(/(\d+) ?조 ?(\d+) ?억/g, (_, a, b) => `${+a * 10000 + +b}억`).replace(/순손실[이가]? ?아닌/g, '순이익 흑자').replace(/(?:적자|손실)[이가]? ?아닌|(?:적자|손실)[을를]? ?내지 ?않은/g, ' 흑자').replace(/[을를]? ?넘지 ?않[는은]/g, ' 이하').replace(/마이너스/g, '적자').replace(/(두|세|네|다섯|열) ?배/g, (_, a) => `${{두: 2, 세: 3, 네: 4, 다섯: 5, 열: 10}[a]}배`).replace(/플러스/g, '흑자').replace(/(수주잔고[^,]*?매출의) ?(두|세|네|\d+) ?배/g, (_, a, b) => `${a.replace('매출', '')} ${(NUM[b] || +b) * 100}%`);
  const parts = text.replace(/\s+/g, ' ').split(/[,;，]|(?<=[가-힣 ](?:았|었|였|했|졌|렸|랐|났|냈|겼|꼈|이|하|은|는|높|낮|많|적|줄|늘|넘|없|있|크|작|뀌|기|중이))(?:고|으며|며|으면서|면서|는데|은데|인데)(?=\s|$)|그리고|이면서|\s(?:및|또)\s/).map(s => s?.trim()).filter(Boolean);
  parts.forEach(s => { if (/시가 ?총액|(?<!주)주가|목표가|PER|PBR|전망/.test(s)) { lost.push(s); return; } let z = s, got = 0; const eat = re => { const m = z.match(re); if (m) { z = z.replace(m[0], ' '); got++; } return m; };
    const per = z.match(/(\d+|한|두|세|네|다섯|여섯) ?(년|개월|달)/), mon = per ? Math.min(24, (NUM[per[1]] || +per[1]) * (per[2] === '년' ? 12 : 1)) : /올해/.test(z) ? 12 : 12, no = /안 ?(?:냈|낸|한|했)|않|없/.test(z);
    const mk = eat(/코스피|코스닥|코넥스/); if (mk) out.push({t: 'k', k: mk[0]});
    const up = eat(/업종/), it = WW.find(([w]) => (/^[A-Za-z0-9 \-/]+$/.test(w) ? new RegExp(`(?<![A-Za-z0-9])${w.replace(/[-/]/g, '\\$&')}(?![A-Za-z0-9])`, 'i').test(z) : z.includes(w)));
    if (it && !up) { z = z.replace(new RegExp(it[0].replace(/[-/]/g, '\\$&'), 'i'), ' '); got++; out.push({t: 'w', k: it[1]}); }
    if (!it || up) { const hot = [...MW, ...EW].map(([, q]) => q).join('|'), w = (z.match(/[가-힣A-Za-z]{2,}/g) || []).filter(x => !new RegExp(hot).test(x)), a = [...new Set(w.flatMap(x => IN.filter(i => i.split(/[·()\s]/).some(q => q.length > 1 && !['기타', '제조', '서비스', '투자', '전문'].includes(q) && (x === q || x.startsWith(q) && x.length - q.length <= 2)))))]; if (a.length) { out.push({t: 'i', k: a}); got++; } }
    let e = null; for (;;) { const f = EW.find(([k, q]) => new RegExp(q).test(z) && !(k === 'con' && /수주잔고/.test(z)) && !(k === 'fac' && /설비투자/.test(z))); if (!f) break; e = f; eat(new RegExp(f[1])); if (/이나|거나|또는|혹은|자나 /.test(s) && out.at(-1)?.t === 'e' && out.at(-1).s === s) out.at(-1).k.push(f[0]); else out.push({t: 'e', k: [f[0]], m: mon, s, ...(no ? {no: 1} : {})}); }
    const m = MW.find(([, p]) => new RegExp(p).test(z)); if (m && !(e && m[0] === 'capex')) { const k = m[0]; z = z.replace(new RegExp(m[1]), x => (/적자|흑자|손실/.test(x) ? x : ' ')); got++;
      const n = z.match(/(\d+|한|두|세|네|다섯|여섯|일곱|여덟) ?(?:개 ?)?분기/), num = z.replace(/\d+ ?(?:년|개월|분기|개 ?분기)/g, '').match(/(-?\d[\d,]*(?:\.\d+)?) ?(조|억|%|퍼센트|일|배)?/), t = z.replace(/분기 ?(?:연속|내리|째)/, '분기'), U = /늘|증가|오[르른]|올[랐라]|좋아|나아|길어|높아|커|성장/.test(t), Dn = /줄|감소|내[렸린려]|떨어|짧아|낮아|작아|나빠/.test(t);
      let c = null; const V = num && (+num[1].replace(/,/g, '') * (num[2] === '조' ? 1e4 : 1));
      if (/흑자 ?(?:로|전환)|흑자가 ?된/.test(t)) c = {op: 'tb'}; else if (/적자 ?(?:로|전환)|적자가 ?된/.test(t)) c = {op: 'tl'}; else if (/적자|손실/.test(t) && !fact(k)) c = {op: 'le', v: 0}; else if (/흑자/.test(t)) c = {op: 'ge', v: 0}; else if (n && (U || Dn) && !fact(k)) c = {op: U ? 'up' : 'dn', v: Math.max(1, Math.min(8, NUM[n[1]] || +n[1]))};
      else if (/가장 ?(?:높|많|길)|최고|최대|사상/.test(t) && !fact(k)) c = {op: 'hi'}; else if (/가장 ?(?:낮|적|짧)|최저|최소/.test(t) && !fact(k)) c = {op: 'lo'};
      else if (V != null && (U || Dn) && !fact(k)) c = {op: U ? 'yup' : 'ydn', v: num[2] === '배' ? (V - 1) * 100 : V}; else if (V != null && /%p/.test(z) && !fact(k)) c = {op: /나빠|줄|떨/.test(t) ? 'ydn' : 'yup', v: V}; else if (V != null) c = {op: /이하|미만|아래|안 ?되|밑|낮|작|적/.test(t) ? 'le' : 'ge', v: V}; else if ((U || Dn) && !fact(k)) c = {op: U ? 'yup' : 'ydn', v: 0}; else if (/높|많|길/.test(t)) c = {op: 'ge', v: START(k, 'ge').v}; else if (/낮|적|짧/.test(t)) c = {op: 'le', v: START(k, 'ge').v};
      const rg = [...z.matchAll(/(\d[\d,]*(?:\.\d+)?) ?(조|억|%)?[^\d]{0,4}?(이상|넘|초과|이하|미만|아래)/g)]; if (rg.length === 2 && !n && !(U || Dn)) { rg.forEach(x => out.push({t: 'm', k, op: /이하|미만|아래/.test(x[3]) ? 'le' : 'ge', v: +x[1].replace(/,/g, '') * (x[2] === '조' ? 1e4 : 1)})); }
      else if (c) out.push({t: 'm', k, v: null, ...c}); else got--; }
    if (got <= 0) lost.push(s); else { const y = MW.find(([, p]) => new RegExp(p).test(z.replace(/수주잔고|적자|흑자/g, ''))), d = m0(z, s, out); if (y || d) lost.push(s); } });
  const seen = new Set(); out.forEach(c => delete c.s); return {c: out.filter(c => { const k = JSON.stringify([c.t, c.k, c.op]); return seen.has(k) ? false : seen.add(k); }), lost};
}

function m0(z, s, out) { return /턴어라운드|무차입|악성|(?:급|폭)[증감]/.test(z); }
