// 지난 분기에 받은 질문을 붙여 넣으면, 질문은 그대로 두고 그 안의 숫자와 분기만 이번 것으로 바꾼다. 숫자가 없던 질문에는 앞에 이번 숫자 한 문장을 붙인다.
// 무엇의 숫자인지(매출인지, 어느 부문인지) 분명할 때만 바꾼다. 조금이라도 모르면 바꾸지 않고 "이번 숫자를 찾지 못했어요"라고 적는다. 엉뚱하게 바꾸는 것이 못 바꾸는 것보다 나쁘다.
// 언어 모델 없이 이 브라우저 안에서만 돈다. 적어 넣은 글은 밖으로 나가지 않는다. 시험: tools/test_prev.mjs
import {bat, back, called, who} from './proask';
import {won} from './ProFact';
const CFO = '재무 책임자', CEO = '대표', BIZ = '사업 책임자', NOW = '2026Q3';
const W = v => `${v < 0 ? '−' : ''}${won(Math.abs(v))} 원`, P1 = v => `${v < 0 ? '−' : ''}${Math.abs(v).toFixed(1)}%`, eun = s => s + (bat(s) ? '은' : '는'), ro = s => { const b = bat(s); return s + (b && b !== 8 ? '으로' : '로'); }, ym = d => `${d.slice(0, 4)}년 ${+d.slice(4, 6)}월`;

/* 알아보는 숫자: [이름, 말, 재무 자료의 칸, 단위, 답할 사람]. 좁은 말을 먼저 */
const MET = [
  ['수주잔고', /수주 ?잔[고액]|백로그|남은 일감/, 'back', '억', BIZ], ['가동률', /가동[률율]/, 'rate', '%', BIZ], ['평균 판매가격', /ASP|평균 ?판매 ?가격|평균 ?판가/i, 'asp', '%', BIZ],
  ['매출총이익률', /매출 ?총 ?이익률|GPM/i, 'gpm', '%', CFO], ['영업이익률', /영업 ?이익률|영업 ?마진|OPM|(?<![가-힣])이익률|(?<![가-힣])마진|수익성/i, 'opm', '%', CFO], ['순이익', /(당기 ?)?순(이익|손실|손익)/, 'ni', '억', CFO], ['영업이익', /영업 ?(이익|손실|손익)/, 'op', '억', CFO],
  ['재고 일수', /재고(자산)? ?(회전 ?)?일수/, 'invd', '일', CFO], ['재고자산', /재고(자산)?/, 'inv', '억', CFO], ['매출채권', /매출 ?채권/, 'ar', '억', CFO], ['부채비율', /부채 ?비율/, 'debt', '%', CFO], ['영업현금흐름', /영업 ?(활동)? ?현금 ?흐름/, 'cfo', '억', CFO], ['가진 현금', /현금(?! ?흐름)(성 ?자산)?/, 'cash', '억', CFO],
  ['평균 판매가격', /(판매 ?)?가격|단가|판가/, 'asp', '%', BIZ], ['설비투자', /설비 ?투자|시설 ?투자|CAPEX/i, 'capex', '억', CEO], ['판매비와 관리비', /판관비|판매비와 ?(일반 ?)?관리비/, 'sga', '억', CFO], ['매출원가율', /매출 ?원가율|원가율/, 'cogsr', '%', CFO], ['매출', /매출액?(?! ?(원가|채권|총이익|비중|처))/, 'rev', '억', BIZ]];
