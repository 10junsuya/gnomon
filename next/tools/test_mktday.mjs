// 다가오는 날(src/mktday.js) 시험, 모든 회사: 지난 날이 없나, 정리매매가 빠지지 않나, 개요의 한 줄이 비지 않나.  쓰는 법: node tools/test_mktday.mjs
import fs from 'fs'; globalThis.window = globalThis; const m = await import('../src/mktday.js'), M = JSON.parse(fs.readFileSync(new URL('../src/mktdate.json', import.meta.url))), D = new URL('../public/evx/', import.meta.url); (0, eval)(fs.readFileSync(new URL('../public/prokr.js', import.meta.url), 'utf8'));
let n = 0, day = 0, rep = 0; const bad = [], T = (t, w, c) => { n++; if (!c) bad.push([t, w]); }, real = d => { const x = new Date(Date.UTC(+d.slice(0, 4), +d.slice(4, 6) - 1, +d.slice(6, 8))); return x.toISOString().slice(0, 10).replace(/-/g, '') === d; };
for (const t of Object.keys(PROKR.co)) {
  let X = []; const f = new URL(`${t}.js`, D); if (fs.existsSync(f)) { (0, eval)(fs.readFileSync(f, 'utf8')); const v = PROEVX[t]; X = Array.isArray(v) ? v : v?.x || v?.i || []; delete PROEVX[t]; }
  const L = m.comeOf(t, X), z = m.firstDay(t, X, PROKR.co[t]); T(t, '날짜 차례', L.every((x, i) => !i || L[i - 1].d <= x.d)); for (const x of L) { T(t, `지난 날 ${x.d}`, (x.z || x.d) >= m.ASOF); T(t, `없는 날 ${x.d}`, real(x.d)); T(t, `이름 없음 ${x.k}`, !!x.w); }
  T(t, '다가오는 날 줄이 없다', !!z?.s && !/undefined|NaN/.test(z.s)); if (z?.id === 'due') rep++; else day++;
  if (m.liqOf(t)) T(t, `정리매매가 먼저가 아니다: ${z.s}`, /정리매매/.test(z.s));
}
for (const [t, v] of Object.entries(M.up)) T(t, '회사 목록에 없다', !!PROKR.co[t] || v.every(x => x[0] !== 'liq')); for (const [k, s] of Object.entries(M.no)) T(k, `문장: ${s}`, /요\.?$/.test(s) && !/undefined|\(\s*\)/.test(s));
T('002410', '범양건영 정리매매 12월 28일부터 1월 7일', m.liqOf('002410')?.d !== undefined && (M.asof !== '20261224' || (m.liqOf('002410').d === '20261228' && m.liqOf('002410').z === '20270107')));
console.log('다가오는 날', n, '떨어짐', bad.length, `| 공시로 정한 날 ${day}곳, 보고서 내는 날 ${rep}곳, 거래소 문장 ${Object.keys(M.no).length}`); bad.slice(0, 25).forEach(b => console.log(...b)); process.exit(bad.length ? 1 : 0);
