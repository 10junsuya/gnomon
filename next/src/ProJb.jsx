// 개요의 '이번 분기에 달라진 것'과 그 원문. 상황 장부가 있는 회사에만 나온다
import {useEffect, useState} from 'react';
import {JBED} from './jbidx';
import {jbOf, lineOf, srcs, news, apart, reasons, before, jbWon as won} from './projb';
import './projb.css';

/* 장부를 부르고, 오면 다시 그린다 */
const ASK = {}, pull = t => (ASK[t] ||= new Promise(ok => { const s = document.createElement('script'); s.src = `./jb/${t}.js`; s.onload = s.onerror = ok; document.head.append(s); }));
/* 그린 뒤와 effect 사이에 자료가 와 버리는 때가 있어서, 이미 와 있어도 한 번 다시 그린다 */
export function useJb(t) { const [, tick] = useState(0); useEffect(() => { if (!JBED.has(t)) return; let on = true; (window.PROJB?.[t] ? Promise.resolve() : pull(t)).then(() => on && tick(n => n + 1)); return () => { on = false; }; }, [t]); return jbOf(t); }

export function JbNews({t, D, sel, setSel}) {
  const J = useJb(t); if (!J) return null; const G = news(J); if (!G.length) return null;
  return <section className="jb"><h2>이번 분기에 달라진 것 <small>2026년 3분기와 1년 전 3분기, {J.fs} 기준. 줄을 누르면 원문이 나와요</small></h2>{apart(J, D?.['2026Q3']) && <p>위 표는 회사만의 별도 숫자이고, 여기는 자회사를 더한 {J.fs} 숫자라 값이 달라요.</p>}{G.map(g => <div key={g.h}><h3>{g.h}</h3><ul>{g.a.map(x => <li key={x.id}><button type="button" className={x.big ? 'b' : x.dim ? 'd' : ''} aria-pressed={sel === `j:${x.id}`} onClick={() => setSel(`j:${x.id}`)}>{x.s}</button></li>)}</ul></div>)}</section>;
}

const dart = no => `https://dart.fss.or.kr/dsaf001/main.do?rcpNo=${no}`, bars = q => q.split('|').map(z => z.trim()).filter(Boolean).join(' · ');
export const Lines = ({a}) => a.map((s, i) => <div className="asr" key={i}><p>{bars(s.q)}</p>{s.no ? <a href={dart(s.no)} target="_blank" rel="noopener noreferrer">{s.t} 열기</a> : <small className="jf">{s.t}</small>}{s.sec && <small>{s.sec}</small>}</div>);
const Past = ({J, of}) => { const b = before(J, of); return b && <><h3>{b.year}년 사업보고서에 적은 까닭<small>지난해 이야기예요</small></h3><Lines a={b.src.slice(0, 1)} /></>; };
const n0 = v => v.toLocaleString('ko-KR', {maximumFractionDigits: Math.abs(v) < 10 ? 1 : 0}).replace(/^-/, '−').replace(/^−0$/, '0'), NM = {rev: '매출', op: '영업이익', ni: '순이익'};
export function JbSide({t, sel, toNum}) {
  const J = useJb(t), id = sel.slice(2); if (!J) return null;
  if (id.startsWith('h:')) { const k = id.slice(2), m = J.move.find(x => x.k === k && !x.t.startsWith('고쳐')), [a, b] = J.head[k] || []; if (a == null) return null; return <div className="tsrc aks"><h2>{NM[k]}</h2><p className="big">{won(a)}</p><dl className="psp"><div><dt>1년 전 3분기</dt><dd>{won(b)}</dd></div></dl>{m && <p className="pone">{m.say}</p>}<button type="button" className="open" onClick={() => toNum(k)}>숫자 탭에서 분기마다 보기</button>{m && <><h3>원문</h3><Lines a={srcs(J, m)} /></>}</div>; }
  if (id.startsWith('n:')) { const K = id.slice(2).split('.'); return <div className="tsrc aks"><h2>보고서에서 까닭을 찾지 못했어요</h2><p className="pone">{K.map(k => NM[k]).join('과 ')}이 움직인 까닭을 분기보고서의 글과 공시에서 찾아봤어요. 회사가 적은 말 가운데 금액이 회사 전체 숫자와 맞는 것이 없었어요. 까닭이 없다는 뜻은 아니에요.</p>{K.map(k => <Past key={k} J={J} of={k} />)}</div>; }
  const x = lineOf(J, id); if (!x) return null; const y = x.kind === 'cause' && reasons(J, x.of).find(z => z.id === x.id), C = (x.calc || []).flat().filter(r => r[1] || r[2]);
  return <div className="tsrc aks"><h2>{y ? (y.said ? '회사가 보고서에 적은 까닭' : '숫자로 확인한 것') : {where: '어디서 움직였나', tie: '두 숫자를 나란히', move: '달라진 숫자', unk: '알 수 없는 것'}[Object.keys({where: 1, tie: 1, move: 1, unk: 1}).find(b => J[b].includes(x))]}</h2>
    {!y?.said && <p className="pone">{x.say || `${x.t}. ${x.pro.join(' ')}`}</p>}{y?.said && y.span === '1~9월' && <p className="pone">1~9월을 두고 한 말이에요. 석 달만의 까닭은 따로 적지 않았어요.</p>}
    {C.length > 1 && <><h3>더한 줄<small>억 원</small></h3><table><thead><tr><th /><td>1년 전</td><td>이번</td></tr></thead><tbody>{C.map((r, i) => <tr key={i}><th scope="row">{r[0]}</th><td>{n0(r[2])}</td><td><b>{n0(r[1])}</b></td></tr>)}</tbody></table></>}
    {x.src?.length > 0 && <><h3>원문</h3><Lines a={srcs(J, x)} /></>}{x.miss && <p className="tno">{x.miss}</p>}{x.t === 'half' && x.need && <p className="tno">{x.need}</p>}</div>;
}
/* 질문과 대본 옆에 붙이는 '이미 적은 까닭' */
export const Told = ({y, put}) => y && <><h3>{y.said ? '회사가 보고서에 적은 까닭' : '숫자로 확인한 것'}{y.span === '1~9월' && <small>1~9월 이야기</small>}</h3>{y.said ? <Lines a={y.src.slice(0, 1)} /> : <><p className="tno">{y.text}</p><Lines a={y.src} /></>}{put && y.said && <button type="button" className="open" onClick={() => put(y.text)}>쓸 자리에 옮기기</button>}</>;
export const Before = ({y}) => y && <><h3>{y.year}년 사업보고서에 적은 까닭<small>지난해 이야기라 이번 까닭으로 쓰면 안 돼요</small></h3><Lines a={y.src.slice(0, 1)} /></>;
