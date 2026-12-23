// Pro 공시: 알림은 접고, 한 건은 처음부터 끝까지 묶어서. 왼쪽 갈래, 가운데 목록, 오른쪽 그 건의 흐름과 원문
import {Raw} from './ProProd';
import DATA from './proev.json';

export const hasEv = t => !!DATA[t], evItems = t => DATA[t]?.items || [];
export const firstEv = {k: 'all', by: 'new', id: null, noise: false};
const K = {ma: '인수와 합병', fund: '돈 모으기와 보증', hold: '주주', biz: '계약과 투자', risk: '위험', perf: '실적'};
const D = d => `${+d.slice(4, 6)}월 ${+d.slice(6)}일`, DY = d => `${d.slice(0, 4)}년 ${D(d)}`, NOW = '20261223';
const pick = (c, s) => { const f = c.items.filter(i => s.k === 'all' || i.k === s.k || i.grp === s.k); return s.by === 'big' ? [...f].sort((a, b) => (b.amt || 0) - (a.amt || 0)) : f; };
const cur = (t, s) => DATA[t].items.find(i => i.no === s.id) || DATA[t].items.find(i => i.no === DATA[t].sum.find(x => /^\d{14}$/.test(x[4]))?.[4]) || DATA[t].items[0];

export function EvLeft({t, sel, setSel}) {
  const c = DATA[t], n = k => c.items.filter(i => i.k === k).length;
  return <><h2>2026년 공시</h2><section className="pl"><h3>갈래</h3><ul><li><button type="button" aria-pressed={sel.k === 'all'} onClick={() => setSel(s => ({...s, k: 'all', noise: false}))}>전체<small>{c.items.length}</small></button></li>{Object.entries(K).map(([k, n2]) => <li key={k}><button type="button" disabled={!n(k)} aria-pressed={sel.k === k} onClick={() => setSel(s => ({...s, k, noise: false}))}>{n2}<small>{n(k)}</small></button></li>)}</ul></section>
    <section className="pl"><h3>순서</h3><ul>{[['new', '새것부터'], ['big', '금액이 큰 것부터']].map(([v, n2]) => <li key={v}><button type="button" aria-pressed={sel.by === v} onClick={() => setSel(s => ({...s, by: v}))}>{n2}</button></li>)}</ul></section>
    <section className="pl"><h3>접어 둔 것</h3><ul><li><button type="button" aria-pressed={sel.noise} onClick={() => setSel(s => ({...s, noise: !s.noise}))}>단순 알림<small>{c.noise.length}</small></button></li></ul><p className="tnx">설명회 안내, 주주총회, 매달 나오는 지분 신고처럼 판단에 쓸 일이 적은 공시예요.</p></section></>;
}

export function EvMid({t, name, sel, setSel}) {
  const c = DATA[t], now = cur(t, sel), rows = pick(c, sel), sumOn = x => (/^\d{14}$/.test(x[4]) ? now.no === x[4] : sel.k === x[4]); let m = '';
  if (sel.noise) return <div className="evm"><h2>단순 알림 {c.noise.length}건</h2><ol className="evl">{c.noise.map(([d, ti, no]) => <li key={no} className="nz"><a href={`https://dart.fss.or.kr/dsaf001/main.do?rcpNo=${no}`} target="_blank" rel="noopener noreferrer"><time>{D(d)}</time><span>{ti}</span></a></li>)}</ol></div>;
  return <div className="evm"><section className="evs">{c.sum.map(x => <button key={x[1]} type="button" aria-pressed={!!sumOn(x)} onClick={() => setSel(s => (/^\d{14}$/.test(x[4]) ? {...s, k: 'all', id: x[4]} : {...s, k: s.k === x[4] ? 'all' : x[4], id: pick(c, {...s, k: x[4]})[0].no}))}><span>{x[1]}</span><b>{x[2]}<small>원</small></b><small>{x[3]}</small></button>)}</section>
    <ol className="evl">{rows.map(i => { const mm = i.d.slice(0, 6), head = sel.by === 'new' && mm !== m; m = mm; return <li key={i.no}>{head && <h3>{+mm.slice(4)}월</h3>}<button type="button" aria-pressed={now.no === i.no} onClick={() => setSel(s => ({...s, id: i.no}))}>
      <time>{D(i.d)}</time><span className="ek">{K[i.k]}</span><b>{i.t}{i.thread && <em>{i.thread.length}단계</em>}</b><span className="ea">{i.won}</span><span className="ep">{i.pct ? `${i.of}의 ${i.pct}%` : i.plan ? '계획' : ''}</span></button></li>; })}</ol></div>;
}

export function EvSide({t, sel, goProd}) {
  const i = cur(t, sel), th = i.thread || [[i.d, '공시', i.url], ...(i.end && i.end !== i.d ? [[i.end, i.grp === 'con' ? '계약 끝' : '끝날 예정', '']] : [])];
  return <div className="tsrc"><h2>{i.t}</h2>{i.won && <p className="big">{i.won}<small>원</small></p>}{i.pct && <p className="chw">{i.of}의 {i.pct}%</p>}
    <ol className="thr">{th.map(([d, a, u, n], j) => <li key={d + a} className={d > NOW ? 'fut' : ''}><time>{DY(d)}</time><b>{u ? <a href={u} target="_blank" rel="noopener noreferrer">{a}</a> : a}</b>{n && <p>{n}</p>}</li>)}</ol>
    {!i.thread && i.end && i.end < NOW && i.end !== i.d && <p className="tno">예정일이 지났어요. 끝났다는 공시는 따로 찾지 못했어요.</p>}
    {i.facts?.length > 0 && <dl className="psp">{i.facts.map(([a, b]) => <div key={a}><dt>{a}</dt><dd>{b}</dd></div>)}</dl>}
    {i.raw?.length > 0 && <><h3>원문</h3><div className="oline erw">{i.raw.map(([a, b]) => <div key={a}><span>{a}</span><b>{b}</b></div>)}</div></>}
    <a className="open" href={i.url} target="_blank" rel="noopener noreferrer">공시 원문 열기</a>{i.go && t === '009150' && <p><button type="button" className="open" onClick={() => goProd(...i.go)}>이 제품 보기</button></p>}</div>;
}

/* 다른 화면의 오른쪽 칸: 알림을 뺀 짧은 목록. 누르면 공시 탭의 그 건으로 */
export function EvShort({t, open}) {
  return <ol className="tev">{evItems(t).map(i => <li key={i.no}><time>{i.d.slice(4, 6)}.{i.d.slice(6)}</time><button type="button" onClick={() => open(i.no)}>{i.t}{i.won && <small>{i.won} 원</small>}</button></li>)}</ol>;
}
