// 부품 비교판: Hallmark 방식으로 쓴 것 / Astryx / 21st에서 옮긴 것
import {useState, lazy, Suspense, useId} from 'react';
import {NumBody, Panel} from './Overview';
import home from './home.json';
import {pro} from './pro';
const A = lazy(() => import('./PartsAstryx'));
const items = home.groups.flatMap(g => g[1]);
const tabs = ['개요', '제품', '실적', '거래 상대', '비교'];
const data = {tabs, rows: pro.rows, cols: pro.cols, items, today: pro.date};
const n = v => parseFloat(String(v).replace(/[,%+]/g, ''));

function HTabs() { const [t, setT] = useState(tabs[0]); return <div className="tabs" role="tablist" style={{padding: 0}}>{tabs.map(x => <button key={x} role="tab" aria-selected={x === t} onClick={() => setT(x)}>{x}</button>)}</div>; }
function Arrow({on, dir}) { return <svg aria-hidden="true" width="8" height="12" viewBox="0 0 8 12"><path d="M4 0 8 5H0Z" opacity={on && dir > 0 ? 1 : 0.3} /><path d="M4 12 0 7h8Z" opacity={on && dir < 0 ? 1 : 0.3} /></svg>; }
function HTable({pick}) {
  const [s, setS] = useState({i: 2, dir: -1});
  const [sel, setSel] = useState(() => new Set());
  const rows = [...pro.rows].sort((a, b) => { const x = n(a[s.i]), y = n(b[s.i]); return isNaN(x) ? 1 : isNaN(y) ? -1 : (x - y) * s.dir; });
  const flip = i => setS(c => ({i, dir: c.i === i ? -c.dir : -1}));
  const tog = k => setSel(c => { const z = new Set(c); z.has(k) ? z.delete(k) : z.add(k); return z; });
  const chosen = rows.filter(r => sel.has(r[0]) && !isNaN(n(r[3])));
  return (
    <div className="band"><div className="tblwrap"><table className="tbl">
      <thead><tr>{pick && <th><span className="sr">고르기</span></th>}{pro.cols.slice(0, 4).map((c, i) => i > 1
        ? <th key={c} className="num" aria-sort={s.i === i ? (s.dir < 0 ? 'descending' : 'ascending') : 'none'}><button type="button" className="sortb" onClick={() => flip(i)}>{c}<Arrow on={s.i === i} dir={s.dir} /></button></th>
        : <th key={c}>{c}</th>)}</tr></thead>
      <tbody>{rows.map(r => <tr key={r[0]} className={r[7] ? 'me' : ''}>
        {pick && <td><input type="checkbox" aria-label={r[0] + ' 고르기'} checked={sel.has(r[0])} onChange={() => tog(r[0])} /></td>}
        <th scope="row">{r[0]}{r[7] && <span className="chip">내 회사</span>}</th><td>{r[1]}</td><td className="num fig">{r[2]}</td><td className="num fig">{r[3]}</td></tr>)}</tbody>
      {pick && <tfoot><tr><td colSpan={4}>{sel.size ? `고른 회사 ${sel.size}곳` : '회사를 고르면 아래에 계산이 나와요'}</td>
        <td className="num fig">{chosen.length ? '평균 ' + (chosen.reduce((a, r) => a + n(r[3]), 0) / chosen.length).toFixed(1) + '%' : ''}</td></tr></tfoot>}
    </table></div></div>);
}
function HSearch() {
  const [q, setQ] = useState(''); const [i, setI] = useState(0); const id = useId();
  const hits = q ? items.filter(([a, c]) => a.includes(q) || c.toLowerCase().includes(q.toLowerCase())).slice(0, 6) : [];
  return (
    <div className="combo">
      <label className="find">회사 찾기
        <input className="field big" role="combobox" aria-expanded={hits.length > 0} aria-controls={id} aria-activedescendant={hits.length ? id + i : undefined} value={q} placeholder="회사 이름이나 기호" autoComplete="off"
          onChange={e => { setQ(e.target.value); setI(0); }}
          onKeyDown={e => { if (e.key === 'ArrowDown') { e.preventDefault(); setI(x => Math.min(x + 1, hits.length - 1)); } if (e.key === 'ArrowUp') { e.preventDefault(); setI(x => Math.max(x - 1, 0)); } if (e.key === 'Escape') setQ(''); }} /></label>
      {hits.length > 0 && <ul className="opts" role="listbox" id={id}>{hits.map(([a, c], k) => <li key={a + c} id={id + k} role="option" aria-selected={k === i} onMouseEnter={() => setI(k)}><b>{a}</b><span>{c}</span></li>)}</ul>}
    </div>);
}
function HMenu() { return <details className="menu"><summary className="btn">내려받기</summary><ul>{['표를 CSV로', '표를 엑셀로', '출처 목록'].map(x => <li key={x}><button type="button">{x}</button></li>)}</ul></details>; }

