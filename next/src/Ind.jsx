// 지표: 메인의 '지표와 회사', 지표 화면. 값은 data/official.json (만든 곳에서 바로 받은 것), 회사는 fxco.json (사업보고서에 적힌 값, 자산과 빚, 회사 크기로 검산)
import {useEffect, useMemo, useRef, useState} from 'react';
import O from '../../data/official.json';
import FX from './fxco.json';
import M from './macro.json';
import {CoA} from './find';
import {next} from './when';

/* 이름, 단위, 자리수, 한 줄 설명 */
const D = {
  usd: ['원 / 달러', '원', 1], jpy: ['원 / 100엔', '원', 1], eur: ['원 / 유로', '원', 1], dollar: ['달러 지수', '', 1, '미국이 무역하는 나라들 돈에 견준 달러 값이에요. 2006년 1월이 100이에요.'],
  us10y: ['미국 10년 금리', '%', 2], us2y: ['미국 2년 금리', '%', 2], fomc: ['미국 기준금리', '%', 2, '연준이 정한 범위의 윗값이에요.'], bok: ['한국 기준금리', '%', 2], kr3y: ['한국 국고채 3년', '%', 2],
  cpi: ['미국 소비자물가', '%', 1], core: ['미국 근원물가', '%', 1, '값이 자주 출렁이는 식품과 에너지를 뺀 소비자물가예요.'], pce: ['미국 개인소비 물가', '%', 1, '연준이 물가 목표로 삼는 지표예요.'], ppi: ['미국 생산자물가', '%', 1], kcpi: ['한국 소비자물가', '%', 1],
  nfp: ['미국 일자리 변화', '천 명', 0, '농업을 뺀 일자리가 한 달 사이 늘거나 줄어든 수예요. 처음 나온 값은 다음 달과 다다음 달에 고쳐져요.'], unrate: ['미국 실업률', '%', 1], export: ['한국 수출, 1년 전보다', '%', 1, '수출 금액이 1년 전 같은 달보다 얼마나 늘었는지예요.'],
  wti: ['국제 유가 WTI', '달러', 1], brent: ['국제 유가 브렌트', '달러', 1], gas: ['천연가스 미국', '달러', 2], copper: ['구리', '달러', 0], alum: ['알루미늄', '달러', 0], nickel: ['니켈', '달러', 0], iron: ['철광석', '달러', 1],
  wheat: ['밀', '달러', 0], soy: ['대두', '달러', 0], palm: ['팜유', '달러', 0], sugar: ['설탕', '달러', 2], coffee: ['커피 아라비카', '달러', 2], cocoa: ['코코아', '달러', 2], gold: ['금', '달러', 0]};
