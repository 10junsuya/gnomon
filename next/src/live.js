// 공시에 적힌 일이 지금도 살아 있나. 표는 live.json (tools/live.py). 개요, 오늘, 공시, 질문, 대본이 이것만 읽는다
//   overOf(접수번호) → 끝났으면 {k, d 끝난 날, no 끝냈다는 공시, why, s '해요' 문장, say '습니다' 문장}, 살아 있으면 null.   k: trust 자기 주식 신탁 해지, con 공급계약 해지, quit 거둬들임, cb 사채를 만기 전에 다 사들임, law 소송이 끝남, trust? 해지 공시는 있는데 어느 신탁인지 모름(앞날로 말하지 않는다. 문장은 빈다)
//   alive(접수번호) → 앞날이나 지금 일로 말해도 되나   lawOf(접수번호) → 소송을 낸 공시의 뒤: {st: drop 거둬들임, fin 끝남, rule 판결은 났고 더 다툴 수 있음, again 다시 다툼, d, no} 또는 null
// 시험: node tools/test_live.mjs
import L from './live.json' with {type: 'json'};
export const ASOF = L.asof; const md = d => `${d.slice(0, 4) === ASOF.slice(0, 4) ? '' : `${d.slice(0, 4)}년 `}${+d.slice(4, 6)}월 ${+d.slice(6)}일`;
export const lawOf = no => { const z = L.law[no]; return z ? {st: z[0], d: z[1], no: z[2]} : null; };
export function overOf(no) {
  const z = L.over[no]; if (!z || z[0] === 'part') return null; const [k, d, by, why = ''] = z, D = md(d), plan = d > ASOF, full = /완료|소진/.test(why);
  const say = k === 'trust' ? `${full ? '정한 만큼 다 사서 ' : /만료/.test(why) ? '기간이 끝나 ' : ''}${D}에 신탁을 끝${plan ? '내기로 했습니다' : '냈습니다'}.` : k === 'con' ? `이 계약은 ${D}에 해지됐다고 공시했습니다.` : k === 'quit' ? `이 결정은 ${D}에 거둬들였습니다.` : k === 'cb' ? `이 사채는 ${D}까지 회사가 만기 전에 다 사들였습니다.` : k === 'law' ? (why === 'drop' ? `이 소송은 낸 쪽이 거둬들였다고 ${D}에 공시했습니다.` : `이 다툼은 법원의 결정이 났다고 ${D}에 공시했습니다.`) : '';
  return {k, d, no: by, why, say, s: say.replace(/했습니다/g, '했어요').replace(/냈습니다/g, '냈어요').replace(/였습니다/g, '였어요')};
}
export const alive = no => !overOf(no);
