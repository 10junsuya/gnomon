// Pro 회사 작업 화면 (시안). 왼쪽 회사 목록, 가운데 분기 숫자, 오른쪽 셈법과 원문이 한 화면에서 같이 움직인다
import {useState, useEffect, useMemo, useRef} from 'react';
import demo from './prodemo.json';
import {ProdLeft, ProdMid, ProdSide, ProdSupply, first} from './ProProd';
import {SumMid, SumSide} from './ProSum';
import {TwinLeft, TwinMid, TwinSide, firstTwin} from './ProTwin';
import {ChainLeft, ChainMid, ChainSide, firstChain, chainFirst, chainAll, chainId} from './ProChain';
import {ChTop, ChDiff, ChDiffSide, ChNums, ChMore, Them, chainOf, isNew} from './ProChx';
import {EvLeft, EvMid, EvSide, EvShort, EvNear, EvProd, EvOn, EvHidden, evMarks, hasEv, firstEv} from './ProEv';
import {evStep, evSheet, evFind} from './ProEvh';
import {cos, TRIAL, GenLeft, GenMid, GenSide, GenSupply, hasSup, ChainGen, ChainGenLeft, ChainGenSide, chainRows, chainSel} from './ProCos';
import {SEG} from './proseg';
import qx from './proqx.json';
import {VsLeft, VsTabs, VsCmp, VsRank, VsSide, vsStep, vsSheet, vsOf} from './ProVs';
import {SumNums, SumNews, sumNews} from './ProSumx';
import {ProdFlow, ProdEv, ProdAll, hasAll} from './ProProdx';
import ProBack from './ProBack';
import ProPeek from './ProPeek';
import ProChart from './ProChart';
import './proco.css';

const loadCo = t => new Promise(ok => { const s = document.createElement('script'); s.src = `./co/${t}.js`; s.onload = () => ok(window.NOMON?.[t]); s.onerror = () => ok(null); document.head.append(s); });
const load = () => new Promise((ok, no) => { if (window.PROKR) return ok(window.PROKR); const s = document.createElement('script'); s.src = './prokr.js'; s.onload = () => ok(window.PROKR); s.onerror = no; document.head.append(s); });
const div = (a, b) => (a == null || !b ? null : a / b);
/* k 칸, t 이름, u 단위(won 억 원, pct, day), how 셈법, sub 들여쓰기 */
const ROWS = [
  ['손익'], {k: 'rev', t: '매출'}, {k: 'revg', t: '1년 전보다', sub: 1, u: 'pct', of: ['rev'], how: '(이번 매출 − 1년 전 매출) ÷ 1년 전 매출', f: (r, y) => (y?.rev > 0 && r.rev != null ? (r.rev / y.rev - 1) * 100 : null)},
  {k: 'cogs', t: '매출원가'}, {k: 'gp', t: '매출총이익'}, {k: 'sga', t: '판매비와관리비'}, {k: 'op', t: '영업이익'}, {k: 'opm', t: '영업이익률', sub: 1, u: 'pct', of: ['op', 'rev'], how: '영업이익 ÷ 매출', f: r => { const v = div(r.op, r.rev); return v == null ? null : v * 100; }}, {k: 'ni', t: '순이익'},
  ['재고와 외상'], {k: 'inv', t: '재고자산', bs: 1}, {k: 'invd', t: '재고 일수', sub: 1, u: 'day', of: ['inv', 'cogs'], how: '재고자산 ÷ 석 달 매출원가 × 91일', f: r => (r.cogs > 0 && r.inv != null ? r.inv / r.cogs * 91 : null)}, {k: 'ar', t: '매출채권', bs: 1}, {k: 'ard', t: '외상 일수', sub: 1, u: 'day', of: ['ar', 'rev'], how: '매출채권 ÷ 석 달 매출 × 91일', f: r => (r.rev > 0 && r.ar != null ? r.ar / r.rev * 91 : null)},
  ['현금과 투자'], {k: 'cfo', t: '영업현금흐름'}, {k: 'capex', t: '설비투자'}, {k: 'fcf', t: '쓰고 남은 현금', of: ['cfo', 'capex'], how: '영업현금흐름 − 설비투자', f: r => (r.cfo != null && r.capex != null ? r.cfo - r.capex : null)}, {k: 'cash', t: '가진 현금', bs: 1},
  ['재무 상태'], {k: 'assets', t: '자산총계', bs: 1}, {k: 'liab', t: '부채총계', bs: 1}, {k: 'eq', t: '자본총계', bs: 1}, {k: 'debt', t: '부채비율', sub: 1, u: 'pct', of: ['liab', 'eq'], how: '부채총계 ÷ 자본총계', f: r => { const v = div(r.liab, r.eq); return v == null ? null : v * 100; }}];
