// 회사가 지난 값을 다시 적었을 때 무엇과 견줄지. 흐름(옛 칸)은 그대로 두고, 앞 때와 견줄 때만 다시 적은 값을 쓴다. 다시 적은 값을 모르면 비운다.
// P.was[종목코드] = {q, v, no, say, cut, y} 이번 분기보고서에 다시 적은 1년 전 석 달 (tools/prior.py)
// P.re[종목코드] = {a: {해: {칸: 앞 해 값}}, y: {해: {칸: 1년 값}}, b: {해: [1년 전과 견줄 수 없는 칸]}, h: [올해 상반기를 다시 적은 칸], l: [최근 1년을 비울 칸], q4: [지난해 4분기를 확인한 칸], t3: [지난해 3분기를 확인한 칸], e: {분기: {칸: 바꾸기 전 잔액}}} (tools/prioryear.py)
export const y0 = q => `${+q.slice(0, 4) - 1}${q.slice(4)}`;
const next = q => `${+q.slice(0, 4) + 1}${q.slice(4)}`, IS = ['rev', 'cogs', 'gp', 'sga', 'op', 'ni'], H = '2026Q3', yr = q => q.slice(0, 4);
/* prior.py 가 놓친 곳. 케이바이오랩스는 인콘이 3분기부터 연결에서 빠져 별도로 적으면서 1년 전도 별도로 다시 적었다(매출 93.9억, 옛 연결 176억) */
const MORE = {'038530': {q: '2025Q3', v: [93.9, 83, 10.9, 10.2, .6, -1.4, null, null, null, null, null, null, null, null, null, null, null], no: '20261113001239', say: 1, cut: '2026Q2'}};
export const wasOf = (P, c) => { if (P.was && !P.was[c] && MORE[c]) P.was[c] = MORE[c]; return P.was?.[c] || null; };
export const reOf = (P, c) => P.re?.[c] || null;
/* 새 기준과 옛 기준이 섞이는 분기: cut 다음 분기부터 새 기준이다 */
export const cutOf = (P, c) => { const w = wasOf(P, c); return w?.say ? w.cut : null; };
/* 분기 q 와 견줄 1년 전 값. 다시 적은 석 달 값이 있으면 그것, 앞 해를 다시 적었는데 석 달 값을 모르면 null(비움) */
export function agoRaw(P, c, q) {
  const w = wasOf(P, c), b = reOf(P, c)?.b?.[yr(q)], o = {}; b?.forEach(k => { if (q !== H || !P.re[c].t3?.includes(k)) o[k] = null; });
  if (w && next(w.q) === q) P.cols.forEach((k, i) => { if (w.v[i] != null) o[k] = w.v[i]; else if (w.say && IS.includes(k) && b) o[k] = null; });
  return Object.keys(o).length ? o : null;
}
/* 옛 줄 y 에 다시 적은 손익을 얹는다. 매출이나 원가가 5% 넘게 바뀌었거나 모르면 옛 재고, 외상과 짝이 안 맞으므로 그 비율은 비운다 */
export function mix(y, a) { if (!a) return y; const o = {...y, ...a}, far = k => a[k] === null || a[k] != null && y?.[k] && Math.abs(a[k] / y[k] - 1) > .05; if (far('rev') || far('cogs')) { o.inv = o.ar = null; } return o; }
/* 새 기준 분기인데 견줄 1년 전 값은 옛 기준뿐인 때: 증감을 비운다 */
/* 별도에서 연결로 바뀐 뒤 첫 네 분기(P.bas): 1년 전은 별도라 견주지 않는다 (유니켐 25.3Q 연결 337억과 24.3Q 별도 161억). 이번 분기는 이번 보고서가 1년 전 칸을 스스로 적었고 그 값이 우리 값과 같은 것을 tools/test_prior.mjs 가 확인하므로 견준다 */
export const noAgo = (P, c, q) => { const w = wasOf(P, c), b = P.bas?.[c]; return !!b && q !== H && b > P.Q[P.co[c]?.[6] || 0] && q >= b && y0(q) < b || !!w?.say && q > w.cut && q !== next(w.q) && y0(q) <= w.cut; };
/* 바로 앞 분기: 올해 상반기를 다시 적었으면 2분기는 옛 기준이라 3분기와 견주지 않는다 */
export function prevOf(P, c, D, q, p) { const r = D?.[p], h = q === H && p === '2026Q2' && reOf(P, c)?.h; if (!h || !r) return r; const o = {...r}; h.forEach(k => { o[k] = null; }); if (h.includes('rev') || h.includes('op')) ['opm', 'nir', 'gpm', 'sgam', 'cfom', 'revg'].forEach(k => { o[k] = null; }); if (h.includes('ni')) o.nir = o.roe = null; if (h.includes('rev')) o.ard = o.invd = null; return o; }
/* 1~9월 누적. 회사가 앞 분기나 지난해를 다시 적었으면 분기 셋을 더하지 않고 이번 보고서에 적힌 누적을 쓴다(P.n9, tools/prioryear.py 의 nine). y 는 2026 또는 2025 */
export function nine(P, c, D, k, y) { const z = +y === 2026 || +y === 2025 ? P.n9?.[c]?.[k] : null; if (z) return z[+y === 2026 ? 0 : 1]; let s = 0; for (const q of ['Q1', 'Q2', 'Q3']) { const v = D?.[`${y}${q}`]?.[k]; if (v == null) return null; s += v; } return s; }
/* 네 분기 합. 1년 값을 보고서에서 따로 알면 그것을, 한 해 안에 두 기준이 섞이면 비운다 */
export function year4(P, c, q, k, sum) {
  if (!IS.includes(k)) return sum ?? (q === H ? P.fy?.[c]?.cf?.[k] ?? null : null); /* 9월 결산: 분기 하나가 비어도 사업보고서의 한 해 현금흐름이 곧 최근 1년 (tools/fiscal.py) */ const w = wasOf(P, c), r = reOf(P, c), Y = yr(q), p = `${+Y - 1}`;
  if (q.endsWith('Q4')) return r?.y?.[Y]?.[k] ?? (w?.y && q === `${yr(w.q)}Q4` ? w.y[P.cols.indexOf(k)] ?? null : sum);
  if (q === H && r?.m?.[k] != null) return r.m[k];   // 두 기준이 섞이지 않은 것을 확인한 곳 (prioryear.py 의 sure4)
  if (q === H && (r?.h?.includes(k) || r?.l?.includes(k))) return null; if (q > H && Y === yr(H) && r?.h?.includes(k)) return null;
  if (w?.y && +Y === +yr(w.q) + 1 && (q.endsWith('Q1') || q.endsWith('Q2'))) return null;
  if (r?.y?.[p]?.[k] != null && !(q.endsWith('Q3') && (w?.y || r.q4?.includes(k)))) return null;
  return sum;
}
/* 네 분기 합 줄 z 의 앞 해 줄 y 를 견줄 수 있게 고친다. 한 해끼리는 보고서에 다시 적은 앞 해 값을 쓰고, 분기가 섞인 1년은 다시 적은 칸을 비운다. 다시 적은 것이 없으면 y 그대로 */
export function ago4(P, c, q, y) {
  const w = wasOf(P, c), r = reOf(P, c), Y = yr(q), a = r?.a?.[Y], b = r?.b?.[Y], old = mixed4(P, c, q); if (!a && !b && !old) return y;
  if (q.endsWith('Q4')) { const o = {...y}; if (old) IS.forEach(k => { o[k] = null; }); Object.assign(o, a || {}); if (a?.rev != null && y?.rev && Math.abs(a.rev / y.rev - 1) > .05) o.inv = o.ar = null; if (a && !old) b?.forEach(k => { if (a[k] == null && r.y?.[`${+Y - 1}`]?.[k] == null) o[k] = null; }); return o; }
  if (old) return undefined; const p = r?.b?.[`${+Y - 1}`], o = {...y}; if (!b) return y; b.forEach(k => { o[k] = null; }); if (b.includes('rev')) o.inv = o.ar = null; return p || b ? o : y;
}
/* 네 분기 합끼리의 증감: 이번 분기보고서에서 다시 적은 회사는 앞 한 해가 옛 기준이라 견주지 않는다 */
export const mixed4 = (P, c, q) => { const w = wasOf(P, c); return !!w?.say && q > w.q; };
/* 분기 표 D 에서 1년 전 줄 */
export const agoOf = (D, q) => { const r = D?.[q]; return r && 'ago' in r ? r.ago || undefined : D?.[y0(q)]; };
/* 1년 전 칸을 다시 적은 값으로 바꾼 표. 질문, 대본, 회사 찾기처럼 D[1년 전] 을 바로 읽는 곳에 준다 */
export const asAgo = (D, q) => (D?.[q]?.ago ? {...D, [y0(q)]: D[q].ago} : D);
/* 고른 칸에 붙일 한 줄. per: q 분기, 아니면 네 분기 합. ks 는 그 항목을 만든 칸들 */
const NM = {rev: '매출', cogs: '매출원가', gp: '매출총이익', sga: '판관비', op: '영업이익', ni: '순이익'}, eok = v => `${v < 0 ? '−' : ''}${Math.abs(v) >= 1e4 ? `${(Math.abs(v) / 1e4).toFixed(2)}조` : `${Math.round(Math.abs(v)).toLocaleString('ko-KR')}억`} 원`;
export function reSay(P, c, q, ks, per, D) {
  const r = reOf(P, c) || {}, Y = yr(q), out = []; if (!reOf(P, c) && !P.n9?.[c]) return out; const a = r.a?.[Y], k = ks.find(x => a?.[x] != null), old = k && D ? [1, 2, 3, 4].map(i => D[`${+Y - 1}Q${i}`]?.[k]) : [], sum = old.length && old.every(v => v != null) ? old.reduce((s, v) => s + v, 0) : null;
  if (per !== 'q' && q.endsWith('Q4')) { if (k && (sum == null || Math.abs(sum - a[k]) > Math.max(1, Math.abs(sum) * .003))) out.push(`${Y}년 사업보고서에 적힌 ${+Y - 1}년 ${NM[k]} ${eok(a[k])}과 견줬어요.${sum == null ? '' : ` 처음 낸 숫자는 ${eok(sum)}이었어요.`}`); const z = ks.find(x => r.y?.[Y]?.[x] != null); if (z) out.push(`${Y}년 ${NM[z]}은 사업보고서의 1년 숫자예요. 앞 분기들이 처음 낸 기준 그대로라 네 분기를 더한 값과 달라요.`.replace('판관비은', '판관비는').replace('매출원가은', '매출원가는')); }
  else if (per !== 'q' && q === H && ks.some(x => r.m?.[x] != null)) { const z = ks.find(x => r.m?.[x] != null), v = D ? [0, 1, 2, 3].map(i => D[bk(H, i)]?.[z]) : [], s = v.length && v.every(x => x != null) ? v.reduce((p, x) => p + x, 0) : null; if (s == null || Math.abs(s - r.m[z]) > Math.max(1, Math.abs(s) * .003)) out.push(`최근 1년 ${NM[z]} ${eok(r.m[z])}은 지난해 한 해에서 지난해 1~9월을 빼고 올해 1~9월을 더한 값이에요. 회사가 앞 숫자를 다시 적었거나 빈 분기가 있어 네 분기를 그냥 더하지 않았어요.`); }
  else if (per !== 'q' && q === H && ks.some(x => r.h?.includes(x) && r.m?.[x] == null)) out.push('회사가 올해 상반기 숫자를 다시 적어 네 분기를 더하면 두 기준이 섞여요. 그래서 비웠어요.');
  else if (per !== 'q' && q === H && ks.some(x => r.l?.includes(x))) out.push('회사가 지난해 아홉 달 숫자를 다시 적었는데 4분기까지 고쳤는지 알 수 없어요. 그래서 최근 1년 합을 비웠어요.');
  else if (ks.some(x => r.b?.[Y]?.includes(x) && !(per === 'q' && q === H && r.t3?.includes(x)))) out.push(per === 'q' ? '회사가 앞 해 숫자를 다시 적었는데 이 분기에 견줄 석 달 값은 보고서에 없어요. 그래서 1년 전과 견주지 않아요.' : '회사가 앞 해 숫자를 다시 적어 한 해 안에 두 기준이 섞여요. 그래서 앞 한 해와 견주지 않아요.');
  if (per === 'q' && q === H && ks.some(x => r.h?.includes(x))) out.push('회사가 올해 상반기 숫자도 다시 적었어요. 2분기 석 달 값을 몰라 전 분기와는 견주지 않아요.');
  if (per === 'q' && /^2025Q[123]$|^2026Q[12]$/.test(q)) { const i = Y === '2026' ? 0 : 1, z = ks.find(x => P.n9?.[c]?.[x]), v = z && D && ['Q1', 'Q2', 'Q3'].map(x => D[Y + x]?.[z]); if (v && v.every(x => x != null)) { const o = v.reduce((p, x) => p + x, 0), n = P.n9[c][z][i]; if (Math.abs(o - n) > Math.max(1.6, Math.abs(n) * .005)) out.push(`처음 낸 숫자예요. 회사가 3분기 보고서에서 ${i ? '지난해' : '올해'} 1~9월 ${NM[z]}을 ${eok(o)}에서 ${eok(n)}으로 다시 적었어요. 그 뒤와 바로 잇대어 보지 마세요.`.replace('판관비을', '판관비를').replace('매출원가을', '매출원가를')); } }
  const e = ks.find(x => r.e?.[q]?.[x] != null); if (e) out.push(`회사가 다음 보고서에 다시 적은 값이에요. 처음 낸 숫자는 ${eok(r.e[q][e])}이었어요.`);
  return out;
}
/* 자본이 마이너스이거나 0에 아주 가까우면(자산의 1%가 안 되면) 자본으로 나눈 비율은 뜻이 없다. 부채비율, ROE 를 셈하는 곳은 모두 여기를 거친다. '−' 마이너스, '0' 0에 가까움, '' 괜찮음. 시험: tools/test_eq.mjs */
export const thin = r => (!r || r.eq == null ? '' : r.eq <= 0 ? '−' : r.assets > 0 && r.eq < r.assets * .01 ? '0' : '');
export const perEq = (r, v, m = 100) => (v == null || r?.eq == null || thin(r) ? null : v / r.eq * m);
export const EQK = ['debt', 'roe'];
/* 한 번 난 이익이나 손실: 영업과 상관없는 석 달 순이익이 자본의 10%를 넘으면(빚 탕감, 큰 매각과 손상) 4를 곱해 1년 치라고 말하지 않는다. 석 달을 1년으로 늘리는 ROE, ROA 는 모두 여기를 거친다 */
export const burst = r => r?.ni != null && r.op != null && r.eq > 0 && !thin(r) && Math.abs(r.ni - r.op * (r.op > 0 ? .78 : 1)) > .1 * r.eq;
export const yearly = (r, v, a, m = 100) => (a === 4 && burst(r) ? null : v == null ? null : v * a * m);
export const burstSay = r => (burst(r) ? `이번 석 달에 영업과 상관없이 ${r.ni > r.op ? '번' : '잃은'} 돈이 커서, 순이익에 4를 곱해 1년 치로 보지 않아요. 최근 1년은 LTM에서 볼 수 있어요` : '');
/* 결산 달이 12월이 아닌 회사(tools/fiscal.py)와 원이 아닌 돈으로 적는 회사(tools/last3.py). 화면이 까닭을 말하고, 숫자를 못 맞추는 곳은 글을 쓰지 않는다 */
export const fyOf = (P, c) => P.fy?.[c] || null;
export const noNum = (P, c) => (P.cur?.[c] ? '이 회사는 재무제표를 미국 달러로 적어요. 원으로 바꾼 숫자가 보고서에 없어 비웠어요.' : fyOf(P, c)?.off || '');
export const fySay = (P, c) => { const n = noNum(P, c), z = fyOf(P, c); if (n) return n; if (P.own?.includes(c)) return '이번 3분기 보고서에는 자회사를 더한 연결 재무제표가 없어요. 3분기 숫자와 견준 1년 전 숫자는 이번 보고서에 적힌 것이고, 빈 분기는 받은 자료에 없어요. 고객, 매입, 생산은 자회사까지 든 지난해 사업보고서의 숫자예요.'; const bq = P.bas?.[c], bs = bq ? `${bq.slice(0, 4)}년 ${bq[5]}분기부터 자회사를 더한 연결 숫자예요. 그 앞은 연결 재무제표가 없던 때라 회사만의 숫자예요. 바로 잇대어 보지 마세요. 1년 전과는 이번 보고서에 적힌 숫자로 견줘요. ${P.acct?.[c]?.some(x => x[1] === P.cols.indexOf('cfo') && x[0] === P.Q.indexOf('2026Q3')) ? '' : '연결 현금흐름과 '}앞 분기의 연결 원가는 받은 자료에 없어 비웠어요.` : ''; if (!z) return bs; const e = z.m % 3, w = e ? ` 분기가 달력과 ${e === 2 ? '한' : '두'} 달 어긋나, 3분기는 ${e === 2 ? '6~8월' : '5~7월'}이에요.` : ''; return `이 회사는 ${z.m}월에 결산해요. 다른 회사와 견줄 수 있게 분기를 달력에 맞춰 옮겼어요.${w} 한 해 숫자도 달력 기준이라 사업보고서와 달라요.${bs ? ` ${bs}` : ''}`; };
export const eqSay = (r, more) => { const z = thin(r); return !z ? '' : `${z === '−' ? '자본이 마이너스라 셈하지 않아요' : '자본이 0에 아주 가까워 셈하지 않아요'}${more ? ` (자본총계 ${eok(r.eq)})` : ''}`; };
/* 네 분기 합은 어디서 말하든 이것 하나로 셈한다(표, 질문, 대본, 개요, 회사 찾기, 오늘). 표가 비운 값은 글도 말하지 않는다. 시험: tools/test_ltm.mjs */
const bk = (q, n) => { const i = +q.slice(0, 4) * 4 + +q[5] - 1 - n; return `${Math.floor(i / 4)}Q${i % 4 + 1}`; };
export function ltm(P, c, D, q, k) {
  if (k === 'fcf') { const a = ltm(P, c, D, q, 'cfo'), b = ltm(P, c, D, q, 'capex'); return a == null || b == null ? null : a - b; }
  let s = 0; for (let i = 0; i < 4; i++) { const v = D?.[bk(q, i)]?.[k]; if (v == null) return IS.includes(k) ? q === H ? reOf(P, c)?.m?.[k] ?? null : null : year4(P, c, q, k, null); s += v; } return year4(P, c, q, k, s);
}
/* 미리 만들어 둔 글(장부, AI 질문, 비교 까닭)에 비운 최근 1년 값이 적혀 있나 */
const SAY4 = [['rev', /매출(?!채권|원가)|이익률/], ['op', /영업 ?(?:이익|손실)/], ['ni', /순(?:이익|손실)/], ['cogs', /재고일수|원가/]];
export const stale4 = (P, c, s) => /최근 1년|최근 네 분기|최근 4분기/.test(s || '') && SAY4.some(([k, re]) => re.test(s) && year4(P, c, H, k, 1) == null);
