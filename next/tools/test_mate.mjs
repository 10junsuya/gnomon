// 서로 지우는 금융손익과 기타손익을 한쪽만 말하지 않나 (src/mate.js), 담보와 본문 금액의 표가 이치에 맞나. node tools/test_mate.mjs
import assert from 'assert'; globalThis.PROJB = {A: {niw: {g: [['금융손익', 40424, -9878], ['기타손익', -44067, 10730]]}}, B: {niw: {g: [['금융손익', 5, 4], ['기타손익', -30, 10]]}}};
const {mate, mateAll} = await import('../src/mate.js'); let n = 0; const T = (a, b) => { assert(a, b); n++; };
const s = '영업이익과 방향이 다른 것은 기타손익이 1년 전보다 이익을 약 5조 4,800억 원 더 줄인 영향이 가장 큽니다.'; T(/거꾸로 금융손익은 순이익을 5조 302억 원 늘려서, 둘을 더하면 4,495억 원 줄인 것입니다\.$/.test(mate('A', s)), mate('A', s));
T(mate('B', s) === s, '조금만 지우면 그대로'); T(mate('A', s + ' 금융손익은 늘었습니다.') === s + ' 금융손익은 늘었습니다.', '이미 말했으면 그대로'); T(mateAll('A', ['갑입니다.', s]).length === 3, '대본의 문장으로'); T(mate('A', '매출이 가장 큽니다.') === '매출이 가장 큽니다.', '관계없는 문장');
const fs = await import('fs'), J = f => JSON.parse(fs.readFileSync(new URL(`../src/${f}.json`, import.meta.url))); for (const [t, r] of Object.entries(J('pledge').co)) { T(r.z <= r.h && r.h <= 100 && r.n > 0, t); T(r.e.every(e => /^20\d{6}$/.test(e[0])), t); }
for (const [no, e] of Object.entries(J('evamt').no)) { T(e[0] >= 1 && e[4] < e[0] && ['con', 'inv', 'loan', 'end'].includes(e[2]), no); T(e[5].includes(e[1].replace(/\s+/g, ' ').slice(0, 3)), no + ' 이름이 원문 조각에 있나'); }
console.log('시험', n, '떨어짐 0');
