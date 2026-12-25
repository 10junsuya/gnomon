// 앱 자료(aleph.html 에 이미 합쳐진 회사 · 제품 · 실적 · 그림)를 새 화면용으로 회사마다 파일 하나씩 나눠요.
// 쓰는 법: node next/tools/export_co.mjs   (먼저 scripts/build_aleph.py 를 돌려 두기)
import fs from 'node:fs'; import path from 'node:path'; import vm from 'node:vm'; import {fileURLToPath} from 'node:url'; import {COLS, METRIC, now, show} from '../src/metrics.js';
const here = path.dirname(fileURLToPath(import.meta.url)), root = path.join(here, '..', '..');
const html = fs.readFileSync(path.join(root, 'aleph.html'), 'utf8');
const json = id => JSON.parse(new RegExp(`<script type="application/json" id="${id}">([\\s\\S]*?)</script>`).exec(html)[1]);
const D = json('d-co'), Q = json('d-q'), NAMES = json('d-names'), F = json('d-f');
const a = html.indexOf('const ART = '), b = html.indexOf('const D = JSON.parse', a);
const ctx = vm.createContext({}); vm.runInContext(html.slice(a, b).replace('const ART', 'var ART'), ctx, {timeout: 20000});
const X3 = JSON.parse(fs.readFileSync(path.join(here, 'art3d.json'), 'utf8'));   // 실제 모양과 비율로 다시 그린 입체 도면
const ART = {...ctx.ART, ...X3.art};
const MORE = JSON.parse(fs.readFileSync(path.join(here, 'detail.json'), 'utf8'));   // 새 앱에서 더 채운 제원과 출처
const PAGES = JSON.parse(fs.readFileSync(path.join(here, 'pages.json'), 'utf8'));   // 탭 구성부터 새로 쓴 회사
for (const t of Object.keys(PAGES)) { delete MORE[t]; if (X3.map[t]) { const now = new Set(PAGES[t].cats.flatMap(c => c.items.map(i => i.name))); for (const n of Object.keys(X3.map[t])) if (!now.has(n)) delete X3.map[t][n]; } }   // 새로 쓴 회사는 옛 덧글과 옛 그림 이름을 안 써요
for (const [t, p] of Object.entries(PAGES)) { if (!D.co[t]) throw new Error('없는 회사 ' + t); D.products[t] = {...p, src: [...p.src, ...(p.keep ? D.products[t]?.src || [] : [])], gen: D.products[t]?.gen}; D.px[t] = {}; const C = D.chain[t] ||= {}; if (p.up) C.up = p.up; if (p.down) C.down = p.down; if (p.money) D.co[t].money = p.money; for (const c of p.cats) for (const i of c.items) if (i.art !== 'none' && !X3.art[i.art]) throw new Error(`${t} ${i.name}: 그림 없음 ${i.art}`); }
for (const [t, u] of [['GOOG', 'GOOGL']]) if (!D.products[t]) { D.products[t] = D.products[u]; D.px[t] = D.px[u]; D.chain[t] = D.chain[u]; D.co[t].chain ||= D.co[u].chain; }   // 같은 회사의 다른 주식
const INTRO = JSON.parse(fs.readFileSync(path.join(here, 'intro.json'), 'utf8'));   // 회사 소개 글 (tools/intro.py)
for (const t of Object.keys(INTRO)) if (!D.co[t]) throw new Error('없는 회사 ' + t);
const INVEST = JSON.parse(fs.readFileSync(path.join(here, 'invest.json'), 'utf8'));   // 회사마다 따로 짠 개요 (tools/invest.py)
/* SK하이닉스는 미국 상장 기호(SKHY)로 실려 있어서 한국 공시 숫자를 이어 붙여요 */
{ const K = JSON.parse(fs.readFileSync(path.join(root, 'data', 'kr', 'detail-00.json'), 'utf8')), k = K.co['000660'], ix = c => K.cols.indexOf(c) + 1;
  if (k && !Q.co.SKHY) { Q.co.SKHY = {cur: 'KRW', src: 'DART', fs: k.fs, q: k.q.map(r => [r[0], r[ix('rev')], r[ix('op')], r[ix('ni')], 0])}; F.co.SKHY = k.q.map(r => [r[0], ...F.cols.map(c => (ix(c) ? r[ix(c)] : null))]); } }
