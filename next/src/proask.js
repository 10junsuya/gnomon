// 실적 발표 예상 질문. 어느 회사에나 묻는 말이 아니라, 이 회사의 숫자와 공시에서 어긋난 곳을 골라 묻는다.
// 숫자는 분기 재무(prokr.js), 영업이익 아래 줄(below.js), 사업보고서에서 읽은 것(fact), 계약과 투자 공시에서만 온다. 까닭은 지어내지 않고 물어보기만 한다.
// 앞 문장(사실)은 정해진 꼴로만 쓴다. tools/test_ir.mjs 가 그 문장을 글자만 보고 다시 읽어 재무 자료와 맞춰 본다. 새 꼴을 만들면 그 시험에도 넣어야 한다.
import {rateOf, won, pc} from './ProFact';
import {vsPlace, vsNear} from './ProVs';
import {jbAsks, answered} from './projb';
import {lexOf} from './prolex';
import {prevOf, ltm, stale4, thin} from './prowas';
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
/* 영업이익 아래에서 크게 깎였는데 어느 줄인지 모를 때, 그 업종에서 먼저 확인할 것 */
const LOSSQ = [[/의약품|연구개발|의료|제약/, '전환사채 같은 증권의 값을 다시 매긴 것입니까, 개발하던 것을 손실로 적은 것입니까?'], [/건설|부동산|엔지니어링/, '이자로 나간 돈입니까, 보증을 선 사업장에서 난 손실입니까?'], [/증권|은행|보험|금융/, '자회사에서 난 손실입니까, 가진 자산의 값을 깎아 적은 것입니까?'], [/지주|투자/, '지분을 가진 회사의 손실입니까, 투자자산의 값이 내린 것입니까?'], [/게임|소프트웨어|인터넷|영화|방송|음악|콘텐츠|광고/, '사들인 회사나 투자한 콘텐츠의 값을 깎아 적은 것입니까?'], [/자동차|선박|조선|기계|항공우주|전동기|전선|반도체|디스플레이|전자부품/, '환율로 잃은 돈입니까, 해외 공장이나 자회사에서 난 손실입니까?']];
const PROJ = /건설|엔지니어링|부동산/, less1 = g => (/^(운송비|관리비|수출|배급비|판매비)/.test(g) ? '비용' : g);
const CFO = '재무 책임자', CEO = '대표', BIZ = '사업 책임자';

/* 평소 1년 사이에 움직이던 폭에 견주면 몇 배인가 */
function oddAt(D, k, LQ) { const a = []; for (let i = 1; i < 16; i++) { const x = D[back(LQ, i)]?.[k], y = D[back(LQ, i + 4)]?.[k]; if (x != null && y != null) a.push(Math.abs(x - y)); } const x = D[LQ]?.[k], y = D[back(LQ, 4)]?.[k]; if (a.length < 6 || x == null || y == null) return 1; a.sort((p, q) => p - q); return Math.min(4, Math.abs(x - y) / Math.max(a[a.length >> 1], 1e-6)); }

/* 회사가 손익을 새 기준으로 다시 적어, 몇 해를 이어 세면 두 기준이 섞이는가 */
export const shifted = (P, t) => { const r = P.re?.[t]; return !!(P.was?.[t]?.say || r?.h?.some(k => k === 'rev' || k === 'op') || Object.values(r?.b || {}).some(a => a.some(k => k === 'rev' || k === 'op'))); };

/* 내 4분기 숫자로 볼 때는 3분기 손익에서 나온 질문을 빼고 계약과 투자만 남긴다 */
const KEEP4 = /^v:(amt|slow|late|end|inv(?!q)|lta)/;
export function evOf(t, LQ) { const A = globalThis.PROASK?.[t]; return !A ? null : LQ === '2026Q3' ? A : LQ > '2026Q3' ? {...A, q: A.q.filter(x => KEEP4.test(x.id)), r: [], s: []} : null; }

/* 소리 내어 읽을 수 있는 이름: 괄호를 떼고, 길면 낱말 끝에서 끊고 '등'을 붙인다. 말줄임표를 남기지 않는다. 문장 끝으로 보일 마침표도 뗀다 */
export const called = (s, n = 46) => { const z = (s || '이름을 밝히지 않은 계약').replace(/^당사 /, '').replace(/\s*\([^)]*\)?/g, ' ').replace(/\.(?=[\s,]|$)/g, '').replace(/^[-·*\s]*계약명\s*:\s*/, '').replace(/\s+-(?:\s+계약 ?(?:물품|내용|기간|금액|수량).*)?$|\s+-\s+계약 ?(?:물품|내용|기간|금액|수량).*$/, '').replace(/\s+/g, ' ').trim() || (s || '').trim(); if (z.length <= n) return z; const c = z.slice(0, n), k = c.lastIndexOf(' '); return `${(k > n * .4 ? c.slice(0, k) : c).replace(/[\s,(및와과의]+$/, '')} 등`; };
export const who = s => (!s || /비공개|유보|미공개|공개하지|영업 ?비밀|^-+$/.test(s) ? '' : called(s, 34));
/* 재료 이름을 말하기 좋게. 두 부문을 섞은 표(합이 100을 크게 넘음)에서는 어느 부문인지 같이 말한다 */
const NOMAT = /기 ?타|합 ?계|원재료|부재료|상품|제품|^(국내|해외|유럽|미주|북미|미국|중국|아시아|한국|일본|내수|수입|기계요소|소모품|저장품|부품|생활용품|용품|매입품|플랫폼|포장재|구매품|외주품)( ?지역)?$|^전 ?사업/;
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

