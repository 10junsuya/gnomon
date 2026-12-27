// 예상 질문과 대본의 앞 문장이 "그 숫자가 그 말을 하나" 시험. 만든 코드의 셈을 믿지 않고, 화면에 나온 글만 보고 문장마다 재무 자료에서 다시 셈해 맞춘다.
// 아는 꼴이 아닌 문장이 나오면 그것도 틀림으로 친다. 새 문장을 만들면 여기에 맞추는 법을 같이 넣어야 한다.
// node tools/test_ir.mjs 묶은파일 [회사코드 ...]   묶은파일이 내보낼 것: table, asAgo, askList, script, jbOf, vsNear, vsPlace
import fs from 'fs'; import path from 'path'; import {fileURLToPath} from 'url';
globalThis.window = globalThis; globalThis.localStorage = {getItem() { return null; }, setItem() {}}; globalThis.sessionStorage = globalThis.localStorage; globalThis.location = {search: '', hash: '', href: 'http://x/'}; globalThis.document = {head: {append() {}}, createElement() { return {getContext() { return new Proxy({}, {get: () => () => ({width: 0, data: []})}); }, style: {}}; }, querySelector() { return null; }, addEventListener() {}, documentElement: {dataset: {}, classList: {add() {}}}}; globalThis.addEventListener = () => {};
export const PB = path.join(path.dirname(fileURLToPath(import.meta.url)), '../public/'), run = f => (0, eval)(fs.readFileSync(PB + f, 'utf8')); run('prokr.js'); run('below.js'); run('inside.js'); if (fs.existsSync(PB + 'askfit.js')) run('askfit.js'); for (const z of ['bigev.js', 'whyq.js']) if (fs.existsSync(PB + z)) run(z); export const P = globalThis.PROKR, L = await import(path.resolve(process.argv[2]));
export const ld = (d, g, c) => { const f = `${d}/${c}.js`; if (!fs.existsSync(PB + f)) return null; run(f); return globalThis[g][c]; };
import {crossed} from './dirck.mjs'; const SEEN = {n: 0};
const all = process.argv.length > 3 ? process.argv.slice(3) : Object.keys(P.co).filter(c => P.co[c][7]), Q = '2026Q3', ago = n => { const k = 2026 * 4 + 2 - n; return `${Math.floor(k / 4)}Q${k % 4 + 1}`; };
const A = '(−?(?:[\\d,]+조(?: [\\d,]+억)?|[\\d,.]+억|[\\d,]+만))(?: 원)?', PC = '(−?[\\d,.]+)%', N = '(\\d+)', num = s => +s.replace(/,/g, '').replace('−', '-');
/* '3조 6,376억' 을 [값, 반올림 폭] 으로, 억 원 단위 */
const amt = s => { const neg = s.startsWith('−'), t = s.replace('−', ''), m = /^(?:([\d,]+)조)?(?: ?([\d,.]+)억)?$|^([\d,]+)만$/.exec(t); if (!m) return [NaN, 0]; if (m[3]) return [(neg ? -1 : 1) * num(m[3]) / 1e4, 6e-5]; const v = (m[1] ? num(m[1]) * 1e4 : 0) + (m[2] ? num(m[2]) : 0), d = (m[2] || '').split('.')[1]?.length || 0; return [neg ? -v : v, .51 * 10 ** -d]; };
const is = (s, v) => { if (v == null) return false; const [a, e] = amt(s); return Math.abs(a - v) <= e + 1e-6; }, pc = (s, v) => v != null && Math.abs(num(s) - v) <= .0501, day = (s, v) => v != null && Math.abs(+s - v) <= .501;
const dir = (w, d) => (/늘|올랐|커|길|높|많/.test(w) ? d > 0 : /줄|내렸|작|짧|낮|적/.test(w) ? d < 0 : false);
/* 문장 꼴 → 맞는지. x = 회사의 숫자 */
/* 사업보고서의 같은 줄에 적힌 지난해 가동률 */
const factRate = (x, n, a) => (x.f?.make || []).some(m => n.replace(/[()]/g, ' ').split(/\s+/).filter(Boolean).every(w => m.t.replace(/[\s>()]/g, '').includes(w)) && [m.rate?.[x.f.y], m.cap?.[x.f.y] > 0 ? m.out?.[x.f.y] / m.cap[x.f.y] * 100 : null].some(v => v != null && Math.abs(v - +a) < .06));
/* 상황 장부 niw 의 맨 윗줄(순이익이 움직인 쪽으로 가장 크게 달라진 항목)과 이름, 금액, 방향이 맞나. gone 이면 1년 전 값과 견준다 */
const {tidyI} = await import('../src/proopw.js');
const NIROW = JSON.parse(fs.readFileSync(new URL('./nirow.json', import.meta.url), 'utf8'));
const NK = {환율: /환율|외화|외환|통화선/, 사채: /사채상환/, 파생: /파생/, 값: /평가/, 금융자산: /금융(자산|상품).*처분/, 지분: /기업.*처분/, 투자: /투자부동산/, 팔기로: /매각예정/, 땅: /유형자산/, 영업권: /영업권/, 무형: /무형/, 싸게: /염가/, 빚을: /채무면제/, 기부금: /기부금/, 소송: /소송/, 이자비용: /^이자비용$/};
export const nwOk = (t, n, a, same, gone) => ['1', '-1'].some(d => { const z = tidyI(globalThis.PROJB?.[t]?.niw?.i || []).filter(z => (z[1] - z[2]) * d > 0)[0]; if (!z || !Object.entries(NK).some(([k, r]) => n.includes(k) && r.test(z[0]))) return false; const loss = !/이익$/.test(n); return gone ? same(a, Math.abs(z[2])) && Math.abs(z[1]) < Math.abs(z[2]) * .05 && loss === z[2] < 0 : same(a, Math.abs(z[1])) && loss === z[1] < 0; });
import {insideBad, goneOk, inNi, insAny, hasItem, overOk} from './insideok.mjs';
/* 회사 쪽에 써 둔 까닭: 적은 도막이 그 글에 그대로 있어야 한다 */
const page = (t, s) => { const k = L.NIP[t]; if (!k) return false; let c = ''; try { c = fs.readFileSync(`${PB}co/${t}.js`, 'utf8'); } catch { return false; } return c.includes(k[2]) && k[0].includes(s) && (s.match(/\d[\d,]*억/g) || []).every(n => c.includes(n)); };
const invOk = (x, n, a, b, same) => { const L = (x.A?.e || []).filter(e => e[0] === 'inv' && !/합 ?계|재고자산$|총계/.test(e[1])), d = e => e[2] - e[3], z = L.find(e => e[1].replace(/\s*\([^)]*\)/g, '').trim() === n && is(a, e[3]) && is(b, e[2])); return !!z && L.every(e => d(e) <= d(z) + .06); };
const nowOk = (x, n, a, p, sep) => { const z = x.f?.now, c = s => String(s || '').replace(/\s|\([^)]*\)/g, ''); if (!z || !!sep !== !!z.sep) return false; const L = z.r.filter(r => r[3] > 0 && (c(r[1]) === c(n) || c(r[0].split(', ')[0] + r[1]) === c(n))), v = L.reduce((s, r) => s + r[3], 0), q = L.reduce((s, r) => s + r[4], 0); return [[v, q], ...L.map(r => [r[3], r[4]])].some(([v, q]) => is(a, v) && Math.abs(q - parseFloat(p)) <= .06); };
const R = [
  /* 올해 1~9월 제품 표(fact now): 그 이름의 줄을 원문 자료에서 더해 다시 셈한다 */
  [`^올해 1월부터 9월까지 (자회사를 뺀 )?매출의 ${PC}, ${A}이 (.+)에서 나왔습니다\\.$`, (x, sep, p, a, n) => { x.nl = n; return nowOk(x, n, a, p, sep); }],
  /* 그 줄의 원문에서 마지막 이름 뒤의 칸을 다시 읽는다: 맨 앞 칸에만 숫자가 있고 나머지는 비어 있어야 한다 */
  ['^같은 표의 지난해 칸은 비어 있습니다\\.$', x => { const r = (x.f?.now?.r || []).find(r => r[1] === x.nl); return !!r && r[6].split(' // ').every(s => /\|\s*(?:[-\d,.%()]+|)\s*(?:\|\s*(?:-|0|)\s*)+$/.test(s)) && /\d{2}[^|]*(?:\|\s*(?:-|0|)\s*)+$/m.test(r[6].split(' // ').sort((a, b) => (b.match(/\d/g) || []).length - (a.match(/\d/g) || []).length)[0]); }],
  [`^올해 1~9월에는 ${A}으로 (자회사를 뺀 )?매출의 ${PC}입니다\\.$`, (x, a, sep, p) => (x.f?.now?.r || []).some(r => nowOk(x, r[1], a, p, sep))],
  [`^가장 많이 는 것은 보고서에 ‘기타’로만 적은 재고로, 지난해 말 ${A}에서 ${A}이 됐습니다\\.$`, (x, a, b) => ['기타', '기타재고자산', '그 밖의 재고자산', '기타재고', '기타의재고자산'].some(n => invOk(x, n, a, b)) || (x.A?.e || []).some(e => e[0] === 'inv' && /^기타|그 ?밖/.test(e[1]) && is(a, e[3]) && is(b, e[2]))],
  [`^가장 많이 는 것은 (.+?)(?:으로|로), 지난해 말 ${A}에서 ${A}이 됐습니다\\.$`, (x, n, a, b) => invOk(x, n, a, b)],
  ['^((?:1년 전보다 손실이 커진 가장|달러 자산이|리가켐 새|외화로 적힌 돈을|환율로 337억 원,|교환사채에 붙은) .+)$', (x, s) => page(x.t, s)],
  /* 앱이 아는 까닭: 표의 원문 글이 이 회사 보고서에서 읽은 문장에 있어야 한다. 부문은 상황 장부의 줄과 같은 숫자여야 한다 */
  ['^회사는 분기보고서에서 (?:1~9월의 까닭으로|그 까닭으로) (.+)[을를] 들었습니다\\.$', (x, n) => { const k = L.KN[x.t], f = s => String(s).replace(/\s/g, ''), txt = ['whyai', 'jb'].map(d => { try { return fs.readFileSync(`${PB}${d}/${x.t}.js`, 'utf8'); } catch { return ''; } }).join(' '); return !!k && k[1] === n && f(txt).includes(f(k[2])); }],
  [`^(올해 1~9월에 )?매출이 가장 많이 (늘어난|줄어든) 곳은 (.+?)(?: 부문)?(?:으로|로), 1년 전 ${A}에서 ${A}[이가] 됐습니다\\.$`, (x, p, w, n, b, a) => !!x.J?.where.some(z => z.of === 'rev' && z.k === '부문' && (z.per !== '석달') === !!p && z.it?.some(i => i[0] === n && is(b, i[2]) && is(a, i[1]) && (w[0] === '늘') === i[1] > i[2]))],
  [`^(올해 1~9월에 )?이익이 가장 많이 (늘어난|줄어든) 곳은 (.+?)(?: 부문)?(?:으로|로), 1년 전 영업(이익|손실) ${A}에서 영업(이익|손실) ${A}[이가] 됐습니다\\.$`, (x, p, w, n, l0, b, l1, a) => !!x.J?.where.some(z => z.of === 'op' && z.k === '부문' && (z.per !== '석달') === !!p && z.it?.some(i => i[0] === n && is(b, Math.abs(i[2])) && is(a, Math.abs(i[1])) && (l0 === '손실') === i[2] < 0 && (l1 === '손실') === i[1] < 0 && (w[0] === '늘') === i[1] > i[2]))],
  [`^1년 전에는 (영업|순)(?:이익|손실)이 거의 없었는데 이번에는 (?:영업|순)(이익|손실) ${A}입니다\\.$`, (x, k, w, a) => { const f = k === '영업' ? 'op' : 'ni'; return Math.abs(x.y[f]) < .1 && is(a, Math.abs(x.q[f])) && (w === '손실') === x.q[f] < 0; }],
  /* 사람이 고른 주석 줄(tools/nirow.json): 원문 줄의 첫 칸(석 달)을 단위로 나눠 다시 셈한다 */
  [`^보고서에는 이번 석 달의 (.+) ${A}[이가] 적혀 있습니다\\.$`, (x, n, a) => (r => !!r && r[0] === n && is(a, Math.abs(num(r[4].split('|')[1].replace(/[()\s]/g, ''))) / {원: 1e8, 천원: 1e5, 백만원: 100}[r[3]]))(NIROW[x.t])],
  [`^상반기까지 잡았던 (.+) 가운데 ${A}을 이번에 되돌렸습니다\\.$`, (x, n, a) => (r => !!r && r[0] === n && /^[^|]*\| *\(/.test(r[4]) && is(a, num(r[4].split('|')[1].replace(/[()\s]/g, '')) / {원: 1e8, 천원: 1e5, 백만원: 100}[r[3]]))(NIROW[x.t])],
  [`^지급여력비율이 지난해 말 ${PC}에서 9월 말 ${PC}(?:으로|로) (올랐습니다|내렸습니다)\\.$`, (x, a, b, w) => (k => !!k && pc(b, k[0]) && pc(a, k[1]) && (w[0] === '올') === k[0] > k[1])(L.KICS[x.t])],
  [`^원칙대로 셈하면 ${PC}입니다\\.$`, (x, a) => pc(a, L.KICS[x.t]?.[3])],
  /* "그 안에서", "여기에는": 앞에서 말한 줄의 속인지 원문 줄로 다시 더한다 (tools/insideok.mjs). 앞 글은 test_inside 가 함께 본다 */
  ['^(그 안에서는 .+ 가장 큽니다|(?:기타손익|금융손익)을 모두 더해 보면 .+|그 안에서 1년 전보다 .+|(?:여기|기타손익|금융손익)에(?:는|도) .+)\\.$', (x, s) => ['기타손익', '금융손익'].some(g => ['', '모르는'].includes(insideBad(x.t, s + '.', g).slice(0, 3)) || / 달라진 것은 [^0-9]+입니다$/.test(s) || / 달라진 것은 땅, 건물, 설비를 판 \\S+입니다$/.test(s))],
  ['^거꾸로 (깎은|더한) 항목도 있어, 모두 더하면 그보다 작습니다\\.$', (x, w) => overOk(x.t, w)],
  ['^1년 전 (.+? 원)에서 이번 석 달 (.+? 원)(?:으로|로) 줄었습니다\\.$', (x, a, b) => insAny(x.t, a, b)],
  [`^이번 순이익에는 (.+?) ${A}도 들어 있습니다\\.$`, (x, n, a) => inNi(P, x.t, n, a)],
  [`^1년 전에는 (.+?) ${A}이 있었지만, 이번에는 거의 없습니다\\.$`, (x, n, a) => goneOk(x.t, n, a)],
  [`^(1년 전에는|이번에는) (.+?) ${A}[이가] 되돌아와 이익이 그만큼 (컸습니다|커졌습니다)\\.$`, (x, w, n, a) => { const i = w[0] === '1' ? 2 : 1, d = x.q.op - x.y.op; return (i === 2) === d < 0 && !!globalThis.PROJB?.[x.t]?.opw?.i.some(z => z[0].startsWith(n.slice(0, 4)) && z[i] < 0 && is(a, -z[i])); }],
  [`^영업(이익|손실)은 ${A}인데 순(이익|손실)은 거의 없습니다\\.$`, (x, k, a, w) => is(a, Math.abs(x.q.op)) && (k === '손실') === x.q.op < 0 && Math.abs(x.q.ni) < .01],
  ['^최근 1년 영업으로 오간 현금은 거의 없습니다\\.$', x => Math.abs(x.S('cfo')) < .01],
  [`^(?:영업)?손실은 1년 전 ${A}에서 ${A}(?:으로|로) (줄었습니다|커졌습니다)\\.$`, (x, a, b, w) => is(a, -x.y.op) && is(b, -x.q.op) && (w[0] === '줄') === x.q.op > x.y.op],
  [`^가진 현금은 ${A}이고, 최근 1년 영업으로 현금 ${A}[이가] 나갔습니다\\.$`, (x, a, b) => is(a, x.q.cash) && is(b, -x.S('cfo'))],
  [`^가진 현금은 ${A}이고, 단기와 장기 금융자산이 ${A} 더 있습니다\\.$`, (x, a, b) => is(a, x.q.cash) && is(b, globalThis.WHYQ.co[x.t].x.reduce((s, v) => s + v, 0))],
  [`^영업이익은 (?:1년 전과 거의 같은데|${A} (늘었고|늘었는데|줄었고|줄었는데)) 순이익은 ${A}에서 ${A}(?:으로|로) (늘었습니다|줄었습니다)\\.$`, (x, a, w, b, c, v) => (a == null ? Math.abs(x.q.op - x.y.op) < Math.abs(x.y.op) * .031 : is(a, Math.abs(x.q.op - x.y.op)) && w.startsWith('늘') === x.q.op > x.y.op && w.endsWith('고') === (w[0] === v[0])) && is(b, x.y.ni) && is(c, x.q.ni) && dir(v, x.q.ni - x.y.ni)],
  [`^올해 1~9월 (.+?)(?: 부문)?[은는] 영업(손실|이익)이 1년 전 같은 때 ${A}에서 ${A}(?:으로|로) (늘었습니다|줄었습니다|커졌습니다)\\.$`, (x, n, k, a, b, w) => !!x.A?.e.some(e => e[0] === 'seg_op' && e[5] === '1~9월' && e[1].replace(/\s*\([^)]*\)/g, '').includes(n.slice(0, 4)) && is(a, Math.abs(e[3])) && is(b, Math.abs(e[2])) && (k === '손실') === e[2] < 0 && (k === '손실') === e[3] < 0 && (w[0] === '줄') === Math.abs(e[2]) < Math.abs(e[3]))],
  [`^올해 1~9월 (.+?)(?: 부문)?[은는] 1년 전 같은 때 영업(손실|이익) ${A}에서 영업(손실|이익) ${A}(?:으로|로) 돌아섰습니다\\.$`, (x, n, k, a, l, b) => k !== l && !!x.A?.e.some(e => e[0] === 'seg_op' && e[5] === '1~9월' && e[1].replace(/\s*\([^)]*\)/g, '').includes(n.slice(0, 4)) && is(a, Math.abs(e[3])) && is(b, Math.abs(e[2])) && (k === '손실') === e[3] < 0 && (l === '손실') === e[2] < 0)],
  [`^지분을 가진 회사들의 실적을 반영한 지분법 손익이 이번 분기 손실 ${A}입니다\\.$`, (x, a) => (z => is(a, -z[1]))(x.B.b.find(z => /지분법/.test(z[0])))],
  [`^1년 전에(도|는) (손실|이익) ${A}이었습니다\\.$`, (x, k, w, a) => (z => is(a, Math.abs(z[2])) && (w === '손실') === z[2] < 0 && (k === '도') === z[2] < 0)(x.B.b.find(z => /지분법/.test(z[0])))],
  [`^(\\d{4})년 (\\d+)월에 공시한 (.+)[은는] ${A}이고, (\\d{4})년 (\\d+)월까지입니다\\.$`, (x, y, m, n, a, y2, m2) => x.deals('con').some(d => d.d.startsWith(y + m.padStart(2, '0')) && d.e.startsWith(y2 + m2.padStart(2, '0')) && is(a, d.a / 1e8))],
  [`^올해 1~9월 (.+) 가동률은 ${PC}입니다\\.$`, (x, n, a) => !!(x.rl = x.A?.r.find(r => pc(a, r[1]) && (n === '공장' || r[0].replace(/\s/g, '').includes(n.split(' ').at(-1).replace(/\s/g, '')))))],
  [`^지난해 ${PC}와 비슷합니다\\.$`, (x, a) => pc(a, x.rl[2]) && Math.abs(x.rl[1] - x.rl[2]) < 2], [`^지난해는 ${PC}였습니다\\.$`, (x, a) => x.rl[2] != null ? pc(a, x.rl[2]) && Math.abs(x.rl[1] - x.rl[2]) >= 2 : factRate(x, x.rl[0], a)],
  [`^(.+) 가동률이 지난해 ${PC}에서 올해 1~9월 ${PC}(?:으로|로) 내렸습니다\\.$`, (x, n, a, b) => +b < +a - 14 && !!x.A?.r.some(r => pc(b, r[1]) && r[0].replace(/[\s()]/g, '').includes(n.split(' ').at(-1).replace(/[\s()]/g, '')) && (r[2] != null ? pc(a, r[2]) : factRate(x, r[0], a)))],
  [`^(\\d{4})년 매출은 ${A} (늘었는데|줄었는데), 그 가운데 ${A}[이가] (.+)에서 (늘었습니다|줄었습니다)\\.$`, (x, y, a, w, b, n, v) => { const T = x.f.sold, r = T.r.find(r => r[1].replace(/\s*\([^)]*\)/g, '').replace(/\s*\/\s*/g, '/').replace(/\s+/g, ' ').trim() === n), d = T.t - T.t1; return String(x.f.y) === y && !!r && is(a, Math.abs(d)) && is(b, Math.abs(r[3] - r[5])) && w[0] === v[0] && (w[0] === '늘') === d > 0 && (r[3] - r[5]) * d > 0 && Math.abs(r[3] - r[5]) <= Math.abs(d) + .1; }],
  [`^올해 3분기 매출은 1년 전(?:과 거의 같습니다|보다 ${PC} (늘었습니다|줄었습니다))\\.$`, (x, a, w) => { const g = (x.q.rev / x.y.rev - 1) * 100; return a == null ? Math.abs(g) <= 3 : pc(a, Math.abs(g)) && dir(w, g); }],
  [`^순이익이 앞 분기 ${A}에서 이번 분기 ${A}(?:으로|로) (늘었습니다|줄었습니다)\\.$`, (x, a, b, w) => is(a, x.at(1).ni) && is(b, x.q.ni) && dir(w, x.q.ni - x.at(1).ni)],
  [`^(순이자이익|순수수료이익|보험손익|투자손익|못 받을 돈에 대비해 쌓은 돈)은 1년 전 ${A}에서 ${A}(?:으로|로) (늘었습니다|줄었습니다)\\.$`, (x, n, a, b, w) => { const z = globalThis.WHYQ.co[x.t].s.find(z => ({이자: '순이자이익', 수수료: '순수수료이익', 보험: '보험손익', 투자: '투자손익', '떼일 돈에 쌓은 몫': '못 받을 돈에 대비해 쌓은 돈'})[z[0]] === n), k = /못 받을/.test(n) ? -1 : 1; return !!z && is(a, z[2] * k) && is(b, z[1] * k) && dir(w, (z[1] - z[2]) * k); }],
  [`^(\\d+)번에 나눠 (?:(\\d{4})년 (\\d+)월까지 )?냅니다\\.$`, (x, n, y, m) => { const f = globalThis.WHYQ.co[x.t].f; return f[3][0] === +n && (y == null ? !f[3][1] : f[3][1].startsWith(y + m.padStart(2, '0'))); }],
  [`^(\\d{4})년 매출의 ${PC}[가이] (.+)에서 나왔습니다\\.$`, (x, y, a, n) => String(x.f?.y) === y && !!x.f.sold.r.find(r => r[1].replace(/\s*\([^)]*\)/g, '').replace(/^㈜|㈜$|주식회사/g, '').replace(/\s+/g, ' ').trim() === n && pc(a, r[4]))],
  [`^매출은 1년 전보다 ${PC} (늘었습니다|줄었습니다)\\.$`, (x, a, w) => pc(a, Math.abs(x.g)) && dir(w, x.g)],
  [`^영업(이익|손실)은 ${A}입니다\\.$`, (x, k, a) => is(a, Math.abs(x.q.op)) && (k === '손실') === x.q.op < 0],
  [`^영업이익이 1년 전 ${A}에서 ${A}(?:으로|로) (늘었습니다|줄었습니다)\\.$`, (x, a, b, w) => is(a, x.y.op) && is(b, x.q.op) && dir(w, x.q.op - x.y.op) && x.y.op > 0 && x.q.op > 0],
  [`^이보다 뒤에 끝나는 계약 가운데 가장 큰 것은 .*(\\d{4})년 (\\d+)월에 맺은 (.+), ${A}입니다\\.$`, (x, y, m, n, a) => x.deals('con').some(d => d.d.startsWith(y + m.padStart(2, '0')) && is(a, d.a / 1e8) && x.nameOk(n.replace(d.sub ? `${d.sub}의 ` : '', ''), d.n))],
  [`^(?:(\\d{4})년 (\\d+)월까지 )?${A}을 내고 빌리기로 한 것\\(.+\\)을 공시했습니다\\.$`, (x, y, m, a) => x.deals('inv').some(d => is(a, d.a / 1e8) && (!y || d.e.startsWith(y + m.padStart(2, '0'))) && globalThis.BIGEV.co[x.t].ls.includes(d.no))],
  [`^올해 1~9월 (.+?)(?: 부문)? 매출은 1년 전 같은 때 ${A}에서 ${A}(?:으로|로) (늘었습니다|줄었습니다)\\.$`, (x, n, a, b, w) => !!x.A?.e.some(e => e[0] === 'seg_rev' && e[5] === '1~9월' && e[1].includes(n.slice(0, 4)) && is(a, e[3]) && is(b, e[2]) && dir(w, e[2] - e[3]))],
  [`^(.+)[은는] (\\d{4})년 매출의 ${PC}입니다\\.$`, (x, n, y, a) => !!(x.pr = x.f?.sold?.r.find(r => r[1].replace(/\s*\([^)]*\)/g, '').replace(/\s+/g, ' ').trim() === n && pc(a, r[4])))],
  [`^한 해 매출이 ${A}에서 ${A}(?:으로|로) (늘었습니다|줄었습니다)\\.$`, (x, a, b, w) => !!x.pr && is(a, x.pr[5]) && is(b, x.pr[3]) && dir(w, x.pr[3] - x.pr[5])],
  [`^순이익이 1년 전 ${A}에서 ${A}(?:으로|로) 줄었습니다\\.$`, (x, a, b) => is(a, x.y.ni) && is(b, x.q.ni) && x.q.ni < x.y.ni],
  [`^1년 전과 견주어 순이익을 가장 크게 (늘린|줄인) 것은 (?:(영업이익), ${A}입니다|([^,]+?)입니다)\\.$`, (x, w, n0, a, n1) => { const n = n0 || n1, z = x.B?.b?.find(z => z[0] === n), J = x.J?.where.find(z => z.of === 'ni' && z.per === '석달' && z.k.replace(/\(.*?\)/g, '').trim() === (n === '법인세' ? '세금' : n === '지분법과 관계기업' ? '지분법' : n === '투자자산 평가손익' ? z.k.replace(/\(.*?\)/g, '').trim() : n)), d = n === '영업이익' ? x.q.op - x.y.op : z ? z[1] - z[2] : J ? J.cur - J.prev : NaN; x.bl = z || (J && [n, J.cur, J.prev]) || null; x.sw = z ? [z[1], z[2]] : J ? [J.cur, J.prev] : null; return (n1 || is(a, Math.abs(d))) && (w === '늘린') === d > 0 && (n1 ? true : d * (x.q.ni - x.y.ni) > 0) && (!n1 || d * (x.q.ni - x.y.ni) > 0 || d * (x.q.ni - x.y.ni - x.q.op + x.y.op) > 0); }],
  [`^1년 전 (?:세금이 거의 없던|${A} (내던|돌려받던)) 것에서 ${A} (내는|돌려받는) 것으로 바뀌었습니다\\.$`, (x, b, w1, a, w2) => { const [u, v] = x.sw || []; return u != null && is(a, Math.abs(u)) && (w2 === '내는') === u < 0 && (b ? is(b, Math.abs(v)) && (w1 === '내던') === v < 0 : Math.abs(v) < .05); }],
  [`^1년 전 (?:(이익|손실) ${A}|0원)에서 (?:(이익|손실) ${A}|0원)(?:으로|로) 바뀌었습니다\\.$`, (x, s1, b, s2, a) => { const [u, v] = x.sw || []; const f = (w, z, r) => (w ? is(z, Math.abs(r)) && (w === '손실') === r < 0 : Math.abs(r) < .05); return u != null && f(s2, a, u) && f(s1, b, v); }],
  [`^(지난 1년|올해 1~9월) 손익에는 (.+)[이가] ${A} 들어 있습니다\\.$`, (x, p, n, a) => { const w = globalThis.WHYQ.co[x.t]; return n === '과징금' ? is(a, w.f[0]) : !!P.big?.[x.t]?.some(z => is(a, z.c) && z.n.replace(/\s/g, '').slice(0, 3) === n.replace(/\s/g, '').slice(0, 3)) || w.m.some(z => z[0].replace(/손상차손$/, ' 손상') === n && is(a, z[1])) && (p === '지난 1년') === (w.p === '한 해'); }],
  [`^바로 쓸 돈은 ${A}인데 1년 안에 갚을 (?:(?:단기|유동)?금융부채는|차입금과 사채는) (?:적어도 )?${A}입니다\\.$`, (x, a, b) => { const d = P.owe?.[x.t] || globalThis.WHYQ.co[x.t].d; return is(a, d[0]) && is(b, d[1]) && d[1] <= x.q.cl * 1.01 && d[1] >= d[0] * 1.9; }],
  [`^(?:지난 결산 때|지난해 말) ${A}에서 늘었습니다\\.$`, (x, a) => is(a, P.owe[x.t][2]) && P.owe[x.t][1] > P.owe[x.t][2] * 1.2],
  [`^최근 1년 영업으로 들어온 현금은 ${A}입니다\\.$`, (x, a) => is(a, x.S('cfo'))], [`^최근 1년 영업으로 현금 ${A}[이가] 나갔습니다\\.$`, (x, a) => is(a, -x.S('cfo'))],
  [`^가장 크게 움직인 것은 (순이자이익|순수수료이익|보험손익|투자손익|판매비와 관리비|못 받을 돈에 대비해 쌓은 돈|그 밖의 영업손익)입니다\\.$`, (x, n) => !!(x.ern = n === '그 밖의 영업손익' ? (K => { const J = x.J?.head?.op, o = [x.q.op ?? J?.[0], x.y.op ?? J?.[1]]; return ['', ...[1, 2].map(i => o[i - 1] - K.reduce((s, k) => s + k[i], 0))]; })(globalThis.WHYQ.co[x.t].s.filter(k => Math.abs(k[1]) >= 1 || Math.abs(k[2]) >= 1)) : globalThis.WHYQ.co[x.t].s.find(z => ({이자: '순이자이익', 수수료: '순수수료이익', 보험: '보험손익', 투자: '투자손익', 판관비: '판매비와 관리비'}[z[0]] || '못 받을 돈에 대비해 쌓은 돈') === n))],
  [`^(?:(이익|손실) )?${A}에서 (?:(이익|손실) )?${A}(?:으로|로) (늘었습니다|줄었습니다|바뀌었습니다|커졌습니다|작아졌습니다)\\.$`, (x, s1, b, s2, a, w) => !!x.ern && is(b, Math.abs(x.ern[2])) && is(a, Math.abs(x.ern[1])) && (!s1 || (s1 === '손실') === x.ern[2] < 0) && (!s2 || (s2 === '손실') === x.ern[1] < 0) && (w === '바뀌었습니다' || dir(w, Math.abs(x.ern[1]) - Math.abs(x.ern[2])))],
  ['^판매비와 관리비를 뺀 값이 이렇습니다\\.$', x => !globalThis.WHYQ.co[x.t].s.some(z => z[0] === '판관비')],
  ['^매출은 1년 전과 거의 같습니다\\.$', x => Math.abs(x.g) < 1],
  [`^매출은 1년 전보다 ${PC} (늘었|줄었)는데 영업이익은 ${A}에서 ${A}(?:으로|로) (늘었습니다|줄었습니다)\\.$`, (x, a, w, b, c, z) => pc(a, Math.abs(x.g)) && dir(w, x.g) && is(b, x.y.op) && is(c, x.q.op) && dir(z, x.q.op - x.y.op) && x.y.op > 0 && x.q.op >= 0],
  [`^매출 100원에 드는 매출원가는 ([\\d.]+)원에서 ([\\d.]+)원이 됐습니다\\.$`, (x, a, b) => pc(a, costRate(x.y)) && pc(b, costRate(x.q))],
  [`^영업(이익|손실)률[이은] (?:1년 전 )?${PC}에서 ${PC}(?:으로|로) (올랐습니다|내렸습니다|커졌습니다|작아졌습니다|거의 그대로입니다)\\.$`, (x, k, a, b, w) => { const s = k === '손실' ? -1 : 1; return pc(a, s * x.y.opm) && pc(b, s * x.q.opm) && (w.startsWith('거의') ? Math.abs(x.q.opm - x.y.opm) < .5 : dir(w, s * (x.q.opm - x.y.opm))) && (s > 0 || x.q.op < 0 && x.y.op < 0); }],
  [`^앞 분기 ${PC}보다는 (올랐습니다|내렸습니다)\\.$`, (x, a, w) => pc(a, x.p.opm) && dir(w, x.q.opm - x.p.opm) && (x.q.opm - x.p.opm) * (x.q.opm - x.y.opm) < 0],
  [`^앞 분기 영업손실 ${A}보다는 작아졌습니다\\.$`, (x, a) => is(a, -x.p.op) && x.p.op < x.q.op && x.q.op < 0],
  [`^1년 전에는 (순|영업)(이익|손실) ${A}이었는데 이번에는 (?:순|영업)(이익|손실) ${A}입니다\\.$`, (x, z, k, a, m, b) => { const f = z === '순' ? 'ni' : 'op'; return is(a, Math.abs(x.y[f])) && is(b, Math.abs(x.q[f])) && (k === '손실') === x.y[f] < 0 && (m === '손실') === x.q[f] < 0; }],
  [`^판매비와 관리비는 ${A}(?:으로|로) 1년 전과 거의 같습니다\\.$`, (x, a) => is(a, x.q.sga) && Math.abs(x.q.sga / x.y.sga - 1) < .03],
  [`^판매비와 관리비[는가] (?:1년 전 )?${A}에서 ${A}(?:으로|로) (?:${PC} )?(늘었습니다|줄었습니다)\\.$`, (x, a, b, c, w) => is(a, x.y.sga) && is(b, x.q.sga) && (!c || pc(c, (x.q.sga / x.y.sga - 1) * 100)) && dir(w, x.q.sga - x.y.sga)],
  ['^더 팔았는데도 원가가 더 빨리 늘었습니다\\.$', x => x.g > 0 && x.q.cogs / x.y.cogs > x.q.rev / x.y.rev],
  ['^더 판 만큼 .+ 나뉘어야 하는데 이익률이 그대로입니다\\.$', x => x.g > 0 && Math.abs(x.q.opm - x.y.opm) < .5],
  ['^매출이 줄어도 이익률을 지켰습니다\\.$', x => x.g < 0 && Math.abs(x.q.opm - x.y.opm) < .5],
  [`^영업이익 ${A}[이가] 최근 ${N}개 분기 가운데 가장 많습니다\\.$`, (x, a, n) => { const v = x.Q.map(q => x.D[q]?.op).filter(z => z != null); return is(a, x.q.op) && +n === v.length && x.q.op >= Math.max(...v); }],
  [`^매출이 1년 전보다 (줄어든|늘어난) 것이 ${N}개 분기째(?:입니다\\.|이고, 이번에는 ${PC} 늘었습니다\\.)$`, (x, w, n, a) => { const s = w === '늘어난' ? 1 : -1, d = i => x.at(i).rev - x.at(i + 4).rev; for (let i = 0; i < +n; i++) if (!(s * d(i) > 0)) return false; return !a || pc(a, x.g); }],
  [`^이번 분기는 ${A}에서 ${A}(?:으로|로) 줄었습니다\\.$`, (x, a, b) => is(a, x.y.rev) && is(b, x.q.rev) && x.q.rev < x.y.rev],
  [`^영업손실이 ${N}개 분기째 이어졌습니다\\.$`, (x, n) => { for (let i = 0; i < +n; i++) if (!(x.at(i).op < 0)) return false; return !(x.at(+n).op < 0); }],
  [`^최근 1년을 더하면 ${A}입니다\\.$`, (x, a) => is(a, -x.S('op'))],
  [`^영업(이익|손실) ${A}, 순(이익|손실) ${A}(?:으로|로) ${A} 차이가 납니다\\.$`, (x, k, a, m, b, c) => is(a, Math.abs(x.q.op)) && is(b, Math.abs(x.q.ni)) && is(c, Math.abs(x.q.ni - x.q.op)) && (k === '손실') === x.q.op < 0 && (m === '손실') === x.q.ni < 0],
  [`^1년 전에는 순이익이 영업이익보다 ${A} (적었습니다|많았습니다)\\.$`, (x, a, w) => is(a, Math.abs(x.y.ni - x.y.op)) && dir(w, x.y.ni - x.y.op)],
  ['^1년 전에는 두 숫자가 거의 같았습니다\\.$', x => Math.abs(x.y.ni - x.y.op) < 1],
  [`^그 사이에서 가장 크게 (깎은|더한) 것은 ([^,]+), ${A}입니다\\.$`, (x, w, n, a) => { const b = x.B?.b.find(z => z[0] === n); x.bl = b; if (!b) return false; const s = w === '깎은' ? -1 : 1; return is(a, Math.abs(b[1])) && b[1] * s > 0 && x.B.b.every(z => z[1] * s <= b[1] * s + 1e-9) && Math.abs(x.B.b.reduce((t, z) => t + z[1], 0) - (x.q.ni - x.q.op)) <= Math.max(2, Math.abs(x.q.ni - x.q.op) * .02); }],
  ['^1년 전에는 거의 없던 몫입니다\\.$', x => !!x.bl && Math.abs(x.bl[2]) < Math.abs(x.bl[1]) * .03],
  [`^1년 전에는 (깎은|더한) 돈이 ${A}이었습니다\\.$`, (x, w, a) => !!x.bl && is(a, Math.abs(x.bl[2])) && (w === '깎은') === x.bl[2] < 0],
  [`^최근 1년 영업이익은 ${A}인데 영업으로 (오히려 현금|들어온 현금은) ${A}(?:[이가] 나갔습니다|입니다)\\.$`, (x, a, w, b) => is(a, x.S('op')) && is(b, w.startsWith('오') ? -x.S('cfo') : x.S('cfo')) && (w.startsWith('오') === x.S('cfo') < 0)],
  [`^1년 사이 (재고|매출채권)[가이] ${A} 늘었습니다\\.$`, (x, k, a) => is(a, k === '재고' ? x.q.inv - x.y.inv : x.q.ar - x.y.ar)],
  ['^재고와 매출채권이 늘어난 것보다 더 모자랍니다\\.$', x => { const d = k => (x.q[k] > 0 && x.y[k] > 0 ? Math.max(0, x.q[k] - x.y[k]) : 0), u = d('inv'), v = d('ar'); return Math.max(u, v) <= (x.S('op') - x.S('cfo')) * .3; }],
  [`^재고 일수가 1년 전 ${N}일에서 ${N}일(?:으로|로) 길어졌습니다\\.$`, (x, a, b) => day(a, x.y.invd) && day(b, x.q.invd) && +b > +a],
  [`^재고는 ${A} 늘어 ${A}입니다\\.$`, (x, a, b) => is(a, x.q.inv - x.y.inv) && is(b, x.q.inv)],
  [`^재고는 ${A} 줄었지만 파는 속도가 더 많이 느려졌습니다\\.$`, (x, a) => is(a, x.y.inv - x.q.inv) && x.q.invd > x.y.invd],
  ['^재고는 1년 전과 거의 같은데 파는 속도가 느려졌습니다\\.$', x => Math.abs(x.q.inv / x.y.inv - 1) <= .0051],
  [`^재고가 ${N}개 분기 이어서 늘었습니다\\.$`, (x, n) => { for (let i = 0; i < +n; i++) if (!(x.at(i).inv > x.at(i + 1).inv)) return false; return true; }],
  [`^(?:물건을 팔고|매출을 올리고) 돈을 받기까지 1년 전에는 ${N}일이 걸렸는데 지금은 ${N}일입니다\\.$`, (x, a, b) => day(a, x.y.ard) && day(b, x.q.ard)],
  ['^네 분기 이어서 길어졌습니다\\.$', x => [0, 1, 2, 3].every(i => Math.round(x.at(i).ard) > Math.round(x.at(i + 1).ard))],
  [`^앞 분기 ${N}일보다(도 길어|는 짧아)졌습니다\\.$`, (x, a, w) => day(a, x.at(1).ard) && (w[0] === '도' ? Math.round(x.q.ard) > +a : Math.round(x.q.ard) < +a)],
  [`^받을 돈은 ${A} (늘어|줄었지만) (?:${A}입니다|매출이 더 빨리 줄었습니다)\\.$`, (x, a, w, b) => is(a, Math.abs(x.q.ar - x.y.ar)) && dir(w, x.q.ar - x.y.ar) && (b ? is(b, x.q.ar) : x.q.rev / x.y.rev < x.q.ar / x.y.ar)],
  [`^최근 1년 설비투자는 ${A}(?:으로|로) 그 앞 1년 ${A}(보다 크게 늘었습니다|의 절반도 되지 않습니다)\\.$`, (x, a, b, w) => is(a, x.S('capex')) && is(b, x.S('capex', 4)) && (w[0] === '보' ? x.S('capex') > x.S('capex', 4) * 1.5 : x.S('capex') < x.S('capex', 4) / 2)],
  [`^같은 기간 영업으로 번 현금 ${A}보다 많습니다\\.$`, (x, a) => is(a, x.S('cfo')) && x.S('capex') > x.S('cfo')],
  ['^큰 투자로 공시한 것은 찾지 못했습니다\\.$', x => !x.f?.deal?.some(d => d.k === 'inv' && !d.sub && d.live && d.a > 0) && !evxOf(x.t).some(e => e.ty === 'inv' && !e.sub && !e.off && e.amt > 0 && e.end > '20261224')],
  [`^공시한 투자 가운데 가장 큰 것은 (.+), ${A}입니다\\.$`, (x, n, a) => { const d = x.deals('inv').sort((p, q) => q.a - p.a)[0]; return !!d && is(a, d.a / 1e8) && x.nameOk(n, d.n); }],
  [`^최근 1년에 번 현금보다 ${A}[이가] 더 나갔고 가진 현금(과 단기 금융상품)?은 ${A}입니다\\.$`, (x, a, m, b) => is(a, -(x.S('cfo') - x.S('capex'))) && is(b, x.hold = m ? x.Z.c[0] : x.q.cash)],
  [`^이 속도면 (한 분기 남짓|${N}개 분기) 쓸 돈입니다\\.$`, (x, w, n) => { const m = x.hold / ((x.S('capex') - x.S('cfo')) / 4); return n ? +n === Math.floor(m) : m < 1.5; }],
  [`^(?:현금은 )?1년 전 ${A}보다 늘었습니다\\.$`, (x, a) => is(a, x.y.cash) && x.q.cash > x.y.cash],
  [`^현금은 1년 사이 ${A} 줄었습니다\\.$`, (x, a) => is(a, x.y.cash - x.q.cash)],
  [`^부채비율이 1년 전 ${PC}에서 ${PC}(?:으로|로) 높아졌습니다\\.$`, (x, a, b) => pc(a, x.y.liab / x.y.eq * 100) && pc(b, x.q.liab / x.q.eq * 100) && num(b) > num(a)],
  [`^(자본|부채)[이가] ${A}에서 ${A}(?:으로|로) (늘었습니다|줄었습니다)\\.$`, (x, k, a, b, w) => { const f = k === '자본' ? 'eq' : 'liab'; return is(a, x.y[f]) && is(b, x.q[f]) && dir(w, x.q[f] - x.y[f]); }],
  [`^최근 1년 순손실이 ${A}입니다\\.$`, (x, a) => is(a, -x.S('ni'))],
  [`^1년 안에 갚을 유동부채는 ${A}인데 1년 안에 현금이 될 유동자산은 ${A}입니다\\.$`, (x, a, b) => is(a, x.q.cl) && is(b, x.q.ca) && x.q.cl > x.q.ca],
  [`^가진 현금(과 단기 금융상품)?은 ${A}입니다\\.$`, (x, m, a) => is(a, m ? x.Z.c[0] : x.q.cash)],
  [`^매출은 1년 전 ${A}에서 ${A}(?:으로|로) (늘었습니다|줄었습니다)\\.$`, (x, a, b, w) => is(a, x.y.rev) && is(b, x.q.rev) && dir(w, x.g)],
  [`^(?:영업비용|판매비와 관리비) 안에서는 (.+)[이가] ${A}에서 ${A}(?:으로|로) 가장 많이 (늘었습니다|줄었습니다)\\.$`, (x, n, a, b, w) => (OW => !!OW?.i.some(z => z[0].startsWith(n) && is(a, z[2]) && is(b, z[1]) && dir(w, z[1] - z[2]) && !OW.i.some(o => (o[1] - o[2]) * (z[1] - z[2]) > 0 && Math.abs(o[1] - o[2]) > Math.abs(z[1] - z[2]) + .01)))(globalThis.PROJB?.[x.t]?.opw) || (x.Z?.i?.[0] === n && is(a, x.Z.i[2]) && is(b, x.Z.i[1]) && dir(w, x.Z.i[1] - x.Z.i[2]) && (x.Z.i[1] - x.Z.i[2]) * (x.q.op - x.y.op) < 0)],
  ['^보고서에는 이름 없이 (잡\\S+?)으?로만 적었습니다\\.$', (x, n) => x.Z?.s?.[0] === n || hasItem(x.t, n) || !!x.J?.where.some(z => z.k.endsWith(n))],
  [`^이번 분기 매출은 ${A}입니다\\.$`, (x, a) => is(a, x.q.rev)],
  [`^올해 (.+?)(?:을|를| 같은 회사를) 새로 자회사로 넣었습니다\\.$`, (x, n) => x.Z.m[0] === n && x.Z.f.includes('m')],
  [`^지난해 말과 견주면 (.+)[이가] ${A}에서 ${A}(?:으로|로) 가장 많이 늘었습니다\\.$`, (x, n, a, b) => x.Z.g[0] === n && is(a, x.Z.g[2]) && is(b, x.Z.g[1]) && x.Z.g[1] > x.Z.g[2] && x.Z.g[1] <= x.q.liab * 1.01],
  [`^그 안에서는 (.+)[이가] ${A}에서 ${A}(?:으로|로) 가장 많이 (늘었습니다|줄었습니다)\\.$`, (x, n, a, b, w) => !!(x.Z?.i && x.Z.i[0] === n && is(a, x.Z.i[2]) && is(b, x.Z.i[1]) && dir(w, x.Z.i[1] - x.Z.i[2])) || !!x.A?.e.some(e => e[0] === 'sga' && e[1].replace(/\(.*?\)/g, '').trim() === n && is(a, e[3]) && is(b, e[2]) && dir(w, e[2] - e[3]) && dir(w, x.q.sga - x.y.sga))],
  [`^가진 현금 ${A}은 최근 1년 매출의 ${PC}입니다\\.$`, (x, a, b) => is(a, x.q.cash) && pc(b, x.q.cash / x.S('rev') * 100)],
  [`^(.+) ${N}곳 가운데 매출은 (첫 |${N})번째인데 영업이익률은 ${N}번째입니다\\.$`, (x, g, n, w, r, o) => { const u = L.vsPlace(P, x.t, 'opm'), v = L.vsPlace(P, x.t, 'rev'); return u.g === g && u.n === +n && v.i === (r ? +r : 1) && u.i === +o; }],
  [`^순이익이 1년 전 ${A}에서 ${A}(?:으로|로) (?:거의 그대로입니다|${PC} (늘었습니다|줄었습니다))\\.$`, (x, a, b, c, w) => is(a, x.y.ni) && is(b, x.q.ni) && (w ? pc(c, Math.abs(x.q.ni / x.y.ni - 1) * 100) && dir(w, x.q.ni - x.y.ni) : Math.abs(x.q.ni / x.y.ni - 1) < .01)],
  [`^앞 분기 ${A}보다(는|도) (늘었습니다|줄었습니다)\\.$`, (x, a, j, w) => is(a, x.p.ni) && dir(w, x.q.ni - x.p.ni) && (j === '도') === ((x.q.ni > x.p.ni) === (x.q.ni > x.y.ni))],
  [`^자기자본이익률이 1년 전 ${PC}에서 ${PC}(?:으로|로) (올랐습니다|내렸습니다)\\.$`, (x, a, b, w) => pc(a, x.y.roe) && pc(b, x.q.roe) && dir(w, x.q.roe - x.y.roe)],
  /* 사업보고서와 공시: 줄 이름과 상대, 해가 같은 줄에 그 숫자가 있어야 한다 */
  [`^(?:지난 사업보고서를 보면 (?:(.+)에서 )?|지난해 )사 온 재료의 ${PC}[가이] (.+)입니다\\.$`, (x, g, p, n) => !!x.f?.buy?.some(b => pc(p, b.p) && x.nameOk(n.replace(/ 등$/, ''), b.i) && (!g || g === '한 부문' || x.nameOk(g.replace(/ 부문$/, ''), b.g || '')) && has(b.q, b.p))],
  ['^보고서에 적힌 사 오는 곳은 (.+) 하나입니다\\.$', (x, n) => !!x.f?.buy?.some(b => b.s?.length === 1 && b.s[0][0] === n)],
  [`^지난 사업보고서를 보면 (.+) 가동률이 (\\d{4})년 ${PC}(?:에서 (\\d{4})년 ${PC}(?:으로|로) (올랐습니다|내렸습니다)|입니다)\\.$`, (x, n, y1, a, y2, b, w) => { const v = (r, y) => r.rate[y] ?? (r.nr || !r.cap[y] ? null : r.out[y] / r.cap[y] * 100), m = (x.f?.make || []).filter(r => (n === '공장' || n.replace(/\([^)]*\)/g, ' ').split(' ').every(z => r.t.replace(/\s|\([^)]*\)/g, '').includes(z.replace(/\s/g, '')))) && pc(a, v(r, y1)) && (!y2 || pc(b, v(r, y2)))); return m.length > 0 && (!y2 || +y2 === +y1 + 1 && dir(w, num(b) - num(a))); }],
  ['^만들 수 있는 양도 (늘었습니다|줄었습니다)\\.$', (x, w) => !!x.f.make.some(r => { const c = Object.keys(r.cap).sort(); return c.length > 1 && dir(w, r.cap[x.f.y] - r.cap[x.f.y - 1]); })],
  [`^(.+)에 ${A}[을를]? 투자하기로 공시했습니다\\.$`, (x, n, a) => x.deals('inv').some(d => is(a, d.a / 1e8) && (n === '새 시설' ? /투자/.test(d.n || '시설투자') : x.nameOk(n, d.n || '시설투자')))],
  [`^(\\d{4})년 매출의 ${PC}[가이] (.+) 한 곳에서 나왔습니다\\.$`, (x, y, p, n) => !!x.f.cust?.some(c => c[0] === n && c[2].some(z => z[1] != null && pc(p, z[1]) && has(z[2], z[1]))) && +y === x.f.y],
  [`^(?:(.+) )?시장 점유율이 (\\d{4})년(?: \\d분기)? ${PC}에서 (\\d{4})년(?: \\d분기)? ${PC}(?:으로|로) (올랐습니다|내렸습니다)\\.$`, (x, g, y1, a, y2, b, w) => !![...(x.f.comp || []), ...(x.f.comp3 || [])].some(z => z.y && z.r?.some(r => r[0] === 'me' && z.y.some((k, i) => k.includes(y1) && pc(a, r[3][i])) && z.y.some((k, i) => k.includes(y2) && pc(b, r[3][i])) && (/^[^|]*20\d\d/.test(r[4] || '') || has(r[4] || '', num(b))) && !z.r.some(o => o[0] !== 'me' && o[1] && (r[4] || '').includes(o[1])))) && dir(w, num(b) - num(a))],
  [`^같은 기간 (.+)[은는] ([\\d.]+)%p (올랐습니다|내렸습니다)\\.$`, (x, n, a, w) => [...(x.f.comp || []), ...(x.f.comp3 || [])].some(z => z.r?.some(r => r[1] === n))],
  [`^(\\d{4})년 (\\d+)월에 (.+) ${A}어치[가이] 해지됐다고 공시했습니다\\.$`, (x, y, m, n, a) => x.deals('end').some(d => is(a, d.a / 1e8) && d.d.startsWith(y + m.padStart(2, '0')) && x.nameOk(n, d.n))],
  [`^계약할 때 매출의 ${PC}였던 (.+)[이가] (\\d{4})년 (\\d+)월에 끝납니다\\.$`, (x, p, n, y, m) => x.deals('con').some(d => (x.endAt = d.e, true) && pc(p, d.p) && d.e.startsWith(y + m.padStart(2, '0')) && x.nameOk(n.replace(d.sub ? `${d.sub}의 ` : '', ''), d.n))],
  [`^같은 고객과 맺은 (?:더 뒤에 끝나는 계약 ${N}건 가운데 가장 큰 )?(.+)[은는] (\\d{4})년 (\\d+)월까지입니다\\.$`, (x, k, n, y, m) => x.deals('con').some(d => d.e?.startsWith(y + m.padStart(2, '0')) && x.nameOk(n, d.n) && (!k || x.deals('con').filter(z => z.w === d.w).length >= +k))],
  ['^뒤를 이을 큰 계약은 아직 공시에서 찾지 못했습니다\\.$', x => { const e = evxOf(x.t).filter(e => e.ty === 'con' && !e.off && e.end), cut = x.deals('con').filter(d => d.p >= 8 && d.e?.length === 8 && d.e >= '20261224' && d.e <= '20270713').map(d => d.e).sort()[0]; return !e.some(z => z.end > x.endAt) && !!cut; }],
  [`^(\\d{4})년 (\\d+)월에 (?:(.+?)[와과] )?(.+?) ${A}어치[를을] 맺었다고 공시했습니다\\.$`, (x, y, m, w, n, a) => x.deals('con').some(d => is(a, d.a / 1e8) && d.d.startsWith(y + m.padStart(2, '0')) && x.nameOk(n.slice(-Math.max(8, Math.min(squash(d.n || '').length, 60))), d.n) || is(a, d.a / 1e8) && x.nameOk(n.replace(d.sub ? `${d.sub}의 ` : '', ''), d.n))],
  [`^최근 매출의 ${PC}입니다\\.$`, (x, a) => x.deals('con').some(d => pc(a, d.p))],
].map(([r, f]) => [new RegExp(r), f]);
const inQ = [[`1년 전 수준인 ${N}일`, (x, a) => day(a, x.y.ard)], ['비어 있는 (\\d+)%', (x, a) => x.f.make.some(r => { const v = r.rate[x.f.y] ?? r.out[x.f.y] / r.cap[x.f.y] * 100; return Math.abs(100 - v - +a) <= .51; })], ['적은 (\\d{4})년 (\\d+)월까지', (x, y, m) => x.deals('inv').some(d => d.e.startsWith(y + m.padStart(2, '0')))], ['^(\\d{4})년 (\\d+)월까지', (x, y, m) => x.deals('con').some(d => d.e.startsWith(y + m.padStart(2, '0')))]].map(([r, f]) => [new RegExp(r), f]);
const has = (s, v) => (s.match(/\d[\d,]*(?:\.\d+)?/g) || []).some(n => Math.abs(num(n) - v) < .06 || Math.abs(num(n) * 100 - v) < .06 || Math.abs(num(n) / 100 - v) < .06);
const squash = s => s.replace(/\([^)]*\)?/g, '').replace(/[\s…]/g, '').replace(/(공급)?계약(체결)?(의?건)?$/, '').replace(/등$/, '').replace(/(공급)?계약(체결)?(의?건)?$/, '').replace(/[.]/g, '').replace(/^-?계약명:/, '');
export const evxOf = t => { try { return JSON.parse(/\]=(\{.*\});?\s*$/s.exec(fs.readFileSync(`${PB}evx/${t}.js`, 'utf8'))[1]).i; } catch { return []; } };
/* 1,000억이 넘는 매출과 원가는 억 원에서 끊겨 있으니, 소수점까지 있는 매출총이익(1,000억 아래)으로 셈한다 */
export const costRate = o => (o.rev >= 1000 && o.gp != null && o.gp < 1000 ? 100 - o.gp / o.rev * 100 : o.cogs / o.rev * 100);
/* 순이익을 가장 크게 바꾼 것(nitop, nibig): 글만 읽고 상황 장부의 묶음과 줄에서 그 이름과 두 금액을 다시 찾는다. 찾은 줄이 순이익과 같은 쪽으로 움직였고 바뀐 돈의 35%를 넘어야 한다 */
const TOPN = [[/^환율$|^환율로 난/, /환율|외환|외화/], [/\(지분법\)/, /^지분법과/], [/^세금/, /^법인세$/], [/^그만두었거나/, /^중단영업$/], [/자회사를 판/, /종속.*처분/], [/지분을 판/, /처분/], [/파생/, /파생|통화선도|스왑|선물/], [/금융부채/, /금융부채/], [/금융자산의 값/, /평가/], [/금융자산을 판/, /처분/], [/환율을 묶어/, /확정계약/], [/팔기로/, /매각예정/], [/세놓던/, /투자부동산/], [/땅과 건물/, /(유형|고정)자산.*처분/], [/값을 깎은/, /손상/], [/싸게 사서/, /염가|부의/], [/빚을 덜어/, /채무/], [/사채를/, /사채상환/], [/소송/, /소송/], [/받을 돈/, /대손/], [/이자/, /이자/]];
export const topBad = (x, z) => {
  const N = globalThis.PROJB?.[x.t]?.niw, q = x.q, y = x.y, T = q.ni - y.ni, out = [], P0 = z.q.split(/(?<=[.?]) /).filter(s => !s.endsWith('?')), AMT = new RegExp(`${A.replace('(−?', '(')}(?: (이익|손실))?`, 'g'); if (!N) return ['장부가 없음'];
  const m0 = new RegExp(`^(순이익|순손실)은 (?:(순손실 )?${A}에서 )?(순손실 )?${A}(?:으로|로) (늘었습니다|줄었습니다|바뀌었습니다|거의 그대로입니다)\\.$`).exec(P0[0]); if (z.id === 'nitop') { if (!m0) out.push(P0[0]); else { const [, k, s1, b, s2, a, w] = m0, L2 = k === '순손실'; if (!is(a, Math.abs(q.ni)) || b && !is(b, Math.abs(y.ni)) || (L2 || !!s2) !== q.ni < 0 || b && (L2 || !!s1) !== y.ni < 0 || w[0] === '늘' && Math.abs(q.ni) <= Math.abs(y.ni) || w[0] === '줄' && Math.abs(q.ni) >= Math.abs(y.ni) || w[0] === '바' && q.ni < 0 === y.ni < 0) out.push(P0[0]); }
    const o = new RegExp(`^영업(이익|손실)은 ${A}입니다\\.$`).exec(P0[1]); if (!o || !is(o[2], Math.abs(q.op)) || (o[1] === '손실') !== q.op < 0) out.push(P0[1]); }
  const rest = P0.slice(z.id === 'nitop' ? 2 : 0).join(' '), h = z.id === 'nitop' ? /^(순이익|손실)을 가장 크게 (늘린|줄인|키운) 것은 (.+)$/.exec(rest) : /^이번 석 달 손익에는 (.+)$/.exec(rest); if (!h) return [...out, rest];
  if (z.id === 'nitop' && (h[1] === '손실' ? !(q.ni < 0 && y.ni < 0) || (h[2] === '줄인') !== T > 0 : (h[2] === '늘린') !== T > 0)) out.push('방향 ' + rest); const body = h.at(-1), n = TOPN.find(([r]) => r.test(body))?.[1], fxs = N.fx ? Object.values(N.fx) : N.i.filter(i => /환율 이익과 손실$/.test(i[0])).map(i => [i[1], i[2]]), rows = [...N.g, ...N.i.map(i => [i[0], i[1], i[2]]), ...(fxs.length ? [['환율', fxs.reduce((s, v) => s + v[0], 0), fxs.reduce((s, v) => s + v[1], 0)]] : [])];
  /* 이익 줄과 손실 줄을 뺀 값으로 말한 것: 이름이 이익, 손실만 다른 줄끼리 더해 둔다 */
  { const G = {}; for (const i of N.i) (G[i[0].replace(/\([^)]*\)|\s/g, '').replace(/이익|손실|수익|비용|차익|차손/g, '')] ||= []).push(i); for (const [k, L] of Object.entries(G)) if (L.length > 1) for (const S of [L, ...L.flatMap((u, a) => L.slice(a + 1).map(v => [u, v]))]) rows.push([S[0][0], S.reduce((s, i) => s + i[1], 0), S.reduce((s, i) => s + i[2], 0)]); }
  const V = [...body.matchAll(AMT)].map(m => m[1]).filter((v, i, L) => z.id === 'nitop' || !i), zero = /(^|\s)0원/.test(body), hit = rows.filter(r => (n ? n.test(r[0]) : (f => f(body).includes(f(r[0].replace(/\((?:금융|기타)[^)]*\)$/, ''))))(s => s.replace(/\s/g, '').replace(/이익|손실|손익/g, ''))) && V.every(v => is(v, Math.abs(r[1])) || is(v, Math.abs(r[2]))) && V.some(v => is(v, Math.abs(r[1]))) !== (zero && Math.abs(r[1]) < .05)); 
  if (!V.length && !zero) out.push('금액 없음 ' + rest); const ok = hit.filter(r => { const d = r[1] - r[2], sg = [...body.matchAll(AMT)].map(m => [m[1], m[2]]).filter(m => m[1]); return (z.id === 'nibig' ? Math.abs(r[1]) >= q.rev * .08 - .1 : d * T > 0 && Math.abs(d) >= Math.abs(T) * .35) && sg.every(([v, w]) => [r[1], r[2]].some(u => is(v, Math.abs(u)) && (w === '손실') === u < 0)) && (!/(늘|줄)었습니다/.test(body) || /늘었/.test(body) === Math.abs(r[1]) > Math.abs(r[2])); }); if (!ok.length) out.push('줄을 못 찾음 ' + rest); return out;
};
let nq = 0, ns = 0; const bad = [], odd = {}, tally = {};
export const ctxOf = t => { const D = L.asAgo(L.table(P, t), Q), at = n => D[ago(n)] || {}, f = L.fresh(ld('fact', 'PROFACT', t)); const S = (k, n = 0) => { const m = n ? null : P.re?.[t]?.m?.[k]; if (m != null) return m; /* 앞 분기가 고쳐진 회사는 보고서로 확인한 최근 1년 */ let s = 0; for (let i = n; i < n + 4; i++) { const v = at(i)[k]; if (v == null) return n ? null : P.fy?.[t]?.cf?.[k] ?? null; /* 9월 결산: 사업보고서의 한 해 현금흐름 */ s += v; } return s; };
  const x = {t, D, at, q: at(0), y: at(4), p: at(1), S, f, Q: Object.keys(D).filter(k => k <= Q), B: globalThis.BELOW?.co?.[t], Z: globalThis.ASKFIT?.co?.[t] || null, deals: k => (f?.deal || []).filter(d => d.k === k && (k !== 'inv' || !d.sub)), nameOk: (n, d) => { const a = squash(n), b = squash((d || '이름을 밝히지 않은 계약').replace(/^당사 /, '')); return !!a && (b.includes(a) || a.includes(b)); }}; x.g = (x.q.rev / x.y.rev - 1) * 100; return x; };
