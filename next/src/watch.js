// 관심 회사. 저장은 store.js 가 맡는다. 데스크의 관심 기업과 같은 목록이다
import {useStored, set} from './store';
export function useWatch() {
  const list = useStored('watch');
  return [list, t => set('watch', v => (v.includes(t) ? v.filter(x => x !== t) : [...v, t]))];
}
