// 대본의 문장이 "그 줄이 그 말을 하나" 시험. 나온 글만 보고 문장마다 재무 자료, 공시, 분기보고서에서 읽은 줄로 다시 맞춘다. 모르는 꼴의 문장, 잘린 이름, 같은 이름 두 번, 130% 넘는 가동률, 견준 기준이 없는 가격은 틀림으로 친다.
// node tools/test_say.mjs 묶은파일 [회사코드 ...]
const file = process.argv[2], only = process.argv.slice(3); process.argv = [process.argv[0], process.argv[1], file, '000000']; const {ctxOf, L, P, ld} = await import('./test_ir.mjs');
const all = only.length ? only : Object.keys(P.co).filter(c => P.co[c][7]), num = s => +s.replace(/,/g, '');
const M = '((?:[\\d,]+조(?: [\\d,]+억)?|[\\d,]+억(?: [\\d,]+(?:천)?만)?|[\\d,]+(?:천)?만|0))(?: 원)?', PC = '([\\d,.]+)%';
const amt = s => { const m = /^(?:([\d,]+)조)?(?: ?([\d,]+)억)?(?: ?([\d,]+)(천)?만)?$/.exec(s); if (!m) return [NaN, 0]; const v = (m[1] ? num(m[1]) * 1e4 : 0) + (m[2] ? num(m[2]) : 0) + (m[3] ? num(m[3]) * (m[4] ? 1000 : 1) / 1e4 : 0); return [v, m[3] ? (m[4] ? .0501 : .00501) : v >= 10 ? .51 : .0501]; };
const is = (s, v) => { if (v == null) return false; const [a, e] = amt(s); return Math.abs(a - Math.abs(v)) <= e; }, pc = (s, v) => v != null && Math.abs(num(s) - Math.abs(v)) <= .0501, dir = (w, d) => (/늘|높|길|많/.test(w) ? d > 0 : d < 0), day = (s, v) => v != null && Math.abs(+s - v) <= .501, neg = w => w === '손실';
/* '1년 전보다 7.0% 늘었습니다' 같은 꼬리 */
const TAIL = `(?:과 거의 같습니다|의 ([\\d.]+)배입니다|보다 ${PC} (늘었습니다|줄었습니다))`, tail = (a, b, m, p, w) => (w ? pc(p, (a / b - 1) * 100) && dir(w, a - b) : m ? Math.abs(a / b - num(m)) <= .0501 : Math.abs(a / b - 1) < .005);
const F = {'영업': 'op', '순': 'ni'};
const R = [
  [/실적 발표를 시작하겠습니다\.$|^오늘 말씀드리는|^앞으로에 대한|^이상으로|^이제 질문을|^먼저 매출입니다|^현금 흐름을|^다음은 이익입니다|^안녕하십니까/, () => true],
  [`^(?:\\d분기|이번 석 달) 매출은 ${M}, (영업|순)(이익|손실)은 ${M}입니다\\.$`, (x, a, k, w, b) => is(a, x.q.rev) && is(b, x.q[F[k]]) && neg(w) === x.q[F[k]] < 0],
  [`^(?:\\d분기|이번 석 달) (영업|순)(이익|손실)은 ${M}입니다\\.$`, (x, k, w, b) => is(b, x.q[F[k]]) && neg(w) === x.q[F[k]] < 0],
  [`^(매출과 영업이익 모두|영업이익은|매출은) 최근 (\\d+)개 분기 가운데 가장 많습니다\\.$`, (x, w, n) => (w[0] === '영' ? ['op'] : w.includes('모두') ? ['rev', 'op'] : ['rev']).every(k => { const v = x.Q.map(z => x.D[z]?.[k]).filter(z => z != null); return v.length === +n && x.q[k] >= Math.max(...v); })],
  [`^(?:\\d분기|이번 석 달) 매출은 ${M}(?:으로|로) 1년 전${TAIL}\\.$`, (x, a, m, p, w) => is(a, x.q.rev) && tail(x.q.rev, x.y.rev, m, p, w)],
  [`^(?:\\d분기|이번 석 달) 매출은 ${M}입니다\\.$`, (x, a) => is(a, x.q.rev)],
  [`^앞 분기와 견주면 (?:거의 같습니다|([\\d.]+)배입니다|${PC} (늘었습니다|줄었습니다))\\.$`, (x, m, p, w) => tail(x.q.rev, x.p.rev, m, p, w)],
  [`^(영업|순)이익은 ${M}(?:으로|로) 1년 전${TAIL}\\.$`, (x, k, a, m, p, w) => is(a, x.q[F[k]]) && x.q[F[k]] >= 0 && x.y[F[k]] > 0 && tail(x.q[F[k]], x.y[F[k]], m, p, w)],
  [`^(영업|순)(이익|손실)은 ${M}입니다\\.$`, (x, k, w, a) => { x.k = F[k]; return is(a, x.q[F[k]]) && neg(w) === x.q[F[k]] < 0; }],
  [`^1년 전 손실 ${M}보다 (거의 줄지 않았습니다|줄었습니다|늘었습니다)\\.$`, (x, a, w) => is(a, x.y[x.k]) && x.y[x.k] < 0 && x.q[x.k] < 0 && (w[0] === '거' ? Math.abs(x.q[x.k] / x.y[x.k] - 1) < .005 : dir(w, x.y[x.k] - x.q[x.k]))],
  [`^1년 전에는 ${M} 손실이었는데 이번에 흑자로 돌아섰습니다\\.$`, (x, a) => is(a, x.y[x.k]) && x.y[x.k] < 0 && x.q[x.k] >= 0],
  [`^1년 전 이익 ${M}보다 크게 늘었습니다\\.$`, (x, a) => is(a, x.y[x.k]) && x.y[x.k] > 0 && x.q[x.k] / x.y[x.k] > 10],
  [`^1년 전 매출은 ${M}이었습니다\\.$`, (x, a) => is(a, x.y.rev) && x.q.rev / x.y.rev > 10], [`^앞 분기 매출은 ${M}이었습니다\\.$`, (x, a) => is(a, x.p.rev) && x.q.rev / x.p.rev > 10],
  [/^영업이익은 (늘|줄)었는데 순이익은 (늘|줄)었습니다\.$/, (x, a, b) => a !== b && (x.q.op > x.y.op) === (a === '늘') && (x.q.ni > x.y.ni) === (b === '늘')],
  [`^1년 전에는 ${M} 이익이었습니다\\.$`, (x, a) => is(a, x.y[x.k]) && x.y[x.k] >= 0 && x.q[x.k] < 0],
  [`^영업이익률은 ${PC}(?:입니다|(?:으로|로) 1년 전(?:과 비슷합니다|보다 ([\\d.]+)%포인트 (높아졌습니다|낮아졌습니다)))\\.$`, (x, a, b, w) => pc(a, x.q.opm) && (!w || pc(b, x.q.opm - x.y.opm) && dir(w, x.q.opm - x.y.opm))],
  [`^매출에서 차지하는 비율로 보면 매출원가[가는] ([\\d.]+)%포인트(?: (높아졌고|낮아졌고))?, 판매비와 관리비[가는] ([\\d.]+)%포인트 (높아졌습니다|낮아졌습니다)\\.$`, (x, a, w, b, z) => { const rest = o => (o.rev - o.cogs - o.sga - o.op) / o.rev; if (Math.abs(rest(x.q) - rest(x.y)) > .0065) return false; const c = x.q.cogs / x.q.rev * 100 - x.y.cogs / x.y.rev * 100, s = x.q.sga / x.q.rev * 100 - x.y.sga / x.y.rev * 100; return pc(a, c) && pc(b, s) && dir(w || z, c) && dir(z, s); }],
  [`^(매출원가율|매출에서 판매비와 관리비가 차지하는 비율)은 1년 전보다 ([\\d.]+)%포인트 (높아졌습니다|낮아졌습니다)\\.$`, (x, k, a, w) => { const f = k === '매출원가율' ? 'cogs' : 'sga', d = x.q[f] / x.q.rev * 100 - x.y[f] / x.y.rev * 100; return pc(a, d) && dir(w, d); }],
  [`^영업이익보다 ${M} (적습니다|많습니다)\\.$`, (x, a, w) => is(a, x.q.ni - x.q.op) && (w[0] === '많') === x.q.ni > x.q.op],
  [`^영업(이익|손실)과는 ${M} 차이가 납니다\\.$`, (x, w, a) => is(a, x.q.ni - x.q.op) && neg(w) === x.q.op < 0],
  [`^그 사이에서 가장 큰 것은 (.+?)(?:으로|로), 이익을 ${M} (줄였습니다|늘렸습니다)\\.$`, (x, n, a, w) => { const b = x.B?.b.find(z => z[0] === n); return !!b && is(a, b[1]) && (w[0] === '늘') === b[1] > 0; }],
  [`^재고자산은 ${M}입니다\\.$`, (x, a) => is(a, x.q.inv)],
  [`^(재고가 팔리기까지|물건을 팔고 돈을 받기까지|매출이 돈으로 들어오기까지) 걸리는 날은 (\\d+)일(?:입니다|로, 1년 전 (\\d+)일보다 (길어졌습니다|짧아졌습니다))\\.$`, (x, k, a, b, w) => { const f = k[0] === '재' ? 'invd' : 'ard'; return day(a, x.q[f]) && (!w || day(b, x.y[f]) && dir(w, x.q[f] - x.y[f])); }],
  [`^영업활동(?:으로 들어온 현금은|에서는 현금) ${M}(입니다|이 나갔습니다)\\.$`, (x, a, w) => is(a, x.q.cfo) && (w[0] === '입') === x.q.cfo >= 0],
  [`^설비투자에는 ${M}을 썼습니다\\.$`, (x, a) => is(a, x.q.capex)],
  [`^분기 말에 가진 현금은 ${M}(?:, 부채비율은 ${PC})?입니다\\.$`, (x, a, b) => is(a, x.q.cash) && (!b || pc(b, x.q.liab / x.q.eq * 100))], [`^부채비율은 ${PC}입니다\\.$`, (x, b) => pc(b, x.q.liab / x.q.eq * 100)],
  [`^10월 이후 공시한 공급계약은 (\\d+)건이고, 금액을 더하면 ${M}입니다\\.$`, (x, n, a) => { const z = [...new Map(x.deals('con').filter(d => d.d > '20260930' && !d.fix && d.a > 0).map(d => [d.no, d])).values()]; return z.length === +n && is(a, z.reduce((s, d) => s + d.a, 0) / 1e8); }], [/^10월 이후 공급계약을 한 건 공시했습니다\.$/, x => new Set(x.deals('con').filter(d => d.d > '20260930' && !d.fix && d.a > 0).map(d => d.no)).size === 1],
  [`^(?:가장 큰 계약은 )?(\\d+)월에 .*맺은 (.+?)(?:으로|로), 금액은 ${M}입니다\\.$`, (x, m, n, a) => x.deals('con').some(d => +d.d.slice(4, 6) === +m && is(a, d.a / 1e8))],
  [`^(?:한편 )?(\\d+)월에는 (.+) ${M}어치가 해지됐습니다\\.$`, (x, m, n, a) => x.deals('end').some(d => +d.d.slice(4, 6) === +m && is(a, d.a / 1e8))],
  [/^올해 1월부터 9월까지의 가동률입니다\.$/, x => !!x.A?.r?.length],
  [`^(.+?)[은는] ${PC}(?:입니다|로, 지난해(?:와 비슷합니다| ${PC}보다 (높아졌습니다|낮아졌습니다)))\\.$`, (x, n, a, b, w) => num(a) <= 130 && x.A?.r?.some(r => pc(a, r[1]) && (!w || pc(b, r[2]) && dir(w, r[1] - r[2])) && (n === '공장' || r[0].replace(/\s/g, '').includes(n.replace(/\s/g, '').slice(0, 4))))],
  [`^(?:(\\d{4})년 )?(\\d+)월에 (?:.+ )?\\S*투자를 공시했습니다\\.$`, (x, y, m) => (x.iv = (x.f.deal || []).filter(d => d.k === 'inv' && d.d.startsWith((y || '2026') + m.padStart(2, '0')))).length > 0],
  [`^(?:(\\d{4})년 )?(\\d+)월에 (.+)에 투자하기로 공시했습니다\\.$`, (x, y, m, n) => (x.iv = (x.f.deal || []).filter(d => d.k === 'inv' && d.d.startsWith((y || '2026') + m.padStart(2, '0')))).length > 0],
  [`^공시한 금액은 ${M}(?:입니다|이고, 끝나는 날은 (\\d{4})년 (\\d+)월로 적었습니다)\\.$`, (x, a, y, m) => x.iv?.some(d => is(a, d.a / 1e8) && (!y || d.e.startsWith(y + m.padStart(2, '0'))))],
  [/^사업별로 보겠습니다\.$/, () => true], [/^(올해 1월부터 9월까지|3분기 석 달)의 숫자입니다\.$/, (x, w) => { x.per = w[0] === '올' ? '1~9월' : '3분기'; return true; }],
  [`^(.+) 매출은 ${M}(?:으로|로) 1년 전 같은 기간${TAIL}\\.$`, (x, n, a, m, p, w) => { x.seg = x.A.e.filter(e => e[0] === 'seg_rev' && e[5] === x.per && is(a, e[2]) && tail(e[2], e[3], m, p, w)); return x.seg.length > 0 && !/^\d/.test(n); }],
  [`^(.+) 영업(이익|손실)은 ${M}입니다\\.$`, (x, n, w, a) => x.A.e.some(e => e[0] === 'seg_op' && e[5] === x.per && is(a, e[2]) && neg(w) === e[2] < 0)],
].map(([r, f]) => [r instanceof RegExp ? r : new RegExp(r), f]), bad = []; let n = 0, k = 0;
for (const t of all) {
  const x = ctxOf(t); x.A = ld('ask', 'PROASK', t); const J = ld('jb', 'PROJB', t); const S = L.script({P, t, D: x.D, f: x.f || {}, LQ: '2026Q3', J: L.jbOf(t, '2026Q3')}); if (!S.length) continue; k++;
  for (const z of S) {
    const txt = z.s.join(' '), names = [...txt.matchAll(/(?:^|\. )([^.]{2,40}?)[은는] [\d.]+%/g)].map(m => m[1]); if (new Set(names).size < names.length) bad.push([t, z.h, '같은 이름 두 번: ' + names]); if (/…|평균 판매가격|쓸 계획|undefined|NaN|null|%p|  /.test(txt)) bad.push([t, z.h, '읽을 수 없는 글자: ' + txt.slice(0, 160)]);
    if (z.blank && !/(을|를|으로|나눠서|까지|하고|문장으로|지를|하고\))$/.test(z.blank)) bad.push([t, z.h, '빈칸 말: ' + z.blank]);
    const seg = z.id === 'biz'; x.k = null; for (const s of txt.split(/(?<=(?:다|까)\.) /).filter(Boolean)) { n++; if (seg && /^영업(이익|손실)은/.test(s)) { const m = /^영업(이익|손실)은 (.+?) 원입니다/.exec(s); if (!(m && x.seg?.some(e => x.A.e.some(o => o[0] === 'seg_op' && o[1] === e[1] && o[5] === x.per && is(m[2], o[2]) && neg(m[1]) === o[2] < 0)))) bad.push([t, z.h, s]); continue; } const h = (seg ? R.slice(-5) : R).find(([r]) => r.test(s)); if (!h) bad.push([t, z.h, '모르는 꼴: ' + s]); else if (!h[1](x, ...h[0].exec(s).slice(1))) bad.push([t, z.h, s]); }
  }
}
console.log(`대본 ${k}곳, 맞춰 본 문장 ${n}개, 틀림 ${bad.length}`); bad.slice(0, 40).forEach(b => console.log('  틀림', b.join(' | '))); process.exitCode = bad.length ? 1 : 0;
