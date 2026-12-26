// Pro 회사 화면: 사업보고서에서 읽은 생산과 매입 (제품 탭), 사 오는 곳과 파는 곳 (거래 상대 탭). 자료는 tools/profact.py
import {noneSay} from './pronote.js';
import {Art} from './CoParts';
import {useEffect, useState} from 'react';

export function useFact(t, on) {
  const [f, setF] = useState(null);
  useEffect(() => { if (!on) return; let live = true; const done = () => live && setF({t, d: window.PROFACT?.[t] || {}}); if (window.PROFACT?.[t]) { done(); return; } const s = document.createElement('script'); s.src = `./fact/${t}.js`; s.onload = done; s.onerror = done; document.head.append(s); return () => { live = false; }; }, [t, on]);
  return f?.t === t ? f.d : null;
}
export const n0 = v => (v == null ? '' : v >= 1000 || Number.isInteger(v) ? Math.round(v).toLocaleString('ko-KR') : v.toLocaleString('ko-KR', {maximumFractionDigits: 2}));
export const won = v => (v >= 1e4 ? `${Math.floor(v / 1e4)}조 ${Math.round(v % 1e4).toLocaleString('ko-KR')}억` : v >= 10 ? `${Math.round(v).toLocaleString('ko-KR')}억` : v >= 0.01 ? `${+v.toFixed(v >= 1 ? 1 : 2)}억` : `${Math.round(v * 1e4)}만`);
/* 달러 따위로 적은 금액: 1,335,385 천USD → 13억 3,539만 달러 */
export const fx0 = (a, u) => { const m = /^(천|백만|만|억)?(US\$|USD|미?달러|EUR|유로|JPY|엔)$/.exec(u || ''); if (!m || !a) return `${n0(a)}${u ? ' ' + u : ''}`; const v = a * ({천: 1e3, 백만: 1e6, 만: 1e4, 억: 1e8}[m[1]] || 1), e = Math.floor(v / 1e8), k = Math.round((v % 1e8) / 1e4), w = /EUR|유로/.test(m[2]) ? '유로' : /JPY|엔/.test(m[2]) ? '엔' : '달러'; return `${[e && `${e.toLocaleString('ko-KR')}억`, k && `${k.toLocaleString('ko-KR')}만`].filter(Boolean).join(' ') || Math.round(v).toLocaleString('ko-KR')} ${w}`; };
export const pc = v => `${v.toFixed(1)}%`;
/* 원재료의 비중은 표에 따라 회사 전체, 사업부, 갈래(원재료, 포장재료) 안의 몫이다 (tools/profact.py within) */
const inOf = b => (b.pb && b.pb !== '전체' ? `${(t => (t.length > 26 ? t.slice(0, 24) + '…' : t))(b.pb.length > 26 ? b.pb.split(', ').at(-1) : b.pb)} 안에서` : '');
/* 가동률: 회사가 적은 것이 먼저, 없으면 실적 ÷ 능력 */
export const rateOf = (r, y) => (r.gl ? null : rate0(r, y));   /* gl: 사업계획이나 목표를 능력으로 적은 줄. %는 가동률이 아니라 계획을 채운 정도 */
const rate0 = (r, y) => { if (r.rate[y] != null) return [r.rate[y], 0]; if (r.nr) return null; const a = r.out[y], b = r.cap[y]; if (a == null || !b) return null; const v = a / b * 100; if (Object.keys(r.rate).some(q => r.cap[q] && r.out[q] != null && Math.abs(r.out[q] / r.cap[q] * 100 - r.rate[q]) > 3)) return null;   /* 회사가 다른 방법(가동 시간)으로 재는 줄은 섞어 셈하지 않는다 */ return v >= 1 && v <= 160 ? [v, 1] : null; };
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

const hid = i => (/^(?:국내 ?|해외 ?|주요 ?)?(?:매입처|거래처|업체)? ?[A-Z] ?(?:사|社|업체)$/.test(i) ? `${i}에서 산 것 (무엇인지는 안 적음)` : i.replace(/, ([A-Z] ?(?:사|社|업체))$/, ' ($1에서 산 것)'));   // 매입처 이름만 가려 적은 줄이 재료 이름처럼 보이지 않게
const PER = T => !T?.m ? '올해 1~9월' : T.m[0] < 2026 ? `지난해 ${T.m[1]}월부터 올해 9월` : `올해 ${T.m[1]}~9월`, RP = T => T?.rp || '3분기보고서';   // 12월에 끝나지 않는 회사는 기간과 보고서 이름이 달라요
/* 부문별 매출: 사업보고서의 생산, 매출 표가 회사의 일부만 담을 때 큰 그림부터 보여 줘요 (tools/prodiv.py) */
function Div({V, on, pick}) {
  const R = [...V.r.keys()].sort((a, b) => V.r[b][1] - V.r[a][1]), s = V.r.reduce((a, r) => a + r[1], 0), m = V.miss && V.r.find(r => r[0] === V.miss);
  return <section><h2>부문별 매출 <small>{PER(V)}, {RP(V)}</small></h2>
    <table className="ft b"><thead><tr><th>부문</th><th>매출</th><th>비중</th></tr></thead><tbody>{R.map(i => <tr key={i} {...pick('v', i)}><th scope="row"><button type="button" aria-pressed={on('v', i)}>{V.r[i][0]}</button></th><td>{won(V.r[i][1])}</td><td>{pc(V.r[i][1] / s * 100)}</td></tr>)}</tbody></table>
    {V.x && <p className="fno">부문끼리 사고판 것을 빼기 전 값이라, 더하면 회사 매출({won(V.t)})보다 커요. 비중은 부문을 모두 더한 값으로 나눴어요.</p>}{m && <p className="fno">가장 큰 부문인 {V.miss}({pc(m[1] / s * 100)})는 아래 생산 표에 그 이름이 없어요. 표가 회사의 일부만 담았을 수 있으니 원문에서 확인하세요.</p>}</section>;
}

