// 실적 발표 예상 질문. 어느 회사에나 묻는 말이 아니라, 이 회사의 숫자와 공시에서 어긋난 곳을 골라 묻는다.
// 숫자는 분기 재무(prokr.js), 영업이익 아래 줄(below.js), 사업보고서에서 읽은 것(fact), 계약과 투자 공시에서만 온다. 까닭은 지어내지 않고 물어보기만 한다.
// 앞 문장(사실)은 정해진 꼴로만 쓴다. tools/test_ir.mjs 가 그 문장을 글자만 보고 다시 읽어 재무 자료와 맞춰 본다. 새 꼴을 만들면 그 시험에도 넣어야 한다.
import {rateOf, won, pc} from './ProFact';
import {vsPlace, vsNear} from './ProVs';
import {jbAsks, answered} from './projb';
import {lexFor, lexOf} from './prolex';
import {prevOf, ltm, thin, nine as ytd} from './prowas';
import {grave, stateOf} from './prostate';
import {bigOfCo, tell, custTell} from './bigev';
const NOW = '20261224'; export const back = (q, n) => { const k = +q.slice(0, 4) * 4 + +q.slice(5) - 1 - n; return `${Math.floor(k / 4)}Q${k % 4 + 1}`; };
const W = v => `${v < 0 ? '−' : ''}${won(Math.abs(v))} 원`, P1 = v => `${v < 0 ? '−' : ''}${Math.abs(v).toFixed(1)}%`, D0 = v => `${Math.round(v)}일`;
export const bat = s => { const c = s.replace(/\([^)]*\)$|㈜$/g, '').trim().at(-1)?.charCodeAt(0); if (c >= 0xac00 && c <= 0xd7a3) return (c - 0xac00) % 28; return /[lmnr136780]$/i.test(s) ? 1 : 0; };
const iga = s => s + (bat(s) ? '이' : '가'), eul = s => s + (bat(s) ? '을' : '를'), eun = s => s + (bat(s) ? '은' : '는'), wa = s => s + (bat(s) ? '과' : '와'), ro = s => { const b = bat(s); return s + (b && b !== 8 ? '으로' : '로'); };
const ym = d => `${d.slice(0, 4)}년 ${+d.slice(4, 6)}월`, days = (a, b) => (Date.UTC(+b.slice(0, 4), b.slice(4, 6) - 1, +b.slice(6)) - Date.UTC(+a.slice(0, 4), a.slice(4, 6) - 1, +a.slice(6))) / 864e5;
export const con = s => (s = s.replace(/(계약)서$/, '$1').replace(/(의|체결의?)? ?건$/, '').replace(/(계약|수주) ?체결$/, '$1').trim(), /계약$/.test(s) ? s : s + ' 계약');
export const cutn = (s, n) => { s = s.replace(/\s+/g, ' ').trim(); if (s.length <= n) return s; const c = s.slice(0, n), k = c.lastIndexOf(' '); return `${(k > n * .5 ? c.slice(0, k) : c).replace(/[\s,(]+$/, '')}…`; };
export const FIN = /증권|은행|보험|금융|투자|신탁|리츠/;
/* 만드는 공장이 없는 업종: 재료값, 공장, 증설을 묻지 않는다 */
export const SOFT = /운송|물류|소프트웨어|인터넷|게임|통신$|방송|상사|소매|쇼핑|해운|건설|엔지니어링|엔터|음악|공연|교육|여행|서비스|광고|부동산|출판|사업 지원|숙박|여가|렌털|지주|연구개발|환경/;
const PROJ = /건설|엔지니어링|부동산/;
const CFO = '재무 책임자', CEO = '대표', BIZ = '사업 책임자';

/* 평소 1년 사이에 움직이던 폭에 견주면 몇 배인가 */
function oddAt(D, k, LQ) { const a = []; for (let i = 1; i < 16; i++) { const x = D[back(LQ, i)]?.[k], y = D[back(LQ, i + 4)]?.[k]; if (x != null && y != null) a.push(Math.abs(x - y)); } const x = D[LQ]?.[k], y = D[back(LQ, 4)]?.[k]; if (a.length < 6 || x == null || y == null) return 1; a.sort((p, q) => p - q); return Math.min(4, Math.abs(x - y) / Math.max(a[a.length >> 1], 1e-6)); }

/* 회사가 손익을 새 기준으로 다시 적어, 몇 해를 이어 세면 두 기준이 섞이는가 */
export const shifted = (P, t) => { const r = P.re?.[t]; return !!(P.was?.[t]?.say || r?.h?.some(k => k === 'rev' || k === 'op') || Object.values(r?.b || {}).some(a => a.some(k => k === 'rev' || k === 'op'))); };

/* 내 4분기 숫자로 볼 때는 3분기 손익에서 나온 질문을 빼고 계약과 투자만 남긴다. 3분기 보고서의 세부 항목(e: 판관비 항목, 부문, 재고), 가동률(r)도 넘기지 않는다 */
const KEEP4 = /^v:(amt|slow|late|end|inv(?!q)|lta)/;
export function evOf(t, LQ) { const A = globalThis.PROASK?.[t]; return !A ? null : LQ === '2026Q3' ? A : LQ > '2026Q3' ? {...A, q: A.q.filter(x => KEEP4.test(x.id) && !/1~9월|3분기/.test(x.q)), e: [], r: [], s: []} : null; }

/* 소리 내어 읽을 수 있는 이름: 괄호를 떼고, 길면 낱말 끝에서 끊고 '등'을 붙인다. 말줄임표를 남기지 않는다. 문장 끝으로 보일 마침표도 뗀다 */
export const called = (s, n = 46) => { const z = (s || '이름을 밝히지 않은 계약').replace(/^당사 /, '').replace(/\s*\([^)]*\)?/g, ' ').replace(/\s+(?=[>»”’])/g, '').replace(/\.(?=[\s,]|$)/g, '').replace(/^[-·*\s]*계약명\s*:\s*/, '').replace(/\s+-(?:\s+계약 ?(?:물품|내용|기간|금액|수량).*)?$|\s+-\s+계약 ?(?:물품|내용|기간|금액|수량).*$/, '').replace(/\s+/g, ' ').trim() || (s || '').trim(); if (z.length <= n) return z; const c = z.slice(0, n), k = c.lastIndexOf(' '); return `${(k > n * .4 ? c.slice(0, k) : c).replace(/[\s,(및와과의]+$/, '')} 등`; };
export const who = s => (!s || /비공개|유보|미공개|공개하지|영업 ?비밀|^-+$/.test(s) ? '' : called(s, 34));
/* 재료 이름을 말하기 좋게. 두 부문을 섞은 표(합이 100을 크게 넘음)에서는 어느 부문인지 같이 말한다 */
const NOMAT = /기 ?타|합 ?계|원재료|부재료|상품|제품|^(국내|해외|유럽|미주|북미|미국|중국|아시아|한국|일본|내수|수입|기계요소|소모품|저장품|부품|생활용품|용품|매입품|플랫폼|포장재|구매품|외주품)( ?지역)?$|^전 ?사업|사업부?$|부문$|기계장치|(재료|원료|자재|소재|부품)$|류$|비품/;
const tidyMat = b => { const z = b.i.replace(/\s*\([^)]*\)?/g, '').replace(/,(?=\S)/g, ', ').replace(/\s+/g, ' ').replace(/^[가-힣]( [가-힣])+$/, z => z.replace(/ /g, '')).replace(/ ?(외|外|등|기타)$/, '').trim(); if (z.length <= 24) return z; const h = z.split(/[,/·] ?/)[0]; return h.length <= 24 && h !== z ? `${h} 등` : null; };
export function topMat(f) { const a = f?.buy || [], many = a.reduce((s, b) => s + (b.p || 0), 0) > 115; const b = a.map((b, j) => ({...b, j})).filter(b => b.p >= 35 && b.p <= 95 && !NOMAT.test(b.i.trim()) && tidyMat(b)).sort((x, y) => y.p - x.p)[0]; return b ? {...b, nm: tidyMat(b), many} : null; }

/* 공장 이름. 나라나 회사 전체를 부르는 말, 여러 곳을 붙인 말, 잘린 말은 소리 내어 읽을 수 없어 null */
const PLAIN = /^(모두|합 ?계|계|전체|평균|제조|공장|(실제 ?)?가동(일|시간|일수))$/;
export function plant(t, max = 26) {
  const a = t.split(' > ').slice(-2).map(s => s.replace(/\s*\((단위|주|\*)[^)]*\)?/g, '').replace(/\*+\d*\)?$|\s*주\d+\)$|\s*\((개|천개|ton|톤|L|EA|포|㎥|kg|매|직접|전사단위)\)/gi, '').replace(/(?<=[가-힣]) (?=[가-힣]$)|^([가-힣]) ([가-힣])$/g, (m, x, y) => (x ? x + y : m)).trim()).filter(s => s && !PLAIN.test(s));
  if (!a.length) return '공장'; const s = [...new Set(a)].join(' '); return s.length > max || /…|,|%|\.|\betc\b|기타|및|외 ?\d|^\d|[가-힣]등$| 외$|개수|시간|^(글로벌|국내|해외|기타|아시아|미주|유럽|한국|미국|중국|베트남|인도)$|[(][^)]*$/i.test(s) ? null : s;
}
/* 가동률을 물을 수 있는 줄: 비율이 말이 되고, 이름을 부를 수 있고, 같은 단위에서 너무 작지 않은 것 */
export function plants(f) {
  if (!f?.y) return []; const Y = String(f.y), B = String(f.y - 1), size = r => r.cap[Y] || r.out[Y] || 0, big = {}; (f.make || []).forEach(r => { big[r.u] = Math.max(big[r.u] || 0, size(r)); });
  const L = (f.make || []).map((r, i) => ({r, i, a: rateOf(r, Y)?.[0], b: rateOf(r, B)?.[0], n: plant(r.t), ca: r.cap[Y], cb: r.cap[B]})).filter(x => x.a >= 5 && x.a <= 130 && !x.r.s && x.n && !(size(x.r) > 0 && size(x.r) < big[x.r.u] * .15));
  return L.filter(x => L.filter(z => z.n === x.n).length === 1).map(x => ({...x, b: x.b > 0 && x.b <= 130 ? x.b : null}));   // 이름이 같은데 숫자가 둘이면 어느 것인지 말할 수 없다
}
/* 두 이름이 같은 물건을 가리키나: 네 글자 넘게 겹치는 낱말 */
const same = (a, b) => (a.match(/[가-힣A-Za-z0-9]{3,}/g) || []).some(w => !/공장|사업|부문|신규|증설|시설|투자|설비|제조|생산|건설|구축|제품/.test(w) && b.replace(/\s/g, '').includes(w));

/* 증거 파일(tools/askev)이 있는 회사: 원문 줄이 붙은 질문이 숫자만 본 질문을 대신한다. 앞 이름이 있으면 뒤 이름을 뺀다 */
const OVER = {rate: ['rate'], tax: ['ni'], fx: ['ni'], fgap: ['ni'], mid: ['ni'], invq: ['invd'], res: ['invd'], resx: ['invd'], arq: ['ard'], inv: ['inv', 'capex'], cust: ['cust'], end: ['cut'], sub: ['best'], lta: ['new'], sga: ['sgaup'], move: ['sgaup'], bank: ['fin'], fs: ['fin']};
const kindOf = id => /^v:([a-z]+)/.exec(id)?.[1];