const ITEMS = ROWS.filter(r => !Array.isArray(r)), BY = Object.fromEntries(ITEMS.map(r => [r.k, r]));
/* 업종 줄: 사업별 숫자와 업종 숫자 (tools/proqx.py). 손익 다음에 놓는다 */
const TAIL = {'사업별 매출': '매출', '기기별 매출': '매출', '매출 종류': '매출', '사업별 영업이익': '영업이익', '부문별 영업이익': '영업이익', '부문별 순이익': '순이익', '사업별 이익률': '이익률', '가동률': '가동률', '전자BG': '가동률'};
const X = Object.fromEntries(Object.entries(qx).filter(([t]) => t !== 'F').map(([t, a]) => [t, a.map(r => ({...r, ft: `${r.t}${TAIL[r.g] ? ' ' + TAIL[r.g] : ''}`, k: 'x' + r.k, xk: r.k, sub: r.sub ? 1 : 0, of: r.of ? [a.some(z => z.k === r.of) ? 'x' + r.of : r.of] : undefined, parts: r.parts?.map(z => 'x' + z), bs: t === '042660' && ['bk', 'bks', 'bkn'].includes(r.k) ? 1 : 0}))]));
const CUT = ROWS.findIndex(r => r[0] === '재고와 외상'), rowsOf = t => { if (!X[t]) return ROWS; const out = []; let g = ''; X[t].forEach(r => { if (r.g !== g) out.push([g = r.g]); out.push(r); }); return [...ROWS.slice(0, CUT), ...out, ...ROWS.slice(CUT)]; };
const itemsOf = t => [...ITEMS, ...(X[t] || [])], item = (t, k) => BY[k] || X[t]?.find(r => r.k === k), START = {'105560': 'xnim', '196170': 'xtech', '259960': 'xmob', '042660': 'xbk', '000150': 'xdbg'};
/* 항목을 부르는 말: 긴 말부터 */
const XW = Object.entries(X).flatMap(([t, a]) => a.flatMap(r => [r.t, ...({nim: ['nim'], cet: ['cet1'], npl: ['npl'], ovd: ['연체율'], bk: ['일감'], tech: ['기술료']}[r.xk] || [])].map(w => [w.replace(/[\s,]/g, '').toLowerCase(), r.k, t])));
const WORDS = [...ITEMS.map(m => [m.t.replace(/\s/g, ''), m.k]), ['재고', 'inv'], ['성장률', 'revg'], ['현금', 'cash'], ['부채', 'liab'], ['이익률', 'opm']].sort((a, b) => b[0].length - a[0].length);
const paren = (v, s) => (v < 0 ? `(${s})` : s);
const fmt = (v, u) => v == null ? '–' : u === 'pct' ? paren(v, Math.abs(v).toFixed(1)) : u === 'pct2' || u === 'yr' ? v.toFixed(u === 'yr' ? 1 : 2) : u === 'day' ? (v > 999 ? '999 넘음' : v.toFixed(0)) : Math.abs(v) >= 1e6 ? paren(v, `${(Math.abs(v) / 1e4).toFixed(1)}조`) : paren(v, Math.abs(v) >= 10 ? Math.round(Math.abs(v)).toLocaleString('ko-KR') : Math.abs(v).toFixed(1));
const jo = v => { const a = Math.round(Math.abs(v)), n = Math.floor(a / 1e4), r = a % 1e4; return `${v < 0 ? '−' : ''}${n ? n + '조 ' : ''}${r || !n ? r.toLocaleString('ko-KR') + '억' : ''}`.trim(); };
const UNIT = {pct: '%', pct2: '%', day: '일', yr: '년'}, qn = q => `${q.slice(2, 4)}.${q.slice(5)}Q`, ql = q => `${q.slice(0, 4)}년 ${q.slice(5)}분기`;
const dart = no => `https://dart.fss.or.kr/dsaf001/main.do?rcpNo=${no}`, day = d => `${d.slice(2, 4)}.${d.slice(4, 6)}.${d.slice(6)}`;
const FILE = {'2026Q3': ['20261116001915', '분기보고서 (2026.09)'], '2025Q3': ['20261116001915', '분기보고서 (2026.09)의 1년 전 칸'], '2025Q4': ['20261116001915', '분기보고서 (2026.09)의 지난해 말 칸']};

/* 차트 아래 칸: 비율이면 그 비율을 만든 첫 숫자, 금액이면 1년 전보다 늘어난 % */
const subOf = (m, t) => (m.u && m.of ? (o => (o.ft ? {...o, t: o.ft} : o))(item(t, m.of[0])) : {k: m.k + '_y', t: '1년 전보다', u: 'pct'});
function table(P, t) {
  const c = P.co[t], out = {};
  c[7].forEach((r, i) => { const o = {calc: r?.[17] || 0}; P.cols.forEach((k, j) => { o[k] = r ? r[j] : null; }); out[P.Q[c[6] + i]] = o; });
  X[t]?.forEach(r => Object.entries(r.v).forEach(([q, v]) => { if (out[q]) out[q][r.k] = v; }));
  Object.keys(out).forEach(q => { const y = out[`${+q.slice(0, 4) - 1}${q.slice(4)}`]; ITEMS.forEach(m => { if (m.f) out[q][m.k] = m.f(out[q], y); }); itemsOf(t).forEach(m => { const v = out[q][m.k], b = y?.[m.k]; if (!m.u) out[q][m.k + '_y'] = v != null && b > 0 ? (v / b - 1) * 100 : null; }); });
  return out;
}

function Line({f}) {   // 원문의 그 줄: 찾은 칸만 짚어 준다
  return <div className="oline"><p>{f[3]}</p><div><b>{f[0]}</b>{f[1].map((c, i) => (i === f[2] ? <mark key={i}>{c}</mark> : <span key={i}>{c}</span>))}</div></div>;
}

