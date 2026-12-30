// 큰 공시(src/topev.js)를 모든 회사에서: 말이 깨지지 않았나, 끝난 일이나 없어진 보증이 없나, "찾지 못했어요"라고 한 곳에 정말 5% 넘는 일이 없나. node tools/test_topev.mjs
import fs from 'fs'; import {topEv, sizeOf, ASOF, NONE} from '../src/topev.js'; import {alive} from '../src/live.js'; import {goneOf} from '../src/evmore.js';
globalThis.window = globalThis; const R = f => (0, eval)(fs.readFileSync(new URL('../public/' + f, import.meta.url), 'utf8')); R('prokr.js'); const P = globalThis.PROKR; let n = 0, none = 0, miss = 0; const bad = [], C = {}, T = (w, c) => { n++; if (!c) bad.push(w); };
const NO = /호재|악재|추천|목표주가|전망돼|오를 것|내릴 것/;
for (const t of Object.keys(P.co)) {
  let X = []; try { R(`evx/${t}.js`); X = globalThis.PROEVX[t].i; delete globalThis.PROEVX[t]; } catch { continue; } const L = topEv(P, t, X), nm = P.co[t][0];
  for (const x of L) { C[x.ty] = (C[x.ty] || 0) + 1; const s = x.s;
    T(`${nm} 깨진 말 ${s}`, !/undefined|NaN|null|  |\(\)|\.\.|을를/.test(s)); T(`${nm} 끝맺음 ${s}`, /요(?:\(.*\))?\.$/.test(s)); T(`${nm} 권하는 말 ${s}`, !NO.test(s));
    if (x.i && !x.off) { T(`${nm} 끝난 일 ${s}`, x.rid || alive(x.no)); T(`${nm} 없어진 보증 ${s}`, x.ty !== 'guar' || !goneOf(x.no) && !(x.i.end && x.i.end <= ASOF && !/^채무 인수/.test(x.i.t) /* 떠안은 날이지 끝난 날이 아니다 */)); T(`${nm} 자회사의 일 ${s}`, !x.i.sub || /자회사/.test(s)); }
    T(`${nm} 30분 거래정지가 큰 공시 ${s}`, !/거래정지, 단일판매/.test(s)); const u = /모두 .*쓸 돈/.test(s); T(`${nm} 한도를 빚이라 함`, !(x.ty === 'loan' && /한도/.test(s) && !/한도를|아직 빌리지 않은 한도도 들어 있다고/.test(s))); void u; }
  if (!L.length) { none++; const Z = sizeOf(P, t); for (const i of X) { const f = String(i.old || '').length === 8 ? i.old : i.d, k = ['con', 'paid', 'cb', 'coco', 'ma', 'sell', 'inv', 'guar', 'loan', 'cbback', 'merge', 'own'].includes(i.ty); if (k && !i.off && !i.u && f >= '20260701' && alive(i.no) && !goneOf(i.no) && i.old !== 1 && !/철회|취소/.test(i.t) && !(i.end && i.end <= ASOF) && (i.ty === 'merge' || i.ty === 'own' || Z.eq && i.amt / 1e8 / Z.eq >= .05)) { miss++; bad.push(`${nm} 찾지 못했다고 했는데 있음: ${i.d} ${i.t}`); } } }
}
T('찾지 못했어요는 본 것만 말한다', /합병이나 최대주주 변경/.test(NONE) && /매출의 5%를 넘는 계약/.test(NONE) && /자기자본의 5%를 넘는/.test(NONE));
console.log('큰 공시', n, '떨어짐', bad.length, '| 없는 곳', none, '그 가운데 놓친 것', miss, JSON.stringify(C)); bad.slice(0, 14).forEach(b => console.log('  ', b.slice(0, 220))); process.exit(bad.length ? 1 : 0);
