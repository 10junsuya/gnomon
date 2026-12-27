// 공시 목록의 묶기(src/ProEvh.jsx 의 fold) 시험, 모든 회사: 묶어도 공시가 사라지거나 두 번 나오지 않나, 금액이 있는 공시와 정리매매 날짜를 묶음 안에 숨기지 않나, '지난번 본 뒤' 건수가 맞나
// IRENTRY=over.jsx IROUT=<폴더> npx vite build --config tools/irtest/vite.config.mjs  그다음  node tools/test_fold.mjs <폴더>/over.js
import fs from 'fs'; globalThis.window = globalThis; globalThis.localStorage = {getItem() { return null; }, setItem() {}}; globalThis.sessionStorage = globalThis.localStorage; globalThis.location = {search: '', hash: '', href: 'http://x/'}; globalThis.document = {head: {append() {}}, createElement: () => ({getContext: () => ({}), style: {}, append() {}, setAttribute() {}}), addEventListener() {}, documentElement: {dataset: {}, style: {}}}; globalThis.addEventListener ||= () => {};
const L = await import(process.argv[2]), PB = new URL('../public/evx/', import.meta.url), bad = []; let n = 0, g = 0, h = 0; const T = (t, w, c) => { n++; if (!c) bad.push([t, w]); };
for (const f of fs.readdirSync(PB)) {
  if (!/^\d[0-9A-Z]{5}\.js$/.test(f)) continue; (0, eval)(fs.readFileSync(new URL(f, PB), 'utf8')); const t = f.slice(0, -3), A = L.evEvery(t), nos = A.map(i => i.no); if (!A.length) continue;
  const Z = L.fold(t, A), out = Z.flatMap(z => (z.i ? [z.i.no] : z.g ? z.L.map(i => i.no) : [])); T(t, `공시 수 ${nos.length} → ${out.length}`, out.length === nos.length && new Set(out).size === new Set(nos).size);
  for (const z of Z) if (z.g) { g++; h += z.L.length; T(t, `셋이 안 되는 묶음 ${z.n}`, z.L.length > 2); T(t, `금액을 숨김 ${z.n}`, z.g.startsWith('perf') || z.L.every(i => !i.amt)); T(t, `이름 없음 ${z.g}`, !!z.n && !/undefined/.test(z.n)); }
  const all = Object.fromEntries(Z.filter(z => z.g).map(z => [z.g, true])), O = L.fold(t, A, all).filter(z => z.i).length; T(t, `모두 펴면 ${O}`, O === nos.length);
  const mid = [...A].map(i => i.d).sort()[A.length >> 1], B = L.fold(t, A, {}, '', mid).filter(z => z.bar); if (B[0]) T(t, `지난번 본 뒤 ${B[0].bar}`, /지난번 본 뒤 [1-9]\d*건/.test(B[0].bar));
}
console.log('공시 묶기', n, '떨어짐', bad.length, `| 묶음 ${g}개에 공시 ${h}건`); bad.slice(0, 20).forEach(b => console.log(...b)); process.exit(bad.length ? 1 : 0);