/* 공장이 없는 회사: 생산 대신 무엇을 팔아 버나. 보고서의 제품별 매출 표 (tools/prosale.py) */
const soldNo = Z => (Z.k == null ? '회사 전체 매출과는 맞춰 보지 못한 표예요.' : Math.abs(Z.k - 1) < 0.012 ? '' : Z.k < 0.7 ? `일부만 읽었어요. 회사 전체 매출의 ${Math.round(100 - Z.k * 100)}%는 이 표에 없어요. 한 사업이나 본사만 적은 표일 수 있어요.` : Z.k < 1 ? `이 표의 합계는 회사 전체 매출의 ${Math.round(Z.k * 100)}%예요. 한 사업이나 본사만 적은 표일 수 있어요.` : '이 표의 합계는 회사 매출보다 커요. 회사끼리 사고판 것을 빼기 전이거나 다른 기준으로 적은 표일 수 있어요.');
const wonS = v => (v < 0 ? '−' + won(-v) : v === 0 ? '0' : won(v));
function Sold({f, Z, on, pick, cut, Rest}) {
  const R = Z.r, P1 = Z.t1 != null && R.some(r => r[5] != null), kd = R.some(r => r[2]), n = 3 + P1 + kd, no = soldNo(Z), few = Z.k != null && Z.k < 0.7; let g0 = '';
  return <section><h2>{few ? '일부 사업이 판 것' : '무엇을 팔아 버나'} <small>{f.y}년 사업보고서</small></h2>{few && <p className="fno">{no}</p>}
    <table className="ft b"><thead><tr><th>제품이나 서비스</th>{kd && <th className="t">갈래</th>}<th>매출</th><th>비중</th>{P1 && <th>{f.y - 1}년</th>}</tr></thead>
      <tbody>{cut(R, 's').map((r, i) => { const h = r[0] !== g0 && (r[0] || '그 밖'); g0 = r[0]; return [h && <tr key={'g' + i} className="g"><th colSpan={n}>{h}</th></tr>, <tr key={i} {...pick('s', i)}><th scope="row"><button type="button" className="l2" aria-pressed={on('s', i)}>{r[1]}</button></th>{kd && <td className="t">{r[2]}</td>}<td>{wonS(r[3])}</td><td>{pc(r[4]).replace('-', '−')}</td>{P1 && <td>{r[5] == null ? '' : wonS(r[5])}</td>}</tr>]; })}
        {R.length > 1 && <tr><th scope="row">모두</th>{kd && <td />}<td>{won(Z.t)}</td><td />{P1 && <td>{won(Z.t1)}</td>}</tr>}</tbody></table>
    <Rest a={R} k="s" />{no && !few && <p className="fno">{no}</p>}</section>;
}

