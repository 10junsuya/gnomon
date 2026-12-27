/* 전문 용어 풀이. 화면의 글에서 용어(proterms.js)를 찾아 점선 밑줄을 긋고, 누르면 오른쪽 칸에 뜻, 셈법, 지금 값을 보여 준다.
   다른 화면의 코드를 고치지 않는다: 글은 그대로 두고 브라우저의 글자 칠하기(CSS Custom Highlight)로 밑줄만 얹는다. 거는 자리는 pro-entry.jsx 한 줄.
   - 밑줄은 한 화면 높이에 같은 말 하나만. 이름표 전체가 단추인 자리(표의 줄 이름 등)는 원래 하던 일을 하게 두고, 그때 오른쪽 칸 제목에 밑줄이 간다
   - 다른 곳을 누르거나 백스페이스를 누르면 앞에 보던 오른쪽 칸이 그대로 나온다. 맨 아래 "용어 풀이"는 이 화면에 나온 말을 모두 보여 준다(자판으로도 쓸 수 있게) */
import {Component, useEffect, useRef, useState} from 'react';
import {createPortal} from 'react-dom';
import {TERMS, findTerms} from './proterms.js';
import {valueOf} from './protermval.js';
import './proterm.css';

const PANE = ['.tmid', '.tright'], NOT = 'svg, input, textarea, select, a, .lexs, script, style, [contenteditable]', OK = typeof CSS !== 'undefined' && CSS.highlights && typeof Highlight !== 'undefined';
/* 이 자리의 말이 단추의 이름표인가(그러면 단추가 하던 일을 한다), 문장 속의 말인가 */
const label = (el, n) => { const b = el.closest('button, [role=tab], label'); if (!b) return false; const L = b.textContent.trim().length; return L < 16 || n / L > .4; };
/* 화면의 글을 훑는다: 밑줄 그을 자리와, 이 화면에 나온 말 전부 */
export function scan(root = document) {
  const R = [], all = new Set();
  for (const q of PANE) { const pane = root.querySelector(q); if (!pane) continue; const last = new Map(), w = document.createTreeWalker(pane, NodeFilter.SHOW_TEXT); let n;
    while ((n = w.nextNode())) { const F = findTerms(n.data); if (!F.length) continue; const el = n.parentElement; if (!el || el.closest(NOT)) continue;
      for (const [a, z, id] of F) { all.add(id); if (TERMS[id].easy || label(el, z - a)) continue; const r = document.createRange(); r.setStart(n, a); r.setEnd(n, z); const b = r.getBoundingClientRect(); if (!b.width) continue; if (last.has(id) && b.top - last.get(id) < innerHeight * .8 && b.top >= last.get(id)) continue; last.set(id, b.top); R.push({r, id}); } } }
  return {R, all: [...all]};
}
const inside = (r, x, y) => { for (const b of r.getClientRects()) if (x >= b.left - 1 && x <= b.right + 1 && y >= b.top - 2 && y <= b.bottom + 3) return true; return false; };
const Words = ({ids, open}) => <ul className="lexw">{ids.map(i => <li key={i}><button type="button" className="open" onClick={() => open(i)}>{TERMS[i].n}</button></li>)}</ul>;

function Panel({id, all, open, shut}) {
  const t = id === -1 ? null : TERMS[id], [v, setV] = useState(null), top = useRef(null);
  useEffect(() => { let on = 1; setV(null); if (t?.v) valueOf(t).then(x => on && setV(x || {none: 1}), () => on && setV({none: 1})); top.current?.focus({preventScroll: true}); return () => { on = 0; }; }, [id]);
  const more = t ? [...new Set(findTerms(`${t.d} ${t.how}`).map(x => x[2]))].filter(i => i !== id && !TERMS[i].easy).slice(0, 6) : [];
  return <><div className="ttab"><button type="button" aria-selected="true">용어 풀이</button></div><div className="tsrc" aria-live="polite">
    {t ? <><h2 ref={top} tabIndex={-1}>{t.n}{t.w.length > 1 && /^[A-Za-z]/.test(t.w[1]) && !t.w[1].includes('(') ? ` (${t.w[1]})` : ''}</h2><p className="lexd">{t.d}</p>
      {t.how && <><h3>셈법</h3><p className="how">{t.how}</p></>}
      {v && !v.none && <><h3>{v.who} <small>{v.when}</small></h3>{v.rows && <table className="mk0"><tbody>{v.rows.map(([n, x]) => <tr key={n}><th scope="row">{n}</th><td><b>{x}</b></td></tr>)}</tbody></table>}{v.say && <p className="how">{v.say}</p>}{v.link && <p><a className="open" href={v.link} target="_blank" rel="noopener noreferrer">공시 원문 열기</a></p>}</>}
      {more.length > 0 && <><h3>풀이에 나온 말</h3><Words ids={more} open={open} /></>}
      <p className="tno">{t.src && <>이 말의 기준: {t.src.url ? <a className="tlink" href={t.src.url} target="_blank" rel="noopener noreferrer">{t.src.name}</a> : t.src.name}. </>}풀이는 노몬이 쉬운 말로 썼어요.</p></>
      : <><h2 ref={top} tabIndex={-1}>이 화면에 나온 말 <small>{all.length}개</small></h2>{all.length ? <Words ids={[...all].sort((a, b) => TERMS[a].n.localeCompare(TERMS[b].n, 'ko'))} open={open} /> : <p className="tno">풀어 둔 말이 이 화면에는 없어요.</p>}</>}
    <p><button type="button" className="tlink" onClick={shut}>닫기</button></p></div></>;
}

