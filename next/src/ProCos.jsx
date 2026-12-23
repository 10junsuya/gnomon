// Pro 회사 화면, 업종이 다른 회사의 제품, 거래 상대, 비교. 무엇을 보일지는 procos.json 이 정한다
import {Art} from './CoParts';
import {Raw, Row} from './ProProd';
import SUP from './prosup5.json';
import COS from './procos.json';

export const cos = t => COS[t];
export const TRIAL = [['009150', '삼성전기', '부품'], ['105560', 'KB금융', '은행'], ['196170', '알테오젠', '바이오'], ['259960', '크래프톤', '게임'], ['042660', '한화오션', '조선'], ['000150', '두산', '지주회사']];
const seg = (D, s) => D.seg[D.of[s.i]?.[s.j]];
const File = ({D}) => <a className="open" href={`https://dart.fss.or.kr/dsaf001/main.do?rcpNo=${D.files[0][0]}`} target="_blank" rel="noopener noreferrer">{D.files[0][1]} 열기</a>;

export function GenLeft({c, D, sel, setSel}) {
  return <><h2>{D.kind === '은행' ? '하는 일' : '제품'} {c.cats.reduce((n, g) => n + g.items.length, 0)}개</h2>{c.cats.map((g, i) => <section key={g.k} className="pl"><h3>{g.k}</h3><ul>{g.items.map((x, j) => <li key={x.name}><button type="button" aria-pressed={sel.i === i && sel.j === j} onClick={() => setSel({i, j, k: null, pin: null})}>{x.name}</button></li>)}</ul></section>)}</>;
}

