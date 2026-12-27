// 끝난 일 표(src/live.json, tools/live.py)의 시험, 모든 회사.  node tools/test_live.mjs
import fs from 'fs'; globalThis.window = globalThis; import L from '../src/live.json' with {type: 'json'}; import {overOf, alive, lawOf, ASOF} from '../src/live.js'; import {comeOf} from '../src/mktday.js';
const D = new URL('../public/evx/', import.meta.url), bad = []; let n = 0; const C = {앞날에서뺀것: 0, 해지뒤에도산신탁: 0}, T = (t, w, c) => { n++; if (!c) bad.push([t, w]); };
for (const f of fs.readdirSync(D)) {
  if (!/^\d[0-9A-Z]{5}\.js$/.test(f)) continue; (0, eval)(fs.readFileSync(new URL(f, D), 'utf8')); const t = f.slice(0, -3), X = PROEVX[t].i, N = Object.fromEntries(X.map(i => [i.no, i])); delete PROEVX[t];
  for (const x of comeOf(t, X)) if (x.i) T(t, `끝난 일을 앞날로: ${x.i.t} ${x.d}`, alive(x.no));
  for (const i of X) { const z = L.over[i.no]; if (!z) continue; const u = N[z[2]]; T(t, `끝냈다는 공시가 없음 ${z}`, !!u); if (!u) continue; T(t, `끝난 날이 시작보다 앞 ${i.d} ${z[1]}`, z[1] >= i.d); C.앞날에서뺀것 += i.end >= ASOF;
    if (z[0] === 'trust') T(t, `신탁과 해지의 금액이 다름 ${i.amt} ${u.amt}`, u.ty === 'unbuy' && (!i.amt || !u.amt || Math.abs(i.amt / u.amt - 1) < .01 || Math.abs(+(i.end || 0) - +u.d) < 1e4)); if (z[0] === 'con') T(t, '계약 해지 공시가 아님', u.ty === 'end'); if (z[0] === 'law') T(t, `소송 결과가 아님 ${u.t}`, u.ty === 'law' && /판결/.test(u.t)); if (z[0] === 'quit') T(t, `거둬들였다는 말이 없음 ${u.t}`, /철회/.test(u.t));
    const o = overOf(i.no); if (o) T(t, `문장 ${o.s}`, !/undefined|NaN|니다/.test(o.s) && !/요\./.test(o.say)); }
  /* 같은 금액의 신탁 해지 공시가 딱 하나 뒤에 있는데 살아 있다고 하지 않나. 같은 날 앞 신탁을 끝내고 새로 맺은 것은 뺀다 */
  for (const i of X) if (i.ty === 'buy' && /신탁/.test(i.t) && i.end >= ASOF && !i.off && alive(i.no) && !L.over[i.no]) { const U = X.filter(u => u.ty === 'unbuy' && u.d > i.d && u.amt === i.amt && (u.sub || '') === (i.sub || '') && !Object.values(L.over).some(z => z[2] === u.no)); C.해지뒤에도산신탁 += U.length > 0; T(t, `해지됐을 신탁 ${i.d} ${i.amt}`, !U.length); }
}
for (const [t, no, k] of [['004780', '20260527000416', 'trust'], ['018500', '20261019800661', 'law']]) T(t, `${no} 가 끝났어야 함`, overOf(no)?.k === k); T('018500', '거둬들인 소송', lawOf('20261019800661')?.st === 'drop');
console.log('끝난 일', n, '떨어짐', bad.length, JSON.stringify(C), ASOF); bad.slice(0, 25).forEach(b => console.log(...b)); process.exit(bad.length ? 1 : 0);
