// 지표와 발표 캘린더. 자료는 지금 노몬 앱(data/macro.json, views.json, events.json)의 실제 값만
import {useState} from 'react';
import M from './macro.json';

const TODAY = new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 10), GOT = `${+M.gen.slice(5, 7)}월 ${+M.gen.slice(8, 10)}일`;
const IND = M.ind, K = Object.keys(IND);
const fmt = (v, o) => v == null ? '' : neg((o.dec ? v.toFixed(o.dec) : v.toLocaleString('ko-KR', {maximumFractionDigits: 2})) + (o.unit || ''));
const neg = s => String(s).replace(/^-/, '−'), md = d => (/^\d{4}-\d\d-\d\d$/.test(d || '') ? `${+d.slice(5, 7)}월 ${+d.slice(8)}일` : d);
const fresh = o => Date.parse(M.gen.slice(0, 10)) - Date.parse(o.asof) < 8 * 864e5;   // 여드레 넘게 새 값이 없으면 '지금 시장'에서 뺀다
const val = o => o.now ?? o.last?.a, prev = o => o.now != null ? (o.chg != null ? +(o.now - o.chg).toFixed(4) : null) : o.last?.p;
const WD = ['일', '월', '화', '수', '목', '금', '토'];
const day = d => { const x = new Date(d + 'T00:00:00'); return `${x.getMonth() + 1}월 ${x.getDate()}일 ${WD[x.getDay()]}요일`; };
/** 발표 시각을 한국 시각으로. 미국 동부 시각은 그날의 서머타임 여부를 따져 바꾼다. */
function kst([d, t, z]) {
  if (z === 'KST') return {d, t};
  const guess = new Date(`${d}T${t}:00-05:00`);
  const ny = new Intl.DateTimeFormat('en-GB', {timeZone: 'America/New_York', hour: '2-digit', minute: '2-digit', hour12: false}).format(guess);
  const utc = ny === t ? guess : new Date(guess.getTime() - 3600e3);
  const k = new Date(utc.getTime() + 9 * 3600e3).toISOString();
  return {d: k.slice(0, 10), t: k.slice(11, 16)};
}
function Spark({s, w = 120, h = 28}) {
  if (!s || s.length < 2) return null;
  const lo = Math.min(...s), hi = Math.max(...s), r = hi - lo || 1;
  const pts = s.map((v, i) => `${(i / (s.length - 1) * (w - 4) + 2).toFixed(1)},${(h - 3 - (v - lo) / r * (h - 6)).toFixed(1)}`).join(' ');
  const [lx, ly] = pts.split(' ').pop().split(',');
  return <svg className="spark" width={w} height={h} viewBox={`0 0 ${w} ${h}`} aria-hidden="true"><polyline points={pts} /><circle cx={lx} cy={ly} r="2.5" /></svg>;
}

