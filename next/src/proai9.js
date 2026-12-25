// AI 가 보고서에서 골라 온 까닭과 다듬은 대본을 읽는 자리. 만드는 것과 검사는 tools 밖의 묶음(ship9.py)에서 끝난다. 자료가 없으면 받은 것을 그대로 돌려준다. 시험: node tools/test_ai9.mjs
import {WHYAI, SAYAI, SEEKON} from './ai9idx.js';
const ASK = {}, get = f => (ASK[f] ||= new Promise(ok => { const s = document.createElement('script'); s.src = `./${f}`; s.onload = s.onerror = ok; document.head.append(s); }));
/* 이 회사 것이 있으면 부른다. 없으면 null */
export const pullAi = t => { const a = [WHYAI.has(t) && get(`whyai/${t}.js`), SAYAI.has(t) && get(`sayai/${t}.js`)].filter(Boolean); return a.length ? Promise.all(a) : null; };
export const pullSeek = () => (SEEKON ? get('seekai.js') : null);
const NM = {rev: '매출', cogs: '매출원가', op: '영업이익', ni: '순이익'}, flat = s => String(s || '').replace(/\s+/g, ''), bat = s => { const c = s.replace(/[^가-힣]+$/g, '').at(-1)?.charCodeAt(0); return c >= 0xac00 && c <= 0xd7a3 ? (c - 0xac00) % 28 : 0; }, iga = s => s + (bat(s) ? '이' : '가');
const good = r => r && NM[r.of] && (r.d === 1 || r.d === -1) && typeof r.q === 'string' && r.q.length > 9 && /^\d{14}$/.test(r.no || '');
/* 이 회사의 까닭. 분기가 다르면 없는 것으로 친다 */
export const whyOf = (t, LQ = '2026Q3') => { const o = globalThis.WHYAI9?.[t]; return o && o.q === LQ ? (o.a || []).map(r => ({...r, no: r.no || o.no, t: o.t})).filter(good) : []; };
const when = r => [r.per === '9' ? '1~9월' : r.per === '3' ? '3분기' : '', r.bs || '', r.cmp && r.cmp !== '1년 전' ? `${r.cmp === '상반기' ? '상반기와' : '앞 분기와'} 견준 이야기` : ''].filter(Boolean).join(', ');
const text = r => (r.w2 ? (r.ln > r.wl ? `${r.w2} ${r.q}` : `${r.q} ${r.w2}`) : r.q);
/* 개요의 '까닭' 묶음에 더한다. 장부가 이미 같은 문장을 적었으면 더하지 않는다 */
export function addWhy(t, G, LQ) {
  const A = whyOf(t, LQ); if (!A.length) return G; const old = flat(G.flatMap(g => g.a.map(x => x.s)).join(' ')), L = A.map((r, i) => ({r, i})).filter(({r}) => !old.includes(flat(r.q).slice(0, 60))), all = L.filter(({r}) => !r.who).slice(0, 4), seg = L.filter(({r}) => r.who).slice(0, all.length ? 3 : 5); if (!all.length && !seg.length) return G;
  const say = ({r, i}) => ({id: `a:${i}`, s: `${r.who ? `${r.who}의 ` : ''}${iga(NM[r.of])} ${r.d > 0 ? '는' : '준'} 까닭을 회사가 이렇게 적었어요${when(r) ? ` (${when(r)})` : ''}. “${text(r)}”`}), main = new Set(all.map(({r}) => r.of)), k = G.findIndex(g => g.h === '까닭'), base = k >= 0 ? G[k].a.filter(x => !(x.dim && (/^(?:j:)?(?:y:)?nw$/.test(x.id) || /^(?:y:)?n:/.test(x.id) && (main.has('rev') || main.has('op'))))) : [], a = [...base.filter(x => !x.dim), ...all.map(say), ...seg.map(say), ...base.filter(x => x.dim)], g = {h: '까닭', a};
  return k >= 0 ? G.map((x, j) => (j === k ? g : x)) : [...G, g];
}
export const whyAt = (t, i, LQ) => { const r = whyOf(t, LQ)[i]; return r ? {...r, head: `${r.who || '회사 전체'}, ${NM[r.of]}이 ${r.d > 0 ? '는' : '준'} 까닭`.replace('매출원가이', '매출원가가'), when: when(r), src: [{q: r.q, t: r.t, no: r.no}, ...(r.w2 ? [{q: r.w2, t: r.t, no: r.no}] : [])]} : null; };
/* 대본: 규칙 문장이 만들 때와 한 글자라도 다르면(숫자나 자료가 바뀌었으면) 다듬은 글을 쓰지 않는다. 까닭이 비어 있던 칸에는 골라 온 까닭을 옆에 붙인다 */
export function sayAi(t, L, LQ = '2026Q3') {
  const o = globalThis.SAYAI9?.[t], A = whyOf(t, LQ).filter(r => !r.who && !r.bs); if ((!o || o.q !== LQ) && !A.length) return L;
  return L.map(x => { let y = x; const z = o?.q === LQ && o.s?.[x.id]; if (z && flat(z[0]) === flat(x.s.join(' ')) && z[1]) y = {...y, s: z[1].split(/(?<=(?:다|까|요)\.) /), ai: 1}; const r = !x.told && A.find(r => r.of === x.id); return r ? {...y, before: null, told: {id: 'ai', said: true, span: r.per === '9' ? '1~9월' : '이번 석 달', text: text(r), src: [{q: text(r), t: r.t, no: r.no}]}} : y; });
}