const PER = {wti: '배럴', brent: '배럴', gas: '백만 BTU', copper: '톤', alum: '톤', nickel: '톤', iron: '톤', wheat: '톤', soy: '톤', palm: '톤', sugar: 'kg', coffee: 'kg', cocoa: 'kg', gold: '트로이온스'};
const YOY = ['cpi', 'core', 'pce', 'ppi', 'kcpi', 'export'], STEP = ['fomc', 'bok'];
export const GROUP = [['환율', ['usd', 'jpy', 'eur', 'dollar']], ['금리', ['fomc', 'us2y', 'us10y', 'bok', 'kr3y']], ['물가, 1년 전보다', ['cpi', 'core', 'pce', 'ppi', 'kcpi']], ['경기', ['nfp', 'unrate', 'export']], ['원자재, 달 평균', ['wti', 'brent', 'gas', 'copper', 'alum', 'nickel', 'iron', 'wheat', 'soy', 'palm', 'sugar', 'coffee', 'cocoa', 'gold']]].map(([g, l]) => [g, l.filter(k => O.ind[k])]);
const TODAY = O.at.slice(0, 10), ord = a => Date.parse((a.length === 7 ? a + '-15' : a) + 'T00:00:00Z') / 864e5;
const num = (v, p) => { const s = Math.abs(v).toLocaleString('ko-KR', {minimumFractionDigits: p, maximumFractionDigits: p}); return (v < 0 && /[1-9]/.test(s) ? '−' : '') + s; };
const sign = (v, p, u) => (v > 0 && num(v, p) !== num(0, p) ? '+' : '') + num(v, p) + u;
const val = (k, v) => num(v, D[k][2]) + (D[k][1] === '%' ? '%' : D[k][1] === '천 명' ? '천 명' : D[k][1]);
const when = a => (a.length === 7 ? `${+a.slice(5)}월` : `${+a.slice(5, 7)}.${+a.slice(8)}`), full = a => (a.length === 7 ? `${a.slice(0, 4)}년 ${+a.slice(5)}월` : `${a.slice(0, 4)}년 ${+a.slice(5, 7)}월 ${+a.slice(8)}일`);
/* 지금, 직전, 작년 말, 올해 폭 */
const S = {};
Object.keys(D).forEach(k => { const s = O.ind[k]?.s; if (!s) return; const e = s.at(-1), y = e[0].slice(0, 4), b = s.filter(x => x[0] < y).at(-1), t = s.filter(x => x[0] >= y), r = STEP.includes(k) && b ? [b, ...t] : t; S[k] = {s, e, p: s.at(-2), b, lo: r.reduce((a, x) => (x[1] < a[1] ? x : a)), hi: r.reduce((a, x) => (x[1] > a[1] ? x : a))}; });
const diff = (k, a, b) => (D[k][1] === '%' ? sign(a - b, D[k][2], '%p') : k === 'nfp' ? '' : sign((a / b - 1) * 100, 1, '%'));
const gone = (a, b) => ord(b) - ord(a) > (a.length === 7 ? 45 : 12);
const line = (k, s, x, y, end) => { let d = '', p = null; s.forEach(([a, v]) => { d += p == null || (!STEP.includes(k) && gone(p, a)) ? `M${x(ord(a)).toFixed(1)} ${y(v).toFixed(1)}h.01` : STEP.includes(k) ? `H${x(ord(a)).toFixed(1)}V${y(v).toFixed(1)}` : `L${x(ord(a)).toFixed(1)} ${y(v).toFixed(1)}`; p = a; }); return d + (STEP.includes(k) && end ? `H${x(end).toFixed(1)}` : ''); };
const cut = (k, days) => { const end = STEP.includes(k) ? ord(TODAY) : ord(S[k].e[0]), from = end - days, a = S[k].s.filter(x => ord(x[0]) >= from), b = S[k].s.filter(x => ord(x[0]) < from).at(-1); return {s: STEP.includes(k) && b ? [[new Date(from * 864e5).toISOString().slice(0, 10), b[1]], ...a] : a, end}; };

