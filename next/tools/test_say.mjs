// 대본의 문장이 "그 줄이 그 말을 하나" 시험. 나온 글만 보고 문장마다 재무 자료, 공시, 분기보고서에서 읽은 줄로 다시 맞춘다. 모르는 꼴의 문장, 잘린 이름, 같은 이름 두 번, 130% 넘는 가동률, 견준 기준이 없는 가격은 틀림으로 친다.
// node tools/test_say.mjs 묶은파일 [회사코드 ...]
const file = process.argv[2], only = process.argv.slice(3); process.argv = [process.argv[0], process.argv[1], file, '000000']; const {readFileSync} = await import('fs'), {costRate, ctxOf, L, P, ld, nwOk, PB} = await import('./test_ir.mjs');
import MA25 from '../src/ma25.json' with {type: 'json'};
import {outOk, borOk, ociOk, taxOk} from './bmok.mjs'; const RJ = f => JSON.parse(readFileSync(new URL(`../src/${f}.json`, import.meta.url), 'utf8')), LIQ9 = RJ('liq'), NROW9 = RJ('nirow');
import {crossed} from './dirck.mjs'; const C9 = JSON.parse(readFileSync(new URL('./cust9.json', import.meta.url), 'utf8')), CH = JSON.parse(readFileSync(new URL('./custhand.json', import.meta.url), 'utf8'));   // 손으로 읽은 고객
const SPAN9 = JSON.parse((await import('fs')).readFileSync(new URL('../src/evmore.json', import.meta.url), 'utf8')).span || {};   // 이름이나 본문에 '총 4년간'이라고 적은 계약
 const SEEN = {n: 0};
