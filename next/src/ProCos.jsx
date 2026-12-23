// Pro 회사 화면, 업종이 다른 회사의 제품, 거래 상대, 비교. 무엇을 보일지는 procos.json 이 정한다
import {Art} from './CoParts';
import {Raw, Row} from './ProProd';
import SUP from './prosup5.json';
import COS from './procos.json';

export const cos = t => COS[t];
export const TRIAL = [['009150', '삼성전기', '부품'], ['105560', 'KB금융', '은행'], ['196170', '알테오젠', '바이오'], ['259960', '크래프톤', '게임'], ['042660', '한화오션', '조선'], ['000150', '두산', '지주회사']];
const seg = (D, s) => D.seg[D.of[s.i]?.[s.j]];
const File = ({D}) => <a className="open" href={`https://dart.fss.or.kr/dsaf001/main.do?rcpNo=${D.files[0][0]}`} target="_blank" rel="noopener noreferrer">{D.files[0][1]} 열기</a>;

export function GenLeft({c, D, sel, setSel, all}) {
  return <>{all && <button type="button" className="vsb" aria-pressed={!!sel.vs} onClick={() => setSel(sel.vs ? {i: 0, j: 0, k: null, pin: null} : {i: 0, j: 0, k: null, pin: null, vs: 1})}>사업 모두 견주기</button>}<h2>{D.kind === '은행' ? '하는 일' : '제품'} {c.cats.reduce((n, g) => n + g.items.length, 0)}개</h2>{c.cats.map((g, i) => <section key={g.k} className="pl"><h3>{g.k}</h3><ul>{g.items.map((x, j) => <li key={x.name}><button type="button" aria-pressed={!sel.vs && sel.i === i && sel.j === j} onClick={() => setSel({i, j, k: null, pin: null})}>{x.name}</button></li>)}</ul></section>)}</>;
}

const supOf = (c, s) => SUP[c.t]?.prod[`${s.i}.${s.j}`];
export const hasSup = (t, s) => { const z = SUP[t]?.prod[`${s.i}.${s.j}`]; return !!z && (z.p.length > 0 || z.r.length > 0 || !!z.none); };
export function GenMid({c, D, sel, setSel, flow}) {
  const z = supOf(c, sel), PT = SUP[c.t]?.P, lab = z?.l || [];
  const it = (c.cats[sel.i] || c.cats[0]).items[sel.j] || c.cats[0].items[0], s = seg(D, sel), k = sel.k;
  return <article className="p1"><h2>{it.name}</h2><p className="lead">{it.one}</p>
    {it.art !== 'none' && <div className={'fig' + (lab.length ? '' : ' plain gen')}><Art c={c} k={it.art} />
      {lab.length > 0 && <svg className="lab" viewBox="0 0 170 80" aria-hidden="true">{lab.map(([q, x, y]) => <g key={q} className={sel.pin === q ? 'on' : ''}><circle cx={x} cy={y} r="1.1" /></g>)}{lab.map(([q, x, y, a, b]) => <path key={q} d={`M${x} ${y}L${a - 1.5} ${b}`} className={sel.pin === q ? 'on' : ''} />)}</svg>}
      {lab.map(([q, , , a, b]) => <button key={q} type="button" className="tagb" aria-pressed={sel.pin === q} style={{left: `${a / 170 * 100}%`, top: `${b / 80 * 100}%`}} onClick={() => setSel(v => ({...v, k: null, pin: v.pin === q ? null : q}))}>{PT[q].t}</button>)}</div>}
    <div className="pinfo"><p>{it.body}</p><dl>{(it.specs || []).map(([a, b]) => <div key={a}><dt>{a}</dt><dd>{b}</dd></div>)}</dl></div>
    {s ? <section className="pseg"><h3>{s.k} <small>{D.segnote}</small></h3><div style={{gridTemplateColumns: `repeat(${s.m.length}, auto)`}}>{s.m.map(m => <button key={m.k} type="button" aria-pressed={k === m.k} onClick={() => setSel(v => ({...v, k: m.k}))}><span>{m.t}</span><b>{m.v}</b></button>)}</div></section>
      : <section className="pseg"><p className="tno">이것만 따로 밝힌 숫자는 보고서에 없어요.</p></section>}{flow}</article>;
}

export function GenSupply({c, sel, setSel, go, chain}) {
  const O = SUP[c.t], z = supOf(c, sel), at = `${c.t}.${sel.i}.${sel.j}`, rel = sel.rel?.[0] === at ? sel.rel[1] : null, setRel = h => setSel(v => ({...v, rel: [at, h]}));
  const parts = a => <ul>{a.map(q => <Row key={q} t={O.P[q].t} x={O.P[q]} me={O.name} on={sel.pin === q} flip={() => setSel(v => ({...v, k: null, pin: v.pin === q ? null : q}))} go={go} />)}</ul>;
  const same = h => /^(같은|만드는 장비|설계|함께)/.test(h) && !/함께/.test(h);
  return <div className="pp">{z.p.length > 0 && <><h2>{O.h}</h2>{parts(z.p)}</>}{z.p2 && <><h2>{O.h2}</h2>{parts(z.p2)}</>}{z.none && <p className="no">{z.none}</p>}
    {z.r.length > 0 && <><h2>이어진 회사</h2><ul>{z.r.map(([h, a]) => <Row key={h} t={h} x={{c: a}} me={O.name} same={same(h)} on={rel === h} flip={() => setRel(rel === h ? null : h)} go={go} />)}</ul></>}
    {chain && <button type="button" className="vsb tb" onClick={chain[1]}>{chain[0]} 모두 보기</button>}{O.foot && <p className="no">{O.foot}</p>}</div>;
}

