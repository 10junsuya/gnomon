// 영업이익이 어디서 얼마가 움직였나. 회사가 적은 까닭이 아니라 셈이다: 나눈 몫을 더하면 언제나 영업이익이 바뀐 금액과 같다. 시험: node tools/test_opw.mjs
//   ① 매출총이익(매출이 늘고 준 몫 + 원가율이 바뀐 몫) − 판매비와관리비 − 따로 적은 비용. 원가를 안 적는 회사는 매출 − 영업비용
//   ② 판매비와관리비(또는 영업비용) 주석에서 크게 움직인 항목 (tools/proopw.py. 항목의 합이 손익계산서와 맞는 표만)
const ok = (...a) => a.every(v => v != null && isFinite(v)), bat = s => { const c = String(s).replace(/\([^)]*\)$|[^가-힣A-Za-z0-9]+$/g, '').trim().at(-1)?.charCodeAt(0); return c >= 0xac00 && c <= 0xd7a3 ? (c - 0xac00) % 28 : 0; };
const iga = s => s + (bat(s) ? '이' : '가'), eun = s => s + (bat(s) ? '은' : '는'), eul = s => s + (bat(s) ? '을' : '를'), yeyo = s => s + (bat(s) ? '이에요' : '예요'), ro = s => { const b = bat(s); return s + (b && b !== 8 ? '으로' : '로'); };
const won = v => { const a = Math.abs(v), n = Math.round(a), j = Math.floor(n / 1e4), r = n % 1e4; return `${v < 0 && a >= .05 ? '−' : ''}${a < 10 ? a.toFixed(1) : j >= 10 ? `${(a / 1e4).toFixed(1)}조` : j ? `${j}조${r ? ` ${r.toLocaleString('ko-KR')}` : ''}` : n.toLocaleString('ko-KR')}${j && (j >= 10 || !r) ? '' : '억'} 원`; };
const P1 = v => `${v.toFixed(1)}%`;
/* 나눈 몫. [{n 이름, d 영업이익에 준 몫, a 이번, b 1년 전, k 칸}] */
export function parts(r, y) {
  if (!r || !y || !ok(r.op, y.op, r.rev, y.rev)) return null; const T = r.op - y.op;
  if (!ok(r.cogs, y.cogs, r.sga, y.sga)) return {T, L: [{k: 'rev', n: '매출', d: r.rev - y.rev, a: r.rev, b: y.rev}, {k: 'cost', n: '영업비용', d: T - (r.rev - y.rev), a: r.rev - r.op, b: y.rev - y.op}]};
  const L = [], g0 = y.rev - y.cogs, g1 = r.rev - r.cogs;
  if (r.rev > 0 && y.rev > 0) L.push({k: 'vol', n: '매출', d: (r.rev - y.rev) * g0 / y.rev, a: r.rev, b: y.rev}, {k: 'rate', n: '원가율', d: r.rev * (g1 / r.rev - g0 / y.rev), a: r.cogs / r.rev * 100, b: y.cogs / y.rev * 100, pct: 1}); else L.push({k: 'rev', n: '매출', d: r.rev - y.rev, a: r.rev, b: y.rev}, {k: 'cogs', n: '매출원가', d: y.cogs - r.cogs, a: r.cogs, b: y.cogs});
  L.push({k: 'sga', n: '판관비', d: y.sga - r.sga, a: r.sga, b: y.sga}); const x1 = g1 - r.sga - r.op, x0 = g0 - y.sga - y.op; if (Math.max(Math.abs(x1), Math.abs(x0)) > Math.max(1.5, Math.abs(g1) * .004)) L.push({k: 'etc', n: '따로 적은 비용(연구개발비 등)', d: x0 - x1, a: x1, b: x0});
  return {T, L};
}
const say1 = x => { const up = x.a > x.b, m = won(Math.abs(x.d)), e = x.d > 0 ? '늘었' : '줄었';
  if (x.k === 'vol' || x.k === 'rev') return [`매출이 ${up ? '늘어' : '줄어'}`, m, e]; if (x.k === 'rate') return [`원가율이 ${P1(x.b)}에서 ${ro(P1(x.a))} ${up ? '올라' : '내려'}`, m, e];
  return [`${iga(x.n)} ${won(x.b)}에서 ${ro(won(x.a))} ${up ? '늘어' : '줄어'}`, m, e]; };
/* 화면 줄. J 는 상황 장부(opw 칸). near: 장부의 석 달 숫자가 화면 표와 같은 기준인가 */
export function opWhere(r, y, W) {
  const p = parts(r, y), out = []; if (!p || Math.abs(p.T) < 1) return out; const {T, L} = p, dn = T < 0, big = L.filter(x => Math.abs(x.d) >= Math.max(.5, Math.abs(T) * .1)), one = big.filter(x => x.d < 0 === dn).sort((a, b) => Math.abs(b.d) - Math.abs(a.d)), two = big.filter(x => x.d < 0 !== dn).sort((a, b) => Math.abs(b.d) - Math.abs(a.d));
  if (one.length) { const f = A => A.map(say1).map(z => `${z[0]} ${z[1]}`); out.push({id: 'opw', T, L, s: `영업이익이 ${won(Math.abs(T))} ${dn ? '줄어든' : '늘어난'} 것을 셈으로 나누면, ${f(one).join(', ')} ${dn ? '줄었어요' : '늘었어요'}.${two.length ? ` 거꾸로 ${f(two.slice(0, 2)).join(', ')} ${dn ? '늘었어요' : '줄었어요'}.` : ''}`}); }
  const near = (a, b) => ok(a, b) && Math.abs(a - b) <= Math.max(.6, Math.abs(b) * .005), k = W?.k === 'sga', a = k ? r.sga : r.rev - r.op, b = k ? y.sga : y.rev - y.op;
  if (W?.i?.length && near(W.t[0], a) && near(W.t[1], b)) {
    const d = W.t[0] - W.t[1], base = Math.max(Math.abs(d), Math.abs(T) * .5, 1), I = W.i.filter(x => Math.abs(x[1] - x[2]) >= base * .2 && !/^(?:기타|그 ?밖|성격별 기타)/.test(x[0]) && x[0].length <= 24).slice(0, 3);
    if (I.length) out.push({id: 'ops', W, s: `${k ? '판관비' : '영업비용'}에서 크게 움직인 것은 ${yeyo(I.map(x => `${x[0]}(${won(x[2])} → ${won(x[1])})`).join(', ')).replace(/\)(?:이에요|예요)$/, ')예요')}.`});
  }
  return out;
}