/* 자료를 모으는 프로그램이 잘못 셈한 값을 바로잡아요. 회사가 기준을 바꾸면 '한 해 − 아홉 달' 셈이 어긋나요. 원문과 맞춰 본 것만 적어요 */
const USD_FROM = {'241560': '2024Q1'};   // 두산밥캣: 이때부터 공시가 미국 달러예요
for (const [t, from] of Object.entries(USD_FROM)) if (Q.co[t]) { Q.co[t] = {...Q.co[t], cur: 'USD', q: Q.co[t].q.filter(r => r[0] >= from)}; F.co[t] = (F.co[t] || []).filter(r => r[0] >= from); }
const WRONG = {'010950': {'2024Q4': ['capex'], '2025Q4': ['capex']}, '051910': {'2025Q4': ['capex']}, '373220': {'2023Q4': ['capex']}, '009830': {'2023Q4': ['cash']}, '023590': {'2024Q4': ['inv']}, '357780': {'2023Q3': ['cogs'], '2023Q4': ['cogs']}};
for (const [t, m] of Object.entries(WRONG)) for (const r of F.co[t] || []) for (const c of m[r[0]] || []) r[F.cols.indexOf(c) + 1] = null;
/* 4분기 칸에 1년 치가 들어간 곳: 한 해에서 앞 세 분기를 빼요. [분기, 고칠 칸(1 매출, 2 본업 이익)] */
const YEARLY = {LHX: [['2024Q4', [1, 2]], ['2025Q4', [1, 2]]], ORCL: ['2018Q2', '2019Q2', '2020Q2', '2021Q2', '2022Q2'].map(k => [k, [1]])};
for (const [t, L] of Object.entries(YEARLY)) for (const [k, cols] of L) { const q = Q.co[t]?.q || [], i = q.findIndex(r => r[0] === k); if (i < 3) continue;
  const p = q.slice(i - 3, i); if (!(q[i][1] > 2.4 * Math.max(...p.map(r => r[1])))) { console.warn('1년 치가 아니에요, YEARLY 에서 지우세요', t, k); continue; }   /* 자료가 고쳐지면 건드리지 않아요 */
  for (const c of cols) q[i][c] = p.every(r => r[c] != null) ? q[i][c] - p.reduce((a, r) => a + r[c], 0) : null; }
for (const v of Object.values(Q.co)) if (v.src === 'DART') for (const r of v.q) if (r[1] < 0) r[1] = r[2] = r[3] = null;   // 매출이 0보다 작은 분기는 셈이 틀린 것이에요
for (const v of Object.values(F.co)) for (const r of v) for (const c of ['cogs', 'capex']) { const i = F.cols.indexOf(c) + 1; if (r[i] < 0) r[i] = null; }
/* 회사가 이번 보고서에서 다시 적은 1년 전 값. 판 회사를 빼거나 셈법을 바꾸면 옛 값과 견줄 수 없어요 */
const RESTATED = JSON.parse(fs.readFileSync(path.join(here, '다시적은분기.json'), 'utf8'));
for (const [t, [rev, op, ni]] of Object.entries(RESTATED).filter(([t]) => t !== '_' && Q.co[t])) { const r = Q.co[t].q.find(r => r[0] === '2025Q3'); if (!r) continue;
  const big = rev != null && Math.abs(rev / r[1] - 1) > .01; [rev, op, ni].forEach((v, i) => { if (v != null) r[i + 1] = v; }); Q.co[t].rs = '2025Q3';
  if (big) for (const f of (F.co[t] || []).filter(f => f[0] === '2025Q3')) for (const c of ['cogs', 'gp', 'sga', 'rnd']) f[F.cols.indexOf(c) + 1] = null; }
