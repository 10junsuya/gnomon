// Pro 비교: 같은 제품을 만드는 회사끼리 (시안, 카메라 모듈). 회사가 아래로 늘어나고, 같은 부품 공급처는 한꺼번에 짚는다
import {useState} from 'react';
import {Art} from './CoParts';
import {Raw, Use} from './ProProd';
import DATA from './protwin.json';

export const firstTwin = {t: '009150', k: 'opm', off: []};
const NUM = [['rev', '카메라 매출', '2025년, 억 원', v => Math.round(v).toLocaleString('ko-KR')], ['g', '1년 전보다', '', v => `${v < 0 ? '−' : '+'}${Math.abs(v).toFixed(1)}%`], ['opm', '영업이익률', '', v => v.toFixed(1) + '%'], ['use', '공장 가동률', '23, 24, 25년', v => v + '%'], ['out', '만든 수', '억 개', v => v.toFixed(2)], ['per', '하나당 매출', '노몬 셈, 원', v => (Math.round(v / 100) * 100).toLocaleString('ko-KR')]];
const BUY = [['cis', '이미지 센서'], ['lens', '렌즈'], ['act', '구동장치']];

export function TwinLeft({sel, setSel}) {
  const flip = t => setSel(v => ({...v, off: v.off.includes(t) ? v.off.filter(x => x !== t) : DATA.length - v.off.length > 2 ? [...v.off, t] : v.off}));
  return <><h2>같은 제품끼리</h2><section className="pl"><h3>삼성전기가 만드는 것</h3><ul><li><button type="button" aria-pressed="true">카메라 모듈</button></li></ul><p className="tnx">콘덴서와 반도체 기판은 다음에 넣을 거예요.</p></section>
    <section className="pl"><h3>견줄 회사<small>{DATA.length - sel.off.length}곳</small></h3><ul className="tick">{DATA.map(c => <li key={c.t}><label><input type="checkbox" checked={!sel.off.includes(c.t)} disabled={c.t === '009150'} onChange={() => flip(c.t)} />{c.n}</label></li>)}</ul></section></>;
}

export function TwinMid({c, sel, setSel}) {
  const [hot, setHot] = useState(null), by = sel.by || 'rev', cols = DATA.filter(x => !sel.off.includes(x.t)).sort((a, b) => (b.m[by].v ?? -1e9) - (a.m[by].v ?? -1e9)), pick = (t, k) => setSel(v => ({...v, t, k})), on = (t, k) => sel.t === t && sel.k === k;
  const cnt = {}; cols.forEach(r => BUY.forEach(([k]) => r.m[k].v.forEach(n => { cnt[n] = (cnt[n] || 0) + 1; }))); const top = Object.entries(cnt).sort((a, b) => b[1] - a[1])[0];
  return <article className="p1 twin"><div className="twh"><div><h2>카메라 모듈을 만드는 회사</h2><p className="lead">2025년 사업보고서로 맞췄어요. 왼쪽 항목을 누르면 그 항목이 큰 회사부터 서요.</p></div><Art c={c} k={c.cats[2].items[0].art} /></div>
    <table className="col"><colgroup><col style={{width: 112}} />{cols.map(r => <col key={r.t} />)}</colgroup>
      <thead><tr><th aria-label="항목" />{cols.map(r => <th key={r.t} className={r.t === '009150' ? 'me' : ''}><b>{r.n}</b><small>{r.scope}</small></th>)}</tr></thead>
      <tbody>{NUM.map(([k, t, s, f]) => <tr key={k}><th scope="row"><button type="button" aria-pressed={by === k} onClick={() => setSel(v => ({...v, by: k}))}>{t}{s && <small>{s}</small>}</button></th>{cols.map(r => { const x = r.m[k]; return <td key={r.t}><button type="button" aria-pressed={on(r.t, k)} onClick={() => pick(r.t, k)}>{x.b?.every(z => z != null) ? <Use v={x.b} /> : x.v == null ? '–' : f(x.v)}</button></td>; })}</tr>)}
        <tr className="grp"><th colSpan={cols.length + 1}>부품을 누구에게 사 오나{top?.[1] > 1 && <small>{top[0]}는 {cols.length}곳 가운데 {top[1]}곳에 적혀 있어요. 이름에 마우스를 올려 보세요.</small>}</th></tr>
        {BUY.map(([k, t]) => <tr key={k} className="who"><th scope="row">{t}</th>{cols.map(r => <td key={r.t}><button type="button" aria-pressed={on(r.t, k)} onClick={() => pick(r.t, k)}>{r.m[k].v.length ? r.m[k].v.map(n => <span key={n} className={hot === n ? 'hot' : ''} onMouseEnter={() => setHot(n)} onMouseLeave={() => setHot(null)}>{n}</span>) : <em>밝히지 않음</em>}</button></td>)}</tr>)}</tbody></table>
  </article>;
}

export function TwinSide({sel, go}) {
  const r = DATA.find(x => x.t === sel.t), x = r.m[sel.k], h = [...NUM, ...BUY].find(a => a[0] === sel.k), f = h[3], u = {rev: '억 원', out: '억 개', per: '원'}[sel.k];
  return <div className="tsrc"><h2>{r.n}, {h[1]}</h2><p className={f ? 'big' : 'big nm'}>{f ? (x.v == null ? '–' : f(x.v)) : x.v.join(', ') || '밝히지 않음'}{f && x.v != null && u && <small>{u}</small>}</p>
    {x.d && <p className="pone">{x.d}</p>}{x.how && <><h3>셈법</h3><p className="how num">{x.how}</p></>}
    {x.raw.length > 0 && <><h3>원문</h3>{x.raw.map((l, i) => <Raw key={i} r={[`2025년 사업보고서${l[3] ? `, ${l[3]}` : ''}`, l[0], l[1], l[2]]} />)}</>}
    <a className="open" href={`https://dart.fss.or.kr/dsaf001/main.do?rcpNo=${r.no}`} target="_blank" rel="noopener noreferrer">{r.n} 사업보고서 열기</a>{sel.t !== '009150' && <p><button type="button" className="open" onClick={() => go(r.t)}>{r.n} 분기 숫자 보기</button></p>}</div>;
}
