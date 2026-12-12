import {useState, lazy, Suspense} from 'react';
const Versus = lazy(() => import('./Versus'));
const Projects = lazy(() => import('./Projects'));
const Watch = lazy(() => import('./Watch'));
const Indicators = lazy(() => import('./Macro').then(m => ({default: m.Indicators})));
const Calendar = lazy(() => import('./Macro').then(m => ({default: m.Calendar})));
const ProGrid = lazy(() => import('./ProMore').then(m => ({default: m.ProGrid})));
const ProVu = lazy(() => import('./ProMore').then(m => ({default: m.ProVu})));
const ProFind = lazy(() => import('./ProFind').then(m => ({default: m.ProFind})));
const ProOut = lazy(() => import('./ProFind').then(m => ({default: m.ProOut})));
const ProCallPage = lazy(() => import('./ProCall').then(m => ({default: m.ProCallPage})));
const ProCalPage = lazy(() => import('./ProCall').then(m => ({default: m.ProCalPage})));
const ProMap = lazy(() => import('./ProMap'));
const ProBoard = lazy(() => import('./ProSmall').then(m => ({default: m.ProBoard})));
const ProMe = lazy(() => import('./ProSmall').then(m => ({default: m.ProMe})));
const ProFolder = lazy(() => import('./ProSmall').then(m => ({default: m.ProFolder})));
const ProRel = lazy(() => import('./ProSmall').then(m => ({default: m.ProRel})));
const ProNews = lazy(() => import('./ProSmall').then(m => ({default: m.ProNews})));
const ProSrc = lazy(() => import('./ProSmall').then(m => ({default: m.ProSrc})));
const PP = new URLSearchParams(location.search).get('p');
const Parts = lazy(() => import('./Parts'));
const ProSave = lazy(() => import('./ProSave'));
import home from './home.json';
import {co} from './co';
import {pro} from './pro';
import {aiMap} from './map';
import Hairline from './Hairline';
import MapPage from './MapPage';
import {useWatch} from './watch';

const S = new URLSearchParams(location.search).get('s') || 'home';

function Top({on}) {
  const nav = ['산업 지도', '회사', '프로젝트', '관심 회사', '발표 캘린더', '지표', '국제 정세'];
  return (
    <header className="top">
      <a className="wordmark" href="?" aria-label="노몬 처음 화면">GNOMON</a>
      <nav aria-label="주 메뉴">{nav.map(n => <a key={n} href={n === '산업 지도' ? '?s=map' : n === '프로젝트' ? '?s=proj' : n === '회사' ? '?s=home' : n === '관심 회사' ? '?s=watch' : n === '발표 캘린더' ? '?s=cal' : n === '지표' ? '?s=ind' : '#'} aria-current={n === on ? 'page' : undefined}>{n}</a>)}</nav>
      <input className="field" type="search" name="q" aria-label="회사 검색" placeholder="회사 이름이나 기호" autoComplete="off" />
      <a className="btn sm" href="?s=pro">Pro workspace</a>
    </header>
  );
}

const Cos = ({cos}) => <ul className="cos">{cos.map(([n, kr]) => <li key={n}><a className={kr ? 'kr' : ''} href="?s=co">{n}</a></li>)}</ul>;

function Home() {
  const top = [...home.groups].sort((a, b) => b[1].length - a[1].length).slice(0, 10);
  return (
    <main className="page home">
      <header className="hhd">
        <div>
          <h1>회사와 산업을 한눈에</h1>
          <p className="lead">회사 {home.total}곳을 산업 {home.n}개로 묶었어요. 누구에게서 사고 누구에게 파는지까지 이어 보여 줘요.</p>
        </div>
        <label className="find">회사 찾기<input className="field big" type="search" name="find" placeholder="엔비디아, 005930, 반도체 장비" autoComplete="off" /></label>
      </header>
      <div className="wide">
        <section className="band" aria-labelledby="ai">
          <div className="bhd in"><h2 id="ai">AI 산업: 칩이 서비스가 되기까지</h2><a href="?s=map&i=ai">산업 지도에서 자세히 보기</a></div>
          <div className="line">{aiMap.line.map((st, i) => {
            const sup = aiMap.support.find(s => s.under === i);
            return (
              <div className="stop" key={st.name}><i aria-hidden="true" />
                <h3>{st.name}</h3><p>{st.note}</p>
                {st.groups.map((g, j) => <div key={j}>{g.name && <h4>{g.name}</h4>}<Cos cos={g.cos} /></div>)}
                {sup && <div className="under"><h4>받쳐 주는 산업: {sup.name}</h4><Cos cos={sup.cos} /></div>}
              </div>);
          })}</div>
          <p className="key"><span><b />한국 회사</span><span>회사 이름을 누르면 회사 페이지가 열려요</span></p>
        </section>
        <div className="bhd"><h2>모든 산업</h2><span>회사가 많은 순서로 {top.length}개, 전체 {home.n}개</span></div>
        <div className="tblwrap"><table className="tbl">
          <thead><tr><th>산업</th><th className="num">회사</th><th>들어 있는 회사</th></tr></thead>
          <tbody>{top.map(([n, items]) => (
            <tr key={n}><th scope="row"><a href="#">{n}</a></th><td className="num fig">{items.length}</td>
              <td className="mut wrap">{items.slice(0, 6).map(i => i[0]).join(', ')}{items.length > 6 ? ` 외 ${items.length - 6}곳` : ''}</td></tr>))}</tbody>
        </table></div>
      </div>
    </main>
  );
}

