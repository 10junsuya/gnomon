// 내가 넣은 4분기 숫자로 만든 대본과 질문에 3분기보고서의 세부(판관비 항목, 부문, 까닭, 가동률, 순이익 줄)가 섞이지 않는지. node tools/test_say4.mjs 묶은파일
// 가. 3분기보고서에서 읽은 자료를 모두 지우고 만든 대본과 글자까지 같아야 한다. 나. 문장마다 붙은 자료의 분기(from)가 4분기이거나, 날짜를 말하는 공시('')여야 한다. 다. 3분기 대본의 보고서 문장에는 3분기 표시가 있어야 한다
const file = process.argv[2]; process.argv = [process.argv[0], process.argv[1], file, '000000']; const {ctxOf, L, P, ld} = await import('./test_ir.mjs'); const N = '2026Q4', bad = [], G = ['PROASK', 'PROJB', 'WHYAI9', 'BELOW', 'ASKFIT', 'SAYAI9']; let n = 0, s = 0, blank = 0, rep = 0;
for (const t of Object.keys(P.co).filter(c => P.co[c][7])) {
  const x = ctxOf(t), q = x.D['2026Q3'], y = x.D['2025Q4']; if (!q) continue; ld('ask', 'PROASK', t); ld('jb', 'PROJB', t); ld('whyai', 'WHYAI9', t);
  /* 만든 4분기: 3분기에서 조금 움직인 숫자. 비율은 다시 셈한다 */
  const k = (parseInt(t, 36) % 60) / 100 + .75, r = {...q}; for (const z of ['rev', 'cogs', 'sga', 'inv', 'cash']) if (r[z] != null) r[z] *= k + (z.length % 3) / 20; if (r.rev != null && r.cogs != null && r.sga != null) r.op = r.rev - r.cogs - r.sga; else if (r.op != null) r.op *= k; if (r.ni != null) r.ni = r.ni * k - 3; if (r.rev > 0) { r.opm = r.op / r.rev * 100; r.gpm = (r.rev - r.cogs) / r.rev * 100; r.sgam = r.sga / r.rev * 100; }
  const D = {...x.D, [N]: r}, go = () => L.script({P, t, D, f: x.f || {}, LQ: N, J: L.jbOf(t, N)}), A = go(), B = L.askList({P, t, D, f: x.f || {}, C: null, LQ: N}); if (!A.length) continue; n++;
  const S3 = L.script({P, t, D: x.D, f: x.f || {}, LQ: '2026Q3', J: L.jbOf(t, '2026Q3')}); S3.forEach(z => z.s.forEach((v, i) => { if (/^판매비와 관리비 가운데서는|^여기에는|가장 많이 늘었습니다\.$|^올해 1월부터 9월까지/.test(v) && (rep++, z.from?.[i] !== '2026Q3')) bad.push([t, '3분기 표시 없음', v]); }));
  A.forEach(z => { if (z.blank) blank++; z.s.forEach((v, i) => { s++; if (z.from?.[i] !== N && z.from?.[i] !== '') bad.push([t, z.h, `자료의 분기 ${z.from?.[i]}: ${v}`]); if (/3분기 석 달|1월부터 9월까지|판매비와 관리비 가운데서는|지난해 말과 견주면/.test(v)) bad.push([t, z.h, v]); }); });
  B.forEach(z => { if (['floor', 'gap', 'usual'].includes(z.sec) && /1~9월|3분기에|그 안에서는/.test(z.q)) bad.push([t, z.id, z.q]); });
  const keep = G.map(g => globalThis[g]); G.forEach(g => { globalThis[g] = undefined; }); const C = go(); G.forEach((g, i) => { globalThis[g] = keep[i]; });
  const w = z => z.map(o => o.id + o.s.join(' ') + (o.blank || '')).join('\n'); if (w(A) !== w(C)) bad.push([t, '보고서 자료가 섞임', w(A).split('\n').find((l, i) => l !== w(C).split('\n')[i])]);
}
console.log(`내 4분기 대본 ${n}곳, 문장 ${s}개, 빈칸 ${blank}개, 3분기 표시를 확인한 보고서 문장 ${rep}개, 틀림 ${bad.length}`); bad.slice(0, 25).forEach(b => console.log('  틀림', b.join(' | '))); process.exitCode = bad.length ? 1 : 0;
