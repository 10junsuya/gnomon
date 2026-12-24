// AI 산업: 메인의 거래 표(회사 하나)와 산업 지도의 격자(모두). 선이나 도형 없이 거래 내용이 주인공이다
import {useState} from 'react';
import {CoA, tickOf, coHref} from './find';
import {short, cell} from './deals';
import data from './aimap.json';

const M = data.ai;
const LAYER = {fund: '자금', model: 'AI 모델', cloud: '클라우드', server: '서버와 네트워크', design: 'AI 칩 설계', fab: '칩 생산과 메모리', equip: '메모리 장비', dc: '데이터센터 건설', power: '전력'};
const krOf = n => ((M.co[n] || {}).kr ? 'kr' : '');
const UP = ['equip', 'fab', 'design', 'server', 'cloud', 'model', 'dc', 'power', 'fund'].map(k => M.rows.find(r => r.k === k)); // 만드는 쪽에서 쓰는 쪽으로
const cosOf = r => r.g.flatMap(g => g.co);
const byDate = (a, b) => num(b.d) - num(a.d);
const num = d => { const [y, m] = String(d || '0').split('.'); return +y * 100 + +(m || 0); };
const SELL = ['공급', '클라우드', '전력'];
const day = s => { const [y, m, d] = s.split('-'); return `${+y}년 ${+m}월 ${+d}일`; };
const CHK = M.e.map(r => r.chk).sort();
const Checked = () => <>거래는 {day(CHK[0])}부터 {day(CHK[CHK.length - 1])} 사이에 확인했어요.</>;

function groupsOf(n) {
  const pick = f => M.e.filter(f).sort(byDate);
  return [
    ['사 오는 곳', pick(r => r.b === n && SELL.includes(r.k))],
    ['파는 곳', pick(r => r.a === n && SELL.includes(r.k))],
    ['데이터센터를 지어 주는 곳', pick(r => r.b === n && r.k === '건설')],
    ['데이터센터를 짓는 거래', pick(r => r.a === n && r.k === '건설')],
    ['투자한 곳', pick(r => r.a === n && r.k === '투자')],
    ['투자받은 곳', pick(r => r.b === n && r.k === '투자')],
    ['같이 하는 곳', pick(r => (r.a === n || r.b === n) && r.k === '협력')],
  ].filter(g => g[1].length);
}
const Src = ({r}) => <a className="ev" href={r.src[1]} rel="noreferrer" title={r.src[0]}>{r.ev}</a>;

function Co({n, onPick}) {
  const c = M.co[n] || {}, t = tickOf(n) || [].concat(c.tk || []).find(tickOf), gs = groupsOf(n);
  return (
    <section className="aico" aria-live="polite" aria-label={n + ' 거래'}>
      <header><h3>{n}</h3><p>{c.t}</p>{t && <a href={coHref(t)}>회사 페이지</a>}</header>
      {!gs.length && <p className="none">확인한 거래가 아직 없어요.</p>}
      {gs.length > 0 && <table>
        <thead className="sr"><tr><th>회사</th><th>내용</th><th>규모</th><th>시기</th><th>근거</th></tr></thead>
        {gs.map(([g, rs]) => <tbody key={g}>
          <tr className="g"><th colSpan={5} scope="rowgroup">{g} {rs.length}</th></tr>
          {rs.map((r, i) => { const o = r.a === n ? r.b : r.a, [w, q] = short(r); return (
            <tr key={i}><th scope="row"><button type="button" className={krOf(o)} onClick={() => onPick(o)}>{o}</button></th><td className="w">{w}</td><td className="n">{q}</td><td className="when">{r.d}</td><td className="src"><Src r={r} /></td></tr>); })}
        </tbody>)}
      </table>}
    </section>);
}

function Stack({sel, onPick}) {
  const near = new Set(M.e.filter(r => r.a === sel || r.b === sel).flatMap(r => [r.a, r.b]));
  return (
        <table className="aist">
          <thead><tr><th>층</th><th>회사</th></tr></thead>
          <tbody>{M.rows.map(r => <tr key={r.k}><th scope="row">{LAYER[r.k] || r.n}</th><td>{cosOf(r).map(n =>
            <button key={n} type="button" aria-pressed={n === sel} className={[krOf(n), near.has(n) ? 'near' : ''].join(' ')} onClick={() => onPick(n)}>{n}</button>)}</td></tr>)}</tbody>
        </table>);
}

export function AiHome() {
  const [sel, setSel] = useState('엔비디아');
  return (
    <section className="band ai" aria-labelledby="ai">
      <div className="bhd in"><div><h2 id="ai">AI 산업</h2><p>회사 {Object.keys(M.co).length}곳, 확인한 거래 {M.e.length}건</p></div><a href="?s=map&i=ai">산업 지도에서 자세히 보기</a></div>
      <div className="aicols">
        <Stack sel={sel} onPick={setSel} />
        <Co n={sel} onPick={setSel} />
      </div>
      <p className="aikey"><span><b />한국 회사</span><span>밝은 이름이 {sel}의 거래 상대예요. <Checked /></span></p>
    </section>);
}