/* 우리 자료에 없는 숫자. 이 말이 있으면 다른 숫자를 대신 넣지 않는다 */
const NOT = /ARPU|마케팅비|광고(선전)?비|판촉비|인건비|연구 ?개발비|R&D|환율|환 ?헤지|배당|자사주|자기주식|주주 ?환원|소각|점유율|수율|가입자|과징금|벌금|관세|보조금|AMPC|세율|법인세|이자|임상|허가|성장률|비중|판매량|출하량|물량|재고 ?평가/gi;
const WHOIS = [[/배당|자사주|주주|비용|환율|세금|이자|현금|차입|재고|이익/, CFO], [/전망|계획|목표|투자|인수|증설|경쟁/, CEO]];
/* 이름이 아닌 말 */
const STOP = /^(지난|이번|다음|올해|내년|하반기|상반기|분기|연간|진행|현황|상황|계획|전망|전략|확대|영향|까닭|이유|수준|규모|방향|성장|변화|대응|추가|시장|사업|회사|매출|이익|수요|공급|가격|고객|제품|투자|관련|대한|대해|어떻게|언제|얼마|무엇|어디|있는지|있습니까|됩니까|합니까|입니까|부탁드립니다|말씀해|설명해|궁금합니다|주세요|주십시오|현재|앞으로|그리고|실적|비중|개선|증가|감소|지역|쓰임새|생산|공장|물량|판매|일정|시점|가능성|예상|목표|큰|새|긴|분야|인상|인하|조직|상용화|공시|협업|협력|단계|협의|재개|합작|시기|부분|경우|정도|관점|기준|업체|업계|경쟁사|경쟁|개발|출시|양산|비용|효과|기여|반영|운영|구조|방안|배경|요인|회복|지속|유지|강화|주요|신규|추진|조정|상용|본격|이후|이전|당사|귀사|질문|답변|내용|기간|가장|이어|많이|클|특히|통해|위해|관해|따른|있는|있을|되는|하는|어느|여러|각각|함께|다시|계속|추가로|최근|얼마나|한번|한 번|구체적|구체적으로|간단히|업데이트|코멘트|부탁|드립니다|감사합니다|것[이은을도]?|수[가는도]?|때|점|바뀐|달라진|변경)$/;
const MORE = /^(어떤|어느|무슨|이유|평가손실|손실|손익|일부|전체|정상|안정|둔화|부진|호조|반등|하락|상승|흑자|적자|전환|턴어라운드|지난번|작년|금년|전년|전분기|직전|동기|대비|이상|이하|안팎|연말|연초|월말|말씀|설명|그대로|올해와|내년과|나눠|나누어|대략|현실적|합리적|의미|부담|리스크|우려|걱정|저희|우리|귀사|업황|일회성|한꺼번에|갑자기|크게|조금|훨씬|빠르게|천천히|유지|중장기|장기|단기|분기별|연도별|수주|계약|금액|잔고|총액|완공|가동|투자비|집행|비율|이익률|기저|효과|판가|원가|전부|나머지|이만큼|계속|가능|가능성|평소|정상적|원인|무엇이|쪽|나눠서|나누어서|늘린|줄인|올린|내린|자금|조달|요인|부분|상반기|하반기|연간|규모|추이|흐름|폭|속도|정점|바닥|저점|고점|덕|탓|때문|덕분|관련해|대해서|각각|모두|함께|다만|혹시|만약|실제|실제로|지금|현|금번|향후|차기)$/;
export function split(text) {
  const out = []; String(text || '').slice(0, 20000).split(/\r?\n/).forEach(l => { l.replace(/^\s*(?:Q\s*\d*\s*[.:)]|질문\s*\d*\s*[.:)]?|\(?\d{1,2}[.)]|[-*•·▶■①-⑳])\s*/i, '').split(/(?<=[?？])\s+/).forEach(s => { s = s.replace(/\s+/g, ' ').trim(); if (s.length >= 6 && /[가-힣A-Za-z]{2}/.test(s) && !/^(A|답변?|답)\s*[.:)]/i.test(s)) out.push(s.slice(0, 300)); }); });
  return [...new Set(out)].slice(0, 40);
}

