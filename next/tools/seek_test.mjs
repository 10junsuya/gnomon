// node tools/seek_test.mjs : 말로 찾기 시험. 고정 문제 11장, 저장한 질문, 직접 센 값, 깨진 입력, 되풀이, 속도. 하나라도 어긋나면 1로 끝남
// 문제는 tools/seek_exam.json. 새 문장을 더할 때는 읽는 법을 고치기 전에 첫 값을 적어 둔다 (기록: 첫 값 D 42, E 53, F 53, G 70, H 93, I 68, J 83%)
import {parse, run, say} from '../src/proseek.js'; import fs from 'fs'; import {createHash} from 'crypto';
const here = new URL('.', import.meta.url).pathname, rd = f => { const s = fs.readFileSync(`${here}../public/${f}`, 'utf8'); return JSON.parse(s.slice(s.indexOf('{'), s.lastIndexOf('}') + 1)); }, P = rd('prokr.js'), F = rd('find.js'), W = rd('findw.js'), EXAM = JSON.parse(fs.readFileSync(`${here}seek_exam.json`, 'utf8'));
// 조건 → 정답과 같은 꼴의 글
const dsl = c => { const g = x => (Array.isArray(x) ? x : [x]).join('+');
  if (c.t === 'c') return `c:${c.k}`; if (c.t === 'rt') return `rt:${c.k}/${c.b}:${c.op}:${c.v}`; if (c.w) return `m:${c.k}:${c.op}:${c.v}억`; if (c.t === 'vg') return `vg:${c.k}>${c.b}`; if (c.t === 'e' && (c.y || c.n > 1)) return `${c.no ? 'no' : 'e'}:${[...c.k].sort().join('+')}:${c.y ? `y${c.y}` : c.m}${c.n > 1 ? `:x${c.n}` : ''}`; if (c.t === 'top' && c.g) return `${c.d < 0 ? 'botg' : 'topg'}:${c.k}:${c.n}`; if (c.ly || c.yt) return `m:${c.k}:${c.op}:${c.v}:${c.ly ? 'ly' : 'yt'}`;
  if (c.t === 'top') return `${c.d < 0 ? 'bot' : 'top'}:${c.k}:${c.n}`; if (c.t === 'vs') return `vs:${c.k}>${c.b}`;
  if (c.t === 'k' || c.t === 'i' || c.t === 'w') return `${c.no ? 'n' : ''}${c.t}:${g(c.k)}`; if (c.t === 'e') return `${c.no ? 'no' : 'e'}:${[...c.k].sort().join('+')}:${c.m}`;
  if (c.op === 'rge' || c.op === 'rle') return `run:${c.k}:${c.op.slice(1)}:${c.v}:${c.n}`; if (c.op === 'yu' || c.op === 'yd') return `yr:${c.k}:${c.op === 'yu' ? 'up' : 'dn'}:${c.v}`; return `m:${c.k}:${c.op}${c.v == null ? '' : ':' + +c.v.toFixed(1)}`; };