const VIEWS = [['사고파는 거래', r => SELL.includes(r.k) || r.k === '건설', '파는 회사', '줄이 파는 회사, 칸이 사는 회사예요.'], ['투자', r => r.k === '투자', '투자한 회사', '줄이 투자한 회사, 칸이 투자받은 회사예요.'], ['협력', r => r.k === '협력', '회사', '줄과 칸의 두 회사가 같이 하는 일이에요.']];
export function AiGrid({sel, setSel}) {
  const [v, setV] = useState(0), [pair, setPair] = useState('');
  const E = M.e.filter(VIEWS[v][1]), cnt = {};
  E.forEach(r => { cnt[r.b] = (cnt[r.b] || 0) + 1; });
  const all = UP.flatMap(cosOf), min = v === 2 ? 1 : 2;
  const cols = all.filter(n => cnt[n] >= min), rest = E.some(r => cnt[r.b] < min);
  const lays = UP.map(r => [r, cosOf(r).filter(n => E.some(e => e.a === n))]).filter(x => x[1].length);
  const shown = pair ? E.filter(r => r.a + '|' + r.b === pair) : sel ? [] : [...M.e].sort(byDate).slice(0, 6);
  const quiet = all.filter(n => !M.e.some(r => r.a === n || r.b === n));
  const co = n => { setPair(''); setSel(n === sel ? '' : n); };
  const Name = ({n}) => <button type="button" className={krOf(n)} aria-pressed={n === sel} onClick={() => co(n)}>{n}</button>;
  const Cell = ({r, name}) => <button type="button" aria-pressed={pair === r.a + '|' + r.b} onClick={() => { setSel(''); setPair(pair === r.a + '|' + r.b ? '' : r.a + '|' + r.b); }}>{name && <span className={krOf(r.b)}>{r.b} </span>}{cell(r)}</button>;
  return (
    <section className="band ai aimap" aria-labelledby="mt">
      <div className="bhd in"><div><h2 id="mt">AI 산업</h2><p>회사 {Object.keys(M.co).length}곳, 확인한 거래 {M.e.length}건</p></div>
        <div className="aiv" role="group" aria-label="거래 종류">{VIEWS.map((x, i) => <button key={x[0]} type="button" aria-pressed={i === v} onClick={() => { setV(i); setPair(''); }}>{x[0]} {M.e.filter(x[1]).length}</button>)}</div></div>
      <p className="hint">{VIEWS[v][3]} 칸이나 이름을 누르면 아래에 내용과 출처가 나와요.</p>
      <Stack sel={sel} onPick={co} />
      <table className="aimx">
        <thead><tr><th>층</th><th>{VIEWS[v][2]}</th>{cols.map(n => <th key={n} scope="col"><Name n={n} /></th>)}{rest && <th scope="col">그 밖</th>}</tr></thead>
        {lays.map(([r, ns]) => <tbody key={r.k}>{ns.map((n, i) => (
          <tr key={n}>{i === 0 && <th className="lay" rowSpan={ns.length} scope="rowgroup">{LAYER[r.k] || r.n}</th>}<th scope="row"><Name n={n} /></th>
            {cols.map(c => <td key={c} className={c === n ? 'self' : ''}>{E.filter(e => e.a === n && e.b === c).map((e, j) => <Cell key={j} r={e} />)}</td>)}
            {rest && <td>{E.filter(e => e.a === n && cnt[e.b] < min).map((e, j) => <Cell key={j} r={e} name />)}</td>}</tr>))}</tbody>)}
      </table>
      <p className="aikey"><span><b />한국 회사</span>{quiet.length > 0 && <span>아직 확인한 거래가 없는 회사: {quiet.join(', ')}</span>}<span><Checked /></span></p>
      {sel ? <Co n={sel} onPick={co} /> : <section className="aico" aria-live="polite"><header><h3>{pair ? '고른 거래' : '가장 최근 거래'}</h3>{pair && <button type="button" className="x" onClick={() => setPair('')}>닫기</button>}</header>
        <table><tbody>{shown.map((r, i) => <tr key={i}><th scope="row" className="two"><CoA n={r.a} className={krOf(r.a)} /> → <CoA n={r.b} className={krOf(r.b)} /></th><td className="k">{r.k}</td><td className="w">{r.t.replace(/[{}]/g, '')}</td><td className="when">{r.d}</td><td className="src"><Src r={r} /></td></tr>)}</tbody></table></section>}
    </section>);
}