/* 업종 줄의 근거: 보고서마다 한 묶음. 1월부터 쌓인 숫자면 앞 보고서를 뺀 셈까지 보여 준다 */
function XSrc({t, m, q, D}) {
  const L = m.src[q] || [], nos = [...new Set(L.map(l => l[0]))], y = q.slice(0, 4), mon = +q.slice(5) * 3, title = no => { const f = qx.F[no], n = f.slice(5); return `${n === '12' ? '사업보고서' : n === '06' ? '반기보고서' : '분기보고서'} (${f})`; };
  const next = L.some(l => l[4] === 'next'), sum = no => L.filter(l => l[0] === no).map(l => l[2][l[3]]);
  return <>{m.note && <p className="pone">{m.note}</p>}
    {m.how ? <><h3>셈법</h3><p className="how">{m.how}</p>{m.parts && D[q]?.[m.k] != null && <p className="how num">{m.u === 'yr' ? `${fmt(D[q]?.[m.parts[0]])} ÷ ${fmt(D[q]?.[m.parts[0]] / D[q]?.[m.k])}` : `${fmt(D[q]?.[m.parts[0]])} ÷ ${fmt(D[q]?.[m.parts[1]])}`}</p>}</>
      : m.cum && nos.length > 1 && <><h3>셈법</h3><p className="how">1~{mon}월 숫자 − 1~{mon - 3}월 숫자</p><p className="how num">{sum(nos[0])} − {sum(nos[1])}{m.won && <small> {m.won}</small>}</p></>}
    {m.parts && <p className="tno">두 숫자를 왼쪽 표에서 누르면 원문 줄이 나와요.</p>}
    {nos.length > 0 && <h3>원문</h3>}
    {nos.map((no, n) => <div key={no} className="xs"><p className="xh">{m.cum ? `${y}년 1~${mon - 3 * n}월` : `${y}년 ${mon}월 말`}{m.won && `, ${m.won}`}</p>{L.filter(l => l[0] === no).map((l, i) => <div key={i} className="oline"><div><b>{l[1]}</b>{l[2].map((c, j) => { const on = j === l[3] || j === l[5], nm = l[6]?.[j]; if (!on && (!c || c === '-' || c === l[1])) return null; return nm ? <span key={j} className={'nm' + (on ? ' hit' : '')}><i>{nm}</i>{c}</span> : on ? <mark key={j}>{c}</mark> : <span key={j}>{c}</span>; })}</div></div>)}<a className="open" href={dart(no)} target="_blank" rel="noopener noreferrer">{title(no)} 열기</a></div>)}
    {next && <p className="tno">회사가 이듬해 보고서에 다시 적은 숫자를 썼어요. 처음 낸 보고서와 조금 다를 수 있어요.</p>}</>;
}