/* ── 숫자에서 나오는 질문 ── 물을 까닭이 숫자에 있을 때만. 어느 회사에나 붙는 물음과 보고서 표에 답이 있는 물음은 내지 않는다 */
/* 순이익에 크게 든 줄 하나를 두고 묻는 말. 보고서에 없는 것(현금, 다음 분기)만 묻는다 */
const ITEM = [[/^잡(손실|비용|이익|수익)/, (d, n) => `보고서에는 이름 없이 ${n}로만 적었습니다. 무엇${d < 0 ? '에 쓴 돈' : '에서 들어온 돈'}입니까?`.replace(/익로만/, '익으로만').replace(/용로만/, '용으로만').replace(/실로만/, '실로만')], [/소송/, d => (d < 0 ? '어느 소송이고, 돈은 언제 나갑니까?' : '어느 소송이고, 돈은 언제 들어옵니까?')], [/기부/, () => '이번 한 번입니까, 해마다 내는 돈입니까?'], [/채무면제|채무조정/, () => '어느 빚을 덜어 받았고, 남은 빚은 얼마입니까?'], [/대손|충당부채|보증/, d => (d < 0 ? '못 받거나 물어 줄 돈은 어디에서 생겼고, 더 쌓아야 합니까?' : '되돌린 까닭은 무엇입니까?')], [/외화|외환|환율|환산/, d => (d < 0 ? '환율이 다시 움직이면 다음 분기에 얼마나 되돌아오고, 얼마나 막아 두었습니까?' : '환율이 되돌아가면 다음 분기에 이 이익은 얼마나 없어집니까?')], [/손상/, d => (d < 0 ? '남은 장부 값에서 더 깎을 것이 있습니까?' : '되돌린 까닭은 무엇이고, 다음 분기에도 있습니까?')], [/처분|매각|판 손실|팔아/, d => (d > 0 ? '받은 돈은 어디에 씁니까? 더 팔 것이 남아 있습니까?' : '손해를 보고 판 까닭은 무엇이고, 더 팔 것이 남아 있습니까?')], [/파생|평가|공정가치|값이/, () => '실제로 오간 돈은 얼마이고, 다음 분기에 되돌아올 수 있는 몫은 얼마입니까?'], [/이자/, d => (d < 0 ? '이자를 줄이려고 먼저 갚을 빚은 무엇입니까?' : '이 이자는 다음 분기에도 이만큼 들어옵니까?')], [/지분법|관계기업|공동기업/, d => (d < 0 ? '손실이 난 관계회사에 돈을 더 넣어야 합니까?' : '이 이익 가운데 배당처럼 현금으로 들어온 것은 얼마입니까?')], [/법인세|세금/, d => (d < 0 ? '이번에만 잡힌 세금이 있습니까, 다음 분기에도 이 비율입니까?' : '돌려받은 세금입니까, 앞으로 깎을 세금을 미리 잡은 것입니까?')], [/중단/, () => '접은 사업에서 앞으로 더 나올 손익이 있습니까?']];
const BACK = '상반기에 잡은 이익을 되돌린 것입니까? 다음 분기에 더 되돌릴 것이 있습니까?';
export const itemAsk = (n, d) => (d < 0 && /(수익|이익)(-기타)?$/.test(n) && !/^잡/.test(n) ? BACK : null) || ITEM.find(([r]) => r.test(n))?.[1](d, n) || (d < 0 ? '이 가운데 실제로 나간 현금은 얼마이고, 다음 분기에도 이만큼 나갑니까?' : '이 가운데 실제로 들어온 현금은 얼마이고, 다음 분기에도 들어옵니까?');
/* 그 줄 안에서 가장 큰 항목: 상황 장부에서 석 달 값이 합계와 맞은 것만 */
const inside = (J, n, d, v) => (J?.where || []).filter(z => z.of === 'ni' && z.per === '석달' && z.cur != null && z.cur * d > 0 && / 가운데 /.test(z.k) && (z.k.split(' 가운데 ')[0].replace(/\(.*?\)/g, '').trim() === n || n === null)).map(z => [z.k.replace(/^.* 가운데 /, '').replace(/\(.*?\)/g, '').trim(), Math.abs(z.cur), Math.abs(z.prev ?? 0)]).filter(z => z[0].length > 1 && z[0].length <= 18 && !/^(기타|잡)/.test(z[0]) && z[1] >= v * .5 && z[1] <= v * 1.3).sort((a, b) => b[1] - a[1])[0] || null;

