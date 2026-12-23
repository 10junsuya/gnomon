// Pro 회사 화면의 제품: 한 화면에 제품 하나. 왼쪽 제품 고르기, 가운데 큰 그림과 설명, 오른쪽 그 제품의 부품과 회사 (시안, 삼성전기)
import {useState, useEffect} from 'react';
import {Art} from './CoParts';
import {SEG, M} from './proseg';
import SUP from './prosupply.json';

const RCP = 'https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261116001915', SHOW = ['rev', 'opm', 'asp', 'use', 'inv', 'exp'], SHARE = ['47%', '23%', '29%'];
export const first = {i: 0, j: 0, k: null, pin: null};
export function Raw({r}) { return <div className="oline"><p>{r[0]}</p><div><b>{r[1]}</b>{r[4] ? r[2].map((c, i) => c && <span key={i} className={'nm' + (i === r[3] ? ' hit' : '')}><i>{r[4][i]}</i>{c}</span>) : r[2].map((c, i) => (i === r[3] ? <mark key={i}>{c}</mark> : <span key={i}>{c}</span>))}</div></div>; }
export const Use = ({v}) => <span className="mb"><svg width="44" height="26" aria-hidden="true"><line x1="0" x2="44" y1="0.5" y2="0.5" /><line x1="0" x2="44" y1="25.5" y2="25.5" />{v.map((x, j) => <rect key={j} x={3 + j * 14} width="10" y={25 - x * 0.245} height={x * 0.245} className={j === 2 ? 'now' : ''} />)}</svg><b className="now">{v[2]}%</b></span>;

export function ProdLeft({c, sel, setSel}) {
  return <><button type="button" className="vsb" aria-pressed={!!sel.vs} onClick={() => setSel(sel.vs ? {...first} : {...first, vs: 1, k: 'use', i: 0})}>사업끼리 견주기</button><h2>제품 {c.cats.reduce((n, g) => n + g.items.length, 0)}개</h2>{SEG.map((s, i) => <section key={s.k} className="pl"><h3>{s.k}<small>매출의 {SHARE[i]}</small></h3><ul>{c.cats[s.cat].items.map((x, j) => <li key={x.name}><button type="button" aria-pressed={!sel.vs && sel.i === i && sel.j === j} onClick={() => setSel({i, j, k: null, pin: null})}>{x.name}</button></li>)}</ul></section>)}</>;
}

/* 견주기: 사업이 열, 항목이 줄. 왼쪽 항목을 누르면 큰 사업부터 선다 */
function ProdVs({c, sel, setSel}) {
  const rows = ['rev', 'share', 'opm', 'asp', 'use', 'inv', 'invp', 'exp'].map(k => M.find(m => m.k === k)), num = (m, i) => (m.bars ? m.bars(i)[2] : +m.v(i).replace(/[,%+]/g, '').replace('−', '-')), by = M.find(m => m.k === (sel.by || 'rev')), order = SEG.map((_, i) => i).sort((a, b) => num(by, b) - num(by, a));
  return <article className="p1 twin"><h2>사업끼리 견주기</h2><p className="lead">2026년 1~9월. 왼쪽 항목을 누르면 그 항목이 큰 사업부터 서요.</p>
    <table className="col"><colgroup><col style={{width: 132}} />{order.map(i => <col key={i} />)}</colgroup>
      <thead><tr><th aria-label="항목" />{order.map(i => <th key={i}><Art c={c} k={c.cats[SEG[i].cat].items[0].art} /><b>{SEG[i].k}</b></th>)}</tr></thead>
      <tbody>{rows.map(m => <tr key={m.k}><th scope="row"><button type="button" aria-pressed={by === m} onClick={() => setSel(v => ({...v, by: m.k}))}>{m.t}{m.s && <small>{m.s}</small>}</button></th>{order.map(i => <td key={i}><button type="button" aria-pressed={sel.k === m.k && sel.i === i} onClick={() => setSel(v => ({...v, k: m.k, i}))}>{m.bars ? <Use v={m.bars(i)} /> : m.v(i)}</button></td>)}</tr>)}</tbody></table></article>;
}

export function ProdMid({c, sel, setSel, on}) {
  if (sel.vs) return <ProdVs c={c} sel={sel} setSel={setSel} />;
  const s = SEG[sel.i], it = c.cats[s.cat].items[sel.j], z = SUP.prod[it.art];
  return (
    <article className="p1"><h2>{it.name}</h2><p className="lead">{it.one}</p>
      <div className={'fig' + (z.l.length ? '' : ' plain')}><Art c={c} k={it.art} />
        {z.l.length > 0 && <svg className="lab" viewBox="0 0 170 80" aria-hidden="true">{z.l.map(([k, x, y]) => <g key={k} className={sel.pin === k ? 'on' : ''}><circle cx={x} cy={y} r="1.1" /></g>)}{z.l.map(([k, x, y, a, b]) => <path key={k} d={`M${x} ${y}L${a - 1.5} ${b}`} className={sel.pin === k ? 'on' : ''} />)}</svg>}
        {z.l.map(([k, , , a, b]) => <button key={k} type="button" className="tagb" aria-pressed={sel.pin === k} style={{left: `${a / 170 * 100}%`, top: `${b / 80 * 100}%`}} onClick={() => setSel(v => ({...v, k: null, pin: v.pin === k ? null : k}))}>{SUP.P[k].t}</button>)}</div>
      <div className="pinfo"><p>{it.body}</p><dl>{it.specs.map(([a, b]) => <div key={a}><dt>{a}</dt><dd>{b}</dd></div>)}</dl></div>
      {on}
      <section className="pseg"><h3>{s.k} 부문 전체 <small>2026년 1~9월. 회사는 제품마다가 아니라 부문으로 묶어 밝혀요.</small></h3>
        <div>{SHOW.map(k => { const m = M.find(x => x.k === k); return <button key={k} type="button" aria-pressed={sel.k === k} onClick={() => setSel(v => ({...v, k}))}><span>{m.t}</span>{m.bars ? <Use v={m.bars(sel.i)} /> : <b>{m.v(sel.i)}{['rev', 'inv'].includes(k) && <small>억</small>}</b>}</button>; })}</div></section>
    </article>);
}

