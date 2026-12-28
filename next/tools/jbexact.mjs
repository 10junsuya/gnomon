/* 상황 장부(public/jb)의 큰 숫자 셋(매출, 영업이익, 순이익)을 재무 표(prokr.js)의 더 잔 숫자로 맞춘다.
   장부는 312.471억을 312.5로 줄여 두어서, 화면이 다시 반올림하면 한쪽은 312억, 한쪽은 313억이 됐다.
   차이가 0.051억 안일 때만 바꾼다(다른 숫자면 그대로 둔다). 장부를 다시 만든 뒤 한 번 돌린다: node tools/jbexact.mjs [--dry] */
import fs from 'fs'; globalThis.window = globalThis;
const R = new URL('..', import.meta.url).pathname, DRY = process.argv.includes('--dry'); (0, eval)(fs.readFileSync(R + 'public/prokr.js', 'utf8')); const P = PROKR;
let F = 0, N = 0, show = 0;
for (const f of fs.readdirSync(R + 'public/jb')) {
  const t = f.slice(0, -3), c = P.co[t]; if (!c) continue; const s = fs.readFileSync(R + 'public/jb/' + f, 'utf8'); globalThis.PROJB = {}; try { (0, eval)(s); } catch { continue; } const J = PROJB[t]; if (!J?.head || !J.q) continue;
  const at = (q, k) => c[7][P.Q.indexOf(q) - c[6]]?.[P.cols.indexOf(k)], y = `${+J.q.slice(0, 4) - 1}${J.q.slice(4)}`; let o = s, n = 0;
  for (const k of ['rev', 'op', 'ni']) { const h = J.head[k]; if (!h) continue; const w = h.map((v, i) => { const x = at([J.q, y][i], k); return v != null && x != null && x !== v && Math.abs(x - v) <= .051 ? x : v; });
    /* '영업손실 285' 처럼 줄 이름이 손실이라 부호 없이 적은 곳: 재무 표와 크기가 같고 부호만 거꾸로면 돌린다. 1년 전 칸이 재무 표에 없으면 같은 줄이므로 함께 돌린다 */
    const X = [J.q, y].map(q => at(q, k)), opp = i => h[i] != null && X[i] != null && h[i] * X[i] < 0 && Math.abs(h[i] + X[i]) <= .051; if (k !== 'rev' && (opp(0) || opp(1))) w.forEach((v, i) => { if (opp(i)) w[i] = X[i]; else if (v != null && X[i] == null && opp(1 - i) && v * h[1 - i] > 0) w[i] = -v; }); if (w[0] === h[0] && w[1] === h[1]) continue;
    const a = `"${k}":${JSON.stringify(h)}`, i = o.indexOf('"head":'); const j = o.indexOf(a, i); if (i < 0 || j < 0) continue; if (Math.round(Math.abs(w[0])) !== Math.round(Math.abs(h[0])) || Math.round(Math.abs(w[1])) !== Math.round(Math.abs(h[1]))) show++; o = o.slice(0, j) + `"${k}":${JSON.stringify(w)}` + o.slice(j + a.length); n++; }
  if (n) { F++; N += n; if (!DRY) { const tmp = R + 'public/jb/' + f + '.tmp'; fs.writeFileSync(tmp, o); fs.renameSync(tmp, R + 'public/jb/' + f); } }
}
console.log(`장부 ${F}곳, 숫자 줄 ${N}개를 재무 표 값으로 맞췄어요. 화면에서 1억이 어긋나던 줄 ${show}개`);
