// 순이익 까닭의 이름(src/nicname.js) 시험, 모든 회사: 방향이 맞나, 금액이 자료와 같은가, 해요와 습니다가 같은 숫자인가, 회계 이름이 풀렸나.  쓰는 법: node tools/test_nicname.mjs
import fs from 'fs'; import {fair} from '../src/proniask.js'; import {gist} from '../src/protidy.js'; globalThis.window = globalThis; const {niName, niFrom, easy, unOf, thOf} = await import('../src/nicname.js'), D = new URL('../public/jb/', import.meta.url);
let n = 0; const bad = [], C = {}, T = (t, w, c) => { n++; if (!c) bad.push([t, w]); }, nums = s => (s.match(/[\d,.]+(?:조|억|만)?/g) || []).filter(x => /\d/.test(x)).map(x => x.replace(/\.$/, '')).join(' ');
for (const f of fs.readdirSync(D)) {
  if (!/^\d[0-9A-Z]{5}\.js$/.test(f)) continue; (0, eval)(fs.readFileSync(new URL(f, D), 'utf8')); const t = f.slice(0, -3), J = PROJB?.[t]; delete PROJB[t]; if (!J?.niw?.g || !J.head?.ni || !J.head.op) continue;
  const r = {op: J.head.op[0], ni: J.head.ni[0]}, y = {op: J.head.op[1], ni: J.head.ni[1]}, z = niName(J.niw, r, y); C[z?.k || '없음'] = (C[z?.k || '없음'] || 0) + 1; if (!z) continue; const up = r.ni > y.ni;
  T(t, `방향: ${z.say}`, z.d * z.T > 0 && z.T > 0 === up); T(t, `늘린, 줄인: ${z.say}`, r.ni < 0 && y.ni < 0 ? z.say.includes(up ? '줄인' : '키운') : z.say.includes(up ? '늘린' : '줄인')); T(t, `몫이 작다: ${z.say}`, Math.abs(z.d) >= Math.abs(z.T) * .35);
  T(t, `두 말투의 숫자: ${z.say} / ${z.da}`, nums(z.say) === nums(z.da) && nums(niFrom(r, y)) === nums(niFrom(r, y, 1))); T(t, `빈 값: ${z.say}`, !/undefined|NaN|null|\s\s/.test(z.say + z.da + niFrom(r, y) + niFrom(r, y, 1)));
  { const M = Math.max(...[['op', r.op, y.op], ...J.niw.g].map(g => ((g[1] - g[2]) * z.T > 0 ? Math.abs(g[1] - g[2]) : 0))); T(t, `더 큰 묶음이 있음: ${z.say} (${M.toFixed(0)}억)`, Math.abs(z.d) >= M * .5 - .1 && (!['eq', 'tax', 'stop'].includes(z.k) || Math.abs(z.d) >= M - .2)); }
  if (!fair(J.niw, z)) { C['하나만 꼽지 않음'] = (C['하나만 꼽지 않음'] || 0) + 1; T(t, `메우는 짝의 하나만 까닭으로: ${z.say}`, !gist(r, y, [], null, J.niw).includes(z.say)); }
  if (z.k === 'item') T(t, `자료에 없는 줄: ${z.raw}`, J.niw.th.some(i => i[1] === z.raw)); if (['item', 'fx', 'eq'].includes(z.k)) { T(t, `못 읽은 줄이 큼: ${z.say} (${unOf(J.niw)})`, unOf(J.niw) <= Math.abs(z.d) * .5); T(t, `더 큰 항목이 있음: ${z.say}`, !thOf(J.niw).some(i => i.d * z.T > 0 && Math.abs(i.d) > Math.abs(z.d) + .01)); } T(t, `묶음 이름만: ${z.say}`, z.k === 'grp' || !/^(?:기타|금융)(?:손익|수익|비용)$/.test(z.n));
}
for (const [a, v, b] of [['종속기업투자주식처분손실', -585, '자회사를 판 손실'], ['유형자산손상차손', -5, '공장과 설비의 값을 깎은 손실'], ['이자비용', -5, '빚의 이자'], ['모르는이름', 5, '모르는이름']]) T('이름', `${a} → ${easy(a, v)}`, easy(a, v) === b);
console.log('까닭 이름', n, '떨어짐', bad.length, JSON.stringify(C)); bad.slice(0, 25).forEach(b => console.log(...b)); process.exit(bad.length ? 1 : 0);
