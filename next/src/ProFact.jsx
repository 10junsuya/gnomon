// Pro 회사 화면: 사업보고서에서 읽은 생산과 매입 (제품 탭), 사 오는 곳과 파는 곳 (거래 상대 탭). 자료는 tools/profact.py
import {Art} from './CoParts';
import {useEffect, useState} from 'react';

export function useFact(t, on) {
  const [f, setF] = useState(null);
  useEffect(() => { if (!on) return; let live = true; const done = () => live && setF({t, d: window.PROFACT?.[t] || {}}); if (window.PROFACT?.[t]) { done(); return; } const s = document.createElement('script'); s.src = `./fact/${t}.js`; s.onload = done; s.onerror = done; document.head.append(s); return () => { live = false; }; }, [t, on]);
  return f?.t === t ? f.d : null;
}
export const n0 = v => (v == null ? '' : v >= 1000 || Number.isInteger(v) ? Math.round(v).toLocaleString('ko-KR') : v.toLocaleString('ko-KR', {maximumFractionDigits: 2}));
export const won = v => (v >= 1e4 ? `${Math.floor(v / 1e4)}조 ${Math.round(v % 1e4).toLocaleString('ko-KR')}억` : v >= 10 ? `${Math.round(v).toLocaleString('ko-KR')}억` : v >= 0.01 ? `${+v.toFixed(v >= 1 ? 1 : 2)}억` : `${Math.round(v * 1e4)}만`);
export const pc = v => `${v.toFixed(1)}%`;
/* 가동률: 회사가 적은 것이 먼저, 없으면 실적 ÷ 능력 */
export const rateOf = (r, y) => { if (r.rate[y] != null) return [r.rate[y], 0]; if (r.nr) return null; const a = r.out[y], b = r.cap[y]; if (a == null || !b) return null; const v = a / b * 100; if (Object.keys(r.rate).some(q => r.cap[q] && r.out[q] != null && Math.abs(r.out[q] / r.cap[q] * 100 - r.rate[q]) > 3)) return null;   /* 회사가 다른 방법(가동 시간)으로 재는 줄은 섞어 셈하지 않는다 */ return v >= 1 && v <= 160 ? [v, 1] : null; };
const file = f => `https://dart.fss.or.kr/dsaf001/main.do?rcpNo=${f.r}`;
export const File = ({f}) => <a className="open" href={file(f)} target="_blank" rel="noopener noreferrer">{f.y}년 사업보고서 열기</a>;
const Bold = ({t, hit}) => { const i = hit ? t.indexOf(hit) : -1; return i < 0 ? t : <>{t.slice(0, i)}<b>{hit}</b>{t.slice(i + hit.length)}</>; };
export const Quote = ({q, hit}) => <div className="oline"><blockquote>{q.split(' | ').map((c, i) => <span key={i}><Bold t={c} hit={hit} /></span>)}</blockquote></div>;
/* 비중의 분모. 보고서의 합계와 한 해 매출을 견줘 가린 것 (tools/prodenom.py) */
const BASE = {전체: ['', '회사 전체 매출 가운데'], 본사: ['본사 기준', '본사 매출 가운데'], 일부: ['부문 기준', '한 부문이나 자회사 매출 가운데'], 모름: ['기준 모름', '비중']};
/* 표에 적힌 합계보다 적게 읽은 표 */
export const partOf = (f, k) => { const a = f?.part?.[k]; if (!a?.length) return ''; const v = a.map(x => x[1]).filter(x => x != null); return a.length > 1 ? `표 ${a.length}개는 일부만 읽었어요. 전체는 보고서에서 확인하세요.` : v.length ? `이 표는 적힌 합계의 ${Math.round(v[0])}%만 읽었어요. 전체는 보고서에서 확인하세요.` : '이 표는 일부만 읽었어요. 전체는 보고서에서 확인하세요.'; };
/* 비중을 더해도 100%에 못 미치는 표: 회사가 큰 것만 적은 것. 못 읽은 줄이 있으면 위의 말(partOf)이 먼저 */
export const shareSum = f => { const B = f?.buy || []; if (!B.length || f.part?.buy || B.some(b => b.p == null)) return ''; const v = B.reduce((s, b) => s + b.p, 0); return v >= 3 && v < 90 ? `보고서에 적힌 비중을 더하면 ${Math.round(v)}%예요. 나머지는 회사가 이름을 적지 않았어요.` : ''; };
const group = (a, k) => { const m = new Map(); a.forEach((r, i) => { const g = k(r); if (!m.has(g)) m.set(g, []); m.get(g).push([r, i]); }); return [...m].sort((a, b) => !!a[0] - !!b[0]); };   /* 묶음 이름이 없는 줄이 앞 묶음에 붙어 보이지 않게 맨 위로 */

