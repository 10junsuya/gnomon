// 지난 분기에 받은 질문을 붙여 넣으면, 주제와 이름을 알아보고 이번 숫자와 그 뒤의 공시로 바꿔 다시 묻는다.
// 언어 모델 없이 이 브라우저 안에서만 돈다. 적어 넣은 글은 밖으로 나가지 않는다. 찾은 숫자가 없으면 없다고 적는다.
import {bat, back, cutn} from './proask';
import {won, pc} from './ProFact';
const CFO = '재무 책임자', CEO = '대표', BIZ = '사업 책임자';
const W = v => `${v < 0 ? '−' : ''}${won(Math.abs(v))} 원`, P1 = v => `${v < 0 ? '−' : ''}${Math.abs(v).toFixed(1)}%`, iga = s => s + (bat(s) ? '이' : '가'), eun = s => s + (bat(s) ? '은' : '는'), ro = s => { const b = bat(s); return s + (b && b !== 8 ? '으로' : '로'); }, ym = d => `${d.slice(0, 4)}년 ${+d.slice(4, 6)}월`;
const go = (n, a, b, F) => `${iga(n)} ${F(b)}에서 ${ro(F(a))} ${a > b ? '늘었' : a < b ? '줄었' : '그대로였'}습니다.`, turn = (n, a, b, F) => (F(a) === F(b) ? `${iga(n)} ${F(a)}로 그대로입니다.` : `${iga(n)} ${F(b)}에서 ${ro(F(a))} ${a > b ? '올랐' : '내렸'}습니다.`);

