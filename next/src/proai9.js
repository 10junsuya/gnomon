// AI 가 보고서에서 골라 온 까닭과 다듬은 대본을 읽는 자리. 만드는 것과 검사는 tools 밖의 묶음(ship9.py)에서 끝난다. 자료가 없으면 받은 것을 그대로 돌려준다. 시험: node tools/test_ai9.mjs
import {WHYAI, SAYAI, SEEKON} from './ai9idx.js';
const ASK = {}, get = f => (ASK[f] ||= new Promise(ok => { const s = document.createElement('script'); s.src = `./${f}`; s.onload = s.onerror = ok; document.head.append(s); }));
/* 이 회사 것이 있으면 부른다. 없으면 null */
export const pullAi = t => { const a = [WHYAI.has(t) && get(`whyai/${t}.js`), SAYAI.has(t) && get(`sayai/${t}.js`)].filter(Boolean); return a.length ? Promise.all(a) : null; };
export const pullSeek = () => (SEEKON ? get('seekai.js') : null);
const NM = {rev: '매출', cogs: '매출원가', op: '영업이익', ni: '순이익'}, flat = s => String(s || '').replace(/\s+/g, ''), bat = s => { const c = s.replace(/[^가-힣]+$/g, '').at(-1)?.charCodeAt(0); return c >= 0xac00 && c <= 0xd7a3 ? (c - 0xac00) % 28 : 0; }, nmOf = r => (r.loss ? r.nm || '순손실' : r.nm || NM[r.of]), mv = r => (r.loss ? '난' : r.d > 0 ? '는' : '준'), iga = s => s + (bat(s) ? '이' : '가');
const good = r => r && typeof r.q === 'string' && r.q.length > 19 && /^\d{14}$/.test(r.no || '') && (!r.of || NM[r.of] && (r.d === 1 || r.d === -1));
/* 이 회사가 보고서에 적은 말. 문장은 원문 그대로이고, 누구의 무엇인지는 우리가 말하지 않는다. at 은 그 문장이 있던 자리(소제목, 자회사 이름, 지역). of 가 있는 것만 재무 숫자와 맞춰 본 회사 전체의 까닭이다. 분기가 다르면 없는 것으로 친다 */
export const whyOf = (t, LQ = '2026Q3') => { const o = globalThis.WHYAI9?.[t]; return o && o.q === LQ ? (o.a || []).map(r => ({...r, no: r.no || o.no, t: o.t})).filter(good) : []; };
const when = r => (r.per === '9' ? '1~9월' : r.per === '3' ? '3분기' : ''), at = r => (r.at || []).join(', '), SAID = '회사가 적은 말';
/* 개요에 더한다. 확실한 것은 '까닭' 묶음에 항목 이름과 함께, 나머지는 '회사가 적은 말' 묶음에 따옴표로만. 장부가 이미 같은 문장을 적었으면 더하지 않는다 */
export function addWhy(t, G, LQ) {
  const A = whyOf(t, LQ); if (!A.length) return G; const old = flat(G.flatMap(g => g.a.map(x => x.s)).join(' ')), L = A.map((r, i) => ({r, i})).filter(({r}) => !old.includes(flat(r.q).slice(0, 60))), sure = L.filter(({r}) => r.of).slice(0, 4), rest = L.filter(({r}) => !r.of).slice(0, 6); if (!sure.length && !rest.length) return G;
  const main = new Set(sure.map(({r}) => r.of)), k = G.findIndex(g => g.h === '까닭'), base = k >= 0 ? G[k].a.filter(x => !(x.dim && (/^(?:j:)?(?:y:)?nw$/.test(x.id) || /^(?:y:)?n:/.test(x.id) && (main.has('rev') || main.has('op'))))) : [], a = [...base.filter(x => !x.dim), ...sure.map(({r, i}) => ({id: `a:${i}`, s: `${iga(nmOf(r))} ${mv(r)} 까닭을 회사가 이렇게 적었어요${when(r) ? ` (${when(r)})` : ''}. “${r.q}”`})), ...base.filter(x => x.dim)], out = k >= 0 ? G.map((x, j) => (j === k ? {h: '까닭', a} : x)).filter(g => g.a.length) : [...G, ...(a.length ? [{h: '까닭', a}] : [])];
  if (rest.length) { const j = out.findIndex(g => g.h === '까닭'); out.splice(j < 0 ? out.length : j + 1, 0, {h: SAID, a: rest.map(({r, i}) => ({id: `a:${i}`, s: `“${r.q}”`, at: at(r)}))}); } return out;
}
export const whyAt = (t, i, LQ) => { const r = whyOf(t, LQ)[i]; return r ? {...r, head: r.of ? `회사 전체, ${iga(nmOf(r))} ${mv(r)} 까닭` : SAID, when: [r.of ? when(r) : '', at(r), r.h].filter(Boolean).join(', '), src: [{q: r.q, t: r.t, no: r.no}]} : null; };
/* 대본: 규칙 문장이 만들 때와 한 글자라도 다르면(숫자나 자료가 바뀌었으면) 다듬은 글을 쓰지 않는다. 까닭이 비어 있던 칸에는 골라 온 까닭을 옆에 붙인다 */
export function sayAi(t, L, LQ = '2026Q3') {
  const o = globalThis.SAYAI9?.[t], A = whyOf(t, LQ).filter(r => r.of && !r.nm); if ((!o || o.q !== LQ) && !A.length) return L;
  return L.map(x => { let y = x; const z = o?.q === LQ && o.s?.[x.id]; if (z && flat(z[0]) === flat(x.s.join(' ')) && z[1]) y = {...y, s: z[1].split(/(?<=(?:다|까|요)\.) /), ai: 1}; const r = !x.told && A.find(r => r.of === x.id); return r ? {...y, before: null, told: {id: 'ai', said: true, span: r.per === '9' ? '1~9월' : '이번 석 달', text: r.s || r.q, src: [{q: r.q, t: r.t, no: r.no}]}} : y; });
}
