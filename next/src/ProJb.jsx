// 개요의 '이번 분기에 달라진 것'과 그 원문. 상황 장부가 있는 회사에만 나온다
import {useEffect, useState} from 'react';
import {JBED} from './jbidx';
import {jbOf, lineOf, srcs, news, apart, reasons, before, jbWon as won} from './projb';
import {useEvx, useFile, evEvery as evAll} from './ProEvh';
import {delta, ev, top4, intro, LQ, FIN} from './prodelta';
import {noNum, agoOf, stale4} from './prowas';
import {opWhere} from './proopw';
import {pullAi, addWhy, whyAt} from './proai9';
import './projb.css';

/* 장부를 부르고, 오면 다시 그린다 */
const ASK = {}, pull = t => (ASK[t] ||= new Promise(ok => { const s = document.createElement('script'); s.src = `./jb/${t}.js`; s.onload = s.onerror = ok; document.head.append(s); }));
/* 그린 뒤와 effect 사이에 자료가 와 버리는 때가 있어서, 이미 와 있어도 한 번 다시 그린다 */
export function useJb(t) { const [, tick] = useState(0); useEffect(() => { const ai = pullAi(t); if (!JBED.has(t) && !ai) return; let on = true; Promise.all([JBED.has(t) && !window.PROJB?.[t] && pull(t), ai]).then(() => on && tick(n => n + 1)); return () => { on = false; }; }, [t]); return jbOf(t); }

