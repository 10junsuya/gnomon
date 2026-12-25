// AI가 쓴 질문의 '101억 원에서 167억 원으로'가 언제와 언제인지: 우리 재무 자료에서 두 값이 같이 맞는 때를 찾아 적는다. 못 찾으면 그렇다고 말한다. 짐작하지 않는다
import {agoOf} from './prowas.js';
const KEY = {'영업이익': r => r.op, '영업손실': r => -r.op, '영업이익률': r => p(r.op, r.rev), '매출': r => r.rev, '매출액': r => r.rev, '매출원가': r => r.cogs, '매출원가율': r => p(r.cogs, r.rev), '매출총이익률': r => p(r.rev - r.cogs, r.rev), '매출채권': r => r.ar, '영업활동 현금흐름': r => r.cfo, '영업현금흐름': r => r.cfo, '재고자산': r => r.inv, '순이익': r => r.ni, '순손실': r => -r.ni, '유형자산 취득': r => r.capex, '판매비와 관리비': r => r.sga, '판매비와 관리비 ÷ 매출': r => p(r.sga, r.rev), '현금및현금성자산': r => r.cash, '부채비율': r => r.debt};
const p = (a, b) => (a == null || !b ? null : a / b * 100), END = new Set(['매출채권', '재고자산', '현금및현금성자산', '부채비율']);
const num = s => { const z = String(s || '').replace(/−/g, '-').replace(/,/g, ''), m = /^(-)?(?:(\d+(?:\.\d+)?)조)? ?(?:(\d+(?:\.\d+)?)억)?(?: 원)?$/.exec(z.trim()), q = /^(-?\d+(?:\.\d+)?)%$/.exec(z.trim()); return q ? [+q[1], .06] : m && (m[2] || m[3]) ? [(m[1] ? -1 : 1) * ((+m[2] || 0) * 1e4 + (+m[3] || 0)), m[3] ? 1.01 : 60] : null; };
const T = /분기|1년 전|지난해|작년|올해|전년|\d{4}년|\d+월|상반기|하반기|누적|아홉 ?달|연말/, MOVE = /(?:원|%|일|배)에서 .{1,24}(?:원|%|일|배)(?:으로|로)/;
const add = (D, qs) => { const o = {}; for (const k of ['rev', 'cogs', 'sga', 'op', 'ni', 'cfo', 'capex']) { const v = qs.map(q => D[q]?.[k]); o[k] = v.some(x => x == null) ? null : v.reduce((a, b) => a + b, 0); } return o; };
export function whenOf(x, D, LQ = '2026Q3') {
  if (!MOVE.test(x.q || '') || T.test(x.q)) return ''; const now = D?.[LQ]; if (!now) return ''; const nine = ['Q1', 'Q2', 'Q3'], C = [[now, agoOf(D, LQ) || D['2025Q3'] || {}, '1년 전 3분기와 이번 3분기'], [now, D['2025Q3'] || {}, '1년 전 3분기와 이번 3분기'], [now, D['2025Q4'] || {}, '지난해 말과 올해 9월 말', 1], [now, D['2026Q2'] || {}, '2분기와 3분기'], [add(D, nine.map(q => `2026${q}`)), add(D, nine.map(q => `2025${q}`)), '지난해 1~9월과 올해 1~9월']];
  for (const [l, a, b] of x.ev || []) { const f = KEY[String(l).replace(/ \(.*\)$/, '').trim()], A = num(a), B = num(b); if (!f || !A || !B) continue; for (const [n, o, w, e] of C) { if (e && !END.has(l)) continue; const u = f(n), v = f(o); if (u != null && v != null && Math.abs(u - A[0]) <= A[1] && Math.abs(v - B[0]) <= B[1]) return `${END.has(l) ? w.replace('1년 전 3분기와 이번 3분기', '1년 전 9월 말과 올해 9월 말') : w}를 견준 숫자예요`.replace('월를', '월을').replace('말를', '말을'); } }
  return '앞 숫자가 언제 것인지 이 질문에 안 적혀 있어요. 원문에서 확인하세요';
}