export function FactMid({f, sel, setSel, bare}) {
  const [more, setMore] = useState({});
  const Y = [f.y, f.y - 1, f.y - 2].map(String), M = f.make || [], B = f.buy || [], N = 14;
  const yOut = Y.filter(y => M.some(r => r.out[y] != null)), yRate = Y.filter(y => M.some(r => rate0(r, y))), gl = M.filter(r => r.gl).length, RT = gl === M.length ? '목표 달성률' : '가동률', q3 = M.some(r => r.q3), yCap = yOut.length ? Y.slice(0, 1).filter(y => M.some(r => r.cap[y] != null)) : Y.filter(y => M.some(r => r.cap[y] != null));
  const on = (k, i) => sel.k === k && sel.i === i, pick = (k, i) => ({onClick: () => setSel({k, i}), className: on(k, i) ? 'on' : ''});
  const cut = (a, k) => (more[k] || a.length <= N + 3 ? a : a.slice(0, N)), Rest = ({a, k}) => a.length > N + 3 && !more[k] && <button type="button" className="fmore" onClick={() => setMore(o => ({...o, [k]: 1}))}>나머지 {a.length - N}줄 보기</button>;
  const head = t => (t.includes(' > ') ? t.split(' > ')[0] : ''), tail = t => (t.includes(' > ') ? t.split(' > ').slice(1).join(', ') : t), sup = B.some(b => b.s.length || b.own), amt = B.some(b => b.a != null || b.a0 != null);
  const S = f.sale || [], Z = !S.length ? f.sold : null, G9 = !M.length ? f.way : null;
  if (!M.length && !B.length && !S.length && !Z && !G9 && !f.div) return bare ? <p className="fno">사업보고서에서 공장이나 원재료 표는 찾지 못했어요.</p> : <p className="tnone">{f.y ? `이 회사의 ${f.y}년 사업보고서에서 생산, 원재료, 제품별 매출 표를 찾지 못했어요.` : '이 회사는 받아 둔 사업보고서가 없어요.'}</p>;
  return <div className="fx">
    {f.div && <Div V={f.div} on={on} pick={pick} />}{Z && <Sold f={f} Z={Z} on={on} pick={pick} cut={cut} Rest={Rest} />}{G9 && <section><h2>판매 경로 <small>{f.y}년 사업보고서</small></h2>{G9.map((q, i) => (q.includes(' | ') ? <Quote key={i} q={q} /> : <p key={i} className="fno">{q}</p>))}</section>}
    {S.length > 0 && <section><h2>제품별 매출 <small>{f.y}년 사업보고서</small></h2>
      {S.map((t, k) => <table key={k} className="ft b"><thead><tr><th>제품</th><th>매출</th><th>비중</th></tr></thead><tbody>{t.r.map((r, i) => <tr key={i} title={r[3]}><th scope="row">{r[0]}</th><td>{won(r[1])}</td><td>{pc(r[2])}</td></tr>)}<tr><th scope="row">모두</th><td>{won(t.t)}</td><td /></tr></tbody></table>)}
      <p className="fno">AI 두 개가 같게 읽고 합계까지 맞은 표만 보여 줘요.{S[0].b ? '' : ' 회사 전체 매출과는 다를 수 있어요.'}</p></section>}
    {M.length > 0 && <section><h2>공장과 생산 <small>{f.y}년 사업보고서{q3 && `, 1~9월은 ${f.y + 1}년 3분기보고서`}</small></h2>{f.n9o && <p className="fno">{f.y + 1}년 3분기보고서에는 {f.y}년 표가 그대로 실려 있어요. 그래서 {f.y + 1}년 가동률은 비워 뒀어요.</p>}
      <table className={'ft' + (yCap.length + yOut.length + yRate.length + q3 > 6 ? ' wide' : '')}><thead><tr><th rowSpan="2">공장이나 품목</th><th rowSpan="2" className="u">단위</th>{yCap.length > 0 && <th colSpan={yCap.length} className="s sp">생산능력</th>}{yOut.length > 0 && <th colSpan={yOut.length} className="s sp">생산실적</th>}{yRate.length + q3 > 0 && <th colSpan={yRate.length + q3} className="s sp">{RT}</th>}</tr>
        <tr>{[yCap, yOut, yRate].map((a, i) => a.map((y, j) => <th key={i + y} className={j || (i === 2 && q3) ? '' : 's'}>{y}</th>)).flatMap((x, i) => (i === 2 && q3 ? [<th key="q3" className="s">{f.y + 1} 1~9월</th>, ...x] : x))}</tr></thead>
        <tbody>{group(cut(M, 'm'), r => head(r.t)).map(([g, a]) => [g && <tr key={g} className="g"><th colSpan={2 + yCap.length + yOut.length + yRate.length + q3}>{g}</th></tr>, ...a.map(([r, i]) => <tr key={i} {...pick('m', i)}><th scope="row"><button type="button" className="l2" title={tail(r.t).length > 40 ? tail(r.t) : undefined} aria-pressed={on('m', i)}>{tail(r.t)}</button></th><td className={'u' + ((r.u || '').length > 7 ? ' w' : '')}>{/\([^)]*$/.test(r.u || '') ? r.u.replace(/\([^)]*$/, '') : r.u}</td>
          {yCap.map((y, j) => <td key={'c' + y} className={j ? '' : 's'}>{n0(r.cap[y])}</td>)}{yOut.map((y, j) => <td key={'o' + y} className={j ? '' : 's'}>{n0(r.out[y])}</td>)}{q3 && <td className="s">{r.q3 ? pc(r.q3[0]) : ''}</td>}{yRate.map((y, j) => { const v = rate0(r, y); return <td key={'r' + y} className={(j || q3 ? '' : 's') + (v?.[1] ? ' my' : '')}>{v ? pc(v[0]) : ''}</td>; })}</tr>)])}</tbody></table>
      <Rest a={M} k="m" />{M.some(r => !r.u && [r.cap, r.out].some(o => Object.values(o).some(v => v != null))) && <p className="fno">단위가 빈 줄은 보고서에서 단위를 찾지 못했어요. 물량인지 금액인지 원문에서 확인하세요.</p>}{gl > 0 && <p className="fno">{gl < M.length ? `${M.filter(r => r.gl).slice(0, 2).map(r => tail(r.t)).join(', ')}${gl > 2 ? ` 등 ${gl}줄` : ''}은 ` : '이 회사는 '}사업계획이나 목표를 생산능력으로 적었어요. 그래서 %는 공장 가동률이 아니라 목표를 채운 정도예요.</p>}{partOf(f, 'make') && <p className="fno">{partOf(f, 'make')}</p>}{M.some(r => Y.some(y => rate0(r, y)?.[1])) && <p className="fno">기울인 {RT === '가동률' ? '가동률' : '%'}은 노몬이 실적 ÷ 능력으로 셈한 거예요. 회사가 적은 가동률과 다를 수 있어요.</p>}</section>}
    {B.length > 0 && <section><h2>원재료 <small>{f.y}년 사업보고서</small></h2>
      <table className="ft b"><thead><tr><th>재료</th><th className="t">어디에 쓰나</th>{amt && <th>산 금액</th>}<th>비중</th>{sup && <th className="t">매입처</th>}</tr></thead>
        <tbody>{group(cut(B, 'b'), r => r.g).map(([g, a]) => [g && <tr key={g} className="g"><th colSpan={3 + amt + sup}>{g}</th></tr>, ...a.map(([r, i]) => <tr key={i} {...pick('b', i)}><th scope="row"><button type="button" className="l2" aria-pressed={on('b', i)}>{hid(r.i)}{r.d && !(r.use || r.k || '').includes(r.d) && `, ${r.d}`}</button></th><td className="t"><span className="l2">{r.use || r.k}</span></td>
          {amt && <td>{r.a != null ? won(r.a) : r.a0 != null ? fx0(r.a0, r.u) : ''}</td>}<td>{r.p != null ? pc(r.p) : ''}{r.p != null && r.pb && r.pb !== '전체' && r.pb !== r.g && <small> {inOf(r)}</small>}</td>{sup && <td className="t"><span className="l2">{[...r.s.map(x => x[0]), ...(r.own ? [`${r.own.join(', ')} (같은 그룹 안)`] : [])].join(', ')}</span></td>}</tr>)])}</tbody></table>
      <Rest a={B} k="b" />{B.some(b => b.p != null && b.pb && b.pb === b.g) && <p className="fno">비중은 묶음 이름 안에서 차지하는 몫이에요.</p>}{(partOf(f, 'buy') || shareSum(f)) && <p className="fno">{partOf(f, 'buy') || shareSum(f)}</p>}{!sup && <p className="fno">{f.nou ? '회사가 매입처 이름을 밝히지 않았어요.' : f.xu ? `이 표에는 이름이 없지만 보고서의 다른 곳에 나와요: ${f.xu.slice(0, 5).map(x => x[0]).join(', ')}.` : '이 표에는 매입처 이름이 없어요.'}</p>}</section>}
  </div>;
}

