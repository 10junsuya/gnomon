/* 산업 화면끼리 오가는 자리: 반도체, 은행, 조선. 아직 켜지 않았다. 켜려면 아래 한 줄만 true 로 바꾼다 */
export const ON = false;
const L = [['semi', '반도체', ''], ['bank', '은행', '&i=bank'], ['ship', '조선', '&i=ship']];
export default function IndMenu({now}) { return !ON || window.PRODEMO ? null : <label className="ioth">산업<select value={now} onChange={e => { location.href = `?s=pro&p=ind${L.find(x => x[0] === e.target.value)[2]}`; }}>{L.map(([k, t]) => <option key={k} value={k}>{t}</option>)}</select></label>; }
