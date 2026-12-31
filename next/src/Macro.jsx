// 발표 캘린더 (지표 화면은 Ind.jsx). 지표 날짜는 기관 일정표(data/official.json 의 cal), 실적과 행사는 손으로 확인해 적은 것(macro.json 의 events, data/events_next.json)
import {useState} from 'react';
import M from './macro.json';
import NEXT from '../../data/events_next.json';
import {coHref, tickOf} from './find';
import {DATES, NOW, WHAT} from './when';

const TODAY = NOW;
const WD = ['일', '월', '화', '수', '목', '금', '토'];
const day = d => { const x = new Date(d + 'T00:00:00'); return `${x.getMonth() + 1}월 ${x.getDate()}일 ${WD[x.getDay()]}요일`; };
const TYPE = {earn: '실적', event: '행사', launch: '발사', ind: '지표'};
const INDEV = DATES.filter(x => x.d >= '2026-11-13').map(x => ({d: x.d, type: 'ind', title: `${WHAT[x.k][0]}${x.ref ? `, ${x.ref}` : ''}`, short: WHAT[x.k][0], when: `${x.t} · ${x.src}`, what: WHAT[x.k][1], k: x.k, src: [[x.src, x.url]]}));
const EVENTS = [...M.events, ...NEXT, ...INDEV];
const short = e => { const t = e.short || e.title.replace(/ 실적 발표$/, '').replace(/ 발표 행사$/, ''); return t.length > 9 ? t.slice(0, 8) + '…' : t; };
/* 같은 날은 시각 순서로. 시각이 없으면 맨 뒤 */
const at = e => { const w = e.when || '', m = /^(\d{1,2}):(\d{2})/.exec(w); return m ? +m[1] * 60 + +m[2] : /^새벽/.test(w) ? 300 : /^(아침|오전)/.test(w) ? 540 : /^(낮|점심)/.test(w) ? 720 : /^오후/.test(w) ? 960 : /^(저녁|밤)/.test(w) ? 1260 : 9999; };
function Ev({e}) {
  return (
    <li>
      <span className={'chip t-' + e.type}>{TYPE[e.type]}</span>
      <div>
        <b>{e.k ? <a className="lk" href={'?s=ind&k=' + e.k}>{e.title}</a> : tickOf(e.t) ? <a className="lk" href={coHref(tickOf(e.t))}>{e.title}</a> : e.title}</b>
        <p className="mut">{e.when}{e.q ? ` · ${e.q}` : ''}</p>
        {(e.sum || e.what) && <p className="para">{e.sum || e.what}</p>}
        {e.watch && !e.done && <p className="watch"><span>볼 것</span>{e.watch.join(' / ')}</p>}
        {e.src && <p className="srcl">{e.src.slice(0, 2).map((x, k) => <a key={k} className="lk" href={x[1]} rel="noreferrer">{x[0] || `출처 ${k + 1}`}</a>)}</p>}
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
  const all = EVENTS.filter(e => past ? e.d < TODAY : e.d >= TODAY).filter(e => !type || e.type === type).sort((a, b) => past ? b.d.localeCompare(a.d) : a.d.localeCompare(b.d) || at(a) - at(b));
  const days = [...new Set(all.map(e => e.d))];
  const months = [...new Set(days.map(d => d.slice(0, 7)))];
  const count = t => EVENTS.filter(e => (view === 'month' || (past ? e.d < TODAY : e.d >= TODAY)) && (!t || e.type === t)).length;
  return (
    <main className="page cal">
      <header className="mhd calhd"><div><h1>발표 캘린더</h1><p className="lead">실적 발표, 회사 행사, 경제 지표 발표를 모았어요. 시각은 모두 한국 시각이에요.</p></div>
        <div className="seg" role="group" aria-label="보기 방식"><button type="button" aria-pressed={view === 'list'} onClick={() => setView('list')}>목록</button><button type="button" aria-pressed={view === 'month'} onClick={() => setView('month')}>달력</button></div></header>
      <div className="tabs" role="tablist" aria-label="종류 고르기">
        {[['', '전체'], ['earn', '실적'], ['event', '행사'], ['ind', '지표'], ['launch', '발사']].filter(([k]) => k !== 'launch' || k === type || count(k)).map(([k, n]) => <button key={k} role="tab" aria-selected={k === type} onClick={() => setType(k)}>{n}<span>{count(k)}</span></button>)}
      </div>
      <div className="wide">
        {view === 'month' ? <Month type={type} /> : <>
          <div className="filters"><label className="check"><input type="checkbox" checked={past} onChange={e => setPast(e.target.checked)} />지난 일정 보기</label><span className="count" role="status">{all.length}건, 오늘 {TODAY}</span></div>
          {months.length > 1 && <nav className="cmon" aria-label="달로 가기">{months.map(m => <a key={m} href={'#m' + m}>{+m.slice(5)}월 <span>{all.filter(e => e.d.startsWith(m)).length}</span></a>)}</nav>}
          {days.map((d, i) => (
            <section className="cday" key={d} id={!i || days[i - 1].slice(0, 7) !== d.slice(0, 7) ? 'm' + d.slice(0, 7) : undefined}>
              <h2>{day(d)}</h2>
              <ul className="cev">{all.filter(e => e.d === d).map((e, i) => <Ev key={i} e={e} />)}</ul>
            </section>))}
          {!all.length && <div className="empty"><p>이 조건에 맞는 일정이 없어요.</p><button type="button" className="btn sm" onClick={() => setType('')}>전체 보기</button></div>}
        </>}
      </div>
    </main>);
}
