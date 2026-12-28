// 변동 요인 셈: 두 때를 견줘 무엇이 얼마나 움직였는지 나눈다. 나눈 몫을 더하면 언제나 전체와 같다 (시험: tools/test_drive.mjs, 모든 회사와 모든 분기)
// 곱하고 나누는 숫자(이익률, 일수, ROE)는 요인을 바꾸는 모든 순서의 평균(Shapley)을 쓴다. 순서에 달리지 않고 적자나 0에서도 된다. 로그 나누기(LMDI)는 적자에서 못 써서 안 쓴다
const ok = (...a) => a.every(v => v != null && isFinite(v));
export const back = (q, n) => { const i = +q.slice(0, 4) * 4 + +q[5] - 1 - n; return `${Math.floor(i / 4)}Q${i % 4 + 1}`; };
/* f(요인들) 의 바뀐 크기를 요인마다 나눈다. a 이번, b 견줄 때 */
export function shapley(f, a, b) {
  const n = a.length, F = m => f(a.map((v, i) => (m >> i & 1 ? v : b[i]))), v = Array.from({length: 1 << n}, (_, m) => F(m)); if (!v.every(isFinite)) return null;
  const fac = [1, 1, 2, 6, 24, 120]; return a.map((_, i) => { let s = 0; for (let m = 0; m < 1 << n; m++) if (!(m >> i & 1)) { const c = m.toString(2).replace(/0/g, '').length; s += fac[c] * fac[n - 1 - c] / fac[n] * (v[m | 1 << i] - v[m]); } return s; });
}
/* 화면에 적을 수로 반올림하되 더하면 '모두' 와 같게 한다 (큰 나머지부터 한 칸씩) */
export function round(vals, total, dec) {
  const p = 10 ** dec, T = Math.round(total * p), z = vals.map(v => v * p), r = z.map(Math.round); let d = T - r.reduce((s, v) => s + v, 0);
  const o = z.map((v, i) => [i, v - r[i]]).sort((x, y) => (d > 0 ? y[1] - x[1] : x[1] - y[1])); for (let i = 0; d && o.length; i = (i + 1) % o.length) { r[o[i][0]] += Math.sign(d); d -= Math.sign(d); } return r.map(v => v / p + 0);
}
import {parts} from './proopw.js';
const G = {rate: '매출과 이익률로 나누면', cost: '비용으로 나누면', part: '나누면', from: '어디서 왔나로 나누면', in: '무엇이 늘고 줄었나로 나누면'};
const sum = (g, L) => (L.every(x => g(x) != null) ? L.reduce((s, x) => s + g(x), 0) : null);