const flat = s => String(s || '').replace(/[\s()·,./㈜\-]|주식회사/g, '').toUpperCase(), JOSA = /(보다는|보다|처럼|만큼|에서는|에서도|에서|으로는|으로|에게|까지는|까지|부터|이나|과의|와의|들의|에는|에도|에|의|을|를|은|는|이|가|과|와|로|도|만)$/;
const LOOSE = /^(기타|사업|부문|제품|상품|공장|회사|국내|해외|수출|내수|매출|기타사업|서비스|제조|판매|합계|이익|원재료|재료|계약|공급|시설투자|신규시설투자)$/;
/* 질문에 남은 이름: 숫자 이름과 흔한 말, 풀이말을 뺀 것. 하나라도 남으면 회사 전체 숫자로 답하지 않는다 */
export function names(s) {
  let z = s.replace(NOT, ' '); MET.forEach(m => { z = z.replace(new RegExp(m[1].source, m[1].flags + (m[1].flags.includes('g') ? '' : 'g')), ' '); });
  z = z.replace(/(?<![A-Za-z\d])\d[\d,.]*\s?(조|억|만|천|백만)?\s?(원|%p?|달러|배|일|개월|명|건|척|대|주)?(?=을|를|이|가|은|는|에|의|으로|로|까지|였|인|씩|쯤|[^가-힣A-Za-z\d]|$)(을|를|이|가|은|는|에|의|으로|로|까지|였)?/g, ' ')
    .replace(/(?<![A-Za-z\d])\d+ ?(분기|년|월|반기|차례|번|조|억) ?(전보다|전 대비|전|말|간|째)?(에는|에도|에|보다|부터|까지|은|는|이|가|의|도)?(?=[\s,.?]|$)/g, ' ');
  return [...new Set((z.match(/[A-Za-z][A-Za-z0-9&+-]*[A-Za-z0-9]|\d+[가-힣]{2,}|[가-힣]{2,}\d*/g) || []).map(w => (/^[가-힣]/.test(w) && w.length > 2 ? w.replace(JOSA, '') : w)).filter(w => w.length >= 2 && !STOP.test(w) && !MORE.test(w) && !/(습니까|읍니까|입니까|합니까|됩니까|나요|까요|세요|니까|는지|은지|한지|을지|될지|할지|건지|는데|은데|인데|었|였|했|됐|겠|있|없|하고|되고|으면|려면|다면|하면|되면|지면|나면|라면|어서|아서|해서|돼서|으며|하며|던|려고|도록|시겠|주실|주시|드립|드리|나뉜|얼마|언제|어떻|어디|무엇|누가|왜|올릴|내릴|늘릴|줄일|늘어|줄어|올라|내려|떨어|커진|커지|작아|길어|짧아|많아|적어|좋아|나빠|깎|넘었|넘는|넘을|높아|낮아|나오|나올|열리|들어|나가|이어|생기|바뀌|바뀐|옮기|옮길|쓰실|쓰는|쓸|건가|것인|수준|하는|되는|있는|나는|높은|낮은|많은|적은|좋은|나쁜)/.test(w)))];
}
/* 이름이 자료의 이름과 같은 것을 가리키나. '비메모리' 안의 '메모리'처럼 다른 말의 뒷부분이면 아니다 */
export function named(w, name) { return String(name || '').split(/[,/·()]| 및 | 등/).map(z => z.trim()).some(z => { const f = flat(z).replace(/(사업부문|사업부|사업|부문)$/, ''), x = flat(w).replace(/(사업부문|사업부|사업|부문|공장)$/, ''); if (f.length < 2 || x.length < 2 || LOOSE.test(f) || LOOSE.test(x)) return false; return f === x || (x.length >= 3 && f.startsWith(x)) || (f.length >= 3 && x.startsWith(f)) || (/^[A-Z]/.test(x) && x.length >= 3 && new RegExp(`(^|[^A-Z])${x.replace(/[^A-Z0-9]/g, '')}($|[^A-Z])`).test(flat(z))); }); }

/* 분기보고서 글에서 그 이름이 나온 문장. 드문 이름 하나이거나 이름 둘이 같이 나올 때만. 새로 적힌 문장을 먼저 고른다 */
export function find(s, X) {
  if (!X?.s?.length) return null; const N = names(s), hit = (w, t) => (/^[A-Za-z]/.test(w) ? new RegExp(`(^|[^A-Za-z])${w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}(?![A-Za-z0-9])`, 'i').test(t) : new RegExp(`(^|[^가-힣])${w}`).test(t)); let best = null;
  const Wd = (s.match(/양산|개발|투자|공급|출시|수주|증설|인증|임상|허가|판매|가격|재고|착공|완공|가동|납품|상용화|수출|인수|매각/g) || []); if (!Wd.length) return null;
  X.s.forEach(x => { if (!Wd.some(w => x[1].includes(w))) return; const h = N.filter(w => hit(w, x[1])); if (!h.length) return; const rare = h.filter(w => (/[A-Za-z]/.test(w) && w.length >= 3 || w.length >= 4) && X.s.filter(z => hit(w, z[1])).length <= 4); if (h.length < 2 && !rare.length) return; const k = h.length * 2 + rare.length + (x[2] ? .8 : 0) - x[1].length / 400; if (!best || k > best[0]) best = [k, x, rare[0] || h[0]]; });
  return best && {t: best[1][1], new: !!best[1][2], hit: best[2], n: X.n};
}