/* ── 숫자에서 나오는 질문 ── */
function numbers(ctx, add) {
  const {P, t, D, LQ, f, X, soft, bank, mixed, B} = ctx, at = n => D[back(LQ, n)] || {}, q = at(0), y = at(4), p = (LQ === '2026Q3' && prevOf?.(P, t, D, LQ, back(LQ, 1))) || at(1), odd = k => oddAt(D, k, LQ);
  const S = (k, n = 0) => ltm(P, t, D, back(LQ, n), k);   // 표가 비운 최근 1년 값은 질문도 말하지 않는다
  /* 1년 전과 견준 늘고 준 것이 몇 분기 이어졌나. 기준이 바뀐 회사는 세지 않는다 */
  const yoyRun = (k, up) => { if (mixed) return 0; let n = 0; while (n < 40) { const a = at(n)[k], b = at(n + 4)[k]; if (a == null || b == null || !(b > 0) || !(up ? a > b * 1.01 : a < b * .99)) break; n++; } return n; };
  const stepRun = k => { let n = 0; while (n < 11 && at(n)[k] != null && at(n + 1)[k] != null && at(n)[k] > at(n + 1)[k]) n++; return n; };
  const h = Object.keys(D).filter(z => z <= LQ);
  const mat = topMat(f), M = soft ? null : mat;
  if (!bank && q.rev > 0 && y.rev > 0 && q.op != null && y.op != null && q.opm != null && y.opm != null) {
    const g = (q.rev / y.rev - 1) * 100, dm = q.opm - y.opm, ok = q.cogs > 0 && y.cogs > 0 && q.sga > 0 && y.sga > 0 && Math.abs((q.rev - q.cogs - q.sga - q.op) / q.rev - (y.rev - y.cogs - y.sga - y.op) / y.rev) <= .006, cr = ok ? [q.cogs / q.rev * 100, y.cogs / y.rev * 100] : null, sr = ok ? [q.sga / q.rev * 100, y.sga / y.rev * 100] : null, dc = ok ? cr[1] - cr[0] : 0, ds = ok ? sr[1] - sr[0] : 0, main = !ok ? null : Math.abs(ds) > Math.abs(dc) ? 's' : 'c', top = main === 's' ? ds : dc, fits = main && top * dm > 0 && Math.abs(top) >= Math.abs(dm) * .4;
    const rev = Math.abs(g) < 1 ? '매출은 1년 전과 거의 같습니다.' : `매출은 1년 전보다 ${P1(Math.abs(g))} ${g > 0 ? '늘었습니다' : '줄었습니다'}.`;
    const EV = [['매출', W(q.rev), W(y.rev), 'rev'], ['영업이익', W(q.op), W(y.op), 'op'], ['영업이익률', P1(q.opm), P1(y.opm), 'opm'], ...(main === 's' ? [['판매비와 관리비', W(q.sga), W(y.sga), 'sga']] : main === 'c' ? [['매출원가율', P1(cr[0]), P1(cr[1]), 'cogs']] : [])];
    /* 무엇 때문인지 묻는 말. 그 업종의 물건 이름으로 */
    const why = () => {
      const up = dm > 0;
      if (fits && main === 'c') {
        const s = `매출 100원에 드는 매출원가는 ${cr[1].toFixed(1)}원에서 ${cr[0].toFixed(1)}원이 됐습니다.`;
        if (M && !M.many) return [`${s} 지난해 사 온 재료의 ${pc(M.p)}가 ${M.nm}입니다.`, up ? `${M.nm} 값이 내린 덕입니까, ${iga(X.p)} 오른 덕입니까?` : g < -5 ? `${M.nm} 값이 오른 것입니까, 덜 팔려 ${iga(X.x)} 그대로 남은 것입니까?` : `${M.nm} 값이 오른 것입니까, ${iga(X.p)} 내린 것입니까?`, ['buy']];
        if (up) return [s, g > 10 ? `많이 팔아 ${iga(X.x)} 나뉜 몫과 ${iga(X.p)} 오른 몫은 각각 얼마입니까?` : g < -3 ? `덜 남는 일을 줄인 것입니까, ${iga(X.c)} 내린 것입니까?` : `${iga(X.p)} 오른 것입니까, ${iga(X.c)} 내린 것입니까?`];
        return [s, g < -5 ? `${iga(X.x)} 매출만큼 줄지 않은 몫은 얼마입니까?` : g > 10 ? `더 팔았는데도 원가가 더 빨리 늘었습니다. ${iga(X.c)} 오른 것입니까, ${eul(X.p)} 낮춘 것입니까?` : `${iga(X.p)} 내린 것입니까, ${iga(X.c)} 오른 것입니까?`];
      }
      if (fits && main === 's') {
        const k = q.sga / y.sga - 1, s = Math.abs(k) < .03 ? `판매비와 관리비는 ${ro(W(q.sga))} 1년 전과 거의 같습니다.` : `판매비와 관리비는 ${W(y.sga)}에서 ${ro(W(q.sga))} ${k > 0 ? '늘었습니다' : '줄었습니다'}.`;
        return up ? [s, q.op < 0 ? '분기 매출이 얼마가 되면 흑자로 돌아섭니까?' : k > .03 ? `${eul(X.g)} 더 늘리지 않고도 매출이 이만큼 이어집니까?` : k < -.03 ? `줄어든 비용 가운데 ${eun(X.g)} 얼마이고, 다시 늘려야 할 것이 있습니까?` : `${X.g} 같은 비용을 지금 수준으로 묶어 둘 수 있습니까?`, q.op < 0 ? ['loss'] : []] : [s, k > .03 ? `늘어난 비용 가운데 ${eun(X.g)} 얼마이고, 다음 분기에도 이만큼 나갑니까?` : g < 0 ? `매출이 줄어든 만큼 ${eul(X.g)} 더 줄일 수 있습니까?` : `${X.g} 가운데 매출보다 빨리 늘어난 것은 무엇입니까?`, ['sga']];
      }
      return ['', up ? (g > 3 ? `많이 판 몫과 ${iga(X.p)} 오른 몫은 각각 얼마입니까?` : `${iga(X.p)} 오른 것입니까, ${iga(X.c)} 내린 것입니까?`) : g < -3 ? `덜 팔린 몫과 ${iga(X.p)} 내린 몫은 각각 얼마입니까?` : `${iga(X.c)} 오른 것입니까, 한 번만 드는 비용이 있었습니까?`];
    };
    const side = Math.abs(q.opm) < 100 && Math.abs(y.opm) < 100, turn = q.op < 0 !== y.op < 0, cross = !turn && y.op > 0 && ((g >= 5 && q.op < y.op * .9) || (g <= -5 && q.op > y.op * 1.1)), N = ['이 가운데 한 번뿐인 비용이나 이익은 얼마입니까?', g > 0 ? `다음 분기에 ${eul(X.p)} 더 올릴 수 있습니까?` : '매출이 다시 늘어도 이 이익률이 이어집니까?'];
    const swing = p.opm != null && Math.abs(p.opm) < 100 && !turn && (q.opm - p.opm) * dm < 0 && Math.abs(q.opm - p.opm) >= 1.5 && q.op > 0 && p.op > 0;
    if (turn && (Math.abs(q.op) >= 5 || Math.abs(y.op) >= 5 || side && Math.abs(dm) >= 2)) { const [s, z, u = []] = why(), up = q.op >= 0; add({k: 'opm', tp: ['profit', ...u], g: '이익', who: CFO, w: 5 + odd('opm') / 2, q: `1년 전에는 ${up ? '영업손실' : '영업이익'} ${W(Math.abs(y.op))}이었는데 이번에는 ${up ? '영업이익' : '영업손실'} ${W(Math.abs(q.op))}입니다. ${rev} ${s} ${p.op != null && p.op < 0 === q.op < 0 && Math.abs(q.op) < Math.abs(p.op) * .8 && !up ? `앞 분기 영업손실 ${W(-p.op)}보다는 작아졌습니다. ${z}` : z}`, ev: EV, n: up ? ['이 흑자는 다음 분기에도 이어집니까?', N[0]] : ['언제 다시 흑자가 됩니까?', N[0]], sp: 'op'}); }
    else if (cross) { const [s, z, u = []] = why(); add({k: 'cross', tp: ['profit', ...u], g: '이익', who: CFO, w: 6 + Math.abs(g) / 20, q: `매출은 1년 전보다 ${P1(Math.abs(g))} ${g > 0 ? '늘었는데' : '줄었는데'} 영업이익은 ${W(y.op)}에서 ${ro(W(q.op))} ${q.op < y.op ? '줄었습니다' : '늘었습니다'}. ${s} ${z}`, ev: EV, n: N, sp: 'opm'}); }
    else if (!turn && side && Math.abs(dm) >= 2) {
      const [s, z, u = []] = why(), loss = q.op < 0, a = Math.abs(y.opm), b = Math.abs(q.opm);
      add({k: 'opm', tp: ['profit', ...u], g: '이익', who: CFO, w: 3 + odd('opm') + Math.min(3, Math.abs(dm) / 6), q: `${loss ? `영업손실률이 1년 전 ${P1(a)}에서 ${ro(P1(b))} ${b > a ? '커졌습니다' : '작아졌습니다'}` : `영업이익률이 1년 전 ${P1(y.opm)}에서 ${ro(P1(q.opm))} ${dm > 0 ? '올랐습니다' : '내렸습니다'}`}. ${swing ? `앞 분기 ${P1(p.opm)}보다는 ${q.opm > p.opm ? '올랐습니다' : '내렸습니다'}. ${q.opm < p.opm ? `한 분기 사이에 ${iga(X.p)} 내린 것입니까, 새로 든 비용이 있습니까?` : `한 분기 사이에 나아진 것은 ${X.p}입니까, 줄어든 비용입니까?`}` : `${rev} ${s} ${z}`}`, ev: [...EV, ...(swing ? [['영업이익률, 앞 분기', P1(p.opm), '', 'opm']] : [])], n: N, sp: 'opm'});
    }
    /* 가장 많은 이익: 이익률 질문이 없을 때만 */
    else if (!turn) { const a = h.map(z => D[z]?.op).filter(v => v != null); if (!mixed && a.length >= 12 && q.op > 30 && q.op >= Math.max(...a) && y.op > 0 && q.op > y.op * 1.2) add({k: 'best', tp: ['profit'], g: '이익', who: CEO, w: 3.2, q: `영업이익 ${iga(W(q.op))} 최근 ${a.length}개 분기 가운데 가장 많습니다. ${rev} ${dm < 1 ? soft ? '이 가운데 다음 분기에도 되풀이될 이익은 얼마입니까?' : `${eun(X.p)} 그대로이고 양이 늘어난 것입니까? 지금 받아 둔 주문은 몇 달치입니까?` : `판 양이 늘어난 것입니까, ${iga(X.p)} 오른 것입니까? 이 가운데 한 번뿐인 이익은 얼마입니까?`}`, ev: EV, n: ['이 가운데 다음 분기에는 없을 이익이 얼마입니까?'], sp: 'op'}); }
    /* 큰 움직임이 없는 회사도 한 가지는 */
    if (!ctx.has('profit') && Math.abs(q.opm) < 100) { const [, z, u = []] = Math.abs(dm) >= .5 ? why() : ['', Math.abs(g) < 3 ? `${eul(X.p)} 올리거나 새로 팔 곳을 늘릴 계획이 있습니까?` : g > 0 ? `더 판 만큼 ${iga(X.x)} 나뉘어야 하는데 이익률이 그대로입니다. 그 사이에 늘어난 비용은 무엇입니까?` : `매출이 줄어도 이익률을 지켰습니다. ${eul(X.g)} 줄인 것입니까, ${iga(X.c)} 내린 것입니까?`]; add({k: 'base', tp: ['profit', ...u], g: '이익', who: CFO, w: 2.9, q: `${rev} ${q.opm < 0 && y.opm < 0 ? `영업손실률은 ${P1(-y.opm)}에서 ${ro(P1(-q.opm))} ${Math.abs(dm) < .5 ? '거의 그대로입니다' : dm < 0 ? '커졌습니다' : '작아졌습니다'}` : `영업이익률은 ${P1(y.opm)}에서 ${ro(P1(q.opm))} ${Math.abs(dm) < .5 ? '거의 그대로입니다' : dm > 0 ? '올랐습니다' : '내렸습니다'}`}. ${z}`, ev: EV, n: ['다음 분기에도 이 수준입니까?'], sp: 'opm'}); }
    /* 매출이 여러 분기 이어서 늘거나 줄 때 */
    const dn = yoyRun('rev', false), un = yoyRun('rev', true); if (dn >= 4) add({k: 'fall', tp: ['rev'], g: '매출', who: CEO, w: 2.7 + Math.min(1.2, dn / 8), q: `매출이 1년 전보다 줄어든 것이 ${dn}개 분기째입니다. 이번 분기는 ${W(y.rev)}에서 ${ro(W(q.rev))} 줄었습니다. ${PROJ.test(P.co[t][2]) ? '새로 딴 일이 줄어든 것입니까, 하던 일이 늦어진 것입니까?' : soft ? '고객이 줄어든 것입니까, 한 고객이 쓰는 돈이 줄어든 것입니까?' : X.a === '거래처' ? '판매량이 줄어든 것입니까, 값이 내린 것입니까?' : `${iga(X.a)} 덜 사는 것입니까, 다른 회사로 옮겨 간 것입니까?`}`, ev: [['매출', W(q.rev), W(y.rev), 'rev']], n: ['어느 분기에 바닥을 지난다고 봅니까?'], sp: 'rev'}); else if (un >= 6 && g >= 10) add({k: 'grow', tp: ['rev'], g: '매출', who: CEO, w: 2.4 + Math.min(1, g / 60), q: `매출이 1년 전보다 늘어난 것이 ${un}개 분기째이고, 이번에는 ${P1(g)} 늘었습니다. ${PROJ.test(P.co[t][2]) ? '새로 딴 일이 늘어난 것입니까, 하던 일의 진행이 빨라진 것입니까?' : soft ? '고객이 늘어난 것입니까, 한 고객이 쓰는 돈이 늘어난 것입니까?' : `있던 ${iga(X.a)} 더 사는 것입니까, 새로 팔기 시작한 곳이 있습니까?`}`, ev: [['매출', W(q.rev), W(y.rev), 'rev']], n: ['내년에는 지금보다 큰 매출과 견주게 됩니다. 그래도 늘어납니까?'], sp: 'rev'});
    if (ok && q.sga - y.sga >= 10 && q.sga / y.sga - 1 > Math.max(.2, g / 100 + .15) && main !== 's') add({k: 'sgaup', tp: ['sga'], g: '비용', who: CFO, w: 2.4, q: `판매비와 관리비가 1년 전 ${W(y.sga)}에서 ${ro(W(q.sga))} ${P1((q.sga / y.sga - 1) * 100)} 늘었습니다. ${rev} 이 가운데 ${eun(X.g)} 얼마나 늘었고, 언제 매출로 돌아옵니까?`, ev: [['판매비와 관리비', W(q.sga), W(y.sga), 'sga'], ['매출', W(q.rev), W(y.rev), 'rev']], n: ['이 가운데 한 번뿐인 것은 얼마입니까?'], sp: 'sga'});
    { let n = 0; while (n < 40 && at(n).op < 0) n++; if (n >= 4) add({k: 'lossrun', tp: ['loss'], g: '이익', who: CEO, w: 2.6 + Math.min(1, n / 12), q: `영업손실이 ${n}개 분기째 이어졌습니다. ${S('op') < 0 ? `최근 1년을 더하면 ${W(-S('op'))}입니다. ` : ''}${X.p === '판매가격' ? '어느 제품부터 이익이 납니까?' : `${X.p}, ${X.x} 가운데 무엇이 먼저 바뀌어야 흑자가 됩니까?`}`, ev: [...(S('op') < 0 ? [['영업손실, 최근 1년', W(-S('op')), '', 'op']] : []), ['영업손실, 이번 분기', W(-q.op), '', 'op']], n: ['흑자로 돌아서는 매출은 얼마입니까?'], sp: 'op'}); }
  }
  /* 영업이익 아래: 순이익이 크게 다를 때. 적자인 회사도 묻는다. 줄 이름은 더해서 맞는 회사만(below.js) */
  if (q.op != null && q.ni != null) {
    const d = q.ni - q.op, base = Math.max(Math.abs(q.op), 1), far = q.op >= 10 ? q.ni < q.op * .35 || q.ni > q.op * 1.25 : Math.abs(d) > Math.max(10, base * .4), dy = y.op != null && y.ni != null ? y.ni - y.op : null, nm = v => (v < 0 ? `손실 ${W(-v)}` : `이익 ${W(v)}`);
    if (far && Math.abs(d) >= 5) {
      const Z = LQ === '2026Q3' && B?.b?.length && Math.abs(B.b.reduce((s, z) => s + z[1], 0) - d) <= Math.max(2, Math.abs(d) * .02) ? [...B.b].filter(z => z[1] * d > 0).sort((a, b) => Math.abs(b[1]) - Math.abs(a[1]))[0] : null, big = Z && Math.abs(Z[1]) >= Math.abs(d) * .4 ? Z : null;
      const was = big ? (Math.abs(big[2]) < Math.abs(big[1]) * .03 ? '1년 전에는 거의 없던 몫입니다.' : `1년 전에는 ${big[2] < 0 ? '깎은' : '더한'} 돈이 ${W(Math.abs(big[2]))}이었습니다.`) : dy == null ? '' : Math.abs(dy) < 1 ? '1년 전에는 두 숫자가 거의 같았습니다.' : `1년 전에는 순이익이 영업이익보다 ${W(Math.abs(dy))} ${dy < 0 ? '적었습니다' : '많았습니다'}.`;
      const Q = {'금융손익': d < 0 ? (q.debt > 150 ? '이자로 나간 돈과 환율로 잃은 돈은 각각 얼마입니까?' : '환율 때문입니까, 가진 채권이나 파생상품의 값이 내린 것입니까?') : '환율 덕입니까, 받은 이자입니까, 가진 투자자산의 값이 오른 것입니까?', '기타손익': d < 0 ? '자산 값을 깎아 적은 것입니까, 소송이나 정리에 쓴 돈입니까?' : '무엇을 팔아 생긴 이익이고, 더 팔 것이 남아 있습니까?', '지분법과 관계기업': d < 0 ? '손실이 난 관계회사는 어디이고, 돈을 더 넣어야 합니까?' : '이익을 낸 관계회사는 어디이고, 그 돈이 배당으로 들어옵니까?', '법인세': d < 0 ? '이번에만 잡힌 세금이 있습니까, 다음 분기에도 이 비율입니까?' : '돌려받은 세금입니까, 앞으로 깎을 세금을 미리 잡은 것입니까?', '중단영업': '접은 사업은 무엇이고, 앞으로 더 나올 손익이 있습니까?'};
      const ask = big ? Q[big[0]] : d < 0 ? (q.debt > 200 ? '이자로 나간 돈은 얼마이고, 자산 값을 깎아 적은 것이 있습니까?' : dy != null && dy < 0 && Math.abs(dy) > Math.abs(d) * .6 ? '해마다 이만큼 나가는 돈은 무엇입니까?' : LOSSQ.find(([r]) => r.test(P.co[t][2]))?.[1] || (q.debt > 100 ? '이자로 나간 돈은 얼마이고, 나머지는 어디로 나갔습니까?' : q.op < 0 ? '실제로 나간 돈입니까, 장부 값을 깎아 적은 것입니까?' : '환율입니까, 투자자산입니까, 세금입니까?')) : dy != null && dy > 0 && dy > d * .6 ? '해마다 이만큼 들어오는 돈은 무엇입니까?' : '무엇을 팔았거나 어느 지분에서 들어온 이익입니까?';
      add({k: 'ni', tp: ['ni'], g: '순이익', who: CFO, w: 3.3 + Math.min(3, Math.abs(d) / base), q: `영업${nm(q.op)}, 순${nm(q.ni)}으로 ${W(Math.abs(d))} 차이가 납니다. ${big ? `그 사이에서 가장 크게 ${d < 0 ? '깎은' : '더한'} 것은 ${big[0] === '법인세' ? '법인세' : big[0]}, ${W(Math.abs(big[1]))}입니다. ` : ''}${was} ${ask}`, ev: [['영업이익', W(q.op), y.op != null ? W(y.op) : '', 'op'], ['순이익', W(q.ni), y.ni != null ? W(y.ni) : '', 'ni'], ...(big ? [[`${big[0]}이 이익에 준 영향`, W(big[1]), W(big[2])]] : [])], ...(big ? {docs: [['분기보고서 (2026.09)', B.no]], src: [], file: 0} : {}), n: ['이 가운데 다음 분기에 다시 나올 것은 얼마입니까?', '실제로 오간 현금은 얼마입니까?'], sp: 'ni'});
    }
  }
  if (!bank && q.rev > 0 && y.rev > 0) {
    const g = (q.rev / y.rev - 1) * 100, o4 = S('op'), c4 = S('cfo'), x4 = S('capex'), xp = S('capex', 4), r4 = S('rev'), f4 = S('fcf'), money = FIN.test(P.co[t][2]) || y.debt > 600 || thin(y) === '0';   // 금융 자회사가 큰 회사는 현금흐름과 빚의 뜻이 다르다
    /* 이익은 났는데 현금이 안 들어온 것. 재고 이야기는 여기서 하고 재고 일수 질문과 겹치지 않게 한다 */
    if (!money && o4 > 50 && c4 != null && c4 < o4 * .4) {
      const a = q.inv > 0 && y.inv > 0 ? q.inv - y.inv : 0, b = q.ar > 0 && y.ar > 0 ? q.ar - y.ar : 0, lack = o4 - c4, inv = a >= b && a > lack * .3, ar = !inv && b > lack * .3;
      add({k: 'cash', tp: ['cash', ...(inv ? ['inv'] : ar ? ['ar'] : [])], g: '현금과 투자', who: CFO, w: 4 + Math.min(2, lack / o4), q: `최근 1년 영업이익은 ${W(o4)}인데 영업으로 ${c4 < 0 ? `오히려 현금 ${iga(W(-c4))} 나갔습니다` : `들어온 현금은 ${W(c4)}입니다`}. ${inv ? `1년 사이 재고가 ${W(a)} 늘었습니다. 묶인 ${eun(X.s)} 언제 현금으로 바뀝니까?` : ar ? `1년 사이 매출채권이 ${W(b)} 늘었습니다. ${X.a}에게서 언제까지 받기로 했습니까?` : /조선|방산|건설|엔지니어링|장비|기계/.test(P.co[t][2]) ? '재고와 매출채권이 늘어난 것보다 더 모자랍니다. 미리 받았던 돈을 써서 줄어든 것입니까?' : '재고와 매출채권이 늘어난 것보다 더 모자랍니다. 세금과 이자로 나간 돈입니까, 거래처에 먼저 준 돈입니까?'}`, ev: [['영업이익, 최근 1년', W(o4), '', 'op'], ['영업현금흐름, 최근 1년', W(c4), '', 'cfo'], ...(q.inv > 0 ? [['재고자산', W(q.inv), y.inv > 0 ? W(y.inv) : '', 'inv']] : []), ...(q.ar > 0 ? [['매출채권', W(q.ar), y.ar > 0 ? W(y.ar) : '', 'ar']] : [])], n: ['올해 안에 풀리는 돈은 얼마입니까?'], sp: 'cfo'});
    }
    if (q.inv >= 20 && y.inv > 0 && q.invd != null && y.invd != null && q.invd - y.invd >= 12 && q.invd < 500 && q.invd / y.invd > 1.2) {
      const run = stepRun('inv'), up = q.inv > y.inv * 1.005, dn = q.inv < y.inv * .995;
      add({k: 'invd', tp: ['inv'], g: '재고와 외상', who: CFO, w: 2.5 + odd('invd') + (g < 0 ? 1.5 : 0), q: `재고 일수가 1년 전 ${D0(y.invd)}에서 ${ro(D0(q.invd))} 길어졌습니다. 재고는 ${up ? `${W(q.inv - y.inv)} 늘어 ${W(q.inv)}입니다` : dn ? `${W(y.inv - q.inv)} 줄었지만 파는 속도가 더 많이 느려졌습니다` : '1년 전과 거의 같은데 파는 속도가 느려졌습니다'}. ${up && run >= 3 ? `재고가 ${run}개 분기 이어서 늘었습니다. ${eul(X.s)} 언제부터 줄일 계획입니까?` : g < 0 ? (up ? `${X.s} 가운데 팔리지 않아 쌓인 것은 얼마입니까?` : `${eul(X.s)} 더 줄여야 합니까?`) : g > 15 ? `늘어난 ${eun(X.s)} 이미 주문을 받은 것입니까, 미리 만들어 둔 것입니까?` : `${eul(X.s)} 미리 늘려 둔 까닭이 있습니까?`}`, ev: [['재고 일수', D0(q.invd), D0(y.invd), 'invd'], ['재고자산', W(q.inv), W(y.inv), 'inv'], ['매출', W(q.rev), W(y.rev), 'rev']], n: ['완제품과 재료 가운데 어느 쪽이 늘었습니까?', '값을 깎아 적은 재고가 있습니까?'], sp: 'invd'});
    }
    /* 외상: 앞 분기와 견준 모양을 그대로 말한다 */
    if (q.ar >= 20 && y.ar > 0 && q.ard != null && y.ard != null && q.ard - y.ard >= 12 && q.ard / y.ard > 1.2 && q.ard < 600) {
      const a = [4, 3, 2, 1, 0].map(n => at(n).ard), full = a.every(v => v != null), r = a.map(v => (v == null ? null : Math.round(v))), step = full && r.every((v, i) => !i || v > r[i - 1]), l = r[3], n0 = r[4], jump = l != null && n0 - l > (n0 - r[0]) * .6;
      const shape = step ? '네 분기 이어서 길어졌습니다.' : l == null || l === n0 ? '' : n0 > l ? `앞 분기 ${l}일보다도 길어졌습니다.` : `앞 분기 ${l}일보다는 짧아졌습니다.`;
      const ask = q.ar < y.ar * .995 ? `받을 돈은 ${W(y.ar - q.ar)} 줄었지만 매출이 더 빨리 줄었습니다. 남은 매출채권 가운데 받기로 한 날이 지난 것은 얼마입니까?` : `${q.ar > y.ar * 1.005 ? `받을 돈은 ${W(q.ar - y.ar)} 늘어 ${W(q.ar)}입니다. ` : ''}${step ? `${X.a}에게 돈 받는 날을 늦춰 준 것입니까?` : jump ? `분기 끝에 ${ro(X.a)} 몰아 나간 매출이 있습니까?` : n0 < (l ?? 0) ? `1년 전 수준인 ${r[0]}일로 돌아오는 때는 언제입니까?` : `${X.a} 가운데 돈을 늦게 주는 곳이 늘었습니까?`}`;
      add({k: 'ard', tp: ['ar'], g: '재고와 외상', who: CFO, w: 2 + odd('ard'), q: `물건을 팔고 돈을 받기까지 1년 전에는 ${r[0]}일이 걸렸는데 지금은 ${n0}일입니다. ${shape} ${ask}`, ev: [['외상 일수', D0(q.ard), D0(y.ard), 'ard'], ...(l != null ? [['외상 일수, 앞 분기', `${l}일`, '', 'ard']] : []), ['매출채권', W(q.ar), W(y.ar), 'ar']], n: ['못 받을 것으로 본 돈은 얼마입니까?'], sp: 'ard'});
    }
    if (x4 > 30 && xp > 0 && r4 > 0 && x4 > xp * 1.5 && x4 / r4 > .04) { const v = ctx.inv; add({k: 'capex', tp: ['capex', ...(v ? ['iv' + v.no] : [])], g: '현금과 투자', who: CEO, w: 3 + Math.min(2, x4 / xp / 2), q: `최근 1년 설비투자는 ${ro(W(x4))} 그 앞 1년 ${W(xp)}보다 크게 늘었습니다. ${v ? `공시한 투자 가운데 가장 큰 것은 ${called(v.n)}, ${W(v.a / 1e8)}입니다. 여기에 지금까지 얼마를 썼습니까?` : c4 > 0 && x4 > c4 ? `같은 기간 영업으로 번 현금 ${W(c4)}보다 많습니다. 모자란 돈은 빌린 것입니까, 가진 현금을 쓴 것입니까?` : soft ? '큰 투자로 공시한 것은 찾지 못했습니다. 어디에 쓴 돈입니까?' : `큰 투자로 공시한 것은 찾지 못했습니다. 낡은 설비를 바꾼 것입니까, 새로 늘린 것입니까?`}`, ev: [['설비투자, 최근 1년', W(x4), W(xp), 'capex'], ...(c4 == null ? [] : [['영업현금흐름, 최근 1년', W(c4), '', 'cfo']])], n: ['다 지으면 해마다 감가상각비가 얼마나 늘어납니까?', '받아 줄 고객이 정해져 있습니까?'], sp: 'capex'}); }
    else if (xp > 100 && r4 > 0 && x4 != null && x4 >= 0 && x4 < xp * .45 && xp / r4 > .05) add({k: 'capcut', tp: ['capex'], g: '현금과 투자', who: CEO, w: 2.3, q: `최근 1년 설비투자는 ${ro(W(x4))} 그 앞 1년 ${W(xp)}의 절반도 되지 않습니다. 계획한 투자가 끝난 것입니까, 미룬 것입니까?`, ev: [['설비투자, 최근 1년', W(x4), W(xp), 'capex']], n: ['내년에는 어디에 얼마를 씁니까?'], sp: 'capex'});
    if (o4 < 0 && f4 < 0 && q.cash > 0) { const n = q.cash / (-f4 / 4); if (n < 14) add({k: 'run', tp: ['cash', 'fund'], g: '현금과 투자', who: CFO, w: 5 + (n < 6 ? 2 : 0), q: `최근 1년에 번 현금보다 ${iga(W(-f4))} 더 나갔고 가진 현금은 ${W(q.cash)}입니다. 이 속도면 ${n < 1.5 ? '한 분기 남짓' : `${Math.floor(n)}개 분기`} 쓸 돈입니다. ${y.cash > 0 && q.cash > y.cash * 1.1 ? `현금은 1년 전 ${W(y.cash)}보다 늘었습니다. ${less1(X.g) === '비용' ? '이 돈은 어디에 먼저 쓰고, 언제까지 버팁니까?' : `이 돈은 ${X.g}에 먼저 씁니까, 빚을 갚는 데 씁니까?`}` : y.cash > 0 && q.cash < y.cash * .6 ? `현금은 1년 사이 ${W(y.cash - q.cash)} 줄었습니다. ${eul(less1(X.g))} 줄입니까, 새로 돈을 모읍니까?` : `${less1(X.g)} 가운데 먼저 줄일 수 있는 것은 무엇입니까?`}`, ev: [['쓰고 남은 현금, 최근 1년', W(f4), '', 'fcf'], ['가진 현금', W(q.cash), y.cash > 0 ? W(y.cash) : '', 'cash'], ['영업이익, 최근 1년', W(o4), '', 'op']], n: ['주식을 새로 낼 계획이 있습니까?', '1년 안에 갚아야 할 돈은 얼마입니까?'], sp: 'cash'}); }
    if (!money && q.debt != null && y.debt != null && y.debt > 0 && q.debt - y.debt >= 25 && q.debt > 80 && q.debt < 3000 && q.liab != null && y.liab != null) { const less = q.eq != null && y.eq != null && q.eq < y.eq * .9; add({k: 'debt', tp: ['debt'], g: '현금과 투자', who: CFO, w: 2.5 + odd('debt') / 2 + (q.debt > 250 ? 1 : 0), q: `부채비율이 1년 전 ${P1(y.debt)}에서 ${ro(P1(q.debt))} 높아졌습니다. ${less ? `자본이 ${W(y.eq)}에서 ${ro(W(q.eq))} 줄었습니다. ${S('ni') < 0 ? `최근 1년 순손실이 ${W(-S('ni'))}입니다. 자본을 다시 채울 계획이 있습니까?` : q.op < 0 || S('ni') == null ? '손실이 쌓여 줄어든 것입니까, 다른 까닭이 있습니까?' : '배당이나 자기주식 때문입니까, 손실이 난 자산이 있습니까?'}` : `부채가 ${W(y.liab)}에서 ${ro(W(q.liab))} 늘었습니다. ${/조선|방산|건설|기계/.test(P.co[t][2]) ? '고객에게서 미리 받은 돈이 늘어난 몫은 얼마입니까?' : x4 > 0 && c4 != null && x4 > c4 && x4 - c4 > (q.liab - y.liab) * .3 ? '설비투자를 하느라 빌린 돈입니까? 이자는 한 해에 얼마입니까?' : q.inv > y.inv * 1.3 && q.inv - y.inv > (q.liab - y.liab) * .3 ? `${eul(X.s)} 사느라 빌린 돈입니까?` : '이자를 내는 빚은 얼마나 늘었습니까?'}`}`, ev: [['부채비율', P1(q.debt), P1(y.debt), 'debt'], ['부채총계', W(q.liab), W(y.liab), 'liab'], ...(q.eq != null && y.eq != null ? [['자본총계', W(q.eq), W(y.eq), 'eq']] : [])], n: ['1년 안에 갚을 돈은 얼마입니까?'], sp: 'debt'}); }
    else if (!money && q.cl > 0 && q.ca > 0 && q.cl > q.ca * 1.1 && q.cl > 50 && !/항공|통신|소매|전력|가스/.test(P.co[t][2])) add({k: 'liqr', tp: ['debt'], g: '현금과 투자', who: CFO, w: 2.3 + Math.min(1, q.cl / q.ca - 1), q: `1년 안에 갚을 유동부채는 ${W(q.cl)}인데 1년 안에 현금이 될 유동자산은 ${W(q.ca)}입니다. ${q.cash > 0 ? `가진 현금은 ${W(q.cash)}입니다. ` : ''}만기를 늘리기로 정한 빚이 있습니까?`, ev: [['유동부채', W(q.cl), y.cl > 0 ? W(y.cl) : '', 'cl'], ['유동자산', W(q.ca), y.ca > 0 ? W(y.ca) : '', 'ca']], n: ['올해 갚기로 한 돈은 얼마입니까?'], sp: 'cur'});
    if (!money && r4 > 0 && q.cash > 200 && q.cash > r4 * .5 && o4 > 0 && !ctx.inv) add({k: 'pile', tp: ['cash', 'pile'], g: '현금과 투자', who: CEO, w: 2.2, q: `가진 현금 ${W(q.cash)}은 최근 1년 매출의 ${P1(q.cash / r4 * 100)}입니다. ${y.cash > 0 && q.cash > y.cash * 1.3 ? `1년 전 ${W(y.cash)}보다 늘었습니다. ` : ''}${eul(soft ? '새 사업이나 인수' : '새 설비나 인수')} 위해 모으는 것입니까, 배당과 자기주식을 늘릴 수 있습니까?`, ev: [['가진 현금', W(q.cash), y.cash > 0 ? W(y.cash) : '', 'cash'], ['매출, 최근 1년', W(r4), '', 'rev']], n: ['꼭 남겨 두어야 하는 현금은 얼마입니까?'], sp: 'cash'});
    const G = LQ === '2026Q3' && vsPlace(P, t, 'opm'), R = G && vsPlace(P, t, 'rev'); if (G && R && G.n >= 10 && R.i <= Math.max(3, R.n * .15) && G.i > G.n * .6 && q.opm < 12) add({k: 'peer', tp: ['peer'], g: '경쟁', who: CEO, w: 3.2 + G.i / G.n, q: `${G.g} ${G.n}곳 가운데 매출은 ${R.i === 1 ? '첫 ' : R.i}번째인데 영업이익률은 ${G.i}번째입니다. 가장 덜 남는 사업은 무엇이고, 줄일 계획이 있습니까?`, ev: [['매출 순서', `${R.n}곳 중 ${R.i}번째`, R.was ? `${R.was}번째` : '', 'rev'], ['영업이익률 순서', `${G.n}곳 중 ${G.i}번째`, G.was ? `${G.was}번째` : '', 'opm']], n: ['이익률이 가장 높은 사업은 무엇입니까?'], sp: 'opm'});
  }
  /* 은행, 보험, 증권: 매출과 원가가 없으니 이익 숫자로 */
  if ((bank || !(q.rev > 0 && y.rev > 0)) && q.ni != null && y.ni != null && Math.max(Math.abs(y.ni), Math.abs(q.ni)) > 5) {
    const d = (q.ni / y.ni - 1) * 100, nn = vsNear(P, t, 1).n, ask = /은행/.test(nn) ? '이자에서 난 몫과 수수료에서 난 몫은 각각 얼마입니까?' : /보험/.test(nn) ? '보험에서 난 몫과 투자에서 난 몫은 각각 얼마입니까?' : /증권/.test(nn) ? '주식 거래 수수료, 투자은행, 가진 채권과 주식 가운데 어디에서 움직였습니까?' : /투자·신탁/.test(nn) ? '투자한 회사를 판 이익입니까, 장부 값이 바뀐 것입니까?' : '한 번뿐인 몫은 얼마이고, 배당에는 어떻게 반영합니까?';
    const s = q.ni >= 0 && y.ni > 0 ? `순이익이 1년 전 ${W(y.ni)}에서 ${ro(W(q.ni))} ${Math.abs(d) < 1 ? '거의 그대로입니다' : `${P1(Math.abs(d))} ${d > 0 ? '늘었습니다' : '줄었습니다'}`}.` : `1년 전에는 순${y.ni < 0 ? `손실 ${W(-y.ni)}` : `이익 ${W(y.ni)}`}이었는데 이번에는 순${q.ni < 0 ? `손실 ${W(-q.ni)}` : `이익 ${W(q.ni)}`}입니다.`;
    add({k: 'fin', tp: ['ni', 'profit'], g: '이익', who: CFO, w: 3, q: `${s} ${p.ni > 0 && q.ni > 0 && Math.abs(q.ni / p.ni - 1) > .1 ? `앞 분기 ${W(p.ni)}보다는 ${q.ni > p.ni ? '늘었습니다' : '줄었습니다'}. ` : ''}${ask}`, ev: [['순이익', W(q.ni), W(y.ni), 'ni'], ...(q.op != null ? [['영업이익', W(q.op), y.op != null ? W(y.op) : '', 'op']] : [])], n: ['못 받을 돈에 더 쌓을 계획이 있습니까?'], sp: 'ni'});
    if (q.roe != null && y.roe != null && Math.abs(q.roe - y.roe) >= 2 && Math.abs(q.roe) < 60 && Math.abs(y.roe) < 60) add({k: 'roe', tp: ['roe'], g: '이익', who: CEO, w: 2.4, q: `자기자본이익률이 1년 전 ${P1(y.roe)}에서 ${ro(P1(q.roe))} ${q.roe > y.roe ? '올랐습니다' : '내렸습니다'}. ${q.roe > y.roe ? '시장이 좋았던 덕을 빼면 몇 %입니까?' : '목표로 삼은 수준과 거기에 닿는 때를 말씀해 주시겠습니까?'}`, ev: [['자기자본이익률', P1(q.roe), P1(y.roe), 'roe']], n: ['자기자본을 더 쓸 곳이 있습니까?'], sp: 'roe'});
  }
}

