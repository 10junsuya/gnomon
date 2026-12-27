// 엑셀에서 회사 숫자 읽기: 줄 이름(사전, 규칙, 작은 AI)으로 후보를 뽑고, 더하거나 빼서 맞는지로 표 전체를 한꺼번에 고른다. 파일은 이 브라우저 안에서만 읽는다
// 순서: 단위와 통화 → 이름 다듬기(괄호의 뜻을 가른다) → 후보 → 셈이 맞는 짝 고르기 → 이름이 낯선 빈칸을 셈으로 찾기. 시험: tools/test_xl.mjs
export const SLOT = {rev: '매출', cogs: '매출원가', gp: '매출총이익', sga: '판매비와관리비', op: '영업이익', ni: '순이익', cfo: '영업현금흐름', capex: 'CAPEX', assets: '자산총계', ca: '유동자산', cash: '현금성자산', ar: '매출채권', inv: '재고자산', ppe: '유형자산', liab: '부채총계', cl: '유동부채', eq: '자본총계'};
export const SHEET = k => (['rev', 'cogs', 'gp', 'sga', 'op', 'ni'].includes(k) ? 'IS' : k === 'cfo' || k === 'capex' ? 'CF' : 'BS');
const D = {
  rev: '수익 매출액 매출 수익합계 영업수익 매출수익 순매출 순매출액 총수익 revenue revenues netrevenue netrevenues sales netsales turnover salestocustomers salestoexternalcustomers revenuefromcontractswithcustomers revenuesfromcontractswithcustomers salesrevenue operatingrevenue operatingrevenues salesandrevenues',
  cogs: '매출원가 영업원가 원가 cogs costofsales costofrevenue costofrevenues costofgoodssold costsofsales costofproductsandservices costofgoodsandservicessold costofsalesandservices costofproductssold cor',
  gp: '매출총이익 매출이익 매출총손익 매출총손실 grossprofit grossmargin grossincome gp', sga: '판매비와관리비 판매및일반관리비 판매비와일반관리비 판매비및관리비 판매비및일반관리비 판매관리비 판관비 sga sg&a sellinggeneralandadministrative sellinggeneralandadministrativeexpenses sellinggeneraladministrativeexpenses',
  op: '영업이익 영업손익 영업손실 영업적자 operatingloss operatingincome operatingprofit incomefromoperations operatingearnings profitfromoperations operatingincomeloss op', ni: '당기순이익 분기연결순이익 반기연결순이익 당기연결순이익 분기연결순손익 당기연결순손익 분기순이익 반기순이익 당기순손실 분기순손실 반기순손실 당기손실 분기손실 순적자 당기순적자 분기순적자 당분기순손실 연결분기순손실 연결당기순손실 분기연결순손실 당기연결순손실 당기순손익 분기순손익 반기순손익 당분기순이익 당반기순이익 연결분기순손익 연결당기순이익 연결분기순이익 순이익 순손익 순손실 세후이익 세후순이익 netincome netprofit netearnings netloss netincomeloss profitfortheyear profitfortheperiod ni pat',
  cfo: '영업활동현금흐름 영업활동으로인한순현금흐름 영업활동으로인한현금흐름 영업활동순현금흐름 영업활동으로인한순현금흐름 영업현금흐름 영업활동으로부터의현금흐름 영업활동에서창출된현금흐름 영업활동으로인한순현금 operatingcashflow cashflowfromoperations cashflowsfromoperatingactivities netcashprovidedbyoperatingactivities netcashfromoperatingactivities netcashprovidedbyusedinoperatingactivities cfo ocf cffromoperations cffromoperatingactivities cashfromoperations operatingcf 영업cf 영업활동cf 영업활동현금 영업활동순현금',
  capex: '유형자산의취득 유형자산의증가 유형자산취득 설비투자 시설투자 capex capitalexpenditures capitalexpenditure purchaseofpropertyplantandequipment purchasesofpropertyplantandequipment acquisitionofpropertyplantandequipment 유형자산의취득으로인한현금유출',
  assets: '자산총계 자산합계 총자산 자산계 totalassets assets', ca: '유동자산 유동자산합계 currentassets', cash: '현금및현금성자산 현금 보유현금 현금잔액 현금및현금등가물 현금성자산 현금과현금성자산 cashandcashequivalents cash&cashequivalents cash&equivalents cashandequivalents 기말현금 기말의현금 기말현금및현금성자산 기말의현금및현금성자산 분기말현금및현금성자산 분기말의현금및현금성자산 당기말현금 cashatendofperiod cashandcashequivalentsatendofperiod', ar: '매출채권 단기매출채권 유동매출채권 accountsreceivable tradereceivables accountsreceivablenet receivablesnet accountsreceivabletrade 매출채권및기타채권 매출채권및기타유동채권 매출채권및기타수취채권 tradeandotherreceivables',
  inv: '재고자산 유동재고자산 재고 inventories inventory inventoriesnet', ppe: '유형자산 유형자산순액 propertyplantandequipment propertyplantandequipmentnet pp&e ppe', liab: '부채총계 부채합계 총부채 부채계 부채 totalliabilities liabilities', cl: '유동부채 currentliabilities', eq: '자본총계 자본합계 총자본 자기자본 자본 자본계 순자산 totalequity totalshareholdersequity totalstockholdersequity equity shareholdersequity stockholdersequity 기말자본 분기말자본 반기말자본',
  nca: '비유동자산 고정자산 noncurrentassets', ncl: '비유동부채 고정부채 noncurrentliabilities', opex: '영업비용 총영업비용 operatingexpenses totaloperatingexpenses', le: '부채와자본총계 부채및자본총계 자본과부채총계 자본및부채총계 부채와자본의총계 totalliabilitiesandequity totalliabilitiesandshareholdersequity totalliabilitiesandstockholdersequity'};
