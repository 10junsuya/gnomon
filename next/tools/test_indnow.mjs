// 산업 화면(은행, 조선) 첫 칸의 말과 셈 시험: node tools/test_indnow.mjs [bank.js] [ship.js]
import fs from 'fs'; import assert from 'assert'; import {bankNow, shipNow, nonint, ccr, room, price, yoy, yrs} from '../src/proindnow.js';
const R = new URL('..', import.meta.url).pathname; globalThis.window = {}; for (const [i, f] of [[2, 'bank'], [3, 'ship']]) (0, eval)(fs.readFileSync(process.argv[i] || `${R}public/ind/${f}.js`, 'utf8')); const {bank: B, ship: S} = window.PROIND; let n = 0; const ok = (a, m) => { n++; assert.ok(a, m); };
/* 셈: 비이자이익은 손익계산서의 이자 아닌 줄을 더한 값과 같다 (BNK는 충당금 줄에 매각 손익이 섞여 조금 작다) */
for (const [t, m] of Object.entries(B.G)) for (const [p, j] of [['a', 1], ['p', 2]]) { const s = B.NB[t].reduce((k, x) => k + x[j], 0), v = nonint(m, p); ok(t === '138930' ? v - s > 0 && v - s < 1000 : Math.abs(v - s) < 3, `${m._} ${p} ${v} ${s}`); }
for (const m of Object.values(B.G)) for (const p of 'apbc') { const c = ccr(m, p); ok(c == null || c > .05 && c < 2.5, `${m._} 대손비용률 ${c}`); }
for (const [t, x] of Object.entries(B.TGT)) { const r = room(B.G[t], x); ok(r && x[0] >= 10 && x[0] <= 14 && B.L[x[1]][3].includes(String(x[0]).replace(/\.0$/, '')), t); }
/* 말: 앞일, 권유, 짐작이 없고 빈 숫자가 새지 않는다 */
const b = bankNow(B), s = shipNow(S, [['a', 10, 8], ['b', 5, 6], ['c', null, 3]]), all = [b, s].flatMap(o => [o.head, ...o.rows.map(r => r[1])]);
for (const t of all) { ok(!/NaN|undefined|null|Infinity/.test(t), t); ok(!/사세요|파세요|전망이에요|것 같아요|유망|추천|오를 거|내릴 거/.test(t), t); ok(/(요|요\.)$/.test(t), t); ok(!/어요었|었었|고고|,,|\.\./.test(t), t); }
/* 방향이 바뀌면 말도 바뀐다 */
const flip = structuredClone(B); for (const m of Object.values(flip.G)) for (const k of ['op', 'sga', 'prov', 'nii']) if (m[k]?.a && m[k]?.p) [m[k].a, m[k].p] = [m[k].p, m[k].a]; ok(/순이자이익 합계 .*줄었어요/.test(bankNow(flip).rows[0][1]) && /이자로 번 돈이 1년 전보다 [\d.]+% 줄고/.test(bankNow(flip).head), bankNow(flip).head);
const down = structuredClone(S); for (const k of ['hhi', 'shi', 'hwo', 'dhs']) down.Y[k].bk[1] = down.Y[k].bk[2] * 2; ok(/50\.0% 줄었고/.test(shipNow(down, []).head), shipNow(down, []).head);
ok(price(S, 'LNG', '1999') == null && yoy(5, 0) == null && yoy(5, -3) == null && yrs({bk: [0, 0, 300], rev: 75}) === 3, '작은 셈');
/* 글자: 두 화면의 그림 글자가 14px 아래로 내려가지 않는다. 메뉴는 아직 꺼져 있다 */
for (const f of ['ProIndBank', 'ProIndShip']) ok(!/fontSize: (?:[0-9]|1[0-3])\b/.test(fs.readFileSync(`${R}src/${f}.jsx`, 'utf8')), f);
ok(/font-size: 14px !important/.test(fs.readFileSync(`${R}src/proindnow.css`, 'utf8')), 'css');
console.log(`산업 첫 칸 시험 ${n}개 통과`);
