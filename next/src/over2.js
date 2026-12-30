// 새 개요(ProOver2.jsx, 시안 나)의 셈. 고르고 줄 세우기만 한다. 숫자와 문장은 다른 화면이 쓰는 함수에서 그대로 받아서, 화면끼리 어긋나지 않는다
//   goods(P, t, f)         무엇을 팔아 버나: {h 제목, col 금액 칸 이름, note, r: [{id, n, g 풀이, a, p}]} 또는 null
//   owes(P, t, D, bm)      빚과 현금: {h, was 앞 칸 이름, r: [{id, t, b, a, u}]} 또는 null
//   whyOf(P, t, D, s)      첫 줄(ProJb 의 topOf)에서 가장 큰 까닭만 남긴 문장
//   onceSay(...)           한 번뿐인 돈 [있음|없음|확인 못 함, 문장]
//   hardOf(P, t, D)        견줄 때: {id, s} 또는 null
//   yearEv(P, t, X)        올해 큰일 셋: [{id, no, d, t, s 작은 글, a 금액 글, x}]
//   daysOf(P, t, X)        다가오는 날 하나나 둘: [{id, no, d, t, a}]
// 시험: python3 -B tools/audit/g.py
import {topEv, sizeOf, capItem} from './topev';
import {rateOf, evLine} from './evline';
import {comeOf, firstDay, due, left, saidOf, ASOF} from './mktday';
import {clearNow, nameNow, CUT, DULL} from './pronow';
import {named} from './gloss';
import {allMoves} from './bigmove';
import {splitNote, cutNow, again} from './prosplit';
import {mixOf} from './newco';
import {equitySay} from './pronote';
import {rareSay, easy} from './nicname';
import {agoOf, fySay, fyOf, noNum, wasOf} from './prowas';
import {won, evFind} from './ProEvh';
import {stakeOf} from './stake';
import {KICS} from './prokics';
import LD9 from './longdebt.json' with {type: 'json'};
import {overOf, haltOf, wasTag, isLate, lateOf, lateWhy} from './live';
import {eaOf} from './pledge';
import O9 from './once9.json' with {type: 'json'};   // tools/once9.py: 주석의 석 달 칸과 현금흐름표의 조정 줄
import {isExt, isRen, rumOf} from './evmore';
import {hide, ceoSay} from './people';
import {verdict} from './nowbig';
import {stateOf} from './prostate';

export const LQ = '2026Q3', FINW = /은행|증권|보험|투자·신탁/;
/* 금융지주는 업종이 '지주·투자'라 이름까지 본다 */
export const finOf = (P, t) => FINW.test(P.co[t][2]) || !P.dt?.[t] && /금융|은행|증권|보험|생명|화재|캐피탈|카드|저축/.test(P.co[t][0].replace(/전자금융/, '')) && /지주|투자|금융/.test(P.co[t][2]);
const YE = '2025Q4', bat = s => { const c = String(s).replace(/\([^)]*\)$|[^가-힣A-Za-z0-9]+$/g, '').trim().at(-1)?.charCodeAt(0); return c >= 0xac00 && c <= 0xd7a3 ? (c - 0xac00) % 28 : 0; };
const eok = v => won(Math.round(Math.abs(v) * 1e8)) || '0';

/* ── 무엇을 팔아 버나 ── */
const span = z => (z.yr ? `${z.yr}년` : !z.m ? '1~9월' : z.m[0] < 2026 ? `지난 ${z.m[1]}월~9월` : `${z.m[1]}~9월`), ETC = /^(?:기\s?타|그 ?[외밖]|그 밖)/;
const KO = /[가-힣]{2}/, clip9 = (n, N = 30) => { const x = n.replace(/,(?=[^\s\d])/g, ', ').replace(/\s+/g, ' ').trim(); if (x.length <= N) return x; const L = x.replace(/ 등$/, '').split(/, | 및 /), out = []; for (const w of L) { if (out.join(', ').length + w.length > N - 6) break; out.push(w); } const h = out.join(', '), k = h.replace(/\([^)]*$/, '').trim(); return `${k || x.slice(0, N - 4).replace(/\s\S{0,5}$/, '').replace(/\([^)]*$/, '').trim()} 등`; };
/* 괄호 안의 풀이는 작은 글로. 앞이 영어이고 괄호 안이 우리말이면 우리말을 이름으로: Beauty(화장품) */
const paren = n => { const m = /^([^()]{2,24}?) ?\(([^()]+)\)$/.exec(n.trim()); return !m ? {n: clip9(n), g: ''} : !KO.test(m[1]) && KO.test(m[2]) && m[2].length <= 20 ? {n: m[2].trim(), g: m[1].trim()} : {n: m[1].trim(), g: clip9(m[2], 26)}; };
/* 묶음마다 줄이 하나뿐이고 묶음 이름이 더 알아보기 쉬우면 묶음을 이름으로, 품목을 작은 글로 (자동차용 축전지, 배터리) */
const naming = R => R.map(x => { const g = String(x[0] || '').split(', ')[0].trim(), n = String(x[1] || '').replace(/\s+/g, ' ').trim(), sole = g && R.filter(z => String(z[0] || '').split(', ')[0].trim() === g).length === 1; if (sole && KO.test(g) && !DULL.test(g) && !CUT.test(n) && g.length <= 20 && g !== n && (g.includes(n) || n.length <= 4 || n.length > 20)) return {n: g, g: g.includes(n) ? '' : clip9(n, 26)}; return {n: nameNow(x)}; });
const same9 = L => { const m = new Map(); L.forEach(x => { const k = x.n.replace(/\s/g, ''), o = m.get(k); if (o) { o.a += x.a; o.p += x.p; o.i.push(...x.i); if (o.g !== x.g) o.g = ''; } else m.set(k, {...x, i: [...x.i]}); }); return [...m.values()]; }, glue = n => /^[가-힣](?: [가-힣])+$/.test(n) && n !== '판 것' ? n.replace(/ /g, '') : n, scrub = n => glue(n.trim()).replace(/^\$[\d,.]+ ?/, '').replace(/^\(([^()]+)\)$/, '$1').replace(/^(?:\((?:주|유|차세대|상품|제품|\d+)\)|㈜) ?|[《》]|㈜$|\((?:주|유)\)$/g, '').replace(/^[\s.\-·ㆍ*]+|[\s*]+$/g, '').trim() || '기타';
const lines = (t, L) => { const m = new Map(); L.forEach(({n, g, a, p, i}) => { const k = n.replace(/\s/g, ''), o = m.get(k); if (o) { o.a += a; o.p += p; o.i.push(i); } else m.set(k, {n, g, a, p, i: [i]}); }); return same9([...m.values()].map(o => { o.n = scrub(o.n); if (o.g) return o; const w = named(t, o.n), g = w !== o.n && /^(.*\S) \(([^()]{1,30})\)$/.exec(w); return {...o, ...(g ? {n: clip9(g[1]), g: g[2]} : paren(o.n))}; })); };
export function goods(P, t, f) {
  if (!f) return null; const W = f.now || f.nowf, S = f.sold, good = W && !W.ch && clearNow(W), full = S && !S.gp && S.k >= .9 && S.k <= 1.1;
  const R = (k, Z, L, o) => { const A = lines(t, L.map((r, i) => ({...r, i})).filter(x => x.a != null && x.p != null && Math.abs(x.p) >= .05)); return A.some(x => x.a > 0 && !CUT.test(x.n) && !DULL.test(x.n) && !ETC.test(x.n)) && {k, Z, A, ...o}; };
  const now = () => W && R('w', W, naming(W.r).map((z, i) => ({...z, a: W.r[i][3], p: W.r[i][4]})), {h: W.ch ? '어디에 팔아 버나' : '무엇을 팔아 버나', first: W.ch ? '파는 곳' : '제품이나 서비스', col: `${span(W)} 매출`, note: [W.sep && '자회사를 뺀 매출', W.up && '서로 판 것을 빼기 전'].filter(Boolean).join(', ')});
  const div = () => { const V = f.div; if (!V?.r?.length) return null; const n = V.r.reduce((a, r) => a + r[1], 0); return R('v', V, V.r.map(x => ({n: x[0], a: x[1], p: x[1] / n * 100})), {h: '무엇을 팔아 버나', first: '부문', col: `${span(V)} 매출`, note: V.x ? '서로 판 것을 빼기 전' : ''}); };
  const year = () => S?.r?.length && (S.gp || S.k == null || S.k >= .7) && R('s', S, naming(S.r).map((z, i) => ({...z, a: S.r[i][3], p: S.r[i][4]})), {h: S.gp ? '무엇으로 버나' : S.ch ? '어디에 팔아 버나' : '무엇을 팔아 버나', first: S.ch ? '파는 곳' : '제품이나 서비스', col: `${f.y}년 ${S.gp || '매출'}`, note: full || S.gp ? '' : S.k == null ? '회사 매출과 맞춰 보지 못한 표' : S.k < 1 ? `회사 매출의 ${Math.round(S.k * 100)}%를 담은 표` : '서로 판 것을 빼기 전'});
  const z = (good || !f.div ? now() || div() : div() || now()) || year(); if (!z) return null; const A = z.A;
  const cut = x => x.a < 0 || CUT.test(x.n), rest = x => ETC.test(x.n) || DULL.test(x.n) && !x.n.includes(' '), pos = A.filter(x => !cut(x)).sort((a, b) => rest(a) - rest(b) || b.a - a.a), neg = A.filter(cut), N = 5 - (neg.length ? 1 : 0), out = pos.length > N ? pos.slice(0, N - 1) : pos, sum = (L, n) => ({n, g: '', a: L.reduce((s, x) => s + x.a, 0), p: L.reduce((s, x) => s + x.p, 0), i: L.flatMap(x => x.i), more: L.length});
  if (pos.length > N) out.push(sum(pos.slice(N - 1), `그 밖 ${pos.length - N + 1}가지`)); if (neg.length === 1) out.push(neg[0]); else if (neg.length) out.push(sum(neg, '빼는 줄'));
  const all = out.reduce((s, x) => s + x.p, 0); if (!z.note && Math.abs(all - 100) > 3) z.note = '서로 판 것을 빼기 전 비중';
  if (P.cur?.[t]) z.pct = 1;   // 달러로 적는 회사는 금액 칸을 뺀다
  return {...z, r: out.map(x => ({...x, id: `g:${z.k}:${x.i.join(',')}`}))};
}

