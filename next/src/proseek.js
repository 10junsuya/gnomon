// 회사 찾기: 숫자의 흐름, 공시로 난 사건, 사업보고서에 적힌 말을 한 질문에 섞는다. 점수도 추천도 없고, 걸린 까닭만 남긴다.
import {wasOf} from './prowas.js';
import {BIZ} from './prohold.js';
const LQ = '2026Q3';
/* 회사가 지난해 값을 다시 적었으면 여러 해를 잇는 조건은 두 기준이 섞이므로 세지 않는다 */
/* 금융지주로 공시하는 곳 */
const FH = /금융지주|^신한지주$|^KB금융$/;
/* 표에 쓰는 업종: 공시 업종이 실제 사업과 다르면 실제 업종을 앞에 */
export const indOf = (P, c) => { const l = P.co[c][2], b = BIZ[c]?.i; return !b || b.includes(l) ? l : `${b.join(', ')}${l === '지주·투자' || BIZ[c].h ? ' (지주회사)' : ''}`; };
const mixed = (P, code) => !!wasOf(P, code)?.say;
export const EVT = {cb: '전환사채 발행', bw: '신주인수권부사채 발행', eb: '교환사채 발행', paid: '유상증자', both: '유무상증자', free: '무상증자', buy: '자사주 취득', burn: '주식 소각', sell: '자사주 처분', red: '감자', refix: '전환가액 조정', div: '배당 결정', merge: '합병', split: '분할이나 주식 교환', acq: '다른 회사 지분이나 영업 취득', disp: '다른 회사 지분이나 영업 처분', own: '최대주주 변경', ceo: '대표이사 변경', fac: '시설투자나 부동산 취득', con: '공급계약 체결', end: '공급계약 해지', stop: '영업정지나 생산중단', loan: '단기차입금 증가', guar: '다른 회사 빚보증', law: '소송', fraud: '횡령이나 배임 (혐의 포함)', late: '불성실공시법인 지정', mgmt: '관리종목이나 상장폐지 안내', halt: '주권 매매거래정지', reorg: '회생이나 부도'};
export const EVG = [['자금 조달', ['cb', 'bw', 'eb', 'paid', 'both', 'loan']], ['자본 변동', ['free', 'buy', 'burn', 'sell', 'red', 'refix', 'div']], ['지배구조·M&A', ['merge', 'split', 'acq', 'disp', 'own', 'ceo']], ['사업', ['con', 'end', 'fac', 'stop', 'guar']], ['다툼과 시장 조치', ['law', 'fraud', 'late', 'mgmt', 'halt', 'reorg']]];
export const MET = [['rev', '매출', 'won'], ['op', '영업이익', 'won'], ['opm', '영업이익률', '%'], ['gpm', '매출총이익률', '%'], ['ni', '순이익', 'won'], ['cfo', '영업현금흐름', 'won'], ['fcf', '잉여현금흐름 (FCF)', 'won'], ['capex', 'CAPEX', 'won'], ['cash', '현금성자산', 'end'], ['invd', '재고일수 (DIO)', '일'], ['ard', '매출채권일수 (DSO)', '일'], ['debt', '부채비율', '%'], ['roe', 'ROE', '%'], ['rate', '공장 가동률', 'f%'], ['cust', '가장 큰 고객 비중', 'f%'], ['ord', '공시한 계약 금액 ÷ 매출 (수주잔고 아님)', 'f%']];
export const MT = Object.fromEntries(MET.map(m => [m[0], {t: m[1], u: m[2]}])), fact = k => MT[k]?.u === 'f%', money = k => ['won', 'end'].includes(MT[k]?.u);
/* 새 조건: top 상위 몇 곳, vs 두 항목 견주기, rge와 rle 몇 분기 연속 이상과 이하, yu와 yd 해마다 늘고 줆, nar 적자가 줄어듦, no 아님 */
export const OPS = k => (fact(k) ? [['ge', '이상'], ['le', '이하']] : [['up', '연속 늘었다'], ['dn', '연속 줄었다'], ['yu', '해마다 늘었다'], ['yd', '해마다 줄었다'], ['rge', '연속 이상'], ['rle', '연속 이하'], ['yup', '1년 전보다 늘었다'], ['ydn', '1년 전보다 줄었다'], ['ge', '이상'], ['le', '이하'], ['hi', '2021년 이후 가장 높다'], ['lo', '2021년 이후 가장 낮다'], ...(['op', 'ni', 'cfo'].includes(k) ? [['tb', '1년 전 적자에서 흑자로'], ['tl', '1년 전 흑자에서 적자로'], ['nar', '1년 전보다 적자가 줄었다']] : [])]);
export const unitOf = c => (c.op === 'up' || c.op === 'dn' ? '개 분기' : c.op === 'yu' || c.op === 'yd' ? '년' : ['yup', 'ydn'].includes(c.op) ? (money(c.k) ? '%' : MT[c.k].u === '일' ? '일' : '%p') : ['ge', 'le', 'rge', 'rle'].includes(c.op) ? (money(c.k) ? '억 원' : MT[c.k].u.replace('f', '')) : '');
export const START = (k, op) => ({t: 'm', k, op, ...(op === 'rge' || op === 'rle' ? {n: 4} : {}), v: op === 'up' || op === 'dn' || op === 'yu' || op === 'yd' ? 3 : op === 'yup' || op === 'ydn' ? (money(k) ? 30 : MT[k].u === '일' ? 20 : 5) : ['ge', 'le', 'rge', 'rle'].includes(op) ? ({rev: 1000, cash: 1000, opm: 10, gpm: 30, debt: 200, invd: 100, ard: 100, roe: 10, rate: 90, cust: 30, ord: 100}[k] ?? 0) : null});

const won = v => { const a = Math.abs(v), s = v < 0 ? '−' : ''; return a >= 1e4 ? `${s}${(a / 1e4).toFixed(1)}조` : `${s}${a >= 10 ? Math.round(a).toLocaleString('ko-KR') : a.toFixed(1)}억`; };
export const show = (k, v) => (v == null ? '–' : money(k) ? won(v) : MT[k].u === '일' ? `${Math.round(v)}일` : `${v < 0 ? '−' : ''}${Math.abs(v).toFixed(1)}%`);
const jo = d => `${d.slice(2, 4)}.${d.slice(4, 6)}.${d.slice(6)}`;

/* 회사마다 분기 표를 한 번만 셈해 둔다 */
const memo = new Map(); export const tab = (P, c, table) => { if (!memo.has(c)) memo.set(c, table(P, c)); return memo.get(c); };
const seq = (P, c, k, T) => { const D = tab(P, c, T); return P.Q.slice(0, P.Q.indexOf(LQ) + 1).map(q => D[q]?.[k] ?? null); };
const odd = (k, v) => (k === 'invd' || k === 'ard') && v > 730;   // 원가나 매출이 아주 작아 튀는 값

