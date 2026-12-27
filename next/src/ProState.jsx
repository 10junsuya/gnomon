// 개요 맨 위 한 줄: 회생, 부도, 의견거절처럼 다른 숫자보다 먼저 알아야 하는 것
import {stateOf} from './prostate';
import {impOf} from './nowbig';
const dart = no => `https://dart.fss.or.kr/dsaf001/main.do?rcpNo=${no}`;
export function StateBar({t}) {
  const L = stateOf(t); if (!L.length) return null; const [a, ...r] = L, z = impOf(t), Imp = ({x}) => (z && x.k === 'list' ? <> {z.s} <a href={dart(z.no)} target="_blank" rel="noopener noreferrer" title={z.q}>보고서</a></> : null);
  return <section className={'pst' + (a.live && !['warn', 'gc', 'mgmt', 'cons'].includes(a.k) ? ' on' : '')} aria-label="먼저 알아 둘 일"><p><b>{a.t}</b>{a.s} <a href={dart(a.no)} target="_blank" rel="noopener noreferrer" title={a.q}>원문</a><Imp x={a} /></p>
    {r.length > 0 && <ul>{r.map(x => <li key={x.k}>{x.s} <a href={dart(x.no)} target="_blank" rel="noopener noreferrer" title={x.q}>원문</a><Imp x={x} /></li>)}</ul>}</section>;
}