function Company() {
  const [tab, setTab] = useState('개요');
  const [watch, toggleWatch] = useWatch();
  const stops = [['파운드리와 메모리', '칩을 만들고 메모리를 대요'], ['AI 칩', '엔비디아, AMD, 브로드컴'], ['데이터센터와 클라우드', 'AI 칩을 모아 빌려줘요'], ['AI 서비스', '']];
  return (
    <main className="page co">
      <header className="chd">
        <div>
          <a className="crumb" href="?">알레프 / {co.cat}</a>
          <h1>{co.name}</h1>
          <p className="chips"><span className="chip">{co.sym}</span><span className="chip">{co.tag}</span></p>
          <p className="lead">{co.one}</p>
          <div className="acts"><button type="button" className="btn pri" aria-pressed={watch.includes(co.sym)} onClick={() => toggleWatch(co.sym)}>{watch.includes(co.sym) ? '관심 회사에서 빼기' : '관심 회사에 추가'}</button><button type="button" className="btn">작업 폴더에 담기</button></div>
        </div>
        <figure className="fig-hero"><Hairline name="rack" label="서버를 층층이 쌓은 AI 서버 랙 그림" /><figcaption>AI 서버 랙. 서버에 마우스를 올리면 빠져나와요</figcaption></figure>
      </header>
      <div className="tabs" role="tablist" aria-label="회사 정보">{co.tabs.map(([t, n]) => (
        <button type="button" key={t} role="tab" aria-selected={tab === t} onClick={() => setTab(t)}>{t}{n && <span>{n}</span>}</button>))}</div>
      <div className="cols">
        <div className="mainc">
          <section>
            <h2>서 있는 자리</h2>
            <ol className="route">{stops.map(([n, d], i) => <li key={n} className={i === 1 ? 'here' : ''}><i aria-hidden="true" /><b>{n}</b><span>{d}</span></li>)}</ol>
          </section>
          <section className="band">
            <h2>데이터센터 GPU 세대</h2>
            <ol className="gens">{co.gens.map(([n, y], i) => (
              <li key={n} className={i < co.now ? 'done' : i === co.now ? 'now' : 'plan'}><b>{n}</b><span>{y.replace(' · ', ', ')}</span></li>))}</ol>
          </section>
          <section>
            <h2>하는 일</h2>
            <dl className="dl">{co.does.map(([k, v]) => <div key={k}><dt>{k}</dt><dd>{v}</dd></div>)}</dl>
            <p className="note">{co.money}</p>
          </section>
        </div>
        <aside className="rail">
          <h2>이 회사에 들어오는 것</h2>
          <ul className="plates">{co.suppliers.map(([n, d, kr]) => <li key={n} className={kr ? 'kr' : ''}><b>{n}</b><span>{d.replace(' · ', '과 ')}</span></li>)}</ul>
          <p className="note">{co.chain}</p>
          <h2>비교하기</h2>
          <ul className="plates open">{co.peers.map(([n, d]) => <li key={n}><b>{n}</b><span>{d}</span></li>)}</ul>
        </aside>
      </div>
    </main>
  );
}