/* 주제: [이름, 알아보는 말, 답할 사람, 숫자를 못 바꿨을 때 이어 묻는 말] */
export const TOPICS = [
  ['보조금', /보조금|세액공제|AMPC|IRA|45X/i, CFO, '이 돈을 빼고 본 이익은 얼마입니까?'],
  ['관세와 규제', /관세|규제|제재|무역/, CEO, '이번 분기에 실제로 낸 돈은 얼마입니까?'],
  ['주주 환원', /배당|자사주|주주 ?환원|소각/, CFO, '올해 안에 바뀌는 것이 있습니까?'],
  ['인수', /인수|합병|M&A|지분 ?(투자|취득)|매각/i, CEO, '지금까지 매출과 이익에 준 몫은 얼마입니까?'],
  ['가동률', /가동률|가동율|풀 ?가동|CAPA 활용|유휴/i, BIZ, '다음 분기에는 어디까지 올라갑니까?'],
  ['증설과 투자', /증설|투자|캐파|CAPA|신공장|신규 ?라인|CAPEX|설비|착공|완공/i, CEO, '일정과 금액에 바뀐 것이 있습니까?'],
  ['재고', /재고/, CFO, '언제 평소 수준으로 돌아옵니까?'],
  ['환율', /환율|환 ?(손익|영향|헤지)|원화|달러 ?(강세|약세)/, CFO, '환율이 지금 그대로면 얼마가 남습니까?'],
  ['재료값', /원재료|원자재|재료 ?(값|비)|원가|메탈|리튬|구리|후판|래깅/, BIZ, '판매가격에는 언제 옮깁니까?'],
  ['판매가격', /가격|단가|판가|ASP|인상|인하|운임/i, BIZ, '다음 분기에도 이 방향입니까?'],
  ['수주와 계약', /수주|계약|잔고|파이프라인|백로그|발주/, BIZ, '매출로 잡히는 때에 바뀐 것이 있습니까?'],
  ['고객', /고객|거래처|납품|공급처|벤더/, BIZ, '새로 더해진 고객이 있습니까?'],
  ['경쟁', /경쟁|점유율|중국 ?업체|후발/, CEO, '점유율에 바뀐 것이 있습니까?'],
  ['지역', /지역|북미|미국|유럽|중국|일본|동남아|인도|중동|해외|수출|내수|국내/, BIZ, '어느 곳이 가장 크게 움직였습니까?'],
  ['비용', /비용|판관비|마케팅|광고|인건비|연구개발비|R&D|수수료/i, CFO, '한 번뿐인 비용은 얼마입니까?'],
  ['자금', /차입|부채|현금|자금|조달|유상증자|회사채|이자/, CFO, '올해 안에 갚거나 새로 빌릴 돈은 얼마입니까?'],
  ['순이익', /순이익|영업외|세금|법인세|지분법/, CFO, '다음 분기에도 이어집니까?'],
  ['이익', /이익률|수익성|마진|영업이익|흑자|적자|이익|BEP|손익/i, CFO, '다음 분기에도 이 수준입니까?'],
  ['새 제품', /신제품|신사업|신작|출시|양산|개발|샘플|인증|퀄|승인|임상|허가|로드맵|전고체|유리 ?기판|HBM|CPO|로봇/i, BIZ, '지난번에 말한 일정에서 바뀐 것이 있습니까?'],
  ['수요와 매출', /수요|매출|물량|판매|출하|업황|시황|성장|비중|믹스/, BIZ, '가장 크게 움직인 곳은 어디입니까?'],
  ['전망', /전망|가이던스|목표|내년|올해|하반기|계획|언제|예상/, CEO, '지난번에 말한 숫자를 그대로 둡니까?'],
];
/* 붙여 넣은 글을 질문으로 나눈다: 줄, 번호, 물음표. 너무 짧거나 말이 아닌 줄은 뺀다 */
export function split(text) {
  const out = []; String(text || '').slice(0, 20000).split(/\r?\n/).forEach(l => { l.replace(/^\s*(?:Q\s*\d*\s*[.:)]|질문\s*\d*\s*[.:)]?|\(?\d{1,2}[.)]|[-*•·▶■①-⑳])\s*/i, '').split(/(?<=[?？])\s+/).forEach(s => { s = s.replace(/\s+/g, ' ').trim(); if (s.length >= 6 && /[가-힣A-Za-z]{2}/.test(s) && !/^(A|답변?|답)\s*[.:)]/i.test(s)) out.push(s.slice(0, 300)); }); });
  return [...new Set(out)].slice(0, 40);
}
export const topicOf = s => { let best = null; TOPICS.forEach((t, i) => { const m = s.match(new RegExp(t[1].source, 'gi')); if (!m) return; const w = m.length * 2 + (i < 18 ? 1 : 0) + Math.min(...m.map(z => s.length - s.lastIndexOf(z))) / -400 - i / 100; if (!best || w > best[0]) best = [w, t]; }); return best?.[1] || null; };
const flat = s => String(s || '').replace(/[\s()·,./㈜\-]|주식회사/g, '').toUpperCase(), LOOSE = /^(기타|사업|부문|제품|상품|공장|회사|국내|해외|수출|내수|매출|기타사업|서비스|제조|판매|합계|이익|원재료|재료|계약|공급|시설투자|신규시설투자)$/;
/* 질문에 우리 자료의 이름이 들어 있는가. 두 글자 한글은 낱말 처음에서만 */
export function named(s, name) { const S = flat(s); return String(name || '').split(/[,/·()]| 및 | 등/).map(z => z.trim()).some(z => { const f = flat(z); if (f.length < 2 || LOOSE.test(f)) return false; if (f.length === 2 || /^[A-Z]{2,3}$/.test(f)) return new RegExp(`(^|[^가-힣A-Za-z])${z.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}`, 'i').test(s); return S.includes(f) || (f.length >= 5 && S.includes(f.replace(/(사업부문|사업부|사업|부문)$/, '')) && f.replace(/(사업부문|사업부|사업|부문)$/, '').length >= 2); }); }

