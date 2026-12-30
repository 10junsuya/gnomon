// 공시에 적힌 일이 지금도 살아 있나. 표는 live.json (tools/live.py). 개요, 오늘, 공시, 질문, 대본이 이것만 읽는다
//   overOf(접수번호) → 끝났으면 {k, d 끝난 날, no 끝냈다는 공시, why, s '해요' 문장, say '습니다' 문장}, 살아 있으면 null.   k: trust 자기 주식 신탁 해지, con 공급계약 해지, quit 거둬들임, cb 사채를 만기 전에 다 사들임, law 소송이 끝남, held 법원이 처분을 멈춰 둠, void 처분이 없어짐, rid 과징금을 취소하는 판결, clr 보증이 풀림, safe 중대재해가 아님, gone 신청을 거둬들임 (tools/evnow.py), cbq 9월 말 미상환 표에 없는 사채(갚았거나 주식으로 바뀜), trust? 해지 공시는 있는데 어느 신탁인지 모름(앞날로 말하지 않는다. 문장은 빈다)
//   alive(접수번호) → 앞날이나 지금 일로 말해도 되나   lawOf(접수번호) → 소송을 낸 공시의 뒤: {st: drop 거둬들임, fin 끝남, rule 판결은 났고 더 다툴 수 있음, again 다시 다툼, d, no} 또는 null
//   leftOf(접수번호) → 일부만 남은 사채면 9월 말에 남은 원, 아니면 null   freeOf(종목) → 관리종목에서 풀렸으면 {d 날(모르면 ''), q 원문, s, say}
//   courtOf(접수번호) → 영업정지, 입찰 제한 처분을 다투는 소송의 판결 {r: lose|win, n 심급, d, q 원문, s, say} 또는 null
// 시험: node tools/test_live.mjs
import L from './live.json' with {type: 'json'};
export const ASOF = L.asof; const md = d => `${d.slice(0, 4) === ASOF.slice(0, 4) ? '' : `${d.slice(0, 4)}년 `}${+d.slice(4, 6)}월 ${+d.slice(6)}일`;
const yo = t => t.replace(/했습니다/g, '했어요').replace(/냈습니다/g, '냈어요').replace(/였습니다/g, '였어요').replace(/([^\s]*[았었겠졌])습니다/g, '$1어요').replace(/습니다/g, '어요').replace(/입니다/g, '이에요');
export const lawOf = no => { const z = L.law[no]; return z ? {st: z[0], d: z[1], no: z[2]} : null; };
/* 줄 앞에 붙이는 짧은 말 */
const TAG = {held: '법원이 처분을 멈춰 둠', void: '처분이 없어짐', rid: '취소 판결이 남', clr: '보증이 풀림', safe: '중대재해가 아니었음', gone: '신청을 거둬들임', con: '해지됨', quit: '거둬들임', cb: '회사가 다 되사들임', law: '다툼이 끝남', trust: '신탁을 끝냄'};
export function overOf(no) {
  const z = L.over[no]; if (!z || z[0] === 'part') return null; const [k, d, by, why = '', amt = 0] = z, D = md(d), plan = d > ASOF, full = /완료|소진/.test(why);
  const say = k === 'trust' ? `${full ? '정한 만큼 다 사서 ' : /만료/.test(why) ? '기간이 끝나 ' : ''}${D}에 신탁을 끝${plan ? '내기로 했습니다' : '냈습니다'}.` : k === 'con' ? `이 계약은 ${D}에 해지됐다고 공시했습니다.` : k === 'quit' ? `이 결정은 ${D}에 거둬들였습니다.` : k === 'cb' ? `이 사채는 ${D}까지 회사가 만기 전에 다 사들였습니다.` : k === 'cbq' ? (why === 'away' ? '3분기보고서에서 이 사채를 찾지 못했습니다. 남아 있는지는 확인하지 못했습니다.' : why === 'paid' ? '이 사채는 9월 말까지 갚거나 주식으로 바뀌어 남아 있지 않습니다.' : '이 사채는 3분기보고서의 9월 말 남은 사채에 없습니다.') : k === 'held' ? `법원이 판결이 날 때까지 이 처분을 멈춰 두었다고 ${D}에 공시했습니다.` : k === 'void' ? `이 처분은 취소돼 없어졌다고 ${D}에 공시했습니다.` : k === 'rid' ? `이 과징금을 취소하는 판결을 받았다고 ${D}에 공시했습니다. 상대가 다시 다투거나 과징금을 다시 매길 수 있다고 적었습니다.` : k === 'clr' ? `이 보증이나 담보는 풀렸다고 ${D}에 공시했습니다.` : k === 'safe' ? `조사한 결과 중대재해가 아니었다고 ${D}에 공시했습니다.` : k === 'gone' ? `낸 쪽이 신청을 거둬들였다고 ${D}에 공시했습니다.` : k === 'law' ? (why === 'drop' ? `이 소송은 낸 쪽이 거둬들였다고 ${D}에 공시했습니다.` : `이 다툼은 법원의 결정이 났다고 ${D}에 공시했습니다.`) : '';
  return {k, d, no: by, why, amt, say, s: yo(say), tag: TAG[k] || ''};
}
export const alive = no => !overOf(no);
const UNK = new Set(L.unk || []); export const unkOf = no => UNK.has(no);   // 9월 말에 얼마가 남았는지 보고서에서 확인하지 못한 사채. 금액은 처음 낸 것이라고 말한다 (미코 제16회)
export const leftOf = no => L.left?.[no] || null, partOf = no => L.left?.[no] === 0;   // partOf: 일부는 갚았는데 남은 금액을 모름
export function freeOf(t) { const z = L.free?.[t]; if (!z) return null; const say = `${z[0] ? `${md(z[0])}에 ` : ''}관리종목에서 풀렸다고 보고서에 적었습니다.`; return {d: z[0], q: z[1], say, s: yo(say)}; }
export function courtOf(no) { const z = L.court?.[no]; if (!z) return null; const [r, n, d, q] = z, say = `처분을 거둬 달라고 낸 소송은 ${d ? `${md(d)} ` : ''}${n}심에서 ${r === 'lose' ? '졌' : '이겼'}습니다.`; return {r, n, d, q, say, s: yo(say)}; }
/* 9월 말 뒤에 주식으로 바꿔 달라는 청구가 있었던 사채. 얼마인지는 공시 제목에 없다 (비츠로시스 제13회) */
export const cvtOf = no => { const z = L.cvt?.[no]; return z ? {d: z[0], no: z[1], s: `${md(z[0])}에 주식으로 바꿔 달라는 청구가 있었다고 공시했어요. 얼마가 남았는지는 그 공시의 제목에 없어요.`} : null; };
export const leftDay = no => (L.lq?.[no] ? md(L.lq[no]) : '9월 말');   // 남은 금액을 읽은 날
/* 주식을 줄이거나 합치느라 지금 거래가 멈춰 있으면 멈춘 날 (비츠로시스 12월 16일). X 는 그 회사의 공시 줄 */
export function haltOf(X) { const i = (X || []).find(i => i.ty === 'mkt' && /거래 ?정지/.test(i.t) && /자본감소|감자|병합/.test(i.t) && !/해제/.test(i.t) && !i.nx && !i.off && /상장일 전일|변경상장/.test(rw(i, '풀리는 때')) && rw(i, '멈춘 때').slice(0, 10).replace(/-/g, '') <= ASOF && i.d >= `${ASOF.slice(0, 4)}0101`), d = i && rw(i, '멈춘 때').slice(0, 10).split('-'); return d ? `${+d[1]}월 ${+d[2]}일` : ''; }
const rw = (i, k) => (i?.raw || []).find(x => x[0] === k)?.[1] || '';