export function GenSide({D, sel}) {
  const s = seg(D, sel), m = s && (s.m.find(x => x.k === sel.k) || s.m[0]);
  if (!m) return <div className="tsrc"><p className="tno">이것만 따로 밝힌 숫자는 보고서에 없어요.</p><File D={D} /></div>;
  return <div className="tsrc"><h2>{s.k}, {m.t}</h2><p className="big">{m.v}</p>{m.how && <><h3>셈법</h3><p className="how">{m.how[0]}</p><p className="how num">{m.how[1]}</p></>}<h3>{m.how ? '들어간 숫자의 원문' : '원문'}</h3>{m.raw.map((r, i) => <Raw key={i} r={r} />)}{m.u && <p className="tno">{m.u}</p>}<File D={D} /></div>;
}

export const chainRows = C => C.cols.flatMap((q, n) => q.g.flatMap(([, a]) => a.map(r => [`${n}|${r.n}`, {...r, side: n}])));
const all = D => chainRows(D.chain);
export const chainSel = (D, sel) => all(D).find(([a]) => a === sel) || all(D)[0];
export function ChainGen({D, sel, setSel, isNew}) {
  const id = all(D).some(([a]) => a === sel) ? sel : all(D)[0][0];
  return <div className="ch">{D.chain.cols.map((q, n) => <section key={q.t}><h2>{q.t}<small>{q.s}</small></h2>{q.g.map(([h, a]) => <div key={h}><h3>{h}</h3><ul>{a.map(r => <li key={r.n}><button type="button" aria-pressed={id === `${n}|${r.n}`} onClick={() => setSel(`${n}|${r.n}`)}><b>{r.n}{r.them && <em>상대가 적음</em>}{isNew(`${n}|${r.n}`) && <em>새로 적힘</em>}</b><span className={'amt' + (r.two ? ' sum' : '')}>{r.two && <small>여럿 합쳐 </small>}{r.amt}</span><span className="wh">{r.what}</span></button></li>)}</ul></div>)}</section>)}</div>;
}
export function ChainGenSide({D, sel, go, openEv, more, Them}) {
  const r = (all(D).find(([a]) => a === sel) || all(D)[0])[1];
  return <div className="tsrc"><h2>{r.n}</h2><p className={r.amt ? 'big' : 'big nm'}>{r.amt || r.what}</p>{r.amt && <p className="chw">{r.what}</p>}{r.note && <p className="pone">{r.note}</p>}
    {more}{r.them && <Them n={r.n} x={r.them} />}
    {(r.raw.length > 0 || r.q) && <h3>원문</h3>}{r.raw.map((x, i) => <Raw key={i} r={x} />)}{r.q && <div className="oline"><blockquote>{r.q}</blockquote></div>}
    {r.evs || (r.them && !r.raw.length) ? null : r.no ? <button type="button" className="open" onClick={() => openEv(r.no)}>공시 탭에서 보기</button> : r.u ? <a className="open" href={r.u} target="_blank" rel="noopener noreferrer">{r.un} 열기</a> : <File D={D} />}
    {r.t && window.PROKR?.co[r.t] && <p><button type="button" className="open" onClick={() => go(r.t)}>{r.n} 분기 숫자 보기</button></p>}</div>;
}
export function ChainGenLeft({D, sel, setSel}) {
  return <><h2>{D.chain.name}</h2>{D.chain.cols.map((q, n) => <section key={q.t} className="pl"><h3>{q.t}</h3><ul>{q.g.map(([h, a]) => <li key={h}><button type="button" aria-pressed={a.some(r => `${n}|${r.n}` === sel)} onClick={() => setSel(`${n}|${a[0].n}`)}>{h}<small>{a.length}</small></button></li>)}</ul></section>)}</>;
}

/* 비교: 같은 업종 회사의 2026년 3분기. [칸, 이름, 단위, 셈법, 셈] */
const y = (r, p, k) => (p?.[k] > 0 && r[k] != null ? (r[k] / p[k] - 1) * 100 : null);
const say = (v, u) => (v == null || !isFinite(v) ? '–' : u === 'pct' ? `${v < 0 ? '−' : ''}${Math.abs(v).toFixed(1)}%` : u === 'pct2' ? `${v.toFixed(2)}%` : u === 'day' ? `${v.toFixed(0)}일` : `${v < 0 ? '−' : ''}${Math.abs(v) >= 1e4 ? `${Math.floor(Math.abs(v) / 1e4)}조 ${Math.round(Math.abs(v) % 1e4).toLocaleString('ko-KR')}억` : `${Math.round(Math.abs(v)).toLocaleString('ko-KR')}억`}`);