export function FactSide({f, sel, go}) {
  const v = sel.k === 'v' ? f.div?.r[sel.i] : null, z = sel.k === 's' ? f.sold?.r[sel.i] : null, m = sel.k === 'm' ? f.make?.[sel.i] : null, b = sel.k === 'b' ? f.buy?.[sel.i] : null, Y = [f.y, f.y - 1, f.y - 2].map(String);
  if (v) return <div className="tsrc"><h2>{v[0]}</h2><p className="big">{won(v[1])} 원<small>{PER(f.div)} 매출</small></p>{f.div.x ? <p className="tno">부문끼리 사고판 것을 빼기 전 값이에요.</p> : <p className="tno">부문을 모두 더하면 회사 매출과 맞아요.</p>}<h3>{RP(f.div)}</h3><Quote q={v[2]} /><a className="open" href={`https://dart.fss.or.kr/dsaf001/main.do?rcpNo=${f.div.no}`} target="_blank" rel="noopener noreferrer">{RP(f.div)} 열기</a></div>;
  if (z) return <div className="tsrc"><h2>{z[1]}</h2><p className="big">{wonS(z[3])}{z[3] ? ' 원' : ''}<small>{f.y}년 매출</small></p><dl><dt>비중</dt><dd>{pc(z[4]).replace('-', '−')}</dd>{z[5] != null && <><dt>{f.y - 1}년</dt><dd>{wonS(z[5])}{z[5] ? ' 원' : ''}</dd></>}{z[0] && <><dt>묶음</dt><dd>{z[0]}</dd></>}{z[2] && <><dt>갈래</dt><dd>{z[2]}</dd></>}</dl><p className="tno">비중은 이 표의 합계로 나눠 셈했어요.{z[6].includes(' // ') && ' 내수와 수출로 나눠 적은 줄은 더했어요.'}{soldNo(f.sold) && ' ' + soldNo(f.sold)}</p><h3>원문</h3>{z[6].split(' // ').map((q, i) => <Quote key={i} q={q} />)}<File f={f} /></div>;
  if (!m && !b) return <div className="tsrc"><p className="tno">그림이나 줄을 누르면 자세한 내용을 여기에 보여 줘요.</p>{f.r && <File f={f} />}</div>;
  if (m) {
    const y = Y.find(q => rate0(m, q) || m.out[q] != null || m.cap[q] != null), v = rate0(m, y), WR = m.gl ? '목표 달성률' : '가동률', WC = m.gl ? '회사가 능력으로 적은 목표' : '생산능력', a = m.out[y], c = m.cap[y], u = m.u ? ' ' + m.u.replace(/\([^)]*$/, '') : '';
    return <div className="tsrc"><h2>{m.t.split(' > ').join(', ')}</h2><p className="big">{v ? pc(v[0]) : n0(a ?? c)}<small>{v ? `${y}년 ${WR}` : `${u} ${y}년 ${a != null ? '생산실적' : '생산능력'}`}</small></p>
      {(a != null || c != null) && <dl><dt>{WC}</dt><dd>{c != null ? n0(c) + u : '찾지 못함'}</dd><dt>생산실적</dt><dd>{a != null ? n0(a) + u : '찾지 못함'}</dd></dl>}{!m.u && (a != null || c != null) && <p className="tno">단위를 찾지 못했어요. 물량인지 금액인지 원문에서 확인하세요.</p>}
      {m.q3 && <><h3>{f.y + 1}년 1~9월 {WR}</h3><p className="how num">{pc(m.q3[0])}{m.rate[String(f.y)] != null && `, ${f.y}년에는 ${pc(m.rate[String(f.y)])}`}</p><Quote q={m.q3[4]} />{f.n9 && <a className="open" href={`https://dart.fss.or.kr/dsaf001/main.do?rcpNo=${f.n9}`} target="_blank" rel="noopener noreferrer">{f.y + 1}년 3분기보고서 열기</a>}</>}
      {a != null && c > 0 && v && <><h3>산식</h3><p className="how">생산실적 ÷ {m.gl ? '목표' : '생산능력'}</p><p className="how num">{n0(a)} ÷ {n0(c)} = {pc(a / c * 100)}</p>{!v[1] && Math.abs(a / c * 100 - v[0]) > 1 && !m.h && <p className="tno">회사가 적은 {pc(v[0])}와 달라요. 회사는 다른 방법으로 셈했을 수 있어요.</p>}{v[1] ? <p className="tno">이 줄에서는 회사가 적은 {WR}을 찾지 못해 노몬이 셈했어요.</p> : null}</>}
      {m.h && <><h3>회사의 산식</h3><p className="how">실제 가동 시간 ÷ 가동할 수 있는 시간</p><p className="how num">{n0(m.h[0])} ÷ {n0(m.h[1])} = {pc(m.h[0] / m.h[1] * 100)}</p></>}
      <p className="tno">{m.gl ? '회사가 사업계획이나 목표를 능력으로 적었어요. 공장이 얼마나 돌았는지가 아니에요.' : '가동률을 재는 법은 회사마다 달라요. 시간으로 재는 곳도, 개수로 재는 곳도 있어요.'}</p><h3>원문</h3>{m.q.map((q, i) => <Quote key={i} q={q} />)}<File f={f} /></div>;
  }
  return <div className="tsrc"><h2>{hid(b.i)}{b.d && `, ${b.d}`}</h2><p className="big">{b.a != null ? won(b.a) + ' 원' : b.p != null && b.a0 == null ? pc(b.p) : b.a0 != null ? fx0(b.a0, b.u) : ''}<small>{b.a != null || b.a0 != null ? `${f.y}년에 산 금액` : b.p != null ? inOf(b) || '비중' : ''}</small></p>
    <dl>{b.p != null && <><dt>비중</dt><dd>{inOf(b) && `${inOf(b)} `}{pc(b.p)}</dd></>}{b.use && <><dt>쓰는 곳</dt><dd>{b.use}</dd></>}{b.k && <><dt>종류</dt><dd>{b.k}</dd></>}{b.mk && <><dt>매입처</dt><dd>{b.mk[0]}곳을 더했어요. 보고서가 이름을 {b.mk[1]}처럼 가렸어요.</dd></>}</dl>{b.p != null && !inOf(b) && <p className="tno">{b.pb ? '비중은 이 표에 적힌 매입액 모두에서 차지하는 몫이에요.' : '비중은 회사 전체가 아니라 사업부 안의 몫일 수 있어요.'}</p>}{b.fu && <p className="tno">보고서의 표에는 단위가 천원이라고 적혀 있지만, 매출과 견주면 원으로 적은 숫자라서 원으로 읽었어요.</p>}{b.x && <p className="tno">보고서의 단위가 이상해서 금액은 보이지 않게 했어요.</p>}
    {b.s.length > 0 && <><h3>매입처</h3><ul className="fs">{b.s.map(([n, c]) => <li key={n}>{c && window.PROKR?.co[c] ? <button type="button" className="open" onClick={() => go(c)}>{n}</button> : n}</li>)}</ul></>}
    {b.own && <p className="tno">{b.own.join(', ')}에서 산 것은 같은 그룹 안에서 사고판 거예요. 바깥 매입처로 세지 않았어요.</p>}<h3>원문</h3>{b.q.split(' // ').map((q, i) => <Quote key={i} q={q} />)}<File f={f} /></div>;
}