const payAsk = (n, z) => (/급여|상여|인건비|임금/.test(n) ? '사람을 늘린 것입니까, 이번에만 준 상여가 들어 있습니까?' : /대손/.test(n) ? '못 받게 된 곳은 어디이고, 더 쌓아야 합니까?' : /연구|개발/.test(n) ? `어느 개발에 쓴 돈이고, ${z}` : /상각/.test(n) ? '새로 들인 설비나 권리는 무엇이고, 이 비용은 앞으로도 이만큼입니까?' : `어디에 쓴 돈이고, ${z}`);
function numbers(ctx, put) {
  const made = new Set(), add = o => { made.add(o.k); put(o); };
  const {P, t, D, LQ, f, X, soft, bank, mixed, B, A, J, Z, bad} = ctx, F = c => LQ === '2026Q3' && !!Z?.f?.includes(c), at = n => D[back(LQ, n)] || {}, q = at(0), y = at(4), p = (LQ === '2026Q3' && prevOf?.(P, t, D, LQ, back(LQ, 1))) || at(1), odd = k => oddAt(D, k, LQ), out = !!Z?.f?.includes('o');
  const S = (k, n = 0) => ltm(P, t, D, back(LQ, n), k);   // 표가 비운 최근 1년 값은 질문도 말하지 않는다
  /* 석 달 현금흐름은 앞 분기를 빼서 셈한 값이다. 세 분기를 더해 보고서의 1~9월 누적과 5% 안에서 맞을 때만 쓴다 */
  const nine = (i, k) => { if (LQ !== '2026Q3') return true; const n = Z?.n?.[i], a = [0, 1, 2].map(j => at(j)[k]); if (n == null || a.some(v => v == null)) return false; const s = a.reduce((x, v) => x + v, 0); return Math.abs(s - n) <= Math.max(1, Math.abs(n) * .05); }, cfo9 = nine(0, 'cfo'), cap9 = nine(2, 'capex');
  /* 1년 전과 견준 늘고 준 것이 몇 분기 이어졌나. 기준이 바뀐 회사는 세지 않는다 */
  const yoyRun = (k, up) => { if (mixed) return 0; let n = 0; while (n < 40) { const a = at(n)[k], b = at(n + 4)[k]; if (a == null || b == null || !(b > 0) || !(up ? a > b * 1.01 : a < b * .99)) break; n++; } return n; };
  const stepRun = k => { let n = 0; while (n < 11 && at(n)[k] != null && at(n + 1)[k] != null && at(n)[k] > at(n + 1)[k]) n++; return n; };
  const h = Object.keys(D).filter(z => z <= LQ), own = z => z !== '판매가격' && z !== '원가' && z !== '고정비';   // 이 회사 보고서에서 확인한 업종 말인가
  const M = !soft && F('t') ? topMat(f) : null, LAB = /신약|바이오/.test(ctx.near);
  /* 매출에 투자한 회사의 이익이 들거나 금융 자회사가 큰 곳은 매출과 이익률의 뜻이 다르다 */
  if (!bank && !F('e') && !F('b') && q.rev > 0 && y.rev > 0 && q.op != null && y.op != null && q.opm != null && y.opm != null) {
    const g = (q.rev / y.rev - 1) * 100, dm = q.opm - y.opm, ok = q.cogs > 0 && y.cogs > 0 && q.sga > 0 && y.sga > 0 && Math.abs((q.rev - q.cogs - q.sga - q.op) / q.rev - (y.rev - y.cogs - y.sga - y.op) / y.rev) <= .006, cr = ok ? [q.cogs / q.rev * 100, y.cogs / y.rev * 100] : null, sr = ok ? [q.sga / q.rev * 100, y.sga / y.rev * 100] : null, dc = ok ? cr[1] - cr[0] : 0, ds = ok ? sr[1] - sr[0] : 0, main = !ok ? null : Math.abs(ds) > Math.abs(dc) ? 's' : 'c', top = main === 's' ? ds : dc, fits = main && top * dm > 0 && Math.abs(top) >= Math.abs(dm) * .4;
    const rev = Math.abs(g) < 1 ? '매출은 1년 전과 거의 같습니다.' : `매출은 ${Math.abs(g) >= 30 ? `1년 전 ${W(y.rev)}에서 ${ro(W(q.rev))}` : `1년 전보다 ${P1(Math.abs(g))}`} ${g > 0 ? '늘었습니다' : '줄었습니다'}.`;
    const EV = [['매출', W(q.rev), W(y.rev), 'rev'], ['영업이익', W(q.op), W(y.op), 'op'], ['영업이익률', P1(q.opm), P1(y.opm), 'opm'], ...(main === 's' ? [['판매비와 관리비', W(q.sga), W(y.sga), 'sga']] : main === 'c' ? [['매출원가율', P1(cr[0]), P1(cr[1]), 'cogs']] : [])];
    /* 판매비와 관리비 안에서 가장 크게 움직인 항목. 분기보고서 주석에서 읽은 것(ask 의 e) */
    const dsga = ok ? q.sga - y.sga : 0, it = LQ === '2026Q3' && Math.abs(dsga) > 1 ? (A?.e || []).filter(e => e[0] === 'sga' && e[2] >= 0 && e[3] > 0 && e[1].length <= 14 && !/합 ?계|총계|소계|기타|판매비|관리비|퇴직|주식보상/.test(e[1]) && (e[2] - e[3]) * dsga > 0 && Math.abs(e[2] - e[3]) >= Math.abs(dsga) * .3).sort((a, b) => Math.abs(b[2] - b[3]) - Math.abs(a[2] - a[3]))[0] || (Z?.i?.[3] === '판매비와 관리비' && Math.abs(Z.i[1] - Z.i[2]) >= Math.abs(dsga) * .3 && (Z.i[1] - Z.i[2]) * dsga > 0 ? ['sga', ...Z.i] : null) : null, itS = it ? `그 안에서는 ${iga(it[1].replace(/\(.*?\)/g, '').trim())} ${W(it[3])}에서 ${ro(W(it[2]))} 가장 많이 ${it[2] > it[3] ? '늘었습니다' : '줄었습니다'}.` : '';
    /* 무엇 때문인지 묻는 말. 이 회사 보고서에 있는 물건 이름이 있을 때만 값을 묻고, 아니면 묻지 않는다(null) */
    const why = () => {
      const up = dm > 0; if (!fits) return null;
      if (main === 'c') {
        const s = `매출 100원에 드는 매출원가는 ${cr[1].toFixed(1)}원에서 ${cr[0].toFixed(1)}원이 됐습니다.`, fix = !out && !soft && X.x !== '고정비' ? X.x : '고정비';
        if (M && !M.many && !out && Math.abs(g) < 25) return [`${s} 지난해 사 온 재료의 ${pc(M.p)}가 ${M.nm}입니다.`, up ? `${M.nm} 값이 내린 덕입니까, ${iga(X.p)} 오른 덕입니까?` : `${M.nm} 값이 오른 것입니까, ${iga(X.p)} 내린 것입니까?`, ['buy']];
        if (PROJ.test(P.co[t][2])) return Math.abs(dc) < 3 ? null : [s, up ? '원가율이 높던 현장이 끝난 것입니까, 공사비를 올려 받은 것입니까?' : '원가율이 높은 현장은 어디이고, 앞으로 들 돈까지 미리 잡은 것입니까?'];
        if (Math.abs(g) >= 10 && g * dm > 0 && !out && (Math.abs(dc) <= Math.abs(g) * .3 || g <= -25)) return [s, up ? `많이 팔아 ${iga(fix)} 나뉜 몫은 얼마이고, 매출이 줄면 원가율은 어디까지 되돌아갑니까?` : `${eul(fix)} 매출이 줄어든 만큼 줄일 수 있습니까, 매출이 돌아와야 풀립니까?`];
        if (!own(X.p) || !own(X.c)) return Math.abs(dm) < 5 || M ? null : [s, up ? (g < -3 ? '덜 남는 일을 줄인 것입니까, 드는 돈을 줄인 것입니까?' : '많이 남는 제품이 더 팔린 것입니까, 드는 돈을 줄인 것입니까?') : g > 10 ? '더 팔았는데도 원가가 더 빨리 늘었습니다. 새로 시작한 일의 첫 비용입니까, 덜 남는 매출이 늘어난 것입니까?' : '덜 남는 매출이 늘어난 것입니까, 한 번 든 비용이 원가에 들어 있습니까?'];
        if (up) return [s, g < -3 ? `덜 남는 일을 줄인 것입니까, ${iga(X.c)} 내린 것입니까?` : `${iga(X.p)} 오른 것입니까, ${iga(X.c)} 내린 것입니까?`];
        return [s, g > 10 ? `더 팔았는데도 원가가 더 빨리 늘었습니다. ${iga(X.c)} 오른 것입니까, ${eul(X.p)} 낮춘 것입니까?` : `${iga(X.p)} 내린 것입니까, ${iga(X.c)} 오른 것입니까?`];
      }
      const k = q.sga / y.sga - 1, s = Math.abs(k) < .03 ? `판매비와 관리비는 ${ro(W(q.sga))} 1년 전과 거의 같습니다.` : `판매비와 관리비는 ${W(y.sga)}에서 ${ro(W(q.sga))} ${k > 0 ? '늘었습니다' : '줄었습니다'}.`;
      if (up) return k > .03 ? null : k < -.03 ? (it ? [`${s} ${itS}`, /대손/.test(it[1]) ? '다시 받게 된 돈은 어디에서 났고, 한 번뿐입니까?' : '계속 이만큼만 쓸 수 있습니까, 다음 분기로 미룬 비용이 있습니까?', ['sga']] : null) : g > 5 ? [s, '매출이 얼마까지 늘어도 이 비용을 더 늘리지 않을 수 있습니까?', ['sga']] : null;
      return k > .03 && it ? [`${s} ${itS}`, payAsk(it[1], '다음 분기에도 이만큼 나갑니까?'), ['sga']] : null;
    };
    /* 비용 항목 하나가 이익이 움직인 것의 40% 넘게를 말해 주면 그것을 묻는다 */
    const cost = () => { const z = LQ === '2026Q3' ? Z?.i : null, c = z && z[1] - z[2]; if (!z || c * (q.op - y.op) >= 0 || Math.abs(c) < Math.abs(q.op - y.op) * .4) return null; return [`${z[3]} 안에서는 ${iga(z[0])} ${W(z[2])}에서 ${ro(W(z[1]))} 가장 많이 ${c > 0 ? '늘었습니다' : '줄었습니다'}.`, c > 0 ? payAsk(z[0], '다음 분기에도 이만큼 나갑니까?') : '계속 이만큼만 쓸 수 있습니까, 다음 분기로 미룬 비용이 있습니까?', ['sga']]; };
    const side = Math.abs(q.opm) < 100 && Math.abs(y.opm) < 100, turn = q.op < 0 !== y.op < 0 && Math.min(Math.abs(q.op), Math.abs(y.op)) >= .05, cross = !turn && y.op > 0 && ((g >= 5 && q.op < y.op * .9) || (g <= -5 && q.op > y.op * 1.1)), N = ['이 가운데 한 번뿐인 비용이나 이익은 얼마입니까?', g > 0 ? '다음 분기에도 이 이익률이 이어집니까?' : '매출이 다시 늘어도 이 이익률이 이어집니까?'];
    /* 올해 사들인 회사가 매출에 섞였으면 그것부터. 본사만의 매출은 그만큼 늘지 않은 곳만 이름이 있다 */
    if (LQ === '2026Q3' && Z?.m && g >= 10) add({k: 'mna', tp: ['profit', 'rev', 'inv', 'ar', 'sga'], g: '매출', who: CFO, w: 6, ...(turn && Math.max(Math.abs(q.op), Math.abs(y.op)) >= 5 ? {sec: 'big', big: 18} : {}), q: `${turn && Math.max(Math.abs(q.op), Math.abs(y.op)) >= 5 ? `1년 전에는 ${y.op < 0 ? '영업손실' : '영업이익'} ${W(Math.abs(y.op))}이었는데 이번에는 ${q.op < 0 ? '영업손실' : '영업이익'} ${W(Math.abs(q.op))}입니다. ` : ''}${rev} 올해 ${Z.m[0]}${Z.m[1] > 1 ? ' 같은 회사를' : bat(Z.m[0]) ? '을' : '를'} 새로 자회사로 넣었습니다. 새로 들어온 회사의 몫을 빼면 매출과 영업이익은 얼마나 늘었습니까?`, ev: EV, n: ['사들인 값과 장부 값의 차이는 얼마이고, 깎을 위험은 없습니까?'], sp: 'rev'});
    else if (turn && (Math.abs(q.op) >= 5 || Math.abs(y.op) >= 5 || side && Math.abs(dm) >= 2)) { const w = cost() || (F('m') ? null : why()), [s, z, u = []] = w || ['', LAB && X.u.some(z => /기술료/.test(z)) ? (q.op >= 0 ? '이번에 들어온 기술료는 얼마이고, 다음 기술료는 언제 들어옵니까?' : '다음 기술료는 언제 들어오고, 그때까지 쓸 돈은 얼마입니까?') : q.op >= 0 ? (g >= 50 ? '늘어난 매출은 앞으로도 되풀이됩니까, 한 번에 몰려 들어온 것입니까?' : '이 이익에 한 번뿐인 것이 들어 있습니까? 다음 분기에도 흑자입니까?') : g <= -25 ? '줄어든 매출은 언제 돌아옵니까? 돌아오지 않으면 비용은 얼마나 줄입니까?' : '한 번뿐인 비용은 얼마이고, 흑자가 되려면 분기 매출이 얼마여야 합니까?'], up = q.op >= 0; add({k: 'opm', sec: 'big', big: 18, tp: ['profit', ...u], g: '이익', who: CFO, w: 5 + odd('opm') / 2, q: `1년 전에는 ${up ? '영업손실' : '영업이익'} ${W(Math.abs(y.op))}이었는데 이번에는 ${up ? '영업이익' : '영업손실'} ${W(Math.abs(q.op))}입니다. ${rev} ${s} ${p.op != null && p.op < 0 === q.op < 0 && Math.abs(q.op) < Math.abs(p.op) * .8 && !up ? `앞 분기 영업손실 ${W(-p.op)}보다는 작아졌습니다. ${z}` : z}`, ev: EV, n: up ? ['이 가운데 한 번뿐인 비용이나 이익은 얼마입니까?'] : ['언제 다시 흑자가 됩니까?'], sp: 'op'}); }
    else if (cross && !F('m')) { const w = cost() || why(); if (w) add({k: 'cross', tp: ['profit', ...(w[2] || [])], g: '이익', who: CFO, w: 6 + Math.abs(g) / 20, q: `매출은 1년 전보다 ${P1(Math.abs(g))} ${g > 0 ? '늘었는데' : '줄었는데'} 영업이익은 ${W(y.op)}에서 ${ro(W(q.op))} ${q.op < y.op ? '줄었습니다' : '늘었습니다'}. ${w[0]} ${w[1]}`, ev: EV, n: N, sp: 'opm'}); }
    else if (!turn && q.op < 0 === y.op < 0 && !F('m') && side && Math.abs(dm) >= 2 && !(q.op < 0 && LAB)) {
      const w = cost() || why(), loss = q.op < 0, a = Math.abs(y.opm), b = Math.abs(q.opm);
      if (w) add({k: 'opm', tp: ['profit', ...(w[2] || [])], g: '이익', who: CFO, w: 3 + odd('opm') + Math.min(3, Math.abs(dm) / 6), q: `${loss ? `영업손실률이 1년 전 ${P1(a)}에서 ${ro(P1(b))} ${b > a ? '커졌습니다' : '작아졌습니다'}` : `영업이익률이 1년 전 ${P1(y.opm)}에서 ${ro(P1(q.opm))} ${dm > 0 ? '올랐습니다' : '내렸습니다'}`}. ${rev} ${w[0]} ${w[1]}`, ev: EV, n: N, sp: 'opm'});
    }
    /* 가장 많은 이익: 이익률 질문이 없을 때만 */
    else if (!turn && !F('m') && !bad) { const a = h.map(z => D[z]?.op).filter(v => v != null); if (!mixed && a.length >= 12 && q.op > 30 && q.op >= Math.max(...a) && y.op > 0 && q.op > y.op * 1.2) add({k: 'best', tp: ['profit'], g: '이익', who: CEO, w: 3.2, q: `영업이익 ${iga(W(q.op))} 최근 ${a.length}개 분기 가운데 가장 많습니다. ${rev} 이 가운데 다음 분기에는 없을 이익이 얼마입니까?`, ev: EV, n: ['지금 이익률을 지킬 수 있는 까닭은 무엇입니까?'], sp: 'op'}); }
    /* 매출이 여러 분기 이어서 줄 때 */
    const dn = yoyRun('rev', false); if (dn >= 6 && !F('m')) add({k: 'fall', tp: ['rev'], g: '매출', who: CEO, w: 2.7 + Math.min(1.2, dn / 8), q: `매출이 1년 전보다 줄어든 것이 ${dn}개 분기째입니다. 이번 분기는 ${W(y.rev)}에서 ${ro(W(q.rev))} 줄었습니다. ${PROJ.test(P.co[t][2]) ? '새로 딴 일이 줄어든 것입니까, 하던 일이 늦어진 것입니까?' : '줄어든 자리를 채울 새 매출은 무엇이고, 언제부터 들어옵니까?'}`, ev: [['매출', W(q.rev), W(y.rev), 'rev']], n: ['어느 분기에 바닥을 지난다고 봅니까?'], sp: 'rev'});
    if (ok && it && !F('m') && dsga >= 10 && q.sga / y.sga - 1 > Math.max(.2, g / 100 + .15) && main !== 's') add({k: 'sgaup', tp: ['sga'], g: '비용', who: CFO, w: 2.4, q: `판매비와 관리비가 1년 전 ${W(y.sga)}에서 ${ro(W(q.sga))} ${P1((q.sga / y.sga - 1) * 100)} 늘었습니다. ${rev} ${itS} ${payAsk(it[1], '언제 매출로 돌아옵니까?')}`, ev: [['판매비와 관리비', W(q.sga), W(y.sga), 'sga'], ['매출', W(q.rev), W(y.rev), 'rev']], n: ['이 가운데 한 번뿐인 것은 얼마입니까?'], sp: 'sga'});
    { let n = 0; while (n < 40 && at(n).op < 0) n++; const far = q.op < -q.rev * .6; if (n >= 4 && (!far || LAB)) add({k: 'lossrun', tp: ['loss'], g: '이익', who: CEO, w: 2.6 + Math.min(1, n / 12), q: `영업손실이 ${n}개 분기째 이어졌습니다. ${S('op') < 0 ? `최근 1년을 더하면 ${W(-S('op'))}입니다. ` : ''}${far ? '해마다 들어오는 매출로 이 비용을 댈 수 있는 때는 언제로 봅니까?' : `이번 분기 매출은 ${W(q.rev)}입니다. 흑자가 되려면 분기 매출이 얼마여야 합니까?`}`, ev: [...(S('op') < 0 ? [['영업손실, 최근 1년', W(-S('op')), '', 'op']] : []), ['영업손실, 이번 분기', W(-q.op), '', 'op'], ['매출, 이번 분기', W(q.rev), '', 'rev']], n: ['비용을 줄여 흑자를 앞당길 계획이 있습니까?'], sp: 'op'}); }
  }
  /* 이익이 두 배 넘게 뛰거나 반으로 줄었는데 위에서 아무것도 묻지 못한 곳(코칩). 흑자와 적자가 바뀐 곳은 매출의 뜻이 다른 회사도 묻는다 */
  const niF = q.ni != null && y.ni != null && q.ni < 0 !== y.ni < 0; if ((!bank || !niF && q.op < 0 !== y.op < 0) && q.op != null && y.op != null && !['mna', 'opm', 'cross', 'best'].some(k => made.has(k)) && (Math.abs(q.op) >= 5 || Math.abs(y.op) >= 5)) {
    const g = !bank && q.rev > 0 && y.rev > 0 && !F('e') && !F('b') ? (q.rev / y.rev - 1) * 100 : null, rev = g == null || Math.abs(g) >= 300 ? '' : Math.abs(g) < 1 ? '매출은 1년 전과 거의 같습니다.' : `매출은 ${Math.abs(g) >= 30 ? `1년 전 ${W(y.rev)}에서 ${ro(W(q.rev))}` : `1년 전보다 ${P1(Math.abs(g))}`} ${g > 0 ? '늘었습니다' : '줄었습니다'}.`, up = q.op > y.op, k = y.op > 0 && q.op > 0 ? q.op / y.op : null, EV = [['영업이익', W(q.op), W(y.op), 'op'], ...(g != null ? [['매출', W(q.rev), W(y.rev), 'rev']] : [])], z = up ? (g >= 30 ? '늘어난 매출은 앞으로도 되풀이됩니까, 한 번에 몰려 들어온 것입니까?' : '이 이익에 한 번뿐인 것이 들어 있습니까? 다음 분기에도 이만큼 납니까?') : g <= -15 ? '줄어든 매출은 언제 돌아옵니까? 돌아오지 않으면 비용은 얼마나 줄입니까?' : '한 번뿐인 비용은 얼마이고, 이익은 언제 돌아옵니까?';
    if (q.op < 0 !== y.op < 0) add({k: 'opturn', sec: 'big', big: 18, tp: ['profit'], g: '이익', who: CFO, w: 7, q: `1년 전에는 ${y.op < 0 ? '영업손실' : '영업이익'} ${W(Math.abs(y.op))}이었는데 이번에는 ${q.op < 0 ? '영업손실' : '영업이익'} ${W(Math.abs(q.op))}입니다. ${rev} ${z}`, ev: EV, n: [], sp: 'op'});
    else if (k && (k >= 2 || k <= .5)) add({k: 'leap', ...(k >= 3 || k <= 1 / 3 ? {sec: 'big', big: 13.8} : {}), tp: ['profit'], g: '이익', who: CFO, w: 5, q: `영업이익이 1년 전 ${W(y.op)}에서 ${ro(W(q.op))} ${up ? '늘었습니다' : '줄었습니다'}. ${rev} ${z}`, ev: EV, n: ['이 가운데 한 번뿐인 비용이나 이익은 얼마입니까?'], sp: 'op'});
  }
  /* 순이익이 흑자와 적자를 오간 곳. 영업이익은 그대로인데 아래에서 뒤집힌 것이다 */
  const flip = q.ni != null && y.ni != null && q.ni < 0 !== y.ni < 0 && (Math.abs(q.ni) >= 5 || Math.abs(y.ni) >= 5) && !(q.op != null && y.op != null && q.op < 0 !== y.op < 0 && Math.max(Math.abs(q.op), Math.abs(y.op)) >= 5 && Math.min(Math.abs(q.op), Math.abs(y.op)) >= .05); ctx.flip = flip ? `1년 전에는 순${y.ni < 0 ? '손실' : '이익'} ${W(Math.abs(y.ni))}이었는데 이번에는 순${q.ni < 0 ? '손실' : '이익'} ${W(Math.abs(q.ni))}입니다.` : null;
  /* 영업이익 아래: 순이익이 크게 다르고, 그 까닭이 되는 줄을 손익계산서에서 더해서 맞춰 본 회사만 묻는다. 줄을 모르면 묻지 않는다 */
  if (q.op != null && q.ni != null) {
    const d = q.ni - q.op, base = Math.max(Math.abs(q.op), 1), far = q.op >= 10 ? q.ni < q.op * .35 || q.ni > q.op * 1.25 : Math.abs(d) > Math.max(10, base * .4), nm = v => (v < 0 ? `손실 ${W(-v)}` : `이익 ${W(v)}`);
    const z = LQ === '2026Q3' && B?.b?.length && Math.abs(B.b.reduce((s, z) => s + z[1], 0) - d) <= Math.max(2, Math.abs(d) * .02) ? [...B.b].filter(z => z[1] * d > 0).sort((a, b) => Math.abs(b[1]) - Math.abs(a[1]))[0] : null, big = z && Math.abs(z[1]) >= Math.abs(d) * .4 ? z : null;
    /* 그 줄 안의 항목을 모르면, 매출에 견줘 큰 것만 묻는다 */
    if (far && Math.abs(d) >= 5 && big && (flip || ['법인세', '중단영업', '지분법과 관계기업'].includes(big[0]) || Z?.s?.[2] === big[0] || inside(J, null, d, Math.abs(big[1])) || Math.abs(d) >= Math.max(50, (q.rev || 0) * .1, base))) {
      const v = Math.abs(big[1]), was = Math.abs(big[2]) < v * .03 ? '1년 전에는 거의 없던 몫입니다.' : `1년 전에는 ${big[2] < 0 ? '깎은' : '더한'} 돈이 ${W(Math.abs(big[2]))}이었습니다.`, sub = big[0] === '법인세' || big[0] === '중단영업' ? null : (Z?.s?.[2] === big[0] ? Z.s : null) || inside(J, null, d, v), no = B?.no;
      add({k: 'ni', tp: ['ni'], g: '순이익', who: CFO, w: 3.3 + Math.min(3, Math.abs(d) / base), q: `영업${nm(q.op)}, 순${nm(q.ni)}으로 ${W(Math.abs(d))} 차이가 납니다. 그 사이에서 가장 크게 ${d < 0 ? '깎은' : '더한'} 것은 ${big[0]}, ${W(v)}입니다. ${was} ${sub ? `그 안에서는 ${iga(sub[0])} ${ro(W(sub[1]))} 가장 큽니다. ` : ''}${itemAsk(sub ? sub[0] : big[0], d)}`, ev: [['영업이익', W(q.op), y.op != null ? W(y.op) : '', 'op'], ['순이익', W(q.ni), y.ni != null ? W(y.ni) : '', 'ni'], [`${big[0]}${bat(big[0]) ? '이' : '가'} 이익에 준 영향`, W(big[1]), W(big[2])], ...(sub ? [[sub[0], W(sub[1]), typeof sub[2] === 'number' && sub[2] ? W(sub[2]) : '']] : [])], ...(no ? {docs: [['분기보고서 (2026.09)', no]], src: [], file: 0} : {}), n: ['이 가운데 다음 분기에 다시 나올 것은 얼마입니까?'], sp: 'ni'});
    }
  }
  if (flip && !bank) add({k: 'niturn', sec: 'big', big: 17.9, tp: ['ni'], g: '순이익', who: CFO, w: 1, q: `${ctx.flip} ${q.op != null ? `영업${q.op < 0 ? '손실' : '이익'}은 ${W(Math.abs(q.op))}입니다. ` : ''}${q.ni < 0 && q.op < 0 ? '1년 전의 순이익은 무엇에서 났고, 이번에 왜 없어졌습니까?' : q.ni < 0 ? '영업이익 아래에서 무엇이 빠졌고, 다음 분기에도 빠집니까?' : '영업이익 아래에서 무엇이 더해졌고, 다음 분기에도 들어옵니까?'}`, ev: [['순이익', W(q.ni), W(y.ni), 'ni'], ...(q.op != null ? [['영업이익', W(q.op), y.op != null ? W(y.op) : '', 'op']] : [])], n: ['이 가운데 한 번뿐인 것은 얼마입니까?'], sp: 'ni'});
  if (!bank && q.rev > 0 && y.rev > 0) {
    const g = (q.rev / y.rev - 1) * 100, o4 = S('op'), c4 = cfo9 ? S('cfo') : null, x4 = cap9 ? S('capex') : null, xp = S('capex', 4), r4 = S('rev'), f4 = cfo9 && cap9 ? S('fcf') : null, money = F('b') || FIN.test(P.co[t][2]) || y.debt > 600 || thin(y) === '0';   // 금융 자회사가 큰 회사는 현금흐름과 빚의 뜻이 다르다
    /* 바로 쓸 돈: 단기 금융상품까지 더한 것. 어디에 든 돈인지 모르는 줄이 크면(k) 현금이 모자란다는 물음을 내지 않는다 */
    const c2 = LQ === '2026Q3' ? Z?.c?.[0] : null, more = c2 != null && q.cash > 0 && c2 > q.cash * 1.1, hold = more ? c2 : q.cash, holdN = more ? '가진 현금과 단기 금융상품은' : '가진 현금은', murky = LQ === '2026Q3' && (!Z?.c || F('k'));
    /* 이익은 났는데 현금이 안 들어온 것. 재고와 매출채권 어느 쪽인지 말할 수 있을 때만 */
    if (!money && o4 > 50 && c4 != null && c4 < o4 * .4) {
      const a = q.inv > 0 && y.inv > 0 ? q.inv - y.inv : 0, b = !F('a') && q.ar > 0 && y.ar > 0 ? q.ar - y.ar : 0, lack = o4 - c4, inv = a >= b && a > lack * .3, ar = !inv && b > lack * .3;
      if (inv || ar) add({k: 'cash', tp: ['cash', inv ? 'inv' : 'ar'], g: '현금과 투자', who: CFO, w: 4 + Math.min(2, lack / o4), q: `최근 1년 영업이익은 ${W(o4)}인데 영업으로 ${c4 < 0 ? `오히려 현금 ${iga(W(-c4))} 나갔습니다` : `들어온 현금은 ${W(c4)}입니다`}. ${inv ? `1년 사이 재고가 ${W(a)} 늘었습니다. ${X.s}에 묶인 돈은 언제 현금으로 바뀝니까?` : `1년 사이 매출채권이 ${W(b)} 늘었습니다. ${X.a}에서 언제까지 받기로 했습니까?`}`, ev: [['영업이익, 최근 1년', W(o4), '', 'op'], ['영업현금흐름, 최근 1년', W(c4), '', 'cfo'], ...(q.inv > 0 ? [['재고자산', W(q.inv), y.inv > 0 ? W(y.inv) : '', 'inv']] : []), ...(q.ar > 0 ? [['매출채권', W(q.ar), y.ar > 0 ? W(y.ar) : '', 'ar']] : [])], n: ['올해 안에 풀리는 돈은 얼마입니까?'], sp: 'cfo'});
    }
    if (!F('m') && !F('e') && q.inv >= 20 && y.inv > 0 && q.invd != null && y.invd != null && q.invd - y.invd >= 12 && q.invd < 500 && q.invd / y.invd > 1.2) {
      const run = stepRun('inv'), up = q.inv > y.inv * 1.005, dn = q.inv < y.inv * .995;
      add({k: 'invd', tp: ['inv'], g: '재고와 외상', who: CFO, w: 2.5 + odd('invd') + (g < 0 ? 1.5 : 0), q: `재고 일수가 1년 전 ${D0(y.invd)}에서 ${ro(D0(q.invd))} 길어졌습니다. 재고는 ${up ? `${W(q.inv - y.inv)} 늘어 ${W(q.inv)}입니다` : dn ? `${W(y.inv - q.inv)} 줄었지만 파는 속도가 더 많이 느려졌습니다` : '1년 전과 거의 같은데 파는 속도가 느려졌습니다'}. ${up && run >= 3 ? `재고가 ${run}개 분기 이어서 늘었습니다. ${eul(X.s)} 언제부터 줄일 계획입니까?` : g < 0 ? (up ? `${X.s} 가운데 ${/식품|음료|화장품|의류|가죽|소매|쇼핑|가구|가전|의약|의료|상사|농약/.test(ctx.near) ? '오래돼 값을 깎아야 할 것은 얼마입니까?' : '살 곳이 정해지지 않은 것은 얼마입니까?'}` : `${eul(X.s)} 더 줄여야 합니까?`) : g > 15 ? `늘어난 ${eun(X.s)} 이미 주문을 받은 것입니까, 미리 만들어 둔 것입니까?` : `${eul(X.s)} 미리 늘려 둔 까닭이 있습니까?`}`, ev: [['재고 일수', D0(q.invd), D0(y.invd), 'invd'], ['재고자산', W(q.inv), W(y.inv), 'inv'], ['매출', W(q.rev), W(y.rev), 'rev']], n: ['값을 깎아 적어야 할 재고가 있습니까?'], sp: 'invd'});
    }
    /* 외상: 앞 분기와 견준 모양을 그대로 말한다. 매출채권 줄에 대여금 같은 다른 받을 돈이 섞인 회사는 묻지 않는다 */
    if (!F('a') && !F('m') && !F('e') && q.ar >= 20 && y.ar > 0 && q.ard != null && y.ard != null && q.ard - y.ard >= 12 && q.ard / y.ard > 1.2 && q.ard < 600) {
      const a = [4, 3, 2, 1, 0].map(n => at(n).ard), full = a.every(v => v != null), r = a.map(v => (v == null ? null : Math.round(v))), step = full && r.every((v, i) => !i || v > r[i - 1]), l = r[3], n0 = r[4], jump = l != null && n0 - l > (n0 - r[0]) * .6;
      const shape = step ? '네 분기 이어서 길어졌습니다.' : l == null || l === n0 ? '' : n0 > l ? `앞 분기 ${l}일보다도 길어졌습니다.` : `앞 분기 ${l}일보다는 짧아졌습니다.`;
      const ask = q.ar < y.ar * .995 ? `받을 돈은 ${W(y.ar - q.ar)} 줄었지만 매출이 더 빨리 줄었습니다. 남은 매출채권 가운데 받기로 한 날이 지난 것은 얼마입니까?` : `${q.ar > y.ar * 1.005 ? `받을 돈은 ${W(q.ar - y.ar)} 늘어 ${W(q.ar)}입니다. ` : ''}${step ? `${X.a}에게 돈 받는 날을 늦춰 준 것입니까?` : jump ? `분기 끝에 ${ro(X.a)} 몰아 나간 매출이 있습니까?` : n0 < (l ?? 0) ? `1년 전 수준인 ${r[0]}일로 돌아오는 때는 언제입니까?` : `${X.a} 가운데 돈을 늦게 주는 곳이 늘었습니까?`}`;
      add({k: 'ard', tp: ['ar'], g: '재고와 외상', who: CFO, w: 2 + odd('ard'), q: `${soft ? '매출을 올리고' : '물건을 팔고'} 돈을 받기까지 1년 전에는 ${r[0]}일이 걸렸는데 지금은 ${n0}일입니다. ${shape} ${ask}`, ev: [['외상 일수', D0(q.ard), D0(y.ard), 'ard'], ...(l != null ? [['외상 일수, 앞 분기', `${l}일`, '', 'ard']] : []), ['매출채권', W(q.ar), W(y.ar), 'ar']], n: ['그 뒤로 받은 돈은 얼마입니까?'], sp: 'ard'});
    }
    if (x4 > 30 && xp > 0 && r4 > 0 && x4 > xp * 1.5 && x4 / r4 > .04) { const v = ctx.inv; add({k: 'capex', tp: ['capex', ...(v ? ['iv' + v.no] : [])], g: '현금과 투자', who: CEO, w: 3 + Math.min(2, x4 / xp / 2), q: `최근 1년 설비투자는 ${ro(W(x4))} 그 앞 1년 ${W(xp)}보다 크게 늘었습니다. ${v ? `공시한 투자 가운데 가장 큰 것은 ${called(v.n)}, ${W(v.a / 1e8)}입니다. 여기에 지금까지 얼마를 썼습니까?` : c4 > 0 && x4 > c4 ? `같은 기간 영업으로 번 현금 ${W(c4)}보다 많습니다. 모자란 돈은 빌린 것입니까, 가진 현금을 쓴 것입니까?` : '내년에도 이만큼 씁니까, 이번에 큰 투자가 끝난 것입니까?'}`, ev: [['설비투자, 최근 1년', W(x4), W(xp), 'capex'], ...(c4 == null ? [] : [['영업현금흐름, 최근 1년', W(c4), '', 'cfo']])], n: ['다 지으면 해마다 감가상각비가 얼마나 늘어납니까?'], sp: 'capex'}); }
    else if (!bad && xp > 100 && r4 > 0 && x4 != null && x4 >= 0 && x4 < xp * .45 && xp / r4 > .05) add({k: 'capcut', tp: ['capex'], g: '현금과 투자', who: CEO, w: 2.3, q: `최근 1년 설비투자는 ${ro(W(x4))} 그 앞 1년 ${W(xp)}의 절반도 되지 않습니다. 계획한 투자가 끝난 것입니까, 미룬 것입니까?`, ev: [['설비투자, 최근 1년', W(x4), W(xp), 'capex']], n: ['내년에는 어디에 얼마를 씁니까?'], sp: 'capex'});
    if (!murky && o4 < 0 && f4 < 0 && hold > 0) { const n = hold / (-f4 / 4); if (n < 12) add({k: 'run', tp: ['cash', 'fund'], g: '현금과 투자', who: CFO, w: 5 + (n < 6 ? 2 : 0), q: `최근 1년에 번 현금보다 ${iga(W(-f4))} 더 나갔고 ${holdN} ${W(hold)}입니다. 이 속도면 ${n < 1.5 ? '한 분기 남짓' : `${Math.floor(n)}개 분기`} 쓸 돈입니다. ${LAB || r4 < 300 ? (n < 5 ? '다음 돈은 언제 어떻게 마련합니까?' : '이 돈이 떨어지기 전에 어떤 결과를 내야 다음 돈을 모을 수 있습니까?') : '돈을 더 빌립니까, 투자를 줄입니까?'}`, ev: [['쓰고 남은 현금, 최근 1년', W(f4), '', 'fcf'], [more ? '가진 현금과 단기 금융상품' : '가진 현금', W(hold), more ? '' : y.cash > 0 ? W(y.cash) : '', 'cash'], ['영업이익, 최근 1년', W(o4), '', 'op']], n: ['주식을 새로 낼 계획이 있습니까?', '먼저 줄일 수 있는 비용은 무엇입니까?'], sp: 'cash'}); }
    if (!money && q.debt != null && y.debt != null && y.debt > 0 && q.debt - y.debt >= 25 && q.debt > 80 && q.debt < 3000 && q.liab != null && y.liab != null) { const less = q.eq != null && y.eq != null && q.eq < y.eq * .9, G = LQ === '2026Q3' && Z?.g && Z.g[1] - Z.g[2] >= Math.max(20, q.liab * .05) && !/기타/.test(Z.g[0]) ? Z.g : null, Gask = G && (/차입금|사채/.test(G[0]) ? '빌린 돈은 어디에 썼고, 한 해 이자는 얼마나 늘어납니까?' : /계약부채/.test(G[0]) ? '미리 받은 이 돈은 언제 매출로 바뀝니까?' : /매입채무|미지급/.test(G[0]) ? '줄 돈이 늘어난 것은 많이 사들여서입니까, 주는 날을 늦춘 것입니까?' : /파생/.test(G[0]) ? '실제로 갚을 돈입니까, 주식으로 바뀌면 없어질 돈입니까?' : null), los = S('ni');
      if (less && los < 0 || !less && Gask) add({k: 'debt', tp: ['debt'], g: '현금과 투자', who: CFO, w: 2.5 + odd('debt') / 2 + (q.debt > 250 ? 1 : 0), q: `부채비율이 1년 전 ${P1(y.debt)}에서 ${ro(P1(q.debt))} 높아졌습니다. ${less ? `자본이 ${W(y.eq)}에서 ${ro(W(q.eq))} 줄었습니다. 최근 1년 순손실이 ${W(-los)}입니다. 자본을 다시 채울 계획이 있습니까?` : `지난해 말과 견주면 ${iga(G[0])} ${W(G[2])}에서 ${ro(W(G[1]))} 가장 많이 늘었습니다. ${Gask}`}`, ev: [['부채비율', P1(q.debt), P1(y.debt), 'debt'], ['부채총계', W(q.liab), W(y.liab), 'liab'], ...(q.eq != null && y.eq != null ? [['자본총계', W(q.eq), W(y.eq), 'eq']] : [])], n: ['1년 안에 갚을 돈은 얼마입니까?'], sp: 'debt'}); }
    else if (!money && !murky && q.cl > 0 && q.ca > 0 && q.cl > q.ca * 1.1 && q.cl > 50 && !/항공|통신|소매|전력|가스/.test(P.co[t][2])) add({k: 'liqr', tp: ['debt'], g: '현금과 투자', who: CFO, w: 2.3 + Math.min(1, q.cl / q.ca - 1), q: `1년 안에 갚을 유동부채는 ${W(q.cl)}인데 1년 안에 현금이 될 유동자산은 ${W(q.ca)}입니다. ${q.cash > 0 ? `${holdN} ${W(hold)}입니다. ` : ''}만기를 늘리기로 정한 빚이 있습니까?`, ev: [['유동부채', W(q.cl), y.cl > 0 ? W(y.cl) : '', 'cl'], ['유동자산', W(q.ca), y.ca > 0 ? W(y.ca) : '', 'ca']], n: ['올해 갚기로 한 돈은 얼마입니까?'], sp: 'cur'});
    if (!money && !bad && !F('u') && q.op > 0 && r4 > 0 && q.cash > 200 && q.cash > r4 * .5 && o4 > 0 && !ctx.inv) add({k: 'pile', tp: ['cash', 'pile'], g: '현금과 투자', who: CEO, w: 2.2, q: `가진 현금 ${W(q.cash)}은 최근 1년 매출의 ${P1(q.cash / r4 * 100)}입니다. ${y.cash > 0 && q.cash > y.cash * 1.3 ? `1년 전 ${W(y.cash)}보다 늘었습니다. ` : ''}${eul(soft ? '새 사업이나 인수' : '새 설비나 인수')} 위해 모으는 것입니까, 배당과 자기주식을 늘릴 수 있습니까?`, ev: [['가진 현금', W(q.cash), y.cash > 0 ? W(y.cash) : '', 'cash'], ['매출, 최근 1년', W(r4), '', 'rev']], n: ['꼭 남겨 두어야 하는 현금은 얼마입니까?'], sp: 'cash'});
    const G = LQ === '2026Q3' && !bad && !F('e') && !F('b') && vsPlace(P, t, 'opm'), R = G && vsPlace(P, t, 'rev'); if (G && R && G.n >= 10 && R.i <= Math.max(3, R.n * .15) && G.i > G.n * .6 && q.opm < 12) add({k: 'peer', tp: ['peer'], g: '경쟁', who: CEO, w: 3.2 + G.i / G.n, q: `${G.g} ${G.n}곳 가운데 매출은 ${R.i === 1 ? '첫 ' : R.i}번째인데 영업이익률은 ${G.i}번째입니다. 가장 덜 남는 사업은 무엇이고, 줄일 계획이 있습니까?`, ev: [['매출 순서', `${R.n}곳 중 ${R.i}번째`, R.was ? `${R.was}번째` : '', 'rev'], ['영업이익률 순서', `${G.n}곳 중 ${G.i}번째`, G.was ? `${G.was}번째` : '', 'opm']], n: ['이익률이 가장 높은 사업은 무엇입니까?'], sp: 'opm'});
  }
  /* 은행, 보험, 증권: 매출과 원가가 없으니 이익 숫자로 */
  if ((bank || !(q.rev > 0 && y.rev > 0)) && q.ni != null && y.ni != null && Math.max(Math.abs(y.ni), Math.abs(q.ni)) > 5) {
    const d = (q.ni / y.ni - 1) * 100, nn = ctx.near, ask = /은행/.test(nn) ? '이자에서 난 몫과 수수료에서 난 몫 가운데 다음 분기에 줄어들 것은 무엇입니까?' : /보험/.test(nn) ? '보험에서 난 몫과 투자에서 난 몫 가운데 다음 분기에 줄어들 것은 무엇입니까?' : /증권/.test(nn) ? '주식 거래 수수료, 투자은행, 가진 채권과 주식 가운데 어디에서 움직였습니까?' : /투자·신탁/.test(nn) ? (q.ni < 0 ? '투자한 회사의 장부 값이 내린 것입니까, 손해를 보고 판 것입니까?' : '투자한 회사를 판 이익입니까, 장부 값이 오른 것입니까?') : '한 번뿐인 몫은 얼마이고, 배당에는 어떻게 반영합니까?';
    const s = q.ni >= 0 && y.ni > 0 ? `순이익이 1년 전 ${W(y.ni)}에서 ${ro(W(q.ni))} ${Math.abs(d) < 1 ? '거의 그대로입니다' : `${P1(Math.abs(d))} ${d > 0 ? '늘었습니다' : '줄었습니다'}`}.` : `1년 전에는 순${y.ni < 0 ? `손실 ${W(-y.ni)}` : `이익 ${W(y.ni)}`}이었는데 이번에는 순${q.ni < 0 ? `손실 ${W(-q.ni)}` : `이익 ${W(q.ni)}`}입니다.`;
    if (bank && (Math.abs(d) >= 10 || q.ni < 0 !== y.ni < 0)) add({k: 'fin', ...(q.ni < 0 !== y.ni < 0 ? {sec: 'big', big: 18} : {}), tp: ['ni', 'profit'], g: '이익', who: CFO, w: 3, q: `${s} ${p.ni > 0 && q.ni > 0 && Math.abs(q.ni / p.ni - 1) > .1 ? `앞 분기 ${W(p.ni)}보다${q.ni > p.ni === q.ni > y.ni ? '도' : '는'} ${q.ni > p.ni ? '늘었습니다' : '줄었습니다'}. ` : ''}${ask}`, ev: [['순이익', W(q.ni), W(y.ni), 'ni'], ...(q.op != null ? [['영업이익', W(q.op), y.op != null ? W(y.op) : '', 'op']] : [])], n: ['못 받을 돈에 더 쌓을 계획이 있습니까?'], sp: 'ni'});
  }
}