/* ── 빚과 현금 ── 금융회사는 고객 돈으로 장사를 해서 갚을 빚을 세지 않는다. 자산과 빚, 자본을 대신 보인다 */
const LOAN = /차입금|차입부채|사채/, NEARB = /유동성|단기|^유동|1년/;
/* 지난 결산 말이 달력의 어느 분기 칸인가, 이번 분기 말은 몇 월인가 (결산 달이 3으로 나누어떨어지지 않으면 분기가 한두 달 어긋난다) */
const endOf = m => { const q = Math.ceil(m / 3); return q < 3 ? `2026Q${q}` : q === 3 ? '2025Q3' : YE; }, monOf = m => 9 - (m % 3 ? 3 - m % 3 : 0);
/* 그 안에 든 사채의 이름과 금액: 긴 빚에서 1년 안에 갚을 빚으로 자리를 옮긴 전환사채가 없어진 것처럼 읽히지 않게 (제노코 44억) */
const bond9 = (L, all) => { const A = (L || []).filter(z => /사채/.test(z[0]) && !/차입/.test(z[0]) && z[1] >= .5).sort((a, b) => b[1] - a[1]); return A.slice(0, 2).map(z => `${z[0].replace(/^유동성?|^비유동성?|의?(?:유동|비유동)성?(?:대체)?부분$|\(.*$/g, '') || '사채'} ${Math.abs(z[1] - all) < .1 ? '' : z[1] >= 1e4 ? `${Math.floor(Math.round(z[1]) / 1e4)}조 ${(Math.round(z[1]) % 1e4).toLocaleString('ko-KR')}억` : z[1] >= 10 ? `${Math.round(z[1]).toLocaleString('ko-KR')}억` : `${+z[1].toFixed(1)}억`}`.trim()).join(', '); };
export function owes(P, t, D, bm) {
  const r = D?.[LQ]; if (!r) return null; const fm = +P.co[t][4] || 12, dec = fm === 12, dt0 = P.dt?.[t], fin = finOf(P, t), y = D[endOf(fm)], new9 = !y && dt0 && !dt0[2] && !dt0[3], dt = new9 ? dt0.map((v, i) => (i === 2 || i === 3 ? null : v)) : dt0, out = [], put = (id, tx, b, a, u) => { if (a != null) out.push({id, t: tx, b: b ?? null, a, u}); };
  if (dt) { const nm = dt[7] && !/차입금과 사채/.test(dt[7]) ? `1년 안에 갚을 ${dt[7]}` : '1년 안에 갚을 빚'; put('n:due', nm, dt[3], dt[1]); if (dt[8] && out[0]) out[0].least = 1; if (out[0] && !fin) out[0].g = bond9(dt[5], dt[1]); }
  const L = fin || !dec ? null : allMoves(bm).filter(x => x.m.z === 'bs' && LOAN.test(x.m.k.replace(/\s/g, '')) && !(NEARB.test(x.m.k.replace(/\s/g, '')) && !/비유동/.test(x.m.k)) && x.m.a >= 0 && x.m.b >= 0 && !(dt && Math.abs(x.m.b - dt[1]) < 1)).sort((a, b) => b.m.p - a.m.p)[0], ld = fin ? null : LD9[t];
  /* 1년 넘게 남은 빚은 재무상태표의 비유동부채에서 모두 더한 것(tools/longdebt.py). 못 읽은 곳만 앞처럼 크게 움직인 줄로 (그리티 375억, 한세실업 1,119억) */
  if (ld && (ld[0] > .5 || ld[1] > .5)) { put(L ? `j:y:${L.id}` : 'n:liab', '1년 넘게 남은 빚', new9 ? null : ld[1], ld[0]); out.at(-1).g = bond9(ld[2], ld[0]); if (ld[3]) out.at(-1).least = 1; }
  else if (!ld && L) put(`j:y:${L.id}`, L.m.k.replace(/^\d+[.)]\s*|^[ⅠⅡⅢⅣⅤ가-하]\.\s*/, '').replace(/,? ?총액$/, ''), L.m.a, L.m.b);
  if (dt) put('n:rdy', '바로 쓸 돈', dt[2], dt[0]);
  for (const z of stakeOf(t).slice(0, 1)) if (!(z.n.length > 30)) { put('n:assets', `${z.n} 지분 ${z.h}%`, new9 ? null : z.b || null, z.a); if (out.at(-1)) out.at(-1).g = `자기자본의 ${Math.round(z.p)}%`; }
  { const k = KICS[t], p1 = v => `${(+v).toFixed(1)}%`; if (k) { put('n:liab', k[4] ? '지급여력비율, 경과조치 적용 후' : '지급여력비율', k[1], k[0], 'pct'); out.at(-1).g = [k[4] ? `적용 전 ${p1(k[4])}` : '', k[6] ? '잠정치' : ''].filter(Boolean).join(', '); } }
  if (!dt) { if (fin) put('n:assets', '자산총계', y?.assets, r.assets); put('n:liab', '부채총계', y?.liab, r.liab); if (fin) put('n:eq', '자본총계', y?.eq, r.eq); else put('n:cash', '현금성자산', y?.cash, r.cash); }
  if (!fin) { if (r.debt != null) put('n:debt', '부채비율', y?.debt, r.debt, 'pct'); else if (r.eq != null) put('n:eq', '자본총계', y?.eq, r.eq); }
  return out.length ? {h: fin ? '자산과 빚' : '빚과 현금', was: dec ? '작년 말' : '지난 결산 말', now: `${monOf(fm)}월 말`, r: out, two: out.some(x => x.b != null)} : null;
}

