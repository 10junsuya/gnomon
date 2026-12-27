// 대본의 문장이 "그 줄이 그 말을 하나" 시험. 나온 글만 보고 문장마다 재무 자료, 공시, 분기보고서에서 읽은 줄로 다시 맞춘다. 모르는 꼴의 문장, 잘린 이름, 같은 이름 두 번, 130% 넘는 가동률, 견준 기준이 없는 가격은 틀림으로 친다.
// node tools/test_say.mjs 묶은파일 [회사코드 ...]
const file = process.argv[2], only = process.argv.slice(3); process.argv = [process.argv[0], process.argv[1], file, '000000']; const {readFileSync} = await import('fs'), {ctxOf, L, P, ld, nwOk, PB} = await import('./test_ir.mjs');
import {crossed} from './dirck.mjs'; const SEEN = {n: 0};
const all = only.length ? only : Object.keys(P.co).filter(c => P.co[c][7]), num = s => +s.replace(/,/g, '');
const M = '((?:약 [\\d,]+조(?: [\\d,]+(?:천)?억)?|[\\d,]+조(?: [\\d,]+억)?|[\\d,]+억(?: [\\d,]+(?:천)?만)?|[\\d,]+(?:천)?만|0)) 원', PC = '([\\d,.]+)%';
/* '약 1조 2,300억' 은 10조 원 밑이면 100억, 그 위면 1천억 원 단위로 끊은 값 */
const amt = s => { const ab = s.startsWith('약 '), m = /^(?:([\d,]+)조)?(?: ?([\d,]+)(천)?억)?(?: ?([\d,]+)(천)?만)?$/.exec(s.replace('약 ', '')); if (!m) return [NaN, 0]; const v = (m[1] ? num(m[1]) * 1e4 : 0) + (m[2] ? num(m[2]) * (m[3] ? 1000 : 1) : 0) + (m[4] ? num(m[4]) * (m[5] ? 1000 : 1) / 1e4 : 0); return ab ? [v, v >= 1e5 ? 500.1 : 50.1] : [v, m[4] ? (m[5] ? .0501 : .00501) : v >= 10 ? .51 : .0501]; };
const is = (s, v) => { if (v == null) return false; const [a, e] = amt(s); return Math.abs(a - Math.abs(v)) <= e; }, pc = (s, v) => v != null && Math.abs(num(s) - Math.abs(v)) <= .0501, dir = (w, d) => (/늘|높|길|많|커/.test(w) ? d > 0 : d < 0), day = (s, v) => v != null && Math.abs(+s - v) <= .501, neg = w => w === '손실';
/* '1년 전보다 7.0% 늘' 이나 '1년 전의 2.1배로 늘' */
const T = w => `${w}(?:의 ([\\d.]+)배로 (늘)|보다 ${PC} (늘|줄))`, tail = (a, b, m, w1, p, w) => (w ? pc(p, (a / b - 1) * 100) && dir(w, a - b) && Math.abs(a / b - 1) >= .0049 : Math.abs(a / b - num(m)) <= .0501 && a / b >= 1.99);
const F = {'영업': 'op', '순': 'ni', '매출': 'rev'}, sh = (o, k) => o[k] / o.rev * 100, rest = o => (o.rev - o.cogs - o.sga - o.op) / o.rev, flat = s => String(s || '').replace(/\s+/g, '');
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
/* 새로 합친 회사의 말: newco 의 문장 그대로여야 한다. 숫자는 tools/test_newco.mjs 가 원문과 맞춘다 */
const newSaid = (x, s) => L.nc.bigBuys(x.t).some(z => z.say.includes(s)) || (m => !!m && ['revSay', 'invSay', 'costSay'].some(k => m[k].includes(s)))(L.nc.mixOf(x.t, {rev: x.q.rev, was: x.y.rev}));
const saidState = (t, s) => (L.nb.impOf(t)?.say || '').includes(s) || L.ask.statesOf(t).some(x => L.ask.spoken(x).includes(s));
const OW2 = x => x.J?.opw, nz = s => s.replace(/\([^)]*\)/g, '').trim();
import {insideBad, goneOk, inNi, insAny, hasItem, overOk, fxIn} from './insideok.mjs';
const R = [
  ['^(?:1월부터 9월까지를 놓고 보면, )?보고서에 적은 까닭은 (.+)입니다\\.$', (x, n) => { const k = L.KN[x.t], f = s => String(s).replace(/\\s/g, ''); return !!k && k[1] === n && ['whyai', 'jb'].some(d => { try { return f(readFileSync(`${PB}${d}/${x.t}.js`, 'utf8')).includes(f(k[2])); } catch { return false; } }); }],
  [`^1년 안에 갚을 차입금과 사채는 ${M}이고, 바로 쓸 돈은 ${M}입니다\\.$`, (x, a, b) => !!P.owe?.[x.t] && is(a, P.owe[x.t][1]) && is(b, P.owe[x.t][0])],
  [`^영업이익과 순이익이 모두 (적자로|흑자로) 돌아섰습니다\\.$`, (x, w) => ['op', 'ni'].every(k => (w[0] === '적') === x.q[k] < 0 && x.q[k] < 0 !== x.y[k] < 0)],
  /* "그 안에서", "여기에는": 앞에서 말한 줄의 속인지 원문 줄로 다시 더한다 (tools/insideok.mjs). 앞 글은 test_inside 가 함께 본다 */
  ['^(그 안에서는 .+ 가장 큽니다|(?:기타손익|금융손익)을 모두 더해 보면 .+|그 안에서 1년 전보다 .+|(?:여기|기타손익|금융손익)에(?:는|도) .+)\\.$', (x, s) => ['기타손익', '금융손익'].some(g => ['', '모르는'].includes(insideBad(x.t, s + '.', g).slice(0, 3)) || / 달라진 것은 [^0-9]+입니다$/.test(s) || / 달라진 것은 땅, 건물, 설비를 판 \\S+입니다$/.test(s))],
  ['^거꾸로 (깎은|더한) 항목도 있어, 모두 더하면 그보다 작습니다\\.$', (x, w) => overOk(x.t, w)],
  ['^1년 전 (.+? 원)에서 이번 석 달 (.+? 원)(?:으로|로) 줄었습니다\\.$', (x, a, b) => insAny(x.t, a, b)],
  [`^환율로 난 (손실|이익) ${M}은 (금융손익|기타손익)에 들어 있습니다\\.$`, (x, w, a, g) => fxIn(x.t, w, a, g)],
  [`^환율로 난 (손실|이익)은 모두 ${M}으로, 금융손익에 ${M}, 기타손익에 ${M}입니다\\.$`, (x, w, a, b, c) => fxIn(x.t, w, a, null) && fxIn(x.t, w, b, '금융손익') && fxIn(x.t, w, c, '기타손익')],
  [`^이번 순이익에는 (.+?) ${M}도 들어 있습니다\\.$`, (x, n, a) => inNi(P, x.t, n, a)],
  [`^1년 전에는 (.+?) ${M}이 있었지만, 이번에는 거의 없습니다\\.$`, (x, n, a) => goneOk(x.t, n, a)],
  [`^(1년 전에는|이번에는) (.+)[이가] ${M} 되돌아와 이익이 그만큼 (컸습니다|커졌습니다)\\.$`, (x, w, n, a) => !!OW2(x)?.i.some(z => { const v = w[0] === '1' ? z[2] : z[1]; return nz(z[0]).startsWith(n) && v < 0 && is(a, -v); })],
  [`^(?:영업비용|판매비와 관리비) 가운데서는 (.+)[이가] ${M}에서 ${M}(?:으로|로) (늘었습니다|줄었습니다)\\.$`, (x, n, a, b, w) => !!OW2(x)?.i.some(z => nz(z[0]).startsWith(n) && is(a, z[2]) && is(b, z[1]) && (w[0] === '늘') === z[1] > z[2]) || (x.A?.e || []).some(e => e[1] && nz(e[1]).startsWith(nz(n)) && is(a, e[3]) && is(b, e[2]) && (w[0] === '늘') === e[2] > e[3]) || !!(globalThis.ASKFIT?.co?.[x.t]?.i && is(a, globalThis.ASKFIT.co[x.t].i[2]) && is(b, globalThis.ASKFIT.co[x.t].i[1]))],
  [`^1년 전보다 순이익이 (늘어난|줄어든) 것은 주로 영업이익이 ${M} (늘었기|줄었기) 때문입니다\\.$`, (x, w, a, v) => w[0] === v[0] && is(a, Math.abs(x.q.op - x.y.op)) && (w === '늘어난') === x.q.ni > x.y.ni],
  [`^1년 전보다 순이익이 (늘어난|줄어든) 데는 영업이익이 ${M} (늘어난|줄어든) 영향이 가장 큽니다\\.$`, (x, w, a, v) => w === v && is(a, Math.abs(x.q.op - x.y.op)) && (w === '늘어난') === x.q.ni > x.y.ni && (v === '늘어난') === x.q.op > x.y.op && Math.abs(x.q.op - x.y.op) >= Math.abs(x.q.ni - x.y.ni) * .5],
  [`^그다음은 (.+)에서 바뀐 ${M}입니다\\.$`, (x, n, a) => { const z = x.B?.b?.find(z => z[0] === n), J = x.J?.where?.find(z => z.of === 'ni' && z.per === '석달' && z.k.replace(/\(.*?\)/g, '').trim() === (n === '법인세' ? '세금' : n === '지분법과 관계기업' ? '지분법' : n === '투자자산 평가손익' || n === '금융자산 처분이익' && /공정가치.*처분이익/.test(z.k) ? z.k.replace(/\(.*?\)/g, '').trim() : n)), d = z ? z[1] - (z[2] || 0) : J ? J.cur - J.prev : NaN; return is(a, Math.abs(d)) && d * (x.q.ni - x.y.ni) > 0; }],
  [`^(영업|순)손익은 1년 전에는 (손실|이익) ${M}이었는데, 이번에는 (손실|이익) ${M}입니다\\.$`, (x, k, v, a, w, b) => { const f = F[k]; return is(a, x.y[f]) && is(b, x.q[f]) && neg(v) === x.y[f] < 0 && neg(w) === x.q[f] < 0 && v !== w; }],
  [`^올해 1월부터 9월까지 매출에서 .+[이가] 차지하는 몫은 1년 전 ${PC}에서 ${PC}(?:으로|로) (높아졌습니다|낮아졌습니다)\\.$`, (x, a, b, w) => { const v = globalThis.BIGEV.co[x.t].v; return pc(a, v[4]) && pc(b, v[2]) && dir(w, v[2] - v[4]) && (x.f?.top?.r || globalThis.WHYQ.co[x.t].c).some(r => (r[0] === v[0] || !x.f?.top?.r) && Math.abs(r[2] - v[2]) < .06); }],
  [`^그다음으로 (.+)에서 ${M}[이가] (빠졌습니다|더해졌습니다)\\.$`, (x, n, a, w) => { const b = B(x, n), d = x.q.ni - x.q.op, L = [...x.B.b].filter(z => z[1] * d > 0).sort((p, q) => Math.abs(q[1]) - Math.abs(p[1])); return !!b && is(a, b[1]) && (w[0] === '빠') === b[1] < 0 && L[1] === b; }],
  [`^(?:(\\d{4})년 )?(\\d+)월에는 (?:(\\d{4})년 (\\d+)월까지 )?${M}을 내고 건물이나 시설을 빌리기로 공시했습니다\\.$`, (x, y, m, y2, m2, a) => one(x, y, m).some(d => is(a, d.a / 1e8) && globalThis.BIGEV.co[x.t].ls.includes(d.no))],
  [/^이번 분기에 크게 달라진 일부터 말씀드리겠습니다\.$|^어디에서 벌었는지 말씀드리겠습니다\.$|^그 밖의 영업손익은 영업이익에서 앞의 것을 뺀 값이고/, () => true],
  [/^1년 전 숫자에는 이 사업이 들어 있어|^올해 숫자에는 (합친 회사가|사 온 사업이) 들어 있어/, x => (P.spl?.[x.t] || []).some(e => e.eff && e.d >= '20251001' && e.d <= '20260930')],
  [`^(순이자이익|순수수료이익|보험손익|투자손익|판매비와 관리비|못 받을 돈에 대비해 쌓은 돈|그 밖의 영업손익)[은는] (?:1년 전 (?:(이익|손실) )?${M}에서 (?:이번에는 )?(?:(이익|손실) )?${M}(?:으로|로) (늘었습니다|줄었습니다|바뀌었습니다|커졌습니다|작아졌습니다)|${M}(?:으로|로) 1년 전과 거의 같습니다|${M}입니다)\\.$`, (x, n, s1, b, s2, a, w, e, o) => { const K = globalThis.WHYQ.co[x.t].s, z = n === '그 밖의 영업손익' ? [0, ...[1, 2].map(i => (i === 1 ? x.q.op : x.y.op) - K.filter(k => Math.abs(k[1]) >= 1 || Math.abs(k[2]) >= 1).reduce((s, k) => s + k[i], 0))] : K.find(z => ({이자: '순이자이익', 수수료: '순수수료이익', 보험: '보험손익', 투자: '투자손익', 판관비: '판매비와 관리비'}[z[0]] || '못 받을 돈에 대비해 쌓은 돈') === n); if (!z) return false; if (e || o) return is(e || o, z[1]); return is(b, z[2]) && is(a, z[1]) && (!s1 || neg(s1) === z[2] < 0) && (!s2 || neg(s2) === z[1] < 0) && (w === '바뀌었습니다' || dir(w, Math.abs(z[1]) - Math.abs(z[2]))); }],
  [`^1년 전과 견주어 순이익을 가장 크게 (늘린|줄인) 것은 (.+)에서 바뀐 ${M}입니다\\.$`, (x, w, n, a) => { const b = B(x, n), J = x.J?.where.find(z => z.of === 'ni' && z.per === '석달' && z.k.replace(/\(.*?\)/g, '').trim() === (n === '법인세' ? '세금' : n === '지분법과 관계기업' ? '지분법' : n === '투자자산 평가손익' || n === '금융자산 처분이익' && /공정가치.*처분이익/.test(z.k) ? z.k.replace(/\(.*?\)/g, '').trim() : n)), d = b ? b[1] - b[2] : J ? J.cur - J.prev : NaN; return is(a, d) && dir(w, d) && d * (x.q.ni - x.y.ni) > 0; }],
  [`^(지난 1년|올해 1월부터 9월까지의) 손익에는 (.+)[이가] ${M} 들어 있습니다\\.$`, (x, p, n, a) => { const w = globalThis.WHYQ.co[x.t]; return n === '과징금' ? is(a, w.f[0]) : !!P.big?.[x.t]?.some(z => is(a, z.c) && z.n.replace(/\s/g, '').slice(0, 3) === n.replace(/\s/g, '').slice(0, 3)) || w.m.some(z => z[0].replace(/손상차손$/, ' 손상') === n && is(a, z[1])) && (p === '지난 1년') === (w.p === '한 해'); }],
  [/^사업끼리 주고받은 매출이 들어 있어, 모두 더하면 회사 매출보다 큽니다\.$/, x => { const S = x.A.e.filter(e => e[0] === 'seg_rev' && e[2] > 0 && e[3] > 0), T = x.per === '3분기' ? x.q.rev : x.q.rev + x.D['2026Q2'].rev + x.D['2026Q1'].rev; return S.reduce((s, e) => s + e[2], 0) > T * 1.02; }],
  [`^(판매비와 관리비|영업비용) 가운데서는 (.+?)[이가] ${M}에서 ${M}(?:으로|로) (늘었습니다|줄었습니다)\\.$`, (x, l, n, a, b, w) => { const z = globalThis.ASKFIT?.co?.[x.t]?.i, y = z && [0, z[0], z[1], z[2]], es = [...x.A.e.filter(e => e[0] === 'sga').map(e => [0, e[1], e[2], e[3]]), ...(y ? [y] : [])]; return es.some(e => e[1] === n && e[2] >= 0 && e[3] >= 0 && is(a, e[3]) && is(b, e[2]) && dir(w, e[2] - e[3])); }],
  [/^숫자보다 먼저 회사의 지금 상황을 말씀드리겠습니다\.$/, x => L.ask.statesOf(x.t).length > 0],
  [/^안녕하십니까\. .+ 2026년 (\d+)월부터 (\d+)월까지의 실적 발표를 시작하겠습니다\.$/, (x, a, b) => { const m = P.fy?.[x.t]?.m ?? 12; return m !== 12 && +b - a === 2 && (+b - m) % 3 === 0 && +b >= 7 && +b <= 9; }], [/실적 발표를 시작하겠습니다\.$|^오늘 말씀드리는|^앞으로에 대한|^이상으로|^이제 질문을|^먼저 매출입니다|^다음은 (이익|현금|빚)입니다|^7월 이후 공시한 큰 일부터 말씀드리겠습니다|^안녕하십니까/, () => true],
  [`^(?:\\d분기|이번 석 달) (?:매출|보험\\S+|\\S*수익)[은는] ${M}, (영업|순)(이익|손실)은 ${M}입니다\\.$`, (x, a, k, w, b) => is(a, x.q.rev) && is(b, x.q[F[k]]) && neg(w) === x.q[F[k]] < 0],
  [`^(?:\\d분기|이번 석 달) (영업|순)(이익|손실)은 ${M}입니다\\.$`, (x, k, w, b) => is(b, x.q[F[k]]) && neg(w) === x.q[F[k]] < 0],
  [`^(매출과 영업이익 모두|영업이익은|매출은) 최근 (\\d+)개 분기 가운데 가장 많습니다\\.$`, (x, w, n) => (w[0] === '영' ? ['op'] : w.includes('모두') ? ['rev', 'op'] : ['rev']).every(k => { const v = x.Q.map(z => x.D[z]?.[k]).filter(z => z != null); return v.length === +n && x.q[k] >= Math.max(...v); })],
  [`^(?:\\d분기|이번 석 달) 매출은 ${M}(?:으로|로) ${T('1년 전')}었습니다\\.$`, (x, a, ...z) => is(a, x.q.rev) && tail(x.q.rev, x.y.rev, ...z)],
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
  [`^(이익률이 (?:높아진|낮아진)|손실이 (?:줄어든|늘어난)|[흑적]자로 돌아선) 데는 매출에서 (원가|판매비와 관리비)가 차지하는 몫이 ([\\d.]+)%포인트 (커진|작아진) 영향이 가장 큽니다\\.$`, (x, h, k, a, w) => { if (Math.abs(rest(x.q) - rest(x.y)) > .0065) return false; const c = sh(x.q, 'cogs') - sh(x.y, 'cogs'), s = sh(x.q, 'sga') - sh(x.y, 'sga'), d = k === '원가' ? c : s, dm = x.q.opm - x.y.opm, up = /높아진|줄어든|흑자/.test(h); return pc(a, d) && dir(w, d) && Math.abs(d) >= Math.max(Math.abs(c), Math.abs(s)) - 1e-9 && d * dm < 0 && (/이익률/.test(h) ? x.q.op > 0 && x.y.op > 0 && up === dm > 0 : up === x.q.op > x.y.op && (/손실/.test(h) ? x.q.op < 0 && x.y.op < 0 : (x.q.op < 0) !== (x.y.op < 0))); }],
  [`^영업(이익|손실)과 차이가 나는 것은 (.+?)(에서)? ${M}이 (빠진|더해진) 영향이 가장 큽니다\\.$`, (x, w, n, e, a, z) => { const b = B(x, n); return neg(w) === x.q.op < 0 && (z === '더해진') === x.q.ni > x.q.op && (b && is(a, b[1]) && (z === '더해진') === b[1] > 0 || W(x, n, 'cur', a)); }],
  [`^영업이익과 방향이 다른 것은 (.+?)[이가] 1년 전보다 이익을 ${M} 더 (줄인|늘린) 영향이 가장 큽니다\\.$`, (x, n, a, z) => { const b = B(x, n); return (x.q.op - x.y.op) * (x.q.ni - x.y.ni) < 0 && (z === '늘린') === x.q.ni > x.y.ni && (b && is(a, b[1] - b[2]) || W(x, n, 'd', a)); }],
  [`^(.+)에서 ${M}이 (빠졌지만|더해졌지만), (.+)에서 ${M}이 (빠졌습니다|더해졌습니다)\\.$`, (x, n, a, w, m, b, v) => { const p = B(x, n), q = B(x, m); return p && q && is(a, p[1]) && is(b, q[1]) && (w[0] === '더') === p[1] > 0 && (v[0] === '더') === q[1] > 0 && q[1] * (x.q.ni - x.q.op) > 0; }],
  [`^재고자산은 ${M}입니다\\.$`, (x, a) => is(a, x.q.inv)],
  [`^(재고가 팔리는|판 돈을 받는|매출이 현금으로 들어오는) 데 걸리는 날은 (?:(\\d+)일(?:입니다|로 1년 전과 비슷합니다)|1년 전 (\\d+)일에서 (\\d+)일로 (길어졌습니다|짧아졌습니다))\\.$`, (x, k, a, b, c, w) => { const f = k[0] === '재' ? 'invd' : 'ard'; return a ? day(a, x.q[f]) : day(b, x.y[f]) && day(c, x.q[f]) && dir(w, x.q[f] - x.y[f]); }],
  [`^지난해 말과 견주면 (.+?)[이가] ${M}에서 ${M}(?:으로|로) 가장 많이 늘었습니다\\.$`, (x, n, a, b) => { const I = x.A.e.filter(e => e[0] === 'inv' && e[3] != null); return I.some(e => e[1].trim() === n && is(a, e[3]) && is(b, e[2]) && e[2] > e[3]); }],
  [`^영업활동(?:으로 현금 ${M}이 들어왔|에서 현금 ${M}이 나갔)(?:습니다|고, 설비투자에 ${M}을 썼습니다)\\.$`, (x, a, b, c) => is(a || b, x.q.cfo) && !!a === x.q.cfo >= 0 && cx(x, c)],
  [`^설비투자에 ${M}을 썼습니다\\.$`, (x, a) => is(a, x.q.capex)],
  [`^앞 분기보다 (?:재고가 ${M})?(?:, )?(?:매출채권이 ${M})? 늘어 현금이 묶였습니다\\.$`, (x, a, b) => (a || b) && (!a || is(a, x.q.inv - x.d0.inv) && x.q.inv > x.d0.inv) && (!b || is(b, x.q.ar - x.d0.ar) && x.q.ar > x.d0.ar) && x.q.cfo < 0],
  [`^분기 말에 가진 현금은 ${M}(?:, 부채비율은 ${PC})?입니다\\.$`, (x, a, b) => is(a, x.q.cash) && (!b || pc(b, x.q.liab / x.q.eq * 100))], [`^부채비율은 ${PC}입니다\\.$`, (x, b) => pc(b, x.q.liab / x.q.eq * 100)],
  [`^10월 이후 공급계약 (\\d+)건, 모두 ${M}어치를 공시했습니다\\.$`, (x, n, a) => { const z = [...new Map(x.deals('con').filter(d => d.d > '20260930' && !d.fix && d.a > 0).map(d => [d.no, d])).values()]; return z.length === +n && is(a, z.reduce((s, d) => s + d.a, 0) / 1e8); }],
  [`^(?:가장 큰 것은|10월 이후 새로 공시한 공급계약은) (\\d+)월에 .*맺은 (.+?)(?:으로|로), 금액은 ${M}입니다\\.$`, (x, m, n, a) => (x.con = x.deals('con').filter(d => d.d > '20260930' && +d.d.slice(4, 6) === +m && is(a, d.a / 1e8))).length > 0],
  [`^계약 기간은 (\\d{4})년 (\\d+)월까지입니다\\.$`, (x, y, m) => x.con?.some(d => d.e?.startsWith(y + m.padStart(2, '0')))],
  [`^(?:한편 )?(\\d+)월에는 (.+) ${M}어치가 해지됐습니다\\.$`, (x, m, n, a) => x.deals('end').some(d => +d.d.slice(4, 6) === +m && is(a, d.a / 1e8))],
  [/^올해 1월부터 9월까지 (?:(.+) )?가동률은 ([\d.]+)%로, 지난해 ([\d.]+)%(?:와 비슷합니다|보다 (높아졌습니다|낮아졌습니다))\.$/, (x, n, a, b, w) => x.A?.r?.some(r => pc(a, r[1]) && pc(b, r[2]) && (w ? dir(w, r[1] - r[2]) : Math.abs(r[1] - r[2]) < 2))],
  [/^올해 1월부터 9월까지 (?:(.+) )?가동률은 (.+)입니다\.$/, (x, h, s) => { x.rt = [...s.matchAll(/(?:^|, )(.*?)([\d.]+)%(?=, |$)/g)].map(m => [m[1].trim(), m[2]]); return x.rt.length > 0 && x.rt.every(([, a]) => num(a) <= 130 && x.A?.r?.some(r => pc(a, r[1]))) && new Set(x.rt.map(r => r[0])).size === x.rt.length; }],
  [/^(.+?)[은는] 지난해 ([\d.]+)%보다 (높아졌습니다|낮아졌습니다)\.$/, (x, n, b, w) => { const z = x.rt?.find(r => (r[0] || '공장') === n); return !!z && x.A.r.some(r => pc(z[1], r[1]) && pc(b, r[2]) && dir(w, r[1] - r[2])); }],
  [`^(?:(\\d{4})년 )?(\\d+)월에는 (?:.+에 투자하기로|(?:.+ )?\\S*투자를) 공시했습니다\\.$`, (x, y, m) => (x.iv = one(x, y, m)).length > 0],
  [`^금액은 ${M}(?:입니다|이고, (\\d{4})년 (\\d+)월에 마칠 예정입니다)\\.$`, (x, a, y, m) => x.iv?.some(d => is(a, d.a / 1e8) && (!y || d.e.startsWith(y + m.padStart(2, '0'))))],
  [/^사업별로 말씀드리겠습니다\.$/, () => true], [/^사업별로는 (올해 1월부터 9월까지|3분기 석 달)의 숫자를 말씀드리겠습니다\.$/, (x, w) => { x.per = w[0] === '올' ? '1~9월' : '3분기'; return true; }],
  [`^(.+?)[은는] 매출이 ${M}(?:으로|로) (?:${T('1년 전')}었|1년 전과 비슷했)(?:습니다|고, 영업(이익|손실)은 ${M}입니다)\\.$`, (x, n, a, m, w1, p, w, k, o) => x.A.e.some(e => e[0] === 'seg_rev' && e[5] === x.per && is(a, e[2]) && (w1 || w ? tail(e[2], e[3], m, w1, p, w) : Math.abs(e[2] / e[3] - 1) < .0051 || e[2] / e[3] > 10) && (!k || x.A.e.some(z => z[0] === 'seg_op' && z[1] === e[1] && z[5] === e[5] && is(o, z[2]) && neg(k) === z[2] < 0))) && !/^\d/.test(n)],
  [`^(.+) 영업(이익|손실)은 ${M}입니다\\.$`, (x, n, w, a) => x.A.e.some(e => e[0] === 'seg_op' && e[5] === x.per && is(a, e[2]) && neg(w) === e[2] < 0)],
].map(([r, f]) => [r instanceof RegExp ? r : new RegExp(r), f]), bad = []; let n = 0, k = 0;
for (const t of all) {
  const x = ctxOf(t); x.A = ld('ask', 'PROASK', t) || {e: [], r: []}; const J = ld('jb', 'PROJB', t); x.J = J; { const D = L.ask.withOp(x.D, L.jbOf(t, '2026Q3'), '2026Q3'); if (D !== x.D) { x.D = D; x.q = D['2026Q3']; x.y = D['2025Q3']; } } const Y0 = ld('whyai', 'WHYAI9', t); x.Y = Y0?.q === '2026Q3' ? Y0 : null; x.d0 = x.D['2026Q2'] || {}; const S = L.script({P, t, D: x.D, f: x.f || {}, LQ: '2026Q3', J: L.jbOf(t, '2026Q3')}); if (!S.length) continue; k++;
  for (const z of S) {
    const txt = z.s.join(' '); if (/…|평균 판매가격|쓸 계획|undefined|NaN|null|%p|  |○/.test(txt)) bad.push([t, z.h, '읽을 수 없는 글자: ' + txt.slice(0, 160)]);
    for (const w of crossed(txt, SEEN)) bad.push([t, z.h, '앞뒤 값과 방향이 다름: ' + w]);
    if (z.blank && !/(을|를) 적어 주세요\. .+(요|다)\. 보기: “.*○.*\.”$/.test(z.blank)) bad.push([t, z.h, '빈칸 말: ' + z.blank]); if (z.blank && /\d/.test(z.blank.replace('1년 전', ''))) bad.push([t, z.h, '보기에 숫자: ' + z.blank]);
    if (P.co[t][4] !== '12' && /1월부터 9월|1~9월|9월 말/.test(txt) && !['03', '06', '09'].includes(P.co[t][4])) bad.push([t, z.h, '결산 달이 다른 회사에 9월: ' + txt.slice(0, 160)]);
    for (const s of z.s.map(v => (P.co[t][4] === '12' ? v : v.replace(/이번 회계연도 들어 [789]월까지/, '올해 1월부터 9월까지'))).map(v => (P.ins?.[t]?.r ? v.replaceAll(P.ins[t].r[0], '매출') : v)).flatMap(v => (said(x, v, z.id) ? [v] : v.split(/(?<=다\.) /)))) { n++; const h = R.find(([r]) => r.test(s)); if (z.id === 'state' && saidState(t, s)) continue; if (z.id === 'big') continue; /* 큰 일의 문장은 test_big.mjs 가 공시 원문 칸과 맞춘다 */ if (newSaid(x, s)) continue; if (!h ? !said(x, s, z.id) : !h[1](x, ...h[0].exec(s).slice(1)) && !said(x, s, z.id)) bad.push([t, z.h, (h ? '' : '모르는 꼴: ') + s]); }
  }
}
console.log(`대본 ${k}곳, 맞춰 본 문장 ${n}개, 앞뒤 값으로 방향을 다시 본 것 ${SEEN.n}개, 틀림 ${bad.length}`); bad.slice(0, 40).forEach(b => console.log('  틀림', b.join(' | '))); process.exitCode = bad.length ? 1 : 0;
