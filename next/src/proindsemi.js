/* 반도체 산업의 셈: 회사를 묶어 더하고 가운데를 찾는다. 화면 없이 시험한다 (tools/test_indnow.mjs) */
import {agoRaw, noAgo, mix} from './prowas.js';
export const FAB = ['000990', '092220', '017900'], BIG = ['005930', '000660'], ago = q => `${+q.slice(0, 4) - 1}${q.slice(4)}`, div = (a, b) => (a == null || !(b > 0) ? null : a / b), pc = (a, b) => (a == null || !(b > 0) ? null : (a / b - 1) * 100);
export const at = (a, p) => { const i = (a.length - 1) * p, j = Math.floor(i); return a[j] + (a[Math.min(j + 1, a.length - 1)] - a[j]) * (i - j); };
export function build(P, D) {
  const ix = Object.fromEntries(P.cols.map((k, i) => [k, i])), C = {}, Q = P.Q.slice(P.Q.indexOf(D.a), P.Q.indexOf('2026Q3') + 1);
  D.st.forEach(s => s.co.forEach(([t, w]) => { const c = P.co[t], r = {}; Q.forEach(q => { const a = c[7][P.Q.indexOf(q) - c[6]], g = k => a?.[ix[k]] ?? null; r[q] = t === '005930' ? {rev: D.ds[q][0], op: D.ds[q][1]} : {rev: g('rev'), op: g('op'), cogs: g('cogs'), inv: g('inv'), capex: g('capex')}; });
    Q.forEach(q => { const o = r[q], y = t !== '005930' && noAgo(P, t, q) ? null : mix(r[ago(q)], t === '005930' ? null : agoRaw(P, t, q)); o.opm = div(o.op, o.rev) == null ? null : o.op / o.rev * 100; o.invd = div(o.inv, o.cogs) == null ? null : o.inv / o.cogs * 91; o.revy = y ? pc(o.rev, y.rev) : null; o.revd = y ? o.rev - y.rev : null; o.opd = y ? o.op - y.op : null; o.ago = y; }); C[t] = {t, n: t === '005930' ? '삼성전자 반도체' : c[0], w, g: s.k, r}; }));
  const all = Object.keys(C), G = [{k: 'all', n: '반도체 전체', co: all}, {k: 'rest', n: '삼성전자·SK하이닉스 제외', co: all.filter(t => !BIG.includes(t))}, {k: 'mem', n: '메모리 (IDM)', co: BIG}, {k: 'des', n: '팹리스·디자인하우스', co: []}, {k: 'fab', n: '파운드리·전력 IDM', co: FAB}, ...D.st.filter(s => s.k !== 'chip').map(s => ({k: s.k, n: s.n, co: s.co.map(x => x[0])}))];
  const chip = D.st.find(s => s.k === 'chip').co.map(x => x[0]); G.find(g => g.k === 'des').co = chip.filter(t => !BIG.includes(t) && !FAB.includes(t));
  return {C, G, chip, Q, S: Q.slice(-12), SG: Object.fromEntries(G.map(g => [g.k, sum(C, g.co, Q)])), P, D};
}
export function sum(C, co, Q) {
  const out = {};
  Q.forEach(q => { const o = {}, L = co.map(t => C[t].r[q]), Y = Q.includes(ago(q)) && co.map(t => C[t].r[q].ago ?? C[t].r[ago(q)]), S = (k, z = L) => z.reduce((n, x) => n + (x[k] ?? 0), 0);
    o.rev = S('rev'); o.op = S('op'); if (Y) { const a = {rev: S('rev', Y), op: S('op', Y)}; a.opm = a.op / a.rev * 100; o.ago = a; } o.opm = o.op / o.rev * 100; o.revy = Y ? pc(o.rev, S('rev', Y)) : null; const iv = L.filter(x => x.inv != null && x.cogs > 0); o.inv = S('inv', iv); o.invd = iv.length ? o.inv / S('cogs', iv) * 91 : null; o.ni = iv.length; const cx = L.filter(x => x.capex != null); o.capex = cx.length ? S('capex', cx) : null; o.nc = cx.length; o.capr = cx.length ? o.capex / S('rev', cx) * 100 : null;
    ['revy', 'opm', 'invd'].forEach(k => { const a = L.map(x => x[k]).filter(v => v != null).sort((x, y) => x - y); if (a.length > 3) { o['M' + k] = at(a, .5); o['L' + k] = at(a, .25); o['H' + k] = at(a, .75); o['c' + k] = a.length; } });
    if (Y) { o.Nrev = L.filter(x => x.revd > 0).length; o.Nop = L.filter(x => x.opd > 0).length; } o.Nls = L.filter(x => x.op < 0).length; ['rev', 'op', 'ls'].forEach(k => { o['P' + k] = o['N' + k] == null ? null : o['N' + k] / co.length * 100; }); out[q] = o; });
  return out;
}
/* 장비사가 그 분기에 공시한 공급계약. 공시는 2024년 10월부터 모았다 */
export function orders(I, x) { const T = new Set(I.G.find(g => g.k === 'tool').co), p = m => String(m).padStart(2, '0'), f = `${x.slice(0, 4)}${p(x[5] * 3 - 2)}01`, z = `${x.slice(0, 4)}${p(x[5] * 3)}31`; if (f < '20241001') return null; const L = (I.D.deal || []).filter(o => !o[2] && T.has(o[0]) && o[1] >= f && o[1] <= z); return {v: L.reduce((n, o) => n + o[5], 0), n: L.length}; }