export const facts = (x, s) => { const z = R.find(([r]) => r.test(s)); return z ? {ok: !!z[1](x, ...z[0].exec(s).slice(1)), r: String(z[0])} : null; };
for (const t of all.filter(c => P.co[c])) {
  const x = ctxOf(t); x.A = ld('ask', 'PROASK', t); x.J = ld('jb', 'PROJB', t); ld('askai', 'PROASKAI', t); for (const z of L.askList({P, t, D: x.D, f: x.f || {}, C: null, LQ: Q})) for (const w of crossed(z.q, SEEN)) bad.push([t, z.id, '앞뒤 값과 방향이 다름: ' + w]); const list = L.askList({P, t, D: x.D, f: x.f || {}, C: null, LQ: Q}).filter(z => ['floor', 'gap', 'big'].includes(z.sec) && !/^(v|j|am|a|b):|^split$/.test(z.id)), seen = new Set();
  for (const z of list) { nq++; if (z.id === 'nigap') { ns += 3; const m = new RegExp(`영업이익 아래에서 ${A}이 (더해졌습니다|더 빠졌습니다)`).exec(z.q), g = x.q.ni - x.y.ni - x.q.op + x.y.op; if (!m || !is(m[1], Math.abs(g)) || (m[2] === '더해졌습니다') !== g > 0 || !(z.q.startsWith(L.nic.niFrom(x.q, x.y, 1)) || (k => !!k && is(k[1], Math.abs(x.q.ni)) && Math.abs(x.q.ni - x.y.ni) <= 1 && is(k[2], Math.abs(x.q.op - x.y.op)) && (k[3][0] === '늘') === x.q.op > x.y.op)(new RegExp(`^순(?:이익|손실)은 ${A}으로 1년 전과 거의 같은데, 영업이익은 ${A} (늘었습니다|줄었습니다)\\.`).exec(z.q)))) bad.push([t, z.id, z.q]); const rest = z.q.split(/(?<=(?:더해졌습니다|더 빠졌습니다)\.) /)[1] || ''; for (const u of rest.split(/(?<=[.?]) (?=[^)])/).filter(u => !u.endsWith('?')).map(u => u.replace(/^그 가운데 가장 큰 것은 /, `1년 전과 견주어 순이익을 가장 크게 ${g > 0 ? '늘린' : '줄인'} 것은 `))) { const h = facts(x, u); ns++; if (!h) odd[u.replace(/[\d,.]+/g, '#')] = [t, z.id, u]; else if (!h.ok) bad.push([t, z.id, u]); } continue; } if (/^ni(top|big)$/.test(z.id)) { ns += 3; topBad(x, z).forEach(w => bad.push([t, z.id, w])); continue; } const parts = z.q.split(/(?<=[.?]) (?=[^)])/); x.bl = null;
    for (const s of parts) {
      if (s.endsWith('?')) { for (const [r, f] of inQ) { const m = r.exec(s); if (m) { ns++; if (!f(x, ...m.slice(1))) bad.push([t, z.id, s]); } } continue; }
      if ([...L.nc.bigBuys(t), ...L.nc.lastYear(t)].some(b => b.say.includes(s)) || (m => !!m && [m.revSay, m.invSay].some(v => v.includes(s)))(L.nc.mixOf(t, {rev: x.q.rev, was: x.y.rev}))) { ns++; continue; }
      const h = facts(x, P.co[t][4] === '12' ? s : s.replace('가동률이 지난 회계연도', '가동률이 지난해').replace(/이번 회계연도 들어 [789]월까지/, '올해 1~9월')); ns++; if (!h) { odd[s.replace(/[\d,.]+/g, '#')] = [t, z.id, s]; continue; } tally[h.r] = (tally[h.r] || 0) + 1; if (!h.ok) bad.push([t, z.id, s]); }
    const last = parts.at(-1); if (!last.endsWith('?')) bad.push([t, z.id, '물음으로 끝나지 않음: ' + z.q]); if (seen.has(last)) bad.push([t, z.id, '한 회사에서 같은 물음: ' + last]); seen.add(last); if (/undefined|NaN|null|\[object|Infinity| {2}|…/.test(z.q.replace(/…/, ''))) bad.push([t, z.id, z.q]); }
}
if (all[0] !== '000000') console.log(`회사 ${all.length}곳, 질문 ${nq}개, 맞춰 본 문장 ${ns}개, 방향을 다시 본 것 ${SEEN.n}개, 틀림 ${bad.length}, 모르는 꼴 ${Object.keys(odd).length}`); bad.slice(0, 40).forEach(b => console.log('  틀림', b.join(' | '))); Object.values(odd).slice(0, 30).forEach(b => console.log('  모르는 꼴', b.join(' | ')));
if (bad.length || Object.keys(odd).length) process.exitCode = 1;
