/* 산업 화면의 첫 칸: "그래서 지금 무엇이 바뀌었나". 보고서 숫자의 앞뒤만 견주어 말한다. 까닭을 짐작하거나 앞날을 말하지 않는다 (시험: tools/test_indnow.mjs) */
import {eun} from './proindsay.js';
import {ago, orders} from './proindsemi.js';
export const Y9 = 365 / 273, OPEN = {a: 'b', p: 'c', b: 'c', c: 'd'};
const g = (m, k, p) => m?.[k]?.[p]?.[0] ?? null, all = a => (a.some(v => v == null) ? null : a);
/* 비이자이익 = 영업이익 + 판매관리비 + 충당금 전입 − 순이자이익. 손익계산서의 이자 아닌 줄을 다 더한 값과 같다 (tools/proindbank.py 가 확인) */
export const nonint = (m, p) => { const a = all(['op', 'sga', 'prov', 'nii'].map(k => g(m, k, p))); return a && a[0] + a[1] + a[2] - a[3]; };
/* 대손비용률 = 한 해로 늘린 충당금 전입 ÷ 그 해가 시작할 때의 대출채권. 모든 해와 회사에 같은 잣대 */
export const ccr = (m, p) => { const a = all([g(m, 'prov', p), g(m, 'ln', OPEN[p])]); return a && a[0] * (p === 'a' || p === 'p' ? Y9 : 1) / a[1] * 100; };
export const yoy = (x, y) => (x == null || y == null || y <= 0 ? null : (x / y - 1) * 100);
export const share = (m, p) => { const n = nonint(m, p), i = g(m, 'nii', p); return n == null || n + i <= 0 ? null : n / (n + i) * 100; };
/* 회사가 적은 보통주자본비율 목표보다 위에 있는 자본, 억 원. 9월 말 비율이 없으면 2025년 말 */
export const room = (m, t) => { const p = g(m, 'cet', 'a') != null ? 'a' : 'b', a = all([g(m, 'cet', p), g(m, 'rwa', p)]); return !t || !a ? null : {p, v: (a[0] - t[0]) / 100 * a[1], cet: a[0], rwa: a[1]}; };
const r1 = v => +v.toFixed(1), r2 = v => +v.toFixed(2), P1 = v => `${Math.abs(r1(v)).toFixed(1)}%`, move = (v, up, dn, same) => (r1(v) > 0 ? up : r1(v) < 0 ? dn : same);
const cnt = L => ({n: L.length, up: L.filter(v => v > 0).length, dn: L.filter(v => v < 0).length}), many = (c, a, b, who) => `${who} ${c.n}곳 가운데 ${c.up && c.dn ? `${c.up}곳이 ${a[0]} ${c.dn}곳이 ${b}` : c.up ? `${c.up}곳이 ${a[1]}` : c.dn ? `${c.dn}곳이 ${b}` : '달라진 곳이 없어요'}`;
/* 가장 많이 오른 곳부터 n 곳. 같은 값이면 함께 말한다 */
export const topUp = (L, n = 2) => { const a = L.filter(x => x[1] > 0).sort((x, y) => y[1] - x[1]); return a.filter((x, i) => i < n || x[1] === a[n - 1]?.[1]); };
/* 위 문장의 은행 수와 아래 표의 상장사 수가 다른 까닭: 한 지주 밑에 은행이 둘인 곳 */
export function whyCount(D, HOLD = {jj: '055550'}) {
  const m = {}; D.B.forEach(b => { (m[HOLD[b.k] || b.t] ||= []).push(b.n); }); const L = Object.keys(D.G), two = Object.entries(m).filter(([, a]) => a.length > 1); if (!L.every(t => m[t]) || Object.keys(m).length !== L.length) return '';
  return `위에서 말한 ${D.B.length}곳은 은행 하나하나이고, 이 표의 ${L.length}곳은 상장한 지주와 은행이에요. ${two.map(([t, a]) => `${D.G[t]._} 밑에 ${a.join('과 ')}`).join(', ')}이 함께 있어서 수가 달라요. 지주의 숫자에는 카드나 증권 같은 자회사도 들어 있어요.`;
}
export function bankNow(D) {
  const M = Object.values(D.G), sum = (f, p) => M.reduce((n, m) => n + f(m, p), 0), nii = (m, p) => g(m, 'nii', p), i = yoy(sum(nii, 'a'), sum(nii, 'p')), o = yoy(sum(nonint, 'a'), sum(nonint, 'p'));
  const cr = p => { const L = M.filter(m => ccr(m, 'a') != null && ccr(m, 'p') != null); return L.reduce((n, m) => n + g(m, 'prov', p), 0) * Y9 / L.reduce((n, m) => n + g(m, 'ln', OPEN[p]), 0) * 100; }, c1 = cr('a'), c0 = cr('p');
  const df = k => D.B.filter(b => g(b.m, k, 'a') != null && g(b.m, k, 'b') != null).map(b => r2(g(b.m, k, 'a') - g(b.m, k, 'b'))), nplL = D.B.filter(b => g(b.m, 'npl', 'a') != null && g(b.m, 'npl', 'b') != null).map(b => [b.n, r2(g(b.m, 'npl', 'a') - g(b.m, 'npl', 'b'))]), hot = topUp(nplL), npl = cnt(df('npl')), spr = cnt(D.B.filter(b => ['a', 'b'].every(p => g(b.m, 'loanR', p) != null && g(b.m, 'depR', p) != null)).map(b => r2(r2(g(b.m, 'loanR', 'a') - g(b.m, 'depR', 'a')) - r2(g(b.m, 'loanR', 'b') - g(b.m, 'depR', 'b')))));
  const cet = cnt(M.filter(m => g(m, 'cet', 'a') != null && g(m, 'cet', 'b') != null).map(m => r2(g(m, 'cet', 'a') - g(m, 'cet', 'b')))), T = Object.entries(D.TGT).map(([t, x]) => [t, room(D.G[t], x)]).filter(x => x[1]), over = T.filter(x => x[1].v > 0).length;
  return {
    head: `은행들은 이자로 번 돈이 1년 전보다 ${P1(i)} ${r1(i) > 0 ? '늘고' : '줄고'} 이자 말고 번 돈은 ${P1(o)} ${r1(o) > 0 ? '늘었' : '줄었'}${(r1(o) > 0) === npl.up > npl.dn ? '지만' : '고'}, 잘 갚지 못하는 대출의 비율은 ${many(npl, ['오르고', '올랐어요'], '내렸어요', '은행')}.${hot.length ? ` 가장 많이 오른 곳은 ${hot.filter(x => x[1] === hot[0][1]).map(x => x[0]).join(', ')}이에요.` : ''}`,
    rows: [
      ['이자로 더 벌었나', `순이자이익 합계 ${(sum(nii, 'a') / 1e4).toFixed(1)}조 원, 1년 전보다 ${P1(i)} ${move(i, '늘었어요', '줄었어요', '차이로 같아요')}.`, 'inc'],
      ['이자 폭은 넓어졌나', `예대금리차는 2025년보다 ${many(spr, ['넓어지고', '넓어졌어요'], '좁아졌어요', '은행')}.`, 'nim'],
      ['이자 말고는', `비이자이익 합계 ${(sum(nonint, 'a') / 1e4).toFixed(1)}조 원, 1년 전보다 ${P1(o)} ${move(o, '늘었어요', '줄었어요', '차이로 같아요')}.`, 'inc'],
      ['못 받을 돈에 쓴 비용은', `대출 100원에 한 해 ${c1.toFixed(2)}원꼴로 쌓았어요. 1년 전 ${c0.toFixed(2)}원${r2(c1) === r2(c0) ? '과 같아요' : r2(c1) > r2(c0) ? '보다 늘었어요' : '보다 줄었어요'}.`, 'inc'],
      ['잘 갚지 못하는 대출은', `고정이하여신비율은 2025년 말보다 ${many(npl, ['오르고', '올랐어요'], '내렸어요', '은행')}.${hot.length ? ` 많이 오른 곳은 ${hot.map(x => `${x[0]} +${x[1].toFixed(2)}%p`).join(', ')}예요.` : ''}`, 'aq'],
      ['자본은 넉넉한가', `보통주자본비율은 9월 말 숫자가 있는 ${cet.n}곳 가운데 ${cet.up}곳이 2025년 말보다 올랐어요. 주주환원의 기준이 되는 비율을 적은 ${T.length}곳 가운데 ${over}곳이 그보다 위예요.`, 'cap'],
    ],
  };
}
/* 조선 */
export const yrs = o => o.bk[2] / (o.rev / 3 * 4), yrs1 = o => o.sch1 && (o.sch1[0] + o.sch1[1] + o.sch1[2]);
/* 한 해에 계약한 한 척 평균 값, 백만 달러 (척수로 무게를 둔다) */
export const price = (D, z, y) => { const L = D.P.filter(x => x[0] === z && x[1].startsWith(y) && x[7]), n = L.reduce((k, x) => k + x[6], 0); return n ? {v: L.reduce((k, x) => k + x[5] / x[7] * 100, 0) / n, n, m: L.length} : null; };
/* 백만 달러를 읽는 돈으로: 251.9 → 2억 5,190만 달러 */
export const usd = v => { const m = Math.round(v * 10) * 10, a = Math.floor(m / 1e4), b = m % 1e4; return `${a ? `${a}억` : ''}${a && b ? ' ' : ''}${b || !a ? `${b.toLocaleString('ko-KR')}만` : ''} 달러`; };
const jo1 = v => (v / 1e4).toFixed(1);
/* 잔고 햇수가 가장 긴 곳과, 보고서의 잔고 표(기초 + 늘어난 금액 − 매출 = 9월 말)로 말할 수 있는 만큼만. 표의 셈이 1% 안에서 맞고, 늘어난 금액이 매출보다 클 때만 까닭을 적는다 */
export function longest(D, K = ['hhi', 'shi', 'hwo', 'dhs']) {
  const [k] = [...K].sort((a, b) => yrs(D.Y[b]) - yrs(D.Y[a])), o = D.Y[k], ok = o.add > o.rev && o.bk[1] > 0 && Math.abs(o.bk[1] + o.add - o.rev - o.bk[2]) < o.bk[2] * .01, L = (D.N || []).filter(x => x[0] === k && x[1] >= '20260101' && x[1] <= '20260930');
  return {k, n: L.length, say: `가장 긴 곳은 ${o.n}으로 ${yrs(o).toFixed(1)}년 치예요.${ok ? ` 1~9월에 늘어난 일감이 ${jo1(o.add)}조 원(환율로 바뀐 몫 포함${L.length ? `, 공시한 새 계약 ${L.length}건` : ''})으로 매출로 적은 ${jo1(o.rev)}조 원보다 많아, 잔고가 ${jo1(o.bk[1])}조 원에서 ${jo1(o.bk[2])}조 원으로 커졌어요.` : ''}`};
}
/* 매출 시기 표의 합계와 조선, 해양 잔고가 다른 까닭: 보고서의 같은 표에 '기타'가 더 있다 */
export const other = (D, k) => { const o = D.Y[k], q = D.Q?.[`${k}.bk`]?.[1]?.split('|').map(x => +x.replace(/[^\d]/g, '')) || [], T = o.sch && o.sch.reduce((a, b) => a + b, 0); return !T || q.length !== 5 || Math.abs(q[4] / 100 - T) > 1 || Math.abs((q[1] + q[2]) / 100 - o.bk[2]) > 1 ? null : {T, main: o.bk[2], etc: q[3] / 100}; };
export function shipNow(D, opm) {
  const K = ['hhi', 'shi', 'hwo', 'dhs'], S = f => K.reduce((n, k) => n + f(D.Y[k]), 0), bk = S(o => o.bk[2]), b1 = S(o => o.bk[1]), y = bk / (S(o => o.rev) / 3 * 4), d = yoy(bk, b1), l1 = price(D, 'LNG', '2026'), l0 = price(D, 'LNG', '2025'), v1 = price(D, 'VLCC', '2026'), v0 = price(D, 'VLCC', '2025'), ld = D.lead.lng, h = D.Y.hhi, st = D.steel.dom, sd = yoy(st[3], st[2]);
  const pd = l1 && l0 ? yoy(l1.v, l0.v) : null, sy = h.sch[0] + h.sch[1] + h.sch[2], ot = other(D, 'hhi'), O = opm.filter(x => x[1] != null && x[2] != null), up = O.filter(x => r1(x[1]) > r1(x[2])).length;
  const dir = (v, u, n) => (v == null ? '' : `${P1(v)} ${r1(v) > 0 ? u : r1(v) < 0 ? n : '차이로 같아요'}`), pr = (n, a, b) => (a ? `${eun(n)} 한 척 평균 ${usd(a.v)}${b ? `로 2025년보다 ${dir(yoy(a.v, b.v), '올랐어요', '내렸어요')}` : '예요'}.` : '');
  return {
    head: `조선사 네 곳의 남은 일감은 ${(bk / 1e4).toFixed(1)}조 원, ${y.toFixed(1)}년 치예요. 2025년 말보다 ${dir(d, '늘었고', '줄었고')}${pd == null ? '.' : `, LNG운반선 한 척 값은 2025년보다 ${dir(pd, '올랐어요', '내렸어요')}.`}`,
    rows: [
      ['일감은 몇 년 치인가', `${K.map(k => D.Y[k].n).join(', ')}의 잔고를 1~9월 매출을 한 해로 늘린 값으로 나누면 ${y.toFixed(1)}년 치예요. ${longest(D).say}`, 'bk'],
      ['새 배 값은', [pr('LNG운반선', l1, l0), pr('VLCC', v1, v0)].filter(Boolean).join(' '), 'px'],
      ['언제 매출이 되나', `HD현대중공업은 ${ot ? `조선과 해양 ${jo1(ot.main)}조 원에 기타 ${jo1(ot.etc)}조 원을 더한 잔고 ${jo1(ot.T)}조 원 가운데 ` : '잔고의 '}${Math.round(h.sch[1] / sy * 100)}%가 2027년, ${Math.round(h.sch[2] / sy * 100)}%가 2028년 뒤에 매출이 될 것으로 적었어요. 삼성중공업, 한화오션, HJ중공업 보고서에는 이런 표가 없어요.`, 'bk'],
      ['지금 맡기면 언제 받나', `2026년에 계약한 LNG운반선은 마지막 배를 넘길 때까지 가운데 값으로 ${Math.round(ld['2026'][1])}개월이에요. 2025년 계약은 ${Math.round(ld['2025'][1])}개월이었어요.`, 'yd'],
      ['강재값은', `동국제강 후판의 국내 판매 단가가 톤당 ${+(st[3] / 1e4).toFixed(1)}만 원으로 2025년보다 ${dir(sd, '올랐어요', '내렸어요')}. 조선사가 실제로 산 값은 공개하지 않아요.`, 'cs'],
      ['이익은 좋아졌나', `2026년 3분기 영업이익률은 1년 전 숫자가 있는 ${O.length}곳 가운데 ${up}곳이 올랐어요.`, 'fn'],
    ],
  };
}
/* 반도체. I 는 proindsemi.js 의 build. 두 회사가 너무 커서 합산과 가운데 회사를 늘 따로 말한다 */
export const lastYear = (d, q, k) => d[q]?.ago?.[k] ?? d[ago(q)]?.[k] ?? null;
export function semiNow(I, q = '2026Q3') {
  const A = I.SG.all, R = I.SG.rest, N = I.G[0].co.length, a = A[q], r = R[q], y = k => lastYear(A, q, k), ry = lastYear(R, q, 'opm'), pv = `${q[5] === '1' ? q.slice(0, 4) - 1 : q.slice(0, 4)}Q${q[5] === '1' ? 4 : q[5] - 1}`, o = [q, pv, ago(q)].map(x => orders(I, x)), E = I.D.exp, i = E.m.length - 1, mo = `${E.m[i].slice(0, 4)}년 ${+E.m[i].slice(4)}월`;
  const chg = (v, up, dn) => `${Math.abs(v) >= 1000 ? Math.round(Math.abs(v)).toLocaleString('ko-KR') : Math.abs(v).toFixed(1)}% ${r1(v) > 0 ? up : r1(v) < 0 ? dn : '차이로 같'}`, F = v => `${v.toFixed(1)}%`.replace('-', '−'), vs = (x, z, p = '') => (r1(x) === r1(z) ? '과 같아요' : r1(x) > r1(z) ? `${p}보다 높아졌어요` : `${p}보다 낮아졌어요`), won = v => `${Math.round(v).toLocaleString('ko-KR')}억 원`;
  const X = c => E.L.find(z => z[0] === c), ex = c => { const z = X(c); return z && {v: z[3][i], y: yoy(z[3][i], z[3][i - 12]), p: yoy(z[3][i] / z[4][i], z[3][i - 12] / z[4][i - 12])}; }, all = ex('8542'), dr = ex('8542321010');
  return {
    head: `반도체 ${N}곳의 매출은 1년 전보다 ${chg(a.revy, '늘었', '줄었')}어요. 삼성전자와 SK하이닉스를 빼면 ${chg(r.revy, '늘었', '줄었')}고, 영업이익률도 ${F(a.opm)}가 아니라 ${F(r.opm)}예요.`,
    rows: [
      ['두 회사를 빼면', `나머지 ${I.G.find(g => g.k === 'rest').co.length}곳을 더한 영업이익률은 ${F(r.opm)}예요. 1년 전 ${F(ry)}${vs(r.opm, ry)}.`, {v: 'sum', g: 'rest', k: 'opm'}],
      ['보통 회사는', `이익률 순서로 한가운데 회사는 ${F(a.Mopm)}예요. 1년 전 ${F(y('Mopm'))}${vs(a.Mopm, y('Mopm'))}.`, {v: 'sum', g: 'all', k: 'Mopm'}],
      ['몇 곳이 나아졌나', `${N}곳 가운데 ${a.Nrev}곳의 매출이, ${a.Nop}곳의 영업이익이 1년 전보다 늘었어요. 영업적자는 ${a.Nls}곳이에요.`, {v: 'sum', g: 'all', k: 'Nrev'}],
      ['수출은', all && dr ? `관세청이 센 ${mo} 집적회로 수출은 ${(all.v / 1e8).toFixed(1)}억 달러로 1년 전보다 ${chg(all.y, '늘었', '줄었')}어요. D램은 kg당 수출 금액이 1년 전보다 ${chg(dr.p, '올랐', '내렸')}어요. 비싼 제품이 늘기만 해도 오르는 숫자예요.` : '관세청 자료를 찾지 못했어요.', {v: 'exp', x: '8542'}],
      ['장비 주문은', o[0] ? `장비사가 공시한 수주는 ${won(o[0].v)}이에요. ${[o[1] && `앞 분기 ${won(o[1].v)}`, o[2] && `1년 전 ${won(o[2].v)}`].filter(Boolean).join(', ')}이었어요. 큰 계약만 공시해요.` : '이 분기의 공시는 모으지 않았어요.', {v: 'how', ln: 'deal.', q}],
      ['재고는', `재고일수는 한가운데 회사가 ${Math.round(a.Minvd)}일이에요. 1년 전 ${Math.round(y('Minvd'))}일${Math.round(a.Minvd) === Math.round(y('Minvd')) ? '과 같아요' : Math.round(a.Minvd) > Math.round(y('Minvd')) ? '보다 길어졌어요' : '보다 짧아졌어요'}.`, {v: 'sum', g: 'all', k: 'Minvd'}],
    ],
  };
}
