// 프로젝트: 목록(산업·나라·종류로 거르기)과 한 프로젝트의 상세. 자료는 지금 노몬 앱의 프로젝트 82건 그대로
import {CoA} from './find';
import {useEffect, useState} from 'react';
import P from './proj.json';
import Hairline from './Hairline';
const FIG = {sgus: ['campus', '건물 여덟 동이 두 줄로 선 데이터센터 단지 그림', '데이터센터 단지. 건물에 마우스를 올리면 솟아올라요']};

const Q = new URLSearchParams(location.search);
const INDS = [...new Map(P.map(p => [p.ind, p.indn])).entries()];
const Amt = ({t}) => String(t || '').split(/\{([^}]*)\}/).map((x, i) => i % 2 ? <b key={i}>{x}</b> : x);
const cos = p => { const m = new Map(); for (const l of p.L) for (const c of l[3]) if (!m.has(c[0])) m.set(c[0], c); return [...m.values()]; };
const head = p => p.st.split(' · ')[0];

function List() {
  const [ind, setInd] = useState(Q.get('i') || '');
  const [r, setR] = useState(Q.get('r') || ''), [kind, setKind] = useState(Q.get('kind') || ''), [w, setW] = useState(Q.get('w') === '1');
  useEffect(() => { /* 고른 것을 주소에 남긴다: 새로 고치거나 보내 줘도 그대로 */
    const q = new URLSearchParams(location.search);
    for (const [k, v] of [['i', ind], ['r', r], ['kind', kind], ['w', w ? '1' : '']]) v ? q.set(k, v) : q.delete(k);
    history.replaceState(null, '', '?' + q + location.hash);
  }, [ind, r, kind, w]);
  const rows = P.filter(p => (!ind || p.ind === ind) && (!r || p.r === r) && (!kind || p.kind === kind) && (!w || p.w));
  const regions = [...new Set(P.map(p => p.r))];
  return (
    <main className="page proj">
      <header className="mhd"><h1>프로젝트</h1><p className="lead">나라와 회사가 벌이는 큰 사업 {P.length}건이에요. 누가 무엇을 맡았는지와 지금 어디까지 왔는지를 보여 줘요.</p></header>
      <div className="tabs" role="tablist" aria-label="산업 고르기">
        <button role="tab" aria-selected={!ind} onClick={() => setInd('')}>전체<span>{P.length}</span></button>
        {INDS.map(([k, n]) => <button key={k} role="tab" aria-selected={k === ind} onClick={() => setInd(k)}>{n}<span>{P.filter(p => p.ind === k).length}</span></button>)}
      </div>
      <div className="wide">
        <div className="filters">
          <label className="find">나라<select className="field" value={r} onChange={e => setR(e.target.value)}><option value="">모든 나라</option>{regions.map(x => <option key={x}>{x}</option>)}</select></label>
          <label className="find">종류<select className="field" value={kind} onChange={e => setKind(e.target.value)}><option value="">모든 종류</option>{['국가', '민간', '민관'].map(x => <option key={x}>{x}</option>)}</select></label>
          <label className="check"><input type="checkbox" checked={w} onChange={e => setW(e.target.checked)} />계획이 바뀐 것만</label>
          <span className="count" role="status">{rows.length}건</span>
        </div>
        <div className="tblwrap"><table className="tbl prj">
          <thead><tr><th>프로젝트</th>{!ind && <th>산업</th>}<th>나라</th><th>지금 상태</th><th>시작</th><th>참여 회사</th></tr></thead>
          <tbody>{rows.map(p => { const cs = cos(p); return (
            <tr key={p.id}>
              <th scope="row"><a href={'?s=proj&id=' + p.id}>{p.n}</a>{p.kind !== '국가' && <span className="chip">{p.kind}</span>}</th>
              {!ind && <td>{p.indn}</td>}<td>{p.r}</td>
              <td className="wrap">{p.w ? <span className="warn">{head(p)}</span> : head(p)}</td><td className="fig">{p.d}</td>
              <td className="mut wrap">{cs.slice(0, 4).map(c => c[0]).join(', ')}{cs.length > 4 ? ` 외 ${cs.length - 4}곳` : ''}</td>
            </tr>); })}</tbody>
        </table></div>
        {!rows.length && <div className="empty"><p>조건에 맞는 프로젝트가 없어요.</p><button type="button" className="btn sm" onClick={() => { setR(''); setKind(''); setW(false); }}>거르기 풀기</button></div>}
      </div>
    </main>);
}

