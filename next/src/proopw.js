// 영업이익이 어디서 얼마가 움직였나. 회사가 적은 까닭이 아니라 셈이다: 나눈 몫을 더하면 언제나 영업이익이 바뀐 금액과 같다. 시험: node tools/test_opw.mjs
//   ① 매출총이익(매출이 늘고 준 몫 + 원가율이 바뀐 몫) − 판매비와관리비 − 따로 적은 비용. 원가를 안 적는 회사는 매출 − 영업비용
//   영업이익을 나누는 셈은 이 파일의 parts() 하나다. 개요(opWhere), 재무의 '왜 바뀌었나'(prodrive.js 의 op), 질문과 대본이 모두 이것을 쓴다
//   ② 판매비와관리비(또는 영업비용) 주석에서 크게 움직인 항목 (tools/proopw.py. 항목의 합이 손익계산서와 맞는 표만)
import {thOf, unOf, netOf} from './nicname.js';
const ok = (...a) => a.every(v => v != null && isFinite(v)), bat = s => { const c = String(s).replace(/(?:\([^)]*\))+$|[^가-힣A-Za-z0-9]+$/g, '').trim().at(-1)?.charCodeAt(0); return c >= 0xac00 && c <= 0xd7a3 ? (c - 0xac00) % 28 : 0; };
const iga = s => s + (bat(s) ? '이' : '가'), eun = s => s + (bat(s) ? '은' : '는'), eul = s => s + (bat(s) ? '을' : '를'), yeyo = s => s + (bat(s) ? '이에요' : '예요'), ro = s => { const b = bat(s); return s + (b && b !== 8 ? '으로' : '로'); };
export const won = v => { if (Math.abs(v) < .05) return '0원'; const a = Math.abs(v), n = Math.round(a), j = Math.floor(n / 1e4), r = n % 1e4; return `${v < 0 && a >= .05 ? '−' : ''}${a < 10 ? a.toFixed(1) : j >= 10 ? `${(a / 1e4).toFixed(1)}조` : j ? `${j}조${r ? ` ${r.toLocaleString('ko-KR')}` : ''}` : n.toLocaleString('ko-KR')}${j && (j >= 10 || !r) ? '' : '억'} 원`; };
/* '급 여', '운 반 비' 처럼 벌려 쓴 이름 */
const tight = n => (/^(?:[가-힣] ){1,6}[가-힣]$/.test(n) ? n.replace(/ /g, '') : n);
const P1 = v => `${v.toFixed(1)}%`;
/* 나눈 몫. [{n 이름, d 영업이익에 준 몫, a 이번, b 1년 전, k 칸}] */
/* E = P.etc[종목코드] (tools/opcost.py): 손익계산서에 따로 적힌 줄의 이름과 금액. 화면의 남는 비용과 맞을 때만 쓰고, 이름을 모르면 '그 밖의 영업비용'. 비용은 +, 영업에 넣은 수익은 − */
export const REST = '그 밖의 영업비용';
export const etcOf = (E, x1, x0) => (E?.[1]?.length && Math.abs(E[1].reduce((s, z) => s + z[1], 0) - x1) <= 2.6 && Math.abs(E[1].reduce((s, z) => s + z[2], 0) - x0) <= 2.6 ? E[1].map(([n, a, b]) => (a <= 0 && b <= 0 ? {k: 'etc', n: n.replace(/^(대손상각비|매출채권손상차손)$/, '$1 환입'), d: b - a, a: -a, b: -b, inc: 1} : a >= 0 && b >= 0 ? {k: 'etc', n, d: b - a, a, b} : {k: 'etc', n, d: b - a, a: -a, b: -b, mix: 1})) : null);
export function parts(r, y, E) {
  if (!r || !y || !ok(r.op, y.op, r.rev, y.rev)) return null; const T = r.op - y.op;
  if (!ok(r.cogs, y.cogs, r.sga, y.sga)) return r.rev > 0 && y.rev > 0 && r.op > 0 && y.op > 0 ? {T, L: [{k: 'vol', n: '매출', d: (r.rev - y.rev) * y.op / y.rev, a: r.rev, b: y.rev}, {k: 'crate', n: '영업비용률', d: r.rev * (r.op / r.rev - y.op / y.rev), a: (1 - r.op / r.rev) * 100, b: (1 - y.op / y.rev) * 100, pct: 1}]} : {T, raw: 1, L: [{k: 'rev', n: '매출', d: r.rev - y.rev, a: r.rev, b: y.rev}, {k: 'cost', n: '영업비용', d: T - (r.rev - y.rev), a: r.rev - r.op, b: y.rev - y.op}]};
  const L = [], g0 = y.rev - y.cogs, g1 = r.rev - r.cogs;
  if (r.rev > 0 && y.rev > 0) L.push({k: 'vol', n: '매출', d: (r.rev - y.rev) * g0 / y.rev, a: r.rev, b: y.rev}, {k: 'rate', n: '원가율', d: r.rev * (g1 / r.rev - g0 / y.rev), a: r.cogs / r.rev * 100, b: y.cogs / y.rev * 100, pct: 1}); else L.push({k: 'rev', n: '매출', d: r.rev - y.rev, a: r.rev, b: y.rev}, {k: 'cogs', n: '매출원가', d: y.cogs - r.cogs, a: r.cogs, b: y.cogs});
  L.push({k: 'sga', n: '판관비', d: y.sga - r.sga, a: r.sga, b: y.sga}); const x1 = g1 - r.sga - r.op, x0 = g0 - y.sga - y.op; if (Math.max(Math.abs(x1), Math.abs(x0)) > Math.max(1.5, Math.abs(g1) * .004)) { const e = etcOf(E, x1, x0); if (e) L.push(...e); else if (x1 < 0 && x0 < 0) L.push({k: 'etc', n: '영업에 넣은 다른 수익', d: x0 - x1, a: -x1, b: -x0}); else L.push({k: 'etc', n: REST, d: x0 - x1, a: x1, b: x0, mix: x1 < 0 || x0 < 0 ? 1 : 0}); }
  return {T, L};
}
const say1 = x => { const up = x.a > x.b, m = won(Math.abs(x.d)), e = x.d > 0 ? '늘었' : '줄었';
  if (x.k === 'vol' || x.k === 'rev') return [`매출이 ${up ? '늘어' : '줄어'}`, m, e]; if (x.k === 'rate' || x.k === 'crate') return [`${iga(x.n)} ${P1(x.b)}에서 ${ro(P1(x.a))} ${up ? '올라' : '내려'}`, m, e];
  if (x.mix) { const v = z => (Math.abs(z) < .05 ? '0원' : `${won(Math.abs(z))} ${(x.n === REST ? z > 0 : z < 0) ? '비용' : '이익'}`); return [`${iga(x.n)} ${v(x.b)}에서 ${ro(v(x.a))} 바뀌어`, m, e]; }
  return [`${iga(x.n)} ${won(x.b)}에서 ${ro(won(x.a))} ${up ? '늘어' : '줄어'}`, m, e]; };
