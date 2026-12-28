// 재무제표에서 자기자본의 10%가 넘게 움직인 줄 (tools/bigmove.py → public/bm/<종목>.js, window.PROBM). 개요의 '자산과 빚'이 쓴다
//   moves(o) → 앞에 보일 줄 [{id, s, m}] 셋까지    allMoves(o) → 옆 칸에 보일 모든 줄    moveSay(m) → 사실 한 문장    whySay(m) → 까닭 문장 또는 ''
// 시험: node tools/test_bigmove.mjs
import {won, eun, iga, ro, NOWHY} from './prodelta';
import NR from './nirow.json' with {type: 'json'};
/* 순이익을 가장 크게 움직인 손익계산서의 줄. 주석을 읽지 못한 회사에서만 쓴다 (동일기연 금융자산평가이익) */
export function niRow(t, T) { const z = NR[t]; if (!z || !T) return null; const [n, a, b] = z, f = `(${won(b)} → ${won(a)})`; const w = T > 0 ? '늘린' : '줄인'; return {n, d: Math.abs(a - b), s: `손익계산서에서 순이익을 ${w} 쪽으로 크게 움직인 줄은 ‘${n}’${f}이에요.`, top: `가장 크게 ${w} 쪽으로 움직인 줄은 ‘${n}’${f}이에요.`}; }
const nm = k => k.replace(/^\d+[.)]\s*|^[ⅠⅡⅢⅣⅤ가-하]\.\s*/, '').replace(/\((?:손실|결손금|미처리결손금|이익)\)/g, '').replace(/, ?총액$/, '').trim(), abs = v => won(Math.abs(v)), pc = p => p >= 1000 ? `${Math.round(p / 100).toLocaleString('ko-KR')}배` : `${p >= 10 ? Math.round(p) : +p.toFixed(1)}%`;
const neg = v => v < -.05;
export function moveSay(m) {
  const n = nm(m.k), up = m.b > m.a;
  if (m.z === 'tax') return `올해 1~9월 법인세는 비용이 아니라 이익 ${abs(m.b)}이에요(자기자본의 ${pc(m.p)}). 순이익은 세금을 빼기 전 이익에 그만큼을 더한 값이에요.${m.a == null || Math.abs(m.a) < .05 ? '' : ` 1년 전 같은 기간에는 ${m.a < 0 ? '비용' : '이익'} ${abs(m.a)}이었어요.`}`;
  if (m.z === 'oci') return `올해 1~9월에 ‘${n}’ ${abs(m.b)}이 자기자본${m.b > 0 ? '에 더해졌어요' : '에서 빠졌어요'}(자기자본의 ${pc(m.p)}). 순이익에는 들지 않는 돈이에요.`;
  const tail = `(움직인 폭은 자기자본의 ${pc(m.p)})`;
  if (Math.abs(m.a) < .05) return `작년 말에 없던 ${iga(n)} 9월 말에는 ${won(m.b)}이에요${tail}.`; if (Math.abs(m.b) < .05) return `작년 말 ${won(m.a)}이던 ${iga(n)} 9월 말에는 없어요${tail}.`;
  if (m.a < 0 && m.b < 0 && /이익잉여금|결손금/.test(n)) return `쌓인 손실(결손금)은 작년 말 ${abs(m.a)}에서 9월 말 ${ro(abs(m.b))} ${up ? '줄었어요' : '늘었어요'}${tail}.`;
  return `${eun(n)} 작년 말 ${won(m.a)}에서 9월 말 ${ro(won(m.b))} ${neg(m.a) !== neg(m.b) ? '바뀌었어요' : up ? '늘었어요' : '줄었어요'}${tail}.`;
}
export function whySay(m) {
  const r = m.r; if (!r) return m.sc ? ` 까닭을 적은 문장은 찾지 못했어요. 현금흐름표에 올해 ‘${m.sc[0]}’ ${abs(m.sc[1])}이 적혀 있어, 회사 묶음도 바뀌었어요.` : ''; const [k, a, v] = r, more = ['cf', 'eq'].includes(k) && r[3]?.length ? r[3].map(([n, z]) => `, ‘${n}’ ${k === 'eq' && z * v < 0 ? '−' : ''}${abs(z)}`).join('') : '', q = String(a).replace(/^[\d(]+[.)]\s*/, '').trim();
  if (k === 'cf') return ` 현금흐름표에 올해 1~9월 ‘${q}’ ${abs(v)}${more}이 적혀 있어요.`;
  if (k === 'eq') return ` 자본변동표에 올해 ‘${q}’ ${abs(v)}${more}이 적혀 있어요.`;
  if (k === 'eqt') return ` 자본변동표에 올해 ‘${q}’ ${abs(v)}이 자본 안에서 자리만 옮겼다고 적혀 있어요.`;
  if (k === 'oci') return ` 가진 땅이나 건물의 값을 다시 매겨 ‘${q}’ ${abs(v)}이 생겼어요.`;
  if (k === 'swap') return ` 그 사이 ${eun(nm(q))} ${abs(v)} ${v > 0 ? '늘었어요' : '줄었어요'}.`;
  if (k === 'ni') return ` 올해 1~9월 순${v < 0 ? '손실' : '이익'}은 ${abs(v)}이에요.`;
  if (k === 'net') return ` 현금흐름표에 올해 1~9월 ${v ? `새로 빌린 돈 ${abs(v)}` : ''}${v && r[3] ? ', ' : ''}${r[3] ? `갚은 돈 ${abs(r[3])}` : ''}이 적혀 있어요.`;
  if (k === 'dt') return ` 가진 땅이나 건물의 값을 다시 매겨 자본에 ${abs(v)}이 더해지면서, 나중에 낼 세금도 같이 늘었어요.`;
  if (k === 'note') return ` 보고서 주석의 표에 올해 ‘${q}’ ${v < 0 ? '−' : ''}${abs(v)}이 적혀 있어요.`;
  if (k === 'roll') return ` 변동표에서 가장 큰 까닭은 ${a.map(([z, , x]) => `${z.replace(/\(.*?\)$/, '')}(${abs(x)})`).join(', 다음은 ')}이에요.`;
  if (k === 'part') { const lo = Math.abs(v) < .05, hi = Math.abs(r[3]) < .05; return ` 주석을 보면 그 가운데 ‘${q}’ 하나가 ${lo ? `없다가 ${won(r[3])}이 생겼어요` : hi ? `${won(v)}이었는데 없어졌어요` : `${won(v)}에서 ${ro(won(r[3]))} ${r[3] > v ? '늘었어요' : '줄었어요'}`}.`; }
  if (k === 'cash') return ` 올해 1~9월 현금은 ${[['영업', a], ['투자', v], ['돈을 빌리고 갚는 일', r[3]]].map(([n, z]) => `${ro(n)} ${abs(z)} ${z < 0 ? '나갔고' : '들어왔고'}`).join(', ').replace(/나갔고$/, '나갔어요').replace(/들어왔고$/, '들어왔어요')}.`;
  return ` 보고서에는 “${a}”라고 적었어요.`;
}
/* 무엇을 먼저 보일까: 셈한 폭에 줄의 갈래마다 다른 무게. 이익잉여금이 순이익만큼 움직인 것은 순이익에서 이미 말한다 */
const heft = m => { const k = m.k.replace(/\s/g, ''); if (m.r?.[0] === 'ni') return 0; if (m.z === 'tax') return 3; if (m.z === 'oci') return /재평가/.test(k) ? 3 : 2; return /관계기업|공동기업|종속기업|대여금|매각예정|투자부동산|영업권|무형자산/.test(k) ? 1.5 : /유형자산|차입|사채|유동성/.test(k) ? 1.2 : /현금|이익잉여금|결손금/.test(k) ? .4 : /자본|잉여금|초과금/.test(k) ? .5 : /매출채권|매입채무|재고/.test(k) ? .7 : .8; };
export const allMoves = o => (o?.m || []).map(m => (o.sc && m.z === 'bs' && !m.r ? {...m, sc: o.sc} : m)).map((m, i) => ({id: `bm${i}`, m, s: moveSay(m) + (whySay(m) || NOWHY)}));
export function moves(o, n = 3) {
  const A = allMoves(o).map(x => ({...x, w: x.m.p * heft(x.m)})).filter(x => x.w > 0).sort((a, b) => b.w - a.w), out = [], seen = new Set();
  for (const x of A) { const r = x.m.r, k = r && ['oci', 'eq', 'eqt'].includes(r[0]) ? `${r[1]}`.replace(/\s/g, '') : x.m.z === 'oci' ? x.m.k.replace(/\s/g, '') : ''; if (k && seen.has(k) || seen.has(`~${x.m.k}`) || r?.[0] === 'swap' && seen.has(r[1])) continue; if (r?.[0] === 'swap') seen.add(`~${r[1]}`); if (k) seen.add(k); seen.add(x.m.k); out.push(x); if (out.length >= n) break; }
  const said = new Set(); /* 같은 까닭 문장을 두 줄에 되풀이하지 않는다 */ return out.map(x => { const m = / 까닭을 적은 문장은 찾지 못했어요\. (현금흐름표에 올해 .*? 회사 묶음도 바뀌었어요\.)/.exec(x.s); if (!m) return x; if (said.has(m[1])) return {...x, s: x.s.replace(m[0], '')}; said.add(m[1]); return x; });
}