/* 이름 없이 회사 전체를 물은 질문인가: 주제 말과 흔한 말을 빼고 남는 것이 없으면 그렇다 */
const plain = (s, re) => !(s.replace(new RegExp(re.source, 'gi'), ' ').match(/[A-Za-z][A-Za-z0-9]+|\d+[가-힣]{2,}|[가-힣]{2,}/g) || []).some(z => { const w = z.replace(/(에서|으로|까지|부터|에|의|을|를|은|는|이|가|과|와|로|도)$/, ''); return w.length >= 2 && !STOP.test(w) && !STOP.test(z) && !/(습니까|나요|까요|세요|니까|는지|한지|될지|했|됐|있)/.test(z) && !/^(더|가장|좋아|나빠|늘어|줄어|올라|내려|떨어)/.test(z); });
const KIND = {seg_rev: ['매출', W], seg_op: ['영업이익', W], cust: ['에서 나온 매출', W], geo: [' 매출', W], mix: [' 매출 비중', P1], chan: [' 매출 비중', P1], inv: [' 재고', W], back: [' 수주잔고', W], sga: ['', W], rate: [' 가동률', P1]};
const LIKE = {'가동률': ['rate'], '재고': ['inv'], '판매가격': ['asp'], '비용': ['sga'], '고객': ['cust', 'seg_rev'], '지역': ['geo', 'seg_rev'], '수주와 계약': ['back'], '이익': ['seg_op', 'seg_rev'], '수요와 매출': ['seg_rev', 'mix', 'cust', 'geo', 'chan'], '보조금': ['sub'], '인수': ['acq'], '새 제품': ['seg_rev', 'mix', 'asp'], '전망': ['seg_rev', 'seg_op']};
const say = ([k, n, a, b, , per]) => { if (k === 'asp') return `${n} 평균 판매가격이 지난해보다 ${Math.abs(a)}% ${a > 0 ? '올랐' : '내렸'}습니다.`; if (k === 'sub') return go('이익에 든 정부 보조금', a, b, W); if (k === 'acq') return `${ym(per)}에 ${n}${bat(n) ? '을' : '를'} 사들였습니다.`; const [t, F] = KIND[k] || ['', W], h = per && /월|분기/.test(per) ? `${per} ` : ''; if (b == null || a == null) return null; if (k === 'seg_op' && (a < 0 || b < 0)) return `${h}${n} ${b < 0 ? `영업손실 ${W(-b)}` : `영업이익 ${W(b)}`}에서 ${a < 0 ? `영업손실 ${ro(W(-a))}` : `영업이익 ${ro(W(a))}`} ${a < 0 === b < 0 ? '바뀌었' : '돌아섰'}습니다.`; return h + (F === P1 ? turn : go)(`${n}${k.startsWith('seg') ? ' ' : ''}${t}`, a, b, F); };

/* 분기보고서 글에서 질문의 드문 낱말이 나온 문장 하나. 새로 적힌 문장을 먼저 고른다 */
const STOP = /^(지난|이번|다음|올해|내년|하반기|상반기|분기|연간|진행|현황|상황|계획|전망|전략|확대|영향|까닭|이유|수준|규모|방향|성장|변화|대응|추가|시장|사업|회사|매출|이익|수요|공급|가격|고객|제품|투자|관련|대한|대해|어떻게|언제|얼마|무엇|어디|있는지|있습니까|됩니까|합니까|입니까|부탁드립니다|말씀해|설명해|궁금합니다|주세요|주십시오|현재|앞으로|그리고|실적|비중|개선|증가|감소|지역|쓰임새|생산|공장|물량|판매|일정|시점|가능성|예상|목표|큰|새|긴|분야|인상|인하|조직|상용화|공시|협업|협력|단계|협의|재개|합작|시기|부분|경우|정도|관점|기준|업체|업계|경쟁사|경쟁|개발|출시|양산|비용|효과|기여|반영|운영|구조|방안|배경|요인|회복|지속|유지|강화|주요|신규|추진|조정|상용|본격|이후|이전|당사|귀사|질문|답변|내용|기간|가장|이어|많이|클|특히|통해|위해|관해|따른|있는|있을|되는|하는|어느|여러|각각|함께|다시|계속|추가로|최근|얼마나|한번|한 번|구체적|구체적으로|간단히|업데이트|코멘트|부탁|드립니다|감사합니다|것[이은을도]?|수[가는도]?|때|점|바뀐|달라진|변경)$/, WEAK = /^(이익률|영업이익률|영업이익|순이익|수익성|마진|판매가격|단가|원가|미국|중국|유럽|일본|한국|인도|베트남|북미|남미|중동|국내|해외|아시아|동남아|글로벌|환율|달러|원재료|수주|계약|재고|가동률|설비|증설|배당|수출|내수|[A-Z]{2})$/i;
export function find(s, X) {
  if (!X?.s?.length) return null; const T = [...new Set([...(s.match(/[A-Za-z][A-Za-z0-9&+-]*[A-Za-z0-9]|\d+[가-힣]{2,}/g) || []).flatMap(z => [z, z.replace(/\d+$/, '')]), ...(s.match(/[가-힣]{2,}/g) || []).map(z => (z.length > 2 ? z.replace(/(에서는|에서|으로|에게|까지|부터|이나|과의|와의|들의|에는|에|의|을|를|은|는|이|가|과|와|로|도|만)$/, '') : z))].filter(z => z.length >= 2 && !/^\d{1,4}(년|월|분기)/.test(z) && !STOP.test(z) && !/^(Q|A|LG|SK|AI|IR)$/i.test(z)))];
  let best = null; T.forEach(z => { const re = /^[A-Za-z]/.test(z) ? new RegExp(`(^|[^A-Za-z])${z.replace(/[+]/g, '\\+')}(?![A-Za-z])`, 'i') : null, H = X.s.filter(x => (re ? re.test(x[1]) : x[1].includes(z))); if (!H.length || H.length > Math.max(10, X.s.length * .08)) return; H.forEach(x => { const and = T.filter(o => o !== z && !z.includes(o) && !WEAK.test(o) && (/^[A-Za-z]/.test(o) ? new RegExp(`(^|[^A-Za-z])${o.replace(/[+]/g, '\\+')}(?![A-Za-z])`, 'i').test(x[1]) : x[1].includes(o))).length; if (!and && (WEAK.test(z) || (!re && z.length === 2 && H.length > 6))) return; const w = Math.log(X.s.length / H.length) + (re ? 1 : 0) + x[2] * .8 + and * 1.5 - x[1].length / 400; if (!best || w > best[0]) best = [w, x, z]; }); });
  return best && {t: best[1][1], new: !!best[1][2], hit: best[2], n: X.n};
}

