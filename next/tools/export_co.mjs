// 앱 자료(aleph.html 에 이미 합쳐진 회사 · 제품 · 실적 · 그림)를 새 화면용으로 회사마다 파일 하나씩 나눠요.
// 쓰는 법: node next/tools/export_co.mjs   (먼저 scripts/build_aleph.py 를 돌려 두기)
import fs from 'node:fs'; import path from 'node:path'; import vm from 'node:vm'; import {fileURLToPath} from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), root = path.join(here, '..', '..');
const html = fs.readFileSync(path.join(root, 'aleph.html'), 'utf8');
const json = id => JSON.parse(new RegExp(`<script type="application/json" id="${id}">([\\s\\S]*?)</script>`).exec(html)[1]);
const D = json('d-co'), Q = json('d-q'), NAMES = json('d-names');
const a = html.indexOf('const ART = '), b = html.indexOf('const D = JSON.parse', a);
const ctx = vm.createContext({}); vm.runInContext(html.slice(a, b).replace('const ART', 'var ART'), ctx, {timeout: 20000});
const X3 = JSON.parse(fs.readFileSync(path.join(here, 'art3d.json'), 'utf8'));   // 실제 모양과 비율로 다시 그린 입체 도면
const ART = {...ctx.ART, ...X3.art};
const SYMBOL = new Set(['chart', 'doc', 'brief', 'globe']);   // 제품이 아닌 항목에 붙던 아이콘은 새 화면에서 빼요
const MORE = JSON.parse(fs.readFileSync(path.join(here, 'detail.json'), 'utf8'));   // 새 앱에서 더 채운 제원과 출처
const PAGES = JSON.parse(fs.readFileSync(path.join(here, 'pages.json'), 'utf8'));   // 탭 구성부터 새로 쓴 회사
for (const t of Object.keys(PAGES)) { delete MORE[t]; if (X3.map[t]) { const now = new Set(PAGES[t].cats.flatMap(c => c.items.map(i => i.name))); for (const n of Object.keys(X3.map[t])) if (!now.has(n)) delete X3.map[t][n]; } }   // 새로 쓴 회사는 옛 덧글과 옛 그림 이름을 안 써요
for (const [t, p] of Object.entries(PAGES)) { if (!D.co[t]) throw new Error('없는 회사 ' + t); D.products[t] = {...p, src: [...p.src, ...(p.keep ? D.products[t]?.src || [] : [])], gen: D.products[t]?.gen}; D.px[t] = {}; const C = D.chain[t] ||= {}; if (p.up) C.up = p.up; if (p.down) C.down = p.down; if (p.money) D.co[t].money = p.money; for (const c of p.cats) for (const i of c.items) if (i.art !== 'none' && !X3.art[i.art]) throw new Error(`${t} ${i.name}: 그림 없음 ${i.art}`); }
for (const [t, u] of [['GOOG', 'GOOGL']]) if (!D.products[t]) { D.products[t] = D.products[u]; D.px[t] = D.px[u]; D.chain[t] = D.chain[u]; D.co[t].chain ||= D.co[u].chain; }   // 같은 회사의 다른 주식
const INTRO = JSON.parse(fs.readFileSync(path.join(here, 'intro.json'), 'utf8'));   // 회사 소개 글 (tools/intro.py)
for (const t of Object.keys(INTRO)) if (!D.co[t]) throw new Error('없는 회사 ' + t);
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
function suggest(t) {   // 비교할 회사: 같은 분야 → 거래 상대 → 관련 회사
  const co = D.co[t], C = D.chain[t], out = [], seen = new Set([t]);
  const add = (u, why) => { if (isCo(u) && !seen.has(u) && out.length < 3) { seen.add(u); out.push([name(u), u, why, isKr(u) ? 1 : 0]); } };
  const same = ticks.filter(u => u !== t && D.co[u].cat === co.cat).sort((x, y) => last(y) - last(x));
  if (same[0]) add(same[0], `같은 분야 (${co.cat})`);
  if (C) for (const r of [...(C.up || []), ...(C.down || [])]) if (out.length < 2) add(r[1], r[2] ? `거래 상대 (${r[2]})` : '거래 상대');
  for (const r of co.rel || []) add(r, '관련 회사');
  return out;
}
const dir = path.join(here, '..', 'public', 'co'); fs.rmSync(dir, {recursive: true, force: true}); fs.mkdirSync(dir, {recursive: true});
const put = (f, k, v) => fs.writeFileSync(path.join(dir, f), `(window.NOMON=window.NOMON||{})[${JSON.stringify(k)}]=${JSON.stringify(v)};\n`);
for (const t of ticks) {
  const co = D.co[t], P = D.products[t], C = D.chain[t], px = D.px[t] || {}, art = {};
  const cats = (P?.cats || []).map(c => ({k: c.k, items: c.items.map(i0 => {
    const add = MORE[t]?.items?.[i0.name], i = {...i0, ...add}; if (add) more++;
    const own = X3.map[t]?.[i.name];
    if (own) i.art = own; else if (SYMBOL.has(i.art)) { i.art = 'none'; dropped++; }
    if (X3.art[i.art]) used3++;
    if (i.art && i.art !== 'none') art[i.art] = ART[i.art] || ART.chip || '';
    return px[i.name] ? {...i, px: px[i.name]} : i;
  })}));
  put(t + '.js', t, {t, n: name(t), kr: isKr(t) ? 1 : 0, cat: co.cat, tag: co.tag || '', one: INTRO[t]?.one || co.one || '', intro: INTRO[t] ? {sum: INTRO[t].sum, sec: INTRO[t].sec.map(s => ({h: s.h, k: s.k, rows: s.rows, time: s.time, riv: s.riv.map(link), mix: s.mix, out: s.out, note: s.note, ...(s.rows.length + s.time.length + s.riv.length ? {} : {p: s.p})}))} : null, mkt: co.mkt || '', priv: co.form === '비상장' ? 1 : 0, stated: co.stated || [],
    does: (co.does || []).map(x => { const i = x.indexOf(': '); return i > 0 && i <= 30 ? [x.slice(0, i), x.slice(i + 2)] : [x, '']; }),
    money: co.money || '', chain: (co.chain || '').trim(), role: C?.role || '', lab: C?.lab?.length === 2 ? C.lab : ['사 오는 곳', '파는 곳'],
    up: (C?.up || []).map(link), down: (C?.down || []).map(link), rel: (co.rel || []).filter(isCo).map(r => [name(r), r, '', isKr(r) ? 1 : 0]), peers: suggest(t),
    asof: MORE[t]?.asof || P?.asof || '', src: [...(INTRO[t]?.src || []), ...(MORE[t]?.src || []), ...(P?.src || [])].filter(s => /^https:\/\//.test(s[1] || '')), gen: P?.gen || null, cats, art,
    q: Q.co[t] || null, news: (D.news[t] || []).slice(0, 8)});
}
fs.writeFileSync(path.join(here, '..', 'src', 'coindex.json'), JSON.stringify(ticks.map(t => [t, name(t), D.co[t].cat, isKr(t) ? 1 : 0, D.co[t].tag || ''])));
for (const [t, m] of Object.entries(X3.map)) for (const n of Object.keys(m)) if (!D.products[t]?.cats.some(c => c.items.some(i => i.name === n))) throw new Error(`${t} ${n}: 없는 제품 이름`);
for (const [t, m] of Object.entries(MORE)) for (const n of Object.keys(m.items || {})) if (!D.products[t]?.cats.some(c => c.items.some(i => i.name === n))) throw new Error(`${t} ${n}: 없는 제품 이름`);
console.log(`회사 ${ticks.length}곳, 보강 ${more}개, 입체 도면 ${used3}개, 뺀 아이콘 ${dropped}개`);