/* ── 사업보고서와 공시에서 나오는 질문 ── */
function filings(ctx, add) {
  const {P, t, D, LQ, f, A, X, soft} = ctx; if (!f) return; const q = D[LQ], y = D[back(LQ, 4)], L = (f.deal || []).map((d, i) => ({...d, i}));
  /* 지난 사업보고서의 가동률과 고객 몫은 올해 보고서에 새 숫자가 있어 묻지 않는다 */
  if (f.r) {
    const sh = shareOf(f); if (sh) { const {i, j, a, b, ya, yb, nm, best} = sh; add({k: 'share', tp: ['share'], g: '경쟁', who: CEO, w: 3.6 + Math.min(2, Math.abs(a - b) / 4), src: ['c', `${i}.${j}`], q: `${nm ? `${nm} ` : ''}시장 점유율이 ${yb} ${pc(b)}에서 ${ya} ${ro(pc(a))} ${a < b ? '내렸습니다' : '올랐습니다'}. ${best ? `같은 기간 ${eun(best[0])} ${Math.abs(best[1]).toFixed(1)}%p ${best[1] > 0 ? '올랐습니다' : '내렸습니다'}. ` : ''}${a < b ? '덜 남는 일을 거른 것입니까, 경쟁에서 밀린 것입니까?' : best && best[1] < 0 ? `${best[0]}에서 넘어온 고객이 있습니까?` : '새로 얻은 고객은 어디입니까?'}`, ev: [['점유율', `${pc(a)} (${ya})`, `${pc(b)} (${yb})`], ...(best ? [[best[0] + ' 변화', `${best[1] > 0 ? '+' : '−'}${Math.abs(best[1]).toFixed(1)}%p`, '']] : [])], n: ['올해 목표 점유율이 있습니까?']}); }
  }
  const nmd = d => { const z = called(d.n); return `${d.sub && !z.startsWith(d.sub) ? d.sub + '의 ' : ''}${z}`; }, SR = d => ['d', d.i], told = new Set((A?.q || []).flatMap(x => x.src.map(z => z[2].slice(0, 10)))), work = s => /공사|재개발|재건축|정비사업|신축|증축|건설|척|건조/.test(s || '');
  const cut = L.filter(d => d.k === 'end' && d.a > 0 && d.d >= '20250926').sort((a, b) => b.a - a.a)[0]; if (cut) add({k: 'cut', tp: ['cut'], g: '계약', who: CEO, w: 6.5, src: SR(cut), q: `${ym(cut.d)}에 ${con(nmd(cut))} ${W(cut.a / 1e8)}어치가 해지됐다고 공시했습니다. ${work(cut.n) ? '이미 들인 공사비는 돌려받습니까?' : '이 계약 때문에 산 재료와 설비는 어떻게 합니까?'}`, ev: [['해지 금액', W(cut.a / 1e8), ''], ['해지 공시', ym(cut.d), '']], n: ['같은 고객의 다른 계약은 괜찮습니까?', '빠진 매출은 무엇으로 채웁니까?']});
  const end = L.filter(d => d.k === 'con' && !told.has((d.n || '').slice(0, 10)) && d.live && d.e?.length === 8 && days(NOW, d.e) <= 200 && days(NOW, d.e) >= 0 && d.p >= 8 && days(d.s, d.e) > 200).sort((a, b) => b.p - a.p)[0]; if (end) { const later = L.filter(d => d.k === 'con' && d.live && d.i !== end.i && d.e > end.e && d.a > 0).sort((a, b) => b.a - a.a), o = end.w ? later.filter(d => d.w === end.w) : [], far = later[0]?.a >= end.a * .5 ? later[0] : null, none = !later.length && ctx.big && !(ctx.big.l > end.e); add({k: 'end', tp: ['end', 'no' + end.no], g: '계약', who: BIZ, w: 4 + Math.min(2.5, end.p / 15), src: SR(end), q: `계약할 때 매출의 ${pc(end.p)}였던 ${con(nmd(end))}이 ${ym(end.e)}에 끝납니다. ${o.length ? `같은 고객과 맺은 ${o.length === 1 ? '' : `더 뒤에 끝나는 계약 ${o.length}건 가운데 가장 큰 `}${eun(con(nmd(o[0])))} ${ym(o[0].e)}까지입니다. 빠지는 일감을 이것으로 채울 수 있습니까?` : far ? `이보다 뒤에 끝나는 계약 가운데 가장 큰 것은 ${who(far.w) ? wa(who(far.w)) + ' ' : ''}${ym(far.d)}에 맺은 ${con(nmd(far))}, ${W(far.a / 1e8)}입니다. 빠지는 일감을 이것으로 채울 수 있습니까?` : work(end.n) ? '이 현장이 끝나면 그 인력과 장비는 어느 일로 갑니까?' : /장비|라인|설비|시스템|구축|제작|용역|개발|프로젝트|플랜트|기기/.test(end.n || '') ? '이 일감이 끝난 자리를 채울 새 주문을 받아 두었습니까?' : `${who(end.w) ? `${wa(who(end.w))} ` : '같은 고객과 '}다시 맺고 있습니까? ${none ? '뒤를 이을 큰 계약은 아직 공시에서 찾지 못했습니다. ' : ''}언제쯤 정해집니까?`}`, ev: [['계약 금액', W(end.a / 1e8), ''], ['끝나는 때', ym(end.e), '']], n: ['다시 맺으면 값은 어떻게 바뀝니까?']}); }
  const nw = L.filter(d => d.k === 'con' && !d.fix && d.d > '20260930' && d.p >= 10 && d.a > 0).sort((a, b) => b.p - a.p)[0]; if (nw) add({k: 'new', tp: ['new', 'no' + nw.no], g: '계약', who: BIZ, w: 4.2 + Math.min(2, nw.p / 30), src: SR(nw), q: `${ym(nw.d)}에 ${who(nw.w) ? wa(who(nw.w)) + ' ' : ''}${con(nmd(nw))} ${eul(W(nw.a / 1e8) + '어치')} 맺었다고 공시했습니다. 최근 매출의 ${pc(nw.p)}입니다. ${nw.e && days(nw.d, nw.e) < 400 ? `${ym(nw.e)}까지 모두 매출로 잡힙니까?` : nw.e ? `${ym(nw.e)}까지 해마다 고르게 매출로 잡힙니까, 뒤로 몰려 있습니까?` : '언제부터 매출로 잡힙니까?'} ${work(nw.n) ? '정한 공사비로 자재 값이 오른 것까지 댈 수 있습니까?' : soft ? '이 계약의 이익률은 지금 매출보다 높습니까?' : `${X.c === '원가' ? '이 계약의 이익률은 지금 매출보다 높습니까?' : `${iga(X.c)} 오르면 계약 값도 따라 오릅니까?`}`}`, ev: [['계약 금액', W(nw.a / 1e8), ''], ['최근 매출의', pc(nw.p), '']], n: ['미리 받는 돈이 있습니까?', '이 일을 할 자리와 사람이 있습니까?']});
  const iv = ctx.inv, lease = iv && ctx.big?.ls?.includes(iv.no); if (lease) add({k: 'inv', tp: ['invest', 'iv' + iv.no], g: '현금과 투자', who: CFO, w: 4, src: SR(iv), q: `${iv.e?.length === 8 ? `${ym(iv.e)}까지 ` : ''}${W(iv.a / 1e8)}을 내고 빌리기로 한 것(${nmd(iv)})을 공시했습니다. 돈은 언제 나가고, 해마다 드는 비용은 지금보다 늘어납니까, 줄어듭니까?`, ev: [['빌리는 값', W(iv.a / 1e8), '']], n: []}); else if (iv && q?.cash > 0) { const a = iv.a / 1e8, r = a / q.cash; if (r >= .3 || iv.p >= 15) add({k: 'inv', tp: ['invest', 'iv' + iv.no], g: '현금과 투자', who: CEO, w: 4 + Math.min(2.5, r), src: SR(iv), q: `${nmd(iv)}에 ${eul(W(a))} 투자하기로 공시했습니다. 가진 현금은 ${W(q.cash)}입니다. ${r > 1 ? '모자란 돈은 빌립니까, 주식을 새로 냅니까?' : iv.e?.length === 8 ? `끝나는 때로 적은 ${ym(iv.e)}까지 해마다 얼마씩 나갑니까?` : '해마다 얼마씩 나갑니까?'} 다 마치면 ${soft ? '매출이 얼마나 늘어납니까?' : `${/물류|창고|사옥|연구소|센터/.test(iv.n) ? '비용이 얼마나 줄거나 매출이 얼마나 늡니까?' : '만들 수 있는 양이 얼마나 늘어납니까?'}`}`, ev: [['투자 금액', W(a), ''], ['가진 현금', W(q.cash), y?.cash != null ? W(y.cash) : '', 'cash']], n: ['지금까지 얼마를 썼습니까?', '받아 줄 고객이 정해져 있습니까?']}); }
  const M = topMat(f); if (M && !soft && LQ === '2026Q3' && ctx.Z?.f?.includes('t') && !M.many) { const one = M.s?.length === 1 && !M.m, big = M.a > 0; add({k: 'buy', tp: ['buy'], g: '재료', who: BIZ, w: 2.4 + M.p / 50 + (one ? 1 : 0), src: ['b', M.j], q: `지난 사업보고서를 보면 ${M.many ? (M.g && !/^\d|^제 ?\d|기말?$/.test(M.g) ? `${called(M.g, 24)}${/부문|사업|공장|본부/.test(M.g) ? '' : ' 부문'}에서 ` : '한 부문에서 ') : ''}사 온 재료의 ${pc(M.p)}가 ${M.nm}입니다. ${one ? `보고서에 적힌 사 오는 곳은 ${M.s[0][0]} 하나입니다. 여기에서 못 사게 되면 대신할 곳이 있습니까?` : `${M.nm} 값이 10% 오르면 이익은 얼마나 줄고, ${eul(X.p)} 올리는 데 몇 달이 걸립니까?`}`, ev: [['재료 비중', `${pc(M.p)} (${f.y}년)`, ''], ...(big ? [['산 금액', W(M.a), '']] : [])], n: [`${M.nm} 재고는 몇 달치입니까?`]}); }
}
/* 점유율: 해마다 같은 칸을 견줄 수 있는 표만. 해마다 회사 이름이 다르게 적힌 순위표는 줄이 아니라 순서라서 쓰지 않는다 */
export function shareOf(f) {
  for (const [i, z] of (f.comp || []).entries()) {
    if (z.k !== 'share' || !(z.y?.length > 1)) continue; const v = r => r[3].filter(x => x != null).length, j = z.r.findIndex(r => r[0] === 'me' && r[3][0] != null && v(r) > 1); if (j < 0) continue;
    const r = z.r[j], c = r[3].map((x, k) => [x, z.y[k], k]).filter(x => x[0] != null), [a, ya] = c[0], [b, yb, kb] = c.at(-1); if (Math.abs(a - b) < 1.5 || a > 100 || b > 100) continue;
    if (rankTable(z)) continue; const best = z.r.filter(x => x[0] !== 'me' && x[1] && !/기타|합계|계$/.test(x[1]) && x[3][0] != null && x[3][kb] != null).map(x => [x[1], x[3][0] - x[3][kb]]).filter(x => x[1] * (a - b) < 0 && Math.abs(x[1]) >= 1.5).sort((p, q) => Math.abs(q[1]) - Math.abs(p[1]))[0] || null;
    const yr = s => { const m = /(20\d\d)/.exec(String(s)); return m ? `${m[1]}년` : null; }; if (!yr(ya) || !yr(yb) || yr(ya) === yr(yb)) continue;
    return {i, j, a, b, ya: yr(ya), yb: yr(yb), nm: r[2] || '', best};
  } return null;
}
/* 순위표인가: 원문 줄 안에 회사 이름이 둘 넘게 들어 있거나, 해마다 큰 것부터 줄지어 있다 */
function rankTable(z) {
  const R = z.r.filter(r => r[3]?.length > 1); if (R.length < 3) return false; const n = Math.min(...R.map(r => r[3].length)); if (n < 2) return false;
  const names = [...new Set(R.map(r => r[1]).filter(Boolean))]; if (R.some(r => /[가-힣A-Za-z]/.test(r[4] || '') && names.filter(m => r[4].includes(m)).length > 1)) return true;
  if (R.some(r => (r[4] || '').split('|').slice(1).filter(c => /[가-힣A-Za-z]{2}/.test(c) && !/%/.test(c)).length >= n)) return true;   // 해마다 회사 이름 칸이 따로 있다
  const P = {}; R.forEach(r => (P[r[2] || ''] ??= []).push(r)); return Object.values(P).some(A => A.length >= 4 && Array.from({length: n}, (_, c) => A.map(r => r[3][c])).every(c => c.every((v, i) => v != null && (!i || v <= c[i - 1]))));
}