/* 조건 하나를 회사 하나에: null = 자료가 없어 못 셈, false = 아님, 아니면 까닭 */
function test0(c, code, {P, F, W, table}) {
  if (c.t === 'i') { /* 공시 업종이 지주이거나 실제 사업과 다르면 실제 업종으로도 본다 */ const l = P.co[code][2], b = BIZ[code]?.i.find(x => c.k.includes(x)); return c.k.includes(l) ? {s: l} : b ? {s: b} : c.k.includes('지주·투자') && (BIZ[code]?.h || /홀딩스|지주$/.test(P.co[code][0])) ? {s: '지주회사'} : c.k.includes('금융지주') && FH.test(P.co[code][0]) ? {s: '금융지주'} : false; }
  if (c.t === 'k') return P.co[code][1] === c.k ? {s: c.k} : false;
  if (c.t === 'e') { /* 자회사가 한 일은 그 회사가 한 일로 세지 않는다. 넣고 싶으면 조건 줄에서 고른다 */ const from = back(F.asof, c.m), a = c.k.flatMap(k => (F.ev[code]?.[k] || []).filter(e => e[0] >= from && (c.sub || !e[2])).map(e => [e[0], e[1], e[2], k])).sort((x, y) => (x[0] < y[0] ? 1 : -1)); return c.no ? (a.length ? false : {s: '없음'}) : a.length ? {s: `${jo(a[0][0])}${a.length > 1 ? `, ${a.length}건` : ''}`, x: a, o: +a[0][0]} : false; }
  if (c.t === 'w') { const i = W.w.findIndex(w => w[0] === c.k), h = W.x[i]?.[code]; return h && h[0] >= (c.any ? 1 : 3) ? {s: h[2], q: 1, o: h[1]} : false; }
  if (fact(c.k)) { const f = F.f[code]; let v = f?.[c.k]?.[0], n = f?.[c.k]?.[2] ?? f?.[c.k]?.[1]; if (c.k === 'ord') { const r = seq(P, code, 'rev', table).slice(-4); if (v == null || r.some(z => z == null)) return null; v = v / r.reduce((a, b) => a + b, 0) * 100; n = `${f.ord[1]}건`; if (!isFinite(v)) return null; } if (v == null) return null; return (c.op === 'ge' ? v >= c.v : v <= c.v) ? {s: `${v.toFixed(1)}%`, n, o: v} : false; }
  const a = seq(P, code, c.k, table), L = a.length, v = a[L - 1], y = a[L - 5]; if (v == null || odd(c.k, v)) return null;
  const S = z => show(c.k, z);
  if (mixed(P, code) && (['up', 'dn'].includes(c.op) && c.v > 3 || ['hi', 'lo'].includes(c.op))) return null;
  if (c.op === 'up' || c.op === 'dn') { const z = a.slice(L - 1 - c.v); if (z.length < c.v + 1 || z.some(x => x == null)) return null; return z.every((x, i) => !i || (c.op === 'up' ? x > z[i - 1] : x < z[i - 1])) ? {s: z.map((x, i, w) => (MT[c.k].u === '일' ? (w.some((q, j) => j && Math.round(q) === Math.round(w[j - 1])) ? x.toFixed(1) : `${Math.round(x)}`) : S(x))).join(' → ') + (MT[c.k].u === '일' ? '일' : ''), o: money(c.k) && z[0] > 0 ? z.at(-1) / z[0] : z.at(-1) - z[0], k: c.k} : false; }
  if (c.op === 'yup' || c.op === 'ydn') { if (y == null || (money(c.k) && y <= 0)) return null; const g = money(c.k) ? (v / y - 1) * 100 : v - y; return (c.op === 'yup' ? g >= c.v : g <= -c.v) ? {s: `${S(y)} → ${S(v)}`, o: g, k: c.k} : false; }
  if (c.op === 'hi' || c.op === 'lo') { const z = a.filter(x => x != null); if (z.length < 12) return null; const m = c.op === 'hi' ? Math.max(...z) : Math.min(...z); return v === m && z.filter(x => x === m).length === 1 ? {s: S(v), o: v, k: c.k} : false; }
  if (c.op === 'tb' || c.op === 'tl') { if (y == null) return null; return (c.op === 'tb' ? y < 0 && v > 0 : y > 0 && v < 0) ? {s: `${S(y)} → ${S(v)}`, o: v, k: c.k} : false; }
  let x = v; if (MT[c.k].u === 'won' && !c.q) { const z = a.slice(-4); if (z.some(q => q == null)) return null; x = z.reduce((p, q) => p + q, 0); } return (c.op === 'ge' ? x >= c.v : x <= c.v) ? {s: S(x), o: x, k: c.k} : false;
}
/* 새 조건까지 셈하기: 연속으로 넘김, 해마다 늘고 줆, 두 항목 견주기, 아닌, 상위 몇 곳 */
const seqX = (X, c, k) => { const D = tab(X.P, c, X.table); return X.P.Q.slice(0, X.P.Q.indexOf(LQ) + 1).map(q => D[q]?.[k] ?? null); };
const sum4 = (a, e = a.length) => { const z = a.slice(e - 4, e); return z.length === 4 && z.every(v => v != null) ? z.reduce((p, q) => p + q, 0) : null; };
const level = (X, c, k) => { if (fact(k)) { const r = test0({t: 'm', k, op: 'ge', v: -1e9}, c, X); return r ? r.o : null; } const a = seqX(X, c, k), v = MT[k].u === 'won' ? sum4(a) : a.at(-1); return (k === 'invd' || k === 'ard') && v > 730 ? null : v; };
export function test(c, code, X) {
  if (c.no && c.t !== 'e') { const r = test0({...c, no: undefined}, code, X); return r === null ? null : r ? false : {s: '아님'}; }
  if (c.t === 'vs') { const a = level(X, code, c.k), b = level(X, code, c.b); return a == null || b == null ? null : a > b ? {s: `${show(c.k, a)} > ${show(c.b, b)}`, o: a - b, k: c.k} : false; }
  if (c.op === 'rge' || c.op === 'rle') { const z = seqX(X, code, c.k).slice(-c.n); if (z.length < c.n || z.some(v => v == null)) return null; return z.every(v => (c.op === 'rge' ? (c.v === 0 ? v > 0 : v >= c.v) : c.v === 0 ? v < 0 : v <= c.v)) ? {s: z.map(v => show(c.k, v)).join(', '), o: z.at(-1), k: c.k} : false; }
  if (c.op === 'yu' || c.op === 'yd') { if (mixed(X.P, code)) return null; const a = seqX(X, code, c.k), y = []; for (let i = c.v; i >= 0; i--) y.push(MT[c.k].u === 'won' ? sum4(a, a.length - i * 4) : a[a.length - 1 - i * 4] ?? null); if (y.some(v => v == null)) return null; return y.every((v, i) => !i || (c.op === 'yu' ? v > y[i - 1] : v < y[i - 1])) ? {s: y.map(v => show(c.k, v)).join(' → '), o: y.at(-1), k: c.k} : false; }
  if (c.op === 'nar') { const a = seqX(X, code, c.k), v = a.at(-1), y = a.at(-5); return v == null || y == null ? null : y < 0 && v < 0 && v > y ? {s: `${show(c.k, y)} → ${show(c.k, v)}`, o: v - y, k: c.k} : false; }
  return test0(c, code, X);
}
const back = (d, m) => { const n = +d.slice(0, 4) * 12 + +d.slice(4, 6) - 1 - m; return `${Math.floor(n / 12)}${String(n % 12 + 1).padStart(2, '0')}${d.slice(6)}`; };
export function run(C, X) {
  const codes = Object.keys(X.P.co), each = C.map(c => (c.t === 'top' ? null : 0)), miss = new Set(), less = C.map(() => 0), top = C.map((c, i) => [c, i]).filter(([c]) => c.t === 'top'), n0 = C.length - top.length; let hit = [];
  codes.forEach(code => { const r = C.map(c => (c.t === 'top' ? true : test(c, code, X))); r.forEach((z, i) => { if (z && each[i] != null) each[i]++; }); if (r.filter(z => !z).length === 1) less[r.findIndex(z => !z)]++; if (r.every(Boolean)) hit.push({code, r}); else if (r.every(z => z !== false)) miss.add(code); });
  const all = hit.length; top.forEach(([c, i]) => { const a = hit.map(h => [h, level(X, h.code, c.k)]); a.forEach(([h, v]) => { if (v == null) miss.add(h.code); }); hit = a.filter(z => z[1] != null).sort((x, y) => (y[1] - x[1]) * c.d || (x[0].code < y[0].code ? -1 : 1)).slice(0, c.n).map(([h, v]) => { h.r[i] = {s: show(c.k, v), o: v, k: c.k}; return h; }); });
  return {hit, each, less: less.map((n, i) => (C[i].t === 'top' ? (n0 ? all : codes.length) : n + all)), miss: miss.size, all: codes.length};
}
const YR = c => (MT[c.k]?.u === 'won' && ['ge', 'le'].includes(c.op) ? (c.q ? ' (3분기)' : ' (최근 1년)') : ''), num = v => v?.toLocaleString('ko-KR');
export const topName = c => `${MT[c.k].t} ${c.d < 0 ? '작은' : '큰'} 순서로 ${c.n}곳`;
export const say = c => { const no = c.no ? ' 아님' : '';
  if (c.t === 'top') return topName(c); if (c.t === 'vs') return `${MT[c.k].t}이 ${MT[c.b].t}보다 많음`.replace(/([가-힣A-Z)])이 /, (_, w) => `${w}${last(w) ? '이' : '가'} `);
  if (c.t === 'i') return `${c.k.join(', ')} 업종${no}`; if (c.t === 'k') return `${c.k}${no}`; if (c.t === 'e') return `최근 ${c.m}개월 ${c.k.map(k => EVT[k]).join(' 또는 ')} ${c.no ? '없음' : '공시'}${c.sub ? ' (자회사 일도)' : ''}`; if (c.t === 'w') return `${c.k}, ${c.no ? '제품이나 매출에 안 적힘' : c.any ? '보고서 어디든' : '제품이나 매출에 적힘'}`;
  const t = MT[c.k].t, op = OPS(c.k).find(o => o[0] === c.op)?.[1] || ''; if (c.op === 'up' || c.op === 'dn') return `${t} ${c.v}개 분기 ${op}`; if (c.op === 'yu' || c.op === 'yd') return `${t} ${c.v}년 ${op.replace('해마다', '연속')}`; if (c.op === 'rge' || c.op === 'rle') return `${t} ${c.n}개 분기 연속 ${zero(c) || `${num(c.v)}${unitOf(c)} ${c.op === 'rge' ? '이상' : '이하'}`}`;
  return `${t}${YR(c)} ${zero(c) || (['ge', 'le'].includes(c.op) ? `${num(c.v)}${unitOf(c)} ${op}` : op)}${['yup', 'ydn'].includes(c.op) && c.v ? ` (${num(c.v)}${unitOf(c)} 넘게)` : ''}`; };
