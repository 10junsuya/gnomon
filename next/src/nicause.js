// 순이익이 1년 전과 달라진 까닭을 앱이 가진 자료에서 찾는다. 예상 질문과 대본이 같이 쓴다. 지어내지 않고 손익계산서의 줄과 주석의 항목만 옮긴다. 시험: tools/test_ir.mjs, test_say.mjs
// 자료 차례: 영업이익 아래 줄(below.js, 더해서 순이익이 되는 것만) → 상황 장부의 줄(jb, 합계가 맞은 것만). 줄 안의 항목: askfit 의 s, below 의 o, whyq 의 과징금과 손상
import {tidyI} from './proopw';
const SAME = {세금: '법인세', 지분법: '지분법과 관계기업'}, flat = s => String(s).replace(/\(.*?\)/g, '').replace(/^.* 가운데 /, '').trim();
export const whyq = t => (globalThis.WHYQ?.q === '2026Q3' ? globalThis.WHYQ.co?.[t] : null) || null;
/* 흑자·적자가 바뀌거나 반으로 줄지는 않았지만 까닭을 말할 만큼 움직인 것: 영업이익과 방향이 다르거나, 25% 넘게 줄거나 반 넘게 늘었다 */
export const niMoved = (q, y) => { if (!(q?.ni > 0 && y?.ni > 0) || q.op == null || y.op == null) return false; const d = q.ni - y.ni, r = q.ni / y.ni - 1, o = q.op - y.op; return Math.abs(d) >= 5 && (o * d < 0 && Math.abs(r) >= .03 && Math.abs(o) >= Math.abs(y.op) * .05 && Math.abs(o - d) >= Math.max(10, y.ni * .1) || r <= -.2 || r >= .5); };
/* {d 순이익이 바뀐 돈, top: {n 줄 이름, a 이번, b 1년 전, d 바뀐 돈}, op: 영업이익이 까닭이면 1, sub: [항목, 억 원, 기간], rows} 또는 null */
export function niCause({t, q, y, B, J, Z, big}) {
  if (q?.ni == null || y?.ni == null || q.op == null || y.op == null) return null; const d = q.ni - y.ni; if (Math.abs(d) < 3) return null;
  const okB = B?.b?.length && Math.abs(B.b.reduce((s, z) => s + z[1], 0) - (q.ni - q.op)) <= Math.max(2, Math.abs(q.ni - q.op) * .02), rows = okB ? B.b.map(z => ({n: z[0], a: z[1], b: z[2] || 0})) : (J?.where || []).filter(z => z.of === 'ni' && z.per === '석달' && z.cur != null && z.prev != null && z.k !== '영업이익' && !/ 가운데 /.test(z.k) && (z.chk?.includes('합계 맞음') || part1(z, d))).map(z => ({n: SAME[flat(z.k)] || (/공정가치.*평가/.test(z.k) ? '투자자산 평가손익' : flat(z.k)), a: z.cur, b: z.prev})).filter(z => z.n.length > 1 && z.n.length <= 16 && !/순이익|영업이익/.test(z.n));
  LONGB = big || null; const all = [...rows.map(z => ({...z, d: z.a - z.b})), {n: '영업이익', a: q.op, b: y.op, d: q.op - y.op, op: 1}].filter(z => z.d * d > 0).sort((a, b) => Math.abs(b.d) - Math.abs(a.d)), top = all[0]; if (!top || Math.abs(top.d) < Math.abs(d) * .35) return {d, top: null, rows, src: okB ? 'B' : 'J', sub: long(t, d, null)};
  const next = all.find(z => !z.op) || null, row = top.op ? null : top;
  return {d, top, next, op: !!top.op, rows, src: okB ? 'B' : 'J', sub: row && row.a * d > 0 ? part(t, row, d, B, Z) : top.op ? null : long(t, d, row)};
}
/* 줄 안에서 이름을 댈 수 있는 항목. 석 달 값이 먼저이고, 없으면 쌓인 값(기간을 꼭 같이 말한다) */
function part(t, row, d, B, Z) {
  const v = Math.abs(row.a); if (Z?.s?.[2] === row.n && !(/이자/.test(Z.s[0]) && row.n === '기타손익' && B?.b?.some(z => z[0] === '금융손익')) && !/판 손실|판 이익/.test(Z.s[0])) return [Z.s[0], Z.s[1], '석 달'];
  const o = row.n === '기타손익' ? (B?.o || []).filter(o => o[1] > 0 && o[1] >= v * .3 && o[1] <= v * 1.3 && (d > 0 ? /이익$|차익$/ : /손실$|차손$|손상$/).test(o[0]) && o[0].length <= 20).sort((a, b) => b[1] - a[1])[0] : null; if (o) return [o[0], o[1], '석 달'];
  return long(t, d, row);
}
/* 다 더해 맞춰 보지는 못한 줄('합계 일부'): 비용은 두 해 다 빠진 것, 수익은 두 해 다 더해진 것으로 적혔고 혼자서 변화의 절반을 넘을 때만 */
const part1 = (z, d) => /합계 일부/.test(z.chk || '') && (/비용$|원가$|손실$|^세금$/.test(z.k) ? z.cur <= 0 && z.prev <= 0 : /수익$|이익$/.test(z.k) && z.cur >= 0 && z.prev >= 0) && (z.cur - z.prev) * d > 0 && Math.abs(z.cur - z.prev) >= Math.abs(d) * .5;
/* 손익계산서와 주석의 큰 항목(P.big, tools/bigitem.py): 손상처럼 순이익이 움직인 쪽과 같은 것만. 쌓인 값이면 기간을 같이 말한다 */
let LONGB = null;
const nice = n => n.replace(/(처분|폐기)(손실|이익)$/, ' $1$2').replace(/손상차손$/, ' 손상').replace(/투자주식|투자(?= )/, '').replace(/환입액?$/, '환입').replace(/및/, ' 및 ').replace(/ +/g, ' ').trim();
const item = (d, lo, hi, a) => (LONGB || []).filter(z => z.d * d > 0 && (d < 0 ? /손상|처분손실|폐기|소송|과징금/ : /처분이익|환입|염가매수|보험차익|채무면제|손해배상/).test(z.n)).map(z => (z.q > 0 && z.q > (z.q0 || 0) * 1.5 && (!a || z.q >= a * .5) ? [nice(z.n), z.q, '석 달'] : z.c > 0 && z.c > (z.c0 || 0) * 1.5 ? [nice(z.n), z.c, z.y ? '한 해' : '1~9월'] : null)).filter(z => z && z[1] >= lo && z[1] <= hi).sort((x, y) => y[1] - x[1])[0] || null;
function long(t, d, row) {
  if (LONGB && (!row || row.n === '기타손익' || /기타|영업외/.test(row.n))) { const z = item(d, Math.max(Math.abs(row?.d || d) * .3, 5), row ? Math.abs(row.a) * 1.3 : Infinity, row ? Math.abs(row.a) : 0); if (z) return z; }
  const w = whyq(t); if (d > 0 || !w || row && row.n !== '기타손익' && !/기타|영업외/.test(row.n)) return null; const lo = Math.max(Math.abs(row?.d || d) * .3, 5);
  if (w.f && w.f[1] === '올해 1~9월' && w.f[0] >= lo && (!row || w.f[0] <= Math.abs(row.a) * 1.3)) return ['과징금', w.f[0], '1~9월']; const m = w.m?.find(z => z[1] >= lo && z[1] > z[2] * 1.5); return m ? [m[0].replace(/손상차손$/, ' 손상'), m[1], w.p] : null;
}
/* 은행, 보험, 증권: 어디에서 벌었나. 이름은 소리 내어 읽을 말로 */
export const EARN = {이자: '순이자이익', 수수료: '순수수료이익', 보험: '보험손익', 투자: '투자손익', 판관비: '판매비와 관리비', '떼일 돈에 쌓은 몫': '못 받을 돈에 대비해 쌓은 돈', 나머지: '그 밖의 영업손익'};
export function earnOf(t, q = null, y = null) {
  const L = (whyq(t)?.s || []).filter(z => EARN[z[0]] && (Math.abs(z[1]) >= 1 || Math.abs(z[2]) >= 1)); if (L.length < 2) return [];
  /* 증권사: 영업이익에서 위의 줄을 모두 빼고 남는 것(가진 채권과 주식, 파생상품, 외환 따위). 보험사는 두 줄이 이미 거의 전부라 셈하지 않는다 */
  if (q?.op != null && y?.op != null && L.some(z => z[0] === '수수료') && !L.some(z => /보험|투자/.test(z[0]))) { const f = i => +((i === 1 ? q.op : y.op) - L.reduce((s, z) => s + z[i], 0)).toFixed(2), a = f(1), b = f(2); if (Math.abs(a - b) >= Math.max(10, Math.abs(q.op - y.op) * .3)) L.push(['나머지', a, b, L.some(z => z[0] === '판관비') ? [] : ['판매비와 관리비']]); }
  return L;
}
/* 금융손익이나 기타손익 안에서 1년 전보다 가장 크게 달라진 항목 하나. 상황 장부의 niw(tools/proopw.py, 묶음을 더하면 순이익이 바뀐 돈과 같은 회사만)에서 읽고 셈은 하지 않는다.
   가장 크게 달라진 항목의 이름을 쉬운 말로 못 바꾸면 말하지 않는다. {n 이름, v 이번, b 1년 전, s 문장, gone 이번에는 없어진 것} */