const VTP = {rate: ['rate'], tax: ['ni'], fx: ['ni'], fgap: ['ni'], mid: ['ni'], invq: ['inv'], res: ['inv'], resx: ['inv'], arq: ['ar'], inv: ['invest'], cust: ['cust'], end: ['cut'], sga: ['sga'], move: ['sga'], lta: ['new']}, JTP = {'j:liq': ['debt'], 'j:mat': ['buy'], 'j:one': ['ni'], 'j:acq': ['inv'], 'j:seg': ['seg']};
/* 공장이 아닌 곳, 나라나 회사 전체를 부르는 이름의 가동률은 증설로 이어 묻지 않는다 */
const badRate = x => /^v:segb?$/.test(x.id) && /^(대한민국|한국|국내|해외|미국|중국|일본|베트남|유럽|북미|미주|아시아|인도|독일|기타)\S{0,3} ?영업(이익|손실)/.test(x.q) || /^v:rate/.test(x.id) && /^(글로벌|국내|해외|기타|사무|물류|운송|.*(갤러리|파운드리서울|호텔|골프|운송|물류|전시|학원|병원|지붕))/.test(x.q.split(' 가동률')[0]);

/* 업종 말이 이 회사 자료와 맞나. 업종 번호만으로는 화장품 묶음에 반도체 소재 회사가 들어온다. 보고서에서 읽은 줄이 여럿인데 그 업종의 물건이 하나도 없으면 업종 말을 쓰지 않는다 */
const FITS = {'화장품': /화장|스킨|크림|마스크|뷰티|cosme|헤어|샴푸|향|색조|기초|로션|에센스|용기/i, '게임': /게임|game/i, '의류': /의류|의복|원단|셔츠|자켓|브랜드|신발|패션|봉제|니트|내의|사\b/i, '로봇': /로봇|robot|감속기|모터|구동/i, '이차전지': /전지|배터리|battery|양극|음극|분리막|리튬|전해|동박|ESS/i, '조선': /선|ship|블록|후판|엔진/i, '식품': /식|음료|육|유|면|곡|당|어|김|소스|사료|과자|빵|쌀|원료/i, '의료기기': /의료|진단|초음파|임플란트|레이저|기기|센서|치과|피부|검사/i, '합성수지·고무': /수지|고무|ABS|PP|PE|PVC|SBR|라텍스|폴리|나프타|모노머|부타/i, '태양광·풍력': /태양|solar|모듈|풍력|타워|셀|발전/i};
/* 어느 업종의 말을 쓸지. 남의 약을 만들어 주는 회사에 약값을 묻지 않는다 */
export function lexName(near, f, q) {
  const ways = [...(f?.make || []).map(r => r.t), ...(f?.deal || []).map(d => d.n)].filter(z => /위탁 ?생산|CDMO|CMO/.test(z || '')).length;
  if (/의약품|바이오/.test(near) && ways >= 3) return '제약 원료·바이오';
  if (near === '신약 연구와 바이오' && q?.op > 0) return f?.make?.length ? '의약품' : near; const re = FITS[near]; if (!re || !f) return near;
  const T = [...(f.make || []).map(r => r.t), ...(f.buy || []).map(b => `${b.i} ${b.use} ${b.g}`), ...(f.deal || []).map(d => d.n)].filter(Boolean); return T.length >= 3 && !T.some(z => re.test(z)) ? '' : near;
}
/* 보고서에 정말 있는 말만 남긴 업종 말(public/askfit.js). 자료가 없으면 어디에나 맞는 말 */
export const words = (near, f, q, t) => lexFor(lexName(near, f, q), fitOf(t)?.w);
export const fitOf = t => globalThis.ASKFIT?.co?.[t] || null;

