// 엑셀 읽기 시험. node tools/test_xl.mjs
import {num, unitOf, tidy, guess, shape, solve, kindOf, readBook, pastDiff, cogsBy} from '../src/proxl.js';
let n = 0; const ok = (x, w) => { n++; if (!x) { console.error('틀림', w); process.exit(1); } }, P = r => solve(shape(r)), name = (r, k) => { const p = P(r)[k]; return p ? p.name + (p.st === 'ask' ? '?' : '') : null; };
ok(num('(1,234)') === -1234 && num('△5') === -5 && num('-') === 0 && num('제 5기') === null && num('') === null, '숫자');
ok(unitOf([['(단위 : 천, USD)']]).cur === 'USD' && unitOf([['(단위 : 천, USD)']]).mul === 1e3 && unitOf([['(단위: 백만원)']]).mul === 1e6 && unitOf([['매출', 1]]).mul === null, '단위');
for (const [a, k] of [['매출액', 'rev'], ['Ⅰ. 영업수익 (주4,5)', 'rev'], ['세후이익', 'ni'], ['자기자본', 'eq'], ['판관비 계', 'sga'], ['영업이익(손실)', 'op'], ['Net sales', 'rev'], ['Capital expenditures', 'capex'], ['당기순이익(손실)', 'ni']]) ok(guess(a)?.k === k && guess(a).p >= .8, a);
for (const a of ['제품매출', '영업이익률', '매출 예산', '지배기업 소유주지분', '총계', '분기', 'Service revenue', '특수관계자 매출채권', '매출총이익률', '법인세차감전순이익', 'Operating expenses and cost of services']) ok(!(guess(a)?.p >= .5), a);
for (const [a, k] of [['현금', 'cash'], ['매출액(원)', 'rev'], ['영업손익(원)', 'op'], ['재고자산(원)', 'inv']]) ok(guess(a)?.k === k && guess(a).p >= .8, a);
ok(!(guess('영업이익(IFRS16 제외)')?.p >= .5), '뜻이 다른 괄호');
const T = [['(단위: 백만원)', '2026', '2025'], ['매출액', 100000, 90000], ['매출원가', -60000, -55000], ['총이익 아무이름', 40000, 35000], ['판관비', 25000, 24000], ['영업이익(조정)', 16000, 12000], ['영업이익', 15000, 11000]];
ok(name(T, 'gp') === '총이익 아무이름', '셈으로 찾기'); ok(name(T, 'op') === '영업이익', '조정 아닌 줄'); ok(P(T).cogs.v[0] === 60000, '비용의 부호'); ok(shape(T).heads.join() === '2026,2025', '해가 적힌 머리');
ok(name([['매출액', 100, 90], ['매출액', 300, 280], ['영업이익', 10, 9]], 'rev')?.endsWith('?'), '같은 이름 둘이면 묻기');
ok(Object.keys(P([['이름', '전화'], ['김', '010']])).length === 0 && Object.keys(P([])).length === 0, '빈 표'); ok(kindOf('BS', shape(T))[0] === 'BS', '시트 이름');
/* 지난 분기 값이 앱과 다른 칸 (넥센타이어 판관비 1,810 과 1,929 꼴), 원가 줄이 없는 표 */
const D9 = {'2026Q3': {rev: 8000, sga: 1929, op: 500, cogs: 5571}, '2025Q4': {rev: 7000, sga: 1700}, n9: {rev: [23500]}}, book = (h, r) => readBook([{name: '손익', rows: [['(단위: 억원)', ...h.map(() => '')], ['과목', ...h], ...r]}], {fs: '연결', past: D9['2026Q3']}), H3 = ['2025년 4분기', '2026년 3분기', '2026년 4분기'];
ok(JSON.stringify(pastDiff(book(H3, [['매출액', 7000, 8000, 8100], ['판매비와관리비', 1700, 1810, 1900], ['영업이익', 400, 500, 510]]), D9, {fs: '연결'})) === '[["sga","2026Q3",1810,1929]]', '지난 분기 값이 다름');
ok(pastDiff(book(H3, [['매출액', 7000.4, 23500, 8100], ['판매비와관리비', 1701, 1929.4, 1900]]), D9).length === 0, '반올림과 누적은 다르다고 하지 않음'); ok(pastDiff(book(['2025년 누적', '2026년 3분기 예산', '2026년 4분기'], [['매출액', 1, 2, 8100], ['영업이익', 1, 2, 3]]), D9).length === 0, '누적과 예산 열은 보지 않음');
ok(cogsBy(8100, 2100) === 6000 && cogsBy(null, 1) === null && cogsBy(100, 120) === null && cogsBy(100, -20) === 120, '매출총이익으로 원가');
console.log('시험', n, '개 모두 맞음');
