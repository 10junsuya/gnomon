// 공시에 적힌 일이 지금도 살아 있나. 표는 live.json (tools/live.py). 개요, 오늘, 공시, 질문, 대본이 이것만 읽는다
//   overOf(접수번호) → 끝났으면 {k, d 끝난 날, no 끝냈다는 공시, why, s '해요' 문장, say '습니다' 문장}, 살아 있으면 null.   k: trust 자기 주식 신탁 해지, con 공급계약 해지, quit 거둬들임, cb 사채를 만기 전에 다 사들임, law 소송이 끝남, cbq 9월 말 미상환 표에 없는 사채(갚았거나 주식으로 바뀜), trust? 해지 공시는 있는데 어느 신탁인지 모름(앞날로 말하지 않는다. 문장은 빈다)
//   alive(접수번호) → 앞날이나 지금 일로 말해도 되나   lawOf(접수번호) → 소송을 낸 공시의 뒤: {st: drop 거둬들임, fin 끝남, rule 판결은 났고 더 다툴 수 있음, again 다시 다툼, d, no} 또는 null
//   leftOf(접수번호) → 일부만 남은 사채면 9월 말에 남은 원, 아니면 null   freeOf(종목) → 관리종목에서 풀렸으면 {d 날(모르면 ''), q 원문, s, say}
//   courtOf(접수번호) → 영업정지, 입찰 제한 처분을 다투는 소송의 판결 {r: lose|win, n 심급, d, q 원문, s, say} 또는 null
// 시험: node tools/test_live.mjs
import L from './live.json' with {type: 'json'};
export const ASOF = L.asof; const md = d => `${d.slice(0, 4) === ASOF.slice(0, 4) ? '' : `${d.slice(0, 4)}년 `}${+d.slice(4, 6)}월 ${+d.slice(6)}일`;
const yo = t => t.replace(/했습니다/g, '했어요').replace(/냈습니다/g, '냈어요').replace(/였습니다/g, '였어요').replace(/([^\s]*[았었겠졌])습니다/g, '$1어요').replace(/습니다/g, '어요').replace(/입니다/g, '이에요');
export const lawOf = no => { const z = L.law[no]; return z ? {st: z[0], d: z[1], no: z[2]} : null; };
export function overOf(no) {
  const z = L.over[no]; if (!z || z[0] === 'part') return null; const [k, d, by, why = ''] = z, D = md(d), plan = d > ASOF, full = /완료|소진/.test(why);
  const say = k === 'trust' ? `${full ? '정한 만큼 다 사서 ' : /만료/.test(why) ? '기간이 끝나 ' : ''}${D}에 신탁을 끝${plan ? '내기로 했습니다' : '냈습니다'}.` : k === 'con' ? `이 계약은 ${D}에 해지됐다고 공시했습니다.` : k === 'quit' ? `이 결정은 ${D}에 거둬들였습니다.` : k === 'cb' ? `이 사채는 ${D}까지 회사가 만기 전에 다 사들였습니다.` : k === 'cbq' ? (why === 'away' ? '3분기보고서에서 이 사채를 찾지 못했습니다. 남아 있는지는 확인하지 못했습니다.' : why === 'paid' ? '이 사채는 9월 말까지 갚거나 주식으로 바뀌어 남아 있지 않습니다.' : '이 사채는 3분기보고서의 9월 말 남은 사채에 없습니다.') : k === 'law' ? (why === 'drop' ? `이 소송은 낸 쪽이 거둬들였다고 ${D}에 공시했습니다.` : `이 다툼은 법원의 결정이 났다고 ${D}에 공시했습니다.`) : '';
  return {k, d, no: by, why, say, s: yo(say)};
}
export const alive = no => !overOf(no);
const UNK = new Set(L.unk || []); export const unkOf = no => UNK.has(no);   // 9월 말에 얼마가 남았는지 보고서에서 확인하지 못한 사채. 금액은 처음 낸 것이라고 말한다 (미코 제16회)
export const leftOf = no => L.left?.[no] || null, partOf = no => L.left?.[no] === 0;   // partOf: 일부는 갚았는데 남은 금액을 모름
export function freeOf(t) { const z = L.free?.[t]; if (!z) return null; const say = `${z[0] ? `${md(z[0])}에 ` : ''}관리종목에서 풀렸다고 보고서에 적었습니다.`; return {d: z[0], q: z[1], say, s: yo(say)}; }
export function courtOf(no) { const z = L.court?.[no]; if (!z) return null; const [r, n, d, q] = z, say = `처분을 거둬 달라고 낸 소송은 ${d ? `${md(d)} ` : ''}${n}심에서 ${r === 'lose' ? '졌' : '이겼'}습니다.`; return {r, n, d, q, say, s: yo(say)}; }