const last = w => { const n = w.charCodeAt(0); return n >= 44032 && n <= 55203 ? (n - 44032) % 28 > 0 : false; }, zero = c => (c.v === 0 && ['op', 'ni', 'cfo'].includes(c.k) ? ({ge: '흑자', rge: '흑자', le: '적자', rle: '적자'}[c.op] || '') : '');

/* 말로 쓴 질문을 조건으로. 문장을 낱말 조각으로 끝까지 읽고(긴 말이 이김) 묶어서 조건으로 만든다.
   못 읽은 말은 하나도 버리지 않는다: lost 는 조건에 못 넣은 말, note 는 뜻에 영향이 없어 보여 안 쓴 말. 시험은 tools/seek_test.mjs */
const MW = [['invd', '재고 ?일수(?: ?\\(DIO\\))?|재고|DIO'], ['ard', '매출채권 ?일수(?: ?\\(DSO\\))?|외상 ?일수|외상|매출채권|DSO'], ['gpm', '매출총이익률|총이익률'], ['opm', '영업이익률|이익률|마진'], ['op', '영업이익|영업손실|영업손익'], ['ni', '순이익|순손실'], ['ord', '수주잔고|남은 ?일감|일감'], ['cust', '(?:한|큰|최대) ?고객|고객 ?비중|고객 ?의존'], ['rate', '가동률'], ['rev', '매출'], ['fcf', '쓰고 ?남은 ?현금|잉여현금'], ['cfo', '영업현금흐름|현금흐름'], ['capex', '설비투자'], ['cash', '현금'], ['debt', '부채비율|부채'], ['roe', 'ROE|자기자본이익률'], ['op', '적자|흑자']];
const EW = [['cb', '전환사채|CB'], ['bw', '신주인수권부사채|BW'], ['eb', '교환사채|EB'], ['paid', '유상증자|유증'], ['free', '무상증자|무증'], ['burn', '(?:자사주|자기주식|주식)?[을를]? ?(?:소각|태[운우워])'], ['loan', '단기 ?차입'], ['sell', '자사주 ?처분|자기주식 ?처분'], ['buy', '자사주|자기주식'], ['red', '감자'], ['refix', '전환가액?|리픽싱'], ['div', '배당'], ['merge', '합병'], ['split', '분할'], ['own', '(?:최대 ?|대)주주|주인이? ?바'], ['ceo', '대표이?사?가? ?(?:바뀌|변경|교체)|대표이사'], ['fac', '시설 ?투자|증설|공장을? ?(?:짓|지)|신공장'], ['end', '계약 ?해지|해지'], ['con', '공급 ?계약|수주|계약'], ['stop', '영업 ?정지|생산 ?중단'], ['guar', '빚보증|채무 ?보증'], ['law', '소송'], ['fraud', '횡령|배임'], ['late', '불성실 ?공시'], ['mgmt', '관리종목|상장 ?폐지'], ['halt', '거래 ?정지'], ['reorg', '회생|부도|파산'], ['acq', '지분 ?(?:취득|인수)|인수'], ['disp', '지분 ?매각|매각']];
const KN = {한: 1, 두: 2, 세: 3, 네: 4, 다섯: 5, 여섯: 6, 일곱: 7, 여덟: 8, 아홉: 9, 열: 10, 스무: 20, 서른: 30};
const NW = '한|두|세|네|다섯|여섯|일곱|여덟|아홉|열|스무|서른', toN = s => KN[s] || +String(s).replace(/,/g, '');
const FIN = ['은행', '보험', '증권', '금융 서비스', '투자·신탁'], BIO = ['연구개발(바이오 등)', '제약 원료·바이오'];
const NICK = {건설사: ['건설', '전문 건설'], 조선사: ['조선'], 게임사: ['게임'], 금융사: FIN, 금융회사: FIN, 금융: FIN, 화학: ['기초 화학', '화장품·기타 화학', '합성수지·고무'], 바이오: BIO, 제약사: ['의약품', BIO[1]], 제약: ['의약품', BIO[1]], 증권사: ['증권'], 보험사: ['보험'], 항공사: ['항공 운송'], 통신사: ['통신'], 해운사: ['해운'], 철강사: ['철강'], 지주사: ['지주·투자'], 지주회사: ['지주·투자'], 지주: ['지주·투자'], 화장품: ['화장품'], 반도체: ['반도체', '반도체 소재·부품', '반도체·디스플레이 장비'], 유통: ['종합 소매', '소매', '온라인 쇼핑', '도매·상사']};
/* 돌려 말하기: 뜻이 하나로 정해지는 말만. 기준값은 화면의 조건 줄에서 고칠 수 있다 */
const K = '[가-힣]*', Y = '[이가은는을를도]?', BAD = `(?:못|늦게|안|제때 ?못|제때 ?안|느리게)`, SAY = [
  [`(?:대금|외상값?|물건값|돈|미수금|받을 ?돈)${Y} ?(?:제때 ?)?${BAD} ?(?:받|들어오|걷)${K}|(?:미수금|외상|받을 ?돈)${Y} ?(?:쌓|불어|많아)${K}`, '매출채권일수 20일 늘고'], [`(?:돈|현금|곳간|금고|실탄)${Y} ?(?:아주 ?|꽤 ?)?(?:두둑|넉넉|풍부|빵빵|많이 ?쌓|쌓아)${K}|현금 ?부자`, '현금 높은'],
  [`(?:빌린 ?돈|차입금?|은행 ?빚)${Y} ?(?:아주 ?|너무 ?)?(?:많|과도|크)${K}|빚에 ?(?:허덕|시달)${K}`, '부채비율 높은'], [`공장${Y} ?(?:아주 ?|너무 ?|정신없이 ?)?(?:바쁘|바쁜|풀가동|쉴 ?틈 ?없|터질)${K}|풀 ?가동${K}`, '가동률 90% 이상'], [`공장${Y} ?(?:한가|텅|놀고|쉬고|비어)${K}`, '가동률 50% 이하'],
  [`(?:덩치|몸집|규모|외형)${Y} ?(?:만 ?)?(?:큰|크고|크지만|큰데)`, '매출 높고'], [`(?:돈[을]? ?)?못 ?(?:버는|벌고|버|벌)${K}|손해(?:만)? ?보${K}|밑지${K}`, '영업이익 적자'], [`남는 ?(?:게|것이|것도|돈이) ?(?:거의 ?)?(?:없|적)${K}(?: ?장사[를을]?)?|박리다매${K}|이문이 ?박한`, '영업이익률 3% 이하'],
  [`(?:벌이|실적|이익|장사)${Y} ?(?:시원찮아|나빠|안 ?좋아|부진해|쪼그라|꺾)${K}`, '영업이익 줄고'], [`(?:벌이|실적|장사)${Y} ?(?:좋아|나아|살아|개선|풀리)${K}`, '영업이익 늘고'], [`(?:주인|오너|임자)${Y} ?(?:자주 ?|또 ?)?바(?:뀌|뀐)${K}`, '최대주주 변경'], [`(?:사장|대표|CEO)${Y} ?(?:자주 ?)?(?:바뀌|바뀐|갈리)${K}`, '대표이사 변경'],
  [`재고${Y} ?(?:털|비우|소화)${K}`, '재고일수 20일 줄고'], [`투자${Y} ?(?:왕창|확|크게|공격적으로) ?(?:늘|하)${K}|공격적으로 ?투자${K}`, '설비투자 50% 늘고'],
  [`(?:물건|제품|재고)[이가은]? ?(?:잘 ?)?안 ?팔${K}(?: ?(?:창고|재고)${K})?(?: ?쌓${K})?|창고에 ?쌓${K}|재고[가이]? ?(?:많이 ?)?쌓${K}`, '재고일수 20일 늘고'], [`재고[가이]? ?(?:빠르게|빨리)? ?(?:소진|줄어들)${K}`, '재고일수 20일 줄고'],
  [`외상(?:값|대금)?[을를이가]? ?(?:점점 ?)?(?:늦게|느리게|천천히) ?(?:받|들어오)${K}|돈[을이]? ?늦게 ?받${K}`, '매출채권일수 20일 늘고'], [`빚[이은]? ?(?:거의|별로) ?없${K}|무차입${K}(?: ?가깝${K})?|빚 ?없는`, '부채비율 30% 이하'], [`빚더미${K}(?: ?앉${K})?|빚[이은]? ?(?:너무 |아주 |제일 |가장 )?(?:많|과도)${K}`, '부채비율 높은'], [`(?:재무 ?구조|재무 ?상태|재무)[가이는]? ?(?:아주 |매우 )?(?:탄탄|튼튼|우량|건전|안정)${K}`, '부채비율 50% 이하'],
  [`(?:납품|물건|판매) ?대금[을이]? ?(?:제때 ?)?(?:못|늦게|안) ?(?:받|들어)${K}`, '매출채권일수 20일 늘고'], [`(?:창고에 ?)?재고[가이]? ?(?:넘치|넘쳐|불어나|늘어나고|산더미)${K}`, '재고일수 20일 늘고'], [`현금[만을]? ?(?:까먹|태우|태워|축내|쓰기만)${K}`, '영업현금흐름 적자'],
  [`(?:실적[이은]? ?)?바닥[을]? ?찍고${K}(?: ?올라${K}| ?반등${K})?|적자(?:에서)? ?(?:탈출|벗어)${K}|흑전${K}`, '영업이익 흑자로 전환'], [`적전${K}|(?:영업이익[이은]? ?)?적자로 ?(?:돌아|전환|바뀌|떨어)${K}`, '영업이익 적자로 전환'], [`돈[을이]? ?(?:아주 ?|꽤 ?|정말 ?)?잘 ?(?:버|벌)${K}|알짜${K}`, '영업이익률 높은'],
  [`(?:큰손 ?|주요 ?|특정 ?)?고객 ?(?:사)? ?(?:하나|한 ?곳|몇 ?곳)?[에게한테]* ?(?:매달|목매|의존하|기대)${K}|매출[이을]? ?한 ?(?:곳|고객)[에게한테서]* ?(?:쏠|몰|나오)${K}`, '고객비중 50% 이상'], [`수주 ?잔고[가는이]? ?(?:연 ?)?매출(?:액)?의 ?(\\d+(?:\\.\\d+)?|두|세|네|다섯) ?배`, (_, n) => ` 수주잔고 ${({두: 2, 세: 3, 네: 4, 다섯: 5}[n] || +n) * 100}% `],
  [`(?:한|큰|특정) ?고객[사에게]*(?: ?한 ?곳)?[에가-힣]* ?매출(?:액)?[을의이]?`, '고객비중'], [`공장[이을]? ?(?:꽉|풀로|쉴 ?새 ?없이) ?(?:차${K} ?)?(?:돌${K})?`, '가동률 90% 이상이고'], [`일감[이은]? ?(?:떨어|부족|없)${K} ?공장${K}(?: ?가진)?|공장[이을]? ?(?:놀|멈|비어|세워)${K}`, '가동률 50% 이하'],
  [`(?:벌어들이는|버는|번) ?(?:현금|돈)보다 ?(?:설비|투자)${K} ?(?:돈을 ?)?(?:더 ?|많이 ?)+(?:쓰|쓴|들)${K}`, '잉여현금흐름 0 이하'], [`(?:돈[을]?|이익[을]?) ?벌기 ?시작${K}|턴어라운드${K}`, '영업이익 흑자로 전환'], [`(?:손실|적자)(?: ?폭)?[이가을를]? ?(?:점점 ?)?(?:줄|축소|감소)${K}`, '적자축소'],
  [`본업(?:에서)? ?(?:돈을 ?)?(?:까먹|잃|밑지|손해)${K}`, '영업이익 적자'], [`현금[이은]? ?(?:말라|바닥|마르)${K}`, '현금 30% 줄고'], [`장사[는가]? ?잘 ?(?:되|돼)${K}`, '영업이익 흑자이고'], [`현금[이은]? ?(?:잘 ?)?안 ?들어오${K}`, '영업현금흐름 적자'], [`현금[이은]? ?잘 ?들어오${K}`, '영업현금흐름 흑자']].map(([p, t]) => [new RegExp(p, 'g'), typeof t === 'string' ? ` ${t} ` : t]);
