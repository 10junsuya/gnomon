// 숫자의 속이 이름과 다른 곳을 알리는 말. 자료는 public/prokr.js 의 ins (tools/insrev.py), kind (tools/notekind.py), was. 시험: node tools/test_delta.mjs
const w = v => { const n = Math.round(Math.abs(v)), j = Math.floor(n / 1e4), r = n % 1e4; return `${j ? `${j.toLocaleString('ko-KR')}조${r ? ' ' : ''}` : ''}${r || !j ? `${r.toLocaleString('ko-KR')}억` : ''} 원`; };
const gr = (a, b) => { const g = (a / b - 1) * 100; return Math.abs(g) < .5 ? '1년 전과 거의 같아요' : `1년 전 ${w(b)}에서 ${Math.abs(g).toFixed(1)}% ${g > 0 ? '늘었어요' : '줄었어요'}`; };
/* 보험사: 매출 줄이 빈 까닭과 대신 볼 숫자. {now 이번 분기 한 문장, sum 1~9월 한 문장, no 보고서} */
export function insSay(P, t) {
  const o = P?.ins?.[t]; if (!o) return null; const r = o.r, y = o.y;
  return {now: r ? `보험사라 ‘매출’ 대신 ${r[0]}을 봐요. 3분기 ${r[0]}은 ${w(r[1])}으로 ${gr(r[1], r[3])}.` : '', sum: y ? `보고서 요약표의 ${y[0]}은 1~9월 ${w(y[1])}이에요.${y[2] ? ` 1년 전은 ${w(y[2])}이었어요.` : ''} 투자해서 번 돈도 들어간 숫자예요.` : r ? `1~9월 ${r[0]}은 ${w(r[2])}으로 ${gr(r[2], r[4])}.` : '', no: o.no};
}
export const landSay = (P, t) => { const z = P?.kind?.[t]?.inv; return z ? `3분기 말 재고 ${w(z[1])} 가운데 ${w(z[0])}은 팔 물건이 아니라 ${z[2].some(n => /주택|건물|공사|상가/.test(n)) ? '땅과 짓는 건물' : '건물을 지을 땅(용지)'}이에요.` : ''; };
export const equitySay = (P, t) => { const z = P?.kind?.[t]?.rev; return z ? `1~9월 매출의 ${z[1]}%(${w(z[0])})는 물건을 판 돈이 아니라 투자한 회사의 이익 가운데 이 회사 몫(지분법이익)이에요.` : ''; };
/* 표에서 어느 칸까지가 옛 기준인지 */
export const oldSay = (P, t, qs) => { const c = P?.was?.[t]?.cut; if (!c || !P.was[t].say) return ''; const L = qs.filter(q => /^\d{4}Q\d$/.test(q) && q <= c); return L.length && qs.some(q => q > c) ? `표에서 ${+c.slice(0, 4)}년 ${c[5]}분기까지의 매출과 이익 칸은 옛 기준, 그 뒤는 새 기준이라 바로 이어 보면 안 맞아요.` : ''; };