const Groups = ({G, sel, setSel}) => G.map(g => <div key={g.h}><h3>{g.h}</h3><ul>{g.a.map(x => <li key={x.id}><button type="button" className={x.big ? 'b' : x.dim ? 'd' : ''} aria-pressed={sel === `j:${x.id}`} onClick={() => setSel(`j:${x.id}`)}>{x.who && <><b>{x.who}</b> </>}{x.s}</button></li>)}</ul></div>);
const T9 = '2026년 7월부터 나온 공시예요. 큰 것부터 네 갈래까지 적었어요.';
/* 손으로 쓴 글이 이익이나 매출의 까닭을 말하는가 */
const tells = c => !!c?.inv?.sec?.some(s => s.a && /이익|매출/.test(s.a) && /때문|덕분|영향|늘면서|줄면서|올라서|내려서|회사는/.test(s.a));
const opRows = (P, t, D, J) => { const y = agoOf(D, LQ), h = J.head.op; return !h || FIN.test(P.co[t][2]) || y?.op == null || Math.abs(y.op - h[1]) > Math.max(1, Math.abs(h[1]) * .01) ? [] : opWhere(D[LQ], y, J.opw).map(x => ({id: `y:${x.id}`, s: x.s})); };
/* 상황 장부가 있는 회사는 장부로, 없는 회사는 재무와 공시를 셈한 것으로. 어느 회사든 나온다 */
export function JbNews({t, P, D, c, sel, setSel}) {
  const J = useJb(t), on = useEvx(t), one = useFile('one', 'PROONE', t), wait = JBED.has(t) && !J && !window.PROJB?.[t]; if (!on || !one || wait) return <section className="jb"><h2>이번 분기에 달라진 것</h2><p>불러오는 중이에요.</p></section>;
  const X = on === 1 ? evAll(t) : null;
  if (J) { const G = addWhy(t, news(J, tells(c)), J.q).map(g => ({...g, a: g.a.filter(x => !stale4(P, t, x.s))})).filter(g => g.a.length), E = top4(ev(P, t, D, X)).map(x => ({...x, id: `y:${x.id}`})); if (!G.length) return null;
    /* 영업이익이 어디서 얼마가 움직였나(셈). 장부와 화면 표의 기준이 같을 때만. 장부의 부문 줄은 그대로 두고, 손익계산서 한 줄을 되풀이하는 것은 뺀다 */
    const g = G.find(x => x.h === '영업이익'), W = !apart(J, D?.[LQ]) && g && opRows(P, t, D, J); if (W?.length) { const keep = x => { const l = lineOf(J, x.id); return !l || l.k === '부문' || l.k === '비용의 성격' && !W.some(z => z.id === 'y:ops'); }; g.a = [g.a[0], ...W, ...g.a.slice(1).filter(keep)]; } if (E.length) G.splice(-1, 0, {h: '큰 공시', a: E}); return <section className="jb"><h2>이번 분기에 달라진 것 <small>2026년 3분기와 1년 전 3분기, {J.fs} 기준. 줄을 누르면 원문이 나와요</small></h2>{J.fs === '연결' && apart(J, D?.[LQ]) && <p>위 표는 회사만의 별도 숫자이고, 여기는 자회사를 더한 {J.fs} 숫자라 값이 달라요.</p>}<Groups G={G} sel={sel} setSel={setSel} /></section>; }
  const G0 = delta({P, t, D, X, one: window.PROONE?.[t], W: null}).map(g => ({...g, a: g.a.map(x => ({...x, id: `y:${x.id}`}))})), G = noNum(P, t) ? [] : G0.length ? addWhy(t, G0, LQ) : G0;
  if (!G.length) { const E = top4(ev(P, t, D, X)).map(x => ({...x, id: `y:${x.id}`})); return <section className="jb"><h2>이번 분기에 달라진 것</h2><p>{noNum(P, t) || '이 회사의 2026년 3분기 숫자를 아직 받지 못했어요.'} 그래서 1년 전과 견주지 않았어요.</p>{E.length > 0 && <Groups G={[{h: '큰 공시', a: E}]} sel={sel} setSel={setSel} />}</section>; }
  return <section className="jb"><h2>이번 분기에 달라진 것 <small>2026년 3분기와 1년 전 3분기, {P.own?.includes(t) ? '이번 보고서의 별도' : P.co[t][3]} 기준. 재무와 공시를 셈한 사실이에요</small></h2><Groups G={G} sel={sel} setSel={setSel} /></section>;
}
/* 회사 소개 한두 문장. 사람이 쓴 소개가 없는 회사에만 */
export function One({t, P, sel, setSel}) { const on = useFile('one', 'PROONE', t), o = on && intro(P, t, window.PROONE?.[t]); return o ? <section className="one"><button type="button" aria-pressed={sel === 'j:y:one'} disabled={!o.q?.length} onClick={() => setSel('j:y:one')}>{o.s}</button></section> : null; }
/* 옆 칸: 셈한 줄의 숫자와 원문 */
function YSide({t, P, D, id, toNum, openEv}) {
  const one = window.PROONE?.[t], X = evAll(t);
  if (id === 'one') { const o = intro(P, t, one); return o && <div className="tsrc aks"><h2>무엇으로 매출을 올리나</h2><p className="pone">{o.s}</p><h3>원문<small>사업보고서{one?.y ? `, ${one.y.replace('까지 1년', '')}` : ' (2025.12)'}</small></h3><Lines a={(o.q || []).map(q => ({q: q.slice(0, 260), t: '사업보고서', no: o.r}))} />{o.k === 's' && <p className="tno">제품 이름은 보고서의 표에서 옮겨 짧게 줄였고, 비중은 그 줄의 숫자예요.</p>}</div>; }
  const x = delta({P, t, D, X, one, W: window.PROJB?.[t]?.opw}).flatMap(g => g.a).find(z => z.id === id) || top4(ev(P, t, D, X)).find(z => z.id === id); if (!x) return null;
  if (x.no) { const i = X.find(z => z.no === x.no || z.fix?.some(f => f[1] === x.no)); return <div className="tsrc aks"><h2>{i?.t || '공시'}</h2><p className="pone">{x.s}</p>{i?.raw?.length > 0 && <div className="oline erw">{i.raw.slice(0, 5).map(([a, b]) => <div key={a}><span>{a}</span><b>{b}</b></div>)}</div>}{i?.u === 1 && <p className="tno">제목과 날짜만 받은 공시예요. 금액과 상대는 원문에서 보세요.</p>}<a className="open" href={dart(x.no)} target="_blank" rel="noopener noreferrer">공시 원문 열기</a><button type="button" className="open" onClick={() => openEv(i?.no || x.no)}>공시 탭에서 보기</button><p className="tno">{T9}</p></div>; }
  if (x.q) return <div className="tsrc aks"><h2>지난해 사업보고서에 적은 까닭</h2><Lines a={[{q: x.q, t: '사업보고서 (2025.12)', no: one.r}]} /><p className="tno">2025년 한 해 이야기예요. 이번 분기의 까닭으로 읽지 마세요.</p></div>;
  if (x.L) return <div className="tsrc aks"><h2>영업이익이 어디서 움직였나</h2><p className="pone">{x.s}</p><table><thead><tr><th>억 원</th><td>1년 전</td><td>이번</td><td>영업이익에 준 몫</td></tr></thead><tbody>{x.L.map(z => <tr key={z.k}><th scope="row">{z.n}</th><td>{z.pct ? `${z.b.toFixed(1)}%` : n0(z.b)}</td><td>{z.pct ? `${z.a.toFixed(1)}%` : n0(z.a)}</td><td><b>{z.d > 0 ? '+' : ''}{n0(z.d)}</b></td></tr>)}<tr><th scope="row">영업이익</th><td>{n0(agoOf(D, LQ).op)}</td><td>{n0(D[LQ].op)}</td><td><b>{x.T > 0 ? '+' : ''}{n0(x.T)}</b></td></tr></tbody></table><p className="tno">{x.L.some(z => z.k === 'vol') ? '매출의 몫은 원가율이 1년 전 그대로였다면 매출만으로 바뀌었을 금액이고, 원가율의 몫은 그 나머지예요. ' : ''}셈으로 나눈 것이라 왜 그랬는지는 말해 주지 않아요.</p><button type="button" className="open" onClick={() => toNum('op')}>재무 탭에서 원문 보기</button></div>;
  if (x.W) return <div className="tsrc aks"><h2>{x.W.k === 'sga' ? '판매비와관리비' : '영업비용'}의 속</h2><p className="pone">{x.s}</p><table><thead><tr><th>억 원, 석 달</th><td>1년 전</td><td>이번</td></tr></thead><tbody>{x.W.i.map(z => <tr key={z[0]}><th scope="row">{z[0]}</th><td>{n0(z[2])}</td><td><b>{n0(z[1])}</b></td></tr>)}<tr><th scope="row">모두</th><td>{n0(x.W.t[1])}</td><td><b>{n0(x.W.t[0])}</b></td></tr></tbody></table><p className="tno">크게 움직인 차례로 여덟까지 적었어요. 표의 항목을 모두 더하면 손익계산서의 석 달 숫자와 맞아요.</p><h3>원문</h3><Lines a={x.W.i.slice(0, 3).flatMap(z => z.slice(4).map(q => ({q, t: '분기보고서 (2026.09)', no: x.W.n})))} /></div>;
  if (x.k) { const y = agoOf(D, LQ), q = [['이번', D[LQ]?.[x.k]], ['1년 전 3분기', (['inv', 'ar', 'cash', 'liab', 'capex', 'cfo'].includes(x.k) ? D['2025Q3'] : y)?.[x.k]], ['2분기', D['2026Q2']?.[x.k]]]; return <div className="tsrc aks"><h2>{P.names[x.k]}</h2><p className="pone">{x.s}</p><dl className="psp">{q.filter(z => z[1] != null).map(([a, b]) => <div key={a}><dt>{a}</dt><dd>{n0(b)}억 원</dd></div>)}</dl><button type="button" className="open" onClick={() => toNum(x.k)}>재무 탭에서 나눈 몫과 원문 보기</button></div>; }
  return <div className="tsrc aks"><h2>{id === 'ind' ? '같은 업종과 견주기' : '알려 드려요'}</h2><p className="pone">{x.s}</p>{id === 'ind' && <p className="tno">12월 결산이고 1년 전 매출이 있는 상장사끼리 견줬어요. 지난해 숫자를 다시 적은 회사는 다시 적은 값을 쓰고, 그 값을 모르면 뺐어요.</p>}</div>;
}

