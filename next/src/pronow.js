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
/* 이름만 읽어도 무엇을 파는지 아는 표인가: 파는 곳(도매, 약국, 온라인)으로 나눈 표(ch 1)는 아니다. 뜻 없는 이름의 비중이 60%가 안 될 때. 첫 문장에는 이때만 쓴다 */
export const clearNow = z => !!z && !z.ch && z.r.reduce((s, x) => s + (DULL.test(x[1]) && !x[0] || CUT.test(x[1]) ? Math.abs(x[4]) : 0), 0) < 60;
/* 지난 한 해 표(sold)의 비중과 잇기: 이름이 같은 줄만. {이름열쇠: 지난해 비중}. 올해 새로 생긴 줄은 proafter.js 의 newLine */
export const keyNow = x => sp(x[0].split(', ').at(-1)) + '|' + sp(x[1]);
export function lastOf(z, sold) {
  if (z && sold && !!z.gr !== !!sold.gr) return z.r.map(() => null);   // 한쪽만 회사끼리 사고판 것을 빼기 전 합계로 나눈 비중이면 바탕이 달라 견주지 않는다
  /* ① 묶음, 이름, 갈래가 모두 같은 줄이 양쪽에 하나씩이면 그 줄 ② 이름이 같은 줄이 여럿(제품, 상품)이면 갈래까지 같은 하나 ③ 이름만으로 하나뿐인 줄. 어느 줄인지 모르면 비운다 (대원미디어 방송 두 줄이 모두 7.9%였음) */
  const fl = x => [sp(x[0]), sp(x[1]), sp(x[2])].join('|'), k3 = x => keyNow(x) + '|' + sp(x[2]), eff = x => sp(DULL.test(x[1]) && x[0] ? x[0].split(', ').at(-1) : x[1]), grp = x => sp(x[0].split(', ').at(-1)), S = sold?.r || [], Z = z?.r || [], by = (L, f) => L.reduce((m, x) => ((m[f(x)] ??= []).push(x), m), {}), A = [fl, k3, keyNow, eff].map(f => [f, by(S, f), by(Z, f)]);
  const R = Z.map(x => { for (const [f, s, n] of A) { const L = s[f(x)]; if (f === eff && L?.length === 1 && n[f(x)].length === 1 && DULL.test(L[0][1]) && DULL.test(x[1]) && grp(L[0]) !== grp(x)) return null; if (L?.length === 1 && n[f(x)].length === 1) return L[0][4]; if (f !== fl && L && n[f(x)].length === 1) return f === eff ? null : L.reduce((v, q) => v + q[4], 0); } return null; });
  /* 줄을 나누는 법이 두 표에서 다르면 이름이 같아도 같은 줄이 아니다: 올해 10% 넘는 줄이 지난해 표에 없고(지난해에는 다른 줄에 합쳐져 있었고), 이름이 같은 줄의 비중이 15%p 넘게 뛰었으면 비운다 (디에이피 PCB 95.2% → 52.9%: 지난해 표에는 자동차용이 PCB 안에 있었다) */
  const lost = Z.some((x, i) => R[i] == null && x[4] >= 10 && !CUT.test(x[1])); return lost ? R.map((v, i) => (v != null && Math.abs(v - Z[i][4]) >= 15 ? null : v)) : R;
}
/* 올해 표에 나란히 적힌 지난 한 해 칸의 비중. 올해 표에 없는 줄(성과보수 25.7%)을 뺀 채 100으로 다시 나누면 남은 줄이 부푼다. 같은 해 사업보고서 표와 금액이 같은 줄이 있고 그 합계가 더 크면 그 합계로 나눈다 (HB인베스트먼트 관리보수 67.9%가 아니라 50.5%)
   {L: [줄마다 지난해 비중], gone: [[이름, 비중] 지난해에는 있었는데 올해 표에 없는 줄]} */
export function lastCol(f, Z) {
  const c = Z?.l?.find(x => x[0] === f.y); if (!c) return {L: lastOf(Z, f.sold), gone: []}; const [, a, t] = c, S = f.sold, pos = a.reduce((s, v) => s + Math.max(0, v), 0), eq = (u, v) => u > 0 && v > 0 && Math.abs(u / v - 1) < .003, ok = !Z.gr && !Z.up && S?.t > 0 && !S.gr && S.k > .98 && S.k < 1.02 && a.some(v => v >= t * .05 && S.r.some(r => eq(r[3], v))), T0 = !Z.gr && Z.lt?.[f.y], base = T0 > 0 ? T0 : ok && pos < S.t * .985 ? S.t : Z.gr ? pos : t;   // 이 표가 스스로 적은 지난해 합계(tools/lasttot.py)가 먼저다. 지난해 보고서의 합계에는 그 뒤 떼어 낸 사업이 들어 있다 (솔루스첨단소재)
  const out = (base === S?.t || T0 > 0 && Math.abs(T0 / (S?.t || 1) - 1) < .01) && ok ? S.r.filter(r => r[4] >= 5 && !a.some(v => eq(v, r[3]))) : [], fit = out.length && Math.abs(pos + S.r.filter(r => !a.some(v => eq(v, r[3]))).reduce((s, r) => s + r[3], 0) - S.t) < S.t * .01;
  if (!(T0 > 0) && ok && base === S?.t && pos < base * (fit ? .6 : .9)) return {L: a.map(() => null), gone: []};   // 이 표의 합계도 못 읽고 빠진 줄도 모르면 비운다 (동아제약: 별도 표를 연결 매출로 나눔)
  return {L: a.map(v => (base > 0 ? v / base * 100 : null)), gone: fit ? out.map(r => [r[1], r[4]]) : []};
}