export function again({text, P, t, D, f, A, X, LQ = '2026Q3'}) {
  const q = D?.[LQ] || {}, y = D?.[back(LQ, 4)] || {}, p = D?.[back(LQ, 1)] || {}, E = A?.e || [], deal = (f?.deal || []).filter(d => d.a > 0), has = (...k) => k.every(x => q[x] != null && y[x] != null);
  const num = {'이익': () => has('opm') && Math.abs(q.opm) < 200 && [turn('회사 영업이익률', q.opm, y.opm, P1), [['영업이익률', P1(q.opm), P1(y.opm), 'opm'], ...(p.opm != null ? [['영업이익률, 앞 분기', P1(p.opm), '', 'opm']] : [])]], '수요와 매출': () => has('rev') && [go('회사 매출', q.rev, y.rev, W), [['매출', W(q.rev), W(y.rev), 'rev']]], '재고': () => has('inv') && y.inv > 0 && [go('재고', q.inv, y.inv, W), [['재고자산', W(q.inv), W(y.inv), 'inv']]], '비용': () => has('sga') && [go('판매비와 관리비', q.sga, y.sga, W), [['판매비와 관리비', W(q.sga), W(y.sga), 'sga']]], '재료값': () => has('cogs', 'rev') && y.rev > 0 && [turn('매출에서 원가가 차지하는 비율', q.cogs / q.rev * 100, y.cogs / y.rev * 100, P1), [['매출원가율', P1(q.cogs / q.rev * 100), P1(y.cogs / y.rev * 100), 'gpm']]], '자금': () => has('cash') && [go('가진 현금', q.cash, y.cash, W), [['가진 현금', W(q.cash), W(y.cash), 'cash'], ...(has('debt') ? [['부채비율', P1(q.debt), P1(y.debt), 'debt']] : [])]], '순이익': () => has('ni', 'op') && [`영업이익은 ${W(q.op)}, 순이익은 ${W(q.ni)}입니다.`, [['순이익', W(q.ni), W(y.ni), 'ni'], ['영업이익', W(q.op), W(y.op), 'op']]], '증설과 투자': () => has('capex') && q.capex > 0 && [go('이번 분기 설비투자', q.capex, y.capex, W), [['설비투자', W(q.capex), W(y.capex), 'capex']]]};
  const since = `${back(LQ, 1).slice(0, 4)}${String(+back(LQ, 1).slice(5) * 3 + 1).padStart(2, '0')}31`;   // 지난 발표가 있던 달 뒤로 난 공시
  return split(text).map(s => {
    const T = topicOf(s), id = 'r' + [...s].reduce((h, c) => (h * 31 + c.charCodeAt(0)) >>> 0, 7).toString(36), o = {id, sec: 'prev', old: s, g: T?.[0] || '', who: T?.[2] || CEO, ev: [], src: [], docs: A?.d || []}, want = LIKE[T?.[0]] || [];
    const hits = E.filter(e => named(s, e[1])).map(e => [want.includes(e[0]) ? 3 - want.indexOf(e[0]) * .3 : ['seg_rev', 'seg_op', 'mix', 'rate', 'asp', 'cust', 'geo'].includes(e[0]) ? 1 : 0, e]).filter(z => z[0] > 0 && say(z[1])).sort((a, b) => b[0] - a[0]).filter((z, i, a) => a.findIndex(w => w[1][0] === z[1][0] && w[1][1] === z[1][1]) === i).slice(0, 2).map(z => z[1]), one = !hits.length && want.length ? E.filter(e => ['rate', 'sub', 'asp', 'acq', 'back'].includes(e[0]) && e[0] === want[0] && say(e)).slice(0, 2) : [], use = hits.length ? hits : one;
    const D1 = deal.filter(d => (named(s, d.n) || named(s, d.w) || (T?.[0] === '증설과 투자' && d.k === 'inv') || (T?.[0] === '수주와 계약' && d.k === 'con')) && d.d > since).sort((a, b) => b.d - a.d)[0], n = T && num[T[0]]?.();
    const said = [];
    const so = T?.[0] === '이익' && use.find(e => e[0] === 'seg_op'), sr = so && E.find(e => e[0] === 'seg_rev' && e[1] === so[1] && e[5] === so[5]);
    if (so && sr && sr[2] > 0 && sr[3] > 0 && so[3] != null) { const a = so[2] / sr[2] * 100, b = so[3] / sr[3] * 100; said.push(`${so[5]} ${turn(`${so[1]} 영업이익률`, a, b, P1)}`); o.ev.push([`${so[1]} 영업이익률`, P1(a), P1(b)], [`${so[1]} 영업이익`, W(so[2]), W(so[3])], [`${so[1]} 매출`, W(sr[2]), W(sr[3])]); }
    else use.forEach(e => { said.push(say(e)); o.ev.push([`${e[1]}${KIND[e[0]]?.[0].startsWith(' ') || !KIND[e[0]]?.[0] ? KIND[e[0]]?.[0] || (e[0] === 'asp' ? ' 평균 판매가격' : '') : ' ' + KIND[e[0]][0]}`, e[0] === 'asp' ? `${e[2] > 0 ? '+' : '−'}${Math.abs(e[2])}%` : e[2] == null ? '' : (KIND[e[0]]?.[1] || W)(e[2]), e[0] === 'asp' || e[3] == null ? '' : (KIND[e[0]]?.[1] || W)(e[3])]); if (e[7]) o.src.push([e[6], e[7], '']); });
    if (!use.length && n) { said.push(n[0]); o.ev.push(...n[1]); }
    if (D1) { said.push(`${ym(D1.d)}에 ${cutn(D1.n || (D1.k === 'inv' ? '시설투자' : '공급계약'), 40)} ${W(D1.a / 1e8)}${D1.k === 'end' ? '이 해지됐습니다.' : D1.k === 'inv' ? '을 쓰기로 공시했습니다.' : '을 새로 공시했습니다.'}`); o.ev.push([D1.k === 'inv' ? '새 투자 공시' : D1.k === 'end' ? '해지 공시' : '새 계약 공시', W(D1.a / 1e8), '']); }
    o.txt = find(s, X); o.none = !said.length && !o.txt; o.whole = !!said.length && !use.length && !D1 && !(T && ['이익', '수요와 매출', '재고', '비용', '자금', '순이익'].includes(T[0]) && plain(s, T[1])); o.kept = !said.length || o.whole; o.q = o.kept ? s : `${said.slice(0, 2).join(' ')} ${T?.[0] === '가동률' && use[0]?.[0] === 'rate' && use[0][2] >= 95 ? '더 만들 자리는 언제 생깁니까?' : T?.[3] || '지난번 답에서 바뀐 것이 있습니까?'}`;
    if (!o.ev.length) delete o.ev; return o;
  });
}
