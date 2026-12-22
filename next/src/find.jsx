// 회사 찾기: 이름, 기호, 분야로 찾아 회사 페이지를 연다. 이름만 있는 곳에서 회사 페이지 주소도 여기서 만든다
import {useState, useId} from 'react';
import LIST from './coindex.json';

const BYNAME = new Map(LIST.map(c => [c[1], c[0]])), HAS = new Set(LIST.map(c => c[0]));
const ALIAS = {OpenAI: 'OPENAI', '어플라이드': 'AMAT', '동진쎄미켐': '005290', '한미반도체': '042700', ASE: 'ASX', '네이버': '035420', '네이버클라우드': '035420', '구글': 'GOOGL', '아마존 AWS': 'AMZN', 'LG AI연구원': '003550', '이튼': 'ETN', '삼성전자 파운드리': '005930'};
export const coHref = t => `?s=co&t=${encodeURIComponent(t)}`;
export const tickOf = n => { const t = HAS.has(n) ? n : BYNAME.get(n) || ALIAS[n]; return t && HAS.has(t) ? t : ''; };
/* 회사 페이지가 있으면 링크, 없으면 글자 */
export const CoA = ({n, t, className, children}) => { const k = t && HAS.has(t) ? t : tickOf(n); return k ? <a className={className} href={coHref(k)}>{children || n}</a> : <span className={'noco ' + (className || '')}>{children || n}</span>; };

export default function Find({label, big, placeholder}) {
  const [q, setQ] = useState(''), [i, setI] = useState(0), id = useId();
  const s = q.trim().toLowerCase();
  const rank = c => (c[1].toLowerCase().startsWith(s) || c[0].toLowerCase() === s ? 0 : c[1].toLowerCase().includes(s) || c[0].toLowerCase().startsWith(s) ? 1 : c[2].toLowerCase().includes(s) || c[4].toLowerCase().includes(s) ? 2 : 9);
  const hits = s ? LIST.map(c => [rank(c), c]).filter(x => x[0] < 9).sort((a, b) => a[0] - b[0]).slice(0, 8).map(x => x[1]) : [];
  const go = c => { location.href = coHref(c[0]); };
  const input = <input className={'field' + (big ? ' big' : '')} type="text" role="combobox" name="find" aria-label={label ? undefined : '회사 검색'} aria-expanded={hits.length > 0} aria-controls={id} aria-activedescendant={hits.length ? id + i : undefined}
    value={q} placeholder={placeholder} autoComplete="off" onChange={e => { setQ(e.target.value); setI(0); }}
    onKeyDown={e => {
      if (e.key === 'ArrowDown') { e.preventDefault(); setI(x => Math.min(x + 1, hits.length - 1)); }
      if (e.key === 'ArrowUp') { e.preventDefault(); setI(x => Math.max(x - 1, 0)); }
      if (e.key === 'Enter' && hits[i]) go(hits[i]);
      if (e.key === 'Escape') setQ('');
    }} />;
  return (
    <div className={'combo' + (big ? '' : ' topf')}>
      {label ? <label className="find">{label}{input}</label> : input}
      {hits.length > 0 && <ul className="opts" role="listbox" id={id}>{hits.map((c, k) => <li key={c[0]} id={id + k} role="option" aria-selected={k === i} onMouseEnter={() => setI(k)} onMouseDown={e => { e.preventDefault(); go(c); }}><b>{c[1]}</b><span>{c[0]}</span></li>)}</ul>}
      {s && !hits.length && <p className="opts nohit" role="status">'{q}'에 맞는 회사가 없어요</p>}
    </div>);
}
