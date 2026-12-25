/* 장부를 읽는 함수는 앱과 같은 것을 써요: src/projb.js. 여기에는 찾기와 오늘이 쓰는 것만 있어요 */
export * from '../../src/projb.js';
/* 오늘 화면: 새 공시가 장부의 어느 줄에 닿는가, 앞에 한 말과 달라졌는가 */
export const touch = (J, no) => { const e = J.event.find(x => x.src?.[0]?.doc === no || (x.fix || []).some(f => f.no === no)); return e ? {hit: e.hit, how: e.how, fix: e.fix || [], chg: e.chg || []} : null; };
/* 찾기: 표지로 고르기. want = {fx: 1, inv: 1, acq: 0} */
export const seek = (I, want) => Object.keys(I).filter(c => Object.entries(want).every(([k, v]) => !!I[c][k] === !!v));
