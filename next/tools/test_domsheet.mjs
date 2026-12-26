// 제품 탭을 엑셀 줄로 옮기는 것. node tools/test_domsheet.mjs
import {won, pct, plain, tableRows} from '../src/prodomsheet.js';
let n = 0; const ok = (x, w) => { n++; if (!x) { console.error('틀림', w); process.exit(1); } }, eq = (a, b, w) => ok(JSON.stringify(a) === JSON.stringify(b), `${w}: ${JSON.stringify(a)}`);
eq(['187조 9,673억', '−30조 1,146억', '139억', '3조', '56.3%', '2.2년', ''].map(won), [1879673, -301146, 139, 30000, null, null, null], '돈'); eq(['56.3%', '−9.0%', '+11.7%', '3억'].map(pct), [56.3, -9, 11.7, null], '비율'); eq(['56,283', '−1.5', '12월'].map(plain), [56283, -1.5, null], '수');
const T = (H, B) => { const r = (tag, a) => ({parentNode: {tagName: tag}, cells: a.map(x => (Array.isArray(x) ? {innerText: x[0], colSpan: x[1], rowSpan: x[2] || 1} : {innerText: x, colSpan: 1, rowSpan: 1}))}); return {rows: [...H.map(a => r('THEAD', a)), ...B.map(a => r('TBODY', a))]}; };
eq(tableRows(T([['제품', '매출', '비중']], [[['DX 부문', 3]], ['TV', '187조 9,673억', '56.3%'], ['빼기', '−30조 1,146억', '−9.0%'], ['모두', '333조 6,059억', '']])), [['제품', '매출 (억 원)', '비중 (%)'], ['DX 부문', '', ''], ['TV', 1879673, 56.3], ['빼기', -301146, -9], ['모두', 3336059, '']], '돈과 비율 칸');
eq(tableRows(T([[['공장', 1, 2], ['단위', 1, 2], ['생산능력', 1], ['생산실적', 2]], ['2025', '2025', '2024']], [['TV', '천대', '56,283', '44,361', '–']])), [['공장', '단위', '생산능력 2025', '생산실적 2025', '생산실적 2024'], ['TV', '천대', 56283, 44361, '']], '머리 두 줄');
eq(tableRows(T([['재료', '값']], [['가', '3억'], ['나', '알 수 없음']]))[1], ['가', '3억'], '섞이면 글자 그대로');
console.log('시험', n, '개 모두 맞음');