const AMT = '(?:\\d[\\d,]*조 ?)?\\d[\\d,]*(?:\\.\\d+)?억 ?원?|\\d[\\d,]*조 ?원?', PCT = '\\d[\\d,.]*%(?!p)', DAY = '\\d+일';
/* 질문이 이야기하던 분기. 적힌 숫자가 우리 자료의 어느 분기 값과 맞으면 그 분기, 아니면 지난 일로 말한 분기 */
function baseOf(s, D, k, val) { const qn = +NOW.slice(5), m = /([1-4])분기[^.?]{0,24}?(였|었|했|났|됐|나온|올랐|내렸)/.exec(s) || (val != null && /([1-4])분기/.exec(s)); if (m) return (qn - +m[1] + 4) % 4; if (val != null) for (const i of [1, 0, 2, 3, 4]) { const v = D[back(NOW, i)]?.[k]; if (v != null && Math.abs(v - val) <= Math.max(.6, Math.abs(val) * .002)) return i % 4; } return null; }
const shift = (s, n) => (n ? s.replace(/([1-4])분기/g, (m, a) => `${(+a - 1 + n) % 4 + 1}분기`) : s), money = s => { const m = /(?:([\d,]+)조)? ?(?:([\d,.]+)억)?/.exec(s); return (m[1] ? +m[1].replace(/,/g, '') * 1e4 : 0) + (m[2] ? +m[2].replace(/,/g, '') : 0); };

