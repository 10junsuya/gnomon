/* 고른 질문의 번호가 저장되는 꼴이고 한 회사 안에서 겹치지 않나, 대본 빈칸의 안내가 우리가 아는 만큼만 말하나 */
const {ctxOf, L, P, ld} = await import('./test_ir.mjs'); const G = {}; let nq = 0, ng = 0, nt = 0, bad = 0; const say = (...a) => { if (bad++ < 12) console.log('틀림', ...a); };
for (const t of Object.keys(P.co).filter(c => P.co[c][7])) {
  const x = ctxOf(t); for (const [d, g] of [['ask', 'PROASK'], ['jb', 'PROJB'], ['whyai', 'WHYAI9'], ['askai', 'PROASKAI']]) try { ld(d, g, t); } catch {}
  const S = L.askList({P, t, D: x.D, f: x.f || {}, C: null, LQ: '2026Q3'}), ids = S.map(L.pid); nq += ids.length;
  for (const i of ids) if (!/^[\w:~.|-]{1,60}$/.test(i)) say(t, '저장 못 하는 번호', i); if (new Set(ids).size !== ids.length) say(t, '겹치는 번호', ids.filter((z, i) => ids.indexOf(z) !== i).join());
  for (const z of L.script({P, t, D: x.D, f: x.f || {}, LQ: '2026Q3', J: L.jbOf(t, '2026Q3')})) if (z.blank) { const g = L.gapOf(z, `${t}|2026Q3`); ng++; if (/undefined|을을|를를|^,/.test(g.h) || !g.h) say(t, '빈칸 글', g.h, '|', z.blank); if (/없어요/.test(g.h)) say(t, '없다고 잘라 말함', g.h); if (g.said) { nt++; const w = (globalThis.WHYAI9?.[t]?.a || []).find(y => y.q === g.said), up = /늘어난|흑자로/.test(g.h) !== /영업손실/.test(g.h); if (!w || w.d !== (up ? 1 : -1)) say(t, '회사가 적은 말과 방향이 다름', g.h, g.said); if (process.env.SAID) console.log(t, P.co[t][0], '|', g.h, '|', g.on, '|', g.said); } G[g.h] = (G[g.h] || 0) + 1; }
}
console.log(`고르기 번호 ${nq}개, 대본 빈칸 안내 ${ng}개(회사가 적은 말을 붙인 것 ${nt}개), 틀림 ${bad}`); if (process.env.SHOW) console.log(Object.entries(G).sort((a, b) => b[1] - a[1]).slice(0, 60).map(x => x[1] + ' ' + x[0]).join('\n')); process.exitCode = bad ? 1 : 0;
