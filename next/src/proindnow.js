/* 산업 화면의 첫 칸: "그래서 지금 무엇이 바뀌었나". 보고서 숫자의 앞뒤만 견주어 말한다. 까닭을 짐작하거나 앞날을 말하지 않는다 (시험: tools/test_indnow.mjs) */
import {eun} from './proindsay.js';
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
export function bankNow(D) {
  const M = Object.values(D.G), sum = (f, p) => M.reduce((n, m) => n + f(m, p), 0), nii = (m, p) => g(m, 'nii', p), i = yoy(sum(nii, 'a'), sum(nii, 'p')), o = yoy(sum(nonint, 'a'), sum(nonint, 'p'));
  const cr = p => { const L = M.filter(m => ccr(m, 'a') != null && ccr(m, 'p') != null); return L.reduce((n, m) => n + g(m, 'prov', p), 0) * Y9 / L.reduce((n, m) => n + g(m, 'ln', OPEN[p]), 0) * 100; }, c1 = cr('a'), c0 = cr('p');
  const df = k => D.B.filter(b => g(b.m, k, 'a') != null && g(b.m, k, 'b') != null).map(b => r2(g(b.m, k, 'a') - g(b.m, k, 'b'))), npl = cnt(df('npl')), spr = cnt(D.B.filter(b => ['a', 'b'].every(p => g(b.m, 'loanR', p) != null && g(b.m, 'depR', p) != null)).map(b => r2(r2(g(b.m, 'loanR', 'a') - g(b.m, 'depR', 'a')) - r2(g(b.m, 'loanR', 'b') - g(b.m, 'depR', 'b')))));
  const cet = cnt(M.filter(m => g(m, 'cet', 'a') != null && g(m, 'cet', 'b') != null).map(m => r2(g(m, 'cet', 'a') - g(m, 'cet', 'b')))), T = Object.entries(D.TGT).map(([t, x]) => [t, room(D.G[t], x)]).filter(x => x[1]), over = T.filter(x => x[1].v > 0).length;
  return {
    head: `은행들은 이자로 번 돈이 1년 전보다 ${P1(i)} ${r1(i) > 0 ? '늘고' : '줄고'} 이자 말고 번 돈은 ${P1(o)} ${r1(o) > 0 ? '늘었' : '줄었'}${(r1(o) > 0) === npl.up > npl.dn ? '지만' : '고'}, 잘 갚지 못하는 대출의 비율은 ${many(npl, ['오르고', '올랐어요'], '내렸어요', '은행')}.`,
    rows: [
      ['이자로 더 벌었나', `순이자이익 합계 ${(sum(nii, 'a') / 1e4).toFixed(1)}조 원, 1년 전보다 ${P1(i)} ${move(i, '늘었어요', '줄었어요', '차이로 같아요')}.`, 'inc'],
      ['이자 폭은 넓어졌나', `예대금리차는 2025년보다 ${many(spr, ['넓어지고', '넓어졌어요'], '좁아졌어요', '은행')}.`, 'nim'],
      ['이자 말고는', `비이자이익 합계 ${(sum(nonint, 'a') / 1e4).toFixed(1)}조 원, 1년 전보다 ${P1(o)} ${move(o, '늘었어요', '줄었어요', '차이로 같아요')}.`, 'inc'],
      ['못 받을 돈에 쓴 비용은', `대출 100원에 한 해 ${c1.toFixed(2)}원꼴로 쌓았어요. 1년 전 ${c0.toFixed(2)}원${r2(c1) === r2(c0) ? '과 같아요' : r2(c1) > r2(c0) ? '보다 늘었어요' : '보다 줄었어요'}.`, 'inc'],
      ['잘 갚지 못하는 대출은', `고정이하여신비율은 2025년 말보다 ${many(npl, ['오르고', '올랐어요'], '내렸어요', '은행')}.`, 'aq'],
      ['자본은 넉넉한가', `보통주자본비율은 9월 말 숫자가 있는 ${cet.n}곳 가운데 ${cet.up}곳이 2025년 말보다 올랐어요. 주주환원의 기준이 되는 비율을 적은 ${T.length}곳 가운데 ${over}곳이 그보다 위예요.`, 'cap'],
    ],
  };
}
/* 조선 */
export const yrs = o => o.bk[2] / (o.rev / 3 * 4), yrs1 = o => o.sch1 && (o.sch1[0] + o.sch1[1] + o.sch1[2]);
/* 한 해에 계약한 한 척 평균 값, 백만 달러 (척수로 무게를 둔다) */
export const price = (D, z, y) => { const L = D.P.filter(x => x[0] === z && x[1].startsWith(y) && x[7]), n = L.reduce((k, x) => k + x[6], 0); return n ? {v: L.reduce((k, x) => k + x[5] / x[7] * 100, 0) / n, n, m: L.length} : null; };
export function shipNow(D, opm) {
  const K = ['hhi', 'shi', 'hwo', 'dhs'], S = f => K.reduce((n, k) => n + f(D.Y[k]), 0), bk = S(o => o.bk[2]), b1 = S(o => o.bk[1]), y = bk / (S(o => o.rev) / 3 * 4), d = yoy(bk, b1), l1 = price(D, 'LNG', '2026'), l0 = price(D, 'LNG', '2025'), v1 = price(D, 'VLCC', '2026'), v0 = price(D, 'VLCC', '2025'), ld = D.lead.lng, h = D.Y.hhi, st = D.steel.dom, sd = yoy(st[3], st[2]);
  const pd = l1 && l0 ? yoy(l1.v, l0.v) : null, sy = h.sch[0] + h.sch[1] + h.sch[2], O = opm.filter(x => x[1] != null && x[2] != null), up = O.filter(x => r1(x[1]) > r1(x[2])).length;
  const dir = (v, u, n) => (v == null ? '' : `${P1(v)} ${r1(v) > 0 ? u : r1(v) < 0 ? n : '차이로 같아요'}`), pr = (n, a, b) => (a ? `${eun(n)} 한 척 평균 ${a.v.toFixed(1)}백만 달러${b ? `로 2025년보다 ${dir(yoy(a.v, b.v), '올랐어요', '내렸어요')}` : '예요'}.` : '');
  return {
    head: `네 조선사의 남은 일감은 ${(bk / 1e4).toFixed(1)}조 원, ${y.toFixed(1)}년 치예요. 2025년 말보다 ${dir(d, '늘었고', '줄었고')}${pd == null ? '.' : `, LNG운반선 한 척 값은 2025년보다 ${dir(pd, '올랐어요', '내렸어요')}.`}`,
    rows: [
      ['일감은 몇 년 치인가', `잔고 ${(bk / 1e4).toFixed(1)}조 원을 1~9월 매출을 한 해로 늘린 값으로 나누면 ${y.toFixed(1)}년 치예요.`, 'bk'],
      ['새 배 값은', [pr('LNG운반선', l1, l0), pr('VLCC', v1, v0)].filter(Boolean).join(' '), 'px'],
      ['언제 매출이 되나', `HD현대중공업은 잔고의 ${Math.round(h.sch[1] / sy * 100)}%가 2027년, ${Math.round(h.sch[2] / sy * 100)}%가 2028년 뒤에 매출이 될 것으로 적었어요. 삼성중공업, 한화오션, HJ중공업 보고서에는 이런 표가 없어요.`, 'bk'],
      ['지금 맡기면 언제 받나', `2026년에 계약한 LNG운반선은 마지막 배를 넘길 때까지 가운데 값으로 ${Math.round(ld['2026'][1])}개월이에요. 2025년 계약은 ${Math.round(ld['2025'][1])}개월이었어요.`, 'yd'],
      ['강재값은', `동국제강 후판의 국내 판매 단가가 톤당 ${Math.round(st[3] / 1e3).toLocaleString('ko-KR')}천 원으로 2025년보다 ${dir(sd, '올랐어요', '내렸어요')}. 조선사가 실제로 산 값은 공개하지 않아요.`, 'cs'],
      ['이익은 좋아졌나', `2026년 3분기 영업이익률은 1년 전 숫자가 있는 ${O.length}곳 가운데 ${up}곳이 올랐어요.`, 'fn'],
    ],
  };
}
