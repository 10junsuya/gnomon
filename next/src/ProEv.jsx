// Pro 공시: 2026년 것(손으로 확인한 사실)과 다른 화면에 붙이는 조각. 6년 표는 ProEvh.jsx
import {useState} from 'react';
import DATA from './proev.json';
import {evLive, evRows, won, useEvx, EvhLeft, EvhTabs, EvhMid, EvhSide, TxtSide, evNow, evEvery, evFind} from './ProEvh';
import {big3All, big3Tail} from './prodelta';
import {ASOF} from './mktday';
import {ASOF as ASOF_} from './live';
import './projb.css';

export const hasEv = () => true, evItems = t => DATA[t]?.items || [];
export const firstEv = {v: 'list', k: 'all', y: '2026', w: '', g: '', by: 'd', up: false, fk: 'all', id: null, noise: false};
const D = d => `${+d.slice(4, 6)}월 ${+d.slice(6)}일`, D9 = D, NOW = ASOF_;

export function EvLeft({t, sel, setSel}) { return useEvx(t) ? <EvhLeft t={t} sel={sel} setSel={setSel} noise={DATA[t]?.noise.length} /> : null; }
/* 목록 위의 세 칸: 2026년에 가장 큰 것. 누르면 그 건이나 그 갈래 */
const Sum = ({c, sel, setSel, now}) => { const one = x => /^\d{14}$/.test(x[4]), KY = {mile: 'recv'}, on = x => (one(x) ? now?.no === x[4] : sel.k === (KY[x[4]] || x[4])); return <section className="evs">{c.sum.map(x => <button key={x[1]} type="button" aria-pressed={!!on(x)} onClick={() => setSel(s => (one(x) ? {...s, k: 'all', y: '2026', w: '', id: x[4]} : {...s, k: s.k === (KY[x[4]] || x[4]) ? 'all' : KY[x[4]] || x[4], y: '2026', w: '', id: null}))}><span>{x[1]}</span><b>{x[2]}<small>원</small></b><small>{x[3]}</small></button>)}</section>; };
/* 목록 위의 세 줄: 지난 석 달의 큰일. 실적과 해명, 고친 공시는 빼고 개요의 큰 공시와 같은 차례로 고른다 */
function Big({t, P, D, sel, setSel}) {
  const [all3, setAll3] = useState(''), X = evEvery(t), A3 = big3All(P, t, X, ASOF), L = all3 === t ? A3 : A3.slice(0, 5), T = big3Tail(P, t, X, ASOF), Row = x => { const m = /^(\d+월 \d+일), (.*)$/s.exec(x.s), no = x.no && evFind(t, x.no)?.no; return <div key={x.id}><h3>{m ? m[1] : /^\d{8}$/.test(x.d || '') ? `${x.d.slice(0, 4) === ASOF.slice(0, 4) ? '' : `${x.d.slice(0, 4)}년 `}${D9(x.d)}` : ''}</h3><ul><li><button type="button" disabled={!no} aria-pressed={sel.id === no && !!no} onClick={() => setSel(s => ({...s, k: 'all', y: 'all', w: '', id: no}))}>{m ? m[2] : x.s}</button></li></ul></div>; };
  return <section className="jb top3 ev3"><h2>지난 석 달의 큰일</h2>{L.map(Row)}{!T.some ? <p>석 달 사이에 받아 둔 주요 공시가 없어요.</p> : <p>{L.length ? '' : '석 달 사이에 이 자를 넘는 공시는 없어요. '}{T.rule}{T.b ? ` ${T.but}` : ''}</p>}{T.b && Row(T.b)}{A3.length > 5 && <button type="button" className="fmore" onClick={() => setAll3(all3 === t ? '' : t)}>{all3 === t ? '큰 다섯 건만 보기' : `큰 순서로 다섯 건이에요. 이 자를 넘는 공시 ${A3.length - 5}건 더 보기`}</button>}</section>;
}
export function EvMid({t, P, D, sel, setSel}) {
  const c = DATA[t], on = useEvx(t); if (!on) return <p className="tnone">불러오는 중이에요.</p>; if (on < 0) return <p className="tnone">받아 둔 2021년 뒤 공시 가운데 이 회사의 주요 공시는 없어요.</p>;
  return <div className="evm"><EvhTabs t={t} sel={sel} setSel={setSel} />{sel.noise && c ? <><p className="lead">설명회 안내, 주주총회, 매달 나오는 지분 신고예요. {c.noise.length}건.</p><ol className="evl">{c.noise.map(([d, ti, no]) => <li key={no} className="nz"><a href={`https://dart.fss.or.kr/dsaf001/main.do?rcpNo=${no}`} target="_blank" rel="noopener noreferrer"><time>{D(d)}</time><span>{ti}</span></a></li>)}</ol></>
    : <>{sel.v === 'list' && sel.k === 'all' && !sel.w && P && <Big t={t} P={P} D={D} sel={sel} setSel={setSel} />}{sel.v === 'list' && sel.y === '2026' && !sel.w && c && <Sum c={c} sel={sel} setSel={setSel} now={evNow(t, sel)} />}<EvhMid t={t} sel={sel} setSel={setSel} /></>}</div>;
}