/* k 칸. a 이번, b 견줄 때(둘 다 한 줄). x = {a0, b0: 흐름이 시작할 때의 잔액 줄, flow(칸): 두 때 사이에 쌓인 흐름, below: 영업이익 아래 줄, seg: 사업 줄} */
export function drive(k, a, b, x = {}) {
  if (!a || !b || !ok(a[k], b[k])) return []; const d = n => (ok(a[n], b[n]) ? a[n] - b[n] : null), T = a[k] - b[k], out = [];
  const put = (h, rows, o = {}) => { if (!rows || rows.length < 2 || rows.some(r => !ok(r[1]))) return; const rest = T - rows.reduce((s, r) => s + r[1], 0), tol = o.u ? 1e-6 : 1e-6 * Math.max(1, Math.abs(a[k])); if (Math.abs(rest) > tol) { if (!o.rest) return; rows = [...rows, [o.rest, rest]]; } out.push({h, r: rows, u: o.u || '', note: o.note, T}); };
  const some = L => { const z = L.filter(x => x[1] != null); return z.length > 1 ? z : null; };   // 이 회사에 없는 줄은 빼고, 나머지는 '그 밖'에 든다
  /* 요인 이름과 값 뽑는 법으로 */
  const sh = (h, f, L, o) => { const A = L.map(l => l[2](a)), B = L.map(l => l[2](b)); if (!ok(...A, ...B) || Math.abs(f(A) - a[k]) > 1e-6 * Math.max(1, Math.abs(a[k])) || Math.abs(f(B) - b[k]) > 1e-6 * Math.max(1, Math.abs(b[k]))) return; const s = shapley(f, A, B); put(h, s && L.map((l, i) => [l[0], s[i], l[1]]), o); };
  const dv = (n, m) => r => (ok(r[n], r[m]) && r[m] ? r[n] / r[m] : null), per = r => (r.days === 365 ? 1 : 4), days = r => r.days || 91, neg = n => (d(n) == null ? null : -d(n)), upside = () => { const g = out.at(-1); if (g?.h === G.rate && g.r[0][1] * d('rev') < 0) out.pop(); },   // 적자가 끼면 매출이 준 몫이 +로 나와 거꾸로 읽힌다
    SG = '비용이 늘면 이익이 줄어서 −로 적어요.';
  if (x.seg?.length && !x.u) { const s = x.seg.map(([n, w]) => [w, a[n] == null && b[n] == null ? 0 : d(n), n]); put('사업으로 나누면', s, {rest: '그 밖과 서로 뺀 금액'}); }
  const oth = r => (ok(r.rev, r.cogs, r.sga, r.op) ? (r.rev - r.cogs - r.sga - r.op) / r.rev : null), other = ok(oth(a), oth(b)) && Math.max(Math.abs(oth(a) * a.rev), Math.abs(oth(b) * b.rev)) > 1.5;
  if (k === 'op') {
    if (ok(d('cogs'), d('sga'), d('rev'))) { put(G.cost, [['매출', d('rev'), 'rev'], ['매출원가', neg('cogs'), 'cogs'], ['판매비와관리비', neg('sga'), 'sga']], {rest: x.etc?.length ? `따로 적은 줄: ${x.etc.slice(0, 3).join(', ')}${x.etc.length > 3 ? ' 등' : ''}` : '그 밖의 영업비용', note: SG});
      const p = parts(a, b, x.E); if (p && a.rev > 0 && b.rev > 0) put(G.rate, p.L.map(z => [{vol: '매출', rate: '원가율', sga: '판관비'}[z.k] || z.n, z.d, {vol: 'rev', rate: 'gpm', sga: 'sga'}[z.k] || null]), {rest: '반올림', note: '개요의 셈과 같아요. 매출은 원가율이 1년 전 그대로였다면 매출만으로 바뀌었을 금액이에요.'}); }
    else { put(G.cost, [['매출', d('rev'), 'rev'], ['모든 영업비용', ok(d('rev')) ? T - d('rev') : null]], {note: SG}); const p = parts(a, b, x.E); if (p && !p.raw) put(G.rate, p.L.map(z => [z.n, z.d, z.k === 'vol' ? 'rev' : 'opm']), {rest: '반올림', note: '개요의 셈과 같아요. 매출은 영업비용률이 1년 전 그대로였다면 매출만으로 바뀌었을 금액이에요.'}); }
  }
  if (k === 'gp') { put(G.cost, [['매출', d('rev'), 'rev'], ['매출원가', neg('cogs'), 'cogs']], {note: SG}); if (a.rev > 0 && b.rev > 0) sh(G.rate, ([r, m]) => r * m, [['매출 규모', 'rev', r => r.rev], ['매출총이익률', 'gpm', dv('gp', 'rev')]]); upside(); }
  if ((k === 'cogs' || k === 'sga') && a.rev > 0 && b.rev > 0) sh('매출과 비율로 나누면', ([r, m]) => r * m, [['매출 규모', 'rev', r => r.rev], [k === 'cogs' ? '원가율' : '판관비율', k === 'cogs' ? 'gpm' : 'sgam', dv(k, 'rev')]], {note: '매출 규모는 비율이 그대로였다면 매출만으로 바뀌었을 금액이에요.'});
  if (k === 'ni') { const bl = x.below, far = bl?.length && ok(d('op')) ? T - d('op') - bl.reduce((s, r) => s + r[1] - r[2], 0) : null; if (far != null && Math.abs(far) <= Math.max(2, Math.abs(a.ni) * .002)) put('영업이익과 그 아래 항목으로 나누면', [['영업이익', d('op'), 'op'], ...bl.map(([w, p, q]) => [w, p - q])], {rest: '반올림'}); else put(G.part, [['영업이익', d('op'), 'op'], ['영업 밖 손익과 세금', ok(d('op')) ? T - d('op') : null]]); }
  if (k === 'gpm' && a.rev > 0 && b.rev > 0) sh(G.part, ([r, c]) => (r - c) / r * 100, [['매출', 'rev', r => r.rev], ['매출원가', 'cogs', r => (ok(r.rev, r.gp) ? r.rev - r.gp : null)]], {u: 'pct'});
  if (k === 'sgam' && a.rev > 0 && b.rev > 0) sh(G.part, ([s, r]) => s / r * 100, [['판매비와관리비', 'sga', r => r.sga], ['매출', 'rev', r => r.rev]], {u: 'pct'});
  if (k === 'opm') { const g = r => (ok(r.rev, r.cogs) && r.rev ? (r.rev - r.cogs) / r.rev * 100 : null), o1 = other ? [['그 밖의 비용률', -(oth(a) - oth(b)) * 100]] : []; if (ok(g(a), g(b), d('sgam'))) put('비용률로 나누면', [['원가율', g(a) - g(b), 'gpm'], ['판관비율', neg('sgam'), 'sgam'], ...o1], {u: 'pct', rest: '그 밖의 비용률', note: '비용률이 오르면 이익률이 낮아져서 −로 적어요.'}); else if (a.rev > 0 && b.rev > 0) sh(G.part, ([p, r]) => p / r * 100, [['영업이익', 'op', r => r.op], ['매출', 'rev', r => r.rev]], {u: 'pct'}); }
  if (k === 'nir') put(G.part, [['영업이익률', d('opm'), 'opm'], ['영업 밖 손익과 세금', ok(d('opm')) ? T - d('opm') : null]], {u: 'pct'});
  if (k === 'cfom' && a.rev > 0 && b.rev > 0) sh(G.part, ([p, r]) => p / r * 100, [['영업현금흐름', 'cfo', r => r.cfo], ['매출', 'rev', r => r.rev]], {u: 'pct'});
  if (k === 'fcf') put(G.part, [['영업현금흐름', d('cfo'), 'cfo'], ['CAPEX', neg('capex'), 'capex']], {note: '투자가 늘면 남는 현금이 줄어서 −로 적어요.'});
  const two = (n, m, w, u, f) => sh(G.part, f, [[w[0], n, r => r[n]], [w[1], m, r => r[m]], ...(u === 'day' ? [['날수', null, days]] : [])], {u});
  if (k === 'invd') two('inv', 'cogs', ['재고자산', '매출원가'], 'day', ([i, c, n]) => i / c * n);
  if (k === 'ard') two('ar', 'rev', ['매출채권', '매출'], 'day', ([i, c, n]) => i / c * n);
  if (k === 'debt') two('liab', 'eq', ['부채', '자본'], 'pct', ([i, c]) => i / c * 100);
  if (k === 'cur') two('ca', 'cl', ['유동자산', '유동부채'], 'pct', ([i, c]) => i / c * 100);
  if (k === 'roe' && a.eq > 0 && b.eq > 0) sh('듀퐁(DuPont)으로 나누면', ([m, t, l]) => m * t * l * 100, [['순이익률', 'nir', dv('ni', 'rev')], ['자산회전율', null, r => (ok(r.rev, r.assets) && r.assets ? r.rev * per(r) / r.assets : null)], ['재무 레버리지', 'debt', dv('assets', 'eq')]], {u: 'pct', note: '자산회전율은 매출 ÷ 자산총계, 재무 레버리지는 자산총계 ÷ 자본총계예요.'});
  if (k === 'roe' && !out.length && a.eq > 0 && b.eq > 0) sh('ROA와 레버리지로 나누면', ([m, l]) => m * l * 100, [['총자산순이익률(ROA)', null, r => (ok(r.ni, r.assets) && r.assets ? r.ni * per(r) / r.assets : null)], ['재무 레버리지', 'debt', dv('assets', 'eq')]], {u: 'pct', note: '매출이 없는 금융사는 순이익 ÷ 자산총계(ROA)와 자산총계 ÷ 자본총계(재무 레버리지)로 나눠요.'});
  if (k === 'inv' || k === 'ar') { const [m, w, dk] = k === 'inv' ? ['cogs', '매출원가 규모', 'invd'] : ['rev', '매출 규모', 'ard']; if (a[m] > 0 && b[m] > 0) sh('규모와 일수로 나누면', ([r, t]) => r * t, [[w, m, r => (r[m] == null ? null : r[m] / days(r))], [k === 'inv' ? '재고일수' : '매출채권일수', dk, r => (ok(r[k], r[m]) && r[m] ? r[k] / r[m] * days(r) : null)]], {note: `규모는 일수가 그대로였다면 ${k === 'inv' ? '원가' : '매출'}만으로 바뀌었을 금액이에요.`}); }
  if (k === 'assets') { { const l = d('liab'), e = d('eq'); put(G.from, [['부채', l, 'liab'], ['자본', e, 'eq']], {rest: ok(l, e) && Math.abs(T - l - e) <= 3 ? '반올림' : ''}); } put(G.in, some([['현금성자산', d('cash'), 'cash'], ['매출채권', d('ar'), 'ar'], ['재고자산', d('inv'), 'inv'], ['유형자산', d('ppe')]]), {rest: '그 밖의 자산'}); }
  if (k === 'ca') put(G.in, some([['현금성자산', d('cash'), 'cash'], ['매출채권', d('ar'), 'ar'], ['재고자산', d('inv'), 'inv']]), {rest: '그 밖의 유동자산'});
  if (k === 'cl') put(G.part, [['부채총계', d('liab'), 'liab'], ['비유동부채(빼기)', ok(d('liab')) ? T - d('liab') : null]]);
  if (k === 'capex' && a.rev > 0 && b.rev > 0) sh('매출과 비율로 나누면', ([r, m]) => r * m, [['매출 규모', 'rev', r => r.rev], ['매출 대비 투자율', null, dv('capex', 'rev')]]);
  if (k === 'liab') put(G.part, [['유동부채', d('cl'), 'cl'], ['비유동부채', ok(d('cl')) ? T - d('cl') : null]]); if (k === 'liab' && !out.length) put(G.part, [['자산총계', d('assets'), 'assets'], ['자본총계(빼기)', neg('eq'), 'eq']]);
  if (k === 'eq') { const n = x.flow?.('ni'); put('그 사이에 쌓인 것으로 나누면', [['순이익', n, 'ni'], ['배당, 증자, 환율 등', ok(n) ? T - n : null]]); }
  if (k === 'cash') { const c = x.flow?.('cfo'), p = x.flow?.('capex'); put('그 사이에 들고 난 것으로 나누면', [['영업현금흐름', c, 'cfo'], ['설비투자(CAPEX)에 쓴 돈', ok(p) ? -p : null, 'capex'], ['차입, 상환, 배당, 다른 투자 등', ok(c, p) ? T - c + p : null]]); if (!ok(p)) put('그 사이에 들고 난 것으로 나누면', [['영업현금흐름', c, 'cfo'], ['투자, 차입, 상환, 배당 등', ok(c) ? T - c : null]]); }
  if (k === 'cfo' && x.a0 && x.b0 && x.moved) put('순이익에서 나누면', [['순이익', d('ni'), 'ni'], ['매출채권, 재고, 매입채무, 감가상각 등', ok(d('ni')) ? T - d('ni') : null]], {note: x.moved}); else if (k === 'cfo' && x.a0 && x.b0) { const mv = (r, r0, n) => (ok(r[n], r0[n]) ? r0[n] - r[n] : null), f = n => { const p = mv(a, x.a0, n), q = mv(b, x.b0, n); return ok(p, q) ? p - q : null; }, L = [['순이익', d('ni'), 'ni'], ['매출채권에 묶이거나 풀린 돈', f('ar'), 'ar'], ['재고에 묶이거나 풀린 돈', f('inv'), 'inv']].filter(r => r[1] != null); if (L[0]?.[2] === 'ni') L.length === 1 ? put('순이익에서 나누면', [...L, ['매출채권, 재고, 매입채무, 감가상각 등', T - L[0][1]]]) : put('순이익에서 나누면', L, {rest: '매입채무, 감가상각 등', note: '매출채권이나 재고가 늘면 그만큼 현금이 덜 들어와서 −로 적어요.'}); }
  if (x.parts && x.u === 'pct') sh(G.part, ([p, r]) => p / r * 100, [[x.parts[0][1], x.parts[0][0], r => r[x.parts[0][0]]], [x.parts[1][1], x.parts[1][0], r => r[x.parts[1][0]]]], {u: 'pct'});
  return out;
}