const PLAINN = [[/환율|외화|외환|통화선/, ['환율로 난 손실', '환율로 난 이익'], 0], [/사채상환/, ['사채를 갚으며 난 손실', '사채를 갚으며 난 이익'], 1], [/파생/, ['파생상품에서 난 손실', '파생상품에서 난 이익'], 1], [/금융(자산|상품|부채).*평가|공정가치.*평가/, ['금융상품의 값이 바뀌어 난 손실', '금융상품의 값이 바뀌어 난 이익'], 1], [/금융(자산|상품).*처분/, ['금융자산을 팔아 난 손실', '금융자산을 팔아 난 이익'], 1],
  [/(관계|종속|공동)기업.*처분/, ['다른 회사 지분을 판 손실', '다른 회사 지분을 판 이익'], 0], [/투자부동산.*처분/, ['투자 부동산을 판 손실', '투자 부동산을 판 이익'], 2], [/매각예정.*처분/, ['팔기로 했던 자산을 판 손실', '팔기로 했던 자산을 판 이익'], 2], [/유형자산.*처분/, ['땅, 건물, 설비를 판 손실', '땅, 건물, 설비를 판 이익'], 2], [/유형자산.*손상/, ['땅, 건물, 설비의 손상', null], 2], [/영업권.*손상/, ['영업권 손상', null], 0], [/무형자산.*손상/, ['무형자산 손상', null], 2], [/염가매수/, [null, '다른 회사를 싸게 사서 난 이익'], 2], [/채무면제/, [null, '빚을 덜어 받아 난 이익'], 0], [/기부금/, ['기부금', null], 2], [/소송/, ['소송으로 쌓은 돈', '소송으로 쌓은 돈을 되돌린 이익'], 2], [/^이자비용$/, ['이자비용', null], 1]];