/* 공시를 그 공시가 바꾸는 자리에 붙인다: 숫자 항목마다 이어지는 갈래 */
const con = i => i.grp === 'con', inv = i => (i.grp === 'inv' || (i.k === 'biz' && /증설|사옥/.test(i.t))) && !i.plan && i.amt, paid = i => i.k === 'hold' && i.amt;
const ON = {rev: i => ['con', 'lic', 'mile'].includes(i.grp), revg: i => ['con', 'lic', 'mile'].includes(i.grp), capex: i => inv(i) || i.k === 'ma', fcf: i => inv(i) || i.k === 'ma', assets: i => inv(i) || i.k === 'ma', cash: i => paid(i) || i.k === 'ma', eq: paid, liab: i => i.k === 'fund' && i.amt, debt: i => i.k === 'fund' && i.amt};
const SAY = {rev: '공시한 날로 나눴어요. 계약 금액이 이 분기 매출에 들어갔다는 뜻은 아니에요.', capex: '이사회가 정한 전체 금액이에요. 이 분기에 쓴 돈이 아니에요.'};
SAY.revg = SAY.rev; SAY.fcf = SAY.assets = SAY.capex;
const qOf = d => `${d.slice(0, 4)}Q${Math.ceil(+d.slice(4, 6) / 3)}`;
export const evMarks = (t, k) => { const o = {}; if (ON[k]) evItems(t).filter(ON[k]).forEach(i => { const q = qOf(i.d); o[q] = (o[q] || 0) + 1; }); return o; };
const Rows = ({a, open}) => <ul className="evr">{a.map(i => <li key={i.no}><button type="button" onClick={() => open(i.no)}><time>{D(i.d)}</time><b>{i.t}</b><span>{i.won}</span></button></li>)}</ul>;

/* 숫자 화면 오른쪽: 고른 분기에 나온 공시 가운데 이 항목과 이어지는 것 */
export function EvNear({t, k, q, last, open}) {
  if (!ON[k]) return null; const a = evItems(t).filter(ON[k]), now = a.filter(i => qOf(i.d) === q), after = q === last ? a.filter(i => qOf(i.d) > q) : [];
  if (!now.length && !after.length) return null;
  return <>{now.length > 0 && <><h3>이 분기에 나온 공시</h3><Rows a={now} open={open} /></>}{after.length > 0 && <><h3>분기가 끝난 뒤 나온 공시</h3><Rows a={after} open={open} /></>}{SAY[k] && <p className="tno">{SAY[k]}</p>}</>;
}

/* 제품 화면: 이 제품에 걸린 공시 */
export function EvProd({t, i, j, open}) {
  const own = evItems(t).filter(x => x.go && x.go[0] === i && x.go[1] === j && j === 3), a = own.length || j === 3 ? own : evItems(t).filter(x => x.go && x.go[0] === i && x.go[1] !== 3); if (!a.length) return null;   // 3번 칸(실리콘 캐패시터, 유리기판)만 공시가 제품을 콕 집어 적었다
  return <section className="evp"><h3>이어진 공시 <small>{own.length ? '2026년' : `2026년. 공시에는 ${i ? '기판' : 'MLCC'}이라고만 적혀 있어서 어느 제품인지는 알 수 없어요.`.replace('MLCC이라고', 'MLCC라고')}</small></h3><Rows a={a} open={open} /></section>;
}