const PRE = [[/(\d+) ?대 ?(?=기업|회사|상장사)/g, '상위 $1곳 '], [/이익[은이도]? ?안 ?(?:나|남|났)[가-힣]*/g, '영업이익 적자'], [/현금 ?흐름[은이]? ?(?:아주 ?)?좋(?:고|은데|은|지만)/g, '영업현금흐름 흑자이고'], [/(안|못) ?넘(?:는|기는|긴|은)/g, '넘지 않는'], [/(?:작년|지난해|전년) ?3 ?분기보다/g, '1년 전보다'], [/(?:작년|지난해)[에엔]?(?:는)? ?적자[가-힣]* ?(?:올해|이번)[가-힣]*(?: ?분기[에엔]?)? ?흑자[가-힣]*(?: ?(?:난|낸|전환[가-힣]*))?/g, '영업이익 흑자로 전환'], [/(?:작년|지난해)[에엔]?(?:는)? ?흑자[가-힣]* ?(?:올해|이번)[가-힣]*(?: ?분기[에엔]?)? ?적자[가-힣]*(?: ?(?:난|낸|전환[가-힣]*))?/g, '영업이익 적자로 전환'], [/반 ?년/g, '6개월'], [/[탑톱](?= ?\d)/g, '상위 '], [/(두|세) ?자릿수/g, (_, n) => (n === '두' ? '10% 이상 100% 이하' : '100% 이상')], [/(\d+) ?개사/g, '$1개'], [/(열|스물|서른|마흔|쉰)(한|두|세|네|다섯|여섯|일곱|여덟|아홉)(?= ?(?:곳|개|분기|군데|배))/g, (_, a, b) => `${{열: 10, 스물: 20, 서른: 30, 마흔: 40, 쉰: 50}[a] + KN[b]}`], [/(?:가장 ?큰|최대|제일 ?큰|1위|단일|주요) ?고객[사의]* ?(?:매출 ?)?(?:비중|의존도)?/g, '고객비중'], [/바닥(?=[인권]|이)/g, '꼴찌'], [/영업익/g, '영업이익'], [/순익/g, '순이익'], [/(따블|더블)(?=[ 가-힣]|$)/g, '두 배'], [/(\d+|두|세|네|다섯) ?분의 ?(?:1|일)(?:로|토막)?/g, (_, n) => `${(100 - 100 / (KN[n] || +n)).toFixed(1)}%`], [/천억 ?원? ?대/g, '1000억 이상 2000억 이하'], [/백억 ?원? ?대/g, '100억 이상 200억 이하'], [/(^|[ ])천억/g, '$11000억'], [/(^|[ ])백억/g, '$1100억'], [/[탑톱]텐|TOP ?10|top ?10/gi, '상위 10곳'], [/해마다|매년/g, '']];
const RISK = /못|안|않|없|말고|제외|빼|보다|배|분기|년|\d|높|낮|많|적|크|작|늘|줄|오르|내리|손해|이익|빚|돈|현금|재고|매출|고객|거래처|공장|전망|예상|내년|다음/;
const END = /(?:고|며|면서|데|지만|으나|나)$/;
const RAW = [
  ['uns', `둔화${K}|경쟁사${K}|평균${K}|시가 ?총액|시총|주가${K}|목표가|PER|PBR|PSR|EV/EBITDA|EBITDA|EPS|배당 ?(?:수익률|성향)|배당률|외국인 ?(?:지분율?|비중)?|지분율|거래량|직원 ?수|평균 ?연봉|연봉|임직원|전망${K}|저평가${K}|고평가${K}|유망${K}|추천${K}|부채 ?총계|자산 ?총계|총 ?자산|자본 ?총계|연구 ?개발비?|이자 ?비용|이자보상${K}|유동 ?비율|점유율`],
  ['seqq', `(\\d+|${NW}) ?(?:개 ?)?분기 ?(?:동안 ?)?(?:연속|내리|째|계속|연달아|줄곧)(?:으로|해서|해)?|(?:연속|내리|최근) ?(\\d+|${NW}) ?(?:개 ?)?분기(?: ?연속|째| ?내리)?|(\\d+|${NW}) ?(?:개 ?)?분기`],
  ['seqy', `(\\d+|${NW}) ?(?:년|해) ?(?:동안 ?)?(?:연속|내리|째|계속)(?:으로|해서)?`], ['yoy', `(?:1년|일 ?년) ?전${K}|작년${K}(?: ?같은 ?분기${K})?|지난해${K}|전년${K}(?: ?(?:동기|대비))*${K}|YoY`],
  ['per', `(?:최근|지난)? ?(\\d+|${NW}) ?(년|개월|달) ?(?:안에|동안|사이에|내에|새|간|이내에|이내|에)?`], ['per1', `올해${K}|최근 ?(?:들어)?`],
  ['one', '한 ?자릿수'], ['dae', '(\\d+) ?(?:%|일) ?대'], ['half', `절반|반토막${K}|반으로|갑절${K}|곱절${K}`],
  ['num', `(-?\\d[\\d,]*(?:\\.\\d+)?) ?조 ?(?:(\\d[\\d,]*) ?(천)? ?억)?(?: ?원)?|(-?\\d[\\d,]*(?:\\.\\d+)?) ?(천 ?억|백 ?억|억|%p|%|퍼센트|프로|일|배)?(?: ?원)?(?:로|으로|짜리|만큼|씩|의)?`], ['numk', `(${NW}) ?배(?:로|가|나|쯤|를)?`], ['bae', '배로'],
  ['rank', `(\\d+|${NW}) ?(?:개 ?(?:회사|사|기업)|개|곳|군데|위|등)(?:만|까지|부터|을|를)?`], ['sup', '가장|제일|상위|하위|톱|TOP|꼴찌|최상위|순위|순서대로|순서|순으로|순|랭킹'], ['his', '역대|사상|2021년 ?이후'], ['maxw', '최고치?|최대치?'], ['minw', '최저치?|최소치?'],
  ['ge', `이상${K}|초과(?!하지)${K}|넘지|넘${K}|웃[도돈]${K}`], ['le', `초과하지 ?않${K}|초과하지|이하${K}|미만${K}|아래${K}|밑${K}|안 ?되${K}|못 ?미치${K}`], ['bt', '사이|에서|부터|~|-(?=\\d)'],
  ['neg', `아니${K}|아닌${K}|않${K}|못하${K}|없${K}|안 ?(?:한|낸|했|하|냈)${K}|안(?= )|빼고|뺀|말고|제외${K}`], ['won', `났${K}|나는|나고|낸${K}|냈${K}|내는|내고`], ['turn', `바뀌${K}|바뀐|돌아[서선섰]${K}|전환(?!사채|가)${K}`],
  ['up', `치솟${K}|우상향${K}|폭증${K}|폭등${K}|급등${K}|불린|키운|키우${K}|반등${K}|늘${K}|증가${K}|오르${K}|오른${K}|올랐${K}|올라${K}|올린|뛰${K}|뛴|커[지진졌]${K}|불[어은]${K}|좋아${K}|길어${K}|높아${K}|성장${K}|상승${K}|급증${K}|개선${K}|나아${K}|는(?= ?(?:회사|곳|기업))`], ['dn', `폭락${K}|급락${K}|뒷걸음${K}|꺾${K}|쪼그라${K}|곤두박질${K}|추락${K}|주저앉${K}|깎${K}|줄${K}|준|감소${K}|내[려리린렸]${K}|떨어${K}|빠[지진졌]${K}|짧아${K}|낮아${K}|작아${K}|나빠${K}|악화${K}|급감${K}|하락${K}`],
  ['hiw', `부자${K}|높${K}|많${K}|크${K}|큰|길${K}|긴`], ['low', `낮${K}|적은|적고|적으${K}|작${K}|짧${K}`],
  ['nar', '적자축소'], ['red', `(?:영업 ?)?적자(?:(?!전환)[가-힣])*|영업 ?손실${K}|손실${K}|마이너스${K}`], ['gr', '증가율|성장률|상승률|증감률'], ['dec', '감소율|하락률'], ['blk', `흑자(?:(?!전환)[가-힣])*|플러스${K}`], ['mkt', '코스피|코스닥|코넥스'], ['or', '[가-힣]*(?:했|됐|하|되)?거나|이나|또는|혹은|거나|아니면'], ['and', '그리고|및|또|모두|둘 ?다|동시에|함께'], ['than', '보다(?:는|도)?'],
  ['josa', '(?:이랑|주|주식|주들|업체|업|회사|사|은|는|이|가|을|를|의|도|에|로|으로|만|과|와|랑|하고|인|이고|이며|인데|이면서|이지만|이나|나|까지|중에서?|가운데|에서는|에만|에는|엔)(?=[\\s,]|$)'],
  ['qt', '(?:이번 ?|3 ?)?분기(?= ?(?:매출|영업이익|영업현금|순이익|설비))'], ['fill', `데(?= ?\\d)|만드는${K}|만든|파는|하는|개발하는${K}|관련${K}|혐의|시장${K}|업계${K}|규모|이맘때|갑자기|공장(?= ?가동률)|신청${K}|맺${K}|조정${K}|유지${K}|보유${K}|변경${K}|매입${K}|취득${K}|결정${K}|체결${K}|따[내냈낸]${K}|[샀산]${K}|있었${K}|만에|만|곧|같은|될|이상 ?유지|계속${K}|바로|실제로|요즘|금|비중|이어${K}|늘린|늘렸${K}|주문|밀려|납품|됐${K}|대비|여전히|아직|찍${K}|했는데|확|훨씬|주식|종목${K}|기준|현재|지금|매우|아주|정말|각각|새|회사${K}|기업${K}|곳${K}|상장사${K}|업체${K}|업종${K}|찾아${K}|보여${K}|알려${K}|중에서?|중|가운데|있[는고]${K}|한|하[는고]${K}|했[고던]${K}|된|되[는고]${K}|난|크게|많이|점점|꾸준히|계속|더|좀|적|돈을|모은|걸려|걸린|기대는|가진|분기|공시${K}|발행(?!안)${K}|하지(?= )|동안|안에|사고|산|주식|이번|그중|정도|약|대략|것|수준`]];