/* 부품이든 회사 갈래든 같은 한 줄: 이름과 회사만 보이고, 누르면 설명과 근거 */
const names = (a, all) => { const y = a.filter(x => x[2]), l = all || !y.length ? a : y; return l.map(x => x[0]).join(', '); };
export function Row({t, x, on, flip, go, same, me = '삼성전기'}) {
  const sure = x.c.some(f => f[2]), line = x.c.length ? names(x.c, same) : x.own || '사 오는 곳을 밝히지 않음';
  return <li className={on ? 'on' : ''}><button type="button" aria-expanded={on} onClick={flip}><b>{t}</b><span>{line}{!same && x.c.length > 0 && !sure && <small> 거래는 확인 못 함</small>}</span></button>
    {on && <div className="pd">{x.d && <p>{x.d}</p>}{x.m && <p className="won">{x.m}</p>}{x.raw && <Raw r={x.raw} />}
      {x.c.map(([n, tk, ok, d, [sn, su]]) => <dl key={n}><dt>{n}{tk && window.PROKR?.co[tk] && <button type="button" onClick={() => go(tk)}>숫자 보기</button>}</dt><dd>{d}{!same && !ok && '. ' + me + '와 거래하는지는 확인 못 했어요'}{ok === 2 && ' (언론)'}</dd><dd><a href={su} target="_blank" rel="noopener noreferrer">{sn}</a></dd></dl>)}</div>}</li>;
}

export function ProdSupply({c, sel, setSel, go, twin, chain}) {
  const it = c.cats[SEG[sel.i].cat].items[sel.j], z = SUP.prod[it.art], [rel, setRel] = useState(null); useEffect(() => { setRel(null); }, [it.art]);
  return (
    <div className="pp"><h2>들어가는 부품</h2>{z.none && <p className="no">{z.none}</p>}
      <ul>{z.p.map(k => <Row key={k} t={SUP.P[k].t} x={SUP.P[k]} on={sel.pin === k} flip={() => setSel(v => ({...v, pin: v.pin === k ? null : k}))} go={go} />)}</ul>
      {z.r.length > 0 && <><h2>이어진 회사</h2><ul>{z.r.map(([h, a]) => <Row key={h} t={h} x={{c: a}} same={h === '같은 것을 만드는 곳'} on={rel === h} flip={() => setRel(rel === h ? null : h)} go={go} />)}</ul></>}
      {twin && z.r.some(([h]) => h === '같은 것을 만드는 곳') && <button type="button" className="vsb tb" onClick={twin}>{SEG[sel.i].k} 만드는 회사끼리 견주기</button>}
      <button type="button" className="vsb tb" onClick={chain}>{SEG[sel.i].k} 거래 상대와 금액 보기</button>
      {z.p.length > 0 && <p className="no">사 오는 곳은 {SEG[sel.i].k} 부문 전체로 적혀 있어요. 이 제품에만 쓰인다는 뜻은 아니에요.</p>}
    </div>);
}

export function ProdSide({sel}) {
  const s = SEG[sel.i], open = <a className="open" href={RCP} target="_blank" rel="noopener noreferrer">분기보고서 (2026.09) 열기</a>, m = M.find(v => v.k === (sel.k || 'rev')), h = m.how?.(sel.i), t = m.txt?.(sel.i);
  return (
    <div className="tsrc"><h2>{s.k} 부문, {m.t}</h2><p className="big">{m.bars ? m.bars(sel.i)[2] + '%' : m.v(sel.i)}{['rev', 'inv'].includes(m.k) && <small>억 원</small>}</p>
      {m.bars && <dl><dt>2024년</dt><dd>{m.bars(sel.i)[0]}%</dd><dt>2025년</dt><dd>{m.bars(sel.i)[1]}%</dd></dl>}
      {h && <><h3>셈법</h3><p className="how">{h[0]}</p><p className="how num">{h[1]}</p></>}
      <h3>{h ? '들어간 숫자의 원문' : '원문'}</h3>
      {t ? <div className="oline"><p>{t[0]}</p><blockquote>{t[1]}</blockquote></div> : m.raw(sel.i).map((r, i) => <Raw key={i} r={r} />)}
      {m.more && <p className="tno">{m.more}</p>}{open}
    </div>);
}