/* 숫자 옆 칸: 마이크론 공시 숫자 그대로 */
const PC = {n: '마이크론', q: {cik: 723125}}, PF = {k: 'opm', t: '본업 이익률', now: '82.9%', was: '45.0%', q: '2026Q4', d: '매출 100에서 만드는 값과 연구, 판매 비용까지 빼고 남은 몫이에요.', calc: '영업이익 ÷ 매출', unit: '%', ser: [['2025Q4', 45], ['2026Q1', 67.6], ['2026Q2', 80.4], ['2026Q3', 80.7], ['2026Q4', 82.9]], peers: [{n: '샌디스크', t: 'SNDK', now: '79.6%', was: '7.6%', q: '2026Q3', why: '낸드와 SSD'}]};
data.panel = <NumBody c={PC} f={PF} />;
function HPanel() { const [f, set] = useState(null); return <><button type="button" className="btn" onClick={() => set(PF)}>숫자 옆 칸 열기</button><Panel c={PC} f={f} close={() => set(null)} /></>; }

const PARTS = [
  ['panel', '숫자 옆 칸', <HPanel />, <p className="mut">코드를 받지 않고 짜임만 참고했어요. 바뀐 폭의 색 표시는 우리 색 규칙과 겹쳐서 뺐어요</p>],
  ['button', '버튼', <div className="acts"><button className="btn">폴더 설정</button><button className="btn pri">자료 담기</button><button className="btn sm">달력 열기</button></div>],
  ['tabs', '탭', <HTabs />],
  ['table', '표 (정렬)', <HTable />, <HTable pick />],
  ['search', '검색 자동완성', <HSearch />],
  ['tooltip', '말풍선', <span className="tip" tabIndex={0}>영업이익률<span role="tooltip">최근 4분기 영업이익을 매출로 나눈 값</span></span>],
  ['menu', '펼침 메뉴', <HMenu />],
  ['date', '날짜 고르기', <label className="find">자료 날짜<input className="field" type="date" defaultValue={pro.date} max={pro.date} /></label>],
  ['alert', '알림 띠', <p className="alert" role="status"><b>실적 숫자를 2026-12-05에 받았어요</b><span>그 뒤에 나온 공시는 아직 반영되지 않았어요.</span></p>],
];

export default function Parts() {
  const only = new URLSearchParams(location.search).get('p');
  const mix = new URLSearchParams(location.search).get('v') === 'mix';
  const AST = ['tooltip', 'menu', 'date', 'alert'];
  const NOTE = {panel: 'Hallmark 방식 (기본 dialog)', button: 'Astryx 모양을 우리 CSS로 맞춤', tabs: 'Hallmark 방식', table: 'Hallmark 방식 + 21st의 고르기·계산', search: '상자는 Astryx 모양, 자동완성 목록은 Hallmark 방식', tooltip: 'Astryx', menu: 'Astryx', date: 'Astryx', alert: 'Astryx, 색은 파란 계열'};
  if (mix) return (
    <main className="page parts">
      <header className="mhd"><h1>확정한 부품</h1><p className="lead">고르신 대로 섞은 결과예요.</p></header>
      <div className="cmpg mixg">{PARTS.map(([k, name, h, t]) => [
        <h2 key={k + 'n'}>{name}<small>{NOTE[k]}</small></h2>,
        <div className="pc" key={k}>{AST.includes(k) ? <Suspense fallback={null}><A part={k} data={data} /></Suspense> : (t || h)}</div>])}</div>
    </main>);
  return (
    <main className="page parts">
      <header className="mhd"><h1>부품 비교판</h1><p className="lead">같은 부품을 세 가지 방식으로 만들어 나란히 놓았어요.</p></header>
      <div className="cmpg">
        <div className="ph" /><div className="ph">Hallmark 방식으로 쓴 것</div><div className="ph">Astryx (우리 테마)</div><div className="ph">21st에서 옮긴 것</div>
        {PARTS.filter(p => !only || p[0] === only).map(([k, name, h, t]) => [
          <h2 key={k + 'n'}>{name}</h2>,
          <div className="pc" key={k + 'h'}>{h}</div>,
          <div className="pc" key={k + 'a'}><Suspense fallback={null}><A part={k} data={data} /></Suspense></div>,
          <div className="pc" key={k + 't'}>{t || <p className="mut">오늘 받을 수 있는 수를 다 써서 내일 채워요</p>}</div>])}
      </div>
    </main>);
}