class Quiet extends Component { state = {e: 0}; static getDerivedStateFromError() { return {e: 1}; } render() { return this.state.e ? null : this.props.children; } }   // 풀이가 멈춰도 화면은 그대로 둔다
export default function ProTerm() { return <Quiet><Layer /></Quiet>; }
function Layer() {
  const [sel, setSel] = useState(null), [host, setHost] = useState(null), [foot, setFoot] = useState(null), hit = useRef([]), all = useRef([]), now = useRef(null); now.current = sel;
  const shut = () => setSel(null), open = id => { const h = document.querySelector('.tright'); if (!h) return; setHost(h); setSel({id, all: all.current}); };
  useEffect(() => {
    let tm = 0, raf = 0; const paint = () => { tm = 0; const f = document.querySelector('.tfoot'); setFoot(x => (x === f ? x : f)); if (now.current && !document.querySelector('.tright > .lexs')) { setSel(null); } const S = scan(); hit.current = S.R; if (!now.current) all.current = S.all; if (OK) CSS.highlights.set('lex', new Highlight(...S.R.map(x => x.r))); };
    const later = () => { if (!tm) tm = setTimeout(paint, 160); }, mo = new MutationObserver(later); mo.observe(document.body, {childList: true, subtree: true, characterData: true}); later();
    const at = e => hit.current.find(x => x.r.startContainer.isConnected && inside(x.r, e.clientX, e.clientY) && !e.target.closest?.('.lexs'));
    const click = e => { if (e.button || e.target.closest?.('.lexs, .lexb')) return; const x = at(e); if (x && e.detail < 2) { e.preventDefault(); e.stopPropagation(); open(x.id); } else if (now.current) setSel(null); };
    const move = e => { if (raf) return; raf = requestAnimationFrame(() => { raf = 0; document.documentElement.classList.toggle('lexh', !!at(e)); }); };
    const key = e => { if (!now.current) return; if (['Backspace', 'Escape'].includes(e.key) && !e.target.closest?.('input, textarea')) { e.preventDefault(); e.stopImmediatePropagation(); setSel(null); } else if (e.key.startsWith('Arrow')) setSel(null); };
    const size = () => later(); document.addEventListener('click', click, true); document.addEventListener('mousemove', move, {passive: true}); window.addEventListener('keydown', key, true); window.addEventListener('resize', size); window.addEventListener('popstate', shut);
    return () => { clearTimeout(tm); mo.disconnect(); CSS.highlights?.delete('lex'); document.removeEventListener('click', click, true); document.removeEventListener('mousemove', move); window.removeEventListener('keydown', key, true); window.removeEventListener('resize', size); window.removeEventListener('popstate', shut); };
  }, []);
  useEffect(() => { if (!host) return; if (sel) { host.dataset.lex = '1'; host.scrollTop = 0; } else delete host.dataset.lex; return () => { delete host.dataset.lex; }; }, [sel, host]);
  return <>{sel && host && createPortal(<div className="lexs"><Panel key={sel.id} id={sel.id} all={sel.all} open={open} shut={shut} /></div>, host)}{foot && createPortal(<button type="button" className="lexb" onClick={() => open(-1)}>용어 풀이</button>, foot)}</>;
}