/* 개요: 아직 끝나지 않은 계약과 공사를 끝나는 날까지 막대로 */
const ms = d => Date.UTC(+d.slice(0, 4), +d.slice(4, 6) - 1, +d.slice(6)), sumWon = n => { const e = Math.round(n / 1e8), j = Math.floor(e / 1e4), r = e % 1e4; return `${j ? j + '조 ' : ''}${r ? r.toLocaleString('ko-KR') + '억' : ''}`.trim(); };
export function EvOn({t, open, openGroup}) {
  const g = evLive(t); if (!g.length) return null; const L = g.slice(0, 8), more = g.length - L.length, late = evItems(t).filter(i => i.late), con = L.some(x => x.ty === 'con'), y0 = Math.max(2024, Math.min(2026, ...L.map(x => +x.s.slice(0, 4)))), y1 = Math.min(2036, +L.map(x => x.e).sort().at(-1).slice(0, 4)), lo = ms(`${y0}0101`), hi = ms(`${y1 + 1}0101`), X = d => (Math.min(Math.max(ms(d), lo), hi) - lo) / (hi - lo) * 100, yrs = [...Array(y1 - y0 + 1).keys()].map(n => y0 + n), step = Math.ceil(yrs.length / 6);
  return <section className="evo"><h2>진행 중인 일 <small>{con && '파란 막대는 계약 기간, '}검은 막대는 투자나 거래를 마칠 때까지. 세로줄은 오늘</small></h2>
    <div className="gx"><i>{yrs.filter((y, n) => n % step === 0).map(y => <span key={y} style={{left: `${X(`${y}0101`)}%`}}>{y}</span>)}</i></div>
    {L.map(x => { const i = x.a[0], n = x.a.length; return <button key={x.k} type="button" onClick={() => (n > 1 ? openGroup(x.k) : open(i.no))}><b>{n > 1 ? `${x.k} ${n}건` : i.t}</b><span className="gt">{yrs.filter((y, n) => n && n % step === 0).map(y => <i key={y} style={{left: `${X(`${y}0101`)}%`}} />)}<em className={x.ty === 'con' ? '' : 'bd'} style={{left: `${X(x.s)}%`, width: `${Math.max(.6, X(x.e) - X(x.s))}%`}} /><i className="td" style={{left: `${X(NOW)}%`}} /></span><span className="ge">{x.e.slice(0, 4)}년 {+x.e.slice(4, 6)}월까지</span><span className="ga">{sumWon(x.amt)}</span></button>; })}
    {(more > 0 || con) && <p>{L.some(x => x.a[0].sub === '두산에너빌리티') && '공급계약은 자회사 두산에너빌리티가 맺은 것이에요. '}{con && '금액은 계약한 전체 금액이라, 이미 매출로 적은 몫도 들어 있어요.'}{more > 0 && ` 이 밖에 ${more}갈래는 공시 탭의 다가올 날짜에 있어요.`}</p>}
    {late.length > 0 && <p>예정일이 지났는데 끝났다는 공시를 찾지 못한 일: {late.map((i, n) => <span key={i.no}>{n > 0 && ', '}<button type="button" onClick={() => open(i.no)}>{i.t}</button> ({D(i.end)})</span>)}</p>}</section>;
}

/* 거래 상대 화면: 이름을 숨긴 계약 */
export function EvHidden({t, openCon}) {
  const a = evItems(t).filter(con); if (!a.length) return null;
  return <button type="button" className="evh" onClick={() => openCon(a[0].no)}><b>상대 이름을 숨긴 공급계약 {a.length}건</b><span>{sumWon(a.reduce((s, x) => s + x.amt, 0))}</span><small>2026년에 공시했어요. 계약이 끝난 뒤 이름을 밝혀요.</small></button>;
}

const NUMS = i => (con(i) ? ['rev', '매출'] : inv(i) || i.k === 'ma' ? ['capex', 'CAPEX'] : paid(i) ? ['eq', '자본총계'] : i.k === 'fund' && i.amt ? ['liab', '부채총계'] : null);
/* 오른쪽 칸: 6년 기록의 그 건에, 2026년 것은 손으로 확인한 사실을 더한다 */
export function EvSide({t, sel, goProd, goNum}) {
  const on = useEvx(t); if (sel.v === 'txt') return <TxtSide t={t} />; if (!on) return null; const h = evNow(t, sel), i = h && evItems(t).find(x => x.no === h.no), th = i?.thread?.filter(x => x[3] || !x[2]) || [];
  return <EvhSide t={t} i={h} more={i && <>{th.length > 0 && <ul className="evn">{th.filter(x => x[3]).map(([d, a, , n]) => <li key={d + a}><b>{D(d)}, {a}</b><p>{n}</p></li>)}</ul>}{i.late && !i.thread && <p className="tno">예정일이 지났어요. 끝났다는 공시는 따로 찾지 못했어요.</p>}{i.facts?.length > 0 && <dl className="psp">{i.facts.map(([a, b]) => <div key={a}><dt>{a}</dt><dd>{b}</dd></div>)}</dl>}</>}
    go={i && <>{i.go && t === '009150' && <p><button type="button" className="open" onClick={() => goProd(...i.go)}>이 제품 보기</button></p>}{NUMS(i) && <p><button type="button" className="open" onClick={() => goNum(NUMS(i)[0], qOf(i.d))}>{NUMS(i)[1]} 숫자와 같이 보기</button></p>}</>} />;
}

/* 다른 화면의 오른쪽 칸: 알림을 뺀 짧은 목록. 누르면 공시 탭의 그 건으로 */
export function EvShort({t, open}) {
  const on = useEvx(t); if (!DATA[t]) { const a = on > 0 ? evRows(t, {k: 'all', y: 'all', w: '', by: 'd'}).filter(i => i.ty !== 'perf').slice(0, 14) : []; return a.length ? <ol className="tev">{a.map(i => <li key={i.no}><time>{i.d.slice(2, 4)}.{i.d.slice(4, 6)}.{i.d.slice(6)}</time><button type="button" onClick={() => open(i.no)}>{i.t}{i.amt > 0 && <small>{won(i.amt)} 원</small>}</button></li>)}</ol> : <p className="tnone">{on ? '받아 둔 2021년 뒤 공시 가운데 주요 공시는 없어요.' : '불러오는 중이에요.'}</p>; }
  return <ol className="tev">{evItems(t).map(i => <li key={i.no}><time>{i.d.slice(4, 6)}.{i.d.slice(6)}</time><button type="button" onClick={() => open(i.no)}>{i.t}{i.won && <small>{i.won} 원</small>}</button></li>)}</ol>;
}
