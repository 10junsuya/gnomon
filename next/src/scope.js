// 회사의 묶음(연결 범위)이나 기준이 바뀌어 그대로 견줄 수 없는 곳. 재무, 내 숫자, 대본이 같은 답을 쓴다. 자료: P.spl(합치고 나눈 일), P.was, P.re(다시 적은 값), newco.json(사고판 자회사)
//   shifted(P, t) → 최근 1년의 잔액(매출채권, 재고, 현금)을 1년 전과 빼서 '묶인 돈'이나 까닭으로 말하면 안 되는 까닭 문장 또는 ''. 합치면서 들어온 재고는 새로 묶인 돈이 아니다 (HD건설기계 재고 1조 3,698억)
//   old4(P, t) → 2025년 4분기 칸이 옛 묶음이라 2026년 4분기와 견주면 안 되면 {k: [칸], s}, 아니면 null (디에이피, HD건설기계)
// 시험: node tools/test_scope.mjs
import STOP from './stopped.json' with {type: 'json'};   // 그만두기로 한 사업의 손익이 1억 원 넘는 회사 (tools/probelow.py)
import {cutNow, splitNote, splitSay} from './prosplit.js';
import {wasOf, reOf} from './prowas.js';
import {bigBuys, lastYear, outs} from './newco.js';
const IS = ['rev', 'cogs', 'gp', 'sga', 'op', 'ni'], bat = s => { const c = String(s).replace(/\([^)]*\)$|[^가-힣A-Za-z0-9]+$/g, '').trim().at(-1)?.charCodeAt(0); return c >= 0xac00 && c <= 0xd7a3 ? (c - 0xac00) % 28 : 0; }, iga = s => s + (bat(s) ? '이' : '가');
export function shifted(P, t) {
  const e = cutNow(P, t); if (e && e.k !== 'born') return `${splitSay(e)} 그 회사나 사업의 재고와 받을 돈이 한꺼번에 들고 나서, 잔액이 바뀐 만큼을 묶이거나 풀린 돈이라고 할 수 없어요.`;
  const o = P.co[t], r = q => o?.[7]?.[P.Q.indexOf(q) - o[6]], A = P.cols.indexOf('assets'), as = r('2026Q3')?.[A], L = [...bigBuys(t).filter(z => z.st === 'in'), ...lastYear(t)].filter(z => as > 0 && Math.max(z.as || 0, z.a || 0, (z.rv || 0) * 1.3) >= as * .05 || !(as > 0)), S = outs(t).filter(z => z[1] === 'sell'), w = wasOf(P, t), B = STOP.includes(t);
  if (L.length) return `최근 1년 사이 ${iga(L.length > 1 ? `${L[0].name} 등 ${L.length}곳` : L[0].name)} 새로 합쳐져, 그 회사의 재고와 받을 돈이 섞여 있어요.`;
  if (S.length && (w?.say || B)) return `올해 ${iga(S[0][0].slice(0, 30))} 묶음에서 빠져, 그 회사의 재고와 받을 돈도 같이 빠졌어요.`;
  return '';
}
export function old4(P, t) {
  const e = cutNow(P, t); if (e && e.k !== 'born') return {k: IS, s: `${splitNote(P, t).split(/(?<=요\.) /)[0]} 2025년 4분기 숫자는 그 앞의 것이라 1년 전 칸은 견주지 않았어요.`};
  const w = wasOf(P, t); if (!w?.say || !(w.cut >= '2025Q4')) return null; const ok = reOf(P, t)?.q4 || [], k = IS.filter(x => !ok.includes(x)); if (!k.length) return null;
  const S = outs(t).filter(z => z[1] === 'sell'); return {k, s: `${S.length ? `올해 ${iga(S[0][0].slice(0, 30))} 묶음에서 빠졌어요. ` : ''}회사가 올해 보고서에서 1년 전 숫자를 새 기준으로 다시 적었는데, 2025년 4분기의 새 숫자는 아직 없어요. 그래서 옛 숫자와 견주지 않았어요.`};
}
