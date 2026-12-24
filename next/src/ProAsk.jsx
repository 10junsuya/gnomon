// Pro 실적 발표 준비, 예상 질문. 가운데는 질문, 오른쪽은 그 질문이 나온 숫자와 원문, 답 메모
import {useState} from 'react';
import {asks, usual} from './proask';
import {talk} from './proscript';
import {Spark} from './ProSumx';
import {FactSide, Quote, File} from './ProFact';
import {GenSumSide} from './ProSumGen';
import {SumSide} from './ProSum';
import {vsNear} from './ProVs';

const KEY = 'gnomon-ask', read = () => { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch { return {}; } };
export function useMemoNote(t) { const [m, set] = useState(read); return [m[t] || {}, (id, v) => set(o => { const n = {...o, [t]: {...o[t], [id]: v}}; if (v == null || (v === '' && !id.startsWith('p:'))) delete n[t][id]; try { localStorage.setItem(KEY, JSON.stringify(n)); } catch { /* 저장을 못 쓰는 곳에서는 이 화면에서만 남는다 */ } return n; })]; }
export function askList({P, t, D, f, C, LQ}) {
  const a = asks({P, t, D, f, LQ}).map(x => ({...x, sec: 'num'})), s = (C?.inv?.sec || []).filter(x => x.a).map((x, i) => ({id: `s${i}`, sec: 'page', q: x.h, a: x.a, i})), u = usual(vsNear(P, t, 1).n).map(x => ({...x, sec: 'usual'}));
  return [...a, ...s, ...u];
}
const SEC = [['num', '이번 숫자와 공시에서 나온 질문'], ['page', '노몬이 답을 찾아 둔 것'], ['usual', '업종에서 늘 나오는 질문']];

export const MineBar = ({on, flip}) => <p className="mb">{on ? '내가 넣은 2026년 4분기 숫자로 만들었어요.' : '공시된 2026년 3분기 숫자로 만들었어요.'}<button type="button" onClick={flip}>{on ? '공시된 3분기로 보기' : '내 4분기 숫자로 보기'}</button></p>;
export function AskMid({L, sel, setSel, memo, who, bar}) {
  const on = L.some(x => x.id === sel) ? sel : L[0]?.id, show = L.filter(x => !who || x.who === who); let n = 0;
  return <div className="ak">{bar}{SEC.map(([k, h]) => { const a = show.filter(x => x.sec === k); return a.length > 0 && <section key={k}><h2>{h} <small>{a.length}개</small></h2><ol>{a.map(x => { n++; return <li key={x.id}><button type="button" aria-pressed={on === x.id} onClick={() => setSel(x.id)}><i>{n}</i><span className="aq">{x.q}</span>{x.ev && <span className="ae">{x.ev.slice(0, 3).map(([l, v, w]) => <span key={l}>{l} <b>{v}</b>{w && `, 이전 ${w}`}</span>)}</span>}{x.a && <span className="ae">{x.a}</span>}<span className="aw">{x.who || ''}{memo[x.id] && <em>답 적음</em>}</span></button></li>; })}</ol></section>; })}</div>;
}

export function AskLeft({L, who, setWho, memo}) {
  const W = ['재무 책임자', '대표', '사업 책임자'], done = L.filter(x => memo[x.id]).length;
  return <section className="pl akl"><h3>답할 사람<small>{done ? `${done}개 적음` : ''}</small></h3><ul><li><button type="button" aria-pressed={!who} onClick={() => setWho('')}>모두<small>{L.length}</small></button></li>{W.map(w => <li key={w}><button type="button" aria-pressed={who === w} onClick={() => setWho(w)}>{w}<small>{L.filter(x => x.who === w).length}</small></button></li>)}</ul></section>;
}

