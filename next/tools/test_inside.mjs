// 질문과 대본에서 "그 안에서는", "여기에는", "기타손익에도"라고 말한 것을 모두: 그 금액이 바로 앞에서 말한 줄의 속인지. 원문 줄은 tools/inside.json (tools/inside.py). 틀림이 하나라도 있으면 실패
// node tools/test_inside.mjs <묶음 파일>
const file = process.argv[2]; process.argv = [process.argv[0], process.argv[1], file, '000000']; const {ctxOf, L, P, ld} = await import('./test_ir.mjs'), {FORM, insideBad} = await import('./insideok.mjs'); let n = 0, co = new Set(); const bad = [];
const look = (t, id, L) => L.forEach((s, i) => { if (s.endsWith('?') || !FORM.test(s)) return; n++; co.add(t); const e = insideBad(t, s, L.slice(0, i).join(' '), L[i + 1]); if (e) bad.push([t, P.co[t][0], id, e, s]); });
for (const t of Object.keys(P.co).filter(c => P.co[c][7])) { const x = ctxOf(t); for (const [d, g] of [['ask', 'PROASK'], ['jb', 'PROJB'], ['whyai', 'WHYAI9'], ['askai', 'PROASKAI']]) try { ld(d, g, t); } catch {}
  for (const z of L.askList({P, t, D: x.D, f: x.f || {}, C: null, LQ: '2026Q3'})) if (!z.chk && z.sec !== 'page') look(t, z.id, z.q.split(/(?<=[.?]) (?=[^)])/)); for (const z of L.script({P, t, D: x.D, f: x.f || {}, LQ: '2026Q3', J: L.jbOf(t, '2026Q3')})) look(t, `대본 ${z.id}`, z.s.flatMap(s => s.split(/(?<=[.?]) (?=[^)])/)));
  for (const g of ['PROASK', 'PROJB', 'WHYAI9', 'PROASKAI']) if (globalThis[g]) delete globalThis[g][t]; }
console.log(`"그 안에서", "여기에는"이라고 말한 문장 ${n}개, 회사 ${co.size}곳, 틀림 ${bad.length}`); bad.slice(0, 40).forEach(b => console.log('  틀림', b.join(' | '))); if (bad.length || n < 800) process.exitCode = 1;
