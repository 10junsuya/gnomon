// 자회사가 낸 공시의 비율은 그 자회사의 자기자본, 자산, 매출에 견준 값이다. 이 회사 연결 기준으로 다시 셈한 %를 같이 말한다. 표는 src/evwho.json (tools/evwho.py)
import T from './evwho.json' with {type: 'json'};
import TK from './take.json' with {type: 'json'};
/* 채무인수 공시: 1 맡은 공사를 제때 못 지어 이미 떠안은 것, 2 제때 못 지으면 떠안는 조건, 0 그 밖의 떠안기로 한 것, null 채무인수가 아님 (tools/take.py) */
export const takeOf = no => TK[no] ?? null;
const BASE = {자기자본: '자기자본', 자산: '자산', '최근 매출': '매출', 매출: '매출'}, p2 = v => `${v >= 10 ? +v.toFixed(1) : v >= 1 ? +v.toFixed(1) : +v.toFixed(2) || 0.01}%`;
/* {n 자회사 이름, p 이 회사 연결 기준 %, 또는 null, out 1이면 연결에 안 드는 회사} */
export const whoOf = no => { const z = T[no]; return z ? {n: z[0], p: z[1], out: z[2] === 1, unk: z[2] === 2, mine: z[3]} : null; };
/* '그 자회사 자기자본의 20.6%, 이 회사 연결 기준으로는 2%'. '종속회사의 주요경영사항' 공시는 처음부터 이 회사 연결 기준이다 */
export function subRate(i, pct) { const z = i?.sub && BASE[i.of] ? whoOf(i.no) : null; return z?.mine ? `이 회사 연결 ${BASE[i.of]}의 ${pct}` : z ? `그 자회사 ${BASE[i.of]}의 ${pct}${z.out ? ', 이 회사 연결에는 안 드는 곳' : z.p != null ? `, 이 회사 연결 기준으로는 ${p2(z.p)}` : ''}` : ''; }
/* 표의 좁은 칸: 이 회사 연결 기준만 */
export function subCell(i) { const z = i?.sub && BASE[i.of] ? whoOf(i.no) : null; return !z ? null : z.p == null ? '' : `연결 ${BASE[i.of]} ${p2(z.p)}`; }
/* 이 회사에 견준 크기(%): 자회사 일이면 연결로 셈한 값, 셈할 수 없으면 0 */
export const ownPct = i => { const z = i?.sub && BASE[i.of] ? whoOf(i.no) : null; return z ? z.p || 0 : i?.pct || 0; };