function lexicon({P, W}) {
  const IN = [...new Set(Object.values(P.co).map(c => c[2]))], esc = s => s.replace(/[.*+?^${}()|[\]\\\/-]/g, '\\$&'), D = [];
  W.w.forEach(w => w.forEach(z => { if ((z.length > 1 && z !== '리츠') || z === '김') D.push(['w', /^[A-Za-z0-9 \-/]+$/.test(z) ? `(?<![A-Za-z0-9])${esc(z)}(?![A-Za-z0-9])` : z === '김' ? '김(?= ?(?:회사|업체|만드|수출))' : esc(z), w[0]]); }));
  Object.entries(NICK).forEach(([z, a]) => D.push(['i', z, a.filter(x => IN.includes(x))])); D.push(['i', '(?:금융|은행) ?지주(?:회사|사)?', ['금융지주']], ['i', '리츠(?: ?(?:주|회사|종목|상장사))?', ['리츠']], ['i', '화장품 ?(?:주|사|회사|업체|기업|종목|상장사)(?![가-힣]{2})', ['화장품']], ['w', '배터리', '이차전지'], ['i', '(?:이|2) ?차 ?전지 ?장비', ['이차전지 장비']]);
  IN.forEach(n => { D.push(['i', esc(n).replace('·', '[· ]?'), [n]]); n.split(/[·()]/).map(x => x.trim()).filter(x => x.length > 1 && !/^(기타.*|제조|서비스|투자|전문.*|바이오 등)$/.test(x) && !NICK[x]).forEach(x => D.push(['i', esc(x), IN.filter(m => m.split(/[·()]/).map(y => y.trim()).includes(x))])); });
  return D;
}
const alt = p => { const o = []; let d = 0, s = ''; for (const c of p) { if (c === '(' || c === '[') d++; if (c === ')' || c === ']') d--; if (c === '|' && !d) { o.push(s); s = ''; } else s += c; } return [...o, s]; };
let ruleMemo; const rules = X => { if (ruleMemo?.W !== X.W) ruleMemo = {W: X.W, R: [...RAW.map(([t, p]) => [t, new RegExp(p, 'iy')]), ...MW.flatMap(([k, p]) => alt(p).filter(q => !/^(적자|흑자|영업손실|순손실)$/.test(q)).map(q => ['met', new RegExp(q, 'iy'), k])), ['met', /설비 ?투자|CAPEX/iy, 'capex'], ['met', /잉여 ?현금 ?흐름|FCF/iy, 'fcf'], ['met', /순손실/iy, 'ni', 'red'], ['met', /외형/iy, 'rev'], ['met', /수익성/iy, 'opm'], ['met', /이익(?!률|잉여)/iy, 'op'], ['met', /투자(?=[를가은])/iy, 'capex'], ['ev', /증자/iy, 'paid'], ['ev', /(?:자사주|자기 ?주식|주식)도? ?(?:소각|태[운우워])/iy, 'burn'], ['ev', /CB/iy, 'cb'], ...EW.map(([k, p]) => ['ev', new RegExp(['own', 'ceo'].includes(k) ? `(?:${p})(?:뀌|뀐|꿨)?${K}` : p, 'iy'), k]), ...lexicon(X).map(([t, p, v]) => [t, new RegExp(p, 'iy'), v])]}; return ruleMemo.R; };
function lex(s, X) {
  const R = rules(X), out = []; let i = 0, bad = ''; const flush = () => { if (bad.trim()) out.push({t: '?', s: bad.trim()}); bad = ''; };
  while (i < s.length) {
    if (/\s/.test(s[i])) { flush(); i++; continue; } if (/[,;，.?!]/.test(s[i])) { flush(); out.push({t: 'sep', s: s[i]}); i++; continue; }
    let b = null; for (const [t, re, v, st] of R) { re.lastIndex = i; const m = re.exec(s); if (!m || !m[0]) continue; if (bad && t !== 'josa') continue; if (t === 'josa' && !bad && (i === 0 || /\s/.test(s[i - 1]))) continue; if (!b || m[0].length > b.m[0].length || (m[0].length === b.m[0].length && (b.t === 'fill' || t === 'met'))) b = {t, v, m, st}; }
    if (!b) { bad += s[i++]; continue; } flush(); out.push({t: b.t, v: b.v, st: b.st, m: b.m, s: b.m[0].trim()}); i += b.m[0].length;
  } flush(); return out;
}
const numOf = m => { if (m[1] != null) return {v: toN(m[1]) * 1e4 + (m[2] ? toN(m[2]) * (m[3] ? 1000 : 1) : 0), u: '억'}; const u = (m[5] || '').replace(/\s/g, ''); return {v: toN(m[4]) * (u === '천억' ? 1000 : u === '백억' ? 100 : 1), u: /억/.test(u) ? '억' : /%|퍼센트|프로/.test(u) ? '%' : u}; };

