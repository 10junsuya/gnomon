// 회사 찾기 자료를 앱과 똑같이 읽는다. 시험이나 채점은 이것만 부르면 된다: import {X} from './seek_load.mjs'; parse(문장, X) → askify(읽은 것, 문장, X)
// X.W.tx(사업보고서 글, findt.js)와 X.table 이 없으면 글에서 찾기와 0곳일 때의 되묻기가 돌지 않는다
import fs from 'fs';
const here = new URL('.', import.meta.url).pathname, rd = f => { const s = fs.readFileSync(`${here}../public/${f}`, 'utf8'); return JSON.parse(s.slice(s.indexOf('{'), s.lastIndexOf('}') + 1)); };
const div = (a, b) => (a == null || !(b > 0) ? null : a / b * 100), table = (P, t) => { const c = P.co[t], out = {}; c[7].forEach((r, i) => { const z = {}; P.cols.forEach((k, j) => { z[k] = r ? r[j] : null; }); z.opm = div(z.op, z.rev); z.gpm = z.gp > z.rev || z.gp === z.rev && !(z.cogs > 0) ? null : div(z.gp, z.rev); z.debt = div(z.liab, z.eq); z.roe = z.ni == null || !(z.eq > 0) || Math.abs(z.ni - z.op * (z.op > 0 ? .78 : 1)) > .1 * z.eq && z.op != null ? null : z.ni / z.eq * 400; z.invd = z.cogs > 0 && z.inv != null ? z.inv / z.cogs * 91 : null; z.ard = z.rev > 0 && z.ar != null ? z.ar / z.rev * 91 : null; z.fcf = z.cfo != null && z.capex != null ? z.cfo - z.capex : null; out[P.Q[c[6] + i]] = z; }); return out; };
export const X = {P: rd('prokr.js'), F: rd('find.js'), W: Object.assign(rd('findw.js'), {pr: rd('findp.js'), tx: rd('findt.js')}), table};
/* 갚을 빚과 바로 쓸 돈(owe.js), 지금 상태. 앱은 ProCo.jsx 와 ProSeek.jsx 가 같은 것을 붙인다 */
{ const {stateMap} = await import('../src/proseekst.js'), {stateOf} = await import('../src/prostate.js'); X.P.dt = rd('owe.js').co; X.F.st = stateMap(X.P, stateOf); }
