// Pro 공시: 2026년 것(손으로 확인한 사실)과 다른 화면에 붙이는 조각. 6년 표는 ProEvh.jsx
import DATA from './proev.json';
import {EvhLeft, EvhTabs, EvhMid, EvhSide, evNow} from './ProEvh';

export const hasEv = t => !!DATA[t], evItems = t => DATA[t]?.items || [];
export const firstEv = {v: 'list', k: 'all', y: '2026', w: '', by: 'd', up: false, fk: 'all', id: null, noise: false};
const D = d => `${+d.slice(4, 6)}월 ${+d.slice(6)}일`, NOW = '20261223';

export const EvLeft = ({t, sel, setSel}) => <EvhLeft t={t} sel={sel} setSel={setSel} noise={DATA[t].noise.length} />;
/* 목록 위의 세 칸: 2026년에 가장 큰 것. 누르면 그 건이나 그 갈래 */
const Sum = ({c, sel, setSel, now}) => { const one = x => /^\d{14}$/.test(x[4]), KY = {mile: 'recv'}, on = x => (one(x) ? now?.no === x[4] : sel.k === (KY[x[4]] || x[4])); return <section className="evs">{c.sum.map(x => <button key={x[1]} type="button" aria-pressed={!!on(x)} onClick={() => setSel(s => (one(x) ? {...s, k: 'all', y: '2026', w: '', id: x[4]} : {...s, k: s.k === (KY[x[4]] || x[4]) ? 'all' : KY[x[4]] || x[4], y: '2026', w: '', id: null}))}><span>{x[1]}</span><b>{x[2]}<small>원</small></b><small>{x[3]}</small></button>)}</section>; };
export function EvMid({t, sel, setSel}) {
  const c = DATA[t];
  return <div className="evm"><EvhTabs t={t} sel={sel} setSel={setSel} />{sel.noise ? <><p className="lead">설명회 안내, 주주총회, 매달 나오는 지분 신고예요. {c.noise.length}건.</p><ol className="evl">{c.noise.map(([d, ti, no]) => <li key={no} className="nz"><a href={`https://dart.fss.or.kr/dsaf001/main.do?rcpNo=${no}`} target="_blank" rel="noopener noreferrer"><time>{D(d)}</time><span>{ti}</span></a></li>)}</ol></>
    : <>{sel.v === 'list' && sel.y === '2026' && !sel.w && <Sum c={c} sel={sel} setSel={setSel} now={evNow(t, sel)} />}<EvhMid t={t} sel={sel} setSel={setSel} /></>}</div>;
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
export function EvOn({t, open, openCon}) {
  const live = evItems(t).filter(i => i.end && i.end > NOW && (i.amt || i.k === 'ma')), g = {}, out = [];
  live.forEach(i => { const key = con(i) && (i.gk || i.go) ? i.gk || i.go.join() : i.no; if (!g[key]) { g[key] = {i, a: []}; out.push(g[key]); } g[key].a.push(i); });
  const late = evItems(t).filter(i => i.late); if (!out.length) return null;
  const start = i => { const m = (i.facts || []).map(f => /^(\d{4})-(\d\d)-(\d\d) ~/.exec(f[1])).find(Boolean); return m ? m[1] + m[2] + m[3] : i.d; };
  const L = out.map(({i, a}) => ({i, n: a.length, amt: a.reduce((s, x) => s + x.amt, 0), s: a.map(start).sort()[0], e: a.map(x => x.end).sort().at(-1)})).sort((a, b) => b.amt - a.amt);
  const more = L.splice(8).length, y1 = +L.map(x => x.e).sort().at(-1).slice(0, 4), lo = ms('20260701'), hi = ms(`${y1 + 1}0101`), X = d => (Math.min(Math.max(ms(d), lo), hi) - lo) / (hi - lo) * 100;
  return <section className="evo"><h2>진행 중인 일 <small>파란 막대는 물건을 대는 기간, 검은 막대는 투자나 거래를 마칠 때까지</small></h2>
    <div className="gx"><i>{[...Array(y1 - 2026 + 1).keys()].filter(n => n || y1 < 2029).map(n => <span key={n} style={{left: `${n ? X(`${2026 + n}0101`) : 0}%`}}>{2026 + n}</span>)}</i></div>
    {L.map(({i, n, amt, s, e}) => <button key={i.no} type="button" onClick={() => (con(i) && n > 1 ? openCon(i.no) : open(i.no))}><b>{n > 1 ? `${i.gk || i.t} ${n}건` : i.t}</b><span className="gt">{[...Array(y1 - 2026).keys()].map(m => <i key={m} style={{left: `${X(`${2027 + m}0101`)}%`}} />)}<i className="td" style={{left: `${X(NOW)}%`}} /><em className={con(i) ? '' : 'bd'} style={{left: `${X(s)}%`, width: `${X(e) - X(s)}%`}} /></span><span className="ge">{e.slice(0, 4)}년 {+e.slice(4, 6)}월까지</span><span className="ga">{sumWon(amt)}</span></button>)}
    {more > 0 && <p>이 밖에 {more}갈래는 공시 탭에 있어요.</p>}
    {late.length > 0 && <p>예정일이 지났는데 끝났다는 공시를 찾지 못한 일: {late.map((i, n) => <span key={i.no}>{n > 0 && ', '}<button type="button" onClick={() => open(i.no)}>{i.t}</button> ({D(i.end)})</span>)}</p>}</section>;
}

/* 거래 상대 화면: 이름을 숨긴 계약 */
export function EvHidden({t, openCon}) {
  const a = evItems(t).filter(con); if (!a.length) return null;
  return <button type="button" className="evh" onClick={() => openCon(a[0].no)}><b>상대 이름을 숨긴 공급계약 {a.length}건</b><span>{sumWon(a.reduce((s, x) => s + x.amt, 0))}</span><small>2026년에 공시했어요. 계약이 끝난 뒤 이름을 밝혀요.</small></button>;
}

const NUMS = i => (con(i) ? ['rev', '매출'] : inv(i) || i.k === 'ma' ? ['capex', '설비투자'] : paid(i) ? ['eq', '자본총계'] : i.k === 'fund' && i.amt ? ['liab', '부채총계'] : null);
/* 오른쪽 칸: 6년 기록의 그 건에, 2026년 것은 손으로 확인한 사실을 더한다 */
export function EvSide({t, sel, goProd, goNum}) {
  const h = evNow(t, sel), i = h && evItems(t).find(x => x.no === h.no), th = i?.thread?.filter(x => x[3] || !x[2]) || [];
  return <EvhSide i={h} more={i && <>{th.length > 0 && <ul className="evn">{th.filter(x => x[3]).map(([d, a, , n]) => <li key={d + a}><b>{D(d)}, {a}</b><p>{n}</p></li>)}</ul>}{i.late && !i.thread && <p className="tno">예정일이 지났어요. 끝났다는 공시는 따로 찾지 못했어요.</p>}{i.facts?.length > 0 && <dl className="psp">{i.facts.map(([a, b]) => <div key={a}><dt>{a}</dt><dd>{b}</dd></div>)}</dl>}</>}
    go={i && <>{i.go && t === '009150' && <p><button type="button" className="open" onClick={() => goProd(...i.go)}>이 제품 보기</button></p>}{NUMS(i) && <p><button type="button" className="open" onClick={() => goNum(NUMS(i)[0], qOf(i.d))}>{NUMS(i)[1]} 숫자와 같이 보기</button></p>}</>} />;
}

/* 다른 화면의 오른쪽 칸: 알림을 뺀 짧은 목록. 누르면 공시 탭의 그 건으로 */
export function EvShort({t, open}) {
  return <ol className="tev">{evItems(t).map(i => <li key={i.no}><time>{i.d.slice(4, 6)}.{i.d.slice(6)}</time><button type="button" onClick={() => open(i.no)}>{i.t}{i.won && <small>{i.won} 원</small>}</button></li>)}</ol>;
}