export function Indicators() {
  const [sel, setSel] = useState(new URLSearchParams(location.search).get('k') || 'nfp');
  const o = IND[sel], mk = K.filter(k => IND[k].g === 'mkt' && fresh(IND[k]));
  const Tbl = ({g, title}) => (
    <section><h2>{title}</h2>
      <div className="tblwrap"><table className="tbl pick">
        <thead><tr><th>지표</th><th className="num">최근</th><th className="num">이전</th><th>기준</th><th>흐름</th><th>다음 발표 (한국 시각)</th></tr></thead>
        <tbody>{K.filter(k => IND[k].g === g).map(k => { const x = IND[k], n = x.next && kst(x.next), up = n && n.d >= TODAY; return (
          <tr key={k} className={k === sel ? 'cur' : ''}>
            <th scope="row"><button type="button" className="rowb" aria-pressed={k === sel} onClick={() => setSel(k)}>{x.name}</button><small className="sub">{x.sub}</small></th>
            <td className="num fig">{fmt(val(x), x)}</td><td className="num">{fmt(prev(x), x)}</td><td>{x.ref || md(x.asof)}</td>
            <td><Spark s={x.series} /></td><td>{up ? `${day(n.d)} ${n.t}` : <span className="mut">일정 확인 전</span>}</td></tr>); })}</tbody>
      </table></div></section>);
  return (
    <main className="page ind">
      <header className="mhd"><h1>지표</h1><p className="lead">금리, 물가, 고용처럼 시장 전체를 움직이는 숫자예요. {GOT}에 받았어요.</p></header>
      <div className="wide">
        <section className="band" aria-labelledby="mk">
          <h2 id="mk">지금 시장</h2>
          <ul className="gauges">{mk.map(k => { const x = IND[k]; return (
            <li key={k} className={k === sel ? 'now' : ''}><button type="button" aria-pressed={k === sel} onClick={() => setSel(k)}>
              <span>{x.name}</span><b>{fmt(x.now, x)}</b>
              <small>전날보다 {x.chg > 0 ? '+' : ''}{neg(x.dec ? x.chg.toFixed(x.dec) : x.chg)}</small><Spark s={x.series} w={132} h={30} /></button></li>); })}</ul>
        </section>
        <div className="split indsplit">
          <div className="stack"><Tbl g="us" title="미국 발표 지표" /><Tbl g="kr" title="한국 발표 지표" /></div>
          <aside aria-live="polite">
            <h2>{o.name}</h2>
            <p className="mut">{o.full}{o.sub ? `, ${o.sub}` : ''}</p>
            <p className="bigv">{fmt(val(o), o)}<small>{o.ref || md(o.asof)}</small></p>
            <Spark s={o.series} w={340} h={72} />
            {o.s0 && <p className="note axis"><span>{o.s0}</span><span>{o.s1}</span></p>}
            <dl className="dl side">
              {o.one && <div><dt>무엇인가</dt><dd>{o.one}</dd></div>}
              {o.read && <div><dt>읽는 법</dt><dd>{o.read}</dd></div>}
              {o.more && <div><dt>더 알기</dt><dd>{o.more}</dd></div>}
              {o.org && <div><dt>발표</dt><dd>{o.org}, {o.freq}</dd></div>}
              <div><dt>출처</dt><dd>{o.srcSeries}</dd></div>
            </dl>
            {o.view && <>
              <h3>지난 발표 정리 <small>{md(o.view.rel)} 발표</small></h3>
              <p className="lead2">{o.view.lead}</p>
              <dl className="dl side">{o.view.points.map(([a, b]) => <div key={a}><dt>{a}</dt><dd>{b}</dd></div>)}</dl>
              <ul className="srcs">{o.view.items.map(([t, s, u], i) => <li key={i}><a className="lk" href={u} rel="noreferrer">{s}</a></li>)}</ul>
            </>}
          </aside>
        </div>
        <ul className="notes"><li>지난 발표 정리는 {md(M.viewsAt.slice(0, 10))}에 썼어요. 일반적인 경향을 설명한 것이고 예측이 아니에요.</li></ul>
      </div>
    </main>);
}