/* 거래 상대: 여섯 곳에 쓰던 모양(ChainGen)에 맞춘다 */
const NOW8 = (d => `${d.getFullYear()}${String(d.getMonth() + 1).padStart(2, '0')}${String(d.getDate()).padStart(2, '0')}`)(new Date());
const over = d => !!d[3] && d[3].length === 8 && d[3] < NOW8, ym = e => `${e.slice(0, 4)}년 ${+e.slice(4, 6)}월`;
/* 고객 한 곳에 붙는 말. 끝난 계약에는 끝난 때를 적고, 큰 계약의 이름은 살아 있는 것에서 고른다 */
const say = (r, d, b, p) => {
  const L = d.filter(x => x[1]), E = d.filter(over), cl = t => (t || '').replace(/ ?체결(?:의 ?건)?$/, ''), end = E.map(x => x[3]).sort().at(-1);
  if (p != null || !d.length) return cl(r.find(x => x[0])?.[0] || d[0]?.[0] || b[0]?.[0]);
  if (L.length > 1) { const live = L.filter(x => !over(x)), top = [...(live.length ? live : L)].sort((x, y) => y[1] - x[1])[0]; return `공급계약 ${L.length}건 합${!E.length ? '' : live.length ? `, 그 가운데 ${L.length - live.length}건은 끝났어요` : `, ${ym(end)}까지 모두 끝남`}. ${live.length && E.length ? '남은 것 가운데' : '가장'} 큰 것은 ${cl(top[0]) || '이름을 밝히지 않은 계약'} ${won(top[1] / 1e8)}`; }
  const x = L[0] || d[0]; return [cl(x[0]) || '이름을 밝히지 않은 계약', over(x) && `${ym(x[3])}에 끝남`].filter(Boolean).join(', ');
};
export function chainFact(f) {
  if (!f?.r) return null; const S = new Map(), T = f.top, sum = a => a.reduce((x, y) => x + y, 0);
  const many1 = new Set((f.buy || []).filter(b => b.s.length).map(b => b.g).filter(Boolean)).size > 1;   // 부문이나 자회사가 둘 이상이면 어디서 산 것인지 붙여요
  (f.buy || []).forEach(b => b.s.forEach(([n, c]) => { if (!S.has(n)) S.set(n, {n, t: c, w: [], q: []}); const s = S.get(n), who = b.co || (many1 && b.g !== b.i ? b.g : ''), bi = b.d ? `${b.i}, ${b.d}` : b.i, w = who && who.length <= 45 ? `${bi} (${who.replace(/^㈜|㈜$|^\(주\)|\(주\)$|주식회사/g, '').trim()})` : bi; if (!s.w.includes(w)) s.w.push(w); s.q.push(['r', b.q, b.a, b.s.length, b.m]); }));
  const up = [...S.values()].map(s => { const one = s.q.every(q => q[2] != null && q[3] === 1), v = one ? sum(s.q.map(q => q[2])) : 0, many = one && s.q.some(q => q[4]), sr = one ? [] : s.q.filter(q => q[2] != null && q[3] > 1), sh = sr.length ? {v: sum(sr.map(q => q[2])), n: sr[0][3], one: sr.length === 1, more: sr.some(q => q[4])} : null; return {many, sh, tag: many ? '다른 곳까지 합친 금액' : sh ? `${sh.one ? `${sh.n}곳${sh.more ? '과 그 밖을' : '을'}` : '여러 곳을'} 합쳐 ${won(sh.v)}` : '', n: s.n, t: s.t, what: s.w.slice(0, 3).join(', '), amt: v ? won(v) : '', v, q: s.q}; }).sort((a, b) => !!a.many - !!b.many || b.v - a.v || (b.sh?.v || 0) - (a.sh?.v || 0)); const named = up.length > 0;
  if (!up.length) (f.xu || []).forEach(([n, c, q]) => up.push({n, t: c, what: '', amt: '', tag: '', v: 0, q: [['r', q, null, 1, 0]]}));
  const rows = (f.buy || []).filter(b => !(named && b.s.length) && (b.a > 0 || b.a0 > 0 || b.p > 0) && !/^기 ?타/.test(b.i)).map((b, i) => ({id: `산 것 ${i}`, item: 1, n: hid(b.i.split(' > ').join(', ')) + (b.d ? `, ${b.d}` : ''), what: [b.g, b.use].filter(Boolean).join(', '), amt: b.a > 0 ? won(b.a) : b.a0 > 0 ? fx0(b.a0, b.u) : pc(b.p), tag: b.p > 0 && (b.a > 0 || b.a0 > 0) ? `${b.pb === b.g && inOf(b) ? '이 묶음 안에서' : inOf(b) || '비중'} ${pc(b.p)}` : b.pb === b.g && inOf(b) ? '이 묶음 안에서' : inOf(b), v: b.a || b.w || 0, sort: b.p || 0, q: [['r', b.q]]})).sort((a, b) => b.v - a.v || b.sort - a.sort).slice(0, 12), items = up.length ? [] : rows, rest = up.length ? rows.slice(0, 6) : [];
  const rel = up.length ? [] : (f.rel?.r || []).map(([n, a, q], i) => ({id: `특수관계자 ${i}`, k9: 'rel', n, amt: won(a), what: `${PER(f.rel)}에 산 금액`, tag: '', v: a, per: PER(f.rel), rp: RP(f.rel), no: f.rel.no, q: [['c', q]]}));
  const cost = up.length || items.length ? [] : (f.cost?.r || []).map(([n, a, q], i) => ({id: `쓴 돈 ${i}`, k9: 'cost', n, amt: won(a), what: `${{sga: '판매비와관리비', pl: '영업비용'}[f.cost.by] || '비용 모두'}의 ${pc(a / f.cost.t * 100)}`, tag: '', v: a, per: PER(f.cost), rp: RP(f.cost), no: f.cost.no, q: [['c', q]]}));
  const nk = n => { const k = n.replace(/\(주\)|㈜|주식회사|\(.*?\)|\s/g, '').replace(/^현대차$/, '현대자동차').replace(/^기아자동차$/, '기아'); return k; }, NM = new Map((T?.nm || []).map(z => [z[0], z])), TK = new Set([...(T?.r || []).map(x => nk(x[0])), ...(T?.nm || []).map(z => nk(z[1]))]);   // nm: 가린 고객과 금액이 똑같은 특수관계자 (tools/promatch.py)
    // 10% 고객 표에도 있는 회사는 한 줄로 합쳐요
  const all = (f.cust || []).map(([n, c, r, d, b, kid]) => { const pr = r.find(x => x[1] != null), p = pr?.[1], den = p != null ? pr[3] || '모름' : '', many = !!pr?.[4], v = sum(d.map(x => (x[1] || 0) / 1e8)); const sb = [...new Set(d.map(x => x[5]).filter(Boolean))]; return {n, t: c, v, p, den, many, kid, tag: [kid && (kid === 2 ? '이 회사의 특수관계자' : '이 회사의 자회사'), p != null && many && '여러 곳 합', p != null && BASE[den]?.[0]].filter(Boolean).join(', '), sub: sb.length ? sb[0] + (sb.length > 1 ? ` 등 ${sb.length}곳` : '') : '', what: say(r, d, b, p), old: p == null && d.length > 0 && d.every(over), nd: p == null ? d.filter(x => x[1]).length : 0, amt: p != null ? pc(p) : v ? won(v) : '', q: [...r.map(x => ['r', x[2]]), ...d.map(x => ['d', ...x]), ...b.map(x => ['b', x[1]])], two: (r.length > 0) + (d.length > 0) + (b.length > 0) > 1};
  }).sort((a, b) => (b.p || 0) - (a.p || 0) || a.old - b.old || b.v - a.v);
  const dn = all.filter(x => !TK.has(nk(x.n))), twin = n => all.find(x => nk(x.n) === nk(n));
  const end = dn.filter(x => x.old && x.q.every(q => q[0] === 'd')), go = dn.filter(x => !end.includes(x));   // 끝난 계약뿐인 상대는 맨 아래에 접어 둬요
  const g = [['계약 공시가 있는 곳', go.filter(x => x.q.some(q => q[0] === 'd'))], ['사업보고서에 적힌 곳', go.filter(x => !x.q.some(q => q[0] === 'd') && x.q.some(q => q[0] === 'r'))], ['상대 회사가 적은 곳', go.filter(x => x.q.every(q => q[0] === 'b'))]].filter(x => x[1].length);
  const big = (T?.r || []).map(([n, a, p, q, kid], i) => ({id: `큰 고객 ${i}`, n: NM.has(i) ? `${n} (${NM.get(i)[1]})` : n, mask: NM.has(i) && n, real: NM.get(i)?.[1], t: NM.get(i)?.[2], nq: NM.get(i)?.[3], amt: a == null ? pc(p) : won(a), p9: p, t9: 1, sep: T.sep, per: PER(T), rp: RP(T), noa: a == null, what: p == null ? '회사가 10%를 넘는 고객 표에 적은 곳' : `${PER(T)} ${T.sep ? '별도 ' : ''}매출의 ${pc(p)}`, kid, tag: NM.has(i) ? '이름은 가렸지만 금액이 똑같은 특수관계자' : kid ? (kid === 2 ? '이 회사의 특수관계자' : '이 회사의 자회사') : '', v: a ?? p, no: T.no, q: [['t', q]]})).map(x => { const y = twin(x.real || x.n); return y ? {...x, t: y.t || x.t, two: 1, sub: y.sub, what: [x.what, y.nd > 0 && y.what].filter(Boolean).join('. '), q: [...x.q, ...y.q]} : x; }).sort((a, b) => b.v - a.v); if (!big.length) (f.xa || []).forEach(([p, q, d], i) => big.push({id: `가린 고객 ${i}`, n: (/(?:고객사?|거래처|매출처) ?[A-Z\d가-하]{1,2}(?= )|[A-Z가-하]{1,2} ?(?:사|社|고객사?|거래처|매출처)(?= |$)/.exec(q) || ['이름을 가린 고객'])[0].trim(), amt: pc(p), p, den: d || '모름', what: '', tag: BASE[d]?.[0] || '', v: p, q: [['r', q]]})); if (f.xa && !T?.r) g.push(['이름을 가리고 비중만 적은 고객', big]); else { const T10 = [['매출의 10%를 넘는 고객', big.filter(x => x.p9 == null || x.p9 >= 9.95)], ['10%는 안 되지만 주석에 함께 적힌 고객', big.filter(x => x.p9 != null && x.p9 < 9.95)]].map(([h, a]) => [h + (dn.length ? ` (${RP(T)})` : ''), a]); if (T10[0][1].length) g.unshift(T10[0]); if (T10[1][1].length) g.push(T10[1]); }
  if (end.length) g.push(['끝난 계약', end, 1]);
  return up.length || g.length || items.length || rel.length || cost.length || T || f.nou || f.mku || f.noc ? {up, g, items, rest, rel, cost, cnote: cost.length && f.cost.big ? `가장 큰 것은 “${f.cost.big[0]}” ${won(f.cost.big[1])}인데, 무엇인지 더 적혀 있지 않아요.` : '', cby: f.cost?.by, nou: up.length ? '' : f.nou, mku: up.length ? '' : f.mku, noc: dn.length ? '' : f.noc, top: T?.r ? null : T} : null;
}

