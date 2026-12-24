// 회사 찾기: 이름, 기호, 별명, 분야로 찾아 회사 페이지를 연다. 이름만 있는 곳에서 회사 페이지 주소도 여기서 만든다
import {useState, useId} from 'react';
import LIST from './coindex.json';
import NICK from './alias.json';   // 회사 → 한국 종목 번호, 줄임말, 영어 이름

/* 띄어쓰기와 기호는 지우고 견준다 */
const norm = s => s.toLowerCase().replace(/[\s·,.()&\-']/g, '');
const KEY = LIST.map(c => ({c, n: norm(c[1]), t: norm(c[0]), k: [...(NICK[c[0]] || '').split(' ').filter(Boolean).map(norm), norm(NICK[c[0]] || '')].filter(Boolean), cat: norm(c[2]), tag: norm(c[4]), all: (c[2] + ' ' + c[4]).toLowerCase()}));
/* 한 글자쯤 틀린 말. 세 글자가 넘을 때만 */
const near = (a, b) => { if (a.length < 4 || Math.abs(a.length - b.length) > 1) return false; let p = [...Array(b.length + 1).keys()]; for (let i = 1; i <= a.length; i++) { const r = [i]; for (let j = 1; j <= b.length; j++) r[j] = Math.min(p[j] + 1, r[j - 1] + 1, p[j - 1] + (a[i - 1] !== b[j - 1])); p = r; } return p[b.length] <= 1; };
/* [맞은 까닭, 회사] 를 가까운 순서로. 여러 낱말이면 분야와 하는 일에서 모두 맞는 곳 */
export function search(q, max = 8) {
  const s = norm(q); if (!s) return {hits: [], total: 0, guess: false};
  const words = q.toLowerCase().trim().split(/\s+/);
  let r = KEY.map(x => { const v = x.n === s || x.t === s || x.k.includes(s) ? 0 : x.n.startsWith(s) ? 1 : x.t.startsWith(s) || x.n.includes(s) || (s.length > 1 && x.k.some(k => k.startsWith(s))) ? 2 : x.cat.includes(s) ? 3 : x.tag.includes(s) || (words.length > 1 && words.every(w => x.all.includes(w) || x.n.includes(w))) ? 4 : 9; return [v, x]; }).filter(x => x[0] < 9);
  const guess = !r.length; if (guess) r = KEY.filter(x => near(s, x.n) || x.k.some(k => near(s, k))).map(x => [5, x]);
  r.sort((a, b) => a[0] - b[0]);
  return {hits: r.slice(0, max).map(([v, x]) => ({c: x.c, why: v === 3 ? x.c[2] : v === 4 ? x.c[4].split(' · ').find(p => words.some(w => p.toLowerCase().includes(w))) || x.c[2] : ''})), total: r.length, guess};
}

const BYNAME = new Map(LIST.map(c => [c[1], c[0]])), HAS = new Set(LIST.map(c => c[0]));
const ALIAS = {OpenAI: 'OPENAI', '어플라이드': 'AMAT', '동진쎄미켐': '005290', '한미반도체': '042700', ASE: 'ASX', '네이버': '035420', '네이버클라우드': '035420', '구글': 'GOOGL', '아마존 AWS': 'AMZN', 'LG AI연구원': '003550', '이튼': 'ETN', '삼성전자 파운드리': '005930'};
export const coHref = t => `?s=co&t=${encodeURIComponent(t)}`;
export const tickOf = n => { const t = HAS.has(n) ? n : BYNAME.get(n) || ALIAS[n]; return t && HAS.has(t) ? t : ''; };
/* 회사 페이지가 있으면 링크, 없으면 글자 */
export const CoA = ({n, t, className, children}) => { const k = t && HAS.has(t) ? t : tickOf(n); return k ? <a className={className} href={coHref(k)}>{children || n}</a> : <span className={'noco ' + (className || '')}>{children || n}</span>; };

export default function Find({label, big, placeholder}) {
  const [q, setQ] = useState(''), [i, setI] = useState(0), id = useId();
  const {hits, total, guess} = search(q), s = q.trim();
  const go = c => { location.href = coHref(c[0]); };
  const input = <input className={'field' + (big ? ' big' : '')} type="text" role="combobox" name="find" aria-label={label ? undefined : '회사 검색'} aria-expanded={hits.length > 0} aria-controls={id} aria-activedescendant={hits.length ? id + i : undefined}
    value={q} placeholder={placeholder} autoComplete="off" onChange={e => { setQ(e.target.value); setI(0); }}
    onKeyDown={e => {
      if (e.key === 'ArrowDown') { e.preventDefault(); setI(x => Math.min(x + 1, hits.length - 1)); }
      if (e.key === 'ArrowUp') { e.preventDefault(); setI(x => Math.max(x - 1, 0)); }
      if (e.key === 'Enter' && hits[i]) go(hits[i].c);
      if (e.key === 'Escape') setQ('');
    }} />;
  return (
    <div className={'combo' + (big ? '' : ' topf')}>
      {label ? <label className="find">{label}{input}</label> : input}
      {hits.length > 0 && <ul className="opts" role="listbox" id={id}>{guess && <li className="oh" role="presentation">혹시 이 회사를 찾으세요?</li>}{hits.map(({c, why}, k) => <li key={c[0]} id={id + k} role="option" aria-selected={k === i} onMouseEnter={() => setI(k)} onMouseDown={e => { e.preventDefault(); go(c); }}><b>{c[1]}</b><span>{why || c[0]}</span></li>)}{total > hits.length && <li className="oh" role="presentation">모두 {total}곳 가운데 {hits.length}곳이에요. 더 적으면 좁혀져요</li>}</ul>}
      {s && !hits.length && <p className="opts nohit" role="status">'{s}'에 맞는 회사가 없어요. 이름이나 종목 번호로 적어 보세요</p>}
    </div>);
}
