// 자기자본의 20%를 넘는, 연결에 안 드는 회사의 지분 한 덩어리 (tools/stake.py → stake.json). 개요의 '빚과 현금' 줄과 질문이 같이 읽는다. 보고서에서 증명된 것만 있으므로, 없다고 해서 그런 지분이 없다는 뜻은 아니다
//   stakeOf(t) → [{n 이름, h 지분율, a 9월 말 억, p 자기자본의 %, b 지난 결산 말 억 또는 0, fv 1 금융자산 | 0 지분법, no}]
import S from './stake.json' with {type: 'json'};
const bare = n => n.replace(/\((?:주|유)\)|㈜|주식회사 ?/g, '').replace(/\s+/g, ' ').trim();
export const stakeOf = t => (S[t]?.L || []).map(([n, h, a, p, b, k]) => ({n: bare(n), h, a, p, b, fv: +(k === 'fv'), no: S[t].no}));
export function stakeAsk(t, W) {
  const z = stakeOf(t)[0]; if (!z) return null; const P = z.p >= 10 ? Math.round(z.p) : z.p, d = z.b > 0 && Math.abs(z.a - z.b) >= z.b * .005 ? ` 지난 결산 말의 ${W(z.b)}보다 ${z.a > z.b ? '늘었습니다' : '줄었습니다'}.` : '';
  return {id: 'stake', k: 'stake', sec: 'big', big: 12.3, w: 12.3, g: '가진 지분', who: '재무 책임자', tp: ['stake'], tt: `${z.n} 지분 ${W(z.a)}`, q: `9월 말에 ${z.n} 지분 ${z.h}%를 장부에 ${W(z.a)}으로 적었습니다. 자기자본의 ${P}%입니다.${d} ${z.fv ? '이 값은 무엇을 보고 매겼고, 팔 계획이 있습니까?' : '${z.n}의 이익에서 이번 분기에 이 회사 몫으로 잡은 것은 얼마이고, 지분을 더 사거나 팔 계획이 있습니까?'}`, ev: [[`${z.n} 지분 ${z.h}%`, W(z.a), z.b > 0 ? W(z.b) : '']], docs: [['분기보고서 (2026.09)', z.no]], src: [], n: [z.fv ? '값이 10% 내리면 자기자본은 얼마나 줄어듭니까?' : '이 회사에서 받은 배당은 얼마입니까?']};
}