/* 계절: 지난 해들의 같은 분기에 전 분기보다 얼마나 움직였나 (그해 평균 흐름은 뺀다). 해마다 같은 쪽이고 흔들림보다 네 배 넘게 뚜렷할 때만 '계절'이라 부르고, 짧은 자료라 크기를 0쪽으로 줄인다.
   장난감 시험에서 계절이 없는데 계절이라 한 비율 2%, 답을 가린 최근 네 분기에서 매출을 맞히는 오차 39% 줄어듦 */
const SEAS = new Set(['rev', 'cogs', 'sga', 'gp']);
export function season(D, q, k) {
  const a = n => D[back(q, n)]?.[k], L = i => (a(i) > 0 && a(i + 1) > 0 ? Math.log(a(i) / a(i + 1)) : null), h = [], raw = [];
  for (let i = 4; i <= 20; i += 4) { const g = ok(a(i), a(i + 1)) && a(i + 1) !== 0 ? a(i) - a(i + 1) : null; if (g != null) raw.push([back(q, i).slice(0, 4), a(i + 1) > 0 && a(i) > 0 ? (a(i) / a(i + 1) - 1) * 100 : null, Math.sign(g)]); const w = [i + 2, i + 1, i, i - 1].map(L); if (!w.includes(null)) h.push(w[2] - w.reduce((s, v) => s + v, 0) / 4); }
  const o = {raw, n: raw.length, up: raw.filter(r => r[2] > 0).length, dn: raw.filter(r => r[2] < 0).length, gap: raw.some((r, j) => +r[0] !== +back(q, 4).slice(0, 4) - j)}; if (!SEAS.has(k) || h.length < 3 || !(a(0) > 0 && a(1) > 0)) return o;
  const m = h.reduce((s, v) => s + v, 0) / h.length, sd = Math.sqrt(h.reduce((s, v) => s + (v - m) ** 2, 0) / (h.length - 1)) || 1e-9, t = Math.abs(m) / (sd / Math.sqrt(h.length)), z = m * Math.max(0, 1 - 1 / t ** 2);
  if (t <= 4 || new Set(h.map(v => v > 0)).size > 1 || Math.abs(z) <= .03) return o;
  const S = a(1) * (Math.exp(z) - 1), T = a(0) - a(1); return {...o, s: {r: [['지난 해들의 이 분기 움직임만큼', S], ['그걸 뺀 나머지', T - S]], T, pct: (Math.exp(z) - 1) * 100}};
}

