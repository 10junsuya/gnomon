// 누구의 일인가 (tools/kinev.py → kinev.json). 개요, 공시, 오늘이 같이 쓴다
//   inOf(접수번호) → 그룹 안의 일이면 who, pair, paid, say, own, 아니면 ''    inSay(공시 줄) → 한 문장 또는 ''    cashSwap(접수번호) → 새 주식 없이 현금만 주는 주식교환이면 {p 가져가는 회사, s 넘기는 회사}
import K from './kinev.json' with {type: 'json'};
export const inOf = no => K.in[no] || '';
export const cashSwap = no => { const z = K.cash[no]; return z ? {p: z[0], s: z[1]} : null; };
export function inSay(i) {
  const k = inOf(i.no); if (!k) return '';
  if (i.ty === 'con') return '상대는 이 회사가 재무제표에 묶어 세는 자회사예요.';
  if (k === 'own') return '새 주식을 지금 주주에게만 팔아요. 이 회사가 넣는 몫은 그룹 안에서 옮기는 돈이에요.';
  if (['paid', 'cb'].includes(i.ty)) return '사는 쪽도 같은 그룹이라, 연결 재무제표로는 밖에서 들어오는 돈이 없어요.';
  return '사고파는 쪽이 모두 같은 그룹이라, 연결 재무제표로는 밖에서 들어오거나 밖으로 나가는 돈이 없어요.';
}