export function again({text, P, t, D, f, A, X, B = globalThis.PROBACK?.[t], LQ = NOW}) {
  const q = {...D?.[LQ]}, y = {...D?.[back(LQ, 4)]}, E = A?.e || [], qn = +LQ.slice(5); [q, y].forEach(r => { r.cogsr = r.cogs > 0 && r.rev > 0 ? r.cogs / r.rev * 100 : null; });
  const since = `${back(LQ, 1).slice(0, 4)}${String(+back(LQ, 1).slice(5) * 3 + 1).padStart(2, '0')}31`, deals = (f?.deal || []).filter(d => d.a > 0 && d.d > since).sort((a, b) => (a.d < b.d ? 1 : -1));
  const F = u => (u === '%' ? P1 : u === '일' ? v => `${Math.round(v)}일` : W), cmp = (a, b, u, was = '1년 전') => { if (b == null || (u === '억' && (a < 0 || b <= 0))) return b != null && a >= 0 && b <= 0 && u === '억' ? `로, ${was}에는 손실 ${W(Math.abs(b))}이었습니다.` : '입니다.'; const g = u === '억' ? (a / b - 1) * 100 : a - b, up = u === '억' ? ['늘었습니다', '줄었습니다'] : u === '일' ? ['길어졌습니다', '짧아졌습니다'] : ['높아졌습니다', '낮아졌습니다']; return F(u)(a) === F(u)(b) || Math.abs(g) < .05 ? `로, ${was}과 거의 같습니다.` : `로, ${was} ${F(u)(b)}보다 ${up[g > 0 ? 0 : 1]}.`; };
  const line = (n, a, b, u, was) => `${eun(n)} ${ro(F(u)(a)).replace(/(으로|로)$/, z => (cmp(a, b, u, was)[0] === '입' ? '' : z.slice(0, -1)))}${cmp(a, b, u, was)}`, ev = (n, a, b, u, k) => [n, F(u)(a), b != null ? F(u)(b) : '', ...(k ? [k] : [])];
  return split(text).map(s => {
    const id = 'r' + [...s].reduce((h, c) => (h * 31 + c.charCodeAt(0)) >>> 0, 7).toString(36), N = names(s), no = s.match(NOT) || [], M = MET.map(m => { const h = m[1].exec(s); return h && [h.index, h.index + h[0].length, m]; }).filter(Boolean).filter(([a, b], i, L) => !L.some(([c, d], j) => j < i && a < d && c < b)).sort((a, b) => a[0] - b[0]);
    const o = {id, sec: 'prev', old: s, g: M[0]?.[2][0] || no[0] || '', who: M[0]?.[2][4] || WHOIS.find(([r]) => r.test(s))?.[1] || BIZ, ev: [], src: [], docs: A?.d || []}, facts = []; let txt = s, done = false;
    /* 이름이 든 질문: 그 이름의 줄이 있을 때만 */
    const m = M[0]?.[2], row = kinds => E.find(e => kinds.includes(e[0]) && e[2] != null && e[3] != null && N.some(w => named(w, e[1])) && !(e[2] === 0 && e[3] === 0)), src = e => e[7] && o.src.push([e[6], e[7], '']), per = e => (/월|분기/.test(e[5] || '') ? `${e[5].replace('1~9월', '올해 1월부터 9월까지')} ` : '');
    if (N.length && m && !no.length) {
      if (m[2] === 'opm') { const a = row(['seg_op']), r = a && E.find(e => e[0] === 'seg_rev' && e[1] === a[1] && e[5] === a[5]); if (r && r[2] > 0 && r[3] > 0) { const u = a[2] / r[2] * 100, v = a[3] / r[3] * 100; facts.push(per(a) + line(`${a[1]} 영업이익률`, u, v, '%')); o.ev.push(ev(`${a[1]} 영업이익률`, u, v, '%')); src(a); src(r); } }
      else if (m[2] === 'asp') { const e = E.find(e => e[0] === 'asp' && e[2] && N.some(w => named(w, e[1]))); if (e) { facts.push(`보고서에는 ${e[1]} 평균 판매가격이 ${e[5] ? `${e[5]} ` : ''}${Math.abs(e[2])}% ${e[2] > 0 ? '올랐다' : '내렸다'}고 적혀 있습니다.`); o.ev.push([`${e[1]} 평균 판매가격`, `${e[2] > 0 ? '+' : '−'}${Math.abs(e[2])}%`, '']); src(e); } }
      else { const K = {rev: ['seg_rev', 'cust', 'geo'], op: ['seg_op'], rate: ['rate'], inv: ['inv']}[m[2]], e = K && row(K); if (e) { const u = e[0] === 'rate' ? '%' : '억', n = `${e[1]}${e[0] === 'cust' ? '에서 나온' : ''} ${m[0] === '재고자산' ? '재고' : m[0]}`.replace(/재고 재고$/, '재고'), was = e[0] === 'rate' ? '지난해' : e[0] === 'inv' ? '지난해 말' : '1년 전'; facts.push(u === '억' && (e[2] < 0 || e[3] < 0) ? `${per(e)}${e[1]} ${e[2] < 0 ? '영업손실' : '영업이익'}은 ${W(Math.abs(e[2]))}이고, 1년 전에는 ${e[3] < 0 ? '손실' : '이익'} ${W(Math.abs(e[3]))}이었습니다.` : (e[0] === 'rate' ? '올해 1월부터 9월까지 ' : per(e)) + line(n, e[2], e[3], u, was)); o.ev.push(ev(n, e[2], e[3], u)); src(e); } }
    }
    /* 회사 전체를 물은 질문: 이름이 하나도 없을 때만 */
    if (!N.length && m && !no.length) {
      if (m[2] === 'back') { if (B && LQ === NOW) { facts.push(`9월 말 ${line('수주잔고', B[0], B[1], '억', '지난해 말')}`); o.ev.push(ev('수주잔고', B[0], B[1], '억')); o.docs = [...o.docs, ['분기보고서 (2026.09)', B[2]]]; o.src.push([o.docs.length - 1, 0, B[3]]); } }
      else if (m[2] === 'rate') { const R = (A?.r || []).filter(r => r[1] > 0 && r[1] <= 130).slice(0, 2); R.forEach(([n, a, b]) => { facts.push(`올해 1월부터 9월까지 ${line(`${/^(공장|합 ?계|전체|계)$/.test(n) ? '공장' : n} 가동률`, a, b > 0 ? b : null, '%', '지난해')}`); o.ev.push(ev(`${n} 가동률`, a, b > 0 ? b : null, '%')); }); }
      else if (m[2] !== 'asp' && q[m[2]] != null) {
        const [, end] = M[0], k = m[2], u = m[3], a = q[k], b = y[k], tok = new RegExp(`^(\\s*(?:[이가은는도]\\s*)?(?:[1-4]분기(?:에)?\\s*)?(?:기준\\s*)?)(${u === '%' ? PCT : u === '일' ? DAY : AMT})`).exec(s.slice(M[0][1]));
        const edge = tok && /^\s*(을|를|에|도)?\s*(넘|웃|밑|돌파|목표|이상|이하|까지|안팎|가까|못 ?미|수준을 ?넘)/.test(s.slice(M[0][1] + tok[0].length)), base = baseOf(s, D, k, tok ? (u === '억' ? money(tok[2]) : parseFloat(tok[2].replace(/,/g, ''))) : null);
        if (tok && !edge && !(u === '억' && a < 0)) {
          const i = M[0][1] + tok[1].length; let rest = s.slice(i + tok[2].length); const v = F(u)(a), won0 = /원$/.test(tok[2]);
          /* 뒤따르는 '1년 전보다 57% 늘었는데'와 '늘었는데'도 이번 것으로. 견준 때가 적히지 않았으면 1년 전으로 본다 */
          const dir = (x, z) => z.replace(/늘어나|늘어|늘었|증가|올랐|상승|커졌/g, w => (x > 0 ? w : {'늘어나': '줄어들', '늘어': '줄어', '늘었': '줄었', '증가': '감소', '올랐': '내렸', '상승': '하락', '커졌': '작아졌'}[w])).replace(/줄어들|줄어|줄었|감소|내렸|하락|작아졌/g, w => (x < 0 ? w : {'줄어들': '늘어나', '줄어': '늘어', '줄었': '늘었', '감소': '증가', '내렸': '올랐', '하락': '상승', '작아졌': '커졌'}[w]));
          const cl = /^((?:[^?.]|\.\d)*?(?:는데|지만|고|며|,(?!\d)))/.exec(rest)?.[1] || '', c = new RegExp(`(1년 전|작년|전년|지난해|앞 ?분기|전 ?분기)[^\\d]{0,10}(${PCT})`).exec(cl), ref = c && /분기/.test(c[1]) && !/년/.test(c[1]) ? D[back(LQ, 1)]?.[k] : b; let w = cl;
          if (ref != null && (u !== '억' || ref > 0)) { const g = u === '억' ? (a / ref - 1) * 100 : a - ref; if (c && u === '억') w = w.replace(c[2], `${Math.abs(g).toFixed(1)}%`); if (Math.abs(g) >= .05) w = dir(g, w); } else if (/늘|줄|증가|감소|올랐|내렸/.test(w)) w = null;
          if (w !== null) { txt = s.slice(0, i) + (won0 || u !== '억' ? v : v.replace(/ 원$/, '')) + w + rest.slice(cl.length); done = true; o.ev.push(ev(m[0], a, b, u, k === 'cogsr' ? 'gpm' : k)); }
        }
        if (!done && !(u === '억' && a < 0 && !['op', 'ni', 'cfo'].includes(k))) {
          if (k === 'capex') { const Y = LQ.slice(0, 4), z = [...Array(qn)].map((_, i) => D[`${Y}Q${i + 1}`]?.capex); if (z.every(v => v != null)) { const v = z.reduce((p, x) => p + x, 0); facts.push(`올해 1월부터 ${qn * 3}월까지 설비투자에 쓴 돈은 ${W(v)}입니다.`); o.ev.push(['설비투자, 올해', W(v), '', 'capex']); } }
          else if (a < 0) { const L = k === 'cfo' ? null : m[0].replace('이익', '손실'); if (L) { facts.push(`${qn}분기 ${L}은 ${W(-a)}입니다.`); o.ev.push(ev(m[0], a, b, u, k)); } }
          else { facts.push(`${qn}분기${['inv', 'cash', 'ar', 'debt'].includes(k) ? ' 말' : ''} ${line(m[0], a, b, u)}`); o.ev.push(ev(m[0], a, b, u, k === 'cogsr' ? 'gpm' : k)); }
        }
        /* 숫자 없이 '줄었는데'라고 물은 것이 이번에는 반대로 움직였으면 그 질문은 이번에 맞지 않는다 */
        if (!done && facts.length && b != null) { const c = s.slice(M[0][1], M[0][1] + 14), up = /^\s*[이가은는도]?\s*(크게 |많이 |조금 )?(늘|올랐|올라|높아|커졌|좋아|길어)/.test(c), dn = /^\s*[이가은는도]?\s*(크게 |많이 |조금 )?(줄|내렸|내려|낮아|떨어|나빠|짧아)/.test(c), t0 = edge && (u === '억' ? money(tok[2]) : parseFloat(tok[2].replace(/,/g, ''))), z0 = edge ? s.slice(M[0][1] + tok[0].length, M[0][1] + tok[0].length + 9) : ''; if (up && a < b || dn && a > b || /넘|웃|돌파/.test(z0) && a <= t0 || /밑|못/.test(z0) && a >= t0) { o.turn = true; facts.length = 0; } }
        if (done || facts.length) txt = shift(txt, base || 0);
      }
    }
    /* 공시: 질문의 이름이 든 계약이나 투자. 낱말 하나가 통째로 겹칠 때만 */
    const d = N.length && (/계약|수주|투자|증설|착공|완공|준공|열립|열리|짓|일정|납품/.test(s) || !m) && !/비중|성장률은|가격/.test(s) ? deals.find(d => N.some(w => w.length >= 2 && flat(`${d.n} ${d.w}`).includes(flat(w)) && !/^(미국|중국|유럽|일본|북미|국내|해외|수출|내수|공급|수주|신규|추가|공장|시설|투자|사업|제품)$/.test(w) && (w.length >= 3 || new RegExp(`(^|\\s)${w}`).test(d.n)))) : null;
    if (d) { const n = called(d.n, 40), z = d.k === 'end' ? `${ym(d.d)}에 ${n} ${W(d.a / 1e8)}어치가 해지됐다고 공시했습니다.` : d.k === 'inv' ? `${ym(d.d)}에 ${n}에 ${W(d.a / 1e8)}을 투자하기로 공시했고, 끝나는 날은 ${d.e?.length === 8 ? ym(d.e) : '적지 않았습니다'}${d.e?.length === 8 ? '입니다' : ''}.` : `${ym(d.d)}에 ${who(d.w) ? `${who(d.w)}${bat(who(d.w)) ? '과' : '와'} 맺은 ` : ''}${/계약$/.test(n) ? n : `${n} 계약`} ${W(d.a / 1e8)}어치를 공시했습니다.`; facts.push(z); o.ev.push([{inv: '투자 공시', end: '해지 공시'}[d.k] || '계약 공시', W(d.a / 1e8), '']); if (d.no) { o.docs = [...o.docs, [d.k === 'inv' ? '투자 공시' : d.k === 'end' ? '해지 공시' : '계약 공시', d.no]]; o.src.push([o.docs.length - 1, 0, [d.n, d.w, W(d.a / 1e8), d.e?.length === 8 ? `${ym(d.e)}까지` : ''].filter(Boolean).join(' | ')]); } }
    o.txt = find(s, X); o.kept = !done && !facts.length; o.none = o.kept && !o.txt && !o.turn; o.q = o.kept ? s : `${facts.slice(0, 2).join(' ')} ${txt}`.trim();
    /* 지난번 숫자가 그대로 남은 것 */
    const own = done ? txt : s, mine = new Set(o.ev.flatMap(e => [e[1], e[2]]).filter(Boolean).map(z => z.replace(/ 원$/, ''))); o.left = o.none ? [] : (s.match(new RegExp(`${AMT}|${PCT}`, 'g')) || []).map(z => z.trim()).filter(z => own.includes(z) && !mine.has(z.replace(/ ?원$/, '')));
    if (!o.ev.length) delete o.ev; return o;
  });
}
