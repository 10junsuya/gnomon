/* 실적 발표 준비에서 고른 질문. 여기로는 질문 번호만 들어오고, 질문 글과 메모와 내 숫자는 들어오지 않는다(ProAsk 는 store 를 직접 부르지 않는다) */
import {get, set, useStored} from './store';
export const picksOf = key => get('pick')?.[key] || [];
export const usePicks = key => { const a = useStored('pick')?.[key] || []; return [a, id => set('pick', o => { const c = o?.[key] || [], n = {...o}; delete n[key]; return {...n, [key]: c.includes(id) ? c.filter(z => z !== id) : [...c, id]}; }), () => set('pick', o => { const n = {...o}; delete n[key]; return n; })]; };