/* ── 견줄 때 ── 1년 전과 그대로 견주기 어려운 까닭 하나 */
const first = (s, n) => (s.match(/.*?[요다]\.(?= |$)/g) || [s]).slice(0, n).join('').trim();
export function hardOf(P, t, D) {
  const r = D?.[LQ], y = agoOf(D, LQ), c = cutNow(P, t);
  if (c && (c.k === 'born' || !again(P, t))) return {id: 'j:y:spn', s: splitNote(P, t).replace('YoY와 최근 1년(LTM), 재고일수를', 'YoY를')};
  const m = mixOf(t, {rev: r?.rev, was: y?.rev}); if (m) return {id: 'j:y:nbr', s: `${m.head}${bat(m.head) ? '이' : '가'} 섞여 있어 1년 전과 그대로 견주기 어려워요.`};
  const e = equitySay(P, t); if (e) return {id: 'j:y:eqr', s: e};
  if (r && !y) return {id: 'o:hard', s: r.ago === null ? '회사가 지난해 값을 다시 적었는데 이 분기 것은 아직 없어요. 그래서 1년 전과 견주지 않아요.' : '1년 전 같은 분기의 숫자가 없어 견주지 못했어요.'};
  const z = fySay(P, t); if (z && !noNum(P, t)) return {id: 'o:hard', s: first(z, fyOf(P, t) ? (/어긋나/.test(z) ? 3 : 2) : 2), all: z};
  if (wasOf(P, t)?.say) return {id: 'o:hard', s: '회사가 지난해 값을 다시 적었어요. 다시 적은 값과 견줬어요.'};
  return null;
}

/* ── 가장 큰 까닭 ── */
const numW = x => { const m = /(−)?(?:([\d,.]+)조)? ?(?:([\d,.]+)억)?/.exec(x) || [], f = z => +(z || '0').replace(/,/g, ''); return (m[1] ? -1 : 1) * (f(m[2]) * 1e4 + f(m[3])); };
const cutS = x => (String(x || '').match(/.*?(?:[요다]|\))\.(?= |$)/g) || []).map(z => z.trim());
export function whyOf(s, G, r, y) {
  const a = cutS(s), i = a.findIndex(z => /가장 크게|서로 메우는/.test(z)); if (i < 0) return ''; const all = (G || []).flatMap(g => g.a), los = r?.ni < 0 && y?.ni < 0;
  /* 까닭은 하나만: 다음 '가장 크게'가 나오기 앞까지 */
  let e = i + 1; while (e < a.length && !/가장 크게|섞인 숫자예요/.test(a[e])) e++; let x = a.slice(i, e).join(' ');
  if (/^손실을 가장/.test(x)) x = `순${x}`; else if (/^가장 크게/.test(x)) x = `${los ? '순손실을' : '순이익을'} ${x}`;
  /* 원가율은 얼마에서 얼마로 바뀌었는지까지 */
  const w = all.find(z => /opw$/.test(z.id)), k = /^(영업(?:이익|손실)을 가장 크게 (늘린|줄인|키운) 것은 (?:오른|내린) 원가율이에요)\((.+)\)\.$/.exec(x), q = k && w?.L?.find(z => /rate$/.test(z.k));
  if (q?.a != null && q?.b != null && q.pct) return `${k[1]}. ${q.b.toFixed(1)}%에서 ${q.a.toFixed(1)}%로 ${q.a > q.b ? '올라' : '내려'} ${/손실/.test(k[1]) ? `손실을 ${k[3]}` : k[3].replace(/원$/, '원을')} ${{늘린: '늘렸어요', 줄인: '줄였어요', 키운: '키웠어요'}[k[2]]}.`;
  /* 영업이익이라고만 하면 한 단계 더: 비용에서 같은 쪽으로 가장 크게 움직인 줄 */
  if (/영업(?:이익|손실)이 (?:늘어난|줄어든) 것이에요\.$/.test(x)) { const o = all.map(z => /(영업비용|판관비)에서 크게 움직인 것은 (.+?)(?:이에요|예요)/.exec(z.s)).find(Boolean), up = r.op > y.op, it = o && o[2].split(/(?<=\)), /).map(z => /^(.+)\((.+?) 원 → (.+?) 원\)$/.exec(z)).filter(Boolean).find(z => (numW(z[3]) < numW(z[2])) === up); if (it) x += ` ${o[1]}에서 ${up ? '줄어든' : '늘어난'} 것 가운데 가장 큰 것은 ${it[1]}(${it[2]} 원 → ${it[3]} 원)${bat(it[1]) ? '이에요' : '예요'}.`; }
  /* 묶음 이름(기타손익, 금융손익)이면 그 안에서 크게 움직인 줄까지 */
  const b = /(기타손익|금융손익)/.exec(x), n = b && all.map(z => /항목은 (?:(기타손익|금융손익) 안의 )?(.+)이에요/.exec(z.s)).find(z => z && (!z[1] || z[1] === b[1])); const n1 = n?.[2].split(/(?<=원(?: (?:이익|손실))?\)), /)[0]; if (n1 && !x.includes(n1.split('(')[0].slice(0, 4))) x += ` ${n[1] ? `${n[1]}에서` : '주석에서 같은 쪽으로'} 크게 움직인 것은 ${n1}이에요.`;
  return x;
}

