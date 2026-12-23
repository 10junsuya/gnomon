// 뒤로, 앞으로, 최근 본 회사. 왼쪽 칸 너비에 맞춰 회사 이름 자리가 움직이지 않는다
import {useState, useEffect, useRef} from 'react';

const Icon = ({d, c}) => <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{c && <circle cx="8" cy="8" r="6" />}<path d={d} /></svg>;

export default function ProBack({t, prev, next, recent, label, step, open, n}) {
  const [on, setOn] = useState(false), box = useRef(null);
  useEffect(() => {
    if (!on) return; const off = e => { if (e.key === 'Escape' || (e.type === 'pointerdown' && !box.current?.contains(e.target))) setOn(false); };
    document.addEventListener('pointerdown', off); document.addEventListener('keydown', off); return () => { document.removeEventListener('pointerdown', off); document.removeEventListener('keydown', off); };
  }, [on]);
  return <div className="tback" data-i={n} role="group" aria-label="이동">
    {[[prev, -1, '뒤로', '백스페이스', 'Backspace', 'M13 8H3M7 4L3 8l4 4'], [next, 1, '앞으로', 'Shift+백스페이스', 'Shift+Backspace', 'M3 8h10M9 4l4 4-4 4']].map(([x, d, n1, k, ks, path]) => <button key={n1} type="button" className={d < 0 && x ? 'b' : undefined} disabled={!x} onClick={() => step(d)} title={x ? `${n1}: ${label(x)} (${k})` : undefined} aria-label={x ? `${n1}, ${label(x)}` : n1} aria-keyshortcuts={ks}><Icon d={path} />{d < 0 && x && <span>{x.t === t ? label(x) : x.name}</span>}</button>)}
    <span className="trec" ref={box}><button type="button" disabled={!recent.length} aria-expanded={on} aria-haspopup="true" aria-label="최근 본 회사" title={recent.length ? '최근 본 회사' : undefined} onClick={() => setOn(v => !v)}><Icon c d="M8 4.5V8l2.5 1.5" /></button>
      {on && recent.length > 0 && <div className="trl"><p>최근 본 회사</p><ul>{recent.map(x => <li key={x.t}><button type="button" onClick={() => { setOn(false); open(x); }}><b>{x.name}</b><span>{x.where}</span></button></li>)}</ul></div>}</span></div>;
}