const numOf = v => { const n = parseFloat(String(v).replace(/[,%+]/g, '')); return isNaN(n) ? null : n; };
function Pro() {
  const [sort, setSort] = useState({i: 2, dir: -1});
  const [save, setSave] = useState(new URLSearchParams(location.search).get('d') === '1');
  const rows = [...pro.rows].sort((a, b) => {
    const x = numOf(a[sort.i]), y = numOf(b[sort.i]);
    if (x === null || y === null) return x === y ? 0 : x === null ? 1 : -1;
    return (x - y) * sort.dir;
  });
  const flip = i => setSort(s => ({i, dir: s.i === i ? -s.dir : -1}));
  return (
    <main className="page pro">
      {save && <Suspense fallback={null}><ProSave onClose={() => setSave(false)} companies={pro.rows.map(r => r[0])} today={pro.date} /></Suspense>}
      <div className="tabs sub" role="tablist" aria-label="Pro 메뉴">{[['today', '오늘'], ['grid', '비교'], ['call', '실적 발표 준비'], ['vu', '밸류업 진단'], ['cal', '달력'], ['find', '회사'], ['map', '산업'], ['out', '내려받기']].map(([k, n]) => <a key={k} role="tab" aria-selected={k === 'today'} href={'?s=pro' + (k === 'today' ? '' : '&p=' + k)}>{n}</a>)}</div>
      <header className="chd">
        <div><h1>오늘</h1><p className="lead">{pro.folder}, {pro.date}. 내 회사 {pro.me}</p></div>
        <div className="acts"><a className="btn" href="?s=pro&p=folder">폴더 설정</a><button type="button" className="btn pri" onClick={() => setSave(true)}>자료 담기</button></div>
      </header>
      <div className="wide">
        <section className="band" aria-labelledby="cmp">
          <h2 id="cmp">경쟁사 비교</h2>
          <div className="tblwrap"><table className="tbl">
            <thead><tr>{pro.cols.map((c, i) => i > 1 && i < 6
              ? <th key={c} className="num" aria-sort={sort.i === i ? (sort.dir < 0 ? 'descending' : 'ascending') : 'none'}><button type="button" className="sortb" onClick={() => flip(i)}>{c}<svg aria-hidden="true" width="8" height="12" viewBox="0 0 8 12"><path d="M4 0 8 5H0Z" opacity={sort.i === i && sort.dir > 0 ? 1 : 0.3} /><path d="M4 12 0 7h8Z" opacity={sort.i === i && sort.dir < 0 ? 1 : 0.3} /></svg></button></th>
              : <th key={c} className={i === 1 ? 'num' : ''}>{c}</th>)}</tr></thead>
            <tbody>{rows.map(r => (
              <tr key={r[0]} className={r[7] ? 'me' : ''}><th scope="row">{r[0]}{r[7] && <span className="chip">내 회사</span>}</th>
                {r.slice(1, 6).map((v, i) => <td key={i} className={'num' + (i > 0 ? ' fig' : '')}>{v}</td>)}<td className="mut">{r[6]}</td></tr>))}</tbody>
          </table></div>
          <p className="note">{pro.notes.join('. ')}</p>
        </section>
        <div className="split">
          <section>
            <h2>그사이 바뀐 것</h2>
            <ul className="feed">{pro.changes.map(([d, c, t], i) => <li key={i}><time dateTime={d}>{d}</time><b>{c}</b><span>{t}</span></li>)}</ul>
          </section>
          <aside>
            <h2>이번 주기</h2>
            <div className="empty"><p>{pro.cycle}</p><a className="btn sm" href="?s=pro&p=cal">달력 열기</a></div>
            <h2 style={{marginTop: 'var(--space-lg)'}}>자료함</h2>
            <div className="empty"><p>담은 자료가 없다. 자료 찾기에서 담는다.</p><a className="btn sm" href="?s=pro&p=board">자료함 열기</a></div>
          </aside>
        </div>
      </div>
    </main>
  );
}

export default function App() {
  return (
    <div className="app">
      <Top on={S === 'map' ? '산업 지도' : S === 'co' || S === 'vs' ? '회사' : S === 'proj' ? '프로젝트' : S === 'watch' ? '관심 회사' : S === 'cal' ? '발표 캘린더' : S === 'ind' ? '지표' : ''} />
      {S === 'home' ? <Home /> : S === 'map' ? <MapPage /> : S === 'ind' ? <Suspense fallback={null}><Indicators /></Suspense> : S === 'cal' ? <Suspense fallback={null}><Calendar /></Suspense> : S === 'watch' ? <Suspense fallback={null}><Watch /></Suspense> : S === 'proj' ? <Suspense fallback={null}><Projects /></Suspense> : S === 'vs' ? <Suspense fallback={null}><Versus /></Suspense> : S === 'parts' ? <Suspense fallback={null}><Parts /></Suspense> : S === 'co' ? <Company /> : PP === 'grid' ? <Suspense fallback={null}><ProGrid /></Suspense> : PP === 'vu' ? <Suspense fallback={null}><ProVu /></Suspense> : PP === 'board' ? <Suspense fallback={null}><ProBoard /></Suspense> : PP === 'me' ? <Suspense fallback={null}><ProMe /></Suspense> : PP === 'folder' ? <Suspense fallback={null}><ProFolder /></Suspense> : PP === 'rel' ? <Suspense fallback={null}><ProRel /></Suspense> : PP === 'news' ? <Suspense fallback={null}><ProNews /></Suspense> : PP === 'src' ? <Suspense fallback={null}><ProSrc /></Suspense> : PP === 'map' ? <Suspense fallback={null}><ProMap /></Suspense> : PP === 'call' ? <Suspense fallback={null}><ProCallPage /></Suspense> : PP === 'cal' ? <Suspense fallback={null}><ProCalPage /></Suspense> : PP === 'find' ? <Suspense fallback={null}><ProFind /></Suspense> : PP === 'out' ? <Suspense fallback={null}><ProOut /></Suspense> : <Pro />}
    </div>
  );
}