/* 노몬 회사 페이지가 있는 곳의 제품 그림. 누르면 옆에 설명 */
const goodsOf = c => (c?.cats || []).flatMap(g => g.items.filter(x => x.art && x.art !== 'none').map(x => ({...x, g: g.k})));
export function FactGoods({c, sel, setSel}) {
  const a = goodsOf(c); if (!a.length) return null;
  return <section className="gds"><h2>파는 것 {a.length}가지</h2><ul>{a.map((x, i) => <li key={x.name}><button type="button" aria-pressed={sel.k === 'p' && sel.i === i} onClick={() => setSel({k: 'p', i})}><Art c={c} k={x.art} /><b>{x.name}</b>{x.tag && <span>{x.tag}</span>}</button></li>)}</ul></section>;
}
export function GoodsSide({c, i}) {
  const x = goodsOf(c)[i]; if (!x) return null;
  return <div className="tsrc gdx"><h2>{x.name}</h2><p className="chw">{x.g}</p><Art c={c} k={x.art} /><p className="gl">{x.one}</p><p>{x.body}</p><dl>{(x.specs || []).map(([a, b]) => <div key={a}><dt>{a}</dt><dd>{b}</dd></div>)}</dl><p className="tno">{c.asof} 기준으로 정리한 노몬 회사 페이지의 내용이에요.</p></div>;
}

