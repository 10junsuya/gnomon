import {coHref} from './find';
import {useState} from 'react';
import data from './aimap.json';
import {AiGrid} from './AiDeals';
import MapView from './MapView';
import MAPS from './mapindex.json';
import LIST from './coindex.json';

const Q = new URLSearchParams(location.search);
const FORM = {dc: 'stack', cloud: 'stack', semi: 'pipe', ev: 'pipe', bio: 'pipe', robot: 'pipe', power: 'lanes', quantum: 'lanes', space: 'orbit'};
const PIPE = {robot: ['brain', 'body', 'use']};
const HOW = {
  stack: '위층이 아래층의 것을 사서 쓰는 산업이라 층으로 쌓았어요. 위가 쓰는 쪽, 아래가 대는 쪽이에요.',
  pipe: '만드는 순서가 정해진 산업이라 왼쪽에서 오른쪽으로 이었어요.',
  lanes: '갈래가 여러 개인 산업이라 갈래마다 한 줄씩, 칸으로 나눴어요.',
  orbit: '높이가 곧 사업 영역인 산업이라 위로 갈수록 지구에서 먼 순서로 놓았어요.',
};
const KINDS = ['공급', '투자', '클라우드', '협력', '전력', '건설'];

const OLD = {cloud: 'software', ev: 'car'}, BACK = {software: 'cloud', car: 'ev'}, NM = new Map(LIST.map(c => [c[0], c[1]]));
/* 첫 화면: 산업 열여덟 장. 회사 이름으로도 찾는다 */
function MapHome() {
  const [q, setQ] = useState(''), s = q.trim().toLowerCase();
  const hit = s ? Object.entries(MAPS.maps).flatMap(([k, m]) => m.co.filter(c => (NM.get(c[0]) || '').toLowerCase().includes(s) || c[0].toLowerCase() === s || (s.length > 1 && (c[1] + ' ' + c[2]).toLowerCase().includes(s))).map(c => [k, m.n, ...c])).sort((a, b) => !(NM.get(a[2]) || '').toLowerCase().includes(s) - !(NM.get(b[2]) || '').toLowerCase().includes(s) || (NM.get(a[2]) || '').localeCompare(NM.get(b[2]) || '', 'ko')).slice(0, 14) : [];
  return (
    <main className="page mhome">
      <header className="mhd">
        <h1>산업 지도</h1>
        <p className="lead">산업이 어떻게 돌아가고, 회사마다 어느 자리에서 무엇을 하는지 봐요.</p>
        <label className="find">회사가 어느 산업에 있는지 찾기<input className="field big" type="text" value={q} placeholder="삼성전기, 트랜스다임, 변압기" autoComplete="off" onChange={e => setQ(e.target.value)} /></label>
        {s && (hit.length ? <ul className="mhit">{hit.map(([k, n, t, a, d]) => <li key={k + t}><a href={`?s=map&i=${k}&t=${encodeURIComponent(t)}`}><b>{NM.get(t)}</b><span>{n}{a && `, ${a}`}</span><i>{d}</i></a></li>)}</ul> : <p className="empty">'{q}'에 맞는 회사가 산업 지도에 없어요.</p>)}
      </header>
      {MAPS.groups.map(([g, L]) => (
        <section className="mgrp" key={g} aria-label={g}>
          <h2>{g}</h2>
          <ul>{L.map(([k, n]) => { const m = MAPS.maps[k]; return (
            <li key={k}><a href={`?s=map&i=${k}`}><h3>{n}</h3><p>{m.h}</p><span>회사 {m.co.length}곳</span></a></li>); })}
            {g === '기술' && <li><a href="?s=map&i=quantum"><h3>양자컴퓨터</h3><p>큐비트를 만드는 방식이 회사마다 달라요</p><span>회사 {Object.keys(data.quantum.co).length}곳</span></a></li>}
          </ul>
        </section>))}
    </main>
  );
}