const at = COLS.map(c => F.cols.indexOf(c) + 1);
/* 분기마다 [분기, 매출, 영업이익, 순이익, ...COLS]. 실적과 재무 숫자를 한 줄로 */
const ROWS = Object.fromEntries(Object.keys(D.co).map(t => {
  const f = new Map((F.co[t] || []).map(r => [r[0], r]));
  return [t, (Q.co[t]?.q || []).map(r => [r[0], r[1], r[2], r[3], ...at.map(i => f.get(r[0])?.[i] ?? null)])];
}));
let used3 = 0, dropped = 0, more = 0;
const name = t => D.co[t]?.ko || NAMES[t] || Q.co[t]?.name || t;
const ticks = Object.keys(D.co).filter(t => D.co[t].cat !== '다른 ETF');
const isCo = t => !!t && ticks.includes(t);
const KR_ADR = new Set(['SKHY']);   // 미국에 상장된 한국 회사
const isKr = t => KR_ADR.has(t) || Q.co[t]?.src === 'DART' || D.co[t]?.mkt === '한국 상장';
const last = t => { const q = Q.co[t]?.q; return q?.length ? q[q.length - 1][1] || 0 : 0; };
const BYNAME = new Map(ticks.map(t => [name(t), t]));
const link = r0 => { const r = [r0[0], isCo(r0[1]) ? r0[1] : BYNAME.get(r0[0]) || '', r0[2]]; return linkOf(r); };
const linkOf = r => [r[0], isCo(r[1]) ? r[1] : '', r[2] || '', isKr(r[1]) ? 1 : 0];
/* 자료 파일에 남은 옛 문장 고치기 (tools/고침.json) */
const FIXES = JSON.parse(fs.readFileSync(path.join(here, '고침.json'), 'utf8')); let fixed = 0; const LATE = {};
for (const [t, L] of Object.entries(FIXES)) { if (t === '_') continue; const parts = ['products', 'chain', 'co'].filter(k => D[k]?.[t]);
  for (const [a, b] of L) { let hit = 0; for (const k of parts) { const s = JSON.stringify(D[k][t]); if (s.includes(a)) { D[k][t] = JSON.parse(s.split(a).join(b)); hit++; } } hit ? fixed++ : (LATE[t] ||= []).push([a, b]); } }   /* 여기 없으면 다 합친 뒤(거래 상대, 출처)에서 한 번 더 찾아요 */
/* 거래는 양쪽에서 보여야 해요: A 가 B 에 판다고 적었는데 B 쪽에 A 가 없으면 이어 붙여요. 사고파는 말이 분명한 줄만 */
const BACK = {up: {}, down: {}}, NOTRADE = /지분|주주|배당|자회사|계열|인수|합병|합작|소송|대출|보증|투자|분사|매각|판 곳|부문|거느|운영|경쟁|겨루|표준|과제|공동|함께|협력|제휴|연동|고객|매입처|연결|주고받|파트너|연합|시험|교육|손가락|등록|기능 제공|관계|자동으로|이름이 없/;
const BUY = /사 오는|원료|자재|부품|만드는 곳/, SELL = /파는 곳|고객|발주처|사 가는/;
for (const t of ticks) { const C = D.chain[t]; if (!C) continue; const lab = C.lab?.length === 2 ? C.lab : ['사 오는 곳', '파는 곳'];
  for (const [side, other, ok] of [['down', 'up', SELL.test(lab[1])], ['up', 'down', BUY.test(lab[0])]]) if (ok) for (const r of (C[side] || []).map(link)) if (r[1] && r[1] !== t && r[2] && r[2].length <= 45 && !NOTRADE.test(r[2])) {
    const U = D.chain[r[1]] || {}, ul = U.lab?.length === 2 ? U.lab : ['사 오는 곳', '파는 곳']; if (!(other === 'up' ? BUY : SELL).test(ul[other === 'up' ? 0 : 1])) continue;
    if ([...(U.up || []), ...(U.down || [])].some(x => link(x)[1] === t)) continue; const L = BACK[other][r[1]] ||= []; if (!L.some(x => x[1] === t)) L.push([name(t), t, r[2], isKr(t) ? 1 : 0]); } }
