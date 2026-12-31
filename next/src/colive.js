// 회사 파일(public/co/<기호>.js) 읽기와 분기 숫자. 회사 페이지, 비교, 관심 회사가 같은 숫자를 쓰게 한곳에서 꺼낸다
import {prevYear, money} from './metrics';
export const load = t => new Promise((ok, no) => {
  if (window.NOMON?.[t]) return ok(window.NOMON[t]);
  const s = document.createElement('script'); s.src = `co/${encodeURIComponent(t)}.js`;
  s.onload = () => (window.NOMON?.[t] ? ok(window.NOMON[t]) : no()); s.onerror = no; document.head.append(s);
});
const back = q => (q.endsWith('Q1') ? `${+q.slice(0, 4) - 1}Q4` : `${q.slice(0, 5)}${+q[5] - 1}`);
const at = (c, q) => c?.q?.q?.find(r => r[0] === q);
export const quarters = c => (c?.q?.q || []).filter(r => r[1] != null).map(r => r[0]);
/* 두 회사에 다 있는 가장 최근 분기 */
export const lastBoth = (a, b) => { const B = new Set(quarters(b)); return quarters(a).filter(q => B.has(q)).at(-1); };
/* 한 분기의 값: 매출, 영업이익, 순이익, 1년 매출, 영업이익률(%), 매출 성장(%) */
export function vals(c, q) {
  const r = at(c, q); if (!r) return {};
  const four = [q, back(q), back(back(q)), back(back(back(q)))].map(x => at(c, x)?.[1]), y = at(c, prevYear(q))?.[1];
  return {rev: r[1], op: r[2], ni: r[3], yr: four.some(x => x == null) ? null : four.reduce((s, x) => s + x, 0), opm: r[1] > 0 && r[2] != null ? r[2] / r[1] * 100 : null, g: y > 0 && r[1] != null ? (r[1] / y - 1) * 100 : null};
}
const f1 = v => Math.abs(v).toLocaleString('ko-KR', {minimumFractionDigits: 1, maximumFractionDigits: 1});
export const say = (k, v, cur) => (v == null || !isFinite(v) ? '—' : k === 'opm' ? `${v < 0 ? '−' : ''}${f1(v)}%` : k === 'g' ? `${v < 0 ? '−' : '+'}${f1(v)}%` : money(v, cur).replace(/ /g, '\u00a0'));
