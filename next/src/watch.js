// 관심 회사: 이 브라우저에만 저장한다. 저장소를 못 쓰는 환경에서는 화면을 떠날 때까지만 기억한다.
import {useState} from 'react';
const KEY = 'nomon.watch';
let mem = [];
const read = () => { try { return JSON.parse(localStorage.getItem(KEY)) || []; } catch { return mem; } };
const write = v => { mem = v; try { localStorage.setItem(KEY, JSON.stringify(v)); } catch { /* 저장소 없음 */ } };
export function useWatch() {
  const [list, setList] = useState(read);
  const toggle = t => { const v = list.includes(t) ? list.filter(x => x !== t) : [...list, t]; write(v); setList(v); };
  return [list, toggle];
}
