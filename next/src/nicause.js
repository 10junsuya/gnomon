// 순이익이 1년 전과 달라진 까닭을 앱이 가진 자료에서 찾는다. 예상 질문과 대본이 같이 쓴다. 지어내지 않고 손익계산서의 줄과 주석의 항목만 옮긴다. 시험: tools/test_ir.mjs, test_say.mjs
// 자료 차례: 영업이익 아래 줄(below.js, 더해서 순이익이 되는 것만) → 상황 장부의 줄(jb, 합계가 맞은 것만). 줄 안의 항목: askfit 의 s, below 의 o, whyq 의 과징금과 손상
const SAME = {세금: '법인세', 지분법: '지분법과 관계기업'}, flat = s => String(s).replace(/\(.*?\)/g, '').replace(/^.* 가운데 /, '').trim();
export const whyq = t => (globalThis.WHYQ?.q === '2026Q3' ? globalThis.WHYQ.co?.[t] : null) || null;
/* {d 순이익이 바뀐 돈, top: {n 줄 이름, a 이번, b 1년 전, d 바뀐 돈}, op: 영업이익이 까닭이면 1, sub: [항목, 억 원, 기간], rows} 또는 null */
export function niCause({t, q, y, B, J, Z}) {
  if (q?.ni == null || y?.ni == null || q.op == null || y.op == null) return null; const d = q.ni - y.ni; if (Math.abs(d) < 3) return null;
  const okB = B?.b?.length && Math.abs(B.b.reduce((s, z) => s + z[1], 0) - (q.ni - q.op)) <= Math.max(2, Math.abs(q.ni - q.op) * .02), rows = okB ? B.b.map(z => ({n: z[0], a: z[1], b: z[2] || 0})) : (J?.where || []).filter(z => z.of === 'ni' && z.per === '석달' && z.cur != null && z.prev != null && z.k !== '영업이익' && !/ 가운데 /.test(z.k) && z.chk?.includes('합계 맞음')).map(z => ({n: SAME[flat(z.k)] || flat(z.k), a: z.cur, b: z.prev})).filter(z => z.n.length > 1 && z.n.length <= 16 && !/순이익|영업이익/.test(z.n));
  const all = [...rows.map(z => ({...z, d: z.a - z.b})), {n: '영업이익', a: q.op, b: y.op, d: q.op - y.op, op: 1}].filter(z => z.d * d > 0).sort((a, b) => Math.abs(b.d) - Math.abs(a.d)), top = all[0]; if (!top || Math.abs(top.d) < Math.abs(d) * .35) return {d, top: null, rows, src: okB ? 'B' : 'J', sub: long(t, d, null)};
  const next = all.find(z => !z.op) || null, row = top.op ? null : top;
  return {d, top, next, op: !!top.op, rows, src: okB ? 'B' : 'J', sub: row && row.a * d > 0 ? part(t, row, d, B, Z) : top.op ? null : long(t, d, row)};
}
/* 줄 안에서 이름을 댈 수 있는 항목. 석 달 값이 먼저이고, 없으면 쌓인 값(기간을 꼭 같이 말한다) */
function part(t, row, d, B, Z) {
  const v = Math.abs(row.a); if (Z?.s?.[2] === row.n && !/판 손실|판 이익/.test(Z.s[0])) return [Z.s[0], Z.s[1], '석 달'];
  const o = row.n === '기타손익' ? (B?.o || []).filter(o => o[1] > 0 && o[1] >= v * .3 && o[1] <= v * 1.3 && (d > 0 ? /이익$|차익$/ : /손실$|차손$|손상$/).test(o[0]) && o[0].length <= 20).sort((a, b) => b[1] - a[1])[0] : null; if (o) return [o[0], o[1], '석 달'];
  return long(t, d, row);
}
function long(t, d, row) {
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