/* 같은 업종과 견주기: 1년 전보다 얼마나 움직였나. L = [[종목, 값]] */
export function among(L, me) { const a = L.filter(x => isFinite(x[1])).sort((x, y) => y[1] - x[1]), i = a.findIndex(x => x[0] === me); if (a.length < 8 || i < 0) return null; const n = a.length, md = n % 2 ? a[n >> 1][1] : (a[n / 2 - 1][1] + a[n / 2][1]) / 2; return {n, up: a.filter(x => x[1] > 0).length, md, rank: a.filter(x => x[1] > a[i][1]).length + 1, me: a[i][1]}; }

/* 이익과 현금: 최근 네 분기 순이익과 영업현금흐름, 그 차이(발생액)가 어디에 묶였나. 뜻을 매기지 않고 셈만 한다 */
export function cashOf(D, q, y4) {
  const Q = [0, 1, 2, 3].map(n => back(q, n)), g = k => sum(x => D[x]?.[k], Q), e = D[q], s = D[back(q, 4)], ni = y4 ? y4(q, 'ni') : g('ni'), cfo = g('cfo'); if (!ok(ni, cfo)) return null;
  const mv = k => (ok(e?.[k], s?.[k]) ? e[k] - s[k] : null), as = ok(e?.assets, s?.assets) ? (e.assets + s.assets) / 2 : null, ar = mv('ar'), inv = mv('inv'), acc = ni - cfo; return {ni, cfo, acc, as, pct: as > 0 ? acc / as * 100 : null, ar, inv, rest: acc - (ar || 0) - (inv || 0)};
}
