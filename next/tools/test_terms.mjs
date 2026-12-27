// 용어 풀이(src/proterms.js) 시험: node tools/test_terms.mjs
import assert from 'assert'; import fs from 'fs'; import {TERMS, WORDS, SOURCED, findTerms, termOf} from '../src/proterms.js';
let n = 0; const ok = (a, m) => { n++; assert.ok(a, m); }, hit = s => findTerms(s).map(x => s.slice(x[0], x[1]) + '>' + TERMS[x[2]].n).join('|');
const own = new Map(); for (const [w, i] of WORDS) { const k = w.replace(/\s/g, '').toLowerCase(); ok(!own.has(k) || own.get(k) === i, `같은 말이 두 풀이에: ${w} ${TERMS[own.get(k)]?.n} ${TERMS[i].n}`); own.set(k, i); }
for (const t of TERMS) { const all = t.d + t.how; ok(t.d.length > 12 && t.d.length <= 135, `${t.n} 길이 ${t.d.length}`); ok(/(요|요\.)$/.test(t.d) && !/습니다|한다\.|이다\./.test(all), `${t.n} 말투`); ok(t.d.split(/(?<=요)\. /).length <= 4, `${t.n} 문장 수`); ok(!/사세요|파세요|추천|유망|호재|악재|좋은 회사|나쁜 회사|오를 거|내릴 거|전망이에요/.test(all), `${t.n} 권유나 예측`); ok(!/[①-⑳·]{2}|\( ?\)|  /.test(all), t.n); ok(t.w.every(w => w && w === w.trim()), t.n); ok(!t.v || /^([nk]:[a-z0-9]+|o:due|s:[a-z]+|e:[a-z]+|b:(기타손익|금융손익|지분법과 관계기업|법인세))$/i.test(t.v), `${t.n} ${t.v}`); ok(findTerms(t.n).length > 0, `${t.n} 스스로 못 찾음`); }
for (const [s, x] of [['고정이하여신비율은 0.3%예요', '고정이하여신비율>고정이하여신비율'], ['무상감자를 정했어요', '무상감자>감자'], ['감자칩을 팔아요', ''], ['매출총이익률이 올랐어요', '매출총이익률>매출총이익률'], ['재고일수 (DIO)', '재고일수 (DIO)>재고일수'], ['매출채권및기타채권', ''], ['전환가액 조정', '전환가액 조정>전환가액 조정'], ['CET1은 13%', 'CET1>보통주자본비율'], ['PFC와 CBA', ''], ['지분을 샀어요', '지분>지분율'], ['슬롯 게임', ''], ['고기 소각로', ''], ['TECNIMONT SPA', ''], ['승리의 여신', ''], ['러시아, CIS', ''], ['전동 조향 EPS', '']]) ok(hit(s) === x, `${s} → ${hit(s)}`);
ok(termOf('fcf').n === '잉여현금흐름' && termOf('없는말') === null, '이름으로 찾기');
/* 화면 쪽: 다른 화면을 고치지 않고 한 곳에서만 건다 */
const R = new URL('../src/', import.meta.url), rd = f => fs.readFileSync(new URL(f, R), 'utf8'); ok((rd('pro-entry.jsx').match(/<ProTerm \/>/g) || []).length === 1 && /::highlight\(lex\)/.test(rd('proterm.css')), '거는 자리'); ok(!/dangerouslySetInnerHTML|innerHTML\s*=/.test(rd('ProTerm.jsx')), '글을 바꾸지 않음');
/* 데스크의 글자는 14px 아래로 내려가지 않는다 */
for (const f of fs.readdirSync(R).filter(f => /^pro.*\.css$/.test(f))) { const m = rd(f).match(/font-size: ?(?:[0-9]|1[0-3])(?:\.\d+)?px/g); ok(!m, `${f} ${m}`); } for (const f of fs.readdirSync(R).filter(f => /^Pro.*\.jsx$/.test(f))) ok(!/fontSize: ?(?:[0-9]|1[0-3])\b/.test(rd(f)), f);
/* 근거는 직접 열어 본 말에만 */
for (const n of SOURCED) ok(TERMS.some(t => t.n === n && t.src?.name), `근거를 적었는데 없는 말 ${n}`); ok(!/K-IFRS|상법|민법|자본시장법/.test(JSON.stringify(TERMS.map(t => t.src))), '열지 않은 근거');
console.log(`근거를 적은 말 ${SOURCED.length}개`);
console.log(`용어 ${TERMS.length}개, 부르는 말 ${WORDS.length}개, 시험 ${n}개 통과`);
