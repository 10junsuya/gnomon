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
/* 이익을 크게 흔든 한 번짜리 일 (P.big, tools/bigitem.py). had 는 이미 적은 줄. 석 달 몫을 알면 석 달로, 모르면 1~9월(9월 결산은 한 해)이라고 밝힌다 */
const pt = s => { const c = s.at(-1).charCodeAt(0) - 0xac00; return s + (c >= 0 && c % 28 ? '을' : '를'); }, ig = s => { const c = s.at(-1).charCodeAt(0) - 0xac00; return s + (c >= 0 && c % 28 ? '이' : '가'); };
/* 1~9월 값만 아는 일(o)의 석 달 몫이 주석 표(I, 장부의 niw.i)에 있나: 이름이 이어지고, 그 줄의 원문에 같은 1~9월 값이 있을 때만. [이번 석 달, 1년 전 석 달] (억 원) */
const core = n => n.replace(/\([^)]*\)|및|투자|주식|차손|손실|이익|[\s/,]/g, '');
export function quarterOf(o, I) {
  const hit = (I || []).filter(z => { const a = core(z[0]), b = core(o.n); return a.length > 3 && b.length > 3 && (a.includes(b) || b.includes(a)); }).find(z => { const v = (String(z[4] || '').split('|').slice(1).map(x => +x.replace(/[^\d.]/g, ''))).filter(x => x > 0), q = Math.abs(z[1]); if (q < .05 && v.length < 1) return false; const u = q >= .05 ? v.map(x => q / x).find(k => [1, .01, 1e-5, 1e-8].some(m => Math.abs(k / m - 1) < .02)) : 0, m = u ? [1, .01, 1e-5, 1e-8].find(m => Math.abs(u / m - 1) < .02) : 0; return m ? v.some(x => Math.abs(x * m - o.c) <= Math.max(.6, o.c * .01)) : false; });
  return hit ? [Math.abs(hit[1]), Math.abs(hit[2])] : null;
}
/* 손익계산서나 주석에서 따로 읽은 석 달 값(below.js 의 o). 같은 이름일 때만 (KCC건설 투자부동산손상차손 242억) */
const belowOf = (t, o) => { const z = (globalThis.BELOW || globalThis.window?.BELOW)?.co?.[t]?.o?.find(r => r[0].replace(/\s/g, '') === o.n.replace(/\s/g, '') && r[1] != null && Math.abs(r[1]) <= Math.abs(o.c) * 1.02); return z ? [Math.abs(z[1]), Math.abs(z[2] || 0)] : null; };
export function bigSay(P, t, had = [], I = null) {
  const T = had.map(x => x.l || x.s).join(' '), m = P?.fy?.[t]?.m, yr = m ? `2025년 ${m % 12 + 1}월부터 2026년 ${m}월까지 한 해` : '한 해';
  return (P?.big?.[t] || []).map(o => { const z = o.q == null && !o.y ? quarterOf(o, I) || belowOf(t, o) : null; return z ? {...o, q: z[0], q0: z[1]} : o; }).filter(o => !T.includes(o.n.slice(0, 6)) && !(I && had.some(x => x.I && quarterOf(o, x.I) && x.I.some(z => T.includes(z[0]) && quarterOf(o, [z]))))).slice(0, 2).map(o => {
    const q = o.q, per = o.y ? yr : '1~9월', side = o.d > 0 ? '이익' : '손실', old = o.c0 > 0 ? ` 1년 전 같은 기간은 ${w(o.c0)}이었어요.` : '';
    if (o.n === '과징금') return {o, s: `올해 과징금 ${pt(w(o.c)).replace(/원[을를]$/, '원을')} 부과받았어요${o.ex ? '. 1~9월 비용에 들어 있어요' : ''}.${o.k ? ` ${o.k[0]}번에 나눠 ${o.k[1] ? `${o.k[1].slice(0, 4)}년 ${+o.k[1].slice(4, 6)}월까지 ` : ''}내요.` : ''}`};
    if (q > 1 && q >= o.c * .5) return {o, s: `3분기 순이익에 ${o.n} ${w(q)}이 ${o.d > 0 ? '들어 있어요' : '비용으로 들어 있어요'}.${o.q0 > 1 ? ` 1년 전은 ${w(o.q0)}이었어요.` : ''}`};
    return {o, s: `${per} 순이익에 ${o.n} ${w(o.c)}이 ${o.d > 0 ? '들어 있어요' : '비용으로 들어 있어요'}.${q != null ? (Math.abs(q) < Math.max(1, o.c * .05) ? ' 3분기에는 거의 없어요.' : '') : o.y ? '' : ' 석 달 몫은 보고서에서 나눠 읽지 못했어요.'}${old}`};
  });
}
/* 한 번뿐인 큰돈이 없으면 없다고(찾지 못했다고) 말한다. 앞의 말에 그런 항목이 하나라도 있으면 말하지 않는다. 은행과 보험은 주석의 꼴이 달라 뺀다 */
const ONCE = /손상|처분|폐기|과징금|소송|배상|보험금|보험차익|염가매수|채무면제|채무조정|재해|퇴직|위약금|매각|중단|한 번|합쳤|떼어|넘겼|환입/;
export const noOnce = (P, t, text) => (P?.big?.[t]?.length || ONCE.test(text) || /은행|증권|보험|금융|카드|캐피탈|투자|리츠|스팩|SPAC/i.test(P?.co?.[t]?.[2] || '') ? '' : '손상, 자산 처분, 과징금처럼 이익을 크게 흔든 한 번뿐인 금액은 3분기보고서에서 찾지 못했어요.');
/* 바로 쓸 돈보다 1년 안에 갚을 빚이 두 배 넘게 많은 곳 (P.owe, tools/shortdebt.py) */
export const oweSay = (P, t) => { const z = P?.owe?.[t]; return z ? `현금과 단기 금융자산은 ${w(z[0])}인데 1년 안에 갚을 ${z[7] || '차입금과 사채'}는 ${z[6] ? '적어도 ' : ''}${w(z[1])}이에요.${z[2] > 0 ? ` ${P.fy?.[t] ? '지난 결산 때는' : '작년 말에는'} ${w(z[2])}이었어요.` : ''}` : ''; };
/* 큰 고객이 없다는 말. 원문이 '10%를 넘는 고객은 다음과 같습니다' 뒤에 1년 전 칸에만 이름이 있는 표(라온시큐어)면 거꾸로 읽히므로 무엇이 비었는지 말한다. '없으며, 1년 전 고객은 다음과 같습니다'는 없다는 데까지만 옮긴다 */
export function noneSay(q) {
  const s = String(q || ''); if (/특수 ?관계자(?:와의 거래)?(?:를|을)? ?(?:외|제외|이외)/.test(s.split('|')[0])) return {h: '특수관계자를 빼면 매출의 10%를 넘는 고객이 없다고 적었어요. 같은 그룹 회사처럼 이어진 곳에 판 몫은 이 말에 들어 있지 않아요.', q: s}; if (/조합 ?이외/.test(s)) return {h: '이 회사가 굴리는 투자조합을 빼면 10%를 넘는 고객이 없다고 적었어요. 조합에서 받는 돈은 이 말에 들어 있지 않아요.', q: s}; if (/다른 ?(?:단일 ?)?(?:외부 ?)?(?:고객|거래처)|(?:를|을) 제외하고|이외에/.test(s.split('|')[0]) && !/중단/.test(s)) return {h: '앞에 말한 곳 말고는 10%를 넘는 고객이 없다고 적었어요. 그 앞에 적은 곳이 어디인지는 읽지 못했으니 원문에서 확인하세요.', q: s}; const m = /(?:다음과|아래와) ?같[^|]*?(?:다\.?|\))\s*(?:\(단위[^)]*\)\.?\s*)?\.?\s*([^|.]{1,40}?)\s*\|/.exec(s) || !/없/.test(s) && /비중\s+([^|.]{1,20}?)\s*\|/.exec(s);
  if (m && !/없/.test(s.split('|')[0])) return {h: `10%를 넘는 고객의 표에서 올해 칸은 비어 있고, 1년 전 칸에만 ${/수$|개수|매출$/.test(m[1].trim()) ? '값이' : `‘${m[1].replace(/\(\*?\d*\)/g, '').trim()}’의 금액이`} 있어요. 올해는 10%를 넘는 고객이 없다는 뜻이에요.`, q: s};
  const c = /^(.*?없)(?:으며|고|었으며)[, ].*(?:다음과|아래와) ?같/.exec(s); return {h: '매출의 10%를 넘는 고객이 없다고 적었어요.', q: c ? `${c[1]}으며, …` : s};
}