/* 겨루는 회사: 소개 글에 적은 곳 → 나를 상대로 적은 곳 → 같은 분야에서 크기가 가까운 곳. 거래 상대는 넣지 않아요 */
const rivals = t => (INTRO[t]?.sec || []).flatMap(s => s.riv.map(link)).filter(r => r[1]);
const FOE = {}; for (const t of ticks) for (const r of rivals(t)) (FOE[r[1]] ||= []).push([name(t), t, r[2], isKr(t) ? 1 : 0]);
function suggest(t) {
  const co = D.co[t], out = [], seen = new Set([t]);
  const add = (u, why) => { if (isCo(u) && !seen.has(u) && out.length < 4) { seen.add(u); out.push([name(u), u, why, isKr(u) ? 1 : 0]); } };
  for (const r of rivals(t)) add(r[1], r[2]);
  for (const r of FOE[t] || []) add(r[1], r[2] || '같은 자리에서 겨뤄요');
  if (out.length < 3 && last(t) > 0 && !['금융', '지주회사'].includes(co.cat)) { const usd = u => last(u) / (Q.co[u]?.cur === 'KRW' ? 1400 : 1), me = usd(t) || 1, trade = new Set([...(D.chain[t]?.up || []), ...(D.chain[t]?.down || [])].map(r => r[1]));
    ticks.filter(u => u !== t && D.co[u].cat === co.cat && last(u) > 0 && !trade.has(u)).sort((x, y) => Math.abs(Math.log(usd(x) / me)) - Math.abs(Math.log(usd(y) / me))).slice(0, 3 - out.length).forEach(u => add(u, `같은 분야 (${co.cat})`)); }
  return out;
}
/* 옆 칸 경쟁사 표: 숫자마다 [이름, 기호, 지금, 1년 전, 분기, 한 줄] */
const versus = t => Object.fromEntries(Object.keys(METRIC).map(k => [k, suggest(t).map(([n, u, why]) => { const x = ROWS[u]?.length ? now(ROWS[u], k) : null; return x && [n, u, show(k, x.v, Q.co[u].cur), x.was == null ? '' : show(k, x.was, Q.co[u].cur), x.q, why]; }).filter(Boolean)]).filter(x => x[1].length));
// 분기 숫자가 한 해 넘게 멈춘 곳(옛 양식을 그만 쓴 외국 회사)은 옛 숫자를 지금 값처럼 보이지 않게 빼요
const NEWEST = Object.values(Q.co).map(v => v.q?.at(-1)?.[0] || '').sort().at(-1), OLD = (+NEWEST.slice(0, 4) - 1) + NEWEST.slice(4);
const fresh = t => { const v = Q.co[t]; if (!v?.q?.length) return !!v; return v.q.at(-1)[0] >= OLD; };
const ADVICE = /목표 ?주가|'매수'|매수 의견|투자 의견/;   // 남이 매긴 값과 사고팔라는 말은 보여 주지 않아요
const WEAK = /last10k|fourweekmba|lapaas|kucoin|finanznachrichten|letsdatascience/;   // 원문이 아닌 곳은 출처로 보여 주지 않아요
const dir = path.join(here, '..', 'public', 'co'); fs.rmSync(dir, {recursive: true, force: true}); fs.mkdirSync(dir, {recursive: true});
const put = (f, k, v) => { let s = JSON.stringify(v); for (const [a, b] of LATE[f.slice(0, -3)] || []) if (s.includes(a)) { s = s.split(a).join(b); fixed++; } else console.log('고침.json: 이제 없는 문장', f, a.slice(0, 50)); JSON.parse(s); fs.writeFileSync(path.join(dir, f), `(window.NOMON=window.NOMON||{})[${JSON.stringify(k)}]=${s};\n`); };
for (const t of ticks) {
  const co = D.co[t], P = D.products[t], C = D.chain[t], px = D.px[t] || {}, art = {};
  const cats = (P?.cats || []).map(c => ({k: c.k, items: c.items.filter(i => !ADVICE.test(i.tag || '')).map(i => i.specs?.some(r => ADVICE.test(r.join(' '))) ? {...i, specs: i.specs.filter(r => !ADVICE.test(r.join(' ')))} : i).map(i0 => {
    const add = MORE[t]?.items?.[i0.name], i = {...i0, ...add}; if (add) more++;
    const own = X3.map[t]?.[i.name];
    if (own) i.art = own; else if (i.art && i.art !== 'none' && !X3.art[i.art]) { i.art = 'none'; dropped++; }   // 옛 납작한 아이콘은 쓰지 않아요. 새로 그릴 때까지 비워 둬요
    if (X3.art[i.art]) used3++;
    if (i.art && i.art !== 'none') art[i.art] = ART[i.art] || ART.chip || '';
    return px[i.name] ? {...i, px: px[i.name]} : i;
  })}));
  put(t + '.js', t, {t, n: name(t), kr: isKr(t) ? 1 : 0, cat: co.cat, tag: co.tag || '', one: INTRO[t]?.one || co.one || '', intro: INTRO[t] ? {sum: INTRO[t].sum, sec: INTRO[t].sec.map(s => ({h: s.h, k: s.k, rows: s.rows, time: s.time, riv: s.riv.map(link), mix: s.mix, out: s.out, note: s.note, ...(s.rows.length + s.time.length + s.riv.length ? {} : {p: s.p})}))} : null, mkt: co.mkt || '', priv: co.form === '비상장' ? 1 : 0, stated: co.stated || [],
    does: (co.does || []).map(x => { const i = x.indexOf(': '); return i > 0 && i <= 30 ? [x.slice(0, i), x.slice(i + 2)] : [x, '']; }),
    money: co.money || '', chain: (co.chain || '').trim(), role: C?.role || '', lab: C?.lab?.length === 2 ? C.lab : ['사 오는 곳', '파는 곳'],
    up: [...(C?.up || []).map(link), ...(BACK.up[t] || [])], down: [...(C?.down || []).map(link), ...(BACK.down[t] || [])], rel: (co.rel || []).filter(isCo).map(r => [name(r), r, '', isKr(r) ? 1 : 0]), peers: suggest(t),
    asof: MORE[t]?.asof || P?.asof || '', src: [...(INTRO[t]?.src || []), ...(MORE[t]?.src || []), ...(P?.src || [])].filter(s => /^https:\/\//.test(s[1] || '') && !WEAK.test(s[1])).filter((s, i, a) => a.findIndex(x => x[1] === s[1]) === i), gen: P?.gen || null, cats, art,
    q: fresh(t) ? Q.co[t] : null, f: fresh(t) && (F.co[t] || []).length ? ROWS[t] : null, vs: versus(t), inv: INVEST[t] || null, ...(fs.existsSync(path.join(here, 'figs', t + '.json')) ? {fig: JSON.parse(fs.readFileSync(path.join(here, 'figs', t + '.json'), 'utf8'))} : {}), news: (D.news[t] || []).slice(0, 8)});
}
/* 비교와 관심 회사, Pro 회사 찾기가 읽는 표. 회사 화면과 같은 ROWS 에서 셈해요. m = [매출, 본업 이익, 순이익, 최근 네 분기 매출] */
{ const CN = {KRW: '원', USD: '달러', EUR: '유로', JPY: '엔', GBP: '파운드', CAD: '캐나다달러', TWD: '대만달러', CNY: '위안', NOK: '크로네', SEK: '크로나', DKK: '덴마크 크로네', CHF: '프랑'}, NOV = '밝히지 않음', NOQ = '노몬에 아직 없음';
  const labels = ['분야', '하는 일', '돈은 어디서 버나', '최근 분기', '매출', '영업이익', '영업이익률 계산값', '순이익', '매출, 1년 전 같은 분기 대비 계산값', '최근 4개 분기 매출 합 계산값', '사 오는 곳', '파는 곳', '정리된 제품'], co = {};
  const names = L => { const s = [...new Set((L || []).map(r => r[0]))]; return s.length ? s.slice(0, 8).join(', ') + (s.length > 8 ? ` 외 ${s.length - 8}곳` : '') : '아직 적지 않았어요'; };
  for (const t of ticks) { const c = D.co[t], cur = CN[Q.co[t]?.cur] || Q.co[t]?.cur || '', R = fresh(t) ? ROWS[t] : [], i = R.length - 1, r = R[i];
    const won = (v, e = NOV) => v == null ? (r ? e : NOQ) : `${v < 0 ? '−' : ''}${Math.round(Math.abs(v) / 1e8).toLocaleString('en-US')} 억 ${cur}`, pc = (v, sg) => v == null || !isFinite(v) ? (r ? NOV : NOQ) : `${v < 0 ? '−' : sg ? '+' : ''}${Math.abs(v).toFixed(1)}%`;
    const f4 = r && i >= 3 ? R.slice(i - 3, i + 1) : null, idx = k => +k.slice(0, 4) * 4 + +k[5], s4 = f4 && idx(f4[3][0]) - idx(f4[0][0]) === 3 && f4.every(x => x[1] != null) ? f4.reduce((a, x) => a + x[1], 0) : null;
    const y = r && R.find(x => x[0] === `${+r[0].slice(0, 4) - 1}${r[0].slice(4)}`), C = D.chain[t];
    co[t] = {n: name(t), cur, m: [r?.[1] ?? null, r?.[2] ?? null, r?.[3] ?? null, s4], r: [c.cat + (c.tag ? ' · ' + c.tag : ''), INTRO[t]?.one || c.one || '', c.money || '', r ? `${r[0].slice(0, 4)} ${r[0][5]}분기` : NOQ, won(r?.[1]), won(r?.[2]), pc(r?.[1] > 0 && r[2] != null ? r[2] / r[1] * 100 : null), won(r?.[3]), y?.[1] > 0 && r[1] != null ? pc((r[1] / y[1] - 1) * 100, 1) : r ? (r[1] == null ? NOV : '1년 전 값 없음') : NOQ, won(s4, r && r[1] == null ? NOV : '네 분기가 다 없음'), names([...(C?.up || []), ...(BACK.up[t] || [])]), names([...(C?.down || []), ...(BACK.down[t] || [])]), `${(D.products[t]?.cats || []).reduce((a, k) => a + k.items.length, 0)}개`]}; }
  fs.writeFileSync(path.join(here, '..', 'src', 'vsall.json'), JSON.stringify({labels, co})); }
fs.writeFileSync(path.join(here, '..', 'src', 'coindex.json'), JSON.stringify(ticks.map(t => [t, name(t), D.co[t].cat, isKr(t) ? 1 : 0, D.co[t].tag || ''])));
for (const [t, m] of Object.entries(X3.map)) for (const n of Object.keys(m)) if (!D.products[t]?.cats.some(c => c.items.some(i => i.name === n))) throw new Error(`${t} ${n}: 없는 제품 이름`);
for (const [t, m] of Object.entries(MORE)) for (const n of Object.keys(m.items || {})) if (!D.products[t]?.cats.some(c => c.items.some(i => i.name === n))) throw new Error(`${t} ${n}: 없는 제품 이름`);
if (process.env.BACK) for (const k of ['up', 'down']) for (const [t, l] of Object.entries(BACK[k])) for (const r of l) console.log(k, name(t), '<-', r[0], '|', r[2]);
console.log(`이어 붙인 거래 ${Object.values(BACK).flatMap(o => Object.values(o)).flat().length}개, 회사 ${ticks.length}곳, 보강 ${more}개, 입체 도면 ${used3}개, 뺀 아이콘 ${dropped}개`);
