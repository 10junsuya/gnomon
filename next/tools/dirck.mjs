// "A에서 B로 … 늘었/줄었/올랐/내렸 …" 을 글만 보고 앞뒤 값과 다시 맞춘다. 어느 문장이든, 누가 썼든(규칙, AI, 회사가 적은 말) 같은 문장에 앞뒤 값이 있으면 본다. 마이너스는 마이너스로 읽는다
const N = '(−|-)?((?:약 )?(?:[\\d,]+조 ?)?(?:[\\d,.]+(?:천)?억 ?)?(?:[\\d,.]+(?:천)?만)? ?원|[\\d,.]+ ?%(?!p|포인트)|[\\d,.]+일)', UP = /늘|올랐|올라|높아|커졌|커지|커져|길어|많아|비싸/, DN = /줄|내렸|내려|낮아|작아|짧아|떨어|적어|싸졌/, SAME = /거의 (그대로|같)|비슷/;
const val = (s, g) => { let v; const z = s.replace('약 ', '').replace(/\s/g, ''); if (/원$/.test(z)) { const m = /^(?:([\d,]+)조)?(?:([\d,.]+)(천)?억)?(?:([\d,.]+)(천)?만)?원$/.exec(z); if (!m || !(m[1] || m[2] || m[4])) return null; const n = x => +(x || '0').replace(/,/g, ''); v = n(m[1]) * 1e4 + n(m[2]) * (m[3] ? 1000 : 1) + n(m[4]) * (m[5] ? 1000 : 1) / 1e4; } else v = +z.replace(/[^\d.]/g, ''); return Number.isFinite(v) ? (g ? -v : v) : null; };
const P = new RegExp(`${N}에서 ${N}(?:으로|로|이|가)(?=((?:[^.?!]|\\.\\d)*))`, 'g'), WORD = /거의 (?:그대로|같)|비슷|늘[^ ]*|줄[^ ]*|올랐|올라|내렸|내려|높아|낮아|커졌|커지|커져|작아|길어|짧아|떨어|많아/;
/* 어긋난 문장 조각들. seen 에는 본 수를 센다 */
export function crossed(text, seen = {n: 0}) {
  const bad = []; for (const m of String(text || '').matchAll(P)) {
    const a = val(m[2], m[1]), b = val(m[4], m[3]); if (a == null || b == null || /원$/.test(m[2].trim()) !== /원$/.test(m[4].trim()) || /%/.test(m[2]) !== /%/.test(m[4])) continue; const w = WORD.exec(m[5]), next = m[5].search(/에서 |, [^,]*[은는] /); if (!w || next >= 0 && next < w.index || w.index > 34) continue; seen.n++;
    const ok = SAME.test(w[0]) || /거의/.test(w[0]) ? Math.abs(b - a) <= Math.max(Math.abs(a) * .1, 2) : UP.test(w[0]) ? b > a : DN.test(w[0]) ? b < a : true; if (!ok) bad.push((m[0] + m[5]).slice(0, 110)); }
  return bad;
}