/* 원가와 판관비를 나눠 적지 않고 적자가 낀 회사: 매출 전체를 '몫'이라고 하지 않고 두 줄을 나란히 말한다 */
const say2 = x => `${eun(x.n)} ${won(x.b)}에서 ${ro(won(x.a))} ${x.a > x.b ? '늘고' : '줄고'}`;
/* 가장 큰 몫 하나만 말한다. 나머지 셈은 옆 칸의 표에 */
const BE = {늘어: '늘어난', 줄어: '줄어든', 올라: '오른', 내려: '내린', 바뀌어: '바뀐'}, brief = (w, d) => `${w.replace(/(늘어|줄어|올라|내려|바뀌어)$/, z => BE[z])} 몫이 ${won(Math.abs(d))}으로 가장 커요.`;
/* 순이익: 영업이익과 그 아래 묶음(기타, 금융, 지분법, 법인세)이 얼마씩 움직였나. 묶음을 모두 더하면 순이익이 바뀐 금액과 같은 회사만. N 은 상황 장부의 niw (tools/proopw.py) */
const eg = v => (Math.abs(v) < .05 ? '0원' : `${won(Math.abs(v))} ${v >= 0 ? '이익' : '손실'}`), GN = {'법인세': '법인세', '중단영업': '그만두었거나 팔기로 한 사업의 손익(중단영업)'};
/* 석 달은 누적에서 앞 분기까지를 뺀 값이라 '평가손실'이 이익 쪽으로, '평가이익'이 손실 쪽으로 나올 때가 있다. 그때는 같은 것끼리 더해 '평가손익'이라고 부른다. 묶음과 같은 줄(영업외손익)은 되풀이라 뺀다 */
const END = /(?:이익과 ?손실|손익)(?:\([^)]*\))?$/;
export const stem = n => n.replace(/\([^)]*\)/g, '').replace(/(?:순)?(?:이익|손실|차익|차손|수익|비용)$/, '').trim();
export const odd = x => !END.test(x[0]) && (/(?:손실|차손|비용)$/.test(x[0].replace(/\([^)]*\)/g, '').trim()) ? Math.max(x[1], x[2]) > .5 : /(?:이익|차익|수익)$/.test(x[0].replace(/\([^)]*\)/g, '').trim()) && Math.min(x[1], x[2]) < -.5);
/* 이자, 급여, 감가상각이 한쪽만 0원이면 두 표의 줄 이름이 달라 못 이은 것이다(동국씨엠 이자비용 110억 → 0원). 움직였다고 말하지 않는다 */
/* 환율, 파생상품, 환율을 묶어 둔 계약은 서로 메우려고 든 것이다. 개요, 질문, 대본이 같은 낱말로 가린다 */
export const HEDGE = /파생|통화선도|통화스왑|선물|확정계약|외환|외화|환율/;
const lost = x => /^(?:이자비용|이자수익|급 ?여|퇴직급여|감가상각비)/.test(x[0]) && (Math.abs(x[1]) < .05) !== (Math.abs(x[2]) < .05) && Math.max(Math.abs(x[1]), Math.abs(x[2])) >= .3;
export function tidyI(I0, L = []) {
  /* '외 환 차 손'처럼 벌려 쓴 이름은 붙이고, 환율을 모두 더한 줄이 있으면 그 속의 줄은 되풀이라 뺀다 (한일단조) */
  const I1 = I0.map(x => (/^(?:[가-힣] ){2,}[가-힣](?![가-힣])/.test(x[0]) ? [x[0].replace(/ /g, ''), ...x.slice(1)] : x)), fx = I1.some(x => /환율 이익과 손실/.test(x[0])), I = I1.filter(x => !lost(x) && !(fx && /^(?:외환|외화|환산)/.test(x[0]) && !/파생|사채|차입|해외사업/.test(x[0])));
  const S = new Set(I.filter(odd).map(x => stem(x[0]))), o = new Map(), out = [];
  for (const x of I) { if (odd(x) && /(?:비용|수익)(?:\([^)]*\))?$/.test(x[0])) continue; const k = stem(x[0]); if (!S.has(k) || END.test(x[0]) || /(?:비용|수익)(?:\([^)]*\))?$/.test(x[0])) { out.push(x); continue; } const z = o.get(k); if (z) { z[1] += x[1]; z[2] += x[2]; } else { const y = [/손상$/.test(k) ? `${k}차손과 환입` : `${k}손익`, x[1], x[2]]; o.set(k, y); out.push(y); } }
  return out.filter(x => !L.some(g => Math.abs(g.a - x[1]) < .1 && Math.abs(g.b - x[2]) < .1)).sort((a, b) => Math.abs(b[1] - b[2]) - Math.abs(a[1] - a[2]));
}
/* 이름이 이미 비용이나 이익이라고 말하면 금액에 되풀이하지 않는다 */
const it = x => { const n = x[0].replace(/\((?:금융(?:원가|비용|수익)|기타(?:영업외)?(?:비용|수익))\)$/, ''), one = !END.test(x[0]) && (/(?:손실|차손|비용|수수료)$/.test(n) && x[1] <= 0 && x[2] <= 0 || /(?:이익|차익|수익)$/.test(n) && x[1] >= 0 && x[2] >= 0), w = v => (Math.abs(v) < .05 ? '0원' : won(Math.abs(v))); return one ? `${n}(${w(x[2])} → ${w(x[1])})` : `${n}(${eg(x[2])} → ${eg(x[1])})`; };
export function niWhere(r, y, N) {
  if (!N?.g?.length || !ok(r?.op, y?.op, r?.ni, y?.ni)) return []; const T = r.ni - y.ni, L = [{k: 'op', n: '영업이익', a: r.op, b: y.op, d: r.op - y.op}, ...N.g.map(([n, a, b]) => ({k: n, n: GN[n] || n, a, b, d: a - b}))], gap = T - L.reduce((s, x) => s + x.d, 0); if (Math.abs(T) < 1 || Math.abs(gap) > Math.max(2, Math.abs(T) * .02)) return [];
  const dn = T < 0, big = L.filter(x => Math.abs(x.d) >= Math.max(.5, Math.abs(T) * .1)).sort((a, b) => Math.abs(b.d) - Math.abs(a.d)), one = big.filter(x => x.d < 0 === dn), two = big.filter(x => x.d < 0 !== dn), w = x => (x.k === '법인세' ? (x.a <= 0 && x.b <= 0 ? `법인세가 ${won(-x.b)}에서 ${ro(won(-x.a))} ${x.a < x.b ? '늘어' : '줄어'}` : `법인세가 ${Math.abs(x.b) < .05 ? '거의 0원에서' : x.b > 0 ? `${won(x.b)} 돌려받던 것에서` : `${won(-x.b)} 낸 것에서`} ${Math.abs(x.a) < .05 ? '거의 0원으로 바뀌어' : x.a > 0 ? `${won(x.a)} 돌려받는 것으로 바뀌어` : `${won(-x.a)} 내는 것으로 바뀌어`}`) : x.a >= 0 && x.b >= 0 || x.a <= 0 && x.b <= 0 ? `${iga(x.a < 0 || x.b < 0 ? `${x.n.replace(/이익$/, '')}${x.k === 'op' ? '손실' : ' 손실'}` : x.n)} ${won(Math.abs(x.b))}에서 ${ro(won(Math.abs(x.a)))} ${Math.abs(x.a) > Math.abs(x.b) ? '늘어' : '줄어'}` : `${iga(x.n)} ${eg(x.b)}에서 ${ro(eg(x.a))} 바뀌어`), f = A => A.map(x => `${w(x)} ${won(Math.abs(x.d))}`).join(', '), out = [];
  if (one.length) out.push({id: 'niw', N1: 1, T, L, n: N.n, b: Math.abs(one[0].d) > Math.abs(T) * 3 && two.length ? `${w(one[0])} 순이익을 ${won(Math.abs(one[0].d))} ${dn ? '줄였어요' : '늘렸어요'}. 거꾸로 ${w(two[0])} ${won(Math.abs(two[0].d))} ${dn ? '늘렸어요' : '줄였어요'}.` : brief(w(one[0]), one[0].d), s: `순이익이 ${won(Math.abs(T))} ${dn ? '줄어든' : '늘어난'} 것을 셈으로 나누면, ${f(one.slice(0, 3))} ${dn ? '줄었어요' : '늘었어요'}.${two.length ? ` 거꾸로 ${f(two.slice(0, 2))} ${dn ? '늘었어요' : '줄었어요'}.` : ''}`});
  /* 못 읽은 줄(un)보다 작은 항목은 '크게 움직인 항목'이라고 하지 않는다. 갈래마다 이익 줄과 손실 줄을 더한 값이다 (tools/proof.py) */
  const I = unOf(N) >= 1e9 ? [] : thOf(N).filter(x => x.d * T > 0 && Math.abs(x.d) >= Math.max(1, Math.abs(T) * .12, unOf(N)) && !(x.t === 'fx' && N.fx)).slice(0, 3).map(x => [x.t === 'fx' ? `${x.g} 안의 환율 이익과 손실` : x.n, x.a, x.b, 0, ...x.src]); if (I.length) out.push({id: 'nis', I, n: N.n, s: `주석에서 순이익을 ${dn ? '줄인' : '늘린'} 쪽으로 크게 움직인 항목은 ${yeyo(I.map(it).join(', '))}.`});
  if (N.fx) { const K = Object.keys(N.fx), v = K.map(k => N.fx[k]), a = v.reduce((x, z) => x + z[0], 0), b = v.reduce((x, z) => x + z[1], 0); if (Math.max(...v.map(z => Math.abs(z[0] - z[1])), Math.abs(a - b)) >= Math.max(1, Math.abs(T) * .1)) out.push({id: 'nif', I: K.map(k => [`${k} 안의 환율 이익과 손실`, ...N.fx[k], 0]), n: N.n, s: `환율 때문에 ${K.map(k => `${k}에 ${eg(N.fx[k][0])}`).join(', ')}이 났어요. 더하면 ${eg(a)}이고, 1년 전에는 ${eg(b)}이었어요.`.replace(/0원이/g, '0원이') + (z => (z && z.M.some(m => m[0] === 'fx') ? ` 거꾸로 움직인 ${z.w.slice(1).join('과 ')}까지 더하면 ${eg(z.a)}이고, 1년 전에는 ${eg(z.b)}이었어요.` : ''))(netOf(N))}); }
  return out;
}
/* 화면 줄. J 는 상황 장부(opw 칸). near: 장부의 석 달 숫자가 화면 표와 같은 기준인가 */
export function opWhere(r, y, W, E) {
  const p = parts(r, y, E), out = []; if (!p || Math.abs(p.T) < 1) return out; const {T, L} = p, dn = T < 0, big = L.filter(x => Math.abs(x.d) >= Math.max(.5, Math.abs(T) * .1)), one = big.filter(x => x.d < 0 === dn).sort((a, b) => Math.abs(b.d) - Math.abs(a.d)), two = big.filter(x => x.d < 0 !== dn).sort((a, b) => Math.abs(b.d) - Math.abs(a.d));
  if (one.length) { const f = A => A.map(say1).map(z => `${z[0]} ${z[1]}`), rest = T - [...one, ...two.slice(0, 2)].reduce((z, x) => z + x.d, 0); out.push({id: 'opw', T, L, W, b: p.raw ? `${Math.abs(L[0].a) < .05 && Math.abs(L[0].b) < .05 ? '매출은 거의 없었고' : say2(L[0])}, ${say2(L[1]).replace(/늘고$/, '늘었어요.').replace(/줄고$/, '줄었어요.')}` : brief(say1(one[0])[0], one[0].d), s: `영업이익이 ${won(Math.abs(T))} ${dn ? '줄어든' : '늘어난'} 것을 셈으로 나누면, ${f(one).join(', ')} ${dn ? '줄었어요' : '늘었어요'}.${two.length ? ` 거꾸로 ${f(two.slice(0, 2)).join(', ')} ${dn ? '늘었어요' : '줄었어요'}.` : ''}${Math.abs(rest) >= Math.max(1, Math.abs(T) * .03) ? ` 작은 항목은 모두 더해 영업이익을 ${won(Math.abs(rest))} ${rest > 0 ? '늘렸어요' : '줄였어요'}.` : ''}`}); }
  const near = (a, b) => ok(a, b) && Math.abs(a - b) <= Math.max(.6, Math.abs(b) * .005), k = W?.k === 'sga', a = k ? r.sga : r.rev - r.op, b = k ? y.sga : y.rev - y.op;
  if (W?.i?.length && near(W.t[0], a) && near(W.t[1], b)) {
    const d = W.t[0] - W.t[1], base = Math.max(Math.abs(d), Math.abs(T) * .5, 1), I = W.i.filter(x => !lost(x) && Math.abs(x[1] - x[2]) >= base * .2 && !/^(?:기타|그 ?밖|성격별 기타)/.test(x[0]) && x[0].length <= 24).slice(0, 3);
    /* 가장 크게 움직인 줄이 '기타'면 그렇다고 먼저 말한다. 이름 있는 줄만 말하면 그것이 가장 큰 줄 같다 (엔텔스 기타 1.5억 → 7.7억) */
    const et = W.i.find(x => /^(?:기타|그 ?밖|성격별 기타)/.test(x[0]) && x[0].length <= 14), top = et && I.length && Math.abs(et[1] - et[2]) > Math.max(...I.map(x => Math.abs(x[1] - x[2]))) ? `${k ? '판관비' : '영업비용'}에서 가장 크게 움직인 줄은 무엇인지 나눠 적지 않은 ‘${tight(et[0])}’(${won(et[2])} → ${won(et[1])})예요. 이름이 있는 줄에서는 ` : '';
    if (I.length) out.push({id: 'ops', W, s: `${top || `${k ? '판관비' : '영업비용'}에서 크게 움직인 것은 `}${yeyo(I.map(x => `${tight(x[0])}(${won(x[2])} → ${won(x[1])})`).join(', ')).replace(/\)(?:이에요|예요)$/, top ? ')가 크게 움직였어요' : ')예요')}.`});
  }
  return out;
}
