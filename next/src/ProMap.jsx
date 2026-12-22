// Pro의 산업 지형도: 같은 AI 산업을 여섯 가지 기준으로 본다. 자료는 지금 노몬 Pro의 지형도 그대로
import {CoA} from './find';
import {useState, useId, useEffect} from 'react';
import D from './promap.json';
import {ProShell} from './ProMore';

const stage = n => D.map.find(x => x.name === n);
const uniq = st => { const m = new Map(); for (const u of st.subs) for (const c of u.cos) if (!m.has(c[0])) m.set(c[0], c); return [...m.values()]; };
const N = new Set(D.map.flatMap(st => uniq(st).map(c => c[0]))).size;
const FLOW = ['소재 · 장비', '메모리', '파운드리 · 패키징', 'AI 칩', '데이터센터 · 클라우드', 'AI 모델 · 서비스'];
const Cos = ({cos, note}) => <ul className="cos">{cos.map(c => <li key={c[0]}><CoA n={c[0]} className={c[1] ? 'kr' : ''}>{c[0]}{note && note(c) && <small>{note(c)}</small>}</CoA></li>)}</ul>;
const Subs = ({st}) => <div className="lgroups col">{st.subs.map(u => <div key={u.name}><h4>{u.name}</h4>{u.cos.length ? <Cos cos={u.cos} /> : <p className="mut">확인 전</p>}</div>)}</div>;

