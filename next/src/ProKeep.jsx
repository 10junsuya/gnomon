// 실적 발표 준비에서 쓴 것을 잃지 않게 하는 칸들: 저장이 안 될 때 알림, 지난 분기 메모 가져오기, 파일로 받기와 넣기
import {useEffect, useState} from 'react';
import {useStore, save, failed, probe, backup, restore} from './prostore';
const KEY = 'gnomon-ask', Q3 = '2026Q3';
/* 저장이 안 될 때 */
export function SaveWarn() {
  const [, tick] = useState(0); useEffect(() => { probe(); tick(1); }, []); useStore(KEY); const b = failed(); if (!b) return null;
  return <div className="svw" role="alert"><p><b>{b === 'full' ? '이 브라우저의 저장 공간이 꽉 찼어요.' : '이 브라우저가 저장을 막고 있어요.'}</b> 지금 쓰는 메모, 대본, 내 숫자는 창을 닫거나 새로 고치면 사라져요. {b === 'full' ? '다른 사이트의 저장 자료를 지우거나, ' : '시크릿 창이나 쿠키를 막는 설정이면 풀거나, '}파일로 받아 두세요.</p><button type="button" onClick={() => backup('', '')}>지금 쓴 것 내려받기</button></div>;
}
/* 지난 분기에 써 둔 메모 가져오기. 고친 문장은 그 분기 숫자가 들어 있어 가져오지 않는다 */
export function Carry({k}) {
  const m = useStore(KEY), [c, q] = (k || '').split('|'); if (!q || q === Q3) return null; const a = m[`${c}|${Q3}`] || {}, b = m[k] || {}, L = Object.keys(a).filter(id => !/^(p|o|q):/.test(id) && !b[id]); if (!L.length || b['q:carry']) return null; const n = L.filter(id => !id.startsWith('b:')).length, z = L.length - n;
  return <p className="mb">3분기에 쓴 {[n && `답 메모 ${n}개`, z && `대본에 직접 쓴 말 ${z}군데`].filter(Boolean).join(', ')}가 있어요.<button type="button" onClick={() => save(KEY, o => ({...o, [k]: {...Object.fromEntries(L.map(id => [id, a[id]])), ...o[k], 'q:carry': '1'}}))}>4분기로 가져오기</button><button type="button" onClick={() => save(KEY, o => ({...o, [k]: {...o[k], 'q:carry': '1'}}))}>그냥 두기</button></p>;
}
/* 쓴 것을 파일로 간직하기 */
export function Keep({t, name}) {
  const [msg, say] = useState(''), on = async e => { const f = e.target.files?.[0]; e.target.value = ''; if (!f) return; try { const n = await restore(f); say(n ? `${n}칸을 넣었어요.` : '새로 넣을 것이 없어요. 이미 다 있어요.'); } catch (x) { say(x.message); } };
  return <section className="pl kp"><h3>쓴 것 간직하기</h3><p>메모, 대본, 내 숫자는 이 브라우저에만 있어요. 다른 컴퓨터로 옮기거나 지워질 때를 대비해 파일로 받아 두세요.</p><ul><li><button type="button" onClick={() => backup(t, name)}>이 회사 것 받기</button></li><li><button type="button" onClick={() => backup('', '')}>모든 회사 것 받기</button></li><li><label>받은 파일 넣기<input type="file" accept=".json" onChange={on} /></label></li></ul>{msg && <p role="status">{msg}</p>}</section>;
}