export function FactMid({f, sel, setSel, bare}) {
  const [more, setMore] = useState({});
  const Y = [f.y, f.y - 1, f.y - 2].map(String), M = f.make || [], B = f.buy || [], N = 14;
  const yOut = Y.filter(y => M.some(r => r.out[y] != null)), yRate = Y.filter(y => M.some(r => rateOf(r, y))), yCap = yOut.length ? Y.slice(0, 1).filter(y => M.some(r => r.cap[y] != null)) : Y.filter(y => M.some(r => r.cap[y] != null));
  const on = (k, i) => sel.k === k && sel.i === i, pick = (k, i) => ({onClick: () => setSel({k, i}), className: on(k, i) ? 'on' : ''});
  const cut = (a, k) => (more[k] || a.length <= N + 3 ? a : a.slice(0, N)), Rest = ({a, k}) => a.length > N + 3 && !more[k] && <button type="button" className="fmore" onClick={() => setMore(o => ({...o, [k]: 1}))}>나머지 {a.length - N}줄 보기</button>;
  const head = t => (t.includes(' > ') ? t.split(' > ')[0] : ''), tail = t => (t.includes(' > ') ? t.split(' > ').slice(1).join(', ') : t), sup = B.some(b => b.s.length), amt = B.some(b => b.a != null || b.a0 != null);
  const S = f.sale || [];
  if (!M.length && !B.length && !S.length) return bare ? <p className="fno">사업보고서에서 공장이나 원재료 표는 찾지 못했어요.</p> : <p className="tnone">{f.y ? `이 회사의 ${f.y}년 사업보고서에서` : '이 회사는 받아 둔 사업보고서가 없어서'} 생산이나 원재료 표를 읽지 못했어요.</p>;
  return <div className="fx">
    {S.length > 0 && <section><h2>제품별 매출 <small>{f.y}년 사업보고서</small></h2>
      {S.map((t, k) => <table key={k} className="ft b"><thead><tr><th>제품</th><th>매출</th><th>비중</th></tr></thead><tbody>{t.r.map((r, i) => <tr key={i} title={r[3]}><th scope="row">{r[0]}</th><td>{won(r[1])}</td><td>{pc(r[2])}</td></tr>)}<tr><th scope="row">모두</th><td>{won(t.t)}</td><td /></tr></tbody></table>)}
      <p className="fno">AI 두 개가 같게 읽고 합계까지 맞은 표만 보여 줘요.{S[0].b ? '' : ' 회사 전체 매출과는 다를 수 있어요.'}</p></section>}
    {M.length > 0 && <section><h2>공장과 생산 <small>{f.y}년 사업보고서</small></h2>
      <table className="ft"><thead><tr><th rowSpan="2">공장이나 품목</th><th rowSpan="2" className="u">단위</th>{yCap.length > 0 && <th colSpan={yCap.length} className="s sp">생산능력</th>}{yOut.length > 0 && <th colSpan={yOut.length} className="s sp">생산실적</th>}{yRate.length > 0 && <th colSpan={yRate.length} className="s sp">가동률</th>}</tr>
        <tr>{[yCap, yOut, yRate].map((a, i) => a.map((y, j) => <th key={i + y} className={j ? '' : 's'}>{y}</th>))}</tr></thead>
        <tbody>{group(cut(M, 'm'), r => head(r.t)).map(([g, a]) => [g && <tr key={g} className="g"><th colSpan="9">{g}</th></tr>, ...a.map(([r, i]) => <tr key={i} {...pick('m', i)}><th scope="row"><button type="button" aria-pressed={on('m', i)}>{tail(r.t)}</button></th><td className="u">{/\([^)]*$/.test(r.u || '') ? r.u.replace(/\([^)]*$/, '') : r.u}</td>
          {yCap.map((y, j) => <td key={'c' + y} className={j ? '' : 's'}>{n0(r.cap[y])}</td>)}{yOut.map((y, j) => <td key={'o' + y} className={j ? '' : 's'}>{n0(r.out[y])}</td>)}{yRate.map((y, j) => { const v = rateOf(r, y); return <td key={'r' + y} className={(j ? '' : 's') + (v?.[1] ? ' my' : '')}>{v ? pc(v[0]) : ''}</td>; })}</tr>)])}</tbody></table>
      <Rest a={M} k="m" />{partOf(f, 'make') && <p className="fno">{partOf(f, 'make')}</p>}{M.some(r => Y.some(y => rateOf(r, y)?.[1])) && <p className="fno">기울인 가동률은 노몬이 실적 ÷ 능력으로 셈한 거예요. 회사가 적은 가동률과 다를 수 있어요.</p>}</section>}
    {B.length > 0 && <section><h2>원재료 <small>{f.y}년 사업보고서</small></h2>
      <table className="ft b"><thead><tr><th>재료</th><th className="t">어디에 쓰나</th>{amt && <th>산 금액</th>}<th>비중</th>{sup && <th className="t">매입처</th>}</tr></thead>
        <tbody>{group(cut(B, 'b'), r => r.g).map(([g, a]) => [g && <tr key={g} className="g"><th colSpan="5">{g}</th></tr>, ...a.map(([r, i]) => <tr key={i} {...pick('b', i)}><th scope="row"><button type="button" aria-pressed={on('b', i)}>{r.i}</button></th><td className="t">{r.use || r.k}</td>
          {amt && <td>{r.a != null ? won(r.a) : r.a0 != null ? `${n0(r.a0)}${r.u ? ' ' + r.u : ''}` : ''}</td>}<td>{r.p != null ? pc(r.p) : ''}</td>{sup && <td className="t">{r.s.map(x => x[0]).join(', ')}</td>}</tr>)])}</tbody></table>
      <Rest a={B} k="b" />{(partOf(f, 'buy') || shareSum(f)) && <p className="fno">{partOf(f, 'buy') || shareSum(f)}</p>}{!sup && <p className="fno">보고서에서 매입처 이름은 찾지 못했어요.</p>}</section>}
  </div>;
}

