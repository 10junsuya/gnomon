// 멈춤, 개선기간, 판결 표(src/nowbig.json)와 말(src/nowbig.js). node tools/test_nowbig.mjs
import fs from 'fs'; import {stops, nowStops, impOf, verdict, shutAt, stateNow, ASOF} from '../src/nowbig.js'; const J = JSON.parse(fs.readFileSync(new URL('../src/nowbig.json', import.meta.url), 'utf8')), bad = [], n = {}; const ok = (c, ...m) => { n.a = (n.a || 0) + 1; c || bad.push(m); };
for (const [c, o] of Object.entries(J.co)) {
  for (const x of stops(c)) { n[x.st] = (n[x.st] || 0) + 1; for (const s of [x.s, x.say]) ok(!/undefined|NaN|null|\s{2}|\. \.|\(\)/.test(s) && s.length < 260, c, s); ok(!/니다/.test(x.s), c, x.s); ok(!x.e || !x.f || x.e >= x.f, c, '끝이 시작보다 앞'); ok(x.st !== 'now' || x.f <= ASOF, c, '아직인데 지금'); ok(x.st !== 'past' || x.part || (x.re || x.e) <= ASOF, c, '안 끝났는데 끝남'); ok(x.p == null || x.p > 0 && x.p <= 101, c, x.p); }
  const z = impOf(c); if (z) { n.imp = (n.imp || 0) + 1; ok(z.e >= J.asof && /까지/.test(z.s) && z.q.replace(/\s/g, '').includes(`${+z.e.slice(4, 6)}`), c, z.s); }
  for (const no in o.law || {}) { n.law = (n.law || 0) + 1; ok(verdict(no).length > 5, c, no); } }
/* 눈으로 원문을 읽고 확인한 곳 */
const at = (c, st, r) => ok(stops(c).some(x => x.st === st && r.test(x.s)), c, st, r, stops(c).map(x => [x.st, x.s]));
at('000080', 'now', /익산공장 생산을 10월 16일에 끝냈어요.*1\.7%/); at('015890', 'now', /예미공장.*2025년 9월 8일부터.*2027년 2월 5일.*6\.4%/); at('205100', 'past', /7월 15일부터 8월 29일까지.*지금은 끝났어요.*27%/); at('079550', 'held', /법원이 판결이 날 때까지/); at('002990', 'held', /법원/); at('372910', 'now', /11월 27일부터 2027년 2월 26일/); at('127120', 'next', /2027년 1월 17일/); at('005380', 'past', /파업으로/);
ok(!stops('006360').length, '006360 처분이 취소된 GS건설'); ok(impOf('143210')?.e === '20270803' && /의견거절/.test(impOf('143210').s), '143210', impOf('143210')); ok(/각하/.test(verdict('20261221800') || Object.keys(J.co['002990'].law).map(k => verdict(k)).join()), '금호건설 각하');
ok(/끝냄/.test(shutAt('000080', '익산공장')) && !shutAt('000080', '전주공장') && /멈춤/.test(shutAt('015890', '예미공장')), '가동률 옆 말'); ok(stateNow({f: '20990101'}) === 'next' && stateNow({held: 1, f: '20200101'}) === 'held', '때');
console.log('멈춤과 판결', n, '떨어짐', bad.length); bad.slice(0, 12).forEach(b => console.log(...b)); process.exit(bad.length ? 1 : 0);
