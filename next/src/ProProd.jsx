// Pro 회사 화면의 제품: 메인의 그림과 제품 설명은 그대로, 거기에 부문별 전문 숫자와 원문을 더한다 (시안, 삼성전기)
import {Art} from './CoParts';
import {SEG, M, MAT} from './proseg';

const RCP = 'https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261116001915';
export function Raw({r}) { return <div className="oline"><p>{r[0]}</p><div><b>{r[1]}</b>{r[2].map((c, i) => (i === r[3] ? <mark key={i}>{c}</mark> : <span key={i}>{c}</span>))}</div></div>; }

export function ProdMid({c, sel, setSel}) {
  const is = (k, i) => sel.k === k && sel.i === i, cls = (k, i) => 'pcell' + (is(k, i) ? ' on' : '');
  return (
    <table className="pt"><colgroup><col style={{width: 132}} /><col /><col /><col /></colgroup>
      <thead><tr><th aria-label="항목" />{SEG.map((s, i) => { const g = c.cats[s.cat], cur = sel.p?.[i] ?? 0; return (
        <th key={s.k}><Art c={c} k={g.items[cur].art} /><h2>{s.k}</h2>
          <ul>{g.items.map((x, j) => <li key={x.name}><button type="button" aria-pressed={sel.k === 'item' && sel.i === i && cur === j} onClick={() => setSel(v => ({k: 'item', i, p: {...v.p, [i]: j}}))}>{x.name}</button></li>)}</ul></th>); })}</tr></thead>
      <tbody>
        {M.map(m => <tr key={m.k}><th scope="row">{m.t}{m.s && <small>{m.s}</small>}</th>{SEG.map((s, i) => (
          <td key={s.k}><button type="button" className={cls(m.k, i)} onClick={() => setSel(v => ({...v, k: m.k, i}))}>
            {m.bars ? <span className="mb"><svg width="44" height="26" aria-hidden="true"><line x1="0" x2="44" y1="0.5" y2="0.5" /><line x1="0" x2="44" y1="25.5" y2="25.5" />{m.bars(i).map((v, j) => <rect key={j} x={3 + j * 14} width="10" y={25 - v * 0.245} height={v * 0.245} className={j === 2 ? 'now' : ''} />)}</svg>{m.bars(i).map((v, j) => <b key={j} className={j === 2 ? 'now' : ''}>{v}%</b>)}</span> : m.v(i)}</button></td>))}</tr>)}
        <tr className="grp"><th colSpan={4}>무엇을 어디서 사 오나 (1~9월)</th></tr>
        {[0, 1].map(j => <tr key={j} className="mat"><th scope="row">{j ? '다음으로 큰 원재료' : '가장 큰 원재료'}</th>{MAT.map((a, i) => { const x = a[j]; return (
          <td key={i}><button type="button" className={cls('mat' + j, i)} onClick={() => setSel(v => ({...v, k: 'mat' + j, i}))}><b>{x[0]}</b><span>{x[1]}억 원, {x[2]}</span><span>{x[3]}</span>{x[4] && <span>사 오는 값 1년 전보다 {x[4]}</span>}</button></td>); })}</tr>)}
      </tbody></table>);
}

export function ProdSide({c, sel}) {
  const s = SEG[sel.i], open = <a className="open" href={RCP} target="_blank" rel="noopener noreferrer">분기보고서 (2026.09) 열기</a>;
  if (sel.k === 'item') { const it = c.cats[s.cat].items[sel.p?.[sel.i] ?? 0]; return <div className="tsrc"><h2>{it.name}</h2><p className="pone">{it.one}</p><dl className="psp">{it.specs.map(([a, b]) => <div key={a}><dt>{a}</dt><dd>{b}</dd></div>)}</dl><p className="pbody">{it.body}</p></div>; }
  if (sel.k.startsWith('mat')) { const x = MAT[sel.i][+sel.k.slice(3)]; return <div className="tsrc"><h2>{s.k}의 원재료, {x[0]}</h2><p className="big">{x[1]}<small>억 원</small></p><h3>원문</h3><Raw r={['3. 원재료 및 생산설비, 주요 원재료', x[5][0], x[5][1], 1]} />{open}</div>; }
  const m = M.find(v => v.k === sel.k), h = m.how?.(sel.i), t = m.txt?.(sel.i);
  return (
    <div className="tsrc"><h2>{s.k}, {m.t}</h2><p className="big">{m.bars ? m.bars(sel.i)[2] + '%' : m.v(sel.i)}</p>
      {h && <><h3>셈법</h3><p className="how">{h[0]}</p><p className="how num">{h[1]}</p></>}
      <h3>{h ? '들어간 숫자의 원문' : '원문'}</h3>
      {t ? <div className="oline"><p>{t[0]}</p><blockquote>{t[1]}</blockquote></div> : m.raw(sel.i).map((r, i) => <Raw key={i} r={r} />)}
      {m.more && <p className="tno">{m.more}</p>}{open}
    </div>);
}