function Detail({p}) {
  const cs = cos(p), done = (p.steps || []).filter(s => s[2] === 'done').length, now = (p.steps || []).find(s => s[2] === 'now');
  const sites = p.sites || [], gmax = Math.max(...sites.map(s => s.g || 0), 1);
  const info = [['나라', p.country || p.r], ['어디', p.loc], ['주도', p.lead], ['함께', p.with], ['규모', p.size], ['돈', p.money], ['마지막 확인', p.chk]].filter(x => x[1]);
  return (
    <main className="page proj">
      <header className="chd">
        <div>
          <a className="crumb" href={'?s=proj&i=' + p.ind}>프로젝트 / {p.indn}</a>
          <h1>{p.n}</h1>
          <p className="chips"><span className="chip">{p.indn}</span><span className="chip">{p.r}</span><span className="chip">{p.kind === '국가' ? '국가 사업' : p.kind + ' 사업'}</span></p>
          <p className="lead">{p.w ? <span className="warn">{p.st}</span> : p.st}</p>
        </div>
        {FIG[p.id] && <figure className="fig-hero"><Hairline name={FIG[p.id][0]} label={FIG[p.id][1]} /><figcaption>{FIG[p.id][2]}</figcaption></figure>}
      </header>
      <div className="cols">
        <div className="mainc">
          {p.steps && <section className="band" aria-labelledby="st">
            <h2 id="st">계획 단계</h2>
            <ol className="gens steps" style={{gridTemplateColumns: `repeat(${p.steps.length}, minmax(0, 1fr))`}}>{p.steps.map((s, i) => (
              <li key={i} className={s[2] === 'now' ? 'now' : s[2] === 'done' ? '' : 'plan'}><span>{s[0]}</span><b>{s[1]}</b>{s[3] && <small>{s[3]}</small>}</li>))}</ol>
            <p className="key"><span>{p.steps.length}단계 중 {done}단계 끝남</span>{now && <span>지금: {now[1]}</span>}<span>흐린 칸은 아직 오지 않은 단계예요</span></p>
          </section>}
          <section><h2>어떤 사업인가</h2>{String(p.about || '').split('\n').map((t, i) => <p key={i} className="para">{t}</p>)}</section>
          {sites.length > 0 && <section>
            <div className="bhd"><h2>부지별 현황</h2><span>{sites.length}곳</span></div>
            <div className="tblwrap"><table className="tbl">
              <thead><tr><th>부지</th><th>상태</th><th>누가</th><th>규모</th><th><span className="sr">규모 비교</span></th></tr></thead>
              <tbody>{sites.map(s => (
                <tr key={s.n}><th scope="row">{s.n}<small className="sub">{s.loc}</small></th>
                  <td>{s.k === 'on' ? <span className="chip on">{s.st}</span> : s.st}</td><td className="wrap">{s.by}</td><td className="wrap"><Amt t={s.size} /></td>
                  <td className="sbar" aria-hidden="true">{s.g ? <i className={s.k === 'on' ? 'on' : ''} style={{inlineSize: `${s.g / gmax * 100}%`}} /> : null}</td></tr>))}</tbody>
            </table></div>
            {p.sitesNote && <p className="note">{p.sitesNote}</p>}
          </section>}
          <section>
            <h2>누가 무엇을 맡았나</h2>
            <div className="tblwrap"><table className="tbl">
              <thead><tr><th>맡은 일</th><th>내용</th><th>참여 회사</th><th>근거</th></tr></thead>
              <tbody>{p.L.map((l, i) => (
                <tr key={i}><th scope="row">{l[0]}</th><td className="wrap"><Amt t={l[1]} /></td>
                  <td className="wrap">{l[3].length ? l[3].map((c, k) => <span key={k}>{k > 0 && ', '}{c[1] ? <CoA className="lk" t={c[1]} n={c[0]} /> : c[0]}</span>) : <span className="mut">없음</span>}</td>
                  <td className="mut">{l[2]}</td></tr>))}</tbody>
            </table></div>
          </section>
          {p.E && p.E.length > 0 && <section>
            <h2>회사끼리 오간 것</h2>
            <ul className="feed pair">{p.E.map((e, i) => <li key={i}><b>{e[0]} → {e[1]}</b><span><Amt t={e[2]} /></span><time>{e[3]}</time></li>)}</ul>
          </section>}
        </div>
        <aside className="rail">
          <h2>한눈에</h2>
          <dl className="dl side">{info.map(([k, v]) => <div key={k}><dt>{k}</dt><dd><Amt t={v} /></dd></div>)}<div><dt>참여 회사</dt><dd>{cs.length}곳</dd></div></dl>
          <h2>출처</h2>
          <ul className="srcs">{p.src.map((s, i) => <li key={i}><a className="lk" href={s[1]} rel="noreferrer">{s[0]}</a></li>)}</ul>
        </aside>
      </div>
    </main>);
}

export default function Projects() {
  const p = P.find(x => x.id === Q.get('id'));
  return p ? <Detail p={p} /> : <List />;
}
