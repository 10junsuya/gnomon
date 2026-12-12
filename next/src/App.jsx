import {useState} from 'react';
import home from './home.json';
import {co} from './co';
import {pro} from './pro';
import Hairline from './Hairline';

const q = new URLSearchParams(location.search);
const T = q.get('t') || 'wayfind';
const S = q.get('s') || 'home';

function Top({on}) {
  const nav = ['산업 지도', '회사', '프로젝트', '관심 회사', '발표 캘린더', '지표', '국제 정세'];
  return (
    <header className="top">
      <a className="wm" href="?">GNOMON</a>
      <nav aria-label="주 메뉴">{nav.map(n => <a key={n} href="#" aria-current={n === on ? 'page' : undefined}>{n}</a>)}</nav>
      <label className="srch"><span className="vh">검색</span><input placeholder="회사 이름이나 기호" /></label>
      <a className={'btn sm' + (on === 'Pro' ? ' pri' : '')} href="#">Pro workspace</a>
    </header>
  );
}

function Home() {
  const top = [...home.groups].sort((a, b) => b[1].length - a[1].length).slice(0, 12);
  return (
    <main className="page home">
      <section className="hero">
        <div>
          <h1>회사가 서 있는 자리를 본다</h1>
          <p className="lead">회사 {home.total}곳을 산업 {home.n}개로 묶었다. 누구에게서 사고 누구에게 파는지까지 잇는다.</p>
          <div className="acts"><a className="btn pri" href="#">산업 지도 열기</a><a className="btn" href="#">회사 찾기</a></div>
        </div>
        <label className="find"><span>회사 찾기</span><input placeholder="엔비디아, 005930, 반도체 장비" /><kbd>Ctrl K</kbd></label>
      </section>
      <section className="board" aria-labelledby="bh">
        <div className="bhd"><h2 id="bh">산업</h2><span>회사가 많은 순서, {top.length}개 / {home.n}개</span></div>
        <table className="tbl">
          <thead><tr><th>산업</th><th className="num">회사</th><th>들어 있는 회사</th></tr></thead>
          <tbody>{top.map(([n, items]) => (
            <tr key={n}><th scope="row"><a href="#">{n}</a></th><td className="num fig">{items.length}</td>
              <td className="mut">{items.slice(0, 5).map(i => i[0]).join(', ')}{items.length > 5 ? ` 외 ${items.length - 5}곳` : ''}</td></tr>))}</tbody>
        </table>
      </section>
    </main>
  );
}

function Gens() {
  return (
    <ol className="gens">{co.gens.map(([n, y], i) => (
      <li key={n} className={i < co.now ? 'done' : i === co.now ? 'now' : 'plan'}><i aria-hidden="true" /><b>{n}</b><span>{y}</span></li>))}</ol>
  );
}

function Company() {
  const [tab, setTab] = useState('개요');
  const stops = [['파운드리 · 메모리', '칩을 만들고 메모리를 대요'], ['AI 칩', '엔비디아, AMD, 브로드컴'], ['데이터센터 · 클라우드', 'AI 칩을 모아 빌려줘요'], ['AI 서비스', '']];
  return (
    <main className="page co">
      <header className="chd">
        <div>
          <a className="crumb" href="#">알레프 / {co.cat}</a>
          <h1>{co.name}</h1>
          <p className="chips"><span className="chip">{co.sym}</span><span className="chip">{co.tag}</span></p>
          <p className="lead">{co.one}</p>
          <div className="acts"><a className="btn pri" href="#">관심 회사에 추가</a><a className="btn" href="#">작업 폴더에 담기</a></div>
        </div>
        <figure className="fig-hero"><Hairline name="rack" label="서버를 층층이 쌓은 AI 서버 랙 그림" /><figcaption>AI 서버 랙. 서버에 마우스를 올리면 빠져나와요</figcaption></figure>
      </header>
      <div className="tabs" role="tablist">{co.tabs.map(([t, n]) => (
        <button key={t} role="tab" aria-selected={tab === t} onClick={() => setTab(t)}>{t}{n && <span>{n}</span>}</button>))}</div>
      <div className="cols">
        <div className="mainc">
          <section>
            <h2>서 있는 자리</h2>
            <ol className="route">{stops.map(([n, d], i) => <li key={n} className={i === 1 ? 'here' : ''}><i aria-hidden="true" /><b>{n}</b><span>{d}</span></li>)}</ol>
          </section>
          <section className="band">
            <h2>데이터센터 GPU 세대</h2>
            <Gens />
          </section>
          <section>
            <h2>하는 일</h2>
            <dl className="dl">{co.does.map(([k, v]) => <div key={k}><dt>{k}</dt><dd>{v}</dd></div>)}</dl>
            <p className="note">{co.money}</p>
          </section>
        </div>
        <aside className="rail">
          <h2>이 회사에 들어오는 것</h2>
          <ul className="plates">{co.suppliers.map(([n, d, kr]) => <li key={n} className={kr ? 'kr' : ''}><b>{n}</b><span>{d}</span></li>)}</ul>
          <p className="note">{co.chain}</p>
          <h2>비교하기</h2>
          <ul className="plates open">{co.peers.map(([n, d]) => <li key={n}><b>{n}</b><span>{d}</span></li>)}</ul>
        </aside>
      </div>
    </main>
  );
}

function Pro() {
  return (
    <main className="page pro">
      <div className="tabs sub" role="tablist">{pro.nav.map(n => <button key={n} role="tab" aria-selected={n === '오늘'}>{n}</button>)}</div>
      <header className="chd">
        <div><h1>오늘</h1><p className="lead">{pro.folder}, {pro.date}. 내 회사 {pro.me}</p></div>
        <div className="acts"><a className="btn" href="#">폴더 설정</a><a className="btn pri" href="#">자료 담기</a></div>
      </header>
      <div className="cols">
        <div className="mainc">
          <section className="band">
            <h2>경쟁사 비교</h2>
            <table className="tbl">
              <thead><tr>{pro.cols.map((c, i) => <th key={c} className={i > 0 && i < 6 ? 'num' : ''}>{c}</th>)}</tr></thead>
              <tbody>{pro.rows.map(r => (
                <tr key={r[0]} className={r[7] ? 'me' : ''}><th scope="row">{r[0]}{r[7] && <span className="chip">내 회사</span>}</th>
                  {r.slice(1, 6).map((v, i) => <td key={i} className={'num' + (i > 0 ? ' fig' : '')}>{v}</td>)}<td className="mut">{r[6]}</td></tr>))}</tbody>
            </table>
          </section>
          <section>
            <h2>그사이 바뀐 것</h2>
            <ul className="feed">{pro.changes.map(([d, c, t], i) => <li key={i}><time>{d}</time><b>{c}</b><span>{t}</span></li>)}</ul>
          </section>
        </div>
        <aside className="rail">
          <h2>이번 주기</h2>
          <div className="empty"><p>{pro.cycle}</p><a className="btn sm" href="#">달력 열기</a></div>
          <h2>자료함</h2>
          <div className="empty"><p>담은 자료 0개</p><a className="btn sm" href="#">자료 찾기</a></div>
          <ul className="notes">{pro.notes.map(n => <li key={n}>{n}</li>)}</ul>
        </aside>
      </div>
    </main>
  );
}

export default function App() {
  return (
    <div className={T === 'mix' ? 'app t-cobalt t-mix' : `app t-${T}`}>
      <Top on={S === 'home' ? '산업 지도' : S === 'co' ? '회사' : 'Pro'} />
      {S === 'home' ? <Home /> : S === 'co' ? <Company /> : <Pro />}
    </div>
  );
}
