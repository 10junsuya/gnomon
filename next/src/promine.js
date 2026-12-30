// 내 숫자의 셈과 받는 표. 화면 없이 시험한다: node tools/test_mine.mjs
const sg = (v, d) => { const a = Math.abs(v).toLocaleString('ko-KR', {minimumFractionDigits: d, maximumFractionDigits: d}); return /^0(\.0)?$/.test(a) ? '0' : `${v < 0 ? '−' : '+'}${a}`; };
const abs = (v, d) => Math.abs(v).toLocaleString('ko-KR', {minimumFractionDigits: d, maximumFractionDigits: d});
/* 영업이익이 1년 전보다 바뀐 금액을 매출, 원가율, 판관비율, 그 밖으로 나눈다. 다 더하면 바뀐 금액과 같다. 까닭을 짐작하지 않고 넣은 숫자만 나눈다 */
export function opWhy(q, y) {
  if (!q || !y || q.op == null || y.op == null || !(q.rev > 0) || !(y.rev > 0)) return null;
  const T = q.op - y.op, d = Math.abs(T) < 100 ? 1 : 0, sale = (q.rev - y.rev) * y.op / y.rev, R = [['매출', sale]]; let left = T - sale;
  for (const [k, n] of [['cogs', '원가율'], ['sga', '판관비율']]) if (q[k] != null && y[k] != null) { const v = -(q[k] / q.rev - y[k] / y.rev) * q.rev; R.push([n, v]); left -= v; }
  if (R.length === 1) return null; if (Math.abs(left) >= Math.max(1, Math.abs(T) * .01)) R.push([R.length === 3 ? '그 밖의 비용' : '나머지 비용', left]);
  /* 적은 줄을 더하면 적은 합계가 되게: 반올림 차이는 가장 큰 줄에 */
  const p = 10 ** d, z = R.map(x => Math.round(x[1] * p) / p), all = Math.round(T * p) / p, i = R.reduce((m, x, j) => (Math.abs(x[1]) > Math.abs(R[m][1]) ? j : m), 0); z[i] = Math.round((z[i] + all - z.reduce((a, b) => a + b, 0)) * p) / p;
  const lose = v => (v < 0 ? '적자' : ''), top = R[i][0];
  return {T, z, r: R.map((x, j) => [x[0], sg(z[j], d)]), all: sg(all, d), say: all === 0 ? '영업이익이 1년 전과 같아요.' : `영업이익이 1년 전 ${abs(y.op, d)}억 원${lose(y.op) && ' ' + lose(y.op)}에서 ${abs(q.op, d)}억 원${lose(q.op) && ' ' + lose(q.op)}로 ${abs(all, d)}억 원 ${q.op < 0 && y.op < 0 ? (all > 0 ? '덜 잃었어요' : '더 잃었어요') : all > 0 ? '늘었어요' : '줄었어요'}.${Math.sign(z[i]) === Math.sign(all) ? ` 가장 크게 움직인 것은 ${top}이에요.` : ''}`.replace('억 원로', '억 원으로')};
}
/* 지난 분기와 내 4분기를 한 표로. 금액은 모두 억 원, 내 숫자는 4분기만 떼어 낸 값. 빈칸은 빈칸으로 둔다 */
export function mineSheet(D, o, rows, MQ) {
  const Q = Object.keys(D).filter(q => /^\d{4}Q[1-4]$/.test(q) && q < MQ).sort(), nm = q => `${q.slice(0, 4)}년 ${q.slice(5)}분기`, K = rows.filter(r => r.length > 1), rate = (r, a) => (r?.[a] != null && r?.rev > 0 ? r[a] / r.rev * 100 : null);
  const cell = v => (v == null ? '' : v), R = K.map(([k, t]) => [`${t}${k === 'op' && o.auto ? ' (내 4분기는 매출 − 원가 − 판관비)' : ''}`, ...Q.map(q => cell(D[q]?.[k])), cell(o[k])]);
  const P = [['op', '영업이익률 (%)'], ['cogs', '원가율 (%)'], ['sga', '판관비율 (%)']].filter(([k]) => K.some(r => r[0] === k)).map(([k, t]) => [t, ...Q.map(q => cell(rate(D[q], k))), cell(rate(o, k))]);
  return [['항목 (금액은 억 원)', ...Q.map(nm), `${nm(MQ)} (내가 넣은 값)`], ...R, ...P];
}
