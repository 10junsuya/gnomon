// 공시 표의 칸에는 없고 본문에만 있는 것 (tools/evmore.py). termOf(i) 계약 기간을 달로, isGift(no) 돈을 내지 않고 받는 자기 주식, amOf(no) 본문에 적힌 금액(크기를 가르는 데만), recOf(i) 앞으로 올 배당 기준일
import M from './evmore.json' with {type: 'json'};
import RUM from './rumor.json' with {type: 'json'};
const D = d => Date.UTC(+d.slice(0, 4), +d.slice(4, 6) - 1, +d.slice(6));
/* 계약 기간 칸보다 짧게 일한다고 이름이나 본문에 적은 계약의 달 수와 첫 해 (엘앤에프 LFP 2028~2031년, 총 4년간) */
export const realOf = no => { const z = M.span?.[no]; return z ? {m: z[0], y: z[1], q: z[2]} : null; };
export function termOf(i) {
  const r = realOf(i.no); if (r) return {m: r.m, q: r.q, e: i.end, after: r.y ? `${r.y}년부터 ` : ''};
  const s = i.s || i.d, e = i.end; if (e && s && e > s && +e.slice(0, 4) < 2090) { const m = (D(e) - D(s)) / 864e5 / 30.44; return m > .5 ? {m, e} : null; }
  const z = M.term[i.no]; if (!z || /첫 ?\d|초기|최초 ?\d/.test(z[1])) return null; return {m: z[0], q: z[1], after: /착공/.test(z[1]) ? '착공한 뒤 ' : /상업 ?운전/.test(z[1]) ? '상업운전을 시작한 뒤 ' : /공급 ?개시|개시일/.test(z[1]) ? '공급을 시작한 뒤 ' : ''};
}
/* 소문이나 보도에 대한 답 가운데 인수, 매각이 어디까지 왔는지 적은 문장 (tools/rumor.py) → {s 회사가 적은 말, w 무게} */
export const rumOf = no => { const z = RUM[no]; return z ? {s: z[0], w: z[1] ? 9 : 3} : null; };
/* 새로 딴 것이 아니라 있던 계약이 저절로 이어진 것 */
export const isRen = no => !!M.ren?.[no];
export const isGift = no => !!M.gift[no];
/* 단기차입금 증가: 1 빌린 돈이 아니라 빌릴 수 있는 한도, 2 한도가 일부 섞임 */
export const limOf = no => M.lim?.[no] || 0;
export const amOf = no => M.am[no] || null;
export const recOf = i => { if (i.ty !== 'div' || i.off || i.sub) return ''; const m = /(\d{4})[-년.] ?(\d{1,2})[-월.] ?(\d{1,2})/.exec((i.raw || []).find(x => x[0] === '배당 기준일')?.[1] || ''); return m ? m[1] + m[2].padStart(2, '0') + m[3].padStart(2, '0') : ''; };
/* 달 수를 말로: 240 → 20년, 30 → 2년 6개월, 9 → 9개월 */
export const spanSay = m => { const n = Math.round(m), y = Math.floor(n / 12), r = n % 12; return y && r ? (y >= 5 && r <= 1 ? `${y}년` : `${y}년 ${r}개월`) : y ? `${y}년` : `${n}개월`; };
const co = s => String(s || '').replace(/^[-·\s]+/, '').replace(/\((?:주|유)\)|㈜|주식회사|유한회사/g, ' ').replace(/\((?:이하|구)[^)]*\)/g, ' ').replace(/\s+/g, ' ').trim();
/* 최대주주가 바뀌는 주식 계약: {w 새 최대주주가 될 곳, d 바뀌는 날, br 계약이 깨졌다는 정정사유} */
export const buyerOf = no => { const z = M.own?.[no]; return z ? {w: co(z[0]), d: z[1], br: /일부|종결\)/.test(z[2]) ? '' : z[2]} : null; };
/* 소송을 낸 쪽 */
export const suerOf = no => { const A = co(M.suer?.[no]).split(/[,;]|(?:^|\s)\d+[.)]\s/).map(z => z.trim()).filter(Boolean), w = A.length > 1 ? `${A[0]} 외 ${A.length - 1}` : A[0] || ''; return w.length > 1 && w.length <= 40 ? w : ''; };
/* 보통주가 아닌 주식(전환우선주 따위)만 새로 파는 유상증자 */
export const isPref = no => !!M.pref?.[no];
/* 고친 글에 없어졌다고 적은 보증 */
export const goneOf = no => !!M.gone?.[no];
/* 거래소 안내와 물음에 대한 답에서 이 회사 이야기만 */
export const factOf = no => M.say?.[no] || '';
/* 새 빚이 아니라 있던 빚의 기간을 늘리거나(1) 갈아타는(3) 보증과 대여. 늘린 몫과 새 몫이 섞인 것(2)은 넣지 않는다 */
export const extOf = no => M.ext?.[no] || 0, isExt = no => extOf(no) % 2 === 1;
/* 자본준비금을 줄여 만든 돈으로 주는 배당(감액배당). 1 모두, 2 일부 */
export const gamOf = no => M.gam?.[no] || 0, gamSay = no => ({1: '자본준비금을 줄여 만든 돈으로 줌(감액배당)', 2: '일부는 자본준비금을 줄여 만든 돈(감액배당)'}[gamOf(no)] || '');