function Spark({k, w = 60, h = 22}) {
  const {s, end} = cut(k, 372), v = s.map(x => x[1]), lo = Math.min(...v), hi = Math.max(...v), a = ord(s[0][0]);
  return <svg className="sp" width={w} height={h} aria-hidden="true"><path d={line(k, s, t => (t - a) / (end - a || 1) * w, z => h - 3 - (z - lo) / (hi - lo || 1) * (h - 6), end)} /></svg>;
}
/* 눈금: 1, 2, 2.5, 5 가운데 네댓 줄이 나오는 것 */
const ticks = (lo, hi) => { const r = (hi - lo || Math.abs(hi) || 1) / 4, m = 10 ** Math.floor(Math.log10(r)), st = [1, 2, 2.5, 5, 10].find(x => x * m >= r * .85) * m, a = Math.floor(lo / st + 1e-9) * st, o = []; for (let v = a; v < hi + st * .999; v += st) o.push(+v.toFixed(8)); return {o, p: Math.max(0, -Math.floor(Math.log10(st) + 1e-9) + (String(+(st / 10 ** Math.floor(Math.log10(st))).toFixed(2)).includes('.') ? 1 : 0))}; };
const SPAN = {'1개월': 31, '6개월': 184, '1년': 366, '3년': 1097, '5년': 1828};
function Chart({k, H = 262}) {
  const day = S[k].s.at(-1)[0].length === 10 && !STEP.includes(k), opt = day ? ['1개월', '6개월', '1년', '3년'] : ['1년', '3년', '5년'], [pr, setPr] = useState(''), on = opt.includes(pr) ? pr : day ? '1년' : '3년';
  const box = useRef(null), [W, setW] = useState(452), [at, setAt] = useState(null); useEffect(() => { const o = new ResizeObserver(e => setW(Math.max(260, Math.round(e[0].contentRect.width)))); o.observe(box.current); return () => o.disconnect(); }, []); useEffect(() => setAt(null), [k, on]);
  const {s, end} = useMemo(() => cut(k, SPAN[on]), [k, on]), [, u, p] = D[k], {e, b} = S[k], R = 62, X1 = W - R, a = ord(s[0][0]), v = s.map(x => x[1]);
  const own = b && ord(e[0]) - a > 200 && !YOY.includes(k) && k !== 'nfp', T = ticks(Math.min(...v, ...(own ? [b[1]] : [])), Math.max(...v, ...(own ? [b[1]] : []))), lo = T.o[0], hi = T.o.at(-1), x = t => (t - a) / (end - a || 1) * (X1 - 6), y = z => 8 + (hi - z) / (hi - lo || 1) * (H - 34), cur = at == null ? null : s[at], ye = y(e[1]);
  const mon = []; { const n = {'1개월': 0, '6개월': 1, '1년': 2, '3년': 6, '5년': 12}[on], q = new Date(a * 864e5); q.setUTCDate(1); for (let i = 0; i < 80; i++) { q.setUTCMonth(q.getUTCMonth() + 1); const t = q / 864e5; if (t > end) break; if (n && q.getUTCMonth() % n === 0) mon.push([t, on === '3년' || on === '5년' ? `${String(q.getUTCFullYear()).slice(2)}.${q.getUTCMonth() + 1}` : `${q.getUTCMonth() + 1}월`]); } if (!n) for (let t = Math.ceil(a) + 3; t < end; t += 7) mon.push([t, when(new Date(t * 864e5).toISOString().slice(0, 10))]); }
  const move = ev => { const r = ev.currentTarget.getBoundingClientRect(), t = a + (ev.clientX - r.left) / (X1 - 6) * (end - a); let j = 0; s.forEach((q, i) => { if (Math.abs(ord(q[0]) - t) < Math.abs(ord(s[j][0]) - t)) j = i; }); if (STEP.includes(k)) j = Math.max(0, s.filter(q => ord(q[0]) <= t).length - 1); setAt(j); };
  const key = ev => { const d = {ArrowLeft: -1, ArrowRight: 1}[ev.key]; if (d) { ev.preventDefault(); setAt(i => Math.max(0, Math.min(s.length - 1, (i ?? s.length - 1) + d))); } if (ev.key === 'Escape') setAt(null); };
  const sh = cur || e, c = !cur && b ? (YOY.includes(k) ? `${when(e[0])}, 1년 전보다` : k === 'nfp' ? `${when(e[0])}, 앞 달보다` : `작년 말보다 ${sign(e[1] - b[1], p, u === '%' ? '%p' : '')}${u === '%' ? '' : ` (${diff(k, e[1], b[1])})`}`) : full(sh[0]);
  return <div className="cc" ref={box}><div className="hd"><div><h3>{D[k][0]}</h3><p className="q" aria-live="polite"><b>{num(sh[1], p)}</b>{u}{PER[k] && <small>, 1{PER[k]}</small>} <span>{c}</span></p></div><div className="pr" role="group" aria-label="기간">{opt.map(z => <button key={z} type="button" aria-pressed={z === on} onClick={() => setPr(z)}>{z}</button>)}</div></div>
    <svg className="ch" width={W} height={H} role="img" tabIndex={0} aria-label={`${D[k][0]}, ${full(s[0][0])}부터 ${full(e[0])}까지. 지금 ${val(k, e[1])}. 화살표로 날마다 볼 수 있어요`} onPointerMove={move} onPointerLeave={() => setAt(null)} onKeyDown={key}>
      {T.o.map(z => <g key={z}><line className="g" x1="0" x2={X1} y1={y(z)} y2={y(z)} />{Math.abs(y(z) - ye) > 17 && <text x={X1 + 8} y={y(z) + 4}>{num(z, T.p)}</text>}</g>)}
      {mon.map(([t, n]) => x(t) > 10 && x(t) < X1 - 20 && <text key={t} x={x(t)} y={H - 6} textAnchor="middle">{n}</text>)}
      {own && <><line className="bs" x1="0" x2={X1} y1={y(b[1])} y2={y(b[1])} /><text className="bt" x={Math.abs(ye - y(b[1])) > 26 ? X1 - 4 : 2} textAnchor={Math.abs(ye - y(b[1])) > 26 ? 'end' : 'start'} y={y(b[1]) - 6}>작년 말 {num(b[1], p)}</text></>}
      {T.o[0] < 0 && hi > 0 && <line className="z" x1="0" x2={X1} y1={y(0)} y2={y(0)} />}
      <path className="l" d={line(k, s, x, y, end)} />
      {!STEP.includes(k) && s.length > 1 && gone(s.at(-2)[0], e[0]) && <circle className="tg" cx={x(ord(e[0]))} cy={ye} r="2.5" />}
      <rect className="tg" x={X1} y={ye - 10} width={R} height="20" /><text className="tv" x={X1 + 8} y={ye + 4.5}>{num(e[1], p)}</text>
      {cur && <><line className="cx" x1={x(ord(cur[0]))} x2={x(ord(cur[0]))} y1="8" y2={H - 26} /><circle className="tg" cx={x(ord(cur[0]))} cy={y(cur[1])} r="3.5" /></>}</svg></div>;
}
const Src = ({k}) => { const x = O.ind[k]; return <>{x.src} <a href={x.url} target="_blank" rel="noopener noreferrer">원문</a></>; };
const wonE = v => { const a = Math.abs(v), r = Math.round(a); return (v > 0 ? '+' : '−') + (r >= 10000 ? `${Math.floor(r / 10000)}조 ${(r % 10000).toLocaleString('ko-KR')}억` : r >= 10 ? `${r.toLocaleString('ko-KR')}억` : `${a.toFixed(1)}억`); }, jo = v => wonE(v).slice(1);
const Doc = ({no}) => <a href={`https://dart.fss.or.kr/dsaf001/main.do?rcpNo=${no}`} target="_blank" rel="noopener noreferrer">사업보고서</a>;
function Cos({n = 9}) {
  const [open, setOpen] = useState(''), [all, setAll] = useState(false), [w, setW] = useState(''), z = w.trim(), L = all ? FX.r.filter(r => !z || r[1].toLowerCase().includes(z.toLowerCase()) || r[0].startsWith(z)) : FX.r.slice(0, n);
  return <div className="ct"><div className="hd"><h3>원 / 달러가 10% 오르면 세전이익</h3>{all && <input value={w} onChange={e => setW(e.target.value)} placeholder="회사 이름" aria-label="회사 이름으로 거르기" />}</div>
    <div className={all ? 'scr' : ''} tabIndex={all ? 0 : undefined}><table className="t"><thead><tr><th scope="col">회사</th><th scope="col">2025년 말</th><th scope="col">2024년 말</th><th scope="col">영업이익에 견줘</th></tr></thead><tbody>{L.map(r => { const [c, name, v, p, op, no, a] = r, on = open === c; return [<tr key={c} className={on ? 'on' : ''}><th scope="row"><button type="button" aria-expanded={on} onClick={() => setOpen(on ? '' : c)}>{name}</button></th><td className="v">{wonE(v)}</td><td>{p == null ? '' : wonE(p)}</td><td>{op > 0 ? `${(Math.abs(v) / op * 100).toFixed(Math.abs(v) / op >= .1 ? 0 : 1)}%` : op != null ? '적자' : ''}</td></tr>,
      on && <tr key={c + 'x'} className="ex"><td colSpan={4}>{a ? <>달러 자산 {jo(a[0])}, 달러 빚 {jo(a[1])}. {a[0] > a[1] ? '자산이' : '빚이'} {jo(a[0] - a[1])} 더 많아요. </> : v > 0 ? '달러 자산이 달러 빚보다 많아서 환율이 오르면 이익이 늘어요. ' : '달러 빚이 달러 자산보다 많아서 환율이 오르면 이익이 줄어요. '}<Doc no={no} /> <CoA t={c} n={name}>회사 화면</CoA></td></tr>]; })}</tbody></table></div>
    {all && !L.length && <p className="s">이 이름은 없어요. 보고서에 이 값을 적지 않았거나, 기준이 달라 뺀 회사예요.</p>}<p className="s"><button type="button" className="lk" onClick={() => { setAll(!all); setW(''); }}>{all ? '큰 곳만 보기' : `${FX.r.length}곳 모두 보기`}</button></p></div>;
}
function Items() {
  const x = O.ind.items, m = Math.max(...x.rows.map(r => Math.abs(r[1]))), L = [...x.rows].sort((a, b) => b[1] - a[1]), neg = Math.min(0, ...L.map(r => r[1])), z = 6 - neg / (m - neg) * 94, W = v => Math.abs(v) / (m - neg) * 94;
  return <div className="ct"><h3>무엇이 올랐나, {when(x.ref)}</h3><table className="t it"><thead><tr><th scope="col">항목</th><th scope="col">1년 전보다</th><th scope="col" className="br"><span className="sr">크기</span></th></tr></thead><tbody>{L.map(([n, v]) => <tr key={n}><th scope="row">{n}</th><td className="v">{sign(v, 1, '%')}</td><td className="br"><i className={v < 0 ? 'n' : ''} style={{left: `${v < 0 ? z - W(v) : z}%`, width: `${W(v)}%`}} /></td></tr>)}</tbody></table><p className="s">많이 쓰는 항목 {L.length}개를 골랐어요. 계절 조정을 하지 않은 값이에요.</p></div>;
}
/* 같은 갈래의 지표를 나란히 */
function Beside({k, set}) {
  const [g, l] = GROUP.find(x => x[1].includes(k)), L = l.filter(x => x !== k).slice(0, 9);
  return <div className="ct"><h3>같이 볼 지표, {g}</h3><table className="t"><thead><tr><th scope="col">지표</th><th scope="col">지금</th><th scope="col">작년 말</th><th scope="col">달라진 만큼</th></tr></thead><tbody>{L.map(x => <tr key={x}><th scope="row"><button type="button" onClick={() => set(x)}>{D[x][0]}</button></th><td className="v">{val(x, S[x].e[1])}</td><td>{S[x].b ? val(x, S[x].b[1]) : ''}</td><td>{S[x].b ? diff(x, S[x].e[1], S[x].b[1]) : ''}</td></tr>)}</tbody></table></div>;
}
const Side = ({k, set, n}) => (k === 'usd' ? <Cos n={n} /> : k === 'cpi' && O.ind.items ? <Items /> : <Beside k={k} set={set} />);
function Note({k}) {
  const b = [S[k].lo, S[k].hi].map(x => `${x[0].length === 10 ? full(x[0]).slice(6) : when(x[0])} ${val(k, x[1])}`);
  const nx = next(k);
  return <p className="s">{!STEP.includes(k) && <>올해 가장 높은 때 {b[1]}, 가장 낮은 때 {b[0]}. </>}{D[k][3]} {['cpi', 'core'].includes(k) && '2025년 10월은 미국 정부가 조사하지 못해서 2025년 10월과 2026년 10월 값이 없어요. '}{GROUP.at(-1)[1].includes(k) && '한 달 평균 값이에요. '}{nx && <>다음 발표는 {+nx.d.slice(5, 7)}월 {+nx.d.slice(8)}일 {nx.t}{nx.ref ? ` (${nx.ref} 값)` : ''}이에요. </>}<Src k={k} /></p>;
}
const HOME = ['usd', 'us10y', 'us2y', 'fomc', 'wti', 'export', 'cpi', 'kcpi'].filter(k => S[k]);
export function HomeInd() {
  const [k, set] = useState('usd');
  return <section className="mac" aria-labelledby="mac-h"><div className="bhd"><h2 id="mac-h">지표와 회사</h2><a className="lk" href="?s=ind">지표 모두 보기</a></div><div className="m3">
    <table className="t wl"><thead><tr><th scope="col">지표</th><th scope="col">1년</th><th scope="col">지금</th><th scope="col">작년 말보다</th></tr></thead><tbody>{(HOME.includes(k) ? HOME : [...HOME.slice(0, -1), k]).map(x => <tr key={x} className={x === k ? 'on' : ''}><th scope="row"><button type="button" aria-pressed={x === k} onClick={() => set(x)}>{D[x][0]}<small>{when(S[x].e[0])}</small></button></th><td><Spark k={x} /></td><td className="v">{val(x, S[x].e[1])}</td><td>{S[x].b && diff(x, S[x].e[1], S[x].b[1])}</td></tr>)}</tbody></table>
    <div><Chart k={k} /><Note k={k} /></div><Side k={k} set={set} n={9} /></div>
    {k === 'usd' && <p className="s ft">세전이익은 회사가 2025년 사업보고서에 적은 값이에요. 연말에 가진 달러 자산과 빚만 따졌고, 수출로 더 버는 몫은 들어 있지 않아요. 10% 기준으로 적은 회사만 모았고, 삼성전자나 현대차처럼 5%로 적은 회사는 섞지 않았어요. LG화학에는 LG에너지솔루션이 들어 있어요.</p>}</section>;
}
export function IndPage() {
  const q = new URLSearchParams(location.search).get('k'), [k, set0] = useState(S[q] ? q : 'cpi'), side = useRef(null), about = ['nfp', 'fomc'].includes(k) ? null : M.ind[{usd: 'usdkrw'}[k] || k];
  const set = x => { set0(x); try { history.replaceState(null, '', `?s=ind&k=${x}`); } catch { /* 주소를 못 바꾸는 곳 */ } if (matchMedia('(max-width: 68rem)').matches) setTimeout(() => side.current?.scrollIntoView({behavior: 'smooth', block: 'start'}), 0); };
  return <main className="page ind"><header className="mhd"><h1>지표</h1><p className="lead">작년 말에서 얼마나 움직였는지, 무엇이 움직였는지 보여 줘요. {full(TODAY)}에 받은 값이에요.</p></header>
    <div className="wide mac"><div className="i2"><div className="tblwrap"><table className="t big"><thead><tr><th scope="col">지표</th><th scope="col">기준</th><th scope="col">지금</th><th scope="col">직전</th><th scope="col">작년 말</th><th scope="col">달라진 만큼</th><th scope="col" className="rg">올해 낮은 값과 높은 값</th></tr></thead>{GROUP.map(([g, l]) => <tbody key={g}><tr className="gr"><th colSpan={7} scope="rowgroup">{g}</th></tr>{l.map(x => { const {e, p, b, lo, hi} = S[x], f = v => num(v, D[x][2]) + (D[x][1] === '%' ? '%' : ''); return <tr key={x} className={x === k ? 'on' : ''}><th scope="row"><button type="button" aria-pressed={x === k} onClick={() => set(x)}>{D[x][0]}{(PER[x] || x === 'nfp') && <small> {PER[x] ? `1${PER[x]}, 달러` : '천 명'}</small>}</button></th><td>{when(e[0])}</td><td className="v">{f(e[1])}</td><td>{f(p[1])}{gone(p[0], e[0]) && !STEP.includes(x) && <small> {when(p[0])}</small>}</td><td>{b && f(b[1])}</td><td>{b && diff(x, e[1], b[1])}</td><td className="rg"><span>{num(lo[1], D[x][2])}</span><i><b style={{left: `${(e[1] - lo[1]) / (hi[1] - lo[1] || 1) * 100}%`}} /></i><span>{num(hi[1], D[x][2])}</span></td></tr>; })}</tbody>)}</table></div>
      <aside ref={side} aria-live="polite"><Chart k={k} H={240} /><Note k={k} />{about?.one && <p className="ab">{about.one}</p>}<Side k={k} set={set} n={12} />{k === 'usd' && <p className="s">연말에 가진 달러 자산과 빚만 따진 값이에요. 수출로 더 버는 몫은 들어 있지 않아요.</p>}</aside></div>
      <p className="s ft">미국 물가와 고용은 노동통계국 자료를 {full(TODAY)}에 받았어요. 노동통계국은 이 화면의 셈을 확인해 주지 않아요. 원자재는 세계은행(The World Bank, Commodity Markets) 자료예요.</p></div></main>;
}