const all = only.length ? only : Object.keys(P.co).filter(c => P.co[c][7]), num = s => +s.replace(/,/g, '');
const M = '((?:약 [\\d,]+조(?: [\\d,]+(?:천)?억)?|[\\d,]+조(?: [\\d,]+억)?|\\d\\.\\d억|[\\d,]+억(?: [\\d,]+(?:천)?만)?|[\\d,]+(?:천)?만|0)) 원', PC = '([\\d,.]+)%';
/* '약 1조 2,300억' 은 10조 원 밑이면 100억, 그 위면 1천억 원 단위로 끊은 값 */
const amt = s => { if (/^\d\.\d억$/.test(s)) return [parseFloat(s), .0501]; const ab = s.startsWith('약 '), m = /^(?:([\d,]+)조)?(?: ?([\d,]+)(천)?억)?(?: ?([\d,]+)(천)?만)?$/.exec(s.replace('약 ', '')); if (!m) return [NaN, 0]; const v = (m[1] ? num(m[1]) * 1e4 : 0) + (m[2] ? num(m[2]) * (m[3] ? 1000 : 1) : 0) + (m[4] ? num(m[4]) * (m[5] ? 1000 : 1) / 1e4 : 0); return ab ? [v, v >= 1e5 ? 500.1 : 50.1] : [v, m[4] ? (m[5] ? .0501 : .00501) : v >= 10 ? .51 : .0501]; };
const is = (s, v) => { if (v == null) return false; const [a, e] = amt(s); return Math.abs(a - Math.abs(v)) <= e; }, pc = (s, v) => v != null && Math.abs(num(s) - Math.abs(v)) <= .0501, dir = (w, d) => (/늘|높|길|많|커/.test(w) ? d > 0 : d < 0), day = (s, v) => v != null && Math.abs(+s - v) <= .501, neg = w => w === '손실';
/* '1년 전보다 7.0% 늘' 이나 '1년 전의 2.1배로 늘' */
const T = w => `${w}(?:의 ([\\d.]+)배로 (늘)|보다 ${PC} (늘|줄))`, tail = (a, b, m, w1, p, w) => (w ? pc(p, (a / b - 1) * 100) && dir(w, a - b) && Math.abs(a / b - 1) >= .0049 : Math.abs(a / b - num(m)) <= .0501 && a / b >= 1.99);
const SHARE = JSON.parse((await import('fs')).readFileSync(new URL('../src/share.json', import.meta.url), 'utf8'));   // 보고서의 원 단위 값으로 셈한 몫 (tools/share.py)
const F = {'영업': 'op', '순': 'ni', '매출': 'rev'}, sh = (o, k) => (k === 'cogs' ? costRate(o) : o[k] / o.rev * 100), rest = o => (o.rev - o.cogs - o.sga - o.op) / o.rev, flat = s => String(s || '').replace(/\s+/g, '');
const cx = (x, a) => a == null || is(a, x.q.capex), B = (x, n) => x.B?.b?.find(z => z[0] === n), W = (x, n, k, a) => x.J?.where.some(z => z.of === 'ni' && z.per === '석달' && z.k.replace(/\(.*?\)/g, '').trim().endsWith(n) && is(a, z[k])), one = (x, y, m) => (x.f.deal || []).filter(d => d.k === 'inv' && d.d.startsWith((y || '2026') + m.padStart(2, '0')));
const margin = (x, t) => { if (!t) return true; const m = /^영업이익률은 (?:([\d.]+)%입니다|([\d.]+)%에서 ([\d.]+)%(?:으로|로) (높아졌습니다|낮아졌습니다))$/.exec(t); return !!m && (m[1] ? pc(m[1], x.q.opm) : pc(m[2], x.y.opm) && pc(m[3], x.q.opm) && dir(m[4], x.q.opm - x.y.opm)); };
/* 회사가 적은 까닭: 보고서 문장을 그대로 읽거나(앞머리만 뗌), 그 가운데 까닭 도막만 옮긴 것. 금액이나 %가 섞이면 틀림. 방향도 맞아야 한다 */
function said(x, s, id) {
  const A = (x.Y?.a || []).filter(r => r.cmp === 'y' || r.cmp === '9').map(r => [r.q, r]), J = (x.J?.why || []).filter(w => w.grade === '회사 말').map(w => [w.src[0].q, {of: w.of, d: 0, cmp: w.span === '1~9월' ? '9' : 'y'}]), Q = [...A, ...J]; if (/\d[\d,.]*\s*(억|조|만 ?원|%|％|백만)/.test(s)) return false;
  const nine = /^1월부터 9월까지/.test(s), k = {매출: 'rev', 영업이익: 'op', 순이익: 'ni'}, m = /^(?:1월부터 9월까지 )?(매출|영업이익|순이익)이 (늘어난|줄어든) 것은 (.+?) ?(영향으로|에 힘입은 것으로|때문으로|에 따른 것으로|등에 따른 것으로) 보고 있습니다\.$/.exec(s);
  if (m) return Q.some(([q, r]) => flat(q).includes(flat(m[3]).replace(/등$/, '')) && r.of === k[m[1]] && (r.cmp === '9') === nine && dir(m[2], x.q[r.of] - x.y[r.of]));
  const z = flat(s.replace(/^1월부터 9월까지를 놓고 보면, |^.{2,40}?의 경우, /, '')).replace(/\.$/, ''); return z.length > 15 && Q.some(([q, r]) => flat(q).includes(z) && (id === 'biz' ? !!r.who : r.of === id && !r.who && (!r.d || r.d * (x.q[id] - x.y[id]) > 0)));
}
/* 회사의 지금 상황: 공시와 보고서로 만든 처지 자료(prostate.json)의 문장과 글자가 같아야 한다 */
/* 한눈에: '매출은 A로 1년 전보다 n% 늘었고, 영업이익은 B로 m% 줄었습니다.' 조각마다 다시 셈한다 */
const piece = (x, s) => { const m = new RegExp(`^(?:\\d분기 |이번 석 달 )?(매출|영업이익|영업손실|순이익|순손실)[은는] (?:1년 전 ((?:약 )?[\\d,.조억천만 ]+원)에서 )?((?:약 )?[\\d,.조억천만 ]+원)(?:(?:으로|로)|이$|이고|입니다|$)(.*)$`).exec(s.trim()); if (!m) return false; const k = /매출/.test(m[1]) ? 'rev' : /영업/.test(m[1]) ? 'op' : 'ni', a = x.q[k], b = x.y[k], w = m[4].trim(), u = Math.abs(a), v = Math.abs(b ?? NaN), L = z => z.replace(/ ?원$/, ''); if (a == null || /손실/.test(m[1]) !== a < 0 && u >= .01 || !is(L(m[3]), u)) return false; if (m[2]) return is(L(m[2]), v) && dir(w, u - v); if (!w || /^\.?$/.test(w)) return true; let z; if (z = /^1년 전 (손실|이익) (.+원)에서 바뀌었/.exec(w)) return (z[1] === '손실') === b < 0 && a < 0 !== b < 0 && is(L(z[2]), v); if (/^1년 전과 거의 같/.test(w)) return Math.abs(u / v - 1) < .0051; if (z = /^(?:1년 전보다 )?([\d.]+)% (늘었|줄었)/.exec(w)) return pc(z[1], Math.abs(u / v - 1) * 100) && dir(z[2], u - v); if (z = /^(?:1년 전의 )?([\d.]+)배로 늘었/.exec(w)) return Math.abs(u / v - z[1]) <= .0501; return false; };
const glance = (x, s) => s.replace(/(습니다|입니다)\.$/, z => (z === '입니다.' ? '' : '')).split(/고, (?=영업)/).every(p => piece(x, p));
/* 새로 합친 회사의 말: newco 의 문장 그대로여야 한다. 숫자는 tools/test_newco.mjs 가 원문과 맞춘다 */
const newSaid = (x, s) => [...L.nc.bigBuys(x.t), ...L.nc.lastYear(x.t)].some(z => z.say.includes(s)) || (m => !!m && ['revSay', 'invSay', 'costSay'].some(k => m[k].includes(s)))(L.nc.mixOf(x.t, {rev: x.q.rev, was: x.y.rev}));
const saidState = (t, s) => L.ask.statesOf(t).some(x => (L.delistOf(t, x)?.s || '').includes(s)) || (L.nb.impOf(t)?.say || '').includes(s) || L.ask.statesOf(t).some(x => L.ask.spoken(x).includes(s));
const OW2 = x => x.J?.opw, nz = s => s.replace(/\([^)]*\)/g, '').trim();
import {netOk, ADD, MATE, mateOk, bareWy} from './netok.mjs';
import {insideBad, goneOk, inNi, insAny, hasItem, overOk, fxIn} from './insideok.mjs';
const why3 = x => { const {q, y} = x, g = o => o.rev - o.cogs, T = q.op - y.op, L = [['vol', (q.rev - y.rev) * g(y) / y.rev], ['rate', q.rev * (g(q) / q.rev - g(y) / y.rev)], ['sga', y.sga - q.sga], ...(P.etc?.[x.t]?.[1] || []).map(z => ['etc', z[2] - z[1]])].filter(z => z[1] * T > 0).sort((a, b) => Math.abs(b[1]) - Math.abs(a[1])); return L[0] || ['']; };
const nowOk = (x, n, a, p, sep) => { const z = x.f?.now, c = s => String(s || '').replace(/\s|\([^)]*\)/g, ''); if (!z || !!sep !== !!z.sep) return false; const L = z.r.filter(r => r[3] > 0 && (c(r[1]) === c(n) || c(r[0].split(', ')[0] + r[1]) === c(n))), v = L.reduce((s, r) => s + r[3], 0), q = L.reduce((s, r) => s + r[4], 0); return [[v, q], ...L.map(r => [r[3], r[4]])].some(([v, q]) => is(a, v) && Math.abs(q - parseFloat(p)) <= .06); };
import {wasForms, first9} from './was_test.mjs';
const R = [
  ...wasForms(M, is),
  /* 재무제표에서 크게 움직인 줄 (tools/bmok.mjs) */
  ['^(올해 1월부터 9월까지 .+ 데 .+을 썼습니다\\. 9월 말 자기자본의 .+입니다\\.)$', (x, s) => outOk(ld('bm', 'PROBM', x.t), s, is)],
  [`^같은 기간에 빚으로 새로 마련한 돈은 ${M}입니다\\.$`, (x, a) => borOk(ld('bm', 'PROBM', x.t), a, is)],
  [`^올해 1월부터 9월까지 가진 땅이나 건물의 값을 다시 매겨 ${M}이 자본에 더해졌습니다\\. 9월 말 자기자본의 ([\\d.]+)%이고, 들어온 현금은 없습니다\\.$`, (x, a, p) => ociOk(ld('bm', 'PROBM', x.t), a, p, is)],
  [`^올해 1월부터 9월까지 법인세는 비용이 아니라 이익 ${M}입니다\\. 9월 말 자기자본의 ([\\d.]+)%입니다\\.$`, (x, a, p) => taxOk(ld('bm', 'PROBM', x.t), a, p, is)],
  /* 이익률의 몫으로 말하지 않은 영업이익: 재무 탭의 셈(why3)에서 가장 큰 것이어야 한다 */
  ['^영업이익이 (늘어난|줄어든) 데는 (매출|판매비와 관리비)[이가] (늘어난|줄어든) 영향이 가장 큽니다\\.$', (x, h, k, w) => why3(x)[0] === (k === '매출' ? 'vol' : 'sga') && dir(w, k === '매출' ? x.q.rev - x.y.rev : x.q.sga - x.y.sga) && (h === '늘어난') === x.q.op > x.y.op && x.q.op > 0 && x.y.op > 0],
  [`^영업이익이 (늘어난|줄어든) 데는 매출에서 원가가 차지하는 몫이 ([\\d.]+)%포인트 (커진|작아진) 영향이 가장 큽니다\\.$`, (x, h, a, w) => { const won = SHARE[x.t], d0 = sh(x.q, 'cogs') - sh(x.y, 'cogs'), d = won && Math.abs(won[0] - d0) < 1 ? won[0] : d0; return pc(a, d) && dir(w, d) && why3(x)[0] === 'rate' && (h === '늘어난') === d < 0 && (h === '늘어난') === x.q.op > x.y.op && x.q.op > 0 && x.y.op > 0; }],
  [`^순손실이 (늘어난|줄어든) 것은 주로 영업손실이 ${M} (늘었기|줄었기) 때문입니다\\.$`, (x, w, a, v) => w[0] === v[0] && is(a, Math.abs(x.q.op - x.y.op)) && x.q.ni < 0 && x.y.ni < 0 && x.q.op < 0 && x.y.op < 0 && (w === '늘어난') === x.q.ni < x.y.ni && (v === '늘었기') === x.q.op < x.y.op && Math.abs(x.q.op - x.y.op) >= Math.abs(x.q.ni - x.y.ni) * .69],
  [`^1년 전보다 매출은 ${M} (늘었|줄었)고, 영업비용은 ${M} (늘었|줄었)습니다\\.$`, (x, a, v, b, w) => { const r = x.q.rev - x.y.rev, c = r - x.q.op + x.y.op; return is(a, Math.abs(r)) && is(b, Math.abs(c)) && (v === '늘었') === r > 0 && (w === '늘었') === c > 0; }],
  [`^영업이익은 (?:거의 같고|1년 전보다 ${M} (늘었|줄었)(고|지만)), 영업이익 아래(?:의 손익과 세금|\\(그만두었거나 판 사업의 손익이 가장 큼\\))에서 (?:1년 전보다 )?${M}이 더 (더해졌습니다|빠졌습니다)\\.$`, (x, a, v, j, b, w) => { const o = x.q.op - x.y.op, u = x.q.ni - x.y.ni - o; return (a ? is(a, Math.abs(o)) && (v === '늘었') === o > 0 && (j === '고') === o * u > 0 : Math.abs(o) < .5) && is(b, Math.abs(u)) && (w[0] === '더') === u > 0; }],
  [`^못 받을 돈에 대비한 돈은 1년 전에는 ${M}을 (되돌렸고|쌓았고), 이번에는 ${M}을 (되돌렸습니다|쌓았습니다)\\.$`, (x, a, v, b, w) => { const z = globalThis.WHYQ.co[x.t].s.find(r => /떼일/.test(r[0])); return is(a, Math.abs(z[2])) && (v[0] === '되') === z[2] > 0 && is(b, Math.abs(z[1])) && (w[0] === '되') === z[1] > 0; }],
  /* 손익계산서의 줄(src/nirow.json, tools/bigmove.py) */
  [/^손익계산서에서 순이익을 (늘린|줄인) 쪽으로 가장 크게 움직인 줄은 ‘(.+)’입니다\.$/, (x, w, n) => { x.nr = NROW9[x.t]; return !!x.nr && x.nr[0] === n && (w === '늘린') === x.q.ni > x.y.ni && (w === '늘린') === x.nr[1] > x.nr[2]; }],
  [`^1년 전 (손실 )?${M}에서 (손실 )?${M}(?:으로|로) 바뀌었습니다\\.$`, (x, l0, a, l1, b) => !!x.nr && is(a, x.nr[2]) && is(b, x.nr[1]) && !!l0 === x.nr[2] < 0 && !!l1 === x.nr[1] < 0],
  [`^가진 현금에 단기 금융상품을 더하면 ${M}입니다\\.$`, (x, a) => is(a, LIQ9[x.t]) && LIQ9[x.t] > x.q.cash],
  /* 올해 1~9월 제품 표(fact now): 그 이름의 줄을 원문 자료에서 더해 다시 셈한다 */
  [`^올해 1월부터 9월까지 (자회사를 뺀 )?매출의 ${PC}, ${M}이 (.+)에서 나왔습니다\\.$`, (x, sep, p, a, n) => { x.nl = n; return nowOk(x, n, a, p, sep); }],
  /* 그 줄의 원문에서 마지막 이름 뒤의 칸을 다시 읽는다: 맨 앞 칸에만 숫자가 있고 나머지는 비어 있어야 한다 */
  ['^같은 표의 지난해 칸은 비어 있습니다\\.$', x => { const r = (x.f?.now?.r || []).find(r => r[1] === x.nl); return !!r && r[6].split(' // ').every(s => /\|\s*(?:[-\d,.%()]+|)\s*(?:\|\s*(?:-|0|)\s*)+$/.test(s)) && /\d{2}[^|]*(?:\|\s*(?:-|0|)\s*)+$/m.test(r[6].split(' // ').sort((a, b) => (b.match(/\d/g) || []).length - (a.match(/\d/g) || []).length)[0]); }],
  [`^올해 1~9월에는 ${M}으로 (자회사를 뺀 )?매출의 ${PC}입니다\\.$`, (x, a, sep, p) => (x.f?.now?.r || []).some(r => nowOk(x, r[1], a, p, sep))],
  ['^(?:1월부터 9월까지를 놓고 보면, )?보고서에 적은 까닭은 (.+)입니다\\.$', (x, n) => { const k = L.KN[x.t], f = s => String(s).replace(/\\s/g, ''); return !!k && k[1] === n && ['whyai', 'jb'].some(d => { try { return f(readFileSync(`${PB}${d}/${x.t}.js`, 'utf8')).includes(f(k[2])); } catch { return false; } }); }],
  [`^1년 안에 갚을 차입금과 사채는 ${M}이고, 바로 쓸 돈은 ${M}입니다\\.$`, (x, a, b) => !!P.owe?.[x.t] && is(a, P.owe[x.t][1]) && is(b, P.owe[x.t][0])],
  [`^영업이익과 순이익이 모두 (적자로|흑자로) 돌아섰습니다\\.$`, (x, w) => ['op', 'ni'].every(k => (w[0] === '적') === x.q[k] < 0 && x.q[k] < 0 !== x.y[k] < 0)],
  /* "그 안에서", "여기에는": 앞에서 말한 줄의 속인지 원문 줄로 다시 더한다 (tools/insideok.mjs). 앞 글은 test_inside 가 함께 본다 */
  ['^(그 안에서는 .+ 가장 큽니다|(?:기타손익|금융손익)을 모두 더해 보면 .+|그 안에서 1년 전보다 .+|(?:여기|기타손익|금융손익)에(?:는|도) .+)\\.$', (x, s) => ['기타손익', '금융손익'].some(g => ['', '모르는'].includes(insideBad(x.t, s + '.', g).slice(0, 3)) || / 달라진 것은 [^0-9]+입니다$/.test(s) || / 달라진 것은 땅, 건물, 설비를 판 \\S+입니다$/.test(s))],
  [`${MATE}${M} (늘려서|줄여서), 둘을 더하면 (.+)\\.$`, (x, g, h, v, w, r) => mateOk(x.t, g, h, v, w, r, is)],
  [`${ADD}${M}입니다\\.$`, (x, n, w, v) => netOk(globalThis.PROJB?.[x.t]?.niw, n, w, v, is)],
  ['^거꾸로 (깎은|더한) 항목도 있어, 모두 더하면 그보다 작습니다\\.$', (x, w) => overOk(x.t, w)],
  ['^1년 전 (.+? 원)에서 이번 석 달 (.+? 원)(?:으로|로) 줄었습니다\\.$', (x, a, b) => insAny(x.t, a, b)],
  [`^환율로 난 (손실|이익) ${M}은 (금융손익|기타손익)에 들어 있습니다\\.$`, (x, w, a, g) => fxIn(x.t, w, a, g)],
  [`^환율로 난 (손실|이익)은 모두 ${M}으로, 금융손익에 ${M}, 기타손익에 ${M}입니다\\.$`, (x, w, a, b, c) => fxIn(x.t, w, a, null) && fxIn(x.t, w, b, '금융손익') && fxIn(x.t, w, c, '기타손익')],
  [`^이번 순이익에는 (.+?) ${M}도 들어 있습니다\\.$`, (x, n, a) => inNi(P, x.t, n, a)],
  [`^1년 전에는 (.+?) ${M}이 있었지만, 이번에는 거의 없습니다\\.$`, (x, n, a) => goneOk(x.t, n, a)],
  [`^(1년 전에는|이번에는) 같은 항목이 비용 ${M}(?:이었습니다|입니다)\\.$`, (x, w, a) => !!OW2(x)?.i.some(z => { const v = w[0] === '1' ? z[2] : z[1], o = w[0] === '1' ? z[1] : z[2]; return o < 0 && is(a, v); })],
  [`^지난해 (\\d+)월에 (.+)[을를] 사들여서, 1년 전 숫자에는 (산 뒤의 몫만 들어 있습니다|이 회사가 들어 있지 않습니다)\\.$`, (x, m, n, w) => !!MA25[x.t]?.some(z => +z[1].slice(4, 6) === +m && nz(z[0]).includes(nz(n).slice(0, 5)) && (z[1] > '20250930') === w.startsWith('이 회사'))],
  [`^(1년 전에는|이번에는) (.+)[이가] ${M} 되돌아와 이익이 그만큼 (컸습니다|커졌습니다)\\.$`, (x, w, n, a) => !!OW2(x)?.i.some(z => { const v = w[0] === '1' ? z[2] : z[1]; return nz(z[0]).startsWith(n) && v < 0 && is(a, -v); })],
  [`^(?:영업비용|판매비와 관리비) 가운데서는 (.+)[이가] ${M}에서 ${M}(?:으로|로) (늘었습니다|줄었습니다)\\.$`, (x, n, a, b, w) => !!OW2(x)?.i.some(z => nz(z[0]).startsWith(n) && is(a, z[2]) && is(b, z[1]) && (w[0] === '늘') === z[1] > z[2]) || (x.A?.e || []).some(e => e[1] && nz(e[1]).startsWith(nz(n)) && is(a, e[3]) && is(b, e[2]) && (w[0] === '늘') === e[2] > e[3]) || !!(globalThis.ASKFIT?.co?.[x.t]?.i && is(a, globalThis.ASKFIT.co[x.t].i[2]) && is(b, globalThis.ASKFIT.co[x.t].i[1]))],
  [`^1년 전보다 순이익이 (늘어난|줄어든) 것은 주로 영업이익이 ${M} (늘었기|줄었기) 때문입니다\\.$`, (x, w, a, v) => w[0] === v[0] && is(a, Math.abs(x.q.op - x.y.op)) && (w === '늘어난') === x.q.ni > x.y.ni],
  [`^1년 전보다 순이익이 (늘어난|줄어든) 데는 영업이익이 ${M} (늘어난|줄어든) 영향이 가장 큽니다\\.$`, (x, w, a, v) => w === v && is(a, Math.abs(x.q.op - x.y.op)) && (w === '늘어난') === x.q.ni > x.y.ni && (v === '늘어난') === x.q.op > x.y.op && Math.abs(x.q.op - x.y.op) >= Math.abs(x.q.ni - x.y.ni) * .5],
  [`^그다음은 (.+)에서 바뀐 ${M}입니다\\.$`, (x, n, a) => { const z = x.B?.b?.find(z => z[0] === n), J = x.J?.where?.find(z => z.of === 'ni' && z.per === '석달' && z.k.replace(/\(.*?\)/g, '').trim() === (n === '법인세' ? '세금' : n === '지분법과 관계기업' ? '지분법' : n === '투자자산 평가손익' || n === '금융자산 처분이익' && /공정가치.*처분이익/.test(z.k) ? z.k.replace(/\(.*?\)/g, '').trim() : n)), d = z ? z[1] - (z[2] || 0) : J ? J.cur - J.prev : NaN; return is(a, Math.abs(d)) && d * (x.q.ni - x.y.ni) > 0; }],
  [`^(영업|순)손익은 1년 전에는 (손실|이익) ${M}이었는데, 이번에는 (손실|이익) ${M}입니다\\.$`, (x, k, v, a, w, b) => { const f = F[k]; return is(a, x.y[f]) && is(b, x.q[f]) && neg(v) === x.y[f] < 0 && neg(w) === x.q[f] < 0 && v !== w; }],
  [`^올해 1월부터 9월까지 매출에서 .+[이가] 차지하는 몫은 1년 전 ${PC}에서 ${PC}(?:으로|로) (높아졌습니다|낮아졌습니다)\\.$`, (x, a, b, w) => { const v = globalThis.BIGEV.co[x.t].v; return pc(a, v[4]) && pc(b, v[2]) && dir(w, v[2] - v[4]) && (x.f?.top?.r || globalThis.WHYQ.co[x.t]?.c || (C9[x.t] && !C9[x.t].yr && C9[x.t].r.filter((r, i) => { const y = C9[x.t].y.find(z => z[0] === i), n = r[3].split('|').map(z => +z.replace(/[^\d.]/g, '')), on = w => n.some(z => z > 0 && [1, 1e3, 1e6].some(u => Math.abs(z * u / 1e8 / w - 1) < 5e-4)); return on(r[1]) && (v[4] == null || y && on(y[1]) && Math.abs(y[2] - v[4]) < .06); })) || (z => (z ? [z] : []))(CH[x.t]?.v)).some(r => (r[0] === v[0] || !x.f?.top?.r) && Math.abs(r[2] - v[2]) < .06); }],
  [`^(.+)에서도 ${M}[이가] (빠졌습니다|더해졌습니다)\\.$`, (x, n, a, w) => { const b = B(x, n), d = x.q.ni - x.q.op, L = [...x.B.b].filter(z => z[1] * d > 0).sort((p, q) => Math.abs(q[1]) - Math.abs(p[1])); return !!b && is(a, b[1]) && (w[0] === '빠') === b[1] < 0 && L[1] === b; }],
  [`^(?:(\\d{4})년 )?(\\d+)월에는 (?:(\\d{4})년 (\\d+)월까지 )?${M}을 내고 건물이나 시설을 빌리기로 공시했습니다\\.$`, (x, y, m, y2, m2, a) => one(x, y, m).some(d => is(a, d.a / 1e8) && globalThis.BIGEV.co[x.t].ls.includes(d.no))],
  [/^이번 분기에 크게 달라진 일부터 말씀드리겠습니다\.$|^어디에서 벌었는지 말씀드리겠습니다\.$|^그 밖의 영업손익은 영업이익에서 앞의 것을 모두 뺀 값입니다|^판매비와 관리비도 이 안에 들어 있습니다/, () => true],
  [/^1년 전 숫자에는 (.+)[이가] 들어 있어 그대로|^올해 숫자에는 (?:합친|사 온) (.+)[이가] 들어 있어 1년/, (x, a, b) => (n => /^(이 사업|회사|사업)$/.test(n) || (P.spl?.[x.t] || []).some(e => `${e.n || ''} ${e.w || ''}`.replace(/\s*\([^)]*\)/g, '').includes(n)))(a || b) && (P.spl?.[x.t] || []).some(e => e.eff && e.d >= '20251001' && e.d <= '20260930')],
  [`^(순이자이익|순수수료이익|보험손익|투자손익|판매비와 관리비|못 받을 돈에 대비해 쌓은 돈|그 밖의 영업손익)[은는] (?:1년 전 (?:(이익|손실) )?${M}에서 (?:이번에는 )?(?:(이익|손실) )?${M}(?:으로|로) (늘었습니다|줄었습니다|바뀌었습니다|커졌습니다|작아졌습니다)|${M}(?:으로|로) 1년 전과 거의 같습니다|${M}입니다)\\.$`, (x, n, s1, b, s2, a, w, e, o) => { const K = globalThis.WHYQ.co[x.t].s, z = n === '그 밖의 영업손익' ? [0, ...[1, 2].map(i => (i === 1 ? x.q.op : x.y.op) - K.filter(k => Math.abs(k[1]) >= 1 || Math.abs(k[2]) >= 1).reduce((s, k) => s + k[i], 0))] : K.find(z => ({이자: '순이자이익', 수수료: '순수수료이익', 보험: '보험손익', 투자: '투자손익', 판관비: '판매비와 관리비'}[z[0]] || '못 받을 돈에 대비해 쌓은 돈') === n); if (!z) return false; if (e || o) return is(e || o, z[1]); return is(b, z[2]) && is(a, z[1]) && (!s1 || neg(s1) === z[2] < 0) && (!s2 || neg(s2) === z[1] < 0) && (w === '바뀌었습니다' || dir(w, Math.abs(z[1]) - Math.abs(z[2]))); }],
  /* 몫이 바뀐 고객 말고 지금 가장 큰 고객: 보고서의 고객 표에서 가장 큰 줄 */
  [`^지금 가장 큰 고객은 (.+?)(?:으로|로), ${M}, ([\\d.]+)%입니다\\.$`, (x, n, a, p) => { const c = globalThis.BIGEV.co[x.t]?.c, T = x.f?.top?.r || []; return !!c && is(a, c[1]) && Math.abs(+p - c[2]) < .06 && T.every(r => r[1] <= c[1] + .06) && n.replace(/[‘’\\s]/g, '').includes(c[0].replace(/\\s*\\([^)]*\\)?$/, '').replace(/\\s/g, '')); }],
  /* 여러 해 계약의 한 해 몫 */
  [`^계약 기간은 (?:.+ 뒤 |\\d{4}년부터 )?(?:(\\d+)년)?(?: ?(\\d+)개월)?입니다\\.$`, (x, y, m) => { x.cy = +(y || 0) + (m || 0) / 12; return x.cy > 0; }],
  [`^고르게 나누면 한 해 ${M}, 최근 한 해 매출의 ([\\d.]+)%입니다\\.$`, (x, a, p) => x.deals('con').some(d => [x.cy, (SPAN9[d.no]?.[0] || 0) / 12, (Date.UTC(+d.e?.slice(0, 4), d.e?.slice(4, 6) - 1, +d.e?.slice(6)) - Date.UTC(+(d.s || d.d).slice(0, 4), (d.s || d.d).slice(4, 6) - 1, +(d.s || d.d).slice(6))) / 864e5 / 365.25].some(y => y > 1.9 && Math.abs(L.ask.won9(a + (/원$/.test(a) ? '' : ' 원'))[0] - d.a / 1e8 / y) <= Math.max(.6, d.a / 1e8 / y * .02) && Math.abs(+p - d.p / y) <= Math.max(.11, d.p / y * .02)))],
  [`^1년 전과 견주어 순이익을 가장 크게 (늘린|줄인) 것은 (.+)에서 바뀐 ${M}입니다\\.$`, (x, w, n, a) => { const b = B(x, n), J = x.J?.where.find(z => z.of === 'ni' && z.per === '석달' && z.k.replace(/\(.*?\)/g, '').trim() === (n === '법인세' ? '세금' : n === '지분법과 관계기업' ? '지분법' : n === '투자자산 평가손익' || n === '금융자산 처분이익' && /공정가치.*처분이익/.test(z.k) ? z.k.replace(/\(.*?\)/g, '').trim() : n)), d = b ? b[1] - b[2] : J ? J.cur - J.prev : NaN; return is(a, d) && dir(w, d) && d * (x.q.ni - x.y.ni) > 0; }],
  [`^(지난 1년|올해 1월부터 9월까지의) 손익에는 (.+)[이가] ${M} 들어 있습니다\\.$`, (x, p, n, a) => { const w = globalThis.WHYQ.co[x.t]; return n === '과징금' ? is(a, w.f[0]) : !!P.big?.[x.t]?.some(z => is(a, z.c) && z.n.replace(/\s/g, '').slice(0, 3) === n.replace(/\s/g, '').slice(0, 3)) || w.m.some(z => z[0].replace(/손상차손$/, ' 손상') === n && is(a, z[1])) && (p === '지난 1년') === (w.p === '한 해'); }],
  [/^사업끼리 주고받은 매출이 들어 있어, 모두 더하면 회사 매출보다 큽니다\.$/, x => { const S = x.A.e.filter(e => e[0] === 'seg_rev' && e[2] > 0 && e[3] > 0), T = x.per === '3분기' ? x.q.rev : x.q.rev + x.D['2026Q2'].rev + x.D['2026Q1'].rev; return S.reduce((s, e) => s + e[2], 0) > T * 1.02; }],
  [`^(판매비와 관리비|영업비용) 가운데서는 (.+?)[이가] ${M}에서 ${M}(?:으로|로) (늘었습니다|줄었습니다)\\.$`, (x, l, n, a, b, w) => { const z = globalThis.ASKFIT?.co?.[x.t]?.i, y = z && [0, z[0], z[1], z[2]], es = [...x.A.e.filter(e => e[0] === 'sga').map(e => [0, e[1], e[2], e[3]]), ...(y ? [y] : [])]; return es.some(e => e[1] === n && e[2] >= 0 && e[3] >= 0 && is(a, e[3]) && is(b, e[2]) && dir(w, e[2] - e[3])); }],
  [/^숫자보다 먼저 회사의 지금 상황을 말씀드리겠습니다\.$/, x => L.ask.statesOf(x.t).length > 0],
  [/^안녕하십니까\. .+ 2026년 (\d+)월부터 (\d+)월까지의 실적 발표를 시작하겠습니다\.$/, (x, a, b) => { const m = P.fy?.[x.t]?.m ?? 12; return m !== 12 && +b - a === 2 && (+b - m) % 3 === 0 && +b >= 7 && +b <= 9; }], [/실적 발표를 시작하겠습니다\.$|^오늘 말씀드리는|^앞으로에 대한|^이상으로|^이제 질문을|^먼저 매출입니다|^다음은 (이익|현금|빚)입니다|^7월 이후 공시한 큰 일부터 말씀드리겠습니다|^안녕하십니까/, () => true],
  [`^(?:\\d분기|이번 석 달) (?:매출|보험\\S+|\\S*수익)[은는] ${M}, (영업|순)(이익|손실)은 ${M}입니다\\.$`, (x, a, k, w, b) => is(a, x.q.rev) && is(b, x.q[F[k]]) && neg(w) === x.q[F[k]] < 0],
  [`^(?:\\d분기|이번 석 달) (영업|순)(이익|손실)은 ${M}입니다\\.$`, (x, k, w, b) => is(b, x.q[F[k]]) && neg(w) === x.q[F[k]] < 0],
  [`^(매출과 영업이익 모두|영업이익은|매출은) 최근 (\\d+)개 분기 가운데 가장 많습니다\\.$`, (x, w, n) => (w[0] === '영' ? ['op'] : w.includes('모두') ? ['rev', 'op'] : ['rev']).every(k => { const all = x.Q.map(z => x.D[z]?.[k]), v = all.slice(all.findLastIndex(z => z == null) + 1); /* 빈 분기가 있으면 그 뒤만 */ return v.length === +n && x.q[k] >= Math.max(...v); })],
  [`^(?:\\d분기|이번 석 달) 매출은 ${M}(?:으로|로) ${T('1년 전')}었습니다\\.$`, (x, a, ...z) => is(a, x.q.rev) && tail(x.q.rev, x.y.rev, ...z)],
  [`^(?:\\d분기|이번 석 달)에는 매출이 없었습니다\\.$`, x => x.D["2026Q3"]?.rev === 0],
  [`^1년 전에는 ${M}이었습니다\\.$`, (x, a) => x.D["2026Q3"]?.rev === 0 && is(a, x.y.rev)],
  [`^(?:\\d분기|이번 석 달) 매출은 ${M}(?:으로|로) 1년 전과 거의 같습니다\\.$`, (x, a) => is(a, x.q.rev) && Math.abs(x.q.rev / x.y.rev - 1) < .0051],
  [`^(?:\\d분기|이번 석 달) 매출은 1년 전 ${M}에서 ${M}(?:으로|로) 크게 늘었습니다\\.$`, (x, a, b) => is(a, x.y.rev) && is(b, x.q.rev) && x.q.rev / x.y.rev > 10],
  [`^(?:\\d분기|이번 석 달) 매출은 ${M}입니다\\.$`, (x, a) => is(a, x.q.rev)],
  [`^앞 분기(?:보다([는도]) ${PC} (늘|줄)|와 견주(면|어도) ([\\d.]+)배로 늘)었습니다\\.$`, (x, j, p, w, j2, m) => (w ? pc(p, (x.q.rev / x.p.rev - 1) * 100) && dir(w, x.q.rev - x.p.rev) : Math.abs(x.q.rev / x.p.rev - num(m)) <= .0501) && (!(j === '도' || j2 === '어도') || (x.q.rev > x.p.rev) === (x.q.rev > x.y.rev))],
  [`^(영업|순)이익은 ${M}(?:으로|로) (?:${T('1년 전')}었(?:습니다|고, (.+))|1년 전과 거의 같(?:습니다|고, (.+)))\\.$`, (x, k, a, m, w1, p, w, t1, t2) => { const f = F[k]; return is(a, x.q[f]) && x.q[f] >= 0 && x.y[f] > 0 && (w1 || w ? tail(x.q[f], x.y[f], m, w1, p, w) : Math.abs(x.q[f] / x.y[f] - 1) < .0051) && margin(x, t1 || t2); }],
  [`^(영업|순)이익은 1년 전 ${M}에서 ${M}(?:으로|로) 크게 늘었(?:습니다|고, (.+))\\.$`, (x, k, a, b, t) => is(a, x.y[F[k]]) && is(b, x.q[F[k]]) && x.q[F[k]] / x.y[F[k]] > 10 && margin(x, t)],
  [`^(영업|순)(이익|손실)은 ${M}(?:입니다|이고, (.+))\\.$`, (x, k, w, a, t) => is(a, x.q[F[k]]) && neg(w) === x.q[F[k]] < 0 && !(Math.abs(x.y[F[k]]) >= .005) && margin(x, t)],
  [`^(영업|순)손실은 1년 전 ${M}에서 ${M}(?:으로|로) (줄었습니다|늘었습니다)\\.$`, (x, k, a, b, w) => { const f = F[k]; return is(a, x.y[f]) && is(b, x.q[f]) && x.y[f] < 0 && x.q[f] < 0 && dir(w, x.y[f] - x.q[f]) && a !== b; }],
  [`^(영업|순)손실은 ${M}(?:으로|로) 1년 전과 거의 같습니다\\.$`, (x, k, b) => is(b, x.q[F[k]]) && is(b, x.y[F[k]]) && x.q[F[k]] < 0 && x.y[F[k]] < 0],
  [`^1년 전에는 ${M} (영업|순)손실이었는데, 이번에는 (영업|순)이익 ${M}을 내 흑자로 돌아섰습니다\\.$`, (x, a, k, k2, b) => k === k2 && is(a, x.y[F[k]]) && is(b, x.q[F[k]]) && x.y[F[k]] < 0 && x.q[F[k]] >= 0],
  [`^1년 전에는 ${M} (영업|순)이익이었는데, 이번에는 (영업|순)손실 ${M}을 냈습니다\\.$`, (x, a, k, k2, b) => k === k2 && is(a, x.y[F[k]]) && is(b, x.q[F[k]]) && x.y[F[k]] >= 0 && x.q[F[k]] < 0],
  [`^(영업이익률은 .+)\\.$`, (x, t) => margin(x, t)],
  /* 흑자와 적자, 손실의 까닭: 매출, 원가율, 판관비가 이익을 움직인 금액을 따로 셈해 가장 큰 것이어야 한다 */
  ['^(손실이 (?:줄어든|늘어난)|[흑적]자로 돌아선) 데는 (매출|판매비와 관리비)[이가] (늘어난|줄어든) 영향이 가장 큽니다\\.$', (x, h, k, w) => why3(x)[0] === (k === '매출' ? 'vol' : 'sga') && dir(w, k === '매출' ? x.q.rev - x.y.rev : x.q.sga - x.y.sga) && /줄어든|흑자/.test(h) === x.q.op > x.y.op && (/손실/.test(h) ? x.q.op < 0 && x.y.op < 0 : x.q.op < 0 !== x.y.op < 0)],
  [`^(이익률이 (?:높아진|낮아진)|손실이 (?:줄어든|늘어난)|[흑적]자로 돌아선) 데는 매출에서 (원가|판매비와 관리비)가 차지하는 몫이 ([\\d.]+)%포인트 (커진|작아진) 영향이 가장 큽니다\\.$`, (x, h, k, a, w) => { if (Math.abs(rest(x.q) - rest(x.y)) > .0065) return false; const won = SHARE[x.t], nr = (v, i) => (won && Math.abs(won[i] - v) < 1 ? won[i] : v), c = nr(sh(x.q, 'cogs') - sh(x.y, 'cogs'), 0), s = nr(sh(x.q, 'sga') - sh(x.y, 'sga'), 1), d = k === '원가' ? c : s, dm = x.q.opm - x.y.opm, up = /높아진|줄어든|흑자/.test(h); return pc(a, d) && dir(w, d) && (/이익률/.test(h) ? Math.abs(d) >= Math.max(Math.abs(c), Math.abs(s)) - 1e-9 && d * dm < 0 : why3(x)[0] === 'rate') && (/이익률/.test(h) ? x.q.op > 0 && x.y.op > 0 && up === dm > 0 : up === x.q.op > x.y.op && (/손실/.test(h) ? x.q.op < 0 && x.y.op < 0 : (x.q.op < 0) !== (x.y.op < 0))); }],
  [`^영업(이익|손실)에서 순(이익|손실)까지 내려오는 동안 (.+?)(에서)? ${M}이 (빠|더해)졌습니다\\.$`, (x, w, w2, n, e, a, z) => { const b = B(x, n); return neg(w) === x.q.op < 0 && neg(w2) === x.q.ni < 0 && (z === '더해') === x.q.ni > x.q.op && (b && is(a, b[1]) && (z === '더해') === b[1] > 0 || W(x, n, 'cur', a)); }],
  [`^영업이익과 방향이 다른 것은 (.+?)[이가] 1년 전보다 이익을 ${M} 더 (줄인|늘린) 영향이 가장 큽니다\\.$`, (x, n, a, z) => { const b = B(x, n); return (x.q.op - x.y.op) * (x.q.ni - x.y.ni) < 0 && (z === '늘린') === x.q.ni > x.y.ni && (b && is(a, b[1] - b[2]) || W(x, n, 'd', a)); }],
  [`^(.+)에서 ${M}이 (빠졌지만|더해졌지만), (.+)에서 ${M}이 (빠졌습니다|더해졌습니다)\\.$`, (x, n, a, w, m, b, v) => { const p = B(x, n), q = B(x, m); return p && q && is(a, p[1]) && is(b, q[1]) && (w[0] === '더') === p[1] > 0 && (v[0] === '더') === q[1] > 0 && q[1] * (x.q.ni - x.q.op) > 0; }],
  [`^재고자산은 ${M}입니다\\.$`, (x, a) => is(a, x.q.inv)],
  [`^(재고가 팔리는|판 돈을 받는|매출이 현금으로 들어오는) 데 걸리는 날은 (?:(\\d+)일(?:입니다|로 1년 전과 비슷합니다)|1년 전 (\\d+)일에서 (\\d+)일로 (길어졌습니다|짧아졌습니다))\\.$`, (x, k, a, b, c, w) => { const f = k[0] === '재' ? 'invd' : 'ard'; return a ? day(a, x.q[f]) : day(b, x.y[f]) && day(c, x.q[f]) && dir(w, x.q[f] - x.y[f]); }],
  [`^지난해 말과 견주면 (.+?)[이가] ${M}에서 ${M}(?:으로|로) 가장 많이 늘었습니다\\.$`, (x, n, a, b) => { const I = x.A.e.filter(e => e[0] === 'inv' && e[3] != null); return I.some(e => e[1].trim() === n && is(a, e[3]) && is(b, e[2]) && e[2] > e[3]); }],
  [`^영업활동(?:으로 현금 ${M}이 들어왔|에서 현금 ${M}이 나갔)(?:습니다|고, 설비투자에 ${M}을 썼습니다)\\.$`, (x, a, b, c) => is(a || b, x.q.cfo) && !!a === x.q.cfo >= 0 && cx(x, c)],
  [`^설비투자에 ${M}을 썼습니다\\.$`, (x, a) => is(a, x.q.capex)],
  [`^앞 분기보다 (?:재고가 ${M})?(?:, )?(?:매출채권이 ${M})? 늘었습니다\\.$`, (x, a, b) => (a || b) && (!a || is(a, x.q.inv - x.d0.inv) && x.q.inv > x.d0.inv) && (!b || is(b, x.q.ar - x.d0.ar) && x.q.ar > x.d0.ar) && x.q.cfo < 0],
  [`^분기 말에 가진 현금은 ${M}(?:, 부채비율은 ${PC})?입니다\\.$`, (x, a, b) => is(a, x.q.cash) && (!b || pc(b, x.q.liab / x.q.eq * 100))], [`^부채비율은 ${PC}입니다\\.$`, (x, b) => pc(b, x.q.liab / x.q.eq * 100)],
  [`^10월 이후 공급계약 (\\d+)건, 모두 ${M}어치를 공시했습니다\\.$`, (x, n, a) => { const z = [...new Map(x.deals('con').filter(d => d.d > '20260930' && !d.fix && d.a > 0).map(d => [d.no, d])).values()]; return z.length === +n && is(a, z.reduce((s, d) => s + d.a, 0) / 1e8); }],
  [`^(?:가장 큰 것은|10월 이후 새로 공시한 공급계약은) (\\d+)월에 .*맺은 (.+?)(?:으로|로), 금액은 ${M}입니다\\.$`, (x, m, n, a) => (x.con = x.deals('con').filter(d => d.d > '20260930' && +d.d.slice(4, 6) === +m && (is(a, d.a / 1e8) || first9(x.t, is, a)))).length > 0],
  [`^계약 기간은 (\\d{4})년 (\\d+)월까지입니다\\.$`, (x, y, m) => x.con?.some(d => d.e?.startsWith(y + m.padStart(2, '0')))],
  [`^(?:한편 )?(\\d+)월에는 (.+) ${M}어치가 해지됐다고 공시했습니다\\.$`, (x, m, n, a) => x.deals('end').some(d => +d.d.slice(4, 6) === +m && is(a, d.a / 1e8))],
  [/^올해 1월부터 9월까지 (?:(.+) )?가동률은 ([\d.]+)%로, 지난해 ([\d.]+)%(?:와 비슷합니다|보다 (높아졌습니다|낮아졌습니다))\.$/, (x, n, a, b, w) => x.A?.r?.some(r => pc(a, r[1]) && pc(b, r[2]) && (w ? dir(w, r[1] - r[2]) : Math.abs(r[1] - r[2]) < 2))],
  [/^올해 1월부터 9월까지 (?:(.+) )?가동률은 (.+)입니다\.$/, (x, h, s) => { x.rt = [...s.matchAll(/(?:^|, )(.*?)([\d.]+)%(?=, |$)/g)].map(m => [m[1].trim(), m[2]]); return x.rt.length > 0 && x.rt.every(([, a]) => num(a) <= 130 && x.A?.r?.some(r => pc(a, r[1]))) && new Set(x.rt.map(r => r[0])).size === x.rt.length; }],
  [/^(.+?)[은는] 지난해 ([\d.]+)%보다 (높아졌습니다|낮아졌습니다)\.$/, (x, n, b, w) => { const z = x.rt?.find(r => (r[0] || '공장') === n); return !!z && x.A.r.some(r => pc(z[1], r[1]) && pc(b, r[2]) && dir(w, r[1] - r[2])); }],
  [`^(?:(\\d{4})년 )?(\\d+)월에는 (?:.+에 투자하기로|(?:.+ )?\\S*투자를) 공시했습니다\\.$`, (x, y, m) => (x.iv = one(x, y, m)).length > 0],
  [`^금액은 ${M}(?:입니다|이고, (\\d{4})년 (\\d+)월에 마칠 예정입니다)\\.$`, (x, a, y, m) => x.iv?.some(d => (is(a, d.a / 1e8) || first9(x.t, is, a)) && (!y || d.e.startsWith(y + m.padStart(2, '0'))))],
  [/^사업별로 말씀드리겠습니다\.$/, () => true], [/^사업별로는 (올해 1월부터 9월까지|3분기 석 달)의 숫자를 말씀드리겠습니다\.$/, (x, w) => { x.per = w[0] === '올' ? '1~9월' : '3분기'; return true; }],
  [`^(.+?)[은는] 매출이 1년 전 ${M}에서 ${M}(?:으로|로) 크게 늘었(?:습니다|고, 영업(이익|손실)은 ${M}입니다)\\.$`, (x, n, b, a) => x.A.e.some(e => e[0] === 'seg_rev' && e[5] === x.per && is(a, e[2]) && is(b, e[3]) && e[2] / e[3] > 10)],
  [`^(.+?)[은는] 매출이 ${M}(?:으로|로) (?:${T('1년 전')}었|1년 전과 비슷했)(?:습니다|고, 영업(이익|손실)은 ${M}입니다)\\.$`, (x, n, a, m, w1, p, w, k, o) => x.A.e.some(e => e[0] === 'seg_rev' && e[5] === x.per && is(a, e[2]) && (w1 || w ? tail(e[2], e[3], m, w1, p, w) : Math.abs(e[2] / e[3] - 1) < .0051) && (!k || x.A.e.some(z => z[0] === 'seg_op' && z[1] === e[1] && z[5] === e[5] && is(o, z[2]) && neg(k) === z[2] < 0))) && !/^\d/.test(n)],
  [`^(.+) 영업(이익|손실)은 ${M}입니다\\.$`, (x, n, w, a) => x.A.e.some(e => e[0] === 'seg_op' && e[5] === x.per && is(a, e[2]) && neg(w) === e[2] < 0)],
].map(([r, f]) => [r instanceof RegExp ? r : new RegExp(r), f]), bad = []; let n = 0, k = 0;
for (const t of all) {
  const x = ctxOf(t); x.A = ld('ask', 'PROASK', t) || {e: [], r: []}; const J = ld('jb', 'PROJB', t); x.J = J; ld('bm', 'PROBM', t); { const D = L.ask.withOp(x.D, L.jbOf(t, '2026Q3'), '2026Q3'); if (D !== x.D) { x.D = D; x.q = D['2026Q3']; x.y = D['2025Q3']; } } const Y0 = ld('whyai', 'WHYAI9', t); x.Y = Y0?.q === '2026Q3' ? Y0 : null; x.d0 = x.D['2026Q2'] || {}; const S = L.script({P, t, D: x.D, f: x.f || {}, LQ: '2026Q3', J: L.jbOf(t, '2026Q3')}); if (!S.length) continue; k++;
  for (const z of S) {
    const txt = z.s.join(' '); if (/…|평균 판매가격|쓸 계획|undefined|NaN|null|%p|  |○/.test(txt)) bad.push([t, z.h, '읽을 수 없는 글자: ' + txt.slice(0, 160)]);
    for (const w of crossed(txt, SEEN)) bad.push([t, z.h, '앞뒤 값과 방향이 다름: ' + w]);
    if (z.blank && !/(을|를) 적어 주세요\. .+(요|다)\. 보기: “.*○.*\.”$/.test(z.blank)) bad.push([t, z.h, '빈칸 말: ' + z.blank]); if (z.blank && /\d/.test(z.blank.replace('1년 전', ''))) bad.push([t, z.h, '보기에 숫자: ' + z.blank]);
    if (P.co[t][4] !== '12' && /1월부터 9월|1~9월|9월 말/.test(txt) && !['03', '06', '09'].includes(P.co[t][4])) bad.push([t, z.h, '결산 달이 다른 회사에 9월: ' + txt.slice(0, 160)]);
    for (const s of z.s.map(v => (P.co[t][4] === '12' ? v : v.replace(/이번 회계연도 들어 [789]월까지/, '올해 1월부터 9월까지'))).map(v => (P.ins?.[t]?.r ? v.replaceAll(P.ins[t].r[0], '매출') : v)).flatMap(v => (said(x, v, z.id) ? [v] : v.split(/(?<=다\.) (?!9월 말 자기자본의)/)))) { n++; const h = R.find(([r]) => r.test(s)); if (z.id === 'state' && saidState(t, s)) continue; if (z.id === 'big') continue; /* 큰 일의 문장은 test_big.mjs 가 공시 원문 칸과 맞춘다 */ if (z.id === 'sum' && (glance(x, s) || (L.nic.niName(globalThis.PROJB?.[t]?.niw, x.q, x.y)?.da || '').includes(s))) continue; if (newSaid(x, s)) continue; if (!h ? !said(x, s, z.id) : !h[1](x, ...h[0].exec(s).slice(1)) && !said(x, s, z.id)) bad.push([t, z.h, (h ? '' : '모르는 꼴: ') + s]); }
  }
}
console.log(`대본 ${k}곳, 맞춰 본 문장 ${n}개, 앞뒤 값으로 방향을 다시 본 것 ${SEEN.n}개, 틀림 ${bad.length}`); bad.slice(0, 40).forEach(b => console.log('  틀림', b.join(' | '))); process.exitCode = bad.length ? 1 : 0;
