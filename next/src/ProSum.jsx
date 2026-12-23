// Pro 회사 화면의 개요: 메인의 그림, 소개, 투자자 질문을 그대로 두고 점유율, 민감도, 주주, 고객 집중을 원문과 함께 더한다 (시안)
import {Art} from './CoParts';
import {MIX, FACTS, FILES} from './prosum';
import {Raw} from './ProProd';

const ALL = FACTS.flatMap(g => g.r), Q = c => c.inv.sec.filter(s => s.a);
const Open = ({y = 0}) => <a className="open" href={`https://dart.fss.or.kr/dsaf001/main.do?rcpNo=${FILES[y][0]}`} target="_blank" rel="noopener noreferrer">{FILES[y][1]} 열기</a>;

export function SumMid({c, kpi, sel, setSel, on}) {
  return <>
    <section className="sh"><Art c={c} k={c.cats[0].items[0].art} /><div><p className="s1">{c.one}</p>
      <div className="mix">{MIX.map(([t, a], n) => <button key={t} type="button" aria-pressed={sel === 'mix' + n} onClick={() => setSel('mix' + n)}><b>{t}</b><span className="mbar">{a.map(([x, v], i) => <span key={x} className={'m' + i} style={{width: v + '%'}}><em>{x}</em> {v.toFixed(0)}%</span>)}</span></button>)}<small>2026년 1~9월</small></div></div></section>
    <section className="skpi">{kpi.map(k => <button key={k.k} type="button" aria-pressed={sel === k.k} onClick={() => (k.go ? k.go() : setSel(k.k))}><span>{k.t}</span><b>{k.now}</b><small>{k.was}</small></button>)}</section>
    {on}
    <div className="s2"><section><h2>투자자가 묻는 것</h2><ol className="sq">{Q(c).map((s, i) => <li key={s.h}><button type="button" aria-pressed={sel === 'q' + i} onClick={() => setSel('q' + i)}><b>{s.h}</b><span>{s.a}</span></button></li>)}</ol></section>
      <section className="sf">{FACTS.map(g => <table key={g.h}><thead><tr><th colSpan={g.cols ? 1 : 4}>{g.h}</th>{g.cols?.map(x => <th key={x}>{x}</th>)}</tr></thead><tbody>{g.r.map(r => <tr key={r.k} className={sel === r.k ? 'on' : ''} onClick={() => setSel(r.k)}><th scope="row" colSpan={g.cols ? 1 : 3}><button type="button">{r.t}</button></th>{r.v.map((v, i) => <td key={i} className={i === r.v.length - 1 ? 'now' : ''}>{v}</td>)}</tr>)}</tbody></table>)}</section></div>
    <section className="srail">{c.inv.rail.map(([h, a]) => <div key={h}><h2>{h}</h2>{a.map(([n, t, d]) => <p key={n}><b>{n}</b> {d}</p>)}</div>)}</section>
  </>;
}

function Block({b, c, toNum}) {
  if (b.k === 'table') return <table className="qb"><thead><tr>{b.h.map(x => <th key={x}>{x}</th>)}</tr></thead><tbody>{b.r.map(r => <tr key={r[0]}>{r.map((x, i) => (i ? <td key={i}>{x}</td> : <th key={i} scope="row">{x}</th>))}</tr>)}</tbody></table>;
  if (b.k === 'bars') { const m = Math.max(...b.r.map(r => r[1])); return <div className="qbar"><h3>{b.cap}</h3>{b.r.map(r => <div key={r[0]}><span>{r[0]}</span><i style={{width: r[1] / m * 88}} /><b>{r[2]}</b><small>{r[3]}</small></div>)}</div>; }
  if (b.k === 'nums') return <dl className="psp">{b.r.map(k => { const m = c.inv.m[k]; return <div key={k}><dt>{m.t}</dt><dd>{m.now}{m.was && <small> ({m.wq} {m.was})</small>}</dd></div>; })}</dl>;
  if (b.k === 'rows') return <dl className="psp">{b.r.map(([a, x]) => <div key={a}><dt>{a}</dt><dd>{x}</dd></div>)}</dl>;
  if (b.k === 'note') return <p className="tno">{b.t}</p>;
  if (b.k === 'chart') return <button type="button" className="open" onClick={() => toNum(b.m)}>{b.cap} 숫자에서 보기</button>;
  return null;
}

export function SumSide({c, sel, toNum}) {
  if (sel[0] === 'q') { const s = Q(c)[+sel.slice(1)]; return <div className="tsrc"><h2>{s.h}</h2><p className="pone">{s.a}</p>{s.b.map((b, i) => <Block key={i} b={b} c={c} toNum={toNum} />)}<h3>쓴 자료</h3><ul className="qs">{c.src.map(([n, u]) => <li key={u}><a href={u} target="_blank" rel="noopener noreferrer">{n}</a></li>)}</ul></div>; }
  if (sel.startsWith('mix')) { const [t, a, r] = MIX[+sel.slice(3)]; return <div className="tsrc"><h2>세 사업의 {t} 몫, 2026년 1~9월</h2><dl className="psp">{a.map(([x, v]) => <div key={x}><dt>{x}</dt><dd>{v}%</dd></div>)}</dl><h3>원문</h3><Raw r={['7. 기타 참고사항, 사업부문별 요약', r[0], r[1], -1]} /><p className="tno">백만 원 단위예요. 콘덴서, 기판, 카메라 순서로 금액과 비중이에요.</p><Open /></div>; }
  const m = c.inv.m[sel]; if (m) return <div className="tsrc"><h2>{m.t}, {m.nq}</h2><p className="big">{m.now}</p>{m.was && <dl><dt>{m.wq}</dt><dd>{m.was}</dd></dl>}<p className="pone">{m.d}</p><h3>셈법</h3><p className="how">{m.calc}</p><h3>읽을 때 조심할 점</h3><p className="how">{m.warn}</p><a className="open" href={m.src[1]} target="_blank" rel="noopener noreferrer">{m.src[0]} 열기</a></div>;
  const f = ALL.find(x => x.k === sel); return <div className="tsrc"><h2>{f.t}</h2><p className="big">{f.v.at(-1)}</p><p className="pone">{f.d}</p>{f.how && <><h3>셈법</h3><p className="how">{f.how[0]}</p><p className="how num">{f.how[1]}</p></>}<h3>원문</h3>{f.raw.map((r, i) => <Raw key={i} r={r} />)}{f.txt && <div className="oline"><blockquote>{f.txt}</blockquote></div>}{f.u && <p className="tno">{f.u}</p>}<Open y={f.y} /></div>;
}
