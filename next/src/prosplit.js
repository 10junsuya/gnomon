/* 회사가 나뉘거나 합쳐지고 사업을 사고판 일. 자료는 P.spl[종목코드] (tools/prosplit.py → public/prokr.js). 시험: node tools/test_split.mjs
 d 끝난 날(오늘 뒤면 예정) · k spin 인적분할, drop 물적분할, sell 사업을 넘김, buy 사업을 사 옴, in 남의 회사를 합침, kin 자회사를 합침, born 갈라져 나와 생긴 회사, out 연결에서 빠짐 · n 사업 이름 · w 새 회사나 상대, wc 그 종목코드
 na 순자산 · rv 그 사업의 최근 한 해 매출 · keep 남은 사업의 매출 · a 값 (억 원) · eff 1 이면 앞뒤 매출과 이익을 그대로 견줄 수 없음 · m 1 이면 날은 모르고 달만 앎 · sub 자회사가 한 일 · no 접수번호 · q 원문 줄 */
import {mergeWho} from './bigafter.js';
import {hide} from './people.js';
import {ASOF as ASOF_} from './live.js';
const bat = s => { const c = String(s).replace(/\([^)]*\)$|[^가-힣A-Za-z0-9]+$/g, '').trim().at(-1)?.charCodeAt(0); return c >= 0xac00 && c <= 0xd7a3 ? (c - 0xac00) % 28 : /[lmnr136780]$/i.test(s) ? 1 : 0; }, eul = s => s + (bat(s) ? '을' : '를'), wa = s => s + (bat(s) ? '과' : '와'), ro = s => { const b = bat(s); return s + (b && b !== 8 ? '으로' : '로'); }, iga = s => s + (bat(s) ? '이' : '가');
export const NOWD = ASOF_, QEND = '20260930';
/* 합치는 회사가 여럿이면 이름을 다 적고, 하나만의 매출(rv)은 전체로 읽히므로 뺀다 */
export const splitOf = (P, t) => { const L0 = P?.spl?.[t] || [], L = L0.some(e => e.w && hide(e.no, e.w) !== e.w) ? L0.map(e => (e.w ? {...e, w: hide(e.no, e.w)} : e)) : L0; return L.some(e => e.k === 'in' && mergeWho(e.no)) ? L.map(e => (e.k === 'in' && mergeWho(e.no) ? {...e, w: mergeWho(e.no), rv: null} : e)) : L; };
/* 회사가 1년 전 매출을 새로 적었으면(중단영업으로 뺐거나 합친 것처럼 다시 적음) 1년 전과는 견줄 수 있다. 최근 1년은 아니다 */
export const again = (P, t) => { const w = P.was?.[t], j = P.cols?.indexOf('rev'), o = P.co?.[t], old = w && o?.[7]?.[P.Q.indexOf('2025Q3') - o[6]]?.[j]; return !!w && w.v?.[j] != null && old != null && Math.abs(w.v[j] - old) > Math.abs(old) * .01; };
const real = (P, t, e) => e.eff && !(e.k === 'sell' && P.was?.[t]);
/* 이번 분기와 1년 전을 그대로 견줄 수 없게 만든 일. 가장 가까운 것 하나. from 을 주면 그날부터 */
export const cutNow = (P, t, from = '20251001', to = QEND) => splitOf(P, t).find(e => e.d >= from && e.d <= to && real(P, t, e)) || null;
export const away = e => ['spin', 'sell', 'out'].includes(e?.k);
export const when = e => `${e.d.slice(0, 4)}년 ${+e.d.slice(4, 6)}월${e.m ? '' : ` ${+e.d.slice(6)}일`}`;
const biz = e => (e.n ? `${e.n}${/사업|부문|공장|센터|\)$/.test(e.n) ? '' : ' 사업'}` : '한 사업');
/* 한 문장. short 이면 까닭과 상대를 뺀다 */
export function splitSay(e, now = NOWD) {
  if (!e) return ''; const f = e.d > now, by = e.sub ? `자회사 ${iga(e.sub)} ` : '', D = when(e);
  const s = {spin: () => `${eul(biz(e))} 떼어 새 회사${e.w ? ` ${e.w}` : ''}${e.w ? (bat(e.w) && bat(e.w) !== 8 ? '으로' : '로') : '로'} ${f ? '나눌 예정이에요' : '나눴어요'}`, drop: () => `${eul(biz(e))} 떼어 자회사${e.w ? ` ${eul(e.w)}` : '를'} ${f ? '만들 예정이에요' : '만들었어요'}`, sell: () => `${eul(biz(e))} ${e.w ? `${e.w}에 ` : ''}${f ? '넘길 예정이에요' : '넘겼어요'}`, buy: () => `${e.w ? `${e.w}에서 ` : ''}${eul(biz(e))} ${f ? '사 올 예정이에요' : '사 왔어요'}`, in: () => `${e.w ? eul(e.w) : '다른 회사를'} ${f ? '합칠 예정이에요' : '합쳤어요'}`, kin: () => (e.n ? `${eul(biz(e))} 계열사 ${e.w}에 넘겼어요` : `자회사${e.w && e.w !== '다른 회사' ? ' ' + eul(e.w) : '를'} ${f ? '합칠 예정이에요' : '합쳤어요'}`), born: () => `${e.w}에서 ${e.n ? `${ro(biz(e))} ` : ''}갈라져 나와 생겼어요`, out: () => `${iga(biz(e).replace(/\) 사업$/, ')'))} 연결 실적에서 빠졌어요`}[e.k]?.();
  return s ? `${D}에 ${by}${s}.` : '';
}
/* 재무 표와 개요의 숫자 옆에 붙일 말 */
export function splitNote(P, t) {
  const e = cutNow(P, t); if (!e) return ''; if (e.k === 'born') return `${splitSay(e)} 그래서 앞 분기와 1년 전 숫자가 없어요.`;
  const x = away(e) ? '떼어 내기 전' : '합치기 전'; if (again(P, t)) return `${splitSay(e)} 1년 전 매출과 이익은 회사가 다시 적은 값이라 견줄 수 있지만, 최근 1년(LTM)에는 ${x} 분기가 섞여 있어요.`;
  return `${splitSay(e)} ${x} 숫자는 고쳐 적지 않아서 YoY와 최근 1년(LTM), 재고일수를 그대로 견줄 수 없어요.`;
}
/* 표에서 바뀐 분기 */
export const splitQ = (P, t) => { const e = cutNow(P, t); return e && e.k !== 'born' ? `${e.d.slice(0, 4)}Q${Math.ceil(+e.d.slice(4, 6) / 3)}` : ''; };