const MAP = new Map(Object.entries(D).flatMap(([k, v]) => v.split(' ').map(n => [n, k])));

export const num = v => { if (typeof v === 'number') return isFinite(v) ? v : null; const s = String(v ?? '').trim(); if (!s) return null; if (/^[-–—−]$/.test(s)) return 0; const neg = /^[(].*[)]$/.test(s) || /^[-△▲−–]/.test(s), z = s.replace(/^[($₩¥€\s△▲−–-]+|[)\s원]+$/g, '').replace(/[,\s]/g, ''); return /^\d+(\.\d+)?$/.test(z) ? (neg ? -1 : 1) * +z : null; };

/* 단위와 통화. 모르면 null 로 두고 묻는다 (1원으로 넘겨짚지 않는다) */
export function unitOf(rows) {
  const h = rows.slice(0, 15).map(r => r.map(x => (typeof x === 'string' ? x : '')).join(' ')).join('\n'), i = h.search(/단위|in (thousands|millions|billions)|unit/i), z = i < 0 ? '' : h.slice(Math.max(h.lastIndexOf('\n', i) + 1, i - 12), i + 48).split('\n')[0], t = z || (h.match(/[(（[]\s*(?:금액\s*)?(?:십억|억|백만|천)?\s*(?:원|달러|엔)\s*[)）\]]|[(（[]\s*(?:십억|억|백만|천)\s*[)）\]]|[(（[,\s](?:KRW|₩)\s?(?:bn|mn|k|m|b|billions?|millions?|thousands?)\b/i) || [''])[0];
  const cur = /usd|us\$|미화|미국\s*달러|달러|\bdollars?\b|(^|[^a-z])\$/i.test(t) ? 'USD' : /jpy|엔(화)?\b|엔[,)\s]|yen/i.test(t) ? 'JPY' : /cny|rmb|위안/i.test(t) ? 'CNY' : /eur|유로|€/i.test(t) ? 'EUR' : /원|krw|₩/i.test(t) ? 'KRW' : null;
  const mul = /십억|billion|\bbn\b/i.test(t) ? 1e9 : /억/.test(t) ? 1e8 : /백만|million|\bmm?\b|\bmn\b/i.test(t) ? 1e6 : /천|thousand|\bk\b/i.test(t) ? 1e3 : cur ? 1 : null; return {mul, cur, text: t.trim()};
}

/* 이름 다듬기. 괄호 안이 부호나 주석이면 버리고, 뜻을 바꾸는 말이면 qual 로 남긴다 */
export function tidy(raw) {
  let s = String(raw).normalize('NFKC').trim().replace(/^[\sⅠ-ⅻ]*(?:[IVXivx]{1,5}|\d{1,2}|[가-하])\s*[.)]\s*|^\(\s*(?:[IVXivx]{1,5}|\d{1,2}|[가-하]|[-+])\s*\)\s*/, ''), qual = ''; s = s.replace(/^[IVX]{1,4}(?=[가-힣])/, '').replace(/[-–—,]?\s*(?:see\s*)?notes?\s*[a-z]?\d*[a-z]?$/i, '').replace(/[*†‡]+/g, '');
  s = s.replace(/[([]([^)\]]*)[)\]]/g, (_, x) => { const y = x.replace(/\s/g, '').toLowerCase(); if (!y || /^(주석?|주기|note|see)/.test(y) || /^[\d,.~\-a-z]{1,4}$/.test(y) || /^(-|\+|순?손실|순?이익|결손금?|결손|수익|비용|매출액|매출|loss|losses|income|deficit|profit|expense|benefit|연결|별도|개별|consolidated|단위.*|(?:십억|억|백만|천)?원|krw|순액|net|cogs|cor|sg&a)$/.test(y)) return ''; qual += y + ' '; return ''; });
  return {b: s.toLowerCase().replace(/[\s·ㆍ,.:;'"’`\-–—/_]/g, ''), qual: qual.trim()};
}
const PART = /지배|귀속|소수주주|attributable|availableto|applicableto|controlling|minority|특수관계|관계회사|계열사|affiliate|relatedpart|부문|segment|내부거래|예산|목표|계획|전망|budget|forecast|target|증감|차이|비중|[율률]$|%|yoy|qoq|전년|전기대비|주당|pershare|조정|adjusted|nongaap|pro-?forma|중단|discontinued|계속|continuing|누계액|충당금|allowance/;
const NOT = {
  rev: /원가|revenuefromsales|비용|제품매출|상품매출|용역|서비스|수출|내수|국내|해외|공사|분양|임대|로열티|수수료|기타|구독|콘텐츠|광고|취급|거래액|gmv|servic|product|subscri|licen[sc]|royalt|commission|export|domestic|rental|advertis|merchandise|support|game|fees?|other|cost|gross|deferred|^총매출|매출할인|채권/,
  cogs: /expense|operating|제품매출원가|상품매출원가|용역|서비스원가|기타|^costofservices?$|^costofproducts?$|제조원가|depreciation/, sga: /연구|급여|reit|기타|판매비$|관리비용$|및연구|other|research/, op: /외|비영업|본사|관리영업|other|non|사업부|전영업|before/, ni: /포괄|조정|세전|차감전|before|comprehensive|귀속/,
  cfo: /기타|other|자산.*변동|변동|조정/, capex: /처분|매각|미지급|건설중|disposal|proceeds/, ar: /장기|미수금|notes?receivable|어음|대손|기타유동|금융|리스|대출|계약자산|other|long/, cash: /제한|금융업|단기금융|restricted|short|예치금|장기/, eq: /corporation|company|부채|기타|liabilit|capitalstock|자본금|잉여금|other|신종/, assets: /기타|사용권|rou|무형|금융|계약|순자산|other|intangible|under|net/, liab: /기타|리스|계약|금융|other|lease/,
  inv: /평가|미착|원재료|제품$|other/, ppe: /처분|손상|취득|vessel|other|software/, ca: /기타|other/, cl: /기타|other/, gp: /률|margin%/};
const BARE = /^(당?분기|당?반기|당기|전기|총계|합계|소계|계|total|subtotal|기타|\d+)$/;
const STR = /^(투자활동으로분류된|당사|전사|회사|연결|별도|total|net|consolidated|group)|(합계|총계|총액|소계|전체|계|total|net|합)$/g;
/* 이름 → {칸, 점수}. 1에 가까울수록 이름만으로 확실하다 */
export function guess(raw) {
  const {b, qual} = tidy(raw); if (!b || BARE.test(b)) return null; let k = MAP.get(b), p = .97, z = b;
  for (let i = 0; !k && i < 3; i++) { const y = z.replace(STR, ''); if (y === z || !y) break; z = y; k = MAP.get(y); p = .9; }
  if (!k || PART.test(b)) return null; if (NOT[k]?.test(b) && !MAP.has(b)) return null; if (qual) return {k, p: .3, qual}; return {k, p};
}
/* 줄 이름이 손실만 말하나: '당기순손실', '순손실(이익)', 'net loss'. 이런 줄의 양수는 손실이다. '손익', '이익(손실)' 은 적힌 부호 그대로 */
export const lossOnly = raw => { const b = tidy(raw).b; return /손실|적자|loss/.test(b) && !/이익|손익|흑자|income|profit|earning/.test(b); };
const SIGNED = new Set(['gp', 'op', 'ni']);
/* 이 줄의 부호를 뒤집어야 하나: 1 그대로, -1 뒤집기, 0 모름(묻는다). 앱이 아는 앞 분기 값과 크기가 같은 칸이 있으면 그 부호가 먼저다.
   없으면 손실 줄에서 모두 양수면 손실로, 모두 음수(괄호)여도 손실로 읽고, 섞여 있으면 어느 뜻인지 알 수 없다 */
export function signOf(k, line, {past = null, mul = 0, col = -1, want = null, op = null} = {}) {
  if (!SIGNED.has(k) || !line) return 1; const z = past?.[k], V = line.v.filter(v => v != null && v !== 0), loss = lossOnly(line.name); if (!V.length) return 1;
  if (z && mul > 0 && Math.abs(z) >= .5) { const S = new Set(line.v.map((v, i) => [v, i]).filter(([v, i]) => v && i !== col && Math.abs(Math.abs(v) * mul / 1e8 / Math.abs(z) - 1) < .01).map(([v]) => (v * z > 0 ? 1 : -1))); if (S.size === 1) return [...S][0] === 1 ? 1 : loss ? -1 : 0; if (S.size > 1) return 0; }
  if (want) { const S = new Set(line.v.map((v, i) => (v && want[i] != null && Math.abs(Math.abs(v) - Math.abs(want[i])) <= Math.max(2.01, 2e-6 * Math.abs(v)) && want[i] ? (v * want[i] > 0 ? 1 : -1) : 0)).filter(Boolean)); if (S.size === 1) return [...S][0] === 1 ? 1 : loss ? -1 : 0; }
  if (!loss) return 1; const g = V.every(v => v > 0) ? -1 : V.every(v => v < 0) ? 1 : 0; if (!g || op == null || col < 0 || !line.v[col]) return g;
  return op < 0 ? g : 0;   // 영업이익은 흑자인데 순손실 줄이 있으면 정말 손실인지, 이익을 거꾸로 적은 것인지 알 수 없다
}
/* 작은 AI 의 답을 쓸 수 있는 이름인가 */
export const allow = (k, raw) => { const {b, qual} = tidy(raw); return !!b && !BARE.test(b) && !qual && !PART.test(b) && !NOT[k]?.test(b); };

/* 머리 이름을 [해, 분기, 누적인가, 예산인가] 로. 해: 두 자리, 이번(당기)이면 'now', 앞(전기, 전년)이면 'old' */
const GOAL = /예산|목표|계획|컨센서스|budget|plan|target|consensus/i;   // 추정(4Q26E)과 달리 스스로 고르지 않는 열
export function period(h) {
  const x = String(h).normalize('NFKC').replace(/[’‘`´]/g, "'").replace(/\s+/g, ' '), z = x.replace(/\s/g, ''); let m, y = null, q = null;
  const plan = /예산|목표|계획|전망|추정|컨센서스|budget|plan|forecast|target|estimate|\(E\)|\dQ?[EF](?![a-z])/i.test(x), est = plan && !GOAL.test(x), diff = /증감|차이|대비|달성|yoy|qoq|비율|구성비|비중|%/i.test(x);
  if ((m = /20(\d\d)/.exec(z)) || (m = /'(\d\d)/.exec(z)) || (m = /FY(\d\d)/i.exec(z)) || (m = /(?<!\d)(\d\d)(?:년|[.\/-][1-4]Q|[.\/][01]\d)/i.exec(z)) || (m = /[1-4]Q(\d\d)(?!\d)/i.exec(z)) || (m = /Q[1-4]'?(\d\d)(?!\d)/i.exec(z)) || (m = /\((\d\d)\)/.exec(z))) y = +m[1];
  if ((m = /([1-4])(?:\/4)?(?:분기|Q)/i.exec(z)) || (m = /Q([1-4])/i.exec(z))) q = +m[1]; else if (/(?<!\d)10월?[~\-–]12월?/.test(z)) q = 4; else if (/(?<!\d)0?7월?[~\-–]0?9월?/.test(z)) q = 3; else if (/(?:년|[.\/-])12(?:월|[.\/-]3[01]|$|말|\D)/.test(z) && !/[~–]|1월?-/.test(z)) q = 'end';
  /* '2026/09', '26.06(E)': 그 달에 끝나는 때. 한 해를 쌓은 열이 아니다 */ const mm = q == null && (m = /(?:20\d\d|'?(?<!\d)\d\d)[.\/-]0?([1-9]|1[01])(?:[.\/-](?:2[89]|3[01]))?(?:\([A-Za-z가-힣]+\)|[EFAP])?$/.exec(z)) ? +m[1] : null;
  const cum = /누적|누계|연간|YTD|당해|한해|1년|FY/i.test(z) || /(?<!\d)0?1월?[~\-–](12|0?[69])월?/.test(z) || (y != null && q == null && mm == null && !/\d월/.test(z)), mon = mm ?? (q == null && (m = /(?<!\d)(\d{1,2})월/.exec(z)) ? +m[1] : null);
  if (y == null) y = /전년|전기|전분기|전반기|작년|지난해|직전|previous|prior|last/i.test(z) ? 'old' : /당기|당분기|당반기|당해|당월|이번|금년|올해|금기|current|this/i.test(z) ? 'now' : null;
  return {y, q, cum, plan, est, diff, mon, sep: /별도|개별|separate|단독/i.test(z), con: /연결|consolidated/i.test(z)};
}
const ISPER = v => { const p = period(v); return typeof v === 'string' && v.trim().length < 24 && (p.q != null || p.y === 'now' || p.y === 'old' || (p.y != null && p.cum) || p.mon != null); };
/* 분기가 줄로 선 표(항목이 머리에 있음)면 눕힌다 */
export function turn(rows) {
  for (let i = 0; i < Math.min(rows.length, 15); i++) {
    const it = (rows[i] || []).map((v, j) => [j, typeof v === 'string' && guess(v)]).filter(x => x[1]); if (new Set(it.map(x => x[1].k)).size < 2) continue;
    const lab = [...Array(Math.min(...it.map(x => x[0])))].map((_, j) => j).find(j => rows.slice(i + 1).filter(r => ISPER(r[j])).length >= 1); if (lab == null) return rows; const body = rows.slice(i + 1).filter(r => ISPER(r[lab]) && it.some(([j]) => num(r[j]) != null));
    if (!body.length || rows.slice(i + 1).some(r => typeof r[lab] === 'string' && guess(r[lab]) && it.some(([j]) => num(r[j]) != null))) return rows; const W = Math.max(...[rows[i], ...body].map(r => r.length));
    return [...rows.slice(0, i), [rows[i][lab] || '', ...body.map(r => r[lab])], ...[...Array(W)].map((_, j) => j).filter(j => j !== lab && rows[i][j] != null && String(rows[i][j]).trim()).map(j => [String(rows[i][j]), ...body.map(r => r[j] ?? '')])];
  }
  return rows;
}
const UNITS = /[(\[（]?\s*단위[^)\]）]*[)\]）]?|\((?:in )?(?:thousands|millions|billions)[^)]*\)|^\(?\s*(?:십억|억|백만|천)?\s*원\s*\)?$/gi, SEC = /^\s*(?:[[<〈【■▶●○□]|\d+[.)]\s*(?=.*(?:부문|사업부|전사|전체)))|(?:사업부|부문)\s*$/, WHOLE = /전사|전체|합계|총계|회사 ?계|연결|total|group|consolidated/i;
/* 줄 이름 열, 숫자 열, 머리 이름. 머리가 두 줄이면 위의 합친 칸을 옆으로 펴서 붙인다 */
export function shape(rows0) {
  const rows = turn(rows0), W = Math.min(60, Math.max(0, ...rows.map(r => r.length))), text = v => typeof v === 'string' && v.trim() && num(v) == null, cnt = (j, f) => rows.reduce((s, r) => s + (f(r[j]) ? 1 : 0), 0); let lab = 0, best = -1; for (let j = 0; j < Math.min(W, 6); j++) { const n = cnt(j, text) + rows.filter(r => text(r[j]) && guess(r[j])).length * 2; if (n > best) { best = n; lab = j; } }
  let cols = []; for (let j = 0; j < W; j++) if (j !== lab && cnt(j, v => num(v) != null) >= 3) cols.push(j); if (!cols.length) for (let j = 0; j < W; j++) if (j !== lab && cnt(j, v => num(v) != null) >= 2) cols.push(j);
  const yr = r => { const v = cols.map(j => num(r[j])).filter(x => x != null); return v.length > 0 && v.every(x => Number.isInteger(x) && x > 1990 && x < 2100); }, first = rows.findIndex(r => !yr(r) && text(r[lab]) && cols.filter(j => num(r[j]) != null && String(r[j]).trim() !== '').length > 0), clean = v => String(v ?? '').replace(UNITS, '').trim();
  const top = []; for (let i = Math.max(0, first - 4); i < first; i++) { const r = Array.from({length: W}, (_, j) => clean(rows[i]?.[j])), own = cols.filter(j => r[j]); if (!own.length) continue; const under = j => { for (let z = i + 1; z < first; z++) if (clean(rows[z]?.[j])) return true; return false; }, next = cols.some(j => under(j) && !r[j]); if (next && own.length < cols.length && (own.length >= 2 || own[0] === Math.min(...cols) && /\d{2}|당|전|연결|별도/.test(r[own[0]]) && r[own[0]].length < 13)) { let last = ''; for (let j = Math.min(...cols); j < W; j++) { if (r[j]) last = r[j]; else if (j !== lab && under(j)) r[j] = last; } } if (own.length === 1 && cols.length > 1 && r[own[0]].length > 12) continue; top.push(r); }
  const head = j => [...new Set(top.map(r => r[j]).filter(Boolean))].join(' ').slice(0, 40), heads = cols.map(head), junk = (j, h) => { if (/증감|비율|구성|비중|%|차이|주석|note|비고|change|yoy|qoq|계정 ?코드|순번/i.test(h)) return true; const v = rows.slice(first).map(r => num(r[j])).filter(x => x != null); return v.length > 2 && v.every(x => Number.isInteger(x) && Math.abs(x) < 100) && cols.length > 1; }, keep = cols.map((j, i) => !junk(j, heads[i])); if (keep.some(Boolean)) { cols = cols.filter((_, i) => keep[i]); }
  const H = cols.map(head), lines = []; let sec = ''; rows.forEach((r, i) => { if (i < first && !SEC.test(String(r[lab] ?? ''))) return; const t = text(r[lab]) && String(r[lab]).trim(); if (!t) return; if (cols.some(j => num(r[j]) != null)) { if (i >= first) lines.push({i, name: t.replace(/\s+/g, ' ').slice(0, 80), v: cols.map(j => num(r[j])), sec}); } else if (SEC.test(t) && !guess(t)) sec = t; });
  /* 사업부 표와 전사 표가 한 시트에 있으면 전사만 본다 */
  const S = [...new Set(lines.map(l => l.sec))].filter(Boolean), whole = S.filter(x => WHOLE.test(x) && !/제외/.test(x)), L = whole.length === 1 && S.length > 1 && lines.filter(l => l.sec === whole[0] && guess(l.name)).length >= 2 ? lines.filter(l => l.sec === whole[0] || !l.sec) : lines;
  return {lab, cols, heads: cols.map((j, i) => H[i] || `${String.fromCharCode(65 + j % 26)}열`), lines: L, top: rows.slice(0, Math.max(first, 0)).flat().filter(v => typeof v === 'string').join(' ').slice(0, 400)};
}

/* 연결인가 별도인가: 시트 이름이 먼저, 다음은 표 위의 제목 */
export const basisOf = (name, top) => { const f = s => { const a = /별도|개별|separate|stand-?alone|단독/i.test(s), b = /연결|consolidated|conso\b/i.test(s); return a && !b ? '별도' : b && !a ? '연결' : ''; }; return f(name) || f(top || ''); };
/* 이번 기간의 열. 해와 분기로 하나만 가려질 때만 스스로 고른다. {i: 열, cum: 1년 누적인가}. 못 가리면 i = -1 */
export function colOf(S, {year = 26, quarter = 4, fs = ''} = {}) {
  fs = fsOf(fs);
  const no = {i: -1, cum: false}, X = S.heads.map((h, i) => ({i, h, ...period(h)})), old = new RegExp(`([1-4])\\s*분기|([1-4])Q`, 'i').exec((S.top || '').replace(/\d{2,4}\s*년/g, '')), tq = old ? +(old[1] || old[2]) : null, say = X.some(x => x.y != null);
  let A = X.filter(x => !x.plan && !x.diff && x.y !== 'old' && (x.y == null || x.y === 'now' || x.y === year)); if (A.some(x => x.con) && A.some(x => x.sep)) A = A.filter(x => (fs === '별도' ? x.sep : x.con)); if (say && A.some(x => x.y === year || x.y === 'now')) { if (A.some(x => x.y == null && x.q === quarter && !x.cum) && !A.some(x => x.y != null && x.q === quarter && !x.cum)) return no; A = A.filter(x => x.y != null); }
  /* 아직 발표하지 않은 분기는 모델에 추정(4Q26E, 2026년 4분기 추정)으로만 적힌다. 그 분기의 실적 열이 하나도 없고, 해와 분기가 맞는 추정 열이 하나뿐일 때만 고르고 est 로 알린다. 예산, 목표, 계획, 컨센서스는 고르지 않는다 */
  const at4 = x => x.q === quarter || quarter === 4 && x.q === 'end', real = X.some(x => !x.plan && !x.diff && at4(x) && (x.y === year || x.y === 'now' || x.y == null)), F = real ? [] : X.filter(x => x.est && !x.diff && !x.cum && x.y === year && at4(x)), F1 = F.some(x => x.con) && F.some(x => x.sep) ? F.filter(x => (fs === '별도' ? x.sep : x.con)) : F;
  if (F1.length === 1) return {i: F1[0].i, cum: false, est: true};
  if (S.heads.length === 1) { const x = X[0]; if (x.plan || (typeof x.y === 'number' && x.y !== year) || (typeof x.q === 'number' && x.q !== quarter) || (x.q == null && tq && tq !== quarter)) return no; return {i: 0, cum: x.cum}; }
  const one = f => { const a = A.filter(f); return a.length === 1 ? a[0] : null; }, a = one(x => x.q === quarter && !x.cum) || (A.some(x => x.q === quarter && !x.cum) ? null : one(x => x.q === 'end') || (tq && tq !== quarter ? null : one(x => x.y === 'now' && x.q == null && !x.cum && x.mon == null)) || one(x => x.cum && x.y != null && (x.q == null || x.q === quarter) && x.mon == null)); if (a) return {i: a.i, cum: a.cum && a.q !== 'end' || (a.cum && a.q === quarter)};
  if (!X.some(x => x.y != null || x.q != null)) { const n = S.heads.map(x => +(x.replace(/\s/g, '').match(/제?(\d{1,3})\(?[당전]?\)?기/) || [])[1] || 0), mx = Math.max(...n); if (mx > 0 && n.every(Boolean) && n.filter(x => x === mx).length === 1) return {i: n.indexOf(mx), cum: false}; const r = A.filter(x => /실적|actual/i.test(x.h) && x.mon == null); if (r.length === 1 && X.length > 1 && !(tq && tq !== quarter)) return {i: r[0].i, cum: false}; }
  return no;
}
/* 단위가 안 적힌 표: 앞 분기 숫자와 크기를 견줘 하나만 맞을 때 고른다. 두 항목 넘게 맞아야 한다 */
export function scaleOf(P, i, past) {
  const fit = m => { let ok = 0, no = 0; for (const k of ['rev', 'op', 'assets', 'liab', 'eq', 'inv', 'ar', 'cash', 'cogs', 'sga']) { const v = P[k]?.v[i], z = past?.[k]; if (v == null || !z || P[k].st === 'ask') continue; const r = Math.abs(v) * m / 1e8 / Math.abs(z); if (r > .2 && r < 5) ok++; else no++; } return ok >= 2 && ok > no * 2; }, a = [1, 1e3, 1e6, 1e8, 1e9].filter(fit); return a.length === 1 ? a[0] : 0;
}

/* 유동과 비유동, 위 합계와 아래 설명에 같은 이름이 두 번 나오는 칸: 재무제표는 앞줄이 우리가 찾는 것이다 */
const FIRST = new Set(['ar', 'cash', 'cfo', 'ni', 'inv', 'ppe', 'capex']);
const EQ = [['rev', [['cogs', 1], ['gp', 1]], 3, 2.5], ['gp', [['sga', 1], ['op', 1]], 3, .4], ['assets', [['liab', 1], ['eq', 1]], 3, 2.5], ['assets', [['ca', 1], ['nca', 1]], 2, 1], ['liab', [['cl', 1], ['ncl', 1]], 2, 1], ['le', [['assets', 1]], 2, 2], ['rev', [['opex', 1], ['op', 1]], 2.5, .4]], ABS = new Set(['cogs', 'sga', 'capex', 'opex']);
const fits = (T, L, n) => { let ok = 0, all = 0; for (let c = 0; c < n; c++) { const t = T[c], z = L.map(v => v[c]); if (t == null || z.includes(null)) continue; if (t === 0 && z.every(x => x === 0)) continue; all++; const s = z.reduce((a, b) => a + b, 0); if (Math.abs(t - s) <= Math.max(1.01 * (L.length), 2e-6 * Math.abs(t))) ok++; } return all ? (ok === all ? all : 0) : -1; };
/* 표 하나를 푼다. ai = Map(이름 → {slot, p}) */
export function solve(S, ai) {
  const n = S.cols.length, val = (k, l) => (ABS.has(k) ? l.v.map(x => (x == null ? null : Math.abs(x))) : l.v), C = {}; S.lines.forEach((l, o) => { const g = guess(l.name); if (g && SIGNED.has(g.k) && lossOnly(l.name)) { const m = {...l, v: l.v.map(x => (x ? -x : x)), of: l}, pos = !l.v.some(x => x < 0); (C[g.k] ??= []).push({l, p: g.p * (pos ? .8 : 1), qual: g.qual, o, how: 'dict'}, {l: m, p: g.p * (pos ? 1 : .8), qual: g.qual, o, how: 'dict'}); } else if (g) (C[g.k] ??= []).push({l, p: g.p, qual: g.qual, o, how: 'dict'}); else { const a = ai?.get(l.name); if (a?.slot && a.p >= .5 && allow(a.slot, l.name)) (C[a.slot] ??= []).push({l, p: a.p * .85, o, how: 'ai'}); } });
  for (const k in C) { C[k] = C[k].filter(x => x.l.v.some(v => v != null)).sort((a, b) => b.p - a.p || a.o - b.o).slice(0, 5); if (!C[k].length) delete C[k]; }
  const G = [['rev', 'cogs', 'gp', 'sga', 'op', 'opex'], ['assets', 'liab', 'eq', 'ca', 'nca', 'cl', 'ncl', 'le']], pick = {}, sure = {};
  for (const g of G) { const K = g.filter(k => C[k]), E = EQ.filter(([t, a]) => K.includes(t) && a.every(([x]) => K.includes(x))); let best = null;
    const lists = K.map(k => { const many = C[k].length > 1; return [...C[k].slice(0, many ? (K.length > 6 ? 3 : 4) : 1), ...(C[k][0].p < .5 ? [null] : [])]; }), rec = (i, cur, s) => { if (i === K.length) { let e = 0; const good = []; for (const [t, a, w, l] of E) { if (!cur[t] || a.some(([x]) => !cur[x])) continue; const f = fits(val(t, cur[t].l), a.map(([x]) => val(x, cur[x].l)), n); if (f > 0) { e += w + .3 * Math.min(f, 4); good.push(t, ...a.map(x => x[0])); } else if (f === 0) e -= l; } if (!best || s + e > best.s + 1e-9) best = {s: s + e, cur: {...cur}, good}; return; }
      for (const x of lists[i]) { if (x && Object.values(cur).some(y => y?.l === x.l)) continue; cur[K[i]] = x; rec(i + 1, cur, s + (x ? Math.log(x.p) - x.o * 1e-6 : Math.log(.2))); } cur[K[i]] = null; }; rec(0, {}, 0);
    for (const k of K) if (best.cur[k]) pick[k] = best.cur[k]; best.good.forEach(k => { sure[k] = 1; }); }
  for (const k of ['ni', 'cfo', 'capex', 'cash', 'ar', 'inv', 'ppe']) if (C[k]) pick[k] = C[k][0];
  /* 하나만 비었으면 셈이 맞는 줄을 찾는다: 두 기간 넘게 맞거나, 한 기간이면 다섯 자리 넘는 수로 */
  const used = new Set(Object.values(pick).map(x => x.l.of || x.l));
  for (let turn = 0; turn < 2; turn++) for (const [t, a] of EQ.slice(0, 3)) { const L = [t, ...a.map(x => x[0])], miss = L.filter(k => !pick[k] || pick[k].p < .5 && !sure[k]); if (miss.length !== 1 || L.some(k => !miss.includes(k) && pick[k].p < .5)) continue; const k = miss[0], V = x => val(x, pick[x].l), want = Array.from({length: n}, (_, c) => { if (k === t) { const z = a.map(([x]) => V(x)[c]); return z.includes(null) ? null : z[0] + z[1]; } const T = V(t)[c], z = V(a.find(([x]) => x !== k)[0])[c]; return T == null || z == null ? null : T - z; });
    const hit = S.lines.filter(l => !used.has(l) && !/차감전|세전|before|누계/.test(tidy(l.name).b) && !(guess(l.name) && guess(l.name).k !== k)).filter(l => { const v = val(k, l); let m = 0, big = false; for (let c = 0; c < n; c++) { if (want[c] == null || v[c] == null) continue; if (Math.abs(want[c] - v[c]) > Math.max(2.01, 2e-6 * Math.abs(want[c])) || want[c] === 0) return false; m++; big ||= Math.abs(want[c]) >= 1e4; } return m >= 2 || m === 1 && big; });
    if (hit.length && hit.every(l => l.v.every((x, c) => x === hit[0].v[c]))) { pick[k] = {l: hit[0], p: .9, how: 'sum'}; used.add(hit[0]); L.forEach(x => { sure[x] = 1; }); } }
  const out = {}; for (const k in SLOT) { const x = pick[k]; if (!x) continue; const rival = (C[k] || []).filter(y => y !== x && y.l.i !== x.l.i && y.p > x.p - .1 && y.l.v.some((v, c) => v != null && x.l.v[c] != null && v !== x.l.v[c])); const st = sure[k] ? 'sum' : x.p < .5 ? 'ask' : rival.length && !FIRST.has(k) ? 'ask' : x.how === 'ai' ? (x.p >= .68 ? 'ai' : 'ask') : 'name'; out[k] = {i: x.l.i, name: x.l.name, v: val(k, x.l), st, by: x.how, qual: x.qual || '', alt: rival.map(y => y.l.i), flip: !!x.l.of}; }
  return out;
}
/* 책 한 권: 시트마다 풀고, 항목마다 가장 믿을 만한 시트의 줄을 쓴다. 셈이 맞은 줄 > 이름이 확실한 줄 > 물어볼 줄.
   fs: 이 회사가 공시하는 기준(연결, 별도). 다른 기준의 시트는 고르지 않고, 그것뿐이면 apart 로 알려 묻는다. past: 견줄 앞 분기 숫자 */
const RANK = {sum: 3, name: 2, ask: 1};
/* '개별'은 자회사가 없어 연결을 안 만드는 회사의 별도 재무제표다. 파일의 '별도', '개별'과 같은 기준이다 */
export const fsOf = fs => (fs === '개별' ? '별도' : fs || '');
export function readBook(sheets, {fs = '', past = null, year = 26, quarter = 4} = {}) {
  fs = fsOf(fs);
  const L = sheets.map(s => { const S = shape(s.rows), P = S.lines.length > 1 && S.cols.length ? solve(S) : {}, u = unitOf(s.rows), c = S.cols.length ? colOf(S, {year, quarter, fs}) : {i: -1, cum: false}, mul = u.cur && u.cur !== 'KRW' ? 'fx' : u.mul || (c.i >= 0 && scaleOf(P, c.i, past)) || 0; /* 손실 줄의 부호: 매출과 원가, 판관비로 셈이 맞았으면 그 부호, 아니면 앞 분기 값과 견줘 정한다 */
    const want = ['rev', 'cogs', 'sga'].every(k => P[k] && P[k].st !== 'ask') ? P.rev.v.map((v, i) => (v == null || P.cogs.v[i] == null || P.sga.v[i] == null ? null : v - P.cogs.v[i] - P.sga.v[i])) : null;
    for (const k of SIGNED) { const x = P[k]; if (!x) continue; const l = S.lines.find(z => z.i === x.i), g = signOf(k, l, {past, mul: typeof mul === 'number' ? mul : 0, col: c.i, want: k === 'op' ? want : null, op: k === 'ni' && P.op && P.op.st !== 'ask' && P.op.sg !== 0 && c.i >= 0 ? P.op.v[c.i] : null}); x.sg = x.st === 'sum' ? (g === 0 && !lossOnly(l.name) ? 0 : x.flip ? -1 : 1) : g; x.v = x.sg < 0 ? l.v.map(v => (v == null ? null : -v)) : l.v; }
    return {name: s.name, S, u, kind: kindOf(s.name, S), P, basis: basisOf(s.name, S.top), col: c.i, cum: c.cum, est: !!c.est, mul, guessed: !u.mul && mul > 0}; }).filter(x => Object.keys(x.P).length), pick = {};
  const other = fs === '연결' ? '별도' : fs === '별도' ? '연결' : '', good = L.filter(x => !other || x.basis !== other), use = good.length ? good : L, apart = !good.length && !!other && L.length > 0;
  for (const k in SLOT) { const c = use.map(x => [L.indexOf(x), x.P[k], x.kind.includes(SHEET(k)), fs && x.basis === fs ? 1 : 0]).filter(x => x[1]).sort((a, b) => b[3] * 4 + (RANK[b[1].st] || 0) + b[2] * 2 - (RANK[a[1].st] || 0) - a[2] * 2 - a[3] * 4 || a[0] - b[0]); if (c.length) { const [i, p] = c[0], clash = c.slice(1).some(([, q, z]) => z === c[0][2] && q.st === p.st && p.st !== 'ask' && L[c[0][0]].S.heads.join() !== '' && q.name !== p.name); pick[k] = {s: i, i: p.i, st: clash ? 'ask' : p.st, alt: p.alt, sg: p.sg ?? 1}; } }
  /* 같은 항목이 두 시트에 다른 값으로 있는데 어느 쪽이 연결인지 적히지 않았으면 고르지 않고 묻는다 */
  const twins = [], val = (x, k) => { const z = x.P[k]; return z && x.col >= 0 && x.mul > 0 ? z.v[x.col] * x.mul : null; }; for (let a = 0; a < use.length; a++) for (let b = a + 1; b < use.length; b++) { const A = use[a], B = use[b]; if (A.basis && B.basis && A.basis !== B.basis || (fs && (A.basis === fs) !== (B.basis === fs))) continue; const K = ['rev', 'op', 'ni', 'assets', 'liab', 'eq'].filter(k => A.P[k] && B.P[k]), D = K.filter(k => { const x = val(A, k), y = val(B, k); return x == null || y == null || Math.abs(x - y) > Math.max(1e6, Math.abs(x) * .001); }); if (K.length >= 2 && D.length >= 2) twins.push([L.indexOf(A), L.indexOf(B)]); }
  return {L, pick, used: [...new Set(Object.values(pick).map(p => p.s))], apart, twins, fs};
}
/* 넣기 전 마지막 확인: 앞 분기와 견줘 크기가 너무 다르면 말해 준다 */
export function tooFar(vals, past, cum) { const out = []; for (const [k, n] of [['rev', '매출'], ['liab', '부채총계'], ['eq', '자본총계'], ['inv', '재고자산']]) { const v = vals[k], p = past?.[k]; if (v == null || !(p > 20)) continue; const r = v / p, hi = cum && k === 'rev' ? 9 : 2.5, lo = cum && k === 'rev' ? 1.6 : .4; if (r > hi || r < lo) out.push([n, r]); } return out; }
/* 원가 줄이 없으면 매출에서 매출총이익을 뺀 값. 둘 다 있고 0보다 크지 않은 원가는 나오지 않을 때만 */
export const cogsBy = (rev, gp) => (rev == null || gp == null || !(rev > 0) || gp > rev ? null : rev - gp);
/* 파일에 같이 적힌 지난 분기 값이 앱의 값과 다른 칸: [항목, 분기, 파일, 앱]. 석 달 열만 본다(누적, 예산, 다른 기준의 열은 뺀다). 누적 값을 분기 이름만으로 적은 열은 1~9월 합(n9)과 같으면 뺀다.
   1%와 1.5억 원 가운데 큰 쪽보다 많이 다를 때만 말한다 (반올림한 표). 돌려주는 배열의 same 은 같다고 본 칸 수 */
export function pastDiff(X, D, {fs = '', skip = '2026Q4'} = {}) {
  fs = fsOf(fs);
  const out = [], ABSK = ['cogs', 'sga', 'capex'], hit = {n: 0, q: new Set()};
  for (const [k, p] of Object.entries(X.pick)) { if (!p || p.st === 'ask' || !SLOT[k]) continue; const T = X.L[p.s], m = X.mul?.[p.s] ?? T.mul, l = T.S.lines.find(z => z.i === p.i); if (!(m > 0) || !l) continue;
    T.S.heads.forEach((h, c) => { const z = period(h); if (typeof z.y !== 'number' || z.plan || z.diff || z.cum || z.mon != null || !(z.q >= 1 && z.q <= 4) && z.q !== 'end' || z.q === 'end' && SHEET(k) !== 'BS' || z.sep && fs !== '별도' || z.con && fs === '별도') return; const q = `20${String(z.y).padStart(2, '0')}Q${z.q === 'end' ? 4 : z.q}`, a = D[q]?.[k], v0 = l.v[c]; if (q === skip || a == null || v0 == null) return;
      const v = (ABSK.includes(k) ? Math.abs(v0) : v0 * (p.sg || 1)) * m / 1e8, b = ABSK.includes(k) ? Math.abs(a) : a; if (Math.abs(v - b) <= Math.max(1.5, Math.abs(b) * .01)) { hit.n++; hit.q.add(q); return; } const n9 = q === '2026Q3' ? D.n9?.[k]?.[0] : null; if (n9 != null && Math.abs(v - n9) <= Math.max(1.5, Math.abs(n9) * .01)) return; out.push([k, q, v, b]); }); }
  out.sort((x, y) => (x[1] < y[1] ? 1 : x[1] > y[1] ? -1 : 0)); out.same = {n: hit.n, q: hit.q.size}; return out;   // same: 앱과 같은 칸 수와 분기 수
}
/* 이름만으로도, 셈으로도 못 고른 줄이 남았나: 남았을 때만 AI 를 부른다 */
export const need = (S, P) => { const miss = Object.keys(SLOT).filter(k => !P[k] || P[k].st === 'ask'); if (!miss.length) return []; return S.lines.filter(l => !guess(l.name) && !Object.values(P).some(x => x.i === l.i)).slice(0, 400); };
export const kindOf = (name, S) => { if (/손익|포괄|income|p\s*&\s*l|^is$/i.test(name)) return ['IS']; if (/재무상태|대차|balance|^bs$/i.test(name)) return ['BS']; if (/현금|cash/i.test(name)) return ['CF']; const c = {IS: 0, BS: 0, CF: 0}; S.lines.forEach(l => { const g = guess(l.name); if (g && SLOT[g.k]) c[SHEET(g.k)]++; }); const o = Object.keys(c).filter(k => c[k] > 0); return o.length ? o : ['IS', 'BS']; };
