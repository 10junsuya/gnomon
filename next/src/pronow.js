/* 올해 1~9월 제품별 매출(3분기보고서 '2. 주요 제품'과 '4. 매출')을 어느 화면이든 같은 꼴로. 자료는 fact/<종목>.js 의 now (tools/prosaleq.py)
   now = {no 접수번호, sep 1이면 자회사를 뺀 별도 매출과 맞는 표, k, t 합계(억), t1 1년 전 합계 또는 null, r: [[묶음, 이름, 갈래, 금액(억), 비중(%), 1년 전 금액 또는 null, 원문 줄]]} */
const sp = s => String(s || '').replace(/\s/g, '').toLowerCase();
/* 이름만으로는 무엇인지 모르는 줄, 회사끼리 사고판 것을 빼는 줄 */
export const DULL = /^(?:제\s?품|상\s?품|용\s?역|기\s?타|매\s?출|서비스|반제품|임대|수출|내수|국내|해외)(?:\s?(?:매\s?출|수입|수익|판매))?(?:[/, ]*(?:및|등|외)?[/, ]*(?:제\s?품|상\s?품|용\s?역|기\s?타)(?:\s?매출)?)*(?:\s?[등외])?$/;
export const CUT = /조정|제거|상계|내부\s?(?:거래|매출)|매출\s?할인|환불|반품/;
/* 줄의 이름: 뜻 없는 이름이면 묶음을 앞에 붙인다 */
export const nameNow = x => /^(?:사업|영업) ?수익(?: ?등)?$/.test(x[1]) && x[0] ? x[0].split(', ').at(-1) : (DULL.test(x[1]) && x[0] ? `${x[0].split(', ')[0]} ${x[1]}` : x[1]);
/* 큰 것부터 {n 이름, a 금액, p 비중, a1 1년 전 금액 또는 null}. 제품과 상품으로 나뉜 같은 이름은 더한다. 빼는 줄은 넣지 않는다 */
export function topNow(z) {
  const m = new Map(); (z?.r || []).filter(x => x[3] > 0 && !CUT.test(x[1])).forEach(x => { const n = nameNow(x), k = sp(n), o = m.get(k); if (o) { o.a += x[3]; o.p += x[4]; o.a1 = o.a1 == null || x[5] == null ? null : o.a1 + x[5]; } else m.set(k, {n, a: x[3], p: x[4], a1: x[5]}); });
  return [...m.values()].sort((a, b) => b.a - a.a);
}
/* 이름만 읽어도 무엇을 파는지 아는 표인가: 뜻 없는 이름의 비중이 60%가 안 될 때. 첫 문장에는 이때만 쓴다 */
export const clearNow = z => !!z && z.r.reduce((s, x) => s + (DULL.test(x[1]) && !x[0] || CUT.test(x[1]) ? Math.abs(x[4]) : 0), 0) < 60;
/* 지난 한 해 표(sold)의 비중과 잇기: 이름이 같은 줄만. {이름열쇠: 지난해 비중}. 올해 새로 생긴 줄은 proafter.js 의 newLine */
export const keyNow = x => sp(x[0].split(', ').at(-1)) + '|' + sp(x[1]);
export function lastOf(z, sold) {
  const o = {}, a = {}, w = {}, N = {}, k3 = x => keyNow(x) + '|' + sp(x[2]);
  (z?.r || []).forEach(x => { N[keyNow(x)] = (N[keyNow(x)] || 0) + 1; }); (sold?.r || []).forEach(x => { o[keyNow(x)] = (o[keyNow(x)] || 0) + x[4]; w[k3(x)] = (w[k3(x)] || 0) + x[4]; a[sp(x[1])] = a[sp(x[1])] == null ? x[4] : NaN; });
  return (z?.r || []).map(x => { const v = N[keyNow(x)] > 1 ? w[k3(x)] : o[keyNow(x)] ?? a[sp(x[1])]; return v == null || Number.isNaN(v) ? null : v; });   // 이름이 같은 줄이 둘(제품, 상품)이면 갈래까지 같은 줄의 비중만 (형지I&C)
}