export function FactSide({f, sel, go}) {
  const m = sel.k === 'm' ? f.make?.[sel.i] : null, b = sel.k === 'b' ? f.buy?.[sel.i] : null, Y = [f.y, f.y - 1, f.y - 2].map(String);
  if (!m && !b) return <div className="tsrc"><p className="tno">그림이나 줄을 누르면 자세한 내용을 여기에 보여 줘요.</p>{f.r && <File f={f} />}</div>;
  if (m) {
    const y = Y.find(q => rateOf(m, q) || m.out[q] != null || m.cap[q] != null), v = rateOf(m, y), a = m.out[y], c = m.cap[y], u = m.u ? ' ' + m.u.replace(/\([^)]*$/, '') : '';
    return <div className="tsrc"><h2>{m.t.split(' > ').join(', ')}</h2><p className="big">{v ? pc(v[0]) : n0(a ?? c)}<small>{v ? `${y}년 가동률` : `${u} ${y}년 ${a != null ? '생산실적' : '생산능력'}`}</small></p>
      {(a != null || c != null) && <dl><dt>생산능력</dt><dd>{c != null ? n0(c) + u : '찾지 못함'}</dd><dt>생산실적</dt><dd>{a != null ? n0(a) + u : '찾지 못함'}</dd></dl>}
      {a != null && c > 0 && v && <><h3>산식</h3><p className="how">생산실적 ÷ 생산능력</p><p className="how num">{n0(a)} ÷ {n0(c)} = {pc(a / c * 100)}</p>{!v[1] && Math.abs(a / c * 100 - v[0]) > 1 && !m.h && <p className="tno">회사가 적은 {pc(v[0])}와 달라요. 회사는 다른 방법으로 셈했을 수 있어요.</p>}{v[1] ? <p className="tno">이 줄에서는 회사가 적은 가동률을 찾지 못해 노몬이 셈했어요.</p> : null}</>}
      {m.h && <><h3>회사의 산식</h3><p className="how">실제 가동 시간 ÷ 가동할 수 있는 시간</p><p className="how num">{n0(m.h[0])} ÷ {n0(m.h[1])} = {pc(m.h[0] / m.h[1] * 100)}</p></>}
      <p className="tno">가동률을 재는 법은 회사마다 달라요. 시간으로 재는 곳도, 개수로 재는 곳도 있어요.</p><h3>원문</h3>{m.q.map((q, i) => <Quote key={i} q={q} />)}<File f={f} /></div>;
  }
  return <div className="tsrc"><h2>{b.i}</h2><p className="big">{b.a != null ? won(b.a) + ' 원' : b.p != null ? pc(b.p) : b.a0 != null ? n0(b.a0) : ''}<small>{b.a != null ? `${f.y}년에 산 금액` : b.p != null ? '비중' : ''}</small></p>
    <dl>{b.p != null && <><dt>비중</dt><dd>{pc(b.p)}</dd></>}{b.use && <><dt>쓰는 곳</dt><dd>{b.use}</dd></>}{b.k && <><dt>종류</dt><dd>{b.k}</dd></>}</dl>{b.p != null && <p className="tno">비중은 회사 전체가 아니라 사업부 안의 몫일 수 있어요.</p>}{b.x && <p className="tno">보고서의 단위가 이상해서 금액은 보이지 않게 했어요.</p>}
    {b.s.length > 0 && <><h3>매입처</h3><ul className="fs">{b.s.map(([n, c]) => <li key={n}>{c && window.PROKR?.co[c] ? <button type="button" className="open" onClick={() => go(c)}>{n}</button> : n}</li>)}</ul></>}
    <h3>원문</h3><Quote q={b.q} /><File f={f} /></div>;
}

