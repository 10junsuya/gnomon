// 지난 질문 바꾸기 시험. ① 답을 아는 질문을 회사마다 만들어 바뀐 숫자가 맞나 ② 우리 자료에 없는 것을 물은 덫에서 아무것도 바꾸지 않나 ③ 다른 회사 이름, 비슷한 이름에 속지 않나
// node tools/test_prev.mjs 묶은파일 (prev 를 내보내는 것)
import fs from 'fs'; const file = process.argv[2]; process.argv = [process.argv[0], process.argv[1], file, '000000']; const {ctxOf, L, P, ld, PB} = await import('./test_ir.mjs'); (0, eval)(fs.readFileSync(PB + 'askback.js', 'utf8'));
const won = v => { const a = Math.abs(v); return (a >= 1e4 ? `${Math.floor(a / 1e4)}조 ${Math.round(a % 1e4).toLocaleString('ko-KR')}억` : a >= 10 ? `${Math.round(a).toLocaleString('ko-KR')}억` : `${+a.toFixed(a >= 1 ? 1 : 2)}억`) + ' 원'; };
const TRAP = ['환율이 50원 떨어지면 영업이익이 얼마나 줄어듭니까?', '비상상제품 가동률은 몇 %입니까?', '올해 배당은 얼마로 생각하십니까?', '광고비가 30억 원으로 늘었는데 계속 이렇게 쓰실 건가요?', '젤리빈 매출은 얼마입니까?', '남극 매출이 12% 줄었는데 언제 회복됩니까?', '가입자 한 사람 매출이 35,000원이었는데 하반기 전망은?', '우주엘리베이터 영업이익은 언제 흑자가 됩니까?', '판매가격은 언제 올립니까?', '시장 점유율이 20%였는데 늘어납니까?', '과징금이 나오면 얼마로 보십니까?'];
let n = 0; const bad = [], all = Object.keys(P.co).filter(c => P.co[c][7]).filter((_, i) => i % 3 === 0); let hit = 0, ask = 0;
for (const t of all) {
  const x = ctxOf(t), A = ld('ask', 'PROASK', t), go = q => L.prev.again({text: q.join('\n'), P, t, D: x.D, f: x.f, A, X: null, LQ: '2026Q3'}), p = x.at(1), y1 = x.at(5);
  for (const r of go(TRAP)) { n++; if (!r.kept || r.q !== r.old || r.ev) bad.push([t, r.old, r.q]); }
  if (!(x.q.rev > 0 && p.rev > 0 && x.y.rev > 0 && y1.rev > 0)) continue; const g = (p.rev / y1.rev - 1) * 100, g3 = (x.q.rev / x.y.rev - 1) * 100;
  const Q = [`2분기 매출이 ${won(p.rev)}으로 1년 전보다 ${Math.abs(g).toFixed(1)}% ${g > 0 ? '늘었' : '줄었'}는데 어떤 고객 때문입니까?`, ...(x.q.op > 0 && p.op > 0 ? [`2분기 영업이익이 ${won(p.op)}이었는데 3분기에도 이어집니까?`] : []), ...(x.q.opm > 0 && p.opm > 0 ? [`영업이익률이 ${p.opm.toFixed(1)}%였는데 유지됩니까?`] : []), ...(x.q.inv > 0 && p.inv > 0 ? [`재고가 ${won(p.inv)}인데 평가손실 가능성은 없습니까?`] : [])], R = go(Q); ask += Q.length; hit += R.filter(r => !r.kept).length;
  if (R.length !== Q.length) bad.push([t, '질문을 잘못 나눔', R.length, Q.length]);
  R.forEach((r, i) => { n++; if (r.kept) return; const k = Q[i].includes('매출이') ? 0 : Q[i].includes('영업이익이') ? 1 : Q[i].includes('이익률') ? 2 : 3, s = r.q;
    if (k === 0) { if (!s.startsWith(`3분기 매출이 ${won(x.q.rev)}으로 1년 전보다 ${Math.abs(g3).toFixed(1)}% `) || (Math.abs(g3) >= .05 && !s.includes(g3 > 0 ? '늘었는데' : '줄었는데'))) bad.push([t, Q[i], s]); }
    else if (k === 1) { if (s !== `3분기 영업이익이 ${won(x.q.op)}이었는데 4분기에도 이어집니까?`) bad.push([t, Q[i], s]); } else if (k === 2) { if (s !== `영업이익률이 ${x.q.opm.toFixed(1)}%였는데 유지됩니까?`) bad.push([t, Q[i], s]); } else if (s !== `재고가 ${x.q.inv < .005 ? `${Math.round(x.q.inv * 1e4)}만 원` : won(x.q.inv)}인데 평가손실 가능성은 없습니까?`) bad.push([t, Q[i], s]); });
}
console.log(`회사 ${all.length}곳, 질문 ${n}개, 틀림 ${bad.length}, 바꿀 수 있는 것 가운데 바꾼 것 ${hit}/${ask}`); bad.slice(0, 20).forEach(b => console.log('  틀림', b.join(' | '))); process.exitCode = bad.length ? 1 : 0;