export function AskSide({L, sel, D, Q, f, c, ch, memo, setMemo, toNum, go, see}) {
  const x = L.find(z => z.id === sel) || L[0]; if (!x) return null; const v = memo[x.id] || '';
  const Src = () => (x.quote ? <div className="tsrc"><h3>원문</h3><Quote q={x.quote} hit={x.hit} /><File f={f} /></div> : !x.src ? null : x.src[0] === 'm' || x.src[0] === 'b' ? <FactSide f={f} sel={{k: x.src[0], i: x.src[1]}} go={see} /> : <GenSumSide c={null} f={f} ch={ch} sel={x.src[0] + x.src[1]} toNum={toNum} go={go} see={see} />);
  return <><div className="tsrc aks">{x.sec !== 'page' && <p className="akq">{x.q}</p>}
    {x.ev && <><h3>질문이 나온 숫자</h3><table><tbody>{x.ev.map(([l, a, b, k]) => <tr key={l}><th scope="row">{k ? <button type="button" onClick={() => toNum(k)}>{l}</button> : l}</th><td>{b}</td><td><b>{a}</b></td></tr>)}</tbody></table></>}
    {x.sp && <div className="akp"><Spark v={Q.slice(-12).map(q => D[q]?.[x.sp] ?? null)} line={['opm', 'invd', 'ard', 'debt'].includes(x.sp)} /><span>{Q.at(-12).slice(0, 4)}년 {Q.at(-12).slice(5)}분기부터 12개 분기</span></div>}
    {x.n?.length > 0 && <><h3>이어서 나올 질문</h3><ul className="akn">{x.n.map(z => <li key={z}>{z}</li>)}</ul></>}
    <h3><label htmlFor="akm">답 메모</label><small>{v ? `${v.length}자` : ''}</small></h3><textarea id="akm" value={v} rows={v ? 6 : 3} onChange={e => setMemo(x.id, e.target.value)} placeholder="답할 숫자와 까닭" /></div>
    {x.sec === 'page' ? <SumSide c={c} sel={`q${x.i}`} toNum={toNum} /> : <Src />}</>;
}
export const askSheet = (L, memo) => [['번호', '질문', '나온 숫자', '이어서 나올 질문', '답할 사람', '답 메모'], ...L.map((x, i) => [i + 1, x.q, (x.ev || []).map(([l, a, b]) => `${l} ${a}${b ? ` (전 ${b})` : ''}`).join(' / ') || x.a || '', (x.n || []).join(' / '), x.who || '', memo[x.id] || ''])];

/* 대본: 가운데는 말할 글, 오른쪽은 그 문단의 숫자와 뒤에 나올 질문 */
const Area = ({v, on, ...p}) => <textarea value={v} rows={1} ref={e => { if (e && !CSS.supports('field-sizing', 'content')) { e.style.height = 'auto'; e.style.height = `${e.scrollHeight}px`; } }} onChange={e => on(e.target.value)} {...p} />;
export function ScriptMid({S, sel, setSel, memo, setMemo, bar}) {
  if (!S.length) return <p className="tnone">2026년 3분기 숫자가 아직 없어서 대본을 만들지 못했어요.</p>;
  const n = talk(S, memo), left = S.filter(x => x.blank && !memo['b:' + x.id]).length, on = S.some(x => x.id === sel) ? sel : (S[1] || S[0]).id;
  return <div className="sc">{bar}<header><h2>발표 대본</h2><p>지금 {n.toLocaleString('ko-KR')}자, 읽으면 {Math.max(1, Math.round(n / 300))}분쯤 (1분에 300자).{left > 0 && ` 직접 쓸 곳이 ${left}군데 남았어요.`}</p></header>
    <ol>{S.map(x => { const o = x.s.join(' '), v = memo['p:' + x.id] ?? o; return <li key={x.id} className={on === x.id ? 'on' : ''} onFocus={() => on !== x.id && setSel(x.id)} onClick={() => on !== x.id && setSel(x.id)}><div className="sh2"><b>{x.h}</b><span>{x.who}</span>{v !== o && <button type="button" onClick={() => setMemo('p:' + x.id, null)}>처음 문장으로</button>}</div>
      <div>{o && <Area v={v} on={z => setMemo('p:' + x.id, z === o ? null : z)} aria-label={`${x.h} 문장`} />}{x.blank && <Area className="bl" v={memo['b:' + x.id] || ''} on={z => setMemo('b:' + x.id, z)} placeholder={x.blank} aria-label={`${x.h}, 직접 쓸 것`} />}</div></li>; })}</ol></div>;
}
export function ScriptSide({S, L, sel, D, f, c, ch, toNum, go, see, ask}) {
  const x = S.find(z => z.id === sel) || S[1] || S[0]; if (!x) return null; const Qs = L.filter(z => x.ask.includes(z.id) || (z.sec === 'usual' && (x.id === 'next' ? z.who !== '사업 책임자' : x.id === 'biz' && z.who === '사업 책임자'))), q3 = x.n.some(r => r[2] || r[3]);
  return <><div className="tsrc aks"><h2>{x.h}</h2>{x.n.length > 0 && <><h3>이 문단의 숫자</h3><table>{q3 && <thead><tr><th /><td>1년 전</td><td>앞 분기</td><td>이번</td></tr></thead>}<tbody>{x.n.map(([l, a, b, y, k], i) => <tr key={i}><th scope="row">{k ? <button type="button" onClick={() => toNum(k)}>{l}</button> : l}</th>{q3 && <><td>{y}</td><td>{b}</td></>}<td><b>{a}</b></td></tr>)}</tbody></table></>}
    {(x.ask.length > 0 || Qs.length > 0) && <h3>이 말 뒤에 나올 질문</h3>}{!x.ask.length && !Qs.length ? null : Qs.length ? <ul className="akn aka">{Qs.map(z => <li key={z.id}><button type="button" onClick={() => ask(z.id)}>{z.q}</button></li>)}</ul> : <p className="tno">숫자와 공시에서 따로 걸린 것이 없어요.</p>}</div>
    {x.d && <GenSumSide c={null} f={f} ch={ch} sel={x.d} toNum={toNum} go={go} see={see} />}</>;
}