/* ── 한 번뿐인 돈 ── 재무 탭 순이익 옆 칸의 '처분과 손상' 줄이 있으면 있음, 주석을 다 읽어 없다고 밝혀진 곳만 없음, 나머지는 확인 못 함 */
const side9 = v => (v < 0 ? '손실' : '이익'), amt9 = v => `${Math.abs(v) < 10 ? `${+Math.abs(v).toFixed(1)}억` : eok(v)} 원`;
const RARE9 = /처분|손상|환입|소송|배상|보험차익|재해|염가|채무(?:면제|조정)|위약|매각|과징금|퇴직/, NOT9 = /중단 ?영업|감가상각|주당|포괄|현금/;
export function onceRows(rows, grp) { const stop = (grp || []).find(g => g[0] === '중단영업'); return [...(stop && Math.max(Math.abs(stop[1]), Math.abs(stop[2])) >= .5 ? [['중단영업손익', stop[1], stop[2]]] : []), ...(rows || []).filter(r => RARE9.test(r[0].replace(/\s/g, '')) && !NOT9.test(r[0].replace(/\s/g, '')) && !/(?:매각|처분|매입|취득)(?:대금|금액|가액)?$/.test(r[0].replace(/\s|\([^)]*\)/g, '')))]; }   // '유형자산매각'만 적은 줄은 특수관계자에게 판 값이지 이익이 아니다 (삼익THK)
/* 주석의 이름과 값(이익 +, 손실 −)을 한 마디로 */
const w9 = ([n0, v]) => { const n = /손상차손(?:및|과|\(|,|\/)+환입/.test(n0.replace(/\s/g, '')) ? n0.replace(/\s/g, '').replace(/손상차손.*$/, v < 0 ? '손상차손' : '손상차손환입') : n0, minus = /손실|손상|차손|전입|비용|배상(?!.*수익)|과징금|벌금|퇴직금/.test(n) && !/환입/.test(n), e = /손상차손.*환입|환입.*손상/.test(n) && v > 0 ? easy(n, v).replace(/(?:의 )?값을 깎은 손실|손실$/, m => (m.includes('깎은') ? ' 값을 깎았던 것을 되돌린 이익' : '되돌린 이익')) : easy(n, v); return v === 0 ? '' : minus && v > 0 || !minus && v < 0 ? `앞서 잡은 ${e} 되돌림 ${amt9(v)}` : `${e} ${amt9(v)}`; };
const top9 = L => { const seen = []; return [...L].sort((a, b) => Math.abs(b[1]) - Math.abs(a[1])).filter(r => Math.abs(r[1]) >= .5 && !seen.some(v => Math.abs(v - Math.abs(r[1])) < .06) && seen.push(Math.abs(r[1]))); };
/* 석 달에는 없거나 작지만 1~9월로는 큰 것 (콜마비앤에이치가 콜마스크를 판 이익 165억) */
const nine9 = z => top9([...(z?.y || []).filter(r => !(z.q || []).some(k => k[0].replace(/\s/g, '') === r[0].replace(/\s/g, ''))), ...(z?.q || []).filter(r => Math.abs(r[2]) > Math.abs(r[1]) * 1.5).map(r => [r[0], r[2]])]);
/* 1년 전 같은 석 달에도 비슷하게(절반에서 두 배) 난 것은 해마다 나는 돈이다 (웅진 상조 해약이익 58억, 1년 전 56억) */
const sq9 = s => s.replace(/\s|\([^)]*\)/g, ''), sim9 = (a, b) => a * b > 0 && b / a >= .5 && b / a <= 2;
/* 못 받을까 봐 잡아 둔 비용(대손)이 되돌아온 것 {n, a 이번, b 1년 전} 억, 비용이 +. 판관비 표의 합이 손익계산서와 맞는 회사만 (KCC건설 −142억) */
export const badBack = t => { const w = globalThis.PROJB?.[t]?.opw, z = w?.i?.find(x => /대손|기대신용|채권.*손상/.test(x[0]) && !/기타의?대손/.test(x[0].replace(/\s/g, '')) && x[1] < -.95); return z && !sim9(z[1], z[2]) ? {n: z[0], a: z[1], b: z[2]} : null; };
export function onceSay(rows, grp, N, ni, t, fm = 12) {
  const z = O9[t], per = fm === 12 ? '1~9월' : '이번 사업연도에 9월까지', S = new Set((z?.s || []).map(r => sq9(r[0]))), R = (rows || []).filter(r => !S.has(sq9(r[0])) && !sim9(r[1], r[2])), cut = (rows || []).filter(r => !R.includes(r) && RARE9.test(sq9(r[0]))), big = [], n0 = Math.abs(ni) || 0;
  if (z?.t) big.push(`회사나 지분을 판 ${z.t[0][0]} ${amt9(z.t[0][1])}`);
  else for (const x of N?.i || []) if (/처분|매각/.test(x[0]) && /이익|손실|차익|차손/.test(x[0]) && !/매출채권|환율/.test(x[0]) && !S.has(sq9(x[0])) && Math.abs(x[1]) >= Math.max(5, n0 * .2) && Math.abs(x[2]) < Math.abs(x[1]) * .3 && !R.some(r => sq9(r[0]) === sq9(x[0]))) big.push(w9([x[0], x[1]]));
  const b = badBack(t); if (b && -b.a >= Math.max(1, n0 * .05)) big.push(`못 받을까 봐 잡아 둔 비용(대손)이 되돌아온 이익 ${amt9(b.a)}`);
  let o = once0(R, grp, N, ni, t, fm); if (o[0] === '있음' && !o[1].includes(per)) { const L = nine9(z).filter(r => !S.has(sq9(r[0])) && Math.abs(r[1]) >= Math.max(5, n0 * .05) && !o[1].includes(amt9(r[1]))); if (L.length) o = [o[0], `${o[1].replace(' 순이익에 견주면 작아요.', '')} ${per}로는 ${L.slice(0, 2).map(w9).join(', ')}도 있어요.`]; }
  if (big.length) return ['있음', `${big.slice(0, 2).join(', ')}이에요.${o[0] === '있음' ? ` 이 밖에 ${o[1].replace(' 순이익에 견주면 작아요.', '').replace(/^석 달에 /, '')}` : ''}`];
  if (o[0] !== '있음' && (z?.s?.length || cut.length)) { const r = z?.s?.length ? [...z.s].sort((p, q) => Math.abs(q[1]) - Math.abs(p[1]))[0] : cut[0]; return ['없음', `${w9([r[0], r[1]])}이 있지만, 1년 전 같은 석 달에도 비슷하게(${amt9(r[2])}) 있던 것이라 한 번뿐이라고 보지 않았어요.`]; }
  return o;
}
function noteOnce(t, ni, fm) {
  const z = O9[t]; if (!z) return null; const q = top9((z.q || []).map(r => [r[0], r[1]])), y = top9([...(z.y || []), ...(z.q || []).filter(r => !(z.y || []).some(k => k[0].replace(/\s/g, '') === r[0].replace(/\s/g, ''))).map(r => [r[0], r[2]])]), per = fm === 12 ? '1~9월' : '이번 사업연도에 9월까지', more = L => (L.length > 2 ? ` 이 밖에 ${L.length - 2}가지가 더 있어요.` : ''), say = L => L.slice(0, 2).map(w9).join(', ');
  const rest = q.length ? nine9(z).filter(r => !(z.q || []).some(k => k[0] === r[0] && Math.abs(k[1]) >= .5)) : [];   // 석 달 값을 모르는 다른 줄 (한국선재 투자부동산 5.9억)
  if (q.length) return ['있음', `석 달에 ${say(q)}이에요.${more(q)}${rest.length ? ` ${per}로는 ${say(rest)}도 있어요.` : ni && Math.abs(q[0][1]) < Math.abs(ni) * .05 ? ' 순이익에 견주면 작아요.' : ''}`];
  if (y.length) { const zero = z.q && y.every(r => z.q.some(k => k[0].replace(/\s/g, '') === r[0].replace(/\s/g, '') && Math.abs(k[1]) < .5)); return zero ? ['없음', `석 달에는 없거나 5천만 원이 안 돼요. ${per}로는 ${say(y)}이에요.${more(y)}`] : ['있음', `${per}로 ${say(y)}이에요.${more(y)} 석 달 몫이 얼마인지는 보고서의 표로 나눌 수 없어요.`]; }
  return z.n ? ['없음', `${per} 현금흐름표의 조정 줄에 회사나 땅을 판 이익, 자산의 값을 깎은 손실 같은 큰 항목이 없었어요.`] : z.m ? ['없음', '석 달치 기타수익과 기타비용 주석에 회사나 땅을 판 이익, 자산의 값을 깎은 손실 같은 것은 없거나 5천만 원이 안 돼요.'] : null;
}
function once0(rows, grp, N, ni, t, fm = 12) {
  const below = onceRows(rows, grp);
  const sg = r => (/손실|손상|차손|전입|비용/.test(r[0]) && !/이익|손익|환입/.test(r[0]) ? -1 : 1) * r[1], L = below.filter(r => r[1] != null && Math.abs(r[1]) >= .5).sort((a, b) => Math.abs(b[1]) - Math.abs(a[1])), seen = [], U = L.filter(r => !seen.some(v => Math.abs(v - Math.abs(r[1])) < .06) && seen.push(Math.abs(r[1])));
  if (U.length) { const nm = r => { const o = /손실|손상|차손|전입/.test(r[0]) && !/이익|손익|환입/.test(r[0]) && r[1] < 0 || /이익|환입/.test(r[0]) && !/손실|손익/.test(r[0]) && r[1] < 0; if (r[0] === '중단영업손익') return `그만두거나 팔기로 한 사업에서 난 ${side9(r[1])} ${amt9(r[1])}`; const e = easy(r[0].replace(/\(\*?\d+\)/g, ''), sg(r)); return o ? `앞서 잡은 ${e} 되돌림 ${amt9(r[1])}` : /손익$/.test(e) ? `${e} ${side9(r[1])} ${amt9(r[1])}` : `${e} ${amt9(r[1])}`; }, T = U.slice(0, 2).map(nm), tot = Math.max(...U.map(r => Math.abs(r[1]))), more = U.length > 2 ? ` 이 밖에 ${U.length - 2}가지가 더 있어요.` : ''; return ['있음', `${T.join(', ')}이에요.${more}${ni && tot < Math.abs(ni) * .05 ? ' 순이익에 견주면 작아요.' : ''}`]; }
  const s = rareSay(N, ni, ''); if (/들어 있어요/.test(s)) return ['있음', s.replace(/^어쩌다 한 번 있는 항목으로는 /, '').replace(/이 들어 있어요\.$/, '이에요.').replace(/(판|은|린|갚으며 생긴|생긴) ([\d,.조억 ]+ 원) (이익|손실)/g, '$1 $3 $2')]; if (/없었어요/.test(s)) return ['없음', '회사나 땅을 판 이익, 자산의 값을 깎은 손실 같은 큰 항목이 없었어요.'];
  return noteOnce(t, ni, fm) || ['확인 못 함', '보고서의 표만으로 가리지 못했어요.'];
}