const PANES = ['.tmid', '.tright', '.tleft'];
/* 보던 자리를 주소에 적는다: 새로 고치거나 뒤로 가도 그 자리 */
const AT = () => Object.fromEntries(new URLSearchParams(location.hash.slice(1)));
export default function ProCo() {
  const [a0] = useState(AT), [cg, setCg] = useState(''), [by, setBy] = useState(vsOf(a0.t || '009150')), [vw, setVw] = useState(''), [hist, setHist] = useState({a: [null], i: 0}), [pk, setPk] = useState(null), [all, setAll] = useState(false), [cx, setCx] = useState({v: 'list', d: null}), nav = useRef({}), live = useRef(null), hand = useRef(''), ys = useRef([0, 0, 0]);
  const [P, setP] = useState(null), [t, setT] = useState(a0.t || '009150'), [k, setK] = useState(item(a0.t || '009150', a0.k) ? a0.k : START[a0.t] || 'invd'), [q, setQ] = useState(a0.q || '2026Q3'), [over, setOver] = useState([]), [w, setW] = useState(''), [mode, setMode] = useState('won'), [side, setSide] = useState('src'); const [C0, setC] = useState(null), [tab, setTab] = useState(a0.v || new URLSearchParams(location.search).get('v') || window.PROTAB || 'sum'), [sm, setSm] = useState(cos(a0.t) ? 'mix0' : 's1'), [sel, setSel] = useState(() => (a0.p ? {...first, i: +a0.p[0] || 0, j: +a0.p[2] || 0} : first)), [tw, setTw] = useState(firstTwin), [cn, setCn] = useState(firstChain), [ev, setEv] = useState(() => (a0.e ? {...firstEv, id: a0.e} : firstEv)); const box = useRef(null), inp = useRef(null), tab_ = useRef(null);
  useEffect(() => { load().then(setP); }, []);
  const spot = `${t}|${tab}`, last = useRef(spot);
  useEffect(() => { const h = '#' + new URLSearchParams({t, v: tab, k, q, p: `${sel.i}.${sel.j}`, ...(ev.id ? {e: ev.id} : {})}); if (h === location.hash) return; try { history[last.current === spot ? 'replaceState' : 'pushState'](null, '', h); } catch { /* 주소를 못 바꾸는 곳에서는 그냥 둔다 */ } last.current = spot; }, [spot, k, q, sel.i, sel.j, ev.id]);
  useEffect(() => { const back = () => { const a = AT(); if (!a.t) return; last.current = `${a.t}|${a.v}`; if (nav.current.pop?.(a)) return; setT(a.t); setTab(a.v); if (item(a.t, a.k)) setK(a.k); setQ(a.q); setSel(v => ({...v, i: +a.p[0], j: +a.p[2], pin: null})); setEv(v => ({...v, id: a.e || null})); setSide(a.v === 'prod' ? 'sup' : 'src'); }; window.addEventListener('popstate', back); return () => window.removeEventListener('popstate', back); }, []);
  useEffect(() => { let on = true; loadCo(t).then(c => on && setC({t, c})); return () => { on = false; }; }, [t]);
  const C = C0?.t === t ? C0.c : null;   // 회사를 바꾼 바로 그 순간에 앞 회사 자료로 그리지 않게
  const D = useMemo(() => (P ? table(P, t) : null), [P, t]);
  /* 회사 찾기 결과: 전자부품, 재고 일수 세 분기 연속 늘어난 곳 */
  const hits = useMemo(() => { if (!P) return []; const g = P.co[t][2], out = []; Object.keys(P.co).forEach(c => { if (P.co[c][2] !== '전자부품') return; const d = table(P, c), a = ['2025Q4', '2026Q1', '2026Q2', '2026Q3'].map(x => d[x]?.invd); if (a.every(v => v != null) && a[0] < a[1] && a[1] < a[2] && a[2] < a[3] && a[3] < 400 && d['2026Q3'].rev > 300) out.push({c, n: P.co[c][0], a, r: d['2026Q3'].rev}); }); return out.sort((a, b) => b.r - a.r).slice(0, 14); }, [P]);
  const find = useMemo(() => { const s = w.trim().toLowerCase(); if (!P || !s) return []; const flat = s.replace(/\s/g, ''), word = WORDS.find(([x]) => flat.length > x.length && flat.endsWith(x)), xw = XW.find(([x, , c]) => flat.length > x.length && flat.endsWith(x) && P.co[c][0].replace(/\s/g, '').toLowerCase().includes(flat.slice(0, -x.length))), name = word ? flat.slice(0, -word[0].length) : flat; if (xw) return [{c: xw[2], n: P.co[xw[2]][0], k: xw[1], w: item(xw[2], xw[1]).t}]; return Object.entries(P.co).filter(([c, v]) => v[0].replace(/\s/g, '').toLowerCase().includes(name) || c.startsWith(name)).sort((a, b) => a[1][0].length - b[1][0].length).slice(0, 7).map(([c, v]) => ({c, n: v[0], k: word?.[1], w: word && BY[word[1]].t})); }, [w, P]);
  /* 뒤로 가기: 누른 것마다 바로 앞 자리를 통째로 적어 둔다. 화살표로 칸을 옮긴 것과 저절로 바뀐 것은 적지 않는다 */
  useEffect(() => { nav.current.tick?.(); });
  useEffect(() => {
    const mark = () => { ys.current = PANES.map(x => document.querySelector(x)?.scrollTop || 0); }, down = () => { hand.current = 'go'; mark(); };
    const key = e => { if (e.key === 'Backspace' && !e.isComposing && !e.target.closest?.('input, textarea')) { e.preventDefault(); nav.current.step?.(e.shiftKey ? 1 : -1); return; } hand.current = e.key.startsWith('Arrow') ? '' : 'go'; mark(); };
    window.addEventListener('pointerdown', down, true); window.addEventListener('keydown', key, true); return () => { window.removeEventListener('pointerdown', down, true); window.removeEventListener('keydown', key, true); };
  }, []);
  if (!P) return <div className="term"><p className="tnone">숫자를 불러오는 중이에요</p></div>;
  const mine = t === '009150', G = cos(t) && {...cos(t), chain: chainOf(t)}, full = mine || G; const c = P.co[t], Q = P.Q.slice(0, P.Q.indexOf('2026Q3') + 1), show = Q.slice(-12), m = item(t, k) || BY.rev, cell = D[q] || {}, prev = Q[Q.indexOf(q) - 1], ago = `${+q.slice(0, 4) - 1}${q.slice(4)}`;
  const move = a => { setTab(a); if (a === 'vs' && sel.i) setTw(v => { const p = sel.i === 2 ? 'cam' : 'sub'; return v.p === p ? v : {...firstTwin, p}; }); setSide(a === 'prod' && !sel.k ? 'sup' : 'src'); };
  const openEv = no => { setEv({...firstEv, y: evFind(t, no)?.d.slice(0, 4) || '2026', id: no}); setTab('ev'); setSide('src'); }, openCon = no => { setEv({...firstEv, k: 'con', id: no}); setTab('ev'); setSide('src'); };
  /* 지금 자리 */
  const TN = {sum: '개요', prod: G?.kind === '은행' ? '하는 일' : '제품', num: '숫자', chain: G?.chain?.name || '거래 상대', ev: '공시', vs: '비교'};
const spotId = JSON.stringify([t, tab, {num: [k, over, mode, all], prod: sel, ev, vs: [tw, by, sel.i], chain: [cn, cg, cx], sum: sm}[tab], side]), peek = pk?.at === spotId ? pk.c : '';   // 다른 것을 고르면 저절로 닫힌다
  const here = {id: spotId + peek, t, tab, name: c[0], where: peek ? `${P.co[peek][0]} 잠깐 보기` : tab === 'prod' && full ? C?.cats?.[mine ? SEG[sel.i].cat : sel.i]?.items[sel.j]?.name || TN[tab] : tab === 'num' ? m.ft || m.t : TN[tab], s: [t, tab, k, q, sel, side, sm, tw, cn, cg, by, ev, over, pk, mode, all, cx]};
  const put = b => { [setT, setTab, setK, setQ, setSel, setSide, setSm, setTw, setCn, setCg, setBy, setEv, setOver, setPk, setMode, setAll, setCx].forEach((f, i) => f(b.s[i])); [0, 350].forEach(ms => setTimeout(() => PANES.forEach((x, i) => { const e = document.querySelector(x); if (e) e.scrollTop = b.y[i]; }), ms)); };
  const jump = j => { const b = hist.a[j]; if (!b) return; hand.current = 'back'; setHist(h => ({a: h.a.map((x, i) => (i === h.i ? {...here, y: ys.current} : x)), i: j})); put(b); };
  /* 최근 본 회사: 회사마다 마지막 자리 하나씩, 여덟 곳까지 */
  const recent = hist.a.map((x, j) => x && j !== hist.i && {...x, j}).filter(Boolean).reverse().filter((x, i, a) => x.t !== t && a.findIndex(y => y.t === x.t) === i).slice(0, 8), prevAt = hist.a[hist.i - 1], nextAt = hist.a[hist.i + 1], label = x => (x.t !== t ? `${x.name} ${x.where}` : x.where === here.where ? '바로 전' : x.where);
  nav.current = {
    tick: () => { if (pk && !peek) setPk(null); const l = live.current; live.current = here; if (!l || l.id === here.id) return; const h0 = hand.current; hand.current = ''; if (h0 !== 'go') return; const o = {...l, y: ys.current}; setHist(h => { const a = [...h.a.slice(0, h.i), o, null].slice(-60); return {a, i: a.length - 1}; }); },
    step: d => jump(hist.i + d),
    pop: a => { const j = [...hist.a.keys()].filter(x => x !== hist.i && hist.a[x]?.t === a.t && hist.a[x].tab === a.v).sort((x, y) => Math.abs(x - hist.i) - Math.abs(y - hist.i))[0]; if (j == null) { hand.current = ''; return false; } jump(j); return true; }};   // 브라우저의 뒤로 가기도 같은 자리로
  const see = x => { setPk({c: x, at: spotId}); setTimeout(() => { const e = document.querySelector('.tright'); if (e) e.scrollTop = 0; }, 0); }, shut = () => (prevAt?.id === spotId ? jump(hist.i - 1) : setPk(null));
  const go = code => { if (code !== t) { setEv(firstEv); setSel(first); setCg(''); setCx({v: 'list', d: null}); setBy(vsOf(code)), setVw(''); setSm(code === '009150' ? 's1' : 'mix0'); setSide('src'); setK(START[code] || 'invd'); } if (code !== '009150' && !cos(code) && !(tab === 'ev' && hasEv(code))) setTab('num'); else if (tab === 'chain' && cos(code) && !cos(code).chain) setTab('sum'); setT(code); setW(''); setOver(o => o.filter(x => x !== code)); };
  const RW = rowsOf(t), seen = x => !G?.hide?.includes(x.k) && show.some(z => D[z]?.[x.k] != null), LIST = RW.filter(r => !Array.isArray(r) && seen(r)), RS = RW.filter((r, i) => { if (!Array.isArray(r)) return seen(r); for (let j = i + 1; j < RW.length && !Array.isArray(RW[j]); j++) if (seen(RW[j])) return true; return false; });
  const val = (r, mm) => { const v = r?.[mm.k]; if (mode === 'won' || mm.u || v == null) return [v, mm.u]; if (mm.g && (mm.bs || G?.kind === '은행')) return [null, 'pct']; const b = mm.bs ? r.assets : r.rev; return [b > 0 ? v / b * 100 : null, 'pct']; };
  const key = e => {
    if (tab === 'vs' && by.v !== 'twin') { const n = vsStep(P, t, by, e.key); if (n) { e.preventDefault(); setBy(o => ({...o, ...n})); setTimeout(() => document.querySelector('.vb tr.on')?.scrollIntoView({block: 'nearest'}), 0); } return; }
    if (tab === 'ev') { const n = {ArrowDown: 1, ArrowUp: -1}[e.key]; if (n && ev.v !== 'year' && !ev.noise && hasEv(t)) { e.preventDefault(); const id = evStep(t, ev, n); setEv(v => ({...v, id})); setTimeout(() => document.querySelector('.eh tr.on')?.scrollIntoView({block: 'nearest'}), 0); } return; }
    const i = LIST.findIndex(x => x.k === k), j = show.indexOf(q), mv = {ArrowDown: () => setK(LIST[Math.min(i + 1, LIST.length - 1)].k), ArrowUp: () => setK(LIST[Math.max(i - 1, 0)].k), ArrowLeft: () => setQ(show[Math.max(j - 1, 0)]), ArrowRight: () => setQ(show[Math.min(j + 1, show.length - 1)])}[e.key];
    if (mv) { e.preventDefault(); mv(); }
  };
  const trial = <section className="pl trial"><h3>업종 시험 6곳</h3><ul>{TRIAL.map(([x, n, h]) => <li key={x}><button type="button" aria-pressed={x === t} onClick={() => go(x)}>{n}<small>{h}</small></button></li>)}</ul></section>;
  const parts = m.of || [k], calc = i => (cell.calc >> P.cols.indexOf(i)) & 1;
  const toNum = x => { setK(x); setQ('2026Q3'); setTab('num'); setSide('src'); }, L = D['2026Q3'], Y = D['2025Q3'];
  const kpi = C && G ? [{k: 'op', t: '영업이익, 3분기', now: `${jo(L.op)} 원`, was: `1년 전 ${jo(Y.op)} 원`, go: () => toNum('op')}, ...Object.entries(C.inv?.m || {}).slice(0, 4).map(([x, v]) => ({k: x, t: v.t.replace(/ \(.*\)$/, ''), now: v.now, was: v.was ? `${v.wq} ${v.was}` : v.nq}))] : C ? [{k: 'opm', t: '영업이익률, 3분기', now: `${fmt(L.opm, 'pct')}%`, was: `1년 전 ${fmt(Y.opm, 'pct')}%`, go: () => toNum('opm')}, ...['mlasp', 'pkgm', 'adv'].filter(x => C.inv?.m[x]).map(x => { const v = C.inv.m[x]; return {k: x, t: v.t, now: v.now, was: `${v.wq} ${v.was}`}; }), {k: 'capex', t: '설비투자, 3분기', now: `${fmt(L.capex)}억 원`, was: `1년 전 ${fmt(Y.capex)}억 원`, go: () => toNum('capex')}] : [];
  const goN = (kk, qq = '2026Q3') => { setK(kk); setQ(qq); setOver([]); setTab('num'); setSide('src'); };
  const deep = (g, n) => <><ProdFlow t={t} seg={g} name={n} D={D} Q={Q} item={item} fmt={fmt} go={goN} /><ProdEv t={t} i={sel.i} j={sel.j} name={C?.cats?.[mine ? SEG[sel.i].cat : sel.i]?.items[sel.j]?.name} open={openEv} /></>;
  const news = (w, x) => { if (w === 'num') return toNum(x); if (w === 'vs') setBy(o => ({...o, v: 'rank', k: x, c: ''})); if (w === 'chain') setCx(o => ({...o, v: 'diff', d: x})); if (w === 'ev') return openEv(x); if (w === 'fix') setEv({...firstEv, v: 'fix', id: x}); setTab({vs: 'vs', chain: 'chain', fix: 'ev'}[w]); setSide('src'); };
  const csv = () => { const s = '\ufeff' + (tab === 'ev' && hasEv(t) ? evSheet(t, ev) : tab === 'vs' ? vsSheet(P, t, by) : [['항목', ...Q.map(ql)], ...LIST.map(x => [(x.g ? x.g + ' ' : '') + x.t, ...Q.map(y => D[y]?.[x.k] ?? '')])]).map(r => r.map(v => `"${String(v).replace(/"/g, '""')}"`).join(',')).join('\n'); const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([s], {type: 'text/csv'})); a.download = `노몬-${c[0]}${{ev: '-공시', vs: '-비교'}[tab] || ''}.csv`; a.click(); };
  return (
    <div className="term">
      <header className="tbar">
        <a href="?" className="tw">GNOMON <b>Pro</b></a>
        <div className="tcmd"><input ref={inp} value={w} onChange={e => setW(e.target.value)} onKeyDown={e => { if (e.key === 'Enter' && find[0]) { go(find[0].c); if (find[0].k) setK(find[0].k); box.current?.focus(); } if (e.key === 'Escape') setW(''); }} placeholder="회사와 항목을 이어서 쓰기 (예: 삼성전기 재고 일수)" aria-label="회사와 항목 찾기" />
          {find.length > 0 && <ul>{find.map(f => <li key={f.c}><button type="button" onMouseDown={() => { go(f.c); if (f.k) setK(f.k); }}><b>{f.n}</b><span>{f.w || f.c}</span></button></li>)}</ul>}</div>
        <nav aria-label="Pro 메뉴">{['오늘', '회사 찾기', '비교', '산업'].map(n => <a key={n} href="#" onClick={e => e.preventDefault()} aria-current={n === '회사 찾기' ? 'page' : undefined}>{n}</a>)}</nav><span className="tfold">첫 폴더</span>
      </header>
      <div className="tco"><ProBack t={t} n={hist.i} prev={prevAt} next={nextAt} recent={recent} label={label} step={d => jump(hist.i + d)} open={x => { hand.current = 'go'; put(x); }} /><h1>{c[0]}</h1><span>{t}</span><span>{c[1]}</span><span>{G ? G.kind : c[2]}</span><span>{c[3]} 기준</span><span>{c[4]}월 결산</span>
        <div className="tnav" role="tablist" aria-label="회사 화면">{[['sum', '개요'], ['prod', G?.kind === '은행' ? '하는 일' : '제품'], ['num', '숫자'], ...(G && !G.chain ? [] : [['chain', G ? G.chain.name : '거래 상대']]), ['ev', '공시'], ['vs', '비교']].map(([a, n]) => <button key={a} type="button" role="tab" aria-selected={tab === a} onClick={() => move(a)}>{n}</button>)}</div>
        {tab === 'num' && <div className="tseg" role="group" aria-label="보는 법">{[['won', '금액'], ['pct', '비율로']].map(([a, n]) => <button key={a} type="button" aria-pressed={mode === a} onClick={() => setMode(a)}>{n}</button>)}</div>}{!window.PROTAB && <button type="button" className="tlink" onClick={csv}>엑셀로 받기</button>}</div>
      <div className="tgrid">
        <aside className="tleft" aria-label={tab === 'prod' && mine ? '제품' : '찾은 회사'}>{tab === 'ev' && hasEv(t) ? <EvLeft t={t} sel={ev} setSel={setEv} /> : tab === 'chain' && G?.chain ? <ChainGenLeft D={G} sel={cg} setSel={v => { setCg(v); setCx(o => ({...o, v: 'list'})); setSide('src'); }} /> : tab === 'prod' && G && C ? <GenLeft all={hasAll(t)} c={C} D={G} sel={sel} setSel={v => { setSel(v); setSide(v.vs ? 'ev' : 'sup'); }} /> : tab === 'chain' && mine ? <ChainLeft sel={cn} setSel={v => { setCn(v); setCx(o => ({...o, v: 'list'})); }} /> : tab === 'vs' && by.v === 'twin' && mine ? <TwinLeft sel={tw} setSel={v => { const n = typeof v === 'function' ? v(tw) : v; setTw(n); if (n.p !== tw.p) setSel({...first, i: n.p === 'cam' ? 2 : 1}); }} /> : tab === 'vs' ? <VsLeft P={P} t={t} sel={by} setSel={setBy} w={vw} setW={setVw} /> : tab === 'prod' && mine && C ? <ProdLeft c={C} sel={sel} setSel={v => { setSel(v); setSide(v.vs ? 'src' : 'sup'); }} /> : <>{trial}{G ? <><h2>견줄 회사</h2><p>＋를 누르면 그래프에 겹쳐요</p><ul>{G.peers.map(x => <li key={x}><button type="button" onClick={() => go(x)}><b>{P.co[x][0]}</b><span>{P.co[x][2]}</span></button><button type="button" className="ov" aria-pressed={over.includes(x)} aria-label={`${P.co[x][0]} 차트에 겹치기`} onClick={() => { setTab('num'); setOver(o => (o.includes(x) ? o.filter(z => z !== x) : [...o.slice(-2), x])); }}>{over.includes(x) ? '−' : '+'}</button></li>)}</ul></> : <><h2>전자부품, 재고 일수가 세 분기 내리 늘어난 곳</h2><p>{hits.length}곳, 매출이 큰 순서</p>
          <ul>{hits.map(h => <li key={h.c} aria-current={h.c === t}><button type="button" onClick={() => go(h.c)}><b>{h.n}</b><span>{h.a.map(v => v.toFixed(0)).join(' ')}</span></button><button type="button" className="ov" aria-pressed={over.includes(h.c)} aria-label={`${h.n} 차트에 겹치기`} disabled={h.c === t} onClick={() => { setTab('num'); setOver(o => (o.includes(h.c) ? o.filter(x => x !== h.c) : [...o.slice(-2), h.c])); }}>{over.includes(h.c) ? '−' : '+'}</button></li>)}</ul></>}</>}{!['sum', 'num'].includes(tab) ? trial : null}</aside>
        <main className="tmid" tabIndex={0} ref={box} onKeyDown={key} aria-label="분기 숫자. 화살표로 움직여요">
          {tab === 'ev' ? (hasEv(t) ? <EvMid t={t} name={c[0]} sel={ev} setSel={v => { setEv(v); setSide('src'); }} /> : <p className="tnone">시안에는 여섯 곳의 공시만 넣었어요.</p>) : tab === 'chain' ? (G?.chain || mine ? <><ChTop t={t} name={G?.chain.name} big={item(t, 'xbig')} view={cx.v} setView={v => { setCx(o => ({...o, v})); setSide('src'); }} toNum={() => toNum('xbig')} />{cx.v === 'diff' ? <ChDiff t={t} d={cx.d} setD={d => { setCx({v: 'diff', d}); setSide('src'); }} /> : cx.v === 'nums' ? <ChNums by={cx.by} setBy={by => setCx(o => ({...o, by}))} me={{n: c[0], d: D}} list={mine ? chainAll() : chainRows(G.chain).map(([, r]) => r)} P={P} tab={x => table(P, x)} fmt={fmt} see={see} /> : G ? <ChainGen isNew={x => isNew(t, x)} D={G} sel={cg} setSel={v => { setCg(v); setSide('src'); }} /> : <ChainMid isNew={x => isNew(t, x)} foot={cn.seg === 'all' && cn.who === 'all' && <EvHidden t={t} openCon={openCon} />} sel={cn} setSel={v => { setCn(v); setSide('src'); }} />}</> : <p className="tnone">시안에는 여섯 곳만 넣었어요.</p>) : tab === 'vs' ? <><VsTabs t={t} sel={by} setSel={v => { setBy(v); setSide('src'); }} />{by.v === 'rank' ? <VsRank P={P} t={t} sel={by} setSel={v => { setBy(v); setSide('src'); }} /> : by.v === 'cmp' || !mine ? <VsCmp P={P} t={t} sel={by} setSel={v => { setBy(v); setSide('src'); }} go={see} /> : C ? <TwinMid c={C} sel={tw} setSel={v => { setTw(v); setSide('src'); }} /> : <p className="tnone">불러오는 중이에요.</p>}</> : tab === 'sum' ? (full && C ? <SumMid on={<><SumNums P={P} t={t} D={D} Q={Q} item={item} fmt={fmt} toNum={toNum} /><SumNews list={sumNews({P, t, D, Q, items: itemsOf(t).filter(x => !G?.hide?.includes(x.k))})} go={news} /><EvOn t={t} open={openEv} openGroup={g => { setEv({...firstEv, v: 'next', g}); setTab('ev'); setSide('src'); }} /></>} c={C} kpi={kpi} sel={sm} setSel={v => { setSm(v); setSide('src'); }} /> : <p className="tnone">불러오는 중이거나, 시안에 없는 회사예요.</p>) : tab === 'prod' ? (G && C && sel.vs && hasAll(t) ? <ProdAll t={t} D={D} Q={Q} item={item} fmt={fmt} go={goN} /> : G && C ? <GenMid flow={deep(G.of[sel.i]?.[sel.j], G.seg[G.of[sel.i]?.[sel.j]]?.k)} c={C} D={G} sel={sel} setSel={v => { const n = typeof v === 'function' ? v(sel) : v; setSel(n); setSide(n.k ? 'src' : 'sup'); }} /> : mine && C ? <ProdMid flow={deep(sel.i, SEG[sel.i]?.k)} c={C} sel={sel} setSel={v => { const n = typeof v === 'function' ? v(sel) : v; setSel(n); setSide(n.k ? 'src' : 'sup'); }} /> : <p className="tnone">불러오는 중이거나, 시안에 없는 회사예요.</p>) : <>
          <ProChart all={all} setAll={setAll} Q={Q} m={m.ft ? {...m, t: m.ft} : m} sub={subOf(m, t)} fmt={fmt} at={q} onAt={setQ} tableRef={tab_} marks={over.length ? {} : evMarks(t, {xbk: 'rev', xbks: 'rev', xtech: 'rev'}[k] || k)} sets={[{t, n: c[0], d: D}, ...over.map(o => ({t: o, n: P.co[o][0], d: table(P, o)}))]} />
          <table className="tt" ref={tab_}><thead><tr><th>{mode === 'won' ? '억 원' : '매출이나 자산에 견준 %'}</th>{show.map(x => <th key={x} className={x === q ? 'on' : ''}>{qn(x)}</th>)}</tr></thead>
            <tbody>{RS.map(r => (Array.isArray(r) ? <tr key={r[0]} className="grp"><th colSpan={13}>{r[0]}</th></tr>
              : <tr key={r.k} className={(r.k === k ? 'on ' : '') + (r.sub ? 'sub' : '')}><th scope="row"><button type="button" onClick={() => setK(r.k)}>{r.t}</button></th>{show.map(x => { const [v, u] = val(D[x], r); return <td key={x} className={(r.k === k && x === q ? 'cell' : '') + (v < 0 ? ' neg' : '')} onClick={() => { setK(r.k); setQ(x); setSide('src'); }}>{fmt(v, u)}{v != null && UNIT[u] === '%' ? '%' : ''}</td>; })}</tr>))}</tbody></table>
          </>}
        </main>
        <aside className="tright">
          <div className="ttab" role="tablist">{[...(tab === 'prod' && (mine ? !sel.vs : G && hasSup(t, sel)) ? [['sup', G?.kind === '은행' ? '돈의 길' : '부품과 회사']] : []), ...(tab !== 'prod' || G || sel.k ? [['src', tab === 'ev' ? '이 공시' : tab === 'chain' ? (cx.v === 'diff' ? '적힌 흐름' : G ? '근거' : '두 보고서') : tab === 'sum' && sm[0] === 'q' ? '답과 근거' : '셈법과 원문']] : []), ...(tab !== 'ev' ? [['ev', '회사에 생긴 일']] : [])].map(([a, n]) => <button key={a} type="button" role="tab" aria-selected={side === a || (tab === 'ev' && a === 'src') || (a === 'sup' && side === 'src' && !sel.k && !G) || (a === 'src' && side === 'sup' && (tab !== 'prod' || (G && !hasSup(t, sel))))} onClick={() => { setPk(null); setSide(a); }}>{n}</button>)}</div>
          {peek ? <ProPeek me={{n: c[0], d: D}} it={{n: P.co[peek][0], g: P.co[peek][2], d: table(P, peek)}} Q={Q} q="2026Q3" hide={G?.hide} fmt={fmt} close={shut} over={() => { setOver([peek]); if (!BY[k]) setK('rev'); setTab('num'); setSide('src'); }} go={() => { go(peek); setTab('num'); setSide('src'); }} /> : tab === 'ev' ? (hasEv(t) && <EvSide t={t} sel={ev} goNum={(kk, qq) => { setK(kk); setQ(qq > '2026Q3' ? '2026Q3' : qq); setOver([]); setTab('num'); setSide('src'); }} goProd={(i, j) => { setSel({...first, i, j}); setTab('prod'); setSide('sup'); }} />) : side !== 'ev' && tab === 'chain' ? (cx.v === 'diff' && (G?.chain || mine) ? <ChDiffSide t={t} d={cx.d} /> : G?.chain ? <ChainGenSide Them={Them} more={(([id, r]) => <ChMore t={t} id={id} r={r} openEv={openEv} />)(chainSel(G, cg))} D={G} sel={cg} openEv={openEv} go={see} /> : mine && <ChainSide more={<ChMore t={t} id={chainId(cn.id)} />} sel={cn} go={see} />) : side !== 'ev' && tab === 'vs' ? (by.v !== 'twin' || !mine ? <VsSide P={P} t={t} sel={by} setSel={setBy} see={see} /> : mine && <TwinSide sel={tw} go={see} />) : side !== 'ev' && tab === 'sum' ? (full && C && <SumSide c={C} sel={sm} toNum={toNum} />) : tab === 'prod' && side !== 'ev' ? (G ? C && (side === 'sup' && hasSup(t, sel) ? <GenSupply c={C} sel={sel} setSel={setSel} chain={G.chain && [G.chain.name, () => { setTab('chain'); setSide('src'); }]} go={see} /> : <GenSide D={G} sel={sel} />) : mine && C && (!sel.vs && (side === 'sup' || !sel.k) ? <ProdSupply chain={() => { setCn({...firstChain, seg: sel.i, id: chainFirst(sel.i)}); setTab('chain'); setSide('src'); }} twin={sel.i ? () => { setTw({...firstTwin, p: sel.i === 2 ? 'cam' : 'sub'}); setTab('vs'); setSide('src'); } : null} c={C} sel={sel} setSel={setSel} go={see} /> : <ProdSide sel={sel} />)) : side !== 'ev' ? <div className="tsrc">
            <h2>{m.ft || m.t}, {ql(q)}</h2><p className="big">{fmt(cell[k], m.u)}{cell[k] != null && <small>{UNIT[m.u] || (Math.abs(cell[k]) >= 1e6 ? ' 원' : '억 원')}</small>}</p>
            <dl><dt>앞 분기</dt><dd>{fmt(D[prev]?.[k], m.u)}{D[prev]?.[k] != null && UNIT[m.u]}</dd><dt>1년 전</dt><dd>{fmt(D[ago]?.[k], m.u)}{D[ago]?.[k] != null && UNIT[m.u]}</dd></dl>
            {m.g ? <XSrc t={t} m={m} q={q} D={D} /> : <>{m.how && <><h3>셈법</h3><p className="how">{m.how}</p><p className="how num">{k === 'invd' ? `${fmt(cell.inv)} ÷ ${fmt(cell.cogs)} × 91` : k === 'ard' ? `${fmt(cell.ar)} ÷ ${fmt(cell.rev)} × 91` : k === 'fcf' ? `${fmt(cell.cfo)} − ${fmt(cell.capex)}` : k === 'revg' ? `(${fmt(cell.rev)} − ${fmt(D[ago]?.rev)}) ÷ ${fmt(D[ago]?.rev)}` : `${fmt(cell[m.of[0]])} ÷ ${fmt(cell[m.of[1]])}`}</p></>}
            <h3>{m.how ? '들어간 숫자의 원문' : '원문'}</h3>
            {parts.map(p => { const f = mine && demo.lines[`${p}|${q}`]; return f ? <Line key={p} f={f} /> : <p key={p} className="tno"><b>{BY[p].t}</b> {calc(p) ? '누적 숫자에서 앞 분기까지를 뺀 계산값이에요.' : '이 분기의 원문 줄은 시안에 아직 잇지 않았어요.'}</p>; })}
            {G && q === '2026Q3' && <a className="open" href={dart(G.files[0][0])} target="_blank" rel="noopener noreferrer">{G.files[0][1]} 열기</a>}
            {mine && FILE[q] && <a className="open" href={dart(FILE[q][0])} target="_blank" rel="noopener noreferrer">{FILE[q][1]} 열기</a>}
            </>}
            <EvNear t={t} k={{xbk: 'rev', xbks: 'rev', xtech: 'rev'}[k] || k} q={q} last="2026Q3" open={openEv} />
          </div> : (hasEv(t) ? <EvShort t={t} open={openEv} /> : <p className="tnone">시안에는 여섯 곳만 넣었어요.</p>)}
        </aside>
      </div>
      <footer className="tfoot"><span>백스페이스로 뒤로</span><span>화살표로 칸 이동</span><span>숫자를 누르면 셈법과 원문</span><span>＋ 로 다른 회사 겹치기</span><span className="r">금융감독원 전자공시, {tab === 'ev' ? '2026-12-23' : P.asof.slice(0, 10)} 기준</span></footer>
    </div>);
}
