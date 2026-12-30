// 지난해(2025년)에 산 큰 회사 때문에 1년 전 숫자와 그대로 견줄 수 없는 때. 자료 ma25.json (tools/ma25.py). 올해 산 회사는 newco.js 가 말한다. 질문과 대본이 같이 쓴다
//   boughtAgo(종목, q3) → null 또는 {n 이름, say '습니다' 문장, ask 물음}.  q3 이면 석 달(7~9월)끼리, 아니면 1~9월끼리 견준 것
import M from './ma25.json' with {type: 'json'};
const bat = s => { const c = String(s).replace(/[^가-힣A-Za-z0-9]+$/g, '').at(-1)?.charCodeAt(0); return c >= 0xac00 && c <= 0xd7a3 ? (c - 0xac00) % 28 > 0 : 0; };
export function boughtAgo(t, q3 = 0) {
  const z = (M[t] || []).filter(x => x[1] >= (q3 ? '20250711' : '20250201'))[0]; if (!z) return null; const [n0, d, no] = z, n = n0.replace(/\((?:주|유)\)|㈜|주식회사/g, '').trim();
  return {n, no, say: `지난해 ${+d.slice(4, 6)}월에 ${n}${bat(n) ? '을' : '를'} 사들여서, 1년 전 숫자에는 ${d > '20250930' ? '이 회사가 들어 있지 않습니다' : '산 뒤의 몫만 들어 있습니다'}.`, ask: `이 가운데 ${n}의 몫은 얼마이고, 빼면 얼마나 늘었습니까?`};
}