const TYPE = {earn: '실적', event: '행사', launch: '발사', ind: '지표'};
const INDEV = K.filter(k => IND[k].next).map(k => { const n = kst(IND[k].next), x = IND[k]; return {d: n.d, type: 'ind', title: `${x.name} 발표`, short: x.name, when: `${n.t} · ${x.org}`, what: x.one, k}; });
const EVENTS = [...M.events, ...INDEV];
const short = e => { const t = e.short || e.title.replace(/ 실적 발표$/, '').replace(/ 발표 행사$/, ''); return t.length > 9 ? t.slice(0, 8) + '…' : t; };
function Ev({e}) {
  return (
    <li>
      <span className={'chip t-' + e.type}>{TYPE[e.type]}</span>
      <div>
        <b>{e.k ? <a className="lk" href={'?s=ind&k=' + e.k}>{e.title}</a> : e.title}</b>
        <p className="mut">{e.when}{e.q ? ` · ${e.q}` : ''}</p>
        {(e.sum || e.what) && <p className="para">{e.sum || e.what}</p>}
        {e.watch && !e.done && <p className="watch"><span>볼 것</span>{e.watch.join(' / ')}</p>}
        {e.src && <p className="srcl">{e.src.slice(0, 2).map((x, k) => <a key={k} className="lk" href={x[1]} rel="noreferrer">{e.src.length > 1 ? `출처 ${k + 1}` : '출처'}</a>)}</p>}
      </div>
    </li>);
}
function Month({type}) {
  const [ym, setYm] = useState(TODAY.slice(0, 7));
  const [pick, setPick] = useState(TODAY);
  const [y, m] = ym.split('-').map(Number);
  const first = new Date(y, m - 1, 1), n = new Date(y, m, 0).getDate();
  const cells = [...Array(first.getDay()).fill(null), ...Array.from({length: n}, (_, i) => `${ym}-${String(i + 1).padStart(2, '0')}`)];
  while (cells.length % 7) cells.push(null);
  const of = d => EVENTS.filter(e => e.d === d && (!type || e.type === type));
  const move = k => { const x = new Date(y, m - 1 + k, 1); setYm(`${x.getFullYear()}-${String(x.getMonth() + 1).padStart(2, '0')}`); };
  const sel = of(pick);
  return (
    <div className="mwrap">
      <div className="mcal">
        <div className="mnav"><button type="button" className="btn sm" onClick={() => move(-1)}>이전 달</button><h2 aria-live="polite">{y}년 {m}월</h2><button type="button" className="btn sm" onClick={() => move(1)}>다음 달</button>
          <button type="button" className="btn sm" onClick={() => { setYm(TODAY.slice(0, 7)); setPick(TODAY); }}>오늘</button></div>
        <div className="mgrid" role="grid" aria-label={`${y}년 ${m}월`}>
          {WD.map(w => <div key={w} className="mwd" role="columnheader">{w}</div>)}
          {cells.map((d, i) => { if (!d) return <div key={i} className="mday off" />; const ev = of(d); return (
            <button type="button" key={d} className={'mday' + (d === TODAY ? ' today' : '') + (d === pick ? ' on' : '') + (d < TODAY ? ' past' : '')} aria-pressed={d === pick} aria-label={`${day(d)}, 일정 ${ev.length}건`} onClick={() => setPick(d)}>
              <span className="mnum">{+d.slice(8)}</span>
              {ev.slice(0, 3).map((e, k) => <span key={k} className={'mev t-' + e.type}>{short(e)}</span>)}
              {ev.length > 3 && <span className="mmore">외 {ev.length - 3}건</span>}
            </button>); })}
        </div>
        <p className="key mkey"><span><b className="k-earn" />실적</span><span><b className="k-event" />행사</span><span><b className="k-ind" />지표</span><span><b className="k-launch" />발사</span></p>
      </div>
      <aside aria-live="polite">
        <h2>{day(pick)}</h2>
        {sel.length ? <ul className="cev">{sel.map((e, i) => <Ev key={i} e={e} />)}</ul> : <p className="mut">이날은 일정이 없어요.</p>}
      </aside>
    </div>);
}
export function Calendar() {
  const [type, setType] = useState('');
  const [past, setPast] = useState(false);
  const [view, setView] = useState(new URLSearchParams(location.search).get('v') === 'month' ? 'month' : 'list');
  const all = EVENTS.filter(e => past ? e.d < TODAY : e.d >= TODAY).filter(e => !type || e.type === type).sort((a, b) => past ? b.d.localeCompare(a.d) : a.d.localeCompare(b.d));
  const days = [...new Set(all.map(e => e.d))];
  const count = t => EVENTS.filter(e => (view === 'month' || (past ? e.d < TODAY : e.d >= TODAY)) && (!t || e.type === t)).length;
  return (
    <main className="page cal">
      <header className="mhd calhd"><div><h1>발표 캘린더</h1><p className="lead">실적 발표, 회사 행사, 경제 지표 발표를 모았어요. 시각은 모두 한국 시각이에요.</p></div>
        <div className="seg" role="group" aria-label="보기 방식"><button type="button" aria-pressed={view === 'list'} onClick={() => setView('list')}>목록</button><button type="button" aria-pressed={view === 'month'} onClick={() => setView('month')}>달력</button></div></header>
      <div className="tabs" role="tablist" aria-label="종류 고르기">
        {[['', '전체'], ['earn', '실적'], ['event', '행사'], ['ind', '지표'], ['launch', '발사']].filter(([k]) => !k || k === type || count(k)).map(([k, n]) => <button key={k} role="tab" aria-selected={k === type} onClick={() => setType(k)}>{n}<span>{count(k)}</span></button>)}
      </div>
      <div className="wide">
        {view === 'month' ? <Month type={type} /> : <>
          <div className="filters"><label className="check"><input type="checkbox" checked={past} onChange={e => setPast(e.target.checked)} />지난 일정 보기</label><span className="count" role="status">{all.length}건, {GOT}에 모은 일정</span></div>
          {days.map(d => (
            <section className="cday" key={d}>
              <h2>{day(d)}</h2>
              <ul className="cev">{all.filter(e => e.d === d).map((e, i) => <Ev key={i} e={e} />)}</ul>
            </section>))}
          {!all.length && <div className="empty"><p>이 조건에 맞는 일정이 없어요.</p><button type="button" className="btn sm" onClick={() => setType('')}>전체 보기</button></div>}
        </>}
      </div>
    </main>);
}