const supOf = (c, s) => SUP[c.t]?.prod[`${s.i}.${s.j}`];
export const hasSup = (t, s) => { const z = SUP[t]?.prod[`${s.i}.${s.j}`]; return !!z && (z.p.length > 0 || z.r.length > 0 || !!z.none); };
export function GenMid({c, D, sel, setSel}) {
  const z = supOf(c, sel), PT = SUP[c.t]?.P, lab = z?.l || [];
  const it = (c.cats[sel.i] || c.cats[0]).items[sel.j] || c.cats[0].items[0], s = seg(D, sel), k = sel.k;
  return <article className="p1"><h2>{it.name}</h2><p className="lead">{it.one}</p>
    {it.art !== 'none' && <div className={'fig' + (lab.length ? '' : ' plain gen')}><Art c={c} k={it.art} />
      {lab.length > 0 && <svg className="lab" viewBox="0 0 170 80" aria-hidden="true">{lab.map(([q, x, y]) => <g key={q} className={sel.pin === q ? 'on' : ''}><circle cx={x} cy={y} r="1.1" /></g>)}{lab.map(([q, x, y, a, b]) => <path key={q} d={`M${x} ${y}L${a - 1.5} ${b}`} className={sel.pin === q ? 'on' : ''} />)}</svg>}
      {lab.map(([q, , , a, b]) => <button key={q} type="button" className="tagb" aria-pressed={sel.pin === q} style={{left: `${a / 170 * 100}%`, top: `${b / 80 * 100}%`}} onClick={() => setSel(v => ({...v, k: null, pin: v.pin === q ? null : q}))}>{PT[q].t}</button>)}</div>}
    <div className="pinfo"><p>{it.body}</p><dl>{(it.specs || []).map(([a, b]) => <div key={a}><dt>{a}</dt><dd>{b}</dd></div>)}</dl></div>
    {s ? <section className="pseg"><h3>{s.k} <small>{D.segnote}</small></h3><div style={{gridTemplateColumns: `repeat(${s.m.length}, auto)`}}>{s.m.map(m => <button key={m.k} type="button" aria-pressed={k === m.k} onClick={() => setSel(v => ({...v, k: m.k}))}><span>{m.t}</span><b>{m.v}</b></button>)}</div></section>
      : <section className="pseg"><p className="tno">이것만 따로 밝힌 숫자는 보고서에 없어요.</p></section>}</article>;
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
const BANK = [['ni', '순이익', '', '', r => r.ni], ['nig', '순이익, 1년 전보다', 'pct', '이번 순이익 ÷ 1년 전 순이익 − 1', (r, p) => y(r, p, 'ni')], ['op', '영업이익', '', '', r => r.op], ['roe', '자본으로 번 비율, 한 해로', 'pct', '3분기 순이익 × 4 ÷ 자본', r => r.ni * 4 / r.eq * 100], ['roa', '자산으로 번 비율, 한 해로', 'pct2', '3분기 순이익 × 4 ÷ 자산', r => r.ni * 4 / r.assets * 100], ['assets', '자산', '', '', r => r.assets], ['eqr', '자산에서 자본 몫', 'pct', '자본 ÷ 자산', r => r.eq / r.assets * 100]];
const MAKE = [['rev', '매출', '', '', r => r.rev], ['revg', '매출, 1년 전보다', 'pct', '이번 매출 ÷ 1년 전 매출 − 1', (r, p) => y(r, p, 'rev')], ['op', '영업이익', '', '', r => r.op], ['opm', '영업이익률', 'pct', '영업이익 ÷ 매출', r => (r.rev > 0 ? r.op / r.rev * 100 : null)], ['ni', '순이익', '', '', r => r.ni], ['cfo', '영업현금흐름', '', '', r => r.cfo], ['capex', '설비투자', '', '', r => r.capex], ['invd', '재고 일수', 'day', '재고자산 ÷ 석 달 매출원가 × 91일', r => r.invd], ['debt', '부채비율', 'pct', '부채 ÷ 자본', r => r.debt]];
const say = (v, u) => (v == null || !isFinite(v) ? '–' : u === 'pct' ? `${v < 0 ? '−' : ''}${Math.abs(v).toFixed(1)}%` : u === 'pct2' ? `${v.toFixed(2)}%` : u === 'day' ? `${v.toFixed(0)}일` : `${v < 0 ? '−' : ''}${Math.abs(v) >= 1e4 ? `${Math.floor(Math.abs(v) / 1e4)}조 ${Math.round(Math.abs(v) % 1e4).toLocaleString('ko-KR')}억` : `${Math.round(Math.abs(v)).toLocaleString('ko-KR')}억`}`);
export function Peers({t, D, P, tab, by, setBy, go}) {
  const M = (D.kind === '은행' ? BANK : MAKE), T = [t, ...D.peers].map(x => ({x, n: P.co[x][0], d: tab(x)})), v = (o, m) => m[4](o.d['2026Q3'], o.d['2025Q3']), rows = M.filter(m => T.some(o => v(o, m) != null)), cur = rows.find(m => m[0] === by) || rows[0], S = [...T].sort((a, b) => (v(b, cur) ?? -1e12) - (v(a, cur) ?? -1e12));
  return <article className="p1 twin"><h2>같은 업종끼리 견주기</h2><p className="lead">2026년 3분기 석 달. 왼쪽 항목을 누르면 그 항목이 큰 회사부터 서요.</p>
    <table className="col peer"><colgroup><col style={{width: 170}} />{S.map(o => <col key={o.x} />)}</colgroup><thead><tr><th aria-label="항목" />{S.map(o => <th key={o.x} className={o.x === t ? 'me' : ''}><button type="button" onClick={() => o.x !== t && go(o.x)}><b>{o.n}</b></button></th>)}</tr></thead>
      <tbody>{rows.map(m => <tr key={m[0]}><th scope="row"><button type="button" aria-pressed={cur === m} onClick={() => setBy(m[0])}>{m[1]}</button></th>{S.map(o => <td key={o.x} className={o.x === t ? 'me' : ''}>{say(v(o, m), m[2])}</td>)}</tr>)}</tbody></table>{cur[3] && <p className="tno">{cur[1]}: {cur[3]}</p>}{D.kind === '은행' && <p className="tno">순이익은 자회사의 다른 주주 몫까지 더한 숫자예요. 그래서 회사가 발표한 순이익이나 ROE와 조금 달라요.</p>}</article>;
}