/* 계약 묶음: 묶은 낱말은 파는 물건이 아니라 배 이름이나 고객의 사업일 때가 있다(수송선에 들어가는 보냉재). 이름에 그 말이 들었다고만 말한다 */
const bundle = x => (/^v:lta/.test(x.id) ? {...x, q: x.q.replace(/^올해 공시한 (.+?),? 공급계약이 (\d+)건/, (m, k, n) => `올해 공시한 계약 가운데 이름에 ‘${k}’${bat(k) ? '이' : '가'} 든 것이 ${n}건`), ev: (x.ev || []).map(([l, ...z]) => [l.replace(/^(.+?),? 공급계약$/, '이름에 ‘$1’ 든 계약'), ...z])} : x);

/* 증거 질문(tools/askev)의 끝을 다듬는다. 앞 문장(사실)은 그대로 두고, 표에 답이 있거나 누구에게나 붙는 물음을 바꾸거나 뺀다(null) */
const N1 = s => +String(s).replace(/,/g, '');
export function mend(x, ctx) {
  const {J, f, D, LQ, P, t} = ctx, k = kindOf(x.id) || x.id, set = (re, to) => ({...x, q: x.q.replace(re, to)});
  if (k === 'rate') {
    /* 지난해와 같은 가동률은 늘 그런 설비라 묻지 않는다. 다섯 %p 넘게 움직였거나 꽉 찬 것만 */
    const m = /지난해 ([\d.]+)%에서 올해 1~9월 ([\d.]+)%로 (올랐|내렸)습니다/.exec(x.q), n = /올해 1~9월 ([\d.]+)%입니다\.(?: 지난해 ([\d.]+)%와 거의 같습니다\.)?/.exec(x.q), first = x.q.split(' 가동률')[0]; if (/사업$|사업부$|전사|합계| 외$/.test(first)) return null;
    if (m) { const a = +m[1], b = +m[2]; if (Math.abs(b - a) < 5) return null; const head = x.q.replace(/ [^.?]*\?$/, ''); return {...x, q: `${head.replace(/ing는 /g, 'ing은 ')} ${b < a ? '덜 돌린 까닭은 무엇이고, 언제 지난해 수준으로 돌아옵니까?' : b >= 90 ? '더 만들 자리가 얼마 남지 않았는데 증설을 정했습니까?' : '이 가동률은 다음 분기에도 이어집니까? 받아 둔 주문으로 채울 수 있습니까?'}`.replace(ctx.Z?.f?.includes('r') || !/장비|기계|전동기|전선|조선|방산|반도체|전자부품|자동차 부품|디스플레이|금속|주물|로봇|이차전지|풍력/.test(ctx.near) ? / 받아 둔 주문으로 채울 수 있습니까\?$/ : /$^/, '')}; }
    if (n && n[2]) { const a = +n[2], b = +n[1]; if (Math.abs(b - a) >= 3 && Math.abs(b / a - 1) >= .15) return {...x, q: `${x.q.split('올해 1~9월')[0]}지난해 ${n[2]}%에서 올해 1~9월 ${n[1]}%로 ${b > a ? '올랐습니다' : '내렸습니다'}. ${b > a ? '이 가동률은 다음 분기에도 이어집니까?' : '덜 돌린 까닭은 무엇이고, 언제 지난해 수준으로 돌아옵니까?'}`}; }
    return null;
  }
  if (k === 'mid') { x = {...x, q: x.q.replace(/그 안에서는 (기타|잡)\S*[이가] [^.]*가장 큽니다\. /, '')}; const n = /가장 큰 줄은 (.+?)(?:으로|로), 이익을 ([\d,.]+조? ?[\d,.]*)(억)? 원 (줄였|늘렸)/.exec(x.q); if (!n) return x; const d = n[4] === '줄였' ? -1 : 1, head = x.q.replace(/ [^.?]*\?$/, ''), had = /그 안에서는 (.+?)[이가] /.exec(x.q), v = (z => (z[1] ? N1(z[1]) * 1e4 : 0) + N1(z[2] || 0))(/^(?:([\d,.]+)조 ?)?([\d,.]+)?$/.exec(n[2].trim()) || []), q0 = D[LQ] || {}, sub = had ? null : (z => (z && z[1] >= v * .5 && z[1] <= v * 1.3 && (z[2] === '금융손익') === /금융/.test(n[1]) ? z : null))(ctx.Z?.s) || inside(J, n[1].replace(/\(.*?\)/g, ''), d, v || 0); if (!had && !sub && !/법인세|지분법|관계기업|중단|이자|외환|손상|처분/.test(n[1]) && (v || 0) < Math.max(50, (q0.rev || 0) * .1, Math.abs(q0.op || 0))) return null; return {...x, q: `${head}${sub ? ` 그 안에서는 ${iga(sub[0])} ${ro(W(sub[1]))} 가장 큽니다.` : ''} ${itemAsk(had ? had[1] : sub ? sub[0] : n[1], d)}`, ...(sub ? {ev: [...(x.ev || []), [sub[0], W(sub[1]), typeof sub[2] === 'number' && sub[2] ? W(sub[2]) : '']]} : {})}; }
  if (k === 'cust') { if (/이름을 밝히지 않고 (외국|국내|해외|기타|수출|내수)\S*(으로|로) 적은/.test(x.q)) return null; const y = set(/다른 곳에서 사기 시작했습니까, 쌓아 둔 것을 먼저 쓰는 것입니까\?$/, '맡긴 일이 끝난 것입니까, 덜 사기 시작한 것입니까?'); /* 몫을 셈한 매출이 지금 표의 매출과 다르면(다시 적은 회사) 몫은 말하지 않는다 */
    const m = /1~9월 매출이 ([\d,.]+)억 원에서 ([\d,.]+)억 원으로/.exec(x.q), p = /매출에서 차지하는 몫은 ([\d.]+)%에서 ([\d.]+)%로 바뀌었습니다\. ?/.exec(x.q), s = n => { if (LQ === '2026Q3' && P.co[t][4] === '12') { const v = ytd(P, t, D, 'rev', n ? 2025 : 2026); return v > 0 ? v : null; } const a = [0, 1, 2].map(i => D[back(LQ, i + n)]?.rev); return a.every(v => v > 0) ? a.reduce((u, v) => u + v, 0) : null; }, a = s(4), b = s(0); return m && p && (!a || !b || Math.abs(N1(m[1]) / a * 100 - p[1]) > 2 || Math.abs(N1(m[2]) / b * 100 - p[2]) > 2) ? {...y, q: y.q.replace(p[0], '')} : y; }
  if (k === 'seg' || k === 'segb') { if (/^(지주|기타|공통|조정|본사|전사|임대 ?및 ?기타)\S{0,6} (사업 )?영업/.test(x.q)) return null; const m = /매출은 ((?:[\d,]+조 ?)?[\d,.]*)억? 원에서 ((?:[\d,]+조 ?)?[\d,.]*)억? 원으로 거의 그대로/.exec(x.q), u = z => { const r = /^(?:([\d,]+)조 ?)?([\d,.]+)?$/.exec(z.trim()) || []; return (r[1] ? N1(r[1]) * 1e4 : 0) + N1(r[2] || 0); }; if (m) { const g = u(m[2]) / u(m[1]) - 1; if (Math.abs(g) >= .02) return set('거의 그대로', g > 0 ? '조금 늘었' : '조금 줄었').q.includes('조금') ? {...x, q: x.q.replace('거의 그대로입니다', g > 0 ? '조금 늘었습니다' : '조금 줄었습니다').replace('거의 그대로인데', g > 0 ? '조금 늘었는데' : '조금 줄었는데')} : x; } if (/고정비를 줄일 계획이 있습니까\?$/.test(x.q)) return set(/고정비를 줄일 계획이 있습니까\?$/, '매출이 줄어든 까닭은 무엇이고, 언제 돌아옵니까?'); return set('가장 크게 움직인 제품과 까닭은 무엇입니까?', '이 가운데 한 번뿐인 것은 얼마이고, 다음 분기에도 이어집니까?'); }
  if (k === 'inv') return /사옥|본사|이전|창고|물류|연구소|센터|연계 ?시설/.test(x.q.split('억 원을')[0]) ? set(/다 지은 뒤 [^?]*쓸 고객이[^?]*\?$/, '다 지으면 해마다 드는 비용은 얼마나 늘거나 줄어듭니까?') : x;
  if (k === 'lta') { const m = /이름에 ‘(.+?)’[이가] 든 것이 (\d+)건, ([\d,.조 ]+)억 원/.exec(x.q); if (!m) return x; const L = [...new Map((f?.deal || []).filter(d => d.k === 'con' && d.d >= '20260101' && (d.n || '').includes(m[1])).map(d => [d.no, d])).values()]; return L.length > +m[2] ? null : x; }
  if (k === 'bank' && /충당금\S* ?\S*(으로|로), .*(에서|→).*줄었습니다/.test(x.q)) return set(/어떤 대출 때문이고 더 쌓아야 합니까\?$/, '새로 쌓을 것이 줄어든 것입니까, 전에 쌓은 것을 되돌린 것입니까?');
  if (k === 'j:one' && /환입/.test(x.q)) return set(/[^.?]*, 더 깎을 것이 남아 있습니까\?$/, ' 되돌린 까닭은 무엇이고, 다음 분기에도 있습니까?');
  if (k === 'j:mat' && ctx.Z?.f?.includes('m')) return null;
  /* 고쳐 적은 앞 값이 두 배나 반이면, 앞 자료가 석 달이 아니라 누적일 수 있다(알리코제약 1,025억과 522억). 묻지 않는다 */
  if (k === 'j:redo') { const m = /매출[을를] ([\d,.조 ]+)억? 원에서 ([\d,.조 ]+)억? 원/.exec(x.q), e = x.ev?.[0], v = z => { const r = /^−?(?:([\d,.]+)조)? ?(?:([\d,.]+)억)? ?원?$/.exec(String(z || '').trim()); return r ? (r[1] ? N1(r[1]) * 1e4 : 0) + (r[2] ? N1(r[2]) : 0) : 0; }, a = v(e?.[1]), b = v(e?.[2]); return m && a && b && (a / b > 1.5 || a / b < .65) ? null : x; }
  if (k === 'sga') return set(/늘어난 비용은 한 번으로 끝납니까, 다음 분기에도 나갑니까\?$/, payAsk(x.q.split(/[이가] [\d,]/)[0], '다음 분기에도 이만큼 나갑니까?'));
  /* 갚을 빚: 어디에 든 돈인지 모르는 금융자산이 크거나, 우리가 센 현금과 다르면 묻지 않는다. 번 돈으로 갚을 수 없는 것이 뻔하면 그렇게 묻지 않는다 */
  if (k === 'j:liq') { const Z = ctx.Z, m = /금융자산은 ([\d,.]+)(조|억) 원인데 .*사채는 ([\d,.]+)(조|억) 원/.exec(x.q), v = i => N1(m[i]) * (m[i + 1] === '조' ? 1e4 : 1); if (!m || !Z?.c || Z.f?.includes('k') || Math.abs(v(1) - Z.c[0]) > Math.max(10, Z.c[0] * .1) || FIN.test(P.co[t][2]) || /렌털|금융|카드/.test(ctx.near)) return null; const c4 = ltm(P, t, D, LQ, 'cfo'), lack = v(3) - v(1); return c4 != null && c4 < lack ? {...x, q: x.q.replace(/ 새로 빌려 갚습니까, 번 돈으로 갚습니까\?$/, ` 최근 1년 영업으로 ${c4 < 0 ? `현금 ${iga(W(-c4))} 나갔습니다` : `들어온 현금은 ${W(c4)}입니다`}. 갚는 날을 늦추기로 정한 것은 얼마입니까?`), ev: [...(x.ev || []), ['영업현금흐름, 최근 1년', W(c4), '', 'cfo']]} : x; }
  return x;
}