function Flow() {
  const main = ['메모리', '파운드리 · 패키징', 'AI 칩', '데이터센터 · 클라우드', 'AI 모델 · 서비스'];
  return <>
    <p className="how">칩이 만들어져 서비스가 되기까지를 왼쪽에서 오른쪽으로 이었어요. 아래 두 줄은 흐름을 받쳐 주는 산업이에요.</p>
    <div className="pipe" style={{gridTemplateColumns: `repeat(${main.length}, minmax(0, 1fr))`}}>{main.map(n => { const st = stage(n); return <div className="stop" key={n}><i aria-hidden="true" /><h3>{n}</h3><p>회사 {uniq(st).length}곳</p><Subs st={st} /></div>; })}</div>
    {D.support.map(n => { const st = stage(n); return <div className="layer under" key={n}><div className="lname"><h3>{n}</h3><p>받쳐 주는 곳: {D.feeds[n].join(', ')}</p></div><div className="lgroups">{st.subs.map(u => <div key={u.name}><h4>{u.name}</h4>{u.cos.length ? <Cos cos={u.cos} /> : <p className="mut">확인 전</p>}</div>)}</div></div>; })}
  </>;
}
function Layers() {
  const order = ['AI 모델 · 서비스', '데이터센터 · 클라우드', '데이터센터 설비', 'AI 칩', '파운드리 · 패키징', '메모리', '소재 · 장비'];
  return <>
    <p className="how">맨 위가 사용자에게 가장 가까운 층이고, 아래 층이 위 층을 받쳐요. 점선으로 구분한 층은 직접 흐름에 있지 않고 받쳐 주는 산업이에요.</p>
    {order.map(n => { const st = stage(n); return <div className={'layer' + (D.support.includes(n) ? ' under' : '')} key={n}><div className="lname"><h3>{n}</h3><p>회사 {uniq(st).length}곳</p></div><div className="lgroups">{st.subs.map(u => <div key={u.name}><h4>{u.name}</h4>{u.cos.length ? <Cos cos={u.cos} /> : <p className="mut">확인 전</p>}</div>)}</div></div>; })}
  </>;
}
function Hub() {
  const [cur, setCur] = useState('AI 칩');
  const st = stage(cur), from = D.map.filter(x => (D.feeds[x.name] || []).includes(cur)), to = (D.feeds[cur] || []).map(stage).filter(Boolean);
  const Box = ({x}) => <div className="hbox"><h4>{x.name}</h4><Cos cos={uniq(x)} /><button type="button" className="linkd" onClick={() => setCur(x.name)}>이 단계를 가운데로</button></div>;
  return <>
    <div className="pickrow" role="group" aria-label="가운데 둘 단계">{D.map.map(x => <button key={x.name} type="button" className="pill" aria-pressed={x.name === cur} onClick={() => setCur(x.name)}>{x.name}</button>)}</div>
    <div className="hub3">
      <div><p className="hlab">이 단계에 대 주는 곳</p>{from.length ? from.map(x => <Box key={x.name} x={x} />) : <p className="mut">지형도에서 가장 앞 단계예요.</p>}</div>
      <div className="hme"><h3>{cur}</h3><Subs st={st} /></div>
      <div><p className="hlab">이 단계가 대 주는 곳</p>{to.length ? to.map(x => <Box key={x.name} x={x} />) : <p className="mut">지형도에서 가장 끝 단계예요.</p>}</div>
    </div>
  </>;
}
function CoHub() {
  const quick = Object.keys(D.cos);
  const [all, setAll] = useState(D.cos), [t, setT] = useState('NVDA'), [q, setQ] = useState(''), [i, setI] = useState(0), id = useId();
  useEffect(() => { let on = true; import('./chain.json').then(m => { if (on) setAll(m.default); }); return () => { on = false; }; }, []);
  const c = all[t] || D.cos.NVDA;
  const hits = q ? Object.entries(all).filter(([k, v]) => v.n.includes(q) || k.toLowerCase().includes(q.toLowerCase())).slice(0, 7) : [];
  const take = k => { setT(k); setQ(''); };
  const Li = ({r}) => <li><b>{r[0]}</b><span>{r[1]}</span></li>;
  return <>
    <div className="pickrow" role="group" aria-label="가운데 둘 회사">{quick.map(k => <button key={k} type="button" className="pill" aria-pressed={k === t} onClick={() => setT(k)}>{D.cos[k].n}</button>)}
      <div className="combo dark">
        <input className="field" role="combobox" aria-label="다른 회사 찾기" aria-expanded={hits.length > 0} aria-controls={id} aria-activedescendant={hits.length ? id + i : undefined} value={q} placeholder="다른 회사 찾기" autoComplete="off"
          onChange={e => { setQ(e.target.value); setI(0); }}
          onKeyDown={e => { if (e.key === 'ArrowDown') { e.preventDefault(); setI(x => Math.min(x + 1, hits.length - 1)); } if (e.key === 'ArrowUp') { e.preventDefault(); setI(x => Math.max(x - 1, 0)); } if (e.key === 'Enter' && hits[i]) take(hits[i][0]); if (e.key === 'Escape') setQ(''); }} />
        {hits.length > 0 && <ul className="opts" role="listbox" id={id}>{hits.map(([k, v], n) => <li key={k} id={id + n} role="option" aria-selected={n === i} onMouseEnter={() => setI(n)} onMouseDown={e => { e.preventDefault(); take(k); }}><b>{v.n}</b><span>{k}</span></li>)}</ul>}
      </div></div>
    <div className="hub3">
      <div><p className="hlab">{c.lab[0]} {c.up.length}</p>{c.up.length ? <ul className="hlist">{c.up.map(r => <Li key={r[0]} r={r} />)}</ul> : <p className="mut">정리된 곳이 없어요.</p>}</div>
      <div className="hme"><h3>{c.n}</h3><p className="hrole">{c.role}</p><p>{c.one}</p><p className="hrole">지형도에서 맡은 단계: {c.inMap.length ? c.inMap.join(', ') : '이 지형도에는 없는 회사'}</p><a className="linkd" href={'?s=pro&p=rel&t=' + t}>모든 관계 보기</a></div>
      <div><p className="hlab">{c.lab[1]} {c.down.length}</p>{c.down.length ? <ul className="hlist">{c.down.map(r => <Li key={r[0]} r={r} />)}</ul> : <p className="mut">정리된 곳이 없어요.</p>}</div>
    </div>
    <p className="how">노몬에 정리된 대표 상대만 나와요. 거래 상대가 정리된 회사 {Object.keys(all).length}곳을 찾을 수 있어요.</p>
  </>;
}
function Nation() {
  const by = {};
  for (const st of D.map) for (const c of uniq(st)) { const k = c[1] ? '한국' : (D.nation[c[0]] || '확인 전'); by[k] = by[k] || new Map(); const e = by[k].get(c[0]) || {c, st: []}; e.st.push(st.name); by[k].set(c[0], e); }
  const ks = Object.keys(by).sort((a, b) => a === '한국' ? -1 : b === '한국' ? 1 : by[b].size - by[a].size);
  return <>
    <p className="how">본사가 있는 나라 기준으로 노몬이 정리했어요. 회사 이름 옆 작은 글씨는 지형도에서 맡은 단계예요.</p>
    {ks.map(k => <div className="layer" key={k}><div className="lname"><h3>{k}</h3><p>회사 {by[k].size}곳</p></div><Cos cos={[...by[k].values()].map(e => [...e.c, e.st.join(', ')])} note={c => c[2]} /></div>)}
  </>;
}
function Pool() {
  const max = Math.max(...D.pool.map(r => r.sum), 1);
  return <>
    <p className="how">단계마다 회사 영업이익을 더한 값이에요. 최근 4개 분기, 억 달러, 계산값이에요.</p>
    <div className="tblwrap"><table className="tbl">
      <thead><tr><th>단계</th><th><span className="sr">크기</span></th><th className="num">영업이익 합</th><th>넣은 회사</th><th>빠진 회사 (공시 숫자 없음)</th></tr></thead>
      <tbody>{D.pool.map(r => <tr key={r.name}><th scope="row">{r.name}</th><td className="poolbar" aria-hidden="true"><i style={{inlineSize: `${Math.max(0.5, r.sum / max * 100)}%`}} /></td><td className="num fig">{r.sumT}</td>
        <td className="wrap">{r.have.map(h => `${h[0]} ${h[2]}`).join(', ') || '없음'}</td><td className="wrap mut">{r.miss.join(', ') || '없음'}</td></tr>)}</tbody>
    </table></div>
    <p className="note">주의: 회사 전체 영업이익을 더한 값이에요. AI와 관계없는 사업의 이익도 들어 있어서(예: 마이크로소프트, 아마존 전체) AI 산업 안에서의 이익과는 달라요. 빠진 회사가 있는 단계는 실제보다 작게 나와요.</p>
  </>;
}
const VIEWS = {'공정 흐름': Flow, '중심 하나': Hub, '층': Layers, '회사 중심': CoHub, '국가': Nation, '이익 풀': Pool};
export default function ProMap() {
  const q = new URLSearchParams(location.search).get('b');
  const [b, setB] = useState(VIEWS[q] ? q : '공정 흐름'); const V = VIEWS[b];
  return (
    <ProShell on="map" title="AI 산업 지형도" lead={`묶음 ${D.map.length}개, 세부 ${D.map.reduce((a, x) => a + x.subs.length, 0)}개, 회사 ${N}곳. 같은 산업을 여섯 가지 기준으로 볼 수 있어요.`}
      acts={<><a className="btn" href="?s=pro&p=find">표로 보기</a><a className="btn" href="?s=pro&p=out">내려받기</a></>}>
      <div className="tabs basis" role="tablist" aria-label="보는 기준">{D.bases.map(x => <button key={x} role="tab" aria-selected={x === b} onClick={() => setB(x)}>{x}</button>)}</div>
      <section className="band layers pmap" aria-label={b + ' 기준'}>
        <V />
        <p className="key"><span><b />한국 회사</span><span>회사 이름을 누르면 회사 페이지가 열려요</span></p>
      </section>
      <ul className="notes"><li>일반 화면의 산업 지도는 산업 10개를 하나씩 보는 화면이고, 이 지형도는 AI 산업 하나를 여러 기준으로 깊게 보는 화면이에요.</li></ul>
    </ProShell>);
}