/* ── 올해 큰일 셋 ── 크기는 topev.js 의 셈(자기자본과 한 해 매출에 견준 것). 상장과 존속에 걸린 일은 그 셈에서 이미 맨 앞이다. 끝났거나 거둬들인 일은 뒤로, 자회사가 준 배당과 실적과 단순 알림은 뺀다 */
export const FROM = '20260101';
const raw = (i, k) => (i?.raw || []).find(x => x[0] === k)?.[1] || '', short = (s, n) => { if (s.length <= n) return s; let c = s.slice(0, n - 1).replace(/\s\S{0,6}$/, '').trim(); if (c.split('(').length > c.split(')').length) c = c.slice(0, c.lastIndexOf('(')).trim() || c; return `${c}…`; }, d2 = d => `${d.slice(2, 4)}.${d.slice(4, 6)}${d.slice(6) === '00' || d.length < 8 ? '' : `.${d.slice(6)}`}`;
export {d2};
/* 끝났거나 없어진 일은 뒤로. 과징금 취소 판결(rid)은 그 자체가 올해 일이라 그대로 둔다. 올해 맺어 올해 끝난 계약도 올해 일이다 */
const done = x => { const o = overOf(x.no); return x.off || ['quit', 'brk'].includes(o?.k) ? (['paid', 'cb', 'merge', 'ma'].includes(x.ty) && !x.sub ? .5 : .15) : x.i && ['buy', 'loan', 'guar'].includes(x.ty) && x.i.end && x.i.end <= ASOF ? .4 : o && !['rid', 'held'].includes(o.k) ? .3 : 1; };
const who9 = i => String(i.who || '').replace(/\((?:주|유)\)|㈜|주식회사 ?/g, '').replace(/\s+/g, ' ').trim();
const goal = (i, x) => { if (x?.same) return ''; const s = num0(raw(i, '투자 목적') || raw(i, '차입 목적') || raw(i, '목적') || raw(i, '사유')).replace(/\s+/g, ' ').replace(/^[-·*\d.)\s]+|[.\s]+$/g, '').split(/ [-·] /)[0]; return s.length > 3 && s.length <= 60 && !/[:\[]|당사|^(?:해당|없음|기타)/.test(s) ? hide(i.no, s) : ''; };
/* 부동산, 지분, 설비, 영업을 샀나 팔았나. 이름만으로 알 수 없을 때 늘 붙인다 (DS단석 반포동 땅: 2월에 사고 5월에 팖) */
export function sideOf(i, t = i?.t || '') {
  if (!i || !['ma', 'sell', 'inv'].includes(i.ty)) return ''; if (i.ty === 'sell') return /처분|매각|양도/.test(t) ? '' : '팔기로 함'; if (i.ty === 'ma') return /취득|양수|인수/.test(t) ? '' : i.got ? '나눠 받음' : '사기로 함';
  if (/취득|양수|매입/.test(t)) return ''; if (i.rent === 1) return '빌리기로 함'; if (raw(i, '투자 목적') || raw(i, '투자 구분')) return /투자|신축|증축|신설|증설|건립|건설|공사|구축|리뉴얼/.test(t) ? '' : '짓거나 들여놓는 투자'; return '사기로 함';
}
function tail(x) {
  const i = x.i; if (!i) return ''; const by = i.sub ? `자회사${i.sub === '자회사' ? '' : ` ${i.sub.replace(/[,\s]*…$/, '')}`}의 일` : '', R = x.same ? `더하면 ${['con', 'end'].includes(i.ty) ? '최근 한 해 매출' : '자기자본'}의 ${x.p9 >= 10 ? Math.round(x.p9) : +x.p9.toFixed(1)}%` : rateOf(i), w = short(who9(i), 34), own = raw(i, '거래 뒤 지분율'), now = overOf(x.no)?.tag || '', J = (...a) => [x.off ? '거둬들임' : now, x.old9 || '', by, !x.off && !x.chg && !x.same ? wasTag(x.no, i.ty) : '', ...a].filter(Boolean).join(', ');
  switch (i.ty) {
    case 'con': case 'end': return J(isRen(x.no) && '있던 계약이 자동으로 이어짐', w && `상대 ${w}`, !i.sub && R); case 'guar': return J(w && (/^금전/.test(i.t) ? `${w}에 빌려줌` : !['site', 'pre', 'deal', 'lease', 'ship'].includes(i.gk) && /^채무보증|^담보|인수/.test(i.t) ? `${w}의 빚` : w), !i.sub && R);
    case 'ma': case 'sell': return J(sideOf(i, title(x)), own && `거래 뒤 지분율 ${own}`, !own && !i.sub && R); case 'inv': return J(sideOf(i, title(x)), !i.sub && R, goal(i, x)); case 'loan': case 'buy': case 'unbuy': case 'give': case 'burn': case 'paid': case 'cb': case 'coco': case 'cbback': case 'loss': return J(!i.sub && R, goal(i, x));
    case 'div': { const o = raw(i, '한 주에 (보통주)'); return J(o && `보통주 한 주에 ${o.replace(/ ?원$/, '')}원`, i.end && `${+i.end.slice(4, 6)}월 ${+i.end.slice(6)}일에 지급`); }
    case 'law': { const v = verdict(i.no); return overOf(x.no)?.k === 'rid' ? [by, `취소 판결이 났음. 앞서 매겨진 과징금 ${won(x.rid || i.a0 || i.amt)}${x.p9 >= .1 ? `, 자기자본의 ${x.p9 >= 10 ? Math.round(x.p9) : +x.p9.toFixed(1)}%` : ''}`].filter(Boolean).join(', ') : J(v ? short(v, 60) : !i.sub && R); }   // 소송을 낸 사람의 이름은 적지 않는다. 원문은 누르면 옆 칸에
    case 'own': if (/계약 해제$/.test(i.t)) return J(raw(i, '사는 쪽') && `${short(hide(i.no, raw(i, '사는 쪽')), 30)}에 넘기기로 했던 것`, short(goal(i) || '', 60)); break;
    case 'red': return J(!i.sub && R, goal(i), x.halt && `${x.halt}부터 거래가 멈춰 있음`);
    case 'merge': return J(i.end && i.end >= FROM && `기일 ${d2(i.end)}`); case 'ceo': return J(ceoSay(i));
    case 'reorg': if (/종결/.test(i.t) && /회생/.test(i.t)) return J('법원이 회생절차를 끝냄'); break;
    case 'etc': if (/^주식 ?병합/.test(i.t)) return J(raw(i, '주식 수').replace(' → ', '를 ').replace(/주$/, '주로 줄임'), i.end && `새 주식 상장 ${d2(i.end)}`, x.halt && `${x.halt}부터 거래가 멈춰 있음`); break;
    case 'stop': if (['held', 'void'].includes(overOf(x.no)?.k)) return J(R && `걸린 것은 ${R}`); if (/^중대재해/.test(i.t)) return J(raw(i, '다치거나 숨진 사람')); break;
  }
  if (isLate(i)) return J(lateWhy(i)); if (rumOf(i.no)) return J(short(rumOf(i.no).s, 150));
  const e0 = evLine(i), pre = `자회사${i.sub === '자회사' ? '' : ` ${i.sub}`}의 일. `, e = i.sub && e0.startsWith(pre) ? e0.slice(pre.length) : e0; return J(/당사/.test(e) ? '' : short(saidOf(i.no) || e, /안내였어요|이어서 넘겨야/.test(e) ? 170 : 70));
}
/* '기타 시장 안내 (관리종목지정우려종목) (주가 1,000원 미달)'처럼 괄호가 이어진 제목: 괄호를 풀어 쉼표로 잇는다. 붙여 쓴 말은 띄운다 */
const SPC = [[/관리종목 ?지정 ?우려 ?종목|관리종목 ?지정 ?우려 ?예고/g, '관리종목이 될 수 있다는 안내'], [/관리종목 ?지정 ?사유 ?추가 ?우려/g, '관리종목인 까닭이 더 늘 수 있다는 안내'], [/자본잠식 ?50% ?이상 ?또는 ?매출액 ?50억원 ?미만 ?사실 ?발생/g, '자본잠식 50% 이상이거나 매출 50억 원 미만']];
export function plainT(t) {
  let s = String(t); const m = /^(?:기타 ?시장 ?안내|투자유의 ?안내) ?(\(.+)$/.exec(s); if (m) { const g = []; let d = 0, b = ''; for (const c of m[1]) { if (c === '(') { if (d++ === 0) { b = ''; continue; } } else if (c === ')') { if (--d <= 0) { d = 0; if (b.trim()) g.push(b.trim()); b = ''; continue; } } b += c; } if (b.trim()) g.push(b.trim()); s = g.map(z => z.replace(/^\((.*)\)\((.*)\)$/, '$1, $2').replace(/^\((.*)$/, (q, r) => (q.split('(').length > q.split(')').length ? r : q))).join(', '); }
  for (const [r, w] of SPC) s = s.replace(r, w); return s;
}
const num0 = s => s.replace(/^\s*(?:\d{1,2}|[가-하])[.)]\s*/, '').replace(/(?<=[가-힣A-Za-z0-9])\s*(?<![\d(제-])\d[)]\s*(?=[가-힣])/g, ', ');   // '1) … 토지2) …'의 번호는 쉼표로
const title = x => { const i = x.i; if (x.nb) return `${x.nb[0].name} 지분 취득`; if (i) return short(num0(plainT(i.t)).replace(/\s+/g, ' ').replace(/(?<!대한) ?결정$/, '').replace(/ ?\(가칭\)/g, '').replace(/((?:결산|중간|분기|현금|특별|차등)?배당), .*$/, '$1'), 60); const s = x.s.replace(/^(?:20\d\d년 )?\d{1,2}월(?: \d{1,2}일)?(?:, |에 |부터 )/, ''); return short(s.split(/(?<=[요다])\. /)[0].replace(/\.$/, ''), 80); };
const amount = x => { const i = x.i, v = x.sum ? x.sum : x.nb?.[0]?.a ? x.nb[0].a * 1e8 : i?.amt || 0; if (v) return `${i?.most ? '최대 ' : ''}${won(v)}`; const e = i && eaOf(i); return e ? `${e[3] ? '최대 ' : ''}${won(e[0] * 1e8)}` : ''; };
const LOWK = ['con', 'end', 'inv', 'ma', 'sell', 'paid', 'cb', 'cbback', 'loan', 'guar', 'burn', 'buy', 'unbuy', 'give', 'div', 'loss', 'law', 'coco'];
/* 처음 낸 날. 저녁에 낸 공시는 목록의 날이 이튿날이라, 접수한 날도 본다 */
export const born = i => { const L = [String(i.old || ''), i.d, String(i.no0 || '').slice(0, 8)].filter(z => /^20\d{6}$/.test(z)); return L.sort()[0] || i.d; };
/* 금액이 있는 일의 크기: 매출(계약), 자기자본, 공시에 적힌 자산이나 매출에 견준 % 가운데 큰 것. 남이 낸 바탕(자회사)의 %는 쓰지 않는다 */
export function pctOf(P, t, i, a0) {
  if (!i) return 0; const S = sizeOf(P, t), a = (a0 ?? (i.amt || (eaOf(i)?.[0] || 0) * 1e8)) / 1e8, con = ['con', 'end', 'lic'].includes(i.ty), b = con ? S.rev : S.eq, c = b && a ? a / b * 100 : 0;
  return i.ty === 'red' ? i.pct || 0 : Math.max(c, !i.sub && a0 == null && i.pct > 0 && i.pct < 5000 && /자기자본|매출|자산/.test(i.of || '') ? i.pct : 0);
}
export const BIG = 10;
const MONEY = new Set([...LOWK, 'lic']), LESS = i => (i.ty === 'guar' && isExt(i.no) || i.ty === 'loan' && /만기 ?연장|기간 ?연장|대환|차환/.test(raw(i, '차입 목적')) ? .5 : i.ty === 'div' ? .5 : 1);
export function yearAll(P, t, X) {
  const now9 = stateOf(t).some(z => z.live), past = x => (now9 || isLate(x.i) ? 1 : x.ty === 'mkt' ? .02 : x.ty === 'reorg' && !x.sub ? .3 : 1);   /* 지금은 풀린 거래소 조치와 끝난 회생은 뒤로 */
  const A = topEv(P, t, X || [], {from: FROM, min: .3}).filter(x => x.d >= FROM && !(x.ty === 'div' && x.sub) && x.ty !== 'perf').map(x => ({...x, i: x.i || (x.no && evFind(t, x.no)) || null})), c = capItem(t);
  if (c?.ipo && !A.some(x => x.ty === 'paid')) A.push({...c, no: '', d: '', i: null, cap: 1});
  /* 위의 셈이 뺀 것도 금액이 있으면 넣는다. 이미 끝난 자기 주식 신탁 같은 것은 done 이 뒤로 보낸다 */
  const had = new Set(A.flatMap(x => [x.no, ...(x.nb || []).flatMap(z => (z.mo || []).map(m => m[0]))])); for (const i of X || []) if (i.d >= FROM && !had.has(i.no) && !i.off && !i.x && (LOWK.includes(i.ty) && !(i.sub && ['div', 'paid', 'red'].includes(i.ty)) && (i.amt > 0 || i.ty === 'burn' && !i.u) || i.ty === 'red' && !i.sub && i.pct >= 5)) A.push({no: i.no, id: `l${i.no}`, ty: i.ty, d: i.d, i, w: 0, low: 1, s: evLine(i)});
  const L = [];
  for (const x of A) {
    const i = x.i; if (x.spl && i && ['ma', 'sell'].includes(i.ty)) x.ty = i.ty; let p = x.nb ? Math.max((z => (z.a && sizeOf(P, t).eq ? z.a / sizeOf(P, t).eq * 100 : 0))(x.nb[0]), pctOf(P, t, i)) : x.cap ? 0 : pctOf(P, t, i);
    /* 지난해나 그 앞에 처음 낸 것을 올해 고친 것: 고쳐서 바뀐 금액이 클 때만, 처음 낸 해를 적어서 (대한해운 2008년과 2014년 계약) */
    if (i && !x.nb && ['con', 'inv', 'ma', 'sell', 'guar', 'loan', 'buy', 'give', 'burn'].includes(i.ty) && born(i) < FROM) { const g = x.chg || (x.fx && i.a0 && i.amt ? [i.a0 / 1e8, i.amt / 1e8] : null), dp = g ? pctOf(P, t, i, Math.abs(g[1] - g[0]) * 1e8) : 0; if (!g || dp < 5) { if (!overOf(x.no) && !(i.ty === 'con' && i.end > ASOF && x.fx)) continue; p = 0; } else { p = dp; x.chg = g; } x.old9 = `${born(i).slice(0, 4)}년에 처음 낸 것을 고침`; }
    else if (i && born(i) < FROM && (x.nb || ['paid', 'cb', 'coco', 'merge'].includes(i.ty))) x.old9 = x.nb ? `${born(i).slice(0, 4)}년에 정한 일` : `처음 낸 것은 ${born(i).slice(0, 4)}년`;
    else if (i?.old === 1 && ['con', 'inv'].includes(i.ty) && !x.chg) continue;   // 언제 맺은 것인지 모른다
    if (x.rid) p = pctOf(P, t, i, x.rid);
    x.p9 = p; const m = i ? MONEY.has(x.ty) : !!x.nb;
    /* 돈의 크기는 비율 그대로. 상장, 존속, 합병, 최대주주처럼 금액이 없는 일은 topev 의 무게 */
    const w = m && p ? Math.min(p, 290) * (i ? LESS(i) : 1) + p / 1e6 : x.ty === 'red' && x.sub ? 6 : x.ty === 'red' && p ? Math.max(p * 1.2, p < 5 ? 0 : 20) : x.ty === 'div' ? x.w * .5 : m ? Math.min(x.w || .05, 9) : x.w;
    x.w9 = Math.max(x.ty === 'mkt' && /미진행/.test(i?.t || '') ? w * .1 : w, x.low ? .05 : 0) * done(x) * past(x); if (x.w9 > 0) L.push(x);
  }
  L.sort((a, b) => b.w9 - a.w9); const fam = x => (isLate(x.i) ? '불성실' : x.ty === 'reorg' || x.ty === 'mkt' || /^자산재평가/.test(x.i?.t || '') ? /자산재평가|회생|파산|미지급|부도|상장폐지|실질심사|관리종목|거래 ?정지|채권은행/.exec(x.i?.t || x.s)?.[0].replace(' ', '') || '' : ''), newest = {}, seen = new Set(); for (const x of L) { const f = fam(x); if (f && !(newest[f]?.d >= x.d)) newest[f] = x; }
  const cut1 = x => (x.ty === 'red' || /^주식 ?병합/.test(x.i?.t || '')) && !x.sub, red = L.some(cut1), hz = red && haltOf(X); if (hz) { const x = L.find(cut1); x.halt = hz; }
  const own = L.some(x => x.ty === 'own' && /^최대주주 변경$/.test(x.i?.t || ''));
  /* 갈래, 제목, 상대가 같은 것이 여럿이면 한 줄로 모아 몇 건인지 적는다. 크기는 더한 값으로 (메리츠금융지주 신탁 7,000억 두 번) */
  const G = new Map(), one = x => { const i = x.i; if (!i || x.nb || !i.amt || x.fx && x.ty !== 'coco' || x.chg || x.off || x.rid || overOf(x.no) || !LOWK.includes(x.ty)) return null; return `${x.ty}|${i.t.replace(/제?\d+(?:차|회)/g, '')}|${i.who || ''}|${i.sub || ''}|${x.ty === 'cbback' ? /\d+회/.exec(i.t)?.[0] : ''}`; };
  for (const x of L) { const k = one(x), h = k && G.get(k); if (!k) continue; if (!h || ['paid', 'cb', 'coco', 'div'].includes(x.ty) && h.i.amt !== x.i.amt) { if (!h) G.set(k, x); continue; } (h.same ||= []).push(x); x.dup = 1; }
  for (const h of G.values()) if (h.same) { h.sum = [h, ...h.same].reduce((s, z) => s + z.i.amt, 0); h.p9 = [h, ...h.same].reduce((s, z) => s + z.p9, 0); if (h.p9 >= BIG) h.w9 = Math.max(h.w9, Math.min(h.p9, 290) * LESS(h.i) * done(h)); }
  for (let k = L.length - 1; k >= 0; k--) if (L[k].dup) L.splice(k, 1);
  L.sort((a, b) => b.w9 - a.w9);
  const pin = R => { const z = lateOf(X), k = z && (z.i.d >= '20260701' || z.p >= 10) ? R.findIndex(x => x.no === z.i.no) : -1; if (k > 2) R.splice(2, 0, R.splice(k, 1)[0]); return R; };   // 불성실공시는 상장에 걸린 일이라 셋 안에 (판타지오)
  return pin(L.filter(x => { const f = fam(x); if (f && newest[f] !== x) return false;
    if (red && x.ty === 'mkt' && /거래 ?정지/.test(x.i?.t || '') && /자본감소|감자|병합/.test(x.i?.t || '')) return false;   // 감자하느라 멈춘 것은 감자와 한 일
    if (own && x.ty === 'own' && !/^최대주주 변경$/.test(x.i?.t || '')) return false;
    const h = ['cb', 'cbback', 'coco'].includes(x.ty) && /제?\d+회/.exec(x.i?.t || '')?.[0], k = x.ty === 'merge' && x.i ? `merge|${x.i.t}` : x.i?.amt && (x.i.sub || ['ma', 'paid', 'cb', 'coco'].includes(x.ty)) ? `${h || ''}${x.i.amt}|${x.d}` : `${x.ty}|${x.i?.amt || ''}|${x.d}|${x.i?.t || x.id}`; if (seen.has(k)) return false; seen.add(k); return true; }));
}
/* 셋. 크기 차례로 고르고, 보일 때는 새것이 위. 셋 밖에 10%를 넘는 것이 몇 건 더 있는지는 yearMore */
const line = x => ({id: `e:${x.id}`, no: x.no, d: x.d ? d2(x.d) : '올해', t: x.cap ? '상장하며 새 주식을 팔아 받은 돈' : (x.same ? title(x).replace(x.same.every(z => z.i.t === x.i.t) ? /$^/ : / ?제?\d+회(?=[,\s]|$)/, '').trim() + `, 올해 ${x.same.length + 1}건` : title(x)), s: x.cap ? '' : x.chg ? [x.old9, sideOf(x.i, title(x)), `금액이 ${won(x.chg[0] * 1e8)}에서 ${won(x.chg[1] * 1e8)}으로 바뀜`].filter(Boolean).join(', ') : tail(x), a: x.cap ? capAmt(x) : x.rid ? '' : amount(x), x});
const big9 = x => (!x.off || x.p9 >= BIG) && (x.p9 >= BIG || !MONEY.has(x.ty) && x.w9 >= 60);
export const yearEv = (P, t, X, n = 3) => yearAll(P, t, X).slice(0, n).sort((a, b) => ((a.d || '0') < (b.d || '0') ? 1 : -1)).map(line);
export const yearMore = (P, t, X, n = 3) => yearAll(P, t, X).slice(n).filter(big9).length;
const capAmt = x => /([\d,.조 ]+억) 원/.exec(x.s)?.[1]?.trim() || '';

/* ── 다가오는 날 ── 개요가 전부터 고르던 날(mktday.js 의 firstDay)이 먼저, 그 앞의 날, 보고서 내는 날. 자리가 남으면 큰 투자나 계약이 끝나는 날 */
export function daysOf(P, t, X) {
  const f = firstDay(t, X, P.co[t], v => won(v)), L = comeOf(t, X), e = due(P.co[t], ASOF, t), out = [], put = z => z && !out.some(o => o.d === z.d && o.t === z.t) && out.length < 2 && out.push(z), S = sizeOf(P, t);
  const cell = x => { const i = x.i, T = i && ['ma', 'sell', 'merge', 'con', 'inv', 'cb', 'guar'].includes(i.ty) ? short(i.t, 40) : ''; return {id: `d:${x.no}`, no: x.no, d: x.d, t: x.k === 'liq' && x.d <= ASOF ? '정리매매가 끝나는 날' : x.k === 'liq' ? '정리매매가 시작되는 날' : x.w, s: T, a: x.amt ? won(x.amt) : '', x}; };
  { const l9 = L.find(z => z.k === 'dec' && /불성실|90거래일째/.test(z.w)); if (l9) put(cell(l9)); }   // 상장에 걸린 날은 늘 (판타지오 1월 15일, 랩지노믹스 1월 19일)
  if (f && f.id !== 'due') { const N = L.filter(x => left(x.d) <= 120), x = N.find(z => z.no === f.no && f.id === `day${z.no}` && (z.r <= 3 || true)); const x2 = N.filter(z => z.no === f.no).find(z => f.s.includes(z.w)) || x; if (x2) { const b = N[0]; if (b && b.d < x2.d) put(cell(b)); put(cell(x2)); } }
  if (e) put({id: 'j:y:due', no: '', d: e[0], t: `${e[1]}를 내야 하는 마지막 날`, s: '', a: ''});
  const big = L.filter(x => ['inv', 'con'].includes(x.k) && !x.i?.sub && x.amt && (x.k === 'inv' ? S.eq && x.amt / 1e8 / S.eq >= .1 : S.rev && x.amt / 1e8 / S.rev >= .1)).sort((a, b) => b.amt - a.amt)[0]; if (big) put(cell(big));
  return out.sort((a, b) => (a.d < b.d ? -1 : 1)).map(z => ({...z, d: d2(z.d)}));
}
