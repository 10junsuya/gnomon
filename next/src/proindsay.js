/* 산업 화면의 표마다 한 줄: 표에 있는 숫자에서 가장 큰 곳, 가장 작은 곳, 중앙값만 읽는다. 까닭이나 좋고 나쁨은 말하지 않는다 (시험: tools/test_indsay.mjs) */
import {med} from './provsay.js';
const last = s => { const t = String(s).replace(/\s*\([^)]*\)$/, '').trim(), c = t.charCodeAt(t.length - 1); return c >= 0xac00 && c <= 0xd7a3 ? (c - 0xac00) % 28 : /[013678LMNRlmnr]$/.test(t) ? 1 : 0; };
export const iga = s => `${s}${last(s) ? '이' : '가'}`, eun = s => `${s}${last(s) ? '은' : '는'}`;
/* 숫자 뒤의 '로/으로': 조, %, 배, %p 는 '로', 억, 원, 척, 건은 받침이 있어 '으로', 일은 '로' */
export const ro = s => `${s}${/[억원건척]$/.test(s) ? '으로' : '로'}`;
const who = a => (a.length > 3 ? `${a.length}곳이` : iga(a.join(', ')));
/* 행마다 [이름, 값]. 값은 화면에 적힌 꼴로 견준다: 같은 글자면 같은 값이다 */
export function hilo(rows, fmt, what, w = ['높고', '낮아요']) {
  const L = rows.filter(r => r[1] != null && isFinite(r[1])).sort((a, b) => b[1] - a[1]); if (L.length < 2) return '';
  const a = fmt(L[0][1]), z = fmt(L.at(-1)[1]), of = s => L.filter(r => fmt(r[1]) === s).map(r => r[0]); if (a === z) return `${eun(what)} ${L.length}곳이 모두 ${a}예요.`.replace(/([억원건척])예요/, '$1이에요');
  return `${eun(what)} ${who(of(a))} ${ro(a)} 가장 ${w[0]}, ${who(of(z))} ${ro(z)} 가장 ${w[1]}.${L.length > 2 ? ` ${L.length}곳의 중앙값은 ${fmt(med(L.map(r => r[1])))}예요.`.replace(/([억원건척])예요/, '$1이에요') : ''}`;
}
export const BIG = ['크고', '작아요'], MANY = ['많고', '적어요'];
/* 한 줄을 두 때로: [이름, 앞, 뒤]. 몇 곳이 오르고 몇 곳이 내렸는지 */
export function moved(rows, fmt, what, from, w = ['늘고', '줄었어요', '늘었어요']) { const L = rows.filter(r => r[1] != null && r[2] != null), u = L.filter(r => r[2] > r[1] && fmt(r[1]) !== fmt(r[2])).length, d = L.filter(r => r[2] < r[1] && fmt(r[1]) !== fmt(r[2])).length; return L.length < 2 ? '' : `${eun(what)} ${from}보다 ${u && d ? `${u}곳에서 ${w[0]} ${d}곳에서 ${w[1]}` : u ? `${u}곳에서 ${w[2]}` : d ? `${d}곳에서 ${w[1]}` : '달라지지 않았어요'}.`; }
/* 처음과 끝: 한 줄이 여러 해일 때 */
export const span = (what, a, z, x, y, fmt) => (x == null || y == null ? '' : fmt(x) === fmt(y) ? `${eun(what)} ${a}과 ${z}이 ${ro(fmt(x))} 같아요.` : `${eun(what)} ${a} ${fmt(x)}에서 ${z} ${ro(fmt(y))} 바뀌었어요.`);
/* 석 달 숫자를 바로 앞 분기, 1년 전 같은 분기와: P 는 prokr.js. 회사가 앞 숫자를 다시 적어 기준이 섞이는 곳(P.re, P.was)과 빈 칸은 빼고 센다 */
export function qmoved(P, codes, k, q, what, fmt, w) {
  const at = (c, z) => P.co[c]?.[7][P.Q.indexOf(z) - P.co[c][6]]?.[P.cols.indexOf(k)] ?? null, i = P.Q.indexOf(q), ql = z => `${z.slice(0, 4)}년 ${z[5]}분기`; if (i < 4) return '';
  const say = (z, name, skip) => moved(codes.filter(c => P.co[c] && !skip(c)).map(c => [P.co[c][0], at(c, z), at(c, q)]), fmt, `${ql(q)} 석 달 ${what}`, name, w);
  const a = say(P.Q[i - 1], '바로 앞 분기', c => P.re?.[c]?.h?.includes(k) || P.was?.[c]?.say), b = say(P.Q[i - 4], '1년 전', c => P.re?.[c]?.b?.[q.slice(0, 4)]?.includes(k) || P.was?.[c]?.say); return [a, a && b ? b.replace(/^.*? 석 달 .*?[은는] /, '') : b].filter(Boolean).join(' ');
}