/* ── 사업보고서와 공시에서 나오는 질문 ── */
function filings(ctx, add) {
  const {P, t, D, LQ, f, A, X, soft} = ctx; if (!f) return; const q = D[LQ], y = D[back(LQ, 4)], L = (f.deal || []).map((d, i) => ({...d, i}));
  if (f.r && !soft) {
    const M = plants(f), pick = M.filter(x => x.b && Math.abs(x.a - x.b) >= 12).sort((a, b) => Math.abs(b.a - b.b) - Math.abs(a.a - a.b))[0] || M.filter(x => x.a <= 60).sort((a, b) => a.a - b.a)[0] || M.filter(x => x.a >= 98).sort((a, b) => b.a - a.a)[0];
    if (pick) {
      const {a, b, n, i, ca, cb} = pick, up = b != null && a > b, mv = b != null && Math.abs(a - b) >= 5, cap = mv && ca > 0 && cb > 0 && (ca / cb > 1.3 || ca / cb < .77), iv = L.filter(d => d.live && d.k === 'inv' && !d.sub && same(n, d.n || '')).sort((a, b) => b.a - a.a)[0], nn = n === '공장' ? '공장' : n;
      const ask = cap ? `만들 수 있는 양도 ${ca > cb ? '늘었습니다' : '줄었습니다'}. 만든 양은 어떻게 바뀌었습니까?` : iv ? `${called(iv.n)}에 ${eul(W(iv.a / 1e8))} 투자하기로 공시했습니다. 다 지은 뒤 ${nn} 가동률은 어떻게 됩니까?` : a >= 95 ? `${n === '공장' ? '공장을' : `${nn} 쪽을`} 더 늘립니까, 이익이 많이 남는 주문을 골라 받습니까?` : a < 65 ? (up ? `${nn}에서 비어 있는 ${Math.round(100 - a)}%를 채울 주문이 있습니까?` : `${nn}에서 쉬는 설비를 줄이거나 다른 제품으로 돌릴 계획이 있습니까?`) : up ? `${nn}에서 더 만든 제품은 무엇이고 누가 사 갔습니까?` : `${nn} 주문이 줄어든 것입니까, 고객이 재고를 줄이는 것입니까?`;
      add({k: 'rate', tp: ['rate', ...(iv ? ['iv' + iv.no] : [])], g: '생산', who: BIZ, w: 2.6 + (b != null ? Math.min(2, Math.abs(a - b) / 14) : .3), src: ['m', i], q: `지난 사업보고서를 보면 ${nn} 가동률이 ${mv ? `${f.y - 1}년 ${pc(b)}에서 ${f.y}년 ${ro(pc(a))} ${up ? '올랐습니다' : '내렸습니다'}` : `${f.y}년 ${pc(a)}입니다`}. ${f.y >= 2026 ? '그 뒤로는' : '올해는'} 얼마입니까? ${ask}`, ev: [['가동률', `${pc(a)} (${f.y}년)`, b != null ? `${pc(b)} (${f.y - 1}년)` : '']], n: ['이번 분기만 보면 몇 %입니까?', '가동률이 1%p 움직이면 이익은 얼마나 움직입니까?']});
    }
  }
  if (f.r) {
    const C = (f.cust || []).map(c => { const x = c[2].find(z => z[1] != null && z[3] === '전체' && !z[4]); return {n: c[0], p: x?.[1], q: x?.[2]}; }).filter(c => c.p >= 15 && c.p <= 100).sort((a, b) => b.p - a.p)[0];
    if (C) add({k: 'cust', tp: ['cust'], g: '고객', who: BIZ, w: 3.3 + C.p / 25, quote: C.q, hit: C.n, q: `${f.y}년 매출의 ${pc(C.p)}가 ${C.n} 한 곳에서 나왔습니다. ${C.p >= 50 ? `${iga(C.n)} 주문을 줄이면 무엇으로 메웁니까?` : `올해 ${C.n} 비중은 커지고 있습니까, 다른 고객이 늘고 있습니까?`}`, ev: [[`${C.n} 매출 비중`, `${pc(C.p)} (${f.y}년)`, '']], n: ['다음 계약은 언제 다시 맺습니까?', '판매가격은 몇 달마다 정합니까?']});
    const sh = shareOf(f); if (sh) { const {i, j, a, b, ya, yb, nm, best} = sh; add({k: 'share', tp: ['share'], g: '경쟁', who: CEO, w: 3.6 + Math.min(2, Math.abs(a - b) / 4), src: ['c', `${i}.${j}`], q: `${nm ? `${nm} ` : ''}시장 점유율이 ${yb} ${pc(b)}에서 ${ya} ${ro(pc(a))} ${a < b ? '내렸습니다' : '올랐습니다'}. ${best ? `같은 기간 ${eun(best[0])} ${Math.abs(best[1]).toFixed(1)}%p ${best[1] > 0 ? '올랐습니다' : '내렸습니다'}. ` : ''}${a < b ? '덜 남는 일을 거른 것입니까, 경쟁에서 밀린 것입니까?' : best && best[1] < 0 ? `${best[0]}에서 넘어온 고객이 있습니까?` : '새로 얻은 고객은 어디입니까?'}`, ev: [['점유율', `${pc(a)} (${ya})`, `${pc(b)} (${yb})`], ...(best ? [[best[0] + ' 변화', `${best[1] > 0 ? '+' : '−'}${Math.abs(best[1]).toFixed(1)}%p`, '']] : [])], n: ['올해 목표 점유율이 있습니까?']}); }
  }
  const nmd = d => { const z = called(d.n); return `${d.sub && !z.startsWith(d.sub) ? d.sub + '의 ' : ''}${z}`; }, SR = d => ['d', d.i], told = new Set((A?.q || []).flatMap(x => x.src.map(z => z[2].slice(0, 10)))), work = s => /공사|재개발|재건축|정비사업|신축|증축|건설|척|건조/.test(s || '');
  const cut = L.filter(d => d.k === 'end' && d.a > 0 && d.d >= '20250926').sort((a, b) => b.a - a.a)[0]; if (cut) add({k: 'cut', tp: ['cut'], g: '계약', who: CEO, w: 6.5, src: SR(cut), q: `${ym(cut.d)}에 ${con(nmd(cut))} ${W(cut.a / 1e8)}어치가 해지됐다고 공시했습니다. ${work(cut.n) ? '이미 들인 공사비는 돌려받습니까?' : '이 계약 때문에 산 재료와 설비는 어떻게 합니까?'}`, ev: [['해지 금액', W(cut.a / 1e8), ''], ['해지 공시', ym(cut.d), '']], n: ['같은 고객의 다른 계약은 괜찮습니까?', '빠진 매출은 무엇으로 채웁니까?']});
  const end = L.filter(d => d.k === 'con' && !told.has((d.n || '').slice(0, 10)) && d.live && d.e?.length === 8 && days(NOW, d.e) <= 200 && days(NOW, d.e) >= 0 && d.p >= 8 && days(d.s, d.e) > 200).sort((a, b) => b.p - a.p)[0]; if (end) { const o = end.w ? L.filter(d => d.k === 'con' && d.live && d.i !== end.i && d.w === end.w && d.e > end.e).sort((a, b) => b.a - a.a) : []; add({k: 'end', tp: ['end', 'no' + end.no], g: '계약', who: BIZ, w: 4 + Math.min(2.5, end.p / 15), src: SR(end), q: `계약할 때 매출의 ${pc(end.p)}였던 ${con(nmd(end))}이 ${ym(end.e)}에 끝납니다. ${o.length ? `같은 고객과 맺은 ${o.length === 1 ? '' : `더 뒤에 끝나는 계약 ${o.length}건 가운데 가장 큰 `}${eun(con(nmd(o[0])))} ${ym(o[0].e)}까지입니다. 빠지는 일감을 이것으로 채울 수 있습니까?` : work(end.n) ? '이 현장이 끝나면 그 인력과 장비는 어느 일로 갑니까?' : /장비|라인|설비|시스템|구축|제작|용역|개발|프로젝트|플랜트|기기/.test(end.n || '') ? '이 일감이 끝난 자리를 채울 새 주문을 받아 두었습니까?' : `${who(end.w) ? `${wa(who(end.w))} ` : '같은 고객과 '}다시 맺고 있습니까? 뒤를 이을 큰 계약은 아직 공시에서 찾지 못했습니다. 언제쯤 정해집니까?`}`, ev: [['계약 금액', W(end.a / 1e8), ''], ['끝나는 때', ym(end.e), '']], n: ['다시 맺으면 값은 어떻게 바뀝니까?']}); }
  const nw = L.filter(d => d.k === 'con' && !d.fix && d.d > '20260930' && d.p >= 10 && d.a > 0).sort((a, b) => b.p - a.p)[0]; if (nw) add({k: 'new', tp: ['new', 'no' + nw.no], g: '계약', who: BIZ, w: 4.2 + Math.min(2, nw.p / 30), src: SR(nw), q: `${ym(nw.d)}에 ${who(nw.w) ? wa(who(nw.w)) + ' ' : ''}${con(nmd(nw))} ${eul(W(nw.a / 1e8) + '어치')} 맺었다고 공시했습니다. 최근 매출의 ${pc(nw.p)}입니다. ${nw.e && days(nw.d, nw.e) < 400 ? `${ym(nw.e)}까지 모두 매출로 잡힙니까?` : nw.e ? `${ym(nw.e)}까지 해마다 고르게 매출로 잡힙니까, 뒤로 몰려 있습니까?` : '언제부터 매출로 잡힙니까?'} ${work(nw.n) ? '정한 공사비로 자재 값이 오른 것까지 댈 수 있습니까?' : soft || X.c === '재료와 만드는 값' ? '지금 하는 일보다 많이 남는 계약입니까?' : `${iga(X.c)} 오르면 계약 값도 따라 오릅니까?`}`, ev: [['계약 금액', W(nw.a / 1e8), ''], ['최근 매출의', pc(nw.p), '']], n: ['미리 받는 돈이 있습니까?', '이 일을 할 자리와 사람이 있습니까?']});
  const iv = ctx.inv; if (iv && q?.cash > 0) { const a = iv.a / 1e8, r = a / q.cash; if (r >= .3 || iv.p >= 15) add({k: 'inv', tp: ['invest', 'iv' + iv.no], g: '현금과 투자', who: CEO, w: 4 + Math.min(2.5, r), src: SR(iv), q: `${nmd(iv)}에 ${eul(W(a))} 투자하기로 공시했습니다. 가진 현금은 ${W(q.cash)}입니다. ${r > 1 ? '모자란 돈은 빌립니까, 주식을 새로 냅니까?' : iv.e?.length === 8 ? `끝나는 때로 적은 ${ym(iv.e)}까지 해마다 얼마씩 나갑니까?` : '해마다 얼마씩 나갑니까?'} 다 마치면 ${soft ? '매출이 얼마나 늘어납니까?' : `${/물류|창고|사옥|연구소|센터/.test(iv.n) ? '비용이 얼마나 줄거나 매출이 얼마나 늡니까?' : '만들 수 있는 양이 얼마나 늘어납니까?'}`}`, ev: [['투자 금액', W(a), ''], ['가진 현금', W(q.cash), y?.cash != null ? W(y.cash) : '', 'cash']], n: ['지금까지 얼마를 썼습니까?', '받아 줄 고객이 정해져 있습니까?']}); }
  const M = topMat(f); if (M && !soft) { const one = M.s?.length === 1 && !M.m, big = M.a > 0; add({k: 'buy', tp: ['buy'], g: '재료', who: BIZ, w: 2.4 + M.p / 50 + (one ? 1 : 0), src: ['b', M.j], q: `지난 사업보고서를 보면 ${M.many ? (M.g && !/^\d|^제 ?\d|기말?$/.test(M.g) ? `${called(M.g, 24)}${/부문|사업|공장|본부/.test(M.g) ? '' : ' 부문'}에서 ` : '한 부문에서 ') : ''}사 온 재료의 ${pc(M.p)}가 ${M.nm}입니다. ${one ? `보고서에 적힌 사 오는 곳은 ${M.s[0][0]} 하나입니다. 여기에서 못 사게 되면 대신할 곳이 있습니까?` : `${M.nm} 값이 10% 오르면 이익은 얼마나 줄고, ${eul(X.p)} 올리는 데 몇 달이 걸립니까?`}`, ev: [['재료 비중', `${pc(M.p)} (${f.y}년)`, ''], ...(big ? [['산 금액', W(M.a), '']] : [])], n: [`${M.nm} 재고는 몇 달치입니까?`]}); }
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
export function words(near, f, q) {
  const ways = [...(f?.make || []).map(r => r.t), ...(f?.deal || []).map(d => d.n)].filter(z => /위탁 ?생산|CDMO|CMO/.test(z || '')).length;
  if (/의약품|바이오/.test(near) && ways >= 3) return lexOf('제약 원료·바이오');   // 남의 약을 만들어 주는 회사에 약값을 묻지 않는다
  if (near === '신약 연구와 바이오' && q?.op > 0) return lexOf(f?.make?.length ? '의약품' : near); const re = FITS[near]; if (!re || !f) return lexOf(near);
  const T = [...(f.make || []).map(r => r.t), ...(f.buy || []).map(b => `${b.i} ${b.use} ${b.g}`), ...(f.deal || []).map(d => d.n)].filter(Boolean); return T.length >= 3 && !T.some(z => re.test(z)) ? lexOf('') : lexOf(near);
}

/* 계약 묶음: 묶은 낱말은 파는 물건이 아니라 배 이름이나 고객의 사업일 때가 있다(수송선에 들어가는 보냉재). 이름에 그 말이 들었다고만 말한다 */
const bundle = x => (/^v:lta/.test(x.id) ? {...x, q: x.q.replace(/^올해 공시한 (.+?),? 공급계약이 (\d+)건/, (m, k, n) => `올해 공시한 계약 가운데 이름에 ‘${k}’${bat(k) ? '이' : '가'} 든 것이 ${n}건`), ev: (x.ev || []).map(([l, ...z]) => [l.replace(/^(.+?),? 공급계약$/, '이름에 ‘$1’ 든 계약'), ...z])} : x);

export function asks({P, t, D, f, LQ = '2026Q3', A = null, J = null, below = globalThis.BELOW?.co?.[t] || null}) {
  const near = vsNear(P, t, 1).n, out = [], ctx = {P, t, D, f, LQ, A, X: words(near, f, D[LQ]), B: below, soft: SOFT.test(P.co[t][2]) || SOFT.test(near), bank: /은행|증권$|보험|투자·신탁|금융 서비스|리츠/.test(near) || /은행|보험|증권/.test(P.co[t][2]), mixed: shifted(P, t), has: z => out.some(x => x.tp?.includes(z)), inv: (f?.deal || []).map((d, i) => ({...d, i, n: d.n || '시설투자'})).filter(d => d.k === 'inv' && !d.sub && d.live && d.a > 0).sort((a, b) => b.a - a.a)[0] || null};
  const V = (A?.q || []).filter(x => !badRate(x)).map(bundle), gone = new Set(V.flatMap(x => OVER[kindOf(x.id)] || [])); if (A?.r?.length) gone.add('rate');
  const add = o => gone.has(o.k) || out.push({id: o.k, sec: o.k === 'cut' ? 'gap' : 'floor', ...o, q: o.q.replace(/\s+/g, ' ').trim()});
  if (D[LQ]) numbers(ctx, add); filings(ctx, add);
  V.forEach(x => out.push({...x, k: x.id, tp: /^v:(amt|late)\d+$/.test(x.id) ? [`no${x.id.replace(/\D/g, '')}`] : VTP[kindOf(x.id)], docs: A.d})); jbAsks(J, out).forEach(x => out.push({...x, tp: JTP[x.id]}));
  /* 한 회사 안에서 같은 일을 두 번 묻지 않는다: 무거운 질문부터 넣고, 이미 물은 일이면 뺀다. 원문이 있는 것이 먼저 */
  const seen = new Set(), last = new Set(), uniq = answered(J, out).sort((a, b) => (b.src && b.docs?.length ? 1.5 : 0) + b.w - (a.src && a.docs?.length ? 1.5 : 0) - a.w || (a.id < b.id ? -1 : 1)).filter(x => { const l = x.q.split(/(?<=[.?]) /).at(-1).replace(/[\d,.]+/g, '#'); if (x.tp?.some(z => seen.has(z)) || last.has(l)) return false; x.tp?.forEach(z => seen.add(z)); last.add(l); return true; });
  /* 같은 갈래가 줄지어 나오지 않게, 이미 고른 갈래는 무게를 낮추며 하나씩 고른다 */
  const pick = (a, n) => { const s = {}, r = []; a = [...a]; while (a.length && r.length < n) { a.sort((p, z) => z.w - (s[z.g] || 0) * 1.6 - p.w + (s[p.g] || 0) * 1.6 || (p.id < z.id ? -1 : 1)); const x = a.shift(); if ((s[x.g] = (s[x.g] || 0) + 1) <= 3) r.push(x); } return r; };
  return [...pick(uniq.filter(x => x.sec !== 'gap'), 8), ...pick(uniq.filter(x => x.sec === 'gap'), 8)];
}

/* 업종에서 늘 묻는 것: 질문만 둔다. 위에서 이미 물은 것과 겹치면 빼고, 회사 질문이 많은 곳은 두 개만 */
const COMMON = {q: '올해 전체 실적을 지난해와 견주면 어디쯤으로 봅니까?', who: CEO}, PAY = {q: '배당과 자사주 계획에 바뀐 것이 있습니까?', who: CFO};
export function usual(ind, L = [], X = lexOf(ind)) { const u = X.u.map(q => ({q, who: BIZ})), T = L.map(x => x.q).join(' '), dup = q => (/가동률|주문|일감/.test(q) && /일감|주문/.test(T) && /일감|주문/.test(q)) || (/재고/.test(q) && /재고/.test(T)) || (/관세/.test(q) && /관세/.test(T)) || (/임상/.test(q) && /임상/.test(T)) || [[/원가율/, /원가율이? ?높/], [/구리 값/, /구리 값/], [/서버에 쓰는/, /AI 사업|인프라 투자/], [/계열사 밖/, /삼성전자가 아닌|그룹 밖/], [/월 요금/, /월 요금|요금제/], [/가동률이 바뀌면/, /고객사가 생산을/], [/자회사가 있습니까/, /자회사를 팔/], [/가장 큰 고객/, /고객.{0,12}매출/]].some(([x, y]) => x.test(q) && y.test(T)), a = u.filter(x => !dup(x.q)), n = L.length >= 5 ? 1 : 2, r = a.slice(0, n); if (r.length < n) r.push(COMMON); if (r.length < n) r.push(PAY); return r.map((x, i) => ({...x, id: `u${u.indexOf(x) < 0 ? `c${i}` : u.indexOf(x)}`})); }
