// 12월 결산이 아닌 회사의 달 이름. 6월 결산이면 이번 석 달은 7~9월, 11월과 8월 결산이면 6~8월, 1월과 4월 결산이면 5~7월이다. 질문과 대본이 마지막에 한 번 거친다. 시험: tools/test_say.mjs, test_inside.mjs
/* 이번 석 달이 끝나는 달 */
export const endMonth = (P, t) => { const c = P.co[t]?.[4]; return !c || c === '12' ? 9 : {0: 9, 1: 7, 2: 8}[+c % 3]; };
/* 분기 LQ 의 석 달: [첫 달, 끝 달] */
export const spanOf = (P, t, LQ) => { const e = +LQ.slice(5) * 3 - (9 - endMonth(P, t)); return [e - 2, e]; };
export function fyFix(P, t, s) {
  const c = P.co[t]?.[4]; if (!c || c === '12' || !s) return s; const e = endMonth(P, t);
  return s.replace(/올해 1월부터 9월까지|올해 1~9월/g, `이번 회계연도 들어 ${e}월까지`).replace(/1월부터 9월까지|1~9월/g, `회계연도 첫 달부터 ${e}월까지`).replace(/9월 말/g, `${e}월 말`).replace(/지난해 말/g, '지난 결산 말').replace(/가동률이 지난해 (?=[\d.]+%)/g, '가동률이 지난 회계연도 ').replace(/언제 지난해 수준/g, '언제 그 수준');
}