/* ── 회사가 놓인 처지 ── 회생, 부도, 상장폐지 심사, 감사인 의견, 거래정지, 관리종목. 자료와 문장은 prostate.js 가 공시와 보고서에서 만든다 */
export const statesOf = t => { const g = grave(t); return [...g, ...stateOf(t).filter(x => ['mgmt', 'warn'].includes(x.k) && x.live && !g.some(z => z.k === x.k))]; };
/* 소리 내어 읽을 문장: 괄호를 풀고, '이번 분기' 는 어느 분기인지 밝힌다 */
export const spoken = x => (x.k === 'warn' ? x.say.replace(/^(.+?일) (거래소가 .+?알렸습니다)\.?\s*\((.+)\)\.?$/, (m, d, z, y) => `${d} ${z}. 까닭은 ${y.replace(/\s*\(.*$/, '')}입니다.`) : x.say).replace(/^(.+?)\((\d{4}년 \d+월 \d+일)\)\.$/, '$2 $1.').replace(/^감사인\((.+?)\)이 /, '감사인인 $1이 ').replace(/의견을 내지 않았습니다\(의견거절\)\./, '의견거절을 냈습니다.').replace('이번 분기 재무제표', '2026년 3분기 재무제표').replace('채권단이 관리하는 절차(워크아웃)', '채권단이 관리하는 절차');
const SQ = {
  reorg: x => (/신청 끝남/.test(x.t) ? null : /폐지/.test(x.t) ? '빚은 앞으로 어떻게 갚고, 회생을 다시 신청합니까?' : /종결$/.test(x.t) ? '회생계획에 따라 아직 갚을 빚은 얼마이고, 언제까지 갚습니까?' : /신청$/.test(x.t) ? '법원이 받아들이면 거래처에 줄 돈과 진행하던 계약은 어떻게 됩니까?' : /인가/.test(x.say) ? '계획대로 지금까지 갚은 빚은 얼마입니까?' : /끝내 달라/.test(x.say) ? '끝난 뒤에도 갚아야 할 빚은 얼마입니까?' : '회생계획에서 빚을 얼마나 깎거나 주식으로 바꾸고, 지금 주주의 몫은 얼마나 남습니까?'),
  dish: () => '못 갚은 돈은 모두 얼마이고, 언제 어떻게 갚습니까?', miss: () => '못 갚은 원금과 이자는 모두 얼마이고, 언제 갚기로 했습니까?', broke: x => (/선고/.test(x.t) ? '남은 자산은 얼마이고, 앞으로의 절차는 어떻게 됩니까?' : /끝남/.test(x.t) ? null : '신청한 쪽에 갚을 돈은 얼마이고, 신청을 거둬들이기로 이야기하고 있습니까?'),
  list: x => (/우려/.test(x.t) ? '채우지 못한 상장 요건은 무엇이고, 언제까지 어떻게 채웁니까?' : x.t === '상장폐지' ? '이 결정을 다투고 있습니까? 상장이 없어지면 지금 주주는 주식을 어떻게 합니까?' : '거래소가 문제로 본 것은 무엇이고, 언제까지 어떻게 고칩니까?'), audit: x => (/거절/.test(x.t) ? '감사인이 확인하지 못한 자산이나 거래는 무엇이고, 다음 감사 전까지 무엇을 냅니까?' : '감사인이 문제로 본 것은 무엇이고, 다음 감사 전까지 고칠 수 있습니까?'),
  bank: () => '채권단과 정한 조건은 무엇이고, 이 절차는 언제 끝납니까?', halt: () => '거래가 다시 시작되려면 무엇이 풀려야 하고, 언제로 봅니까?', mgmt: () => '관리종목에서 벗어나려면 무엇을 채워야 하고, 언제 됩니까?', warn: () => '무엇을 채워야 관리종목이 되지 않고, 언제까지 어떻게 채웁니까?'};