// 넷째 바퀴에 새로 셈할 수 있게 된 말은 바라는 답을 '못 읽음'에서 새 조건으로 바꿨다. 무차입은 차입금 자료가 없어 부채비율로 바꿔 읽지 않는다
const FIN = ['은행', '보험', '증권'];
const srt = x => x.replace(/^(e|no):([^:]+)/, (_, a, b) => `${a}:${b.split('+').sort().join('+')}`);
const same = (g, h, loose) => { g = srt(g); h = srt(h); if (g === h) return true; const a = g.split(':'), b = h.split(':');
  if (/^n?[iw]$/.test(a[0]) && /^n?[iw]$/.test(b[0]) && (a[0][0] === 'n') === (b[0][0] === 'n')) { const x = a[1].split('+'), y = b[1].split('+'); if (a[1] === '금융') return FIN.every(z => y.includes(z)); return x.every(z => y.some(q => q === z || (a[0] !== b[0] && q.includes(z)))) && y.every(z => x.some(q => z.includes(q.split(/[(· ]/)[0]))); }
  if (loose && a[0] === 'm' && b[0] === 'm') return a[1] === b[1] && a[2] === b[2]; return false; };
function grade(q, r) { const G = q.a.filter(x => x !== 'lost' && !x.endsWith('none')), H = r.c.flatMap(c => (c.op === 'nar' ? ['m:op:le:0', 'm:op:yup:0'] : [dsl(c)])), need = q.a.includes('lost'), loose = q.g === '돌려';
  const H2 = H.filter((h, i) => H.indexOf(h) === i), ok = G.every(g => H2.some(h => same(g, h, loose))) && H2.every(h => G.some(g => same(g, h, loose))), said = r.lost.length > 0;
  const anyway = q.a.some(x => x.endsWith('none')) || (need && !G.length);
  if (need) return !said ? '조용히 틀림' : ok || anyway ? '맞음' : '말하고 못 함'; return ok && !said ? '맞음' : said ? '말하고 못 함' : '조용히 틀림'; }
let bad = 0; const ok = (n, c, m = '') => { if (!c) bad++; console.log(c ? '통과' : '실패', n, m); };
const cut = {A: 60, B: 39, C: 19, D: 58, E: 58, F: 46, G: 42, H: 30, I: 38, J: 37, K: 195}, o = {}; for (const k in cut) { o[k] = {L: EXAM[k].map(([g, q, a]) => { const r = parse(q, {P, F, W}); return {g, q, a, r, z: grade({g, q, a}, r)}; })}; const n = o[k].L.filter(q => q.z === '맞음').length; ok(`시험지 ${k}`, n >= cut[k], `${n}/${EXAM[k].length} (문 ${cut[k]})`); }
const quiet = Object.values(o).flatMap(x => x.L).filter(q => q.z === '조용히 틀림').length; ok('조용히 틀림 8개 이하', quiet <= 8, String(quiet));
// ProCo.jsx 의 table 가운데 여기서 쓰는 것만
const div = (a, b) => (a == null || !(b > 0) ? null : a / b * 100), table = (P, t) => { const c = P.co[t], out = {}; c[7].forEach((r, i) => { const z = {}; P.cols.forEach((k, j) => { z[k] = r ? r[j] : null; }); z.opm = div(z.op, z.rev); z.gpm = z.gp > z.rev ? null : div(z.gp, z.rev); z.debt = div(z.liab, z.eq); z.roe = z.ni == null || !(z.eq > 0) ? null : z.ni / z.eq * 400; z.invd = z.cogs > 0 && z.inv != null ? z.inv / z.cogs * 91 : null; z.ard = z.rev > 0 && z.ar != null ? z.ar / z.rev * 91 : null; z.fcf = z.cfo != null && z.capex != null ? z.cfo - z.capex : null; out[P.Q[c[6] + i]] = z; }); return out; };
const X = {P, F, W, table};
// 예전에 저장한 질문의 꼴이 그대로 셈되고 말로 옮겨지는지
for (const [c, w] of [[{t: 'm', k: 'invd', op: 'up', v: 2}, '재고일수 (DIO) 2개 분기 연속 늘었다'], [{t: 'e', k: ['paid'], m: 6}, '최근 6개월 유상증자 공시'], [{t: 'w', k: '이차전지'}, '이차전지, 제품이나 매출에 적힘'], [{t: 'k', k: '코스닥'}, '코스닥'], [{t: 'i', k: ['게임']}, '게임 업종'], [{t: 'top', k: 'rev', n: 10, d: 1}, '매출 큰 순서로 10곳']]) ok('저장한 질문', say(c) === w && run([c], X).hit.length > 0, say(c));
{ const a = run([{t: 'e', k: ['paid'], m: 12}], X).hit.length, b = run([{t: 'e', k: ['paid'], m: 12, sub: 1}], X).hit.length; ok('자회사 일은 따로', a < b, `${a} / ${b}`); }
// 직접 센 값과 견줌
const last = (t, k, i = 1) => { const D = table(P, t), z = P.Q.indexOf('2026Q3'); return D[P.Q[z - i + 1]]?.[k] ?? null; }, codes = Object.keys(P.co), s4 = t => { const v = [1, 2, 3, 4].map(i => last(t, 'rev', i)); return v.some(x => x == null) ? null : v.reduce((a, b) => a + b, 0); };
const top = codes.map(t => [t, s4(t)]).filter(z => z[1] != null).sort((a, b) => b[1] - a[1]).slice(0, 10).map(z => z[0]).join(); ok('매출 상위 10곳 = 따로 센 값', run(parse('매출 상위 10곳', X).c, X).hit.map(h => h.code).join() === top, run(parse('매출 상위 10곳', X).c, X).hit.map(h => P.co[h.code][0]).slice(0, 4).join(', '));
const r4 = codes.filter(t => [1, 2, 3, 4].every(i => last(t, 'op', i) != null && last(t, 'op', i) > 0)).length; ok('네 분기 연속 흑자 = 따로 센 값', run(parse('네 분기 연속 흑자', X).c, X).hit.length === r4, String(r4));
// 공시 업종이 지주이거나 실제 사업과 다른 회사도 실제 업종으로 걸리는지 (src/prohold.js)
for (const [w, inn, out] of [['은행주', ['105560', '055550', '316140', '323410'], ['138040']], ['금융지주', ['105560', '071050'], ['323410']], ['조선주', ['267250', '009540'], ['000660']], ['식품주', ['001040', '271560'], ['105560']], ['화장품주', ['278470', '192820'], ['000880', '011790']], ['리츠', ['330590', '395400'], ['034830']], ['지주회사 빼고 식품 회사', ['271560'], ['001040', '001800']]]) { const h = run(parse(w, X).c, X).hit.map(z => z.code); ok(`업종 말: ${w}`, inn.every(c => h.includes(c)) && !out.some(c => h.includes(c)), `${h.length}곳`); }
// 되풀이와 깨진 입력
const h = () => createHash('sha256').update(JSON.stringify(Object.values(o).flatMap(x => x.L).map(q => parse(q.q, X)))).digest('hex'); ok('두 번 돌려도 같은 결과', h() === h());
let s = 11; const rnd = () => (s = (s * 1103515245 + 12345) % 2147483648) / 2147483648; const V = ['매출', '영업이익', '10%', '이상', '아닌', '연속', '세 분기', '상위', '보다', '적자', '없는', '~', '1조', '배', '와', ',', '전환사채', '()', '[', '\\', '*', '😀', '<b>', '"', '\n', 'null', '０', '최근 99년', '회사', '늘고', '절반', '고객', '반도체도']; let err = 0, nan = 0; for (let i = 0; i < 20000; i++) { const t = Array.from({length: 1 + Math.floor(rnd() * 9)}, () => V[Math.floor(rnd() * V.length)]).join(rnd() < .7 ? ' ' : ''); try { const r = parse(t, X); if (r.c.some(c => (c.v != null && !Number.isFinite(c.v)) || (c.n != null && !Number.isFinite(c.n)))) nan++; } catch (e) { if (!err) console.log(JSON.stringify(t), e.message); err++; } } ok('아무 말 2만 개에도 멈추지 않음', !err && !nan, `멈춤 ${err}, 이상한 수 ${nan}`);
for (const t of ['', '   ', '?', '매출'.repeat(3000)]) { try { const t0 = performance.now(); parse(t, X); ok(`빈 글이나 긴 글 (${t.length}자)`, performance.now() - t0 < 1500, `${(performance.now() - t0).toFixed(0)}ms`); } catch (e) { ok('빈 글이나 긴 글', false, e.message); } }
// 얼음장: 읽은 조건은 화면이 셈할 수 있는 꼴이어야 함
const L = Object.values(o).flatMap(x => x.L); let nr = 0; L.slice(0, 120).forEach(q => { try { run(q.r.c, X); } catch (e) { nr++; if (nr === 1) console.log(q.q, e.message); } }); ok('읽은 조건 120개를 모두 셈할 수 있음', !nr);
const t0 = performance.now(); for (let i = 0; i < 5; i++) L.forEach(q => parse(q.q, X)); const ms = (performance.now() - t0) / 5 / L.length; ok('읽는 데 걸리는 때', ms < 20, `문장 하나 ${ms.toFixed(2)}ms`); const t1 = performance.now(); run(parse('영업이익률이 10%에서 20% 사이이고 적자가 아닌 코스닥 회사', X).c, X); console.log(`찾는 데 ${(performance.now() - t1).toFixed(0)}ms, 파일 ${(fs.statSync(`${here}../src/proseek.js`).size / 1024).toFixed(0)}KB`); process.exit(bad ? 1 : 0);