export function movedIn(t, row, d, W) {
  const N = globalThis.PROJB?.[t]?.q === '2026Q3' ? globalThis.PROJB[t].niw : null, x = N?.i && tidyI(N.i).filter(x => (x[1] - x[2]) * d > 0)[0]; if (!x || !row || row.a == null || !/금융|기타|영업외/.test(row.n)) return null;
  const n = x[0].replace(/\((?:금융|기타)[^)]*\)/g, ''), g = /^(금융|기타)손익 안의/.exec(n)?.[1], fin = /금융/.test(row.n), r = PLAINN.find(z => z[0].test(n)); if (!r || g && (g === '금융') !== fin || !g && r[2] === 1 && !fin || r[2] === 2 && fin || !g && r[2] === 0 && !N.g.some(z => (fin ? /금융/ : /기타/).test(z[0]) && (z[1] - z[2]) * d > 0 && !N.g.some(o => o !== z && /금융|기타/.test(o[0]) && (o[1] - o[2]) * d > 0))) return null;
  const mv = Math.abs(x[1] - x[2]), gr = N.g.find(z => (fin ? /금융/ : /기타/).test(z[0])), rd = Math.max(Math.abs(row.a - (row.b ?? 0)), gr && (gr[1] - gr[2]) * d > 0 ? Math.abs(gr[1] - gr[2]) : 0); if (mv < 3 || mv < rd * .4 || mv > rd * 1.3) return null;
  if (x[1] * d > 0 && Math.abs(x[1]) >= 1 && Math.abs(x[1]) >= Math.abs(row.a) * .3 && Math.abs(x[1]) <= Math.max(Math.abs(row.a) * 1.5, rd * 1.1)) { const m = r[1][d > 0 ? 1 : 0]; return m ? {n: m, v: Math.abs(x[1]), b: x[2], s: `그 안에서 1년 전보다 가장 크게 달라진 것은 ${m}, ${W(Math.abs(x[1]))}입니다.`} : null; }
  if (x[2] * d < 0 && Math.abs(x[1]) < Math.abs(x[2]) * .05) { const m = r[1][d > 0 ? 0 : 1]; return m ? {n: m, v: 0, b: x[2], gone: 1, s: `1년 전에는 ${m} ${W(Math.abs(x[2]))}이 있었지만, 이번에는 거의 없습니다.`} : null; }
  return null;
}
/* 그 항목을 두고 묻는 말. 없어진 것이면 다시 날 일이 있는지만 */
export const goneAsk = m => (/이익$/.test(m.n) ? '이런 이익이 다시 날 일이 있습니까, 지금 모습이 보통 때입니까?' : '같은 손실이 다시 날 수 있습니까?');
