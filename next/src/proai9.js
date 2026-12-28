// AI 가 보고서에서 골라 온 까닭과 다듬은 대본을 읽는 자리. 만드는 것과 검사는 tools 밖의 묶음(read/merge.py)에서 끝난다. 자료가 없으면 받은 것을 그대로 돌려준다. 시험: node tools/test_ai9.mjs
import {netOf, wyOf} from './nicname.js';
import {WHYAI, SAYAI, SEEKON} from './ai9idx.js';
const ASK = {}, get = f => (ASK[f] ||= new Promise(ok => { const s = document.createElement('script'); s.src = `./${f}`; s.onload = s.onerror = ok; document.head.append(s); }));
/* 이 회사 것이 있으면 부른다. 없으면 null */
export const pullAi = t => { const a = [WHYAI.has(t) && get(`whyai/${t}.js`), SAYAI.has(t) && get(`sayai/${t}.js`)].filter(Boolean); return a.length ? Promise.all(a) : null; };
export const pullSeek = () => (SEEKON ? get('seekai.js') : null);
const NM = {rev: '매출', cogs: '매출원가', op: '영업이익', ni: '순이익'}, flat = s => String(s || '').replace(/\s+/g, ''), bat = s => { const c = s.replace(/[^가-힣]+$/g, '').at(-1)?.charCodeAt(0); return c >= 0xac00 && c <= 0xd7a3 ? (c - 0xac00) % 28 : 0; }, nmOf = r => (r.loss ? r.nm || '순손실' : r.nm || NM[r.of]), mv = r => (r.loss ? '난' : r.d > 0 ? '는' : '준'), iga = s => s + (bat(s) ? '이' : '가');
const good = r => r && typeof r.q === 'string' && r.q.length > 19 && /^\d{14}$/.test(r.no || '') && (r.d === 1 || r.d === -1) && (!r.of || NM[r.of]);
/* 사람 대신 읽는 이가 보고서 문단을 읽고 고른 까닭(묶음의 read/merge.py). q 는 원문 그대로, who 가 없으면 회사 전체(연결), 있으면 그 부문이나 자회사, of 가 없으면 매출, 영업이익, 순이익이 아닌 것. cmp: y 1년 전, 9 1~9월을 1년 전과, q 앞 분기, 없으면 모름. 분기가 다르면 없는 것으로 친다 */
/* 회사 전체 이야기라면서 매출 금액이 이 회사의 석 달, 1~9월 매출과 하나도 안 맞으면 쓰지 않는다 (SK이노베이션 보고서의 "연결 41조 1,168억"은 정유 자회사 이야기, 같은 보고서의 연결 매출은 82조) */
export function fitWhole(r, t, P = globalThis.PROKR) {
  const x = P?.co?.[t]; if (r.who || !x) return true; const j = P.cols.indexOf('rev'), G = q => x[7][P.Q.indexOf(q) - x[6]]?.[j], S = y => { const z = [1, 2, 3].map(i => G(`${y}Q${i}`)); return z.every(v => v != null) ? z.reduce((a, b) => a + b, 0) : null; }, now = G('2026Q3'), V = [now, G('2025Q3'), S(2026), S(2025), ...(P.n9?.[t]?.rev || []), P.was?.[t]?.v?.[j]].filter(v => v > 0); if (!V.length || !(now > 0)) return true;
  const n = m => (m[1] ? +m[1].replace(/,/g, '') : 0) * 1e4 + +m[2].replace(/,/g, '') * (m[3] === '억' ? 1 : .01), A = '(?:([\\d,]+) ?조 ?)?([\\d,]*\\d(?:\\.\\d+)?) ?(억|백만) ?원', L = [...r.q.matchAll(new RegExp(`매출(?:액)?(?:은|이)[^.]{0,40}?${A}(?:을|를)? ?(?:기록|달성|시현)`, 'g')), ...r.q.matchAll(new RegExp(`${A}의 (?:연결 ?)?매출(?!총|원가)`, 'g'))].map(n);
  return !L.length || L.some(a => a < now * .5 || V.some(v => Math.abs(a - v) <= Math.max(1.5, v * .01)));
}
export const whyOf = (t, LQ = '2026Q3') => { const o = globalThis.WHYAI9?.[t]; return o && o.q === LQ ? (o.a || []).map(r => ({...r, no: r.no || o.no, t: o.t})).filter(r => good(r) && fitWhole(r, t)) : []; };
const when = r => ({9: '1~9월', q: '앞 분기와 견준 이야기'}[r.cmp] || ''), at = r => (r.at || []).join(', '), SAID = '회사가 적은 말', sure = r => !r.who && r.of;
/* 순이익에 크게 들어간 항목: 재무 주석의 표에서 뽑아 손익계산서와 맞춰 본 것(read/big.py). 영업이익보다 큰 것만. n 이름, v 억 원(크기), d 이익 1 손실 -1, per 3 석 달 9 누적, op 그 기간의 영업이익, src 주석의 줄 */
export const bigOf = (t, LQ = '2026Q3') => { const o = globalThis.WHYAI9?.[t]; return o && o.q === LQ && /^\d{14}$/.test(o.no || '') ? (o.b || []).filter(b => b && b.n && b.v > 0 && (b.d === 1 || b.d === -1) && b.src?.length && !(/환율|외환|외화|파생|확정계약/.test(b.n) && (z => z && Math.abs(z.a) < b.v * .67)(netOf(globalThis.PROJB?.[t]?.niw)))).map(b => ({...b, no: o.no, t: o.t})) : []; };
const uk = v => `${v >= 1e4 ? `${Math.floor(Math.round(v) / 1e4)}조 ` : ''}${(v >= 1e4 ? Math.round(v) % 1e4 : v >= 10 ? Math.round(v) : +v.toFixed(1)).toLocaleString('ko-KR')}억 원`, BIG = 1000;
/* 개요에 더한다. 회사 전체의 것은 '까닭' 묶음에 항목 이름과 함께, 부문이나 자회사 것은 '회사가 적은 말' 묶음에 이름을 굵게 앞세워. 장부가 이미 같은 문장을 적었으면 더하지 않는다 */
export function addWhy(t, G, LQ) {
  const A = whyOf(t, LQ); const Z = bigOf(t, LQ); if (!A.length && !Z.length) return G; const old = flat(G.flatMap(g => g.a.map(x => x.s)).join(' '));
  /* 장부가 옮긴 글이 매출의 까닭이기도 하면 '매출의 까닭은 찾지 못했어요'를 뺀다 (이수페타시스) */
  const told = new Set(A.filter(r => sure(r) && old.includes(flat(r.q).slice(0, 60))).map(r => r.of)); if (told.size) G = G.map(g => (g.h === '까닭' ? {...g, a: g.a.filter(x => !/^n:/.test(x.id) || !x.id.slice(2).split('.').every(k => told.has(k)))} : g));
  const L = A.map((r, i) => ({r, i})).filter(({r}) => !old.includes(flat(r.q).slice(0, 60))), all = L.filter(({r}) => sure(r)).slice(0, 4), rest = L.filter(({r}) => !sure(r)).slice(0, 6); if (!all.length && !rest.length && !Z.length) return G;
  const main = new Set(all.map(({r}) => r.of)), k = G.findIndex(g => g.h === '까닭'), base = k >= 0 ? G[k].a.filter(x => !(x.dim && (/^(?:j:)?(?:y:)?nw$/.test(x.id) || /^(?:y:)?n:/.test(x.id) && (main.has('rev') || main.has('op'))))) : [], a = [...base.filter(x => !x.dim), ...all.map(({r, i}) => ({id: `a:${i}`, s: `${iga(nmOf(r))} ${mv(r)} 까닭을 회사가 이렇게 적었어요${when(r) ? ` (${when(r)})` : ''}. “${r.q}”`})), ...Z.map((b, i) => ({id: `a:${BIG + i}`, s: `${b.per === '9' ? '1~9월' : '3분기'} 순이익에 크게 들어간 항목: ${b.n} ${uk(b.v)}${(w => (w ? `. ${w[1]}` : ''))(wyOf(globalThis.PROJB?.[t]?.niw, b.n))}`})), ...base.filter(x => x.dim)], out = k >= 0 ? G.map((x, j) => (j === k ? {h: '까닭', a} : x)).filter(g => g.a.length) : [...G, ...(a.length ? [{h: '까닭', a}] : [])];
  if (rest.length) { const j = out.findIndex(g => g.h === '까닭'); out.splice(j < 0 ? out.length : j + 1, 0, {h: SAID, a: rest.map(({r, i}) => ({id: `a:${i}`, who: r.who || '회사 전체', s: `“${r.q}”`}))}); } return out;
}
export const whyAt = (t, i, LQ) => { if (i >= BIG) { const b = bigOf(t, LQ)[i - BIG]; return b ? {big: 1, head: `${b.n} ${uk(b.v)}`, when: `${b.per === '9' ? '1~9월' : '3분기 석 달'}. 같은 기간 영업${b.op < 0 ? '손실' : '이익'}은 ${uk(Math.abs(b.op))}이에요. 이 값은 세금을 떼기 전이에요.`, src: b.src.map(q => ({q, t: b.t, no: b.no}))} : null; } const r = whyOf(t, LQ)[i]; return r ? {...r, head: `${r.who || '회사 전체'}, ${r.of ? `${iga(nmOf(r))} ${mv(r)} 까닭` : SAID}`, when: [when(r), at(r), r.h].filter(Boolean).join(', '), src: [{q: r.q, t: r.t, no: r.no}]} : null; };
/* 대본: 규칙 문장이 만들 때와 한 글자라도 다르면(숫자나 자료가 바뀌었으면) 다듬은 글을 쓰지 않는다. 까닭이 비어 있던 칸에는 골라 온 까닭을 옆에 붙인다 */
export function sayAi(t, L, LQ = '2026Q3') {
  const o = globalThis.SAYAI9?.[t], A = whyOf(t, LQ).filter(r => sure(r) && (r.cmp === 'y' || r.cmp === '9')); if ((!o || o.q !== LQ) && !A.length) return L;
  return L.map(x => { let y = x; const z = o?.q === LQ && o.s?.[x.id]; if (z && flat(z[0]) === flat(x.s.join(' ')) && z[1]) y = {...y, s: z[1].split(/(?<=(?:다|까|요)\.) /), ai: 1}; const r = !x.told && A.find(r => r.of === x.id); return r ? {...y, before: null, told: {id: 'ai', said: true, span: r.cmp === '9' ? '1~9월' : '이번 석 달', text: r.s || r.q, src: [{q: r.q, t: r.t, no: r.no}]}} : y; });
}
