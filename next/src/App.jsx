import {useState, lazy, Suspense} from 'react';
const Company = lazy(() => import('./Company'));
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
const ProCo = lazy(() => import('./ProCo'));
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
import {pro} from './pro';
import {aiMap} from './map';
import Find, {CoA} from './find';
import MapPage from './MapPage';

const S = new URLSearchParams(location.search).get('s') || 'home';

function Top({on}) {
  const nav = ['산업 지도', '회사', '프로젝트', '관심 회사', '발표 캘린더', '지표', '국제 정세'];
  return (
    <header className="top">
      <a className="wordmark" href="?" aria-label="노몬 처음 화면">GNOMON</a>
      <nav aria-label="주 메뉴">{nav.map(n => <a key={n} href={n === '산업 지도' ? '?s=map' : n === '프로젝트' ? '?s=proj' : n === '회사' ? '?s=home' : n === '관심 회사' ? '?s=watch' : n === '발표 캘린더' ? '?s=cal' : n === '지표' ? '?s=ind' : '#'} aria-current={n === on ? 'page' : undefined}>{n}</a>)}</nav>
      <Find placeholder="회사 이름이나 기호" />
      <a className="btn sm" href="?s=pro">Pro workspace</a>
    </header>
  );
}

const Cos = ({cos}) => <ul className="cos">{cos.map(([n, kr]) => <li key={n}><CoA n={n} className={kr ? 'kr' : ''} /></li>)}</ul>;

function Home() {
  const top = [...home.groups].sort((a, b) => b[1].length - a[1].length).slice(0, 10);
  return (
    <main className="page home">
      <header className="hhd">
        <div>
          <h1>회사와 산업을 한눈에</h1>
          <p className="lead">회사 {home.total}곳을 산업 {home.n}개로 묶었어요. 누구에게서 사고 누구에게 파는지까지 이어 보여 줘요.</p>
        </div>
        <Find big label="회사 찾기" placeholder="엔비디아, 005930, 반도체 장비" />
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
            <ul className="feed">{pro.changes.map(([d, c, t], i) => <li key={i}><time dateTime={d}>{d}</time><b><CoA n={c} /></b><span>{t}</span></li>)}</ul>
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
  if (S === 'pro' && PP === 'co') return <div className="app"><Suspense fallback={null}><ProCo /></Suspense></div>;
  return (
    <div className="app">
      <Top on={S === 'map' ? '산업 지도' : S === 'co' || S === 'vs' ? '회사' : S === 'proj' ? '프로젝트' : S === 'watch' ? '관심 회사' : S === 'cal' ? '발표 캘린더' : S === 'ind' ? '지표' : ''} />
      {S === 'home' ? <Home /> : S === 'map' ? <MapPage /> : S === 'ind' ? <Suspense fallback={null}><Indicators /></Suspense> : S === 'cal' ? <Suspense fallback={null}><Calendar /></Suspense> : S === 'watch' ? <Suspense fallback={null}><Watch /></Suspense> : S === 'proj' ? <Suspense fallback={null}><Projects /></Suspense> : S === 'vs' ? <Suspense fallback={null}><Versus /></Suspense> : S === 'parts' ? <Suspense fallback={null}><Parts /></Suspense> : S === 'co' ? <Suspense fallback={null}><Company /></Suspense> : PP === 'grid' ? <Suspense fallback={null}><ProGrid /></Suspense> : PP === 'vu' ? <Suspense fallback={null}><ProVu /></Suspense> : PP === 'board' ? <Suspense fallback={null}><ProBoard /></Suspense> : PP === 'me' ? <Suspense fallback={null}><ProMe /></Suspense> : PP === 'folder' ? <Suspense fallback={null}><ProFolder /></Suspense> : PP === 'rel' ? <Suspense fallback={null}><ProRel /></Suspense> : PP === 'news' ? <Suspense fallback={null}><ProNews /></Suspense> : PP === 'src' ? <Suspense fallback={null}><ProSrc /></Suspense> : PP === 'map' ? <Suspense fallback={null}><ProMap /></Suspense> : PP === 'call' ? <Suspense fallback={null}><ProCallPage /></Suspense> : PP === 'cal' ? <Suspense fallback={null}><ProCalPage /></Suspense> : PP === 'find' ? <Suspense fallback={null}><ProFind /></Suspense> : PP === 'out' ? <Suspense fallback={null}><ProOut /></Suspense> : <Pro />}
    </div>
  );
}
