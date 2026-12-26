/* 보고 있는 화면(제품 탭)을 엑셀 줄로: 제목, 짝(이름과 값), 표를 보이는 순서대로 옮긴다. 그림은 옮기지 않는다. 시험: node tools/test_domsheet.mjs
   칸이 모두 돈이면 억 원 숫자로, 모두 %면 숫자로 바꾸고 머리에 단위를 적는다. 하나라도 섞이면 적힌 글자 그대로 둔다 */
const tx = e => String(e?.innerText ?? e?.textContent ?? '').replace(/\s+/g, ' ').trim(), NIL = /^[–-]?$/;
export const won = s => { const m = /^([−-]?)(?:([\d,]+(?:\.\d+)?)조)?\s*(?:([\d,]+(?:\.\d+)?)억)?(?:\s*원)?$/.exec(s); return !m || !m[2] && !m[3] ? null : (m[1] ? -1 : 1) * +((+(m[2] || '0').replace(/,/g, '')) * 1e4 + +(m[3] || '0').replace(/,/g, '')).toFixed(4); };
export const pct = s => { const m = /^([−+-]?)([\d,]+(?:\.\d+)?)%$/.exec(s); return m ? (/[−-]/.test(m[1]) ? -1 : 1) * +m[2].replace(/,/g, '') : null; };
export const plain = s => { const m = /^([−-]?)(\d{1,3}(?:,\d{3})*|\d+)(\.\d+)?$/.exec(s); return m ? (m[1] ? -1 : 1) * +(m[2].replace(/,/g, '') + (m[3] || '')) : null; };
/* 합친 칸을 펴서 [머리인가, 칸들] */
function grid(t) { const G = [], hold = []; for (const r of t.rows) { const out = []; let c = 0; const free = () => { while (hold[c]?.n > 0) { out[c] = hold[c].v; hold[c].n--; c++; } }; for (const x of r.cells) { free(); const v = tx(x), w = x.colSpan || 1; for (let i = 0; i < w; i++) { out[c] = r.parentNode?.tagName === 'THEAD' ? v : i ? '' : v; if ((x.rowSpan || 1) > 1) hold[c] = {n: x.rowSpan - 1, v: out[c]}; c++; } } free(); G.push([r.parentNode?.tagName === 'THEAD', out]); } return G; }
export function tableRows(t) {
  const G = grid(t), H = G.filter(g => g[0]).map(g => g[1]), B = G.filter(g => !g[0]).map(g => g[1]), W = Math.max(0, ...G.map(g => g[1].length)), head = Array.from({length: W}, (_, c) => [...new Set(H.map(h => h[c]).filter(Boolean))].join(' '));
  for (let c = 1; c < W; c++) { const V = B.map(r => r[c] ?? '').filter(s => !NIL.test(s)); if (!V.length) { B.forEach(r => { r[c] = ''; }); continue; } const f = V.every(s => won(s) != null) ? [won, '억 원'] : V.every(s => pct(s) != null) ? [pct, '%'] : V.every(s => plain(s) != null) ? [plain, ''] : null; if (!f) continue; B.forEach(r => { const s = r[c] ?? ''; r[c] = NIL.test(s) ? '' : f[0](s); }); if (f[1]) head[c] = `${head[c]} (${f[1]})`.trim(); }
  return [...(head.some(Boolean) ? [head] : []), ...B];
}
export function domSheet(root, name) {
  const out = [[name]], gap = () => { if (out.at(-1).length) out.push([]); };
  for (const e of root.querySelectorAll('h2, h3, p.lead, .pinfo > p, dl > div, .pseg button, figcaption, .gds li, table, p.tno')) {
    if (e.tagName !== 'TABLE' && e.closest('table')) continue;
    if (/^H[23]$/.test(e.tagName)) { gap(); out.push([tx(e)]); } else if (e.tagName === 'TABLE') out.push(...tableRows(e));
    else if (e.tagName === 'P') { if (tx(e)) out.push([tx(e)]); } else { const k = e.querySelector('dt') || (e.tagName === 'LI' ? e.querySelector('b') : e.querySelector('span, button')), L = [...e.querySelectorAll('dt, dd, b, span, button')].filter(x => x !== k && !x.contains(k) && !k?.contains(x)).map(tx).filter(Boolean); if (k) out.push([tx(k), ...L]); }
  }
  return out;
}