export function parse(text, X) {
  let s = text.replace(/\s+/g, ' ').trim(); [...PRE, ...SAY].forEach(([re, to]) => { s = s.replace(re, to); }); s = s.replace(/\s+/g, ' ').trim();
  const T = lex(s, X), out = [], lost = [], note = [], soft = new Set(), evs = []; let G = null, lastMet = null, last = null;
  const at = new Map(), dolist = (a, b) => at.has(a) && at.has(b) && T.slice(at.get(a) + 1, at.get(b)).every(z => ['josa', 'fill', 'and', 'or'].includes(z.t)) && T.slice(at.get(a), at.get(b)).some(z => z.t === 'josa' && /^(도|와|과|랑|이랑|나|이나)$/.test(z.s) || ['and', 'or'].includes(z.t));
  const say = q => { const z = q.trim(); if (z && !lost.includes(z)) lost.push(z); }, isEnd = t => END.test(t.s), put = c => out.push(c), fresh = () => ({met: [], n: [], c: [], raw: []});
  T.forEach(t => { if (t.t === 'per') { const v = toN(t.m[1]) * (t.m[2] === '년' ? 12 : 1); t.mo = v; if (v > 24) say(t.s); } }); const moAt = i => { const a = T.slice(0, i).findLast(z => z.mo) || T.slice(i).find(z => z.mo); return a && a.mo <= 24 ? a.mo : 12; };
  const done = g => g.dir || g.state || g.n.length || g.sup || g.c.length || g.lev || g.one || g.half;
  /* 뒤에 새 서술이 없나: '적자가 8분기 이어진', '늘어난 회사, 4년 연속' */
  const tail = i => { for (const z of T.slice(i + 1)) { if (z.t === 'sep') return true; if (['met', 'up', 'dn', 'red', 'blk', 'num', 'hiw', 'low', 'sup'].includes(z.t)) return false; } return true; };
  function close() {
    const g = G; G = null; if (!g) return; const txt = g.raw.join(' '); if (g.uns || g.of) { say(txt); return; } if (g.gr) { if (g.met.length === 1 && money(g.met[0]) && g.n.length === 1 && g.n[0].u === '%' && g.c[0] !== 'le' && !g.dir && !g.sup) put({t: 'm', k: g.met[0], op: g.gr === 'gr' ? 'yup' : 'ydn', v: g.n[0].v}); else say(txt); return; }
    if (!g.met.length) { if (g.state) g.met = ['op']; else if (lastMet && (g.n.length || g.dir)) g.met = lastMet; else { if (g.raw.length) say(txt); return; } } lastMet = g.met;
    if (g.than) { const [a, b] = g.than === g.met[0] ? [g.met[1], g.met[0]] : [g.met[0], g.than]; if (a && g.met.length === 2 && money(a) && money(b) && g.lev) put(g.lev === 'lo' ? {t: 'vs', k: b, b: a} : {t: 'vs', k: a, b}); else say(txt); return; }
    g.met.forEach(k => {
      let c = null; const M = money(k), F = fact(k); let nn = g.n.map(x => ({...x})), dir = g.dir; const op0 = g.half ? null : g.c[0], no = () => say(txt);
      if (g.half) { if (g.c[0] === 'le' && !dir && T.some(z => z.t === 'yoy') && M) dir = 'dn'; if (dir === 'dn' || g.half === 'dn') { nn = [{v: 50, u: '%'}]; dir = 'dn'; g.c = []; if (!M) return no(); } else if (k === 'cust') nn = [{v: 50, u: '%'}]; else return no(); }
      if (g.sup || (g.rank && (g.lev || dir))) { const lo = g.lev === 'lo' || g.sup === 'lo' || g.state === 'red'; if (nn.length === 1 && !nn[0].u && !g.rank && Number.isInteger(nn[0].v) && nn[0].v > 0) { g.rank = nn[0].v; nn = []; } if (nn.length) return no(); if (dir) return no(); if (g.his) c = {op: lo ? 'lo' : 'hi'}; else return put({t: 'top', k, n: g.rank || 10, d: lo ? -1 : 1}); }
      else if (g.his) c = {op: g.lev === 'lo' ? 'lo' : 'hi'};
      else if (g.nar) { return put({t: 'm', k, op: 'nar', v: null}); }
      else if (g.turn && g.state) c = {op: g.state === 'blk' ? 'tb' : 'tl'};
      else if (g.yr) { if (dir && !nn.length && !F && g.yr <= 4) c = {op: dir === 'up' ? 'yu' : 'yd', v: g.yr}; else return no(); }
      else if (g.seq) { if (F) return no(); if (dir && !nn.length) c = {op: dir, v: Math.min(12, g.seq)}; else if (g.state && !nn.length) c = {op: g.state === 'blk' ? 'rge' : 'rle', v: 0, n: g.seq}; else if (nn.length === 1 && !dir) { if (M && nn[0].u !== '억') return no(); c = {op: op0 === 'le' ? 'rle' : 'rge', v: nn[0].v, n: g.seq}; } else return no(); }
      else if (g.one) { if (M) return no(); put({t: 'm', k, op: 'ge', v: 0}); c = {op: 'le', v: 10}; }
      else if (nn.length === 2) { if (dir || (M && nn[1].u !== '억') || (!M && nn[1].u === '억')) return no(); const [a, b] = [nn[0].v, nn[1].v].sort((x, y) => x - y); put({t: 'm', k, op: 'ge', v: a}); c = {op: 'le', v: b}; }
      else if (nn.length > 2) return no();
      else if (nn.length === 1) { const x = nn[0]; if (x.u === '배') { if (!M || dir === 'dn' || x.v < 1 || op0 === 'le') return no(); c = {op: 'yup', v: +((x.v - 1) * 100).toFixed(1)}; } else if (dir) { if (F || (M && x.u === '억') || op0 === 'le') return no(); c = {op: dir === 'up' ? 'yup' : 'ydn', v: x.v}; } else { if (M && x.u === '%' && g.lev === 'hi') { put({t: 'm', k, op: 'yup', v: x.v}); return; } if ((M && x.u === '%') || (!M && x.u === '억') || (M && !x.u && x.v !== 0)) return no(); c = {op: op0 || (g.lev === 'lo' ? 'le' : 'ge'), v: x.v}; } }
      else if (g.state) c = {op: g.state === 'blk' ? 'ge' : 'le', v: 0};
      else if (dir) { if (F) return no(); c = {op: dir === 'up' ? 'yup' : 'ydn', v: 0}; }
      else if (g.lev) c = {op: g.lev === 'lo' ? 'le' : 'ge', v: START(k, 'ge').v};
      if (c) put({t: 'm', k, v: null, ...c, ...(g.q && ['ge', 'le'].includes(c.op) && MT[k].u === 'won' ? {q: 1} : {})}); else return no(); if (g.rank) say(g.raw.find(z => /^(\d+|한|두|세|네|다섯|열|스무)/.test(z) && /(곳|개|위|등|군데|사|기업)/.test(z)) || `${g.rank}곳`);
    });
  }
  T.forEach((t, i) => {
    const nx = T.slice(i + 1).find(z => !['josa', 'fill'].includes(z.t)), g = () => (G ||= fresh()), add = () => g().raw.push(t.s), end = () => { if (isEnd(t)) close(); };
    switch (t.t) {
      case 'sep': if (!(G && G.met.length && !done(G) && nx?.t === 'met')) close(); last = null; return;
      case 'uns': if (G?.gr || (G?.met.length && !done(G))) { add(); G.uns = 1; return; } if (G?.uns) { add(); return; } close(); G = {...fresh(), uns: 1, raw: [t.s]}; return;
    }
    if (G?.uns && ['num', 'numk', 'ge', 'le', 'hiw', 'low', 'up', 'dn', 'rank', 'sup', 'bt', 'than', 'met', 'dae'].includes(t.t)) { add(); end(); return; }
    switch (t.t) {
      case 'met': if (G && G.met.length && !done(G) && !G.than && T[i + 1]?.t !== 'than') { const b = T.slice(at.get('m') + 1, i); if (b.some(z => z.t === 'josa' && /^(은|는|이|가|을|를|의)$/.test(z.s)) && !b.some(z => ['and', 'or'].includes(z.t))) { say(G.raw.join(' ')); G = null; } }
        at.set('m', i); if (G && done(G) && !(G.sup && !G.met.length) && !(G.seq && !G.met.length) && !(G.lev && G.than)) close(); add(); G.met.push(t.v); if (t.st) { G.state = t.st; } if (T[i + 1]?.t === 'than') G.than = t.v; if (T[i + 1]?.s === '의' && T[i + 2] && ['num', 'numk', 'half', 'bae'].includes(T[i + 2].t)) G.of = 1; last = null; return;
      case 'num': { if (G?.met.length && G.state && !G.n.length) close(); const x = numOf(t.m); add(); if (G.n.length === 1 && !G.n[0].u && x.u) G.n[0].u = x.u; G.n.push(x); return; }
      case 'numk': add(); G.n.push({v: toN(t.m[1]), u: '배'}); return; case 'bae': add(); G.n.push({v: 2, u: '배'}); return;
      case 'half': add(); if (/갑절|곱절/.test(t.s)) G.n.push({v: 2, u: '배'}); else G.half = /반토막/.test(t.s) ? 'dn' : 'half'; return;
      case 'dae': add(); G.n.push({v: +t.m[1], u: '%'}, {v: +t.m[1] + 10, u: '%'}); return; case 'one': add(); G.one = 1; return;
      case 'qt': if (G && done(G)) close(); add(); G.q = 1; return;
      case 'seqq': if (t.m[3] && /^\d ?분기$/.test(t.s) && nx?.t === 'met' && !/연속|내리|째|계속/.test(s)) { if (toN(t.m[3]) === +LQ.at(-1)) { if (G && done(G)) close(); add(); G.q = 1; } else say(t.s); return; }
        if (t.m[3] && /^(에|에만|에는|엔)$/.test(T[i + 1]?.s || '')) { say(`${t.s}${T[i + 1].s}`); G = null; return; } if (t.m[3] && toN(t.m[3]) === 1) { say(t.s); return; } if (G && done(G) && (G.n.length || !tail(i))) close(); add(); if (!G.met.length && !G.state && tail(i)) { const o = out.at(-1); if (o?.t === 'm' && ['yup', 'ydn'].includes(o.op) && !o.v) { o.op = o.op === 'yup' ? 'up' : 'dn'; o.v = toN(t.m[1] || t.m[2] || t.m[3]); G = null; return; } } G.seq = toN(t.m[1] || t.m[2] || t.m[3]); return; case 'seqy': if (G && done(G) && (G.n.length || !tail(i))) close(); add(); if (!G.met.length && tail(i)) { const o = out.at(-1); if (o?.t === 'm' && ['yup', 'ydn'].includes(o.op) && !o.v) { o.op = o.op === 'yup' ? 'yu' : 'yd'; o.v = toN(t.m[1]); G = null; return; } } G.yr = toN(t.m[1]); return;
      case 'ge': case 'le': { if (t.t === 'ge' && G?.seq && !G.n.length && T[i - 1]?.t === 'seqq') return; const flip = nx?.t === 'neg' && /넘지/.test(t.s); if (flip) nx.used = 1; add(); if (!(t.t === 'ge' && G.n.at(-1)?.u === '배')) G.c.push(flip ? 'le' : t.t); if (!G.n.length && !G.half) say(t.s); end(); return; }
      case 'up': case 'dn': { add(); const neg = nx?.t === 'neg' && /지$/.test(t.s); G.dir = neg ? (t.t === 'up' ? 'dn' : 'up') : t.t; if (neg) nx.used = 1; end(); return; } case 'hiw': case 'low': { add(); const neg = nx?.t === 'neg' && /지$/.test(t.s); G.lev = (t.t === 'low') !== neg ? 'lo' : 'hi'; if (neg) nx.used = 1; end(); return; }
      case 'sup': if (G && G.met.length && done(G) && !G.sup && !(G.lev && !G.n.length) && !G.state && !G.rank) close(); add(); G.sup = /하위|꼴찌/.test(t.s) ? 'lo' : G.sup || 'hi'; return; case 'his': add(); G.his = 1; return;
      case 'maxw': case 'minw': add(); if (!G.his) G.sup = t.t === 'minw' ? 'lo' : 'hi'; if (t.t === 'minw') G.lev = 'lo'; return;
      case 'rank': { if (/위$/.test(t.s) && !G?.sup && !T.some(z => z !== t && ['rank', 'sup'].includes(z.t))) { say((G ? G.raw.join(' ') + ' ' : '') + t.s); G = null; return; } if (/(위|등)/.test(t.s) && G?.met.length && !done(G)) G.sup = 'hi'; const o = !G?.met.length && !G?.sup && out.findLast(z => z.t === 'top'); if (o) { o.n = toN(t.m[1]); return; } add(); G.rank = toN(t.m[1]); return; }
      case 'gr': case 'dec': if (!G?.met.length || done(G)) { say(t.s); return; } add(); G.gr = t.t; return;
      case 'nar': close(); G = {...fresh(), met: ['op'], nar: 1, raw: [t.s]}; close(); return;
      case 'red': case 'blk': { const neg = nx?.t === 'neg' && !(/없|빼|제외/.test(nx.s)); if (G && done(G) && !G.seq) close(); add(); G.state = neg ? (t.t === 'red' ? 'blk' : 'red') : t.t; if (neg) nx.used = 1; if (nx?.t !== 'turn') end(); return; }
      case 'won': if (G && G.met.length && !done(G) && G.met.every(k => ['op', 'ni', 'cfo', 'fcf'].includes(k))) { add(); G.state = nx?.t === 'neg' ? 'red' : 'blk'; if (nx?.t === 'neg') nx.used = 1; end(); } return;
      case 'turn': if (T[i - 1]?.t === 'neg' && out.at(-1)?.no) return; if (G?.state) { add(); G.turn = 1; end(); } else if (last?.t !== 'e') say(t.s); return;
      case 'ev': case 'i': case 'w': case 'mkt': {
        if (G && (done(G) || !G.met.length) && !(G.sup && !G.met.length) && !(G.seq && !done(G))) close();
        const orp = T.slice(Math.max(0, i - 2), i).some(z => z.t === 'or' || (z.t === 'josa' && /^(?:이)?나$/.test(z.s))), c = t.t === 'ev' ? {t: 'e', k: [t.v], m: moAt(i)} : t.t === 'i' ? {t: 'i', k: [...t.v]} : t.t === 'w' ? {t: 'w', k: t.v} : {t: 'k', k: t.s}, pc = out.at(-1);
        if (orp && pc && pc.t === c.t) { if (Array.isArray(pc.k)) { pc.k.push(...c.k.filter(z => !pc.k.includes(z))); last = pc; } else say(`${pc.k} 또는 ${t.s}`); return; }
        put(c); at.set(c, i); if (c.t === 'e') evs.push([c, i]); last = c; return; }
      case 'neg': { if (t.used) return; if (last && !(G && done(G))) { if (last.t === 'e') { let j = evs.length - 1; evs[j][0].no = 1; while (j > 0 && T.slice(evs[j - 1][1] + 1, evs[j][1]).every(z => ['josa', 'fill', 'and'].includes(z.t)) && T.slice(evs[j - 1][1], evs[j][1]).some(z => z.t === 'josa' && z.s === '도')) evs[--j][0].no = 1; } else { last.no = 1; let j = out.indexOf(last); while (j > 0 && dolist(out[j - 1], out[j])) out[--j].no = 1; } last = null; } else { say((G ? G.raw.join(' ') + ' ' : '') + t.s); G = null; } end(); return; }
      case '?': { let j = i - 1; while (j >= 0 && T[j].t === 'josa' && !END.test(T[j].s)) j--; const b = T[j], n1 = T[i + 1], SOFT = ['up', 'dn', 'seqq', 'seqy', 'ge', 'le', 'num', 'numk', 'bae', 'mkt', 'won', 'fill']; if (!RISK.test(t.s) && ((b && SOFT.includes(b.t) && !(END.test(b.s) && !['i', 'w', 'mkt', 'ev'].includes(b.t)) && (b.t !== 'fill' || soft.has(b)) && last?.t !== 'e' && last?.t !== 'w' && last?.t !== 'i') || (n1 && ['up', 'dn', 'turn'].includes(n1.t) && b && (b.t === 'met' || b.t === 'num' || b.t === 'yoy')) && /(게|히|이|기|로|씩)$/.test(t.s))) { soft.add(t); note.push(t.s); } else say(t.s); return; } case 'josa': if (/^(하고|이고|이며|인데|이면서|이지만)$/.test(t.s) && G && done(G)) close(); return;
    }
  }); close();
  out.filter(c => c.t === 'm' && c.op === 'ge').forEach(a => { const b = out.find(z => z.t === 'm' && z.op === 'le' && z.k === a.k && !z.q === !a.q && z.v <= a.v); if (b) { out.splice(out.indexOf(a), 1); out.splice(out.indexOf(b), 1); say(`${MT[a.k].t} 조건 둘이 서로 어긋나요`); } });
  const seen = new Set(); return {c: out.filter(c => { const k = JSON.stringify([c.t, c.k, c.op, c.b]); return seen.has(k) ? false : seen.add(k); }), lost, note};
}
