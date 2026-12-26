// 화면이 말하면 안 되는 것 네 가지를 모든 회사에서 본다. node tools/test_guard.mjs <묶은파일>  (묶는 법은 test_ir.mjs 와 같고, table, yearOf, askList, script, jbOf, asAgo, parse, run, was, delta, vsm 을 내보낸다)
// ① 자본이 마이너스이거나 0에 가까운데 부채비율이나 ROE 가 나옴  ② 표가 비운 최근 1년 값을 질문, 대본, 개요가 말함  ③ 오늘에서 자회사 일에 표시가 없음  ④ 적자가 낀 회사에 '매출이 준 몫이 +'
import fs from 'fs'; import path from 'path'; import {fileURLToPath} from 'url';
globalThis.window = globalThis; globalThis.localStorage = {getItem() { return null; }, setItem() {}}; globalThis.sessionStorage = globalThis.localStorage; globalThis.location = {search: '', hash: '', href: 'http://x/'}; globalThis.document = {head: {append() {}}, createElement() { return {getContext() { return new Proxy({}, {get: () => () => ({width: 0, data: []})}); }, style: {}}; }, querySelector() { return null; }, addEventListener() {}, documentElement: {dataset: {}, classList: {add() {}}}};
const PB = path.join(path.dirname(fileURLToPath(import.meta.url)), '../public/'), run = f => fs.existsSync(PB + f) && (0, eval)(fs.readFileSync(PB + f, 'utf8')); ['prokr.js', 'below.js', 'find.js', 'findw.js', 'findp.js', 'today.js'].forEach(run); const P = globalThis.PROKR, L = await import(path.resolve(process.argv[2])); P.peer ??= {};
const ld = (d, g, c) => { run(`${d}/${c}.js`); return globalThis[g]?.[c]; }, all = Object.keys(P.co).filter(c => P.co[c][7]), H = '2026Q3', bad = [], n = {}, T = (k, c, w) => { n[k] = (n[k] || 0) + 1; if (!c) bad.push([k, w]); };
const raw4 = (D, k) => { const v = ['2025Q4', '2026Q1', '2026Q2', H].map(q => D[q]?.[k]); return v.some(x => x == null) ? null : v.reduce((a, b) => a + b, 0); }, eok = v => { const a = Math.round(Math.abs(v)); return a >= 1e4 ? [`${Math.floor(a / 1e4)}조`, `${(a / 1e4).toFixed(2)}조`, `${(a / 1e4).toFixed(1)}조`] : [`${a.toLocaleString('en-US')}억`]; };
const NMS = {rev: /매출(?!채권|원가)/, op: /영업 ?(이익|손실)/, ni: /순(이익|손실)/};
for (const c of all) {
  const nm = P.co[c][0], D = L.table(P, c), Y = L.yearOf(D, c, P.Q.slice(0, P.Q.indexOf(H) + 1), P);
  /* ① 손으로 다시: 자본이 자산의 1%가 안 되면 비어야 하고, 아니면 부채 ÷ 자본 */
  for (const [S, w] of [[D, 4], [Y, 1]]) for (const q in S) { const r = S[q], o = D[q]; if (!r || o?.eq == null || r.eq == null) continue; const no = r.eq <= 0 || r.assets > 0 && r.eq / r.assets < .01; T('①', no ? r.debt == null && r.roe == null : r.liab == null || Math.abs(r.debt - r.liab / r.eq * 100) < 1e-6, `${nm} ${q} 자본 ${r.eq} 부채비율 ${r.debt} ROE ${r.roe}`); }
  for (const k of ['debt', 'roe']) for (const m of [1, 4]) { const v = L.vsm.val(P, c, H, m, L.vsm.M.flatMap(x => x[1]).find(x => x[0] === k)), r = D[H]; if (r?.eq != null) T('① 비교', !(r.eq <= 0 || r.eq / r.assets < .01) || v == null, `${nm} ${k} ${v}`); }
  /* ② */
  const hid = ['rev', 'op', 'ni'].filter(k => raw4(D, k) != null && Y[H]?.[k] == null), f = ld('fact', 'PROFACT', c) || {}; ld('ask', 'PROASK', c); ld('jb', 'PROJB', c); ld('askai', 'PROASKAI', c);
  if (hid.length) {
    const d = L.asAgo(D, H), J = L.jbOf(c, H), txt = [...L.askList({P, t: c, D: d, f, C: null, LQ: H}).flatMap(x => [x.q, ...(x.ev || []).map(e => e.join(' '))]), ...L.script({P, t: c, D: d, f, LQ: H, J}).flatMap(x => [...x.s, ...x.n.map(z => z.join(' '))]), ...(J ? L.was.stale4 && L.news(J).flatMap(g => g.a.map(x => x.s)).filter(s => !L.was.stale4(P, c, s)) : []), ...L.delta.delta({P, t: c, D, X: null, one: null}).flatMap(g => g.a.map(x => x.s))];
    for (const s of txt) if (/최근 (1년|네 분기|4분기)/.test(s)) for (const k of hid) T('②', !(NMS[k].test(s) && (eok(raw4(D, k)).some(z => s.includes(z)) || /최근 1년 매출의|최근 1년을 더하면|최근 1년 순손실/.test(s) && NMS[k].test(s))), `${nm} ${k}: ${s.slice(0, 90)}`); else T('②', true);
    n['② 비운 회사'] = (n['② 비운 회사'] || 0) + 1;
  }
  /* ④ */
  const a = D[H], y = 'ago' in (a || {}) ? a.ago : D['2025Q3']; for (const g of L.delta.delta({P, t: c, D, X: null, one: null})) for (const x of g.a) { const m = /매출이 (는|준) 몫이 ([+−])/.exec(x.s); if (m) T('④', (m[1] === '는') === (m[2] === '+') && a.op > 0 && y.op > 0, `${nm} ${x.s.slice(0, 100)}`); else if (x.id === 'op' && a?.op < 0 && y?.op < 0) T('④ 손실', /영업손실이 .*(커졌어요|줄었어요|거의 같아요)/.test(x.s) && (z => (/거의 같아요/.test(z) || (/커졌어요/.test(z) ? a.op < y.op : a.op > y.op)) && !/몫이/.test(x.s))(x.s.split('어요')[0] + '어요'), `${nm} ${x.s}`); }
}
/* ③ */ const TD = globalThis.PROTODAY; for (const r of TD.r) if (r[4] & 1) T('③', (r[2] + r[0]) in (TD.sub || {}), `${P.co[r[0]]?.[0]} ${r[2]}`);
const twin = TD.r.filter(r => !(r[4] & 1) && r[6]?.[0]); for (const r of TD.r) if (r[4] & 1 && r[6]?.[0]) { const o = twin.find(x => x[1] === r[1] && x[3] === r[3] && x[6][0] === r[6][0] && x[0] !== r[0]); if (o) T('③ 이름', TD.sub[r[2] + r[0]] !== '', `${P.co[r[0]][0]} ↔ ${P.co[o[0]][0]}`); }
/* 찾기 */ const X = {P, F: globalThis.PROFIND, W: {...globalThis.PROFINDW, pr: globalThis.PROFINDP || {}}, table: (p, c) => L.asAgo(L.table(p, c), H)}, D0 = c => L.table(P, c)[H]; for (const s of ['부채비율이 가장 낮은 회사 10곳', '부채비율이 가장 높은 회사 10곳', 'ROE 15% 넘고 부채비율 50% 아래인 회사', 'ROE 가장 높은 회사 20곳']) for (const h of L.run(L.parse(s, X).c, X).hit) { const r = D0(h.code); T('① 찾기', r.eq > 0 && r.eq / r.assets >= .01, `${s}: ${P.co[h.code][0]}`); }
{ const got = L.run(L.parse('자본잠식 회사', X).c, X).hit.map(h => h.code).sort().join(), want = all.filter(c => D0(c)?.eq != null && D0(c).eq <= 0).sort().join(); T('① 자본잠식', got === want, `${got} / ${want}`); }
console.log(n, '떨어짐', bad.length); bad.slice(0, 30).forEach(b => console.log(...b)); process.exit(bad.length ? 1 : 0);