export default function MapPage() {
  const i = Q.get('i') || '', k = OLD[i] || i, m = MAPS.maps[k];
  if (!i) return <MapHome />;
  if (m && Q.get('v') !== 'deal') { const o = data[BACK[k] || k]; return <MapView k={k} name={m.n} deals={o ? o.e.length : 0} />; }
  return <DealMap first={data[BACK[k] || k] ? BACK[k] || k : 'ai'} />;
}

function DealMap({first}) {
  const [ind, setInd] = useState(first);
  const [sel, setSel] = useState(Q.get('c') || '');
  const M = data[ind];
  const meta = data.industries.find(x => x[0] === ind);
  const rel = sel ? M.e.filter(r => r.a === sel || r.b === sel) : [];
  const near = new Set(rel.map(r => (r.a === sel ? r.b : r.a)));
  const kinds = [...new Set(M.e.map(r => r.k))].sort((a, b) => KINDS.indexOf(a) - KINDS.indexOf(b));
  const recent = [...M.e].sort((a, b) => (b.d || '').localeCompare(a.d || '')).slice(0, 6);
  const form = FORM[ind] || 'stack';
  const lineKeys = PIPE[ind] || M.rows.map(r => r.k).reverse();
  const line = lineKeys.map(k => M.rows.find(r => r.k === k));
  const under = M.rows.filter(r => !lineKeys.includes(r.k));
  const Cos = ({names}) => <ul className="cos">{names.map(n => {
    const c = M.co[n] || {};
    const cls = [c.kr ? 'kr' : '', sel && n !== sel && !near.has(n) ? 'dim' : '', near.has(n) ? 'near' : ''].join(' ');
    return <li key={n}><button className={cls} aria-pressed={n === sel} onClick={() => setSel(n === sel ? '' : n)}>{n}</button></li>;
  })}</ul>;
  const Groups = ({gs, col}) => <div className={col ? 'lgroups col' : 'lgroups'}>{gs.map((g, j) => <div key={j}>{g.g && <h4>{g.g}</h4>}<Cos names={g.co} /></div>)}</div>;
  const pick = k => { setInd(k); setSel(''); };
  const Rel = ({r}) => (
    <li>
      <span className="chip">{r.k}</span>
      <b>{r.a} → {r.b}</b>
      <p>{r.t.replace(/[{}]/g, "")}</p>
      <small>{[r.d, r.ev].filter(Boolean).join(', ')}{r.src && <>, <a href={r.src[1]} rel="noreferrer">{r.src[0]}</a></>}</small>
    </li>);
  return (
    <main className="page map">
      <header className="mhd">
        <p className="mback"><a href="?s=map">산업 지도 모두 보기</a></p>
        <h1>출처가 있는 거래</h1>
        <p className="lead">회사 사이에서 확인한 거래를 출처와 함께 모았어요.</p>
      </header>
      <div className="tabs" role="tablist" aria-label="산업 고르기">
        {data.industries.map(([k, n]) => <button key={k} role="tab" aria-selected={k === ind} onClick={() => pick(k)}>{n}<span>{Object.keys(data[k].co).length}</span></button>)}
      </div>
      {ind === 'ai' ? <div className="wide"><AiGrid sel={sel} setSel={setSel} /></div> : <div className="mcols">
        <section className="band layers" aria-labelledby="mt">
          <div className="lhd">
            <h2 id="mt">{meta[1]}: {meta[2]}</h2>
            <p>층 {M.rows.length}개, 회사 {Object.keys(M.co).length}곳, 확인된 관계 {M.e.length}건. {M.chk} 확인</p>
          </div>
          {M.intro && <p className="intro">{M.intro}</p>}
          <p className="how">{HOW[form]}</p>
          {form === 'stack' && M.rows.map((r, i) => (
            <div key={r.k}>
              <div className="layer">
                <div className="lname"><h3>{r.n}</h3><p>{r.d}</p></div>
                <Groups gs={r.g} />
              </div>
              {i < M.rows.length - 1 && (r.up || r.down) && (
                <p className="flow">{r.up && <span>올라오는 것: <b>{r.up}</b></span>}{r.down && <span>내려가는 것: <b>{r.down}</b></span>}</p>)}
            </div>))}
          {form === 'pipe' && <>
            <div className="pipe" style={{gridTemplateColumns: `repeat(${line.length}, minmax(0, 1fr))`}}>
              {line.map((r, i) => (
                <div className="stop" key={r.k}><i aria-hidden="true" />
                  <h3>{r.n}</h3><p>{r.d}</p>
                  {i > 0 && (r.up || r.down) && <p className="gets">{r.up && <span>앞에서 받는 것: <b>{r.up}</b></span>}{r.down && <span>앞으로 치르는 것: <b>{r.down}</b></span>}</p>}
                  <Groups gs={r.g} col />
                </div>))}
            </div>
            {under.map(r => <div className="layer under" key={r.k}><div className="lname"><h3>{r.n}</h3><p>{r.d}</p></div><Groups gs={r.g} /></div>)}
          </>}
          {form === 'lanes' && <>
            <div className="lanes" style={{gridTemplateColumns: `168px repeat(${M.stages.length}, minmax(0, 1fr))`}}>
              <div className="lh" />{M.stages.map(([k, n], i) => <div className="lh" key={k}>{n}{!M.noArrow && i < M.stages.length - 1 && <span aria-hidden="true"> →</span>}</div>)}
              {M.rows.filter(r => !r.band).map(r => [
                <div className="lname lc" key={r.k}><h3>{r.n}</h3><p>{r.d}</p></div>,
                ...M.stages.map(([k]) => <div className="lc" key={r.k + k}><Cos names={r.g.filter(g => g.s === k).flatMap(g => g.co)} /></div>)])}
            </div>
            {M.rows.filter(r => r.band).map(r => <div className="layer under" key={r.k}><div className="lname"><h3>{r.n}</h3><p>{r.d}</p></div><Groups gs={r.g} /></div>)}
          </>}
          {form === 'orbit' && <div className="orbit">
            {M.rows.map((r, i) => (
              <div className={'alt-row' + (i === M.rows.length - 1 ? ' ground' : '')} key={r.k}>
                <div className="alt"><i aria-hidden="true" /><b>{r.alt}</b></div>
                <div className="lname"><h3>{r.n}</h3><p>{r.d}</p></div>
                <Groups gs={r.g} />
              </div>))}
          </div>}
          <p className="key"><span><b />한국 회사</span><span>회사를 누르면 거래하는 상대만 남고, 오른쪽에 근거가 나와요</span></p>
        </section>
        <aside className="rail mrail" aria-live="polite">
          {sel ? <>
            <h2>{sel}</h2>
            <p className="mut">{(M.co[sel] || {}).t}</p>
            {(M.co[sel] || {}).tk && <a className="btn sm" href={coHref([].concat(M.co[sel].tk)[0])}>회사 페이지 열기</a>}
            <h3>이 산업 안의 관계 {rel.length}건</h3>
            {rel.length ? <ul className="rels">{rel.map((r, i) => <Rel key={i} r={r} />)}</ul>
              : <p className="empty">이 산업 지도에서 확인된 관계가 아직 없어요.</p>}
          </> : <>
            <h2>관계 {M.e.length}건</h2>
            <dl className="kinds">{kinds.map(k => <div key={k}><dt>{k}</dt><dd className="fig">{M.e.filter(r => r.k === k).length}</dd></div>)}</dl>
            <h3>가장 최근 관계</h3>
            <ul className="rels">{recent.map((r, i) => <Rel key={i} r={r} />)}</ul>
          </>}
          <p className="note">공정 흐름, 국가, 이익 풀처럼 다른 기준으로 보려면 <a href="?s=pro">Pro workspace</a>의 지형도를 여세요.</p>
        </aside>
      </div>}
    </main>
  );
}
