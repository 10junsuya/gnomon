// Pro 비교: 같은 제품을 만드는 회사끼리 (시안, 카메라 모듈). 회사가 아래로 늘어나고, 같은 부품 공급처는 한꺼번에 짚는다
import {useState} from 'react';
import {Art} from './CoParts';
import {Raw, Use} from './ProProd';
import DATA from './protwin.json';

const won = v => Math.round(v).toLocaleString('ko-KR'), pct = v => v.toFixed(1) + '%', sg = v => `${v < 0 ? '−' : '+'}${Math.abs(v).toFixed(1)}%`, whole = v => v + '%';
/* 제품마다 견줄 항목이 다르다: [열쇠, 이름, 작은 글, 모양, 단위] */
const TWIN = {
  sub: {t: '반도체 기판', cat: 1, num: [['rev', '기판 매출', '2025년, 억 원', won, '억 원'], ['g', '1년 전보다', '', sg], ['opm', '영업이익률', '', pct], ['use', '공장 가동률', '23, 24, 25년', whole], ['out', '만든 넓이', '만 ㎡', v => v.toFixed(1), '만 ㎡'], ['per', '1㎡당 매출', '노몬 셈, 만 원', won, '만 원']], buy: [['ccl', '바탕판 재료'], ['abf', '층 사이 절연 필름'], ['chem', '도금 약품과 금']]},
  cam: {t: '카메라 모듈', cat: 2, num: [['rev', '카메라 매출', '2025년, 억 원', won, '억 원'], ['g', '1년 전보다', '', sg], ['opm', '영업이익률', '', pct], ['use', '공장 가동률', '23, 24, 25년', whole], ['out', '만든 수', '억 개', v => v.toFixed(2), '억 개'], ['per', '하나당 매출', '노몬 셈, 원', v => won(Math.round(v / 100) * 100), '원']], buy: [['cis', '이미지 센서'], ['lens', '렌즈'], ['act', '구동장치']]}};
export const firstTwin = {p: 'sub', t: '009150', k: 'opm', off: []};

export function TwinLeft({sel, setSel}) {
  const D = DATA[sel.p], flip = t => setSel(v => ({...v, off: v.off.includes(t) ? v.off.filter(x => x !== t) : D.length - v.off.length > 2 ? [...v.off, t] : v.off}));
  return <><h2>같은 제품끼리</h2><section className="pl"><h3>삼성전기가 만드는 것</h3><ul>{Object.entries(TWIN).map(([p, x]) => <li key={p}><button type="button" aria-pressed={sel.p === p} onClick={() => setSel({...firstTwin, p})}>{x.t}</button></li>)}</ul></section>
    <section className="pl"><h3>견줄 회사<small>{D.length - sel.off.length}곳</small></h3><ul className="tick">{D.map(c => <li key={c.t}><label><input type="checkbox" checked={!sel.off.includes(c.t)} disabled={c.t === '009150'} onChange={() => flip(c.t)} />{c.n}</label></li>)}</ul></section></>;
}

export function TwinMid({c, sel, setSel}) {
  const [hot, setHot] = useState(null), by = sel.by || 'rev', W = TWIN[sel.p], NUM = W.num, BUY = W.buy, cols = DATA[sel.p].filter(x => !sel.off.includes(x.t)).sort((a, b) => (b.m[by].v ?? -1e9) - (a.m[by].v ?? -1e9)), pick = (t, k) => setSel(v => ({...v, t, k})), on = (t, k) => sel.t === t && sel.k === k;
  const cnt = {}; cols.forEach(r => BUY.forEach(([k]) => r.m[k].v.forEach(n => { cnt[n] = (cnt[n] || 0) + 1; }))); const top = Object.entries(cnt).sort((a, b) => b[1] - a[1])[0];
  return <article className="p1 twin"><div className="twh"><div><h2>{W.t}을 만드는 회사</h2><p className="lead">2025년 사업보고서로 맞췄어요. 왼쪽 항목을 누르면 그 항목이 큰 회사부터 서요.</p></div><Art c={c} k={c.cats[W.cat].items[0].art} /></div>
    <table className="col"><colgroup><col style={{width: 112}} />{cols.map(r => <col key={r.t} />)}</colgroup>
      <thead><tr><th aria-label="항목" />{cols.map(r => <th key={r.t} className={r.t === '009150' ? 'me' : ''}><b>{r.n}</b><small>{r.scope}</small></th>)}</tr></thead>
      <tbody>{NUM.map(([k, t, s, f]) => <tr key={k}><th scope="row"><button type="button" aria-pressed={by === k} onClick={() => setSel(v => ({...v, by: k}))}>{t}{s && <small>{s}</small>}</button></th>{cols.map(r => { const x = r.m[k]; return <td key={r.t}><button type="button" aria-pressed={on(r.t, k)} onClick={() => pick(r.t, k)}>{x.b?.every(z => z != null) ? <Use v={x.b} /> : x.v == null ? '–' : f(x.v)}</button></td>; })}</tr>)}
        <tr className="grp"><th colSpan={cols.length + 1}>부품을 누구에게 사 오나{hot ? <small className="say"><b>{hot}</b>에서 사 온다고 적은 곳 {cols.filter(r => BUY.some(([k]) => r.m[k].v.includes(hot))).length}곳: {cols.filter(r => BUY.some(([k]) => r.m[k].v.includes(hot))).map(r => r.n).join(', ')}</small> : top?.[1] > 1 && <small>이름에 마우스를 올리면 같은 곳에서 사는 회사를 모아 보여요.</small>}</th></tr>
        {BUY.map(([k, t]) => <tr key={k} className="who"><th scope="row">{t}</th>{cols.map(r => <td key={r.t}><button type="button" aria-pressed={on(r.t, k)} onClick={() => pick(r.t, k)}>{r.m[k].v.length ? r.m[k].v.map(n => <span key={n} className={hot === n ? 'hot' : ''} onMouseEnter={() => setHot(n)} onMouseLeave={() => setHot(null)}>{n}</span>) : <em>밝히지 않음</em>}</button></td>)}</tr>)}</tbody></table>
  </article>;
}

export function TwinSide({sel, go}) {
  const r = (DATA[sel.p].find(x => x.t === sel.t)), W = TWIN[sel.p], x = r.m[sel.k], h = [...W.num, ...W.buy].find(a => a[0] === sel.k), f = h[3], u = h[4];
  return <div className="tsrc"><h2>{r.n}, {h[1]}</h2><p className={f ? 'big' : 'big nm'}>{f ? (x.v == null ? '–' : f(x.v)) : x.v.join(', ') || '밝히지 않음'}{f && x.v != null && u && <small>{u}</small>}</p>
    {x.d && <p className="pone">{x.d}</p>}{x.how && <><h3>셈법</h3><p className="how num">{x.how}</p></>}
    {x.raw.length > 0 && <><h3>원문</h3>{x.raw.map((l, i) => <Raw key={i} r={[`2025년 사업보고서${l[3] ? `, ${l[3]}` : ''}`, l[0], l[1], l[2]]} />)}</>}
    <a className="open" href={`https://dart.fss.or.kr/dsaf001/main.do?rcpNo=${r.no}`} target="_blank" rel="noopener noreferrer">{r.n} 사업보고서 열기</a>{sel.t !== '009150' && <p><button type="button" className="open" onClick={() => go(r.t)}>{r.n} 분기 숫자 보기</button></p>}</div>;
}
