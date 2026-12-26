/* 고친 계약의 금액. 화면(개요, 공시, 질문)마다 같은 말을 하도록 한 곳에서 셈한다. i 는 public/evx 의 한 줄. 질문의 증거는 tools/askev/frames.py 의 amt_move 가 같은 규칙을 쓴다. 시험: node tools/test_fixamt.mjs
 → {v 지금 금액, d 바뀐 날, no 그 공시, p 바로 앞 금액, pd 그 금액이 적힌 때, f 맨 처음 금액, fd 처음 낸 날, n 바뀐 횟수, why 까닭} (원). 처음 낸 공시를 못 받았으면 f 는 없다 */
const amtIn = s => { const m = /\d{1,3}(?:,\d{3}){2,}|\d{7,}/.exec(String(s || '')); return m ? +m[0].replace(/,/g, '') : null; }, KEY = /계약금액|확정계약금$|투자금액|취득금액|양수금액|처분금액|양도금액/;
export function fixAmt(i) {
  const C = (i.fix || []).map(([d, no, rs = [], why = '']) => { const r = rs.map(x => [x[0], amtIn(x[1]), amtIn(x[2])]).find(([k, a, b]) => KEY.test(k.replace(/\s/g, '')) && a && b && a !== b); return r && {d, no, a: r[1], b: r[2], why}; }).filter(Boolean).sort((x, y) => (x.d + x.no > y.d + y.no ? 1 : -1)); if (!C.length) return null;
  const L = C.at(-1), B = C.at(-2), pure = !i.old, o = {v: L.b, d: L.d, no: L.no, p: L.a, pd: B && Math.abs(B.b / L.a - 1) < .001 ? B.d : pure && !B ? i.d : '', n: C.length, why: L.why}; if (pure) { o.f = C[0].a; o.fd = i.d; } return o;
}
