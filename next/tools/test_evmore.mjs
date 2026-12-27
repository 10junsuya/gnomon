// 공시 본문에서 읽은 것(src/evmore.json)이 말이 되나. node tools/test_evmore.mjs   만드는 곳: tools/evmore.py
import fs from 'fs'; import {buyerOf, suerOf, isPref, goneOf, isExt, factOf, termOf, spanSay} from '../src/evmore.js';
const M = JSON.parse(fs.readFileSync(new URL('../src/evmore.json', import.meta.url))); let n = 0; const bad = [], T = (w, c) => { n++; if (!c) bad.push(w); };
for (const [no, z] of Object.entries(M.own)) { const b = buyerOf(no); T(`${no} 새 최대주주 이름 ${b.w}`, !M.own[no][0] || b.w.length > 1 && !/변경 ?예정|주식회사|^\d/.test(b.w)); T(`${no} 날`, !b.d || /^20\d{6}$/.test(b.d)); }
for (const no of Object.keys(M.suer)) { const w = suerOf(no); T(`${no} 낸 쪽 ${w}`, w.length <= 40 && !/원고|신청인|\|/.test(w)); }
for (const [no, s] of Object.entries(M.say)) { T(`${no} 말투 ${s.slice(0, 40)}`, /(?:요|다|함|음|임)$/.test(s) && !/규정 제\d|다음과 같/.test(s)); T(`${no} 숫자`, !/못 미친 날/.test(s) || /\d+거래일 이어졌어요/.test(s)); }
for (const z of Object.values(M.term)) T('기간', z[0] >= 2 && z[0] <= 480);
T('디에스케이 계약 해제', /해제/.test(buyerOf('20261112901040')?.br || '')); T('커피스미스 일부 해지는 깨진 것이 아니다', Object.keys(M.own).every(k => !/일부 양수인/.test(buyerOf(k).br)));
T('영원무역 SCOTT 만기 연장', isExt('20261211801243')); T('240개월', spanSay(240) === '20년');
T('없어진 보증', Object.keys(M.gone).every(goneOf)); T('우선주', Object.keys(M.pref).every(isPref)); T('빈 번호', !factOf('0') && !termOf({no: '0'}));
console.log('공시 본문', n, '떨어짐', bad.length); bad.slice(0, 12).forEach(b => console.log('  ', b)); process.exit(bad.length ? 1 : 0);