/* 밖에 둬야 누를 때마다 새로 그려지며 초점을 잃지 않는다 */
const Said = ({h, q, no, rp = '3분기보고서'}) => <div className="tnone"><p>{h}</p><Quote q={q} />{no && <a className="open" href={`https://dart.fss.or.kr/dsaf001/main.do?rcpNo=${no}`} target="_blank" rel="noopener noreferrer">{rp} 열기</a>}</div>;
const Col = ({n, t, s, g, none, foot, sel, setSel}) => <section><h2>{t}<small>{s}</small></h2>{g.length ? g.map(([h, a, fold]) => { const list = <ul>{a.map(r => <li key={r.id || r.n}><button type="button" aria-pressed={sel === `${n}|${r.id || r.n}`} onClick={() => setSel(`${n}|${r.id || r.n}`)}><b>{r.n}{r.two && <em>두 곳에서 확인</em>}</b><span className="amt">{r.amt}</span><span className="wh">{[r.what, r.tag].filter(Boolean).join(', ')}{r.sub && <i>{r.sub} 계약</i>}</span></button></li>)}</ul>; return fold ? <details key={h} className="fold"><summary>{h} {a.length}곳</summary>{list}</details> : <div key={h}>{h && <h3>{h}</h3>}{list}</div>; }) : none && <p className="tnone">{none}</p>}{foot}</section>;
export function FactChain({c, sel, setSel}) {
  const on = {sel, setSel};
  return <div className="ch"><Col {...on} n={0} t="매입처" s={c.up.length || c.items.length ? '금액은 한 해에 산 돈' : ''} g={c.up.length ? [['', c.up], c.rest.length && ['이름 없이 무엇을 샀는지만 적은 것', c.rest]].filter(Boolean) : [c.items.length && ['이름은 없고, 무엇을 샀는지만 적었어요', c.items], c.rel.length && [`특수관계자에게서 산 것 (${c.rel[0].rp})`, c.rel], c.cost.length && [`이 회사가 많이 쓰는 돈 (${c.cost[0].per})`, c.cost]].filter(Boolean)} none={c.nou || c.mku ? '' : '사업보고서에서 매입처 이름과 산 금액을 읽지 못했어요. 원문에서 확인하세요.'} foot={<>{c.cost.length > 0 && <p className="tnone">{c.cnote && c.cnote + ' '}{c.rel.length || c.nou || c.mku ? '' : '매입처 이름과 산 금액은 찾지 못해, '}{c.cby === 'sga' ? '판매비와관리비 가운데 큰 것을 보여 줘요. 만드는 데 든 돈은 여기 없어요.' : '비용 가운데 큰 것을 보여 줘요.'}</p>}{c.nou ? <Said h="회사가 매입처를 밝히지 않는 까닭을 이렇게 적었어요." q={c.nou} /> : c.mku ? <Said h="회사가 매입처 이름을 A사, B사처럼 가려 적었어요." q={c.mku} /> : null}</>} /><Col {...on} n={1} t="고객사" s={`금액은 공시된 계약, %는 매출에서 차지하는 비중${c.g.some(q => q[1].some(r => r.sub)) ? '. 자회사 계약도 들어 있어요' : ''}`} g={c.g} none={c.noc || c.top ? '' : '사업보고서와 계약 공시에서 고객사 이름을 읽지 못했어요. 원문에서 확인하세요.'} foot={<>{c.top && (c.top.say || c.top.none) && <Said h={c.top.say ? '큰 고객을 이렇게 적었어요.' : noneSay(c.top.none).h} q={c.top.say || noneSay(c.top.none).q} no={c.top.no} rp={RP(c.top)} />}{c.noc && <Said h="회사가 고객을 밝히지 않는 까닭을 이렇게 적었어요." q={c.noc} />}</>} /></div>;
}
export const chainPick = (c, sel) => { const [n, ...x] = (sel || '').split('|'); return (n === '1' ? c.g.flatMap(q => q[1]) : [...c.up, ...(c.items || []), ...(c.rest || []), ...(c.rel || []), ...(c.cost || [])]).find(r => (r.id || r.n) === x.join('|')); };
export function FactChainSide({f, c, sel, go, see}) {
  const r = chainPick(c, sel), out = sel?.[0] === '1'; if (!r) return <div className="tsrc"><p className="tno">상대를 누르면 어디에 그렇게 적혀 있는지 보여 줘요.</p><File f={f} /></div>;
  const day = d => `${d.slice(0, 4)}.${d.slice(4, 6)}.${d.slice(6)}`, D0 = r.q.filter(q => q[0] === 'd'), D = [...D0.filter(q => !over(q.slice(1))), ...D0.filter(q => over(q.slice(1)))], R = r.q.filter(q => q[0] === 'r'), B = r.q.filter(q => q[0] === 'b'), T9 = r.q.filter(q => q[0] === 't');
  return <div className="tsrc"><h2>{r.n}{r.item || r.k9 === 'cost' ? '' : out ? '에 파는 것' : '에서 사 오는 것'}</h2>{(r.amt || r.what) && <p className={r.amt ? 'big' : 'big nm'}>{r.amt || r.what}{r.amt && <small>{r.k9 ? `${r.per}에 ${r.k9 === 'rel' ? '산' : '쓴'} 금액` : r.t9 ? r.noa ? `${r.per} 매출에서 차지하는 비중. 금액은 적지 않았어요` : `${r.per}에 판 금액` : r.item ? `${f.y}년에 산 것` : out ? (r.p != null ? BASE[r.den]?.[1] || '비중' : `계약 ${D.length}건 합`) : r.many ? `${f.y}년에 여러 곳에서 산 금액` : `${f.y}년에 산 금액`}</small>}</p>}{r.amt && r.what && <p className="chw">{r.what}</p>}{r.nq && <><p className="tno">보고서는 이름을 “{r.mask}”로 가렸어요. 같은 보고서의 특수관계자 거래표에서 {r.real}에 판 금액이 이 고객의 금액과 끝자리까지 같아서, 노몬이 그곳으로 이었어요. 회사가 직접 밝힌 것은 아니에요.</p><Quote q={r.nq} /></>}{r.kid === 2 && <p className="tno">3분기보고서의 특수관계자 표에 나오는 곳이에요. 서로 지분으로 이어져 있어서 바깥 고객과는 달라요.</p>}{r.kid === 1 && <p className="tno">3분기보고서의 종속기업 표에 있는 이 회사의 자회사예요. 바깥 고객에게 판 것이 아니라 자회사를 거쳐 파는 것일 수 있어요.</p>}{r.many && <p className="tno">{r.n} 한 곳이 아니라 여러 곳을 합친 {out ? '비중' : '금액'}이에요.</p>}{r.sh && <p className="tno">보고서가 한 줄에 {r.sh.one ? `${r.sh.n}곳${r.sh.more ? '과 그 밖을' : '을'}` : '여러 곳을'} 함께 적어서 {r.n}에서 산 금액만 따로 알 수 없어요. 그 줄의 금액은 모두 {won(r.sh.v)}이에요.</p>}{r.den === '모름' && <p className="tno">무엇에 견준 비중인지 보고서에서 찾지 못했어요.</p>}
    {D.length > 0 && <><h3>계약 공시</h3><ul className="fc">{D.slice(0, 12).map(([, w, a, d, e, no, sb]) => <li key={no}><a href={`https://dart.fss.or.kr/dsaf001/main.do?rcpNo=${no}`} target="_blank" rel="noopener noreferrer">{w || '이름을 밝히지 않은 계약'}</a><b>{a ? won(a / 1e8) : '금액 비공개'}</b><span>{day(d)}{e && e.length === 8 ? (over([w, a, d, e]) ? `, ${ym(e)}에 끝남` : `, ${day(e)}까지`) : ''}{sb && `, 자회사 ${sb}의 계약`}</span></li>)}</ul>{D.length > 12 && <p className="tno">남은 계약을 먼저, 새로 나온 순서로 12건만 보여요. 합계에는 {D.length}건이 모두 들어 있어요.</p>}</>}
    {r.k9 && <>{r.k9 === 'rel' ? <p className="tno">특수관계자는 지배기업, 관계기업, 같은 그룹 회사처럼 이 회사와 이어진 곳이에요. 바깥 매입처는 여기 나오지 않아요.</p> : <p className="tno">비중은 이 표의 합계로 나눠 셈했어요.</p>}<h3>{r.rp}</h3>{r.q.map((q, i) => <Quote key={i} q={q[1]} />)}<a className="open" href={`https://dart.fss.or.kr/dsaf001/main.do?rcpNo=${r.no}`} target="_blank" rel="noopener noreferrer">{r.rp} 열기</a></>}
    {T9.length > 0 && <><p className="tno">{r.sep ? '자회사를 뺀 이 회사만의 재무제표(별도) 주석에 적힌 값이에요. 연결 매출과 견주면 안 돼요. ' : r.p9 != null ? '비중은 원문에 적힌 값이고, 없으면 노몬이 같은 기간 매출로 나눠 셈했어요. ' : ''}회사는 보통 매출의 10%를 넘는 고객만 적어요.</p><h3>{r.rp}</h3>{T9.map((q, i) => <Quote key={i} q={q[1]} />)}<a className="open" href={`https://dart.fss.or.kr/dsaf001/main.do?rcpNo=${r.no}`} target="_blank" rel="noopener noreferrer">{r.rp} 열기</a></>}
    {R.length > 0 && <><h3>{out ? '이 회사 사업보고서' : '원문'}</h3>{R.slice(0, 3).map((q, i) => <Quote key={i} q={q[1]} hit={r.n} />)}<File f={f} /></>}
    {B.length > 0 && <><h3>{r.n} 사업보고서에 적힌 것</h3>{B.map((q, i) => <Quote key={i} q={q[1]} />)}<p className="tno">상대 회사가 이 회사에서 사 온다고 적었어요.</p></>}
    {r.t && window.PROKR?.co[r.t] && <p><button type="button" className="open" onClick={() => see(r.t)}>{r.n} 잠깐 보기</button> <button type="button" className="open" onClick={() => go(r.t)}>이 회사로 가기</button></p>}</div>;
}