const dart = no => `https://dart.fss.or.kr/dsaf001/main.do?rcpNo=${no}`, bars = q => q.split('|').map(z => z.trim()).filter(Boolean).join(' · ');
export const Lines = ({a}) => a.map((s, i) => <div className="asr" key={i}>{s.c?.some(Boolean) ? <div className="jcell"><b>{s.q.split('|')[0].trim()}</b>{s.q.split('|').slice(1).map((v, j) => s.c[j] && v.trim() && <div key={j}><span>{s.c[j]}</span><span>{v.trim()}</span></div>)}</div> : <p>{bars(s.q)}</p>}{s.no ? <a href={dart(s.no)} target="_blank" rel="noopener noreferrer">{s.t} 열기</a> : <small className="jf">{s.t}</small>}{s.sec && <small>{s.sec}</small>}</div>);
const Past = ({J, of}) => { const b = before(J, of); return b && <><h3>{b.year}년 사업보고서에 적은 까닭<small>지난해 이야기예요</small></h3><Lines a={b.src.slice(0, 1)} /></>; };
const n0 = v => v.toLocaleString('ko-KR', {maximumFractionDigits: Math.abs(v) < 10 ? 1 : 0}).replace(/^-/, '−').replace(/^−0$/, '0'), NM = {rev: '매출', op: '영업이익', ni: '순이익'};
export function JbSide({t, sel, toNum, P, D, openEv}) {
  const J = useJb(t), id = sel.slice(2); if (id.startsWith('a:')) { const r = whyAt(t, +id.slice(2)); return r && <div className="tsrc aks"><h2>{r.head}</h2>{r.when && <p className="pone">{r.when}</p>}<h3>원문</h3><Lines a={r.src} /><p className="tno">{r.big ? '분기보고서의 재무 표에서 프로그램이 찾았어요. 주석 표의 합계가 손익계산서와 같은 것만 보여 드려요. 이익과 손실이 짝인 것은 뺀 값이에요.' : '회사가 보고서에 스스로 적은 말이에요. AI가 원문 문단을 읽고 골라 누구 이야기인지 이름을 붙였어요. 따옴표 안은 원문 그대로예요.'}</p></div>; } if (id.startsWith('y:')) return <YSide t={t} P={P} D={D} id={id.slice(2)} toNum={toNum} openEv={openEv} />; if (!J) return null;
  if (id.startsWith('p:')) return <div className="tsrc aks"><h2>방향이 다른 부문 숫자</h2><p className="pone">아래 부문 숫자는 회사 전체의 석 달 방향과 달라서 이번 분기가 움직인 곳으로 적지 않았어요.</p>{J.where.filter(x => x.of === id.slice(2) && x.k === '부문').map(x => <div key={x.id}><p className="tno">{x.say}</p><Lines a={srcs(J, x)} /></div>)}</div>;
  if (/^[hr]:/.test(id)) { const k = id.slice(2), m = J.move.find(x => x.k === k && !x.t.startsWith('고쳐')), [a, b] = J.head[k] || []; if (a == null) return null; return <div className="tsrc aks"><h2>{NM[k]}</h2><p className="big">{won(a)}</p><dl className="psp"><div><dt>1년 전 3분기</dt><dd>{won(b)}</dd></div></dl>{m && <p className="pone">{m.say}</p>}<button type="button" className="open" onClick={() => toNum(k)}>숫자 탭에서 분기마다 보기</button>{m && <><h3>원문</h3><Lines a={srcs(J, m)} /></>}</div>; }
  if (id.startsWith('n:')) { const K = id.slice(2).split('.'); return <div className="tsrc aks"><h2>금액까지 맞는 까닭을 찾지 못했어요</h2><p className="pone">{K.map(k => NM[k]).join('과 ')}이 움직인 까닭을 분기보고서의 글과 공시에서 찾아봤어요. 회사가 적은 말 가운데 금액이 회사 전체 숫자와 맞는 것이 없었어요. 까닭이 없다는 뜻은 아니에요.</p>{K.map(k => <Past key={k} J={J} of={k} />)}</div>; }
  const x = lineOf(J, id); if (!x) return null; const y = x.kind === 'cause' && reasons(J, x.of).find(z => z.id === x.id), C = (x.calc || []).flat().filter(r => r[1] || r[2]);
  return <div className="tsrc aks"><h2>{y ? (y.said ? '회사가 보고서에 적은 까닭' : '숫자로 확인한 것') : {where: '어디서 움직였나', tie: '두 숫자를 나란히', move: '달라진 숫자', unk: '알 수 없는 것'}[Object.keys({where: 1, tie: 1, move: 1, unk: 1}).find(b => J[b].includes(x))]}</h2>
    {!y?.said && <p className="pone">{x.say || `${x.t}. ${x.pro.join(' ')}`}</p>}{y?.said && y.span === '1~9월' && <p className="pone">1~9월을 두고 한 말이에요. 석 달만의 까닭은 따로 적지 않았어요.</p>}
    {C.length > 1 && <><h3>더한 줄<small>억 원</small></h3><table><thead><tr><th /><td>1년 전</td><td>이번</td></tr></thead><tbody>{C.map((r, i) => <tr key={i}><th scope="row">{r[0]}</th><td>{n0(r[2])}</td><td><b>{n0(r[1])}</b></td></tr>)}</tbody></table></>}
    {x.src?.length > 0 && <><h3>원문</h3><Lines a={srcs(J, x)} /></>}{x.miss && <p className="tno">{x.miss}</p>}{x.t === 'half' && x.need && <p className="tno">{x.need}</p>}</div>;
}
/* 질문과 대본 옆에 붙이는 '이미 적은 까닭' */
export const Told = ({y, put}) => y && <><h3>{y.said ? '회사가 보고서에 적은 까닭' : '숫자로 확인한 것'}{y.span === '1~9월' && <small>1~9월 이야기</small>}</h3>{y.said ? <Lines a={y.src.slice(0, 1)} /> : <><p className="tno">{y.text}</p><Lines a={y.src} /></>}{put && y.said && <button type="button" className="open" onClick={() => put(y.text)}>쓸 자리에 옮기기</button>}</>;
export const Before = ({y}) => y && <><h3>{y.year}년 사업보고서에 적은 까닭<small>지난해 이야기라 이번 까닭으로 쓰면 안 돼요</small></h3><Lines a={y.src.slice(0, 1)} /></>;