/* 거래 상대: 여섯 곳에 쓰던 모양(ChainGen)에 맞춘다 */
const NOW8 = '20261224';
export function chainFact(f) {
  if (!f?.r) return null; const S = new Map(), sum = a => a.reduce((x, y) => x + y, 0);
  (f.buy || []).forEach(b => b.s.forEach(([n, c]) => { if (!S.has(n)) S.set(n, {n, t: c, w: [], q: []}); const s = S.get(n); if (!s.w.includes(b.i)) s.w.push(b.i); s.q.push(['r', b.q, b.a, b.s.length, b.m]); }));
  const up = [...S.values()].map(s => { const one = s.q.every(q => q[2] != null && q[3] === 1), v = one ? sum(s.q.map(q => q[2])) : 0, many = one && s.q.some(q => q[4]); return {many, tag: many ? '다른 곳까지 합친 금액' : '', n: s.n, t: s.t, what: s.w.slice(0, 3).join(', '), amt: v ? won(v) : '', v, q: s.q}; }).sort((a, b) => !!a.many - !!b.many || b.v - a.v);
  const dn = (f.cust || []).map(([n, c, r, d, b]) => { const pr = r.find(x => x[1] != null), p = pr?.[1], den = p != null ? pr[3] || '모름' : '', many = !!pr?.[4], v = sum(d.map(x => (x[1] || 0) / 1e8)); const sb = [...new Set(d.map(x => x[5]).filter(Boolean))]; return {n, t: c, v, p, den, many, tag: p == null ? '' : [many && '여러 곳 합', BASE[den]?.[0]].filter(Boolean).join(', '), sub: sb.length ? sb[0] + (sb.length > 1 ? ` 등 ${sb.length}곳` : '') : '', what: ((n1, L) => (p == null && L.length > 1 ? `공급계약 ${L.length}건 합${L.some(x => x[3] && x[3] < NOW8) ? ', 이미 끝난 계약도 든 금액' : ''}. 가장 큰 것은 ${n1 || '이름을 밝히지 않은 계약'} ${won(Math.max(...L.map(x => x[1])) / 1e8)}` : n1))(((p == null && d.length > 1 ? [...d].sort((x, y) => (y[1] || 0) - (x[1] || 0))[0]?.[0] : d[0]?.[0]) || r.find(x => x[0])?.[0] || b[0]?.[0] || '').replace(/ ?체결(?:의 ?건)?$/, ''), d.filter(x => x[1])), nd: p == null ? d.filter(x => x[1]).length : 0, amt: p != null ? pc(p) : v ? won(v) : '', q: [...r.map(x => ['r', x[2]]), ...d.map(x => ['d', ...x]), ...b.map(x => ['b', x[1]])], two: (r.length > 0) + (d.length > 0) + (b.length > 0) > 1};
  }).sort((a, b) => (b.p || 0) - (a.p || 0) || b.v - a.v);
  const g = [['계약 공시가 있는 곳', dn.filter(x => x.q.some(q => q[0] === 'd'))], ['사업보고서에 적힌 곳', dn.filter(x => !x.q.some(q => q[0] === 'd') && x.q.some(q => q[0] === 'r'))], ['상대 회사가 적은 곳', dn.filter(x => x.q.every(q => q[0] === 'b'))]].filter(x => x[1].length);
  return up.length || dn.length ? {up, g} : null;
}
/* 밖에 둬야 누를 때마다 새로 그려지며 초점을 잃지 않는다 */
const Col = ({n, t, s, g, none, sel, setSel}) => <section><h2>{t}<small>{s}</small></h2>{g.length ? g.map(([h, a]) => <div key={h}>{h && <h3>{h}</h3>}<ul>{a.map(r => <li key={r.n}><button type="button" aria-pressed={sel === `${n}|${r.n}`} onClick={() => setSel(`${n}|${r.n}`)}><b>{r.n}{r.two && <em>두 곳에서 확인</em>}</b><span className="amt">{r.amt}</span><span className="wh">{[r.what, r.tag].filter(Boolean).join(', ')}{r.sub && <i>{r.sub} 계약</i>}</span></button></li>)}</ul></div>) : <p className="tnone">{none}</p>}</section>;
export function FactChain({c, sel, setSel}) {
  const on = {sel, setSel};
  return <div className="ch"><Col {...on} n={0} t="매입처" s="금액은 한 해에 산 돈" g={c.up.length ? [['', c.up]] : []} none="보고서에서 매입처 이름을 찾지 못했어요." /><Col {...on} n={1} t="고객사" s={`금액은 공시된 계약, %는 매출에서 차지하는 비중${c.g.some(q => q[1].some(r => r.sub)) ? '. 자회사 계약도 들어 있어요' : ''}`} g={c.g} none="보고서와 계약 공시에서 고객사 이름을 찾지 못했어요." /></div>;
}
export const chainPick = (c, sel) => { const [n, ...x] = (sel || '').split('|'); return (n === '1' ? c.g.flatMap(q => q[1]) : c.up).find(r => r.n === x.join('|')); };
export function FactChainSide({f, c, sel, go, see}) {
  const r = chainPick(c, sel), out = sel?.[0] === '1'; if (!r) return <div className="tsrc"><p className="tno">상대를 누르면 어디에 그렇게 적혀 있는지 보여 줘요.</p><File f={f} /></div>;
  const day = d => `${d.slice(0, 4)}.${d.slice(4, 6)}.${d.slice(6)}`, D = r.q.filter(q => q[0] === 'd'), R = r.q.filter(q => q[0] === 'r'), B = r.q.filter(q => q[0] === 'b');
  return <div className="tsrc"><h2>{r.n}{out ? '에 파는 것' : '에서 사 오는 것'}</h2>{(r.amt || r.what) && <p className={r.amt ? 'big' : 'big nm'}>{r.amt || r.what}{r.amt && <small>{out ? (r.p != null ? BASE[r.den]?.[1] || '비중' : `계약 ${D.length}건 합`) : r.many ? `${f.y}년에 여러 곳에서 산 금액` : `${f.y}년에 산 금액`}</small>}</p>}{r.amt && r.what && <p className="chw">{r.what}</p>}{r.many && <p className="tno">{r.n} 한 곳이 아니라 여러 곳을 합친 {out ? '비중' : '금액'}이에요.</p>}{r.den === '모름' && <p className="tno">무엇에 견준 비중인지 보고서에서 찾지 못했어요.</p>}
    {D.length > 0 && <><h3>계약 공시</h3><ul className="fc">{D.slice(0, 12).map(([, w, a, d, e, no, sb]) => <li key={no}><a href={`https://dart.fss.or.kr/dsaf001/main.do?rcpNo=${no}`} target="_blank" rel="noopener noreferrer">{w || '이름을 밝히지 않은 계약'}</a><b>{a ? won(a / 1e8) : '금액 비공개'}</b><span>{day(d)}{e && e.length === 8 ? `, ${day(e)}까지` : ''}{sb && `, 자회사 ${sb}의 계약`}</span></li>)}</ul>{D.length > 12 && <p className="tno">새로 나온 순서로 12건만 보여요. 합계에는 {D.length}건이 모두 들어 있어요.</p>}</>}
    {R.length > 0 && <><h3>{out ? '이 회사 사업보고서' : '원문'}</h3>{R.slice(0, 3).map((q, i) => <Quote key={i} q={q[1]} hit={r.n} />)}<File f={f} /></>}
    {B.length > 0 && <><h3>{r.n} 사업보고서에 적힌 것</h3>{B.map((q, i) => <Quote key={i} q={q[1]} />)}<p className="tno">상대 회사가 이 회사에서 사 온다고 적었어요.</p></>}
    {r.t && window.PROKR?.co[r.t] && <p><button type="button" className="open" onClick={() => see(r.t)}>{r.n} 잠깐 보기</button> <button type="button" className="open" onClick={() => go(r.t)}>이 회사로 가기</button></p>}</div>;
}
