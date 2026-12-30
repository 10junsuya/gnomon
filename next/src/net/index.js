// 그물: 두뇌(말을 코드로 옮기는 모델)의 답을 앱의 조건으로 바로잡는다. 두뇌 서버가 아직 없어 화면은 부르지 않는다 (ON 이 false)
//   const net = await netOf(X); const r = net.answer(문장, 두뇌가 낸 글) → {c 조건, see 표, go 회사 보기, lost 못 읽은 말, nay 안내, asks 되묻기, how 알림, hold 멈춤} 또는 null(답이 깨짐: 규칙이 읽은 답을 쓴다)
//   X 는 ProSeek 이 쓰는 {P, F, W, table} 그대로. 엔진은 앱의 proseek.js 하나뿐이다
export const ON = false;
let it = null, of = null;
export async function netOf(X) { if (it && of === X.F) return it; const {setX} = await import('./x.js'), {tie} = await import('../proseek.js'); setX(tie(X)); of = X.F; const m = await import('./move.js'); return it = {answer: (q, raw) => { try { return m.brain2(q, raw); } catch { return null; } }, raw: m.brain2, S: m.S}; }