/* ── 이번 분기의 큰 일 ── 공시와 큰 고객 표에서 뽑은 것(public/bigev.js). 문장은 bigev.js. 질문 맨 위에 둔다 */
const BTP = {con: ['new'], cut: ['cut'], ma: ['buyco'], fund: ['fundraise']};
export function bigAsks(t, LQ) {
  const o = bigOfCo(t), out = []; if (!o) return out;
  for (const e of o.e || []) { const z = tell(e, W, s => called(s, 40)); if (z) out.push({id: `b:${e.k}`, k: `b:${e.k}`, sec: 'big', big: z.w, w: z.w, g: '큰 일', who: z.who, tp: [...(BTP[e.k] || []), 'no' + e.no], q: `${z.f.join(' ')} ${z.q}`, ev: [[z.h, `${ym(e.d)} ${+e.d.slice(6)}일 공시`, ''], ...(e.a > 0 ? [['금액', W(e.a), '']] : [])], docs: [['공시', e.no]], src: [[0, 0, `${z.h} | ${ym(e.d)} ${+e.d.slice(6)}일 공시`]], n: []}); }
  if (LQ === '2026Q3') { const v = o.v, c = o.c, z = v || (c?.[2] >= 30 ? c : null); if (z) { const k = custTell(z, !!v); out.push({id: 'b:cust', k: 'b:cust', ...(v ? {sec: 'big', big: 13.9} : {sec: 'floor'}), w: v ? 13.9 : 3.4 + Math.min(2, z[2] / 30), g: '고객', who: BIZ, tp: ['cust'], q: `${k.f.join(' ')} ${k.q}`, ev: [['이 고객의 매출, 1~9월', W(z[1]), z[3] != null ? W(z[3]) : ''], ['매출에서 차지하는 몫', P1(z[2]), z[4] != null ? P1(z[4]) : '']], docs: [['분기보고서 (2026.09)', z[5]]], src: [[0, 0, z[6]]], n: []}); } }
  return out;
}
export function stateAsks(t) {
  const L = statesOf(t), has = k => L.some(x => x.k === k); return L.filter(x => x.live !== 0 || x.k === 'reorg').map(x => [x, x.k === 'halt' && has('list') || x.k === 'dish' && has('miss') ? null : SQ[x.k]?.(x)]).filter(z => z[1]).slice(0, 4).map(([x, z]) => ({id: `st:${x.k}`, k: `st:${x.k}`, sec: 'state', g: '회사 상황', who: x.k === 'audit' ? CFO : CEO, w: 20, q: `${spoken(x)} ${z}`, ev: [[x.t, x.d ? `${ym(x.d)} ${+x.d.slice(6)}일` : '보고서', '']], ...(x.no ? {docs: [[x.k === 'audit' ? '분기보고서 (2026.09)' : '공시', x.no]], src: x.q ? [[0, 0, x.q]] : []} : {}), n: []}));
}

export function asks({P, t, D, f, LQ = '2026Q3', A = null, J = null, below = globalThis.BELOW?.co?.[t] || null}) {
  const near = vsNear(P, t, 1).n, out = [], ST = stateAsks(t), ctx = {P, t, D, f, LQ, A, J, near, big: bigOfCo(t), Z: fitOf(t), bad: grave(t).some(x => x.live), X: words(near, f, D[LQ], t), B: below, soft: SOFT.test(P.co[t][2]) || SOFT.test(near), bank: /은행|증권$|보험|투자·신탁|금융 서비스|카드와 결제|리츠/.test(near) || /은행|보험|증권/.test(P.co[t][2]), mixed: shifted(P, t), inv: (f?.deal || []).map((d, i) => ({...d, i, n: d.n || '시설투자'})).filter(d => d.k === 'inv' && !d.sub && d.live && d.a > 0).sort((a, b) => b.a - a.a)[0] || null};
  const LS = bigOfCo(t)?.ls, V = (A?.q || []).filter(x => !badRate(x) && !(LS && /^v:inv/.test(x.id) && ctx.inv && LS.includes(ctx.inv.no))).map(bundle).map(x => mend(x, ctx)).filter(Boolean), gone = new Set(V.flatMap(x => OVER[kindOf(x.id)] || []));
  const add = o => gone.has(o.k) || out.push({id: o.k, sec: o.k === 'cut' ? 'gap' : 'floor', ...o, q: o.q.replace(/\s+/g, ' ').trim()});
  if (D[LQ]) numbers(ctx, add); filings(ctx, add);
  const BG = bigAsks(t, LQ), had = k => BG.some(x => x.id === `b:${k}`); if (had('cut')) out.splice(0, out.length, ...out.filter(x => x.k !== 'cut')); BG.filter(x => !(x.id === 'b:cust' && x.sec === 'floor' && V.some(v => /^v:cust/.test(v.id)))).forEach(x => out.push(x));
  /* 순이익이 뒤집힌 곳: 까닭을 아는 질문이 있으면 그 질문 앞에 붙여 맨 위로 올린다 */
  if (ctx.flip) { const i = out.findIndex(x => x.k === 'ni'), v = V.findIndex(x => ['mid', 'fx', 'tax', 'fgap'].includes(kindOf(x.id))); const lift = x => ({...x, sec: 'big', big: 17.9, w: 17.9, q: /1년 전에는 순/.test(x.q) ? x.q : `${ctx.flip} ${x.q.replace(/^영업(이익|손실) ([^,]*(?:,\d{3})*[^,]*? 원), 순.*?차이가 납니다\./, '영업$1은 $2입니다.')}`}); if (v >= 0) V[v] = lift(V[v]); else if (i >= 0) out[i] = lift(out[i]); if (v >= 0 || i >= 0) { const n = out.findIndex(x => x.k === 'niturn'); if (n >= 0) out.splice(n, 1); } }
  V.forEach((x, i) => { if (/^v:(bank|move|fs)/.test(x.id) && /^.{0,40}영업(이익|손실).{0,90}(손실|이익)으로 돌아섰습니다|^.{0,40}영업(이익|손실).{4,60}영업(손실|이익).{4,30}돌아섰습니다/.test(x.q) && !/부문/.test(x.q.split('.')[0])) V[i] = {...x, sec: 'big', big: 18}; });
  V.forEach(x => out.push({...x, k: x.id, tp: /^v:(amt|late)\d+$/.test(x.id) ? [`no${x.id.replace(/\D/g, '')}`] : VTP[kindOf(x.id)], docs: A.d})); jbAsks(J, out).map(x => mend(x, ctx)).filter(Boolean).forEach(x => out.push({...x, tp: JTP[x.id]}));
  /* 한 회사 안에서 같은 일을 두 번 묻지 않는다: 무거운 질문부터 넣고, 이미 물은 일이면 뺀다. 원문이 있는 것이 먼저 */
  /* 물을 것이 하나도 없는 회사: 약한 물음으로 채우지 않고, 크게 움직인 사업과 10% 넘는 고객이 있을 때만 그것을 묻는다 */
  if (LQ === '2026Q3' && out.length + ST.length < 2) few(ctx, out, BG);
  const seen = new Set(), last = new Set(), uniq = answered(J, out).sort((a, b) => (b.big || 0) - (a.big || 0) || (b.src && b.docs?.length ? 1.5 : 0) + b.w - (a.src && a.docs?.length ? 1.5 : 0) - a.w || (a.id < b.id ? -1 : 1)).filter(x => { const l = x.q.split(/(?<=[.?]) /).at(-1).replace(/[\d,.]+/g, '#'); if (x.tp?.some(z => seen.has(z)) || last.has(l)) return false; x.tp?.forEach(z => seen.add(z)); last.add(l); return true; });
  /* 같은 갈래가 줄지어 나오지 않게, 이미 고른 갈래는 무게를 낮추며 하나씩 고른다 */
  const pick = (a, n) => { const s = {}, r = []; a = [...a]; while (a.length && r.length < n) { a.sort((p, z) => z.w - (s[z.g] || 0) * 1.6 - p.w + (s[p.g] || 0) * 1.6 || (p.id < z.id ? -1 : 1)); const x = a.shift(); if ((s[x.g] = (s[x.g] || 0) + 1) <= 3) r.push(x); } return r; };
  return [...ST, ...uniq.filter(x => x.sec === 'big').slice(0, 8), ...pick(uniq.filter(x => !['gap', 'big'].includes(x.sec)), 8), ...pick(uniq.filter(x => x.sec === 'gap'), 8)];
}

/* 사업이나 제품의 매출: 올해 1~9월 부문(ask 의 seg_rev)이 먼저, 없으면 지난 사업보고서의 품목 표(fact 의 sold). 몫이 15% 넘고 15% 넘게 움직인 것 하나만 */
const NOSEG = /외$|\.|기타|합 ?계|소계|조정|제거|공통|^(제품|상품|용역|내수|수출|국내|해외|매출)$|^\d|…|^계$/;
function few(ctx, out, BG) {
  const {A, f, t, P} = ctx, S = (A?.e || []).filter(e => e[0] === 'seg_rev' && e[2] > 0 && e[3] > 0 && e[5] === '1~9월'), sum = S.reduce((s, e) => s + e[2], 0), one = (a, b, tot) => a / tot >= .15 && Math.abs(a / b - 1) >= .15 && Math.abs(a - b) >= 5, nm = s => s.replace(/\s*\([^)]*\)/g, '').replace(/\s+/g, ' ').trim();
  const z = S.length > 1 ? S.filter(e => !NOSEG.test(nm(e[1])) && nm(e[1]).length <= 20 && S.filter(o => o[1] === e[1]).length === 1 && one(e[2], e[3], sum)).sort((a, b) => Math.abs(b[2] - b[3]) - Math.abs(a[2] - a[3]))[0] : null, Q = up => (up ? '많이 팔린 것입니까, 값이 오른 것입니까? 다음 분기에도 이어집니까?' : '줄어든 까닭은 무엇이고, 언제 멈춥니까?');
  if (z) out.push({id: 'segmove', k: 'segmove', sec: 'floor', g: '매출', who: BIZ, w: 3, tp: ['seg'], q: `올해 1~9월 ${nm(z[1])}${/(부문|사업|사업부|본부)$/.test(nm(z[1])) ? '' : ' 부문'} 매출은 1년 전 같은 때 ${W(z[3])}에서 ${ro(W(z[2]))} ${z[2] > z[3] ? '늘었습니다' : '줄었습니다'}. ${Q(z[2] > z[3])}`, ev: [[`${nm(z[1])} 매출, 1~9월`, W(z[2]), W(z[3])]], n: []});
  const T = f?.sold, p = !z && T && T.k > .95 && T.k < 1.05 && f.y ? (T.r || []).filter(r => r[3] > 0 && r[5] > 0 && !NOSEG.test(nm(r[1])) && nm(r[1]).length <= 24 && T.r.filter(o => nm(o[1]) === nm(r[1])).length === 1 && one(r[3], r[5], T.t)).sort((a, b) => Math.abs(b[3] - b[5]) - Math.abs(a[3] - a[5]))[0] : null;
  if (p) out.push({id: 'prodmove', k: 'prodmove', sec: 'floor', g: '매출', who: BIZ, w: 2.9, tp: ['seg'], q: `${eun(nm(p[1]))} ${f.y}년 매출의 ${pc(p[4])}입니다. 한 해 매출이 ${W(p[5])}에서 ${ro(W(p[3]))} ${p[3] > p[5] ? '늘었습니다' : '줄었습니다'}. 올해 3분기까지도 ${p[3] > p[5] ? '늘고' : '줄고'} 있습니까? 까닭은 무엇입니까?`, ev: [[`${nm(p[1])} 매출, ${f.y}년`, W(p[3]), W(p[5])]], n: []});
  const o = ctx.big, c = o?.c; if (c && c[2] >= 10 && !BG.some(x => x.id === 'b:cust')) { const k = custTell(c, false); out.push({id: 'b:cust', k: 'b:cust', sec: 'floor', w: 2.8, g: '고객', who: BIZ, tp: ['cust'], q: `${k.f.join(' ')} ${k.q}`, ev: [['이 고객의 매출, 1~9월', W(c[1]), c[3] != null ? W(c[3]) : ''], ['매출에서 차지하는 몫', P1(c[2]), c[4] != null ? P1(c[4]) : '']], docs: [['분기보고서 (2026.09)', c[5]]], src: [[0, 0, c[6]]], n: []}); }
}

/* 업종에서 늘 묻는 것: 그 말이 이 회사 보고서에 있는 것만(askfit.js). 위에서 이미 물은 것과 겹치면 빼고, 개수를 채우지 않는다 */
export function usual(L = [], X = lexOf(''), t = '') { const T = L.map(x => x.q).join(' '), dup = q => [/주문|일감/, /재고/, /관세/, /임상/, /가동률/, /약값/, /브랜드/, /구리 값/, /사용료/, /원료 값|원재료 값|원자재 값/, /통신사/, /부동산 대출/].some(r => r.test(q) && r.test(T)); if (grave(t).some(x => x.live)) return []; return X.u.map((q, i) => ({q, who: BIZ, id: `u${i}`})).filter(x => !dup(x.q)).slice(0, L.length >= 5 ? 1 : 2); }
