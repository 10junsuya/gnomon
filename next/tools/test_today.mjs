/* 적힌 바탕 숫자가 반올림된 것이라 그 폭 안이면 맞은 것이다 */
/* 오늘 화면의 사실 한 줄 (src/protofact.js). node tools/test_today.mjs
   모든 줄: 글에 빈 값이 없고 판단하는 말이 없고, 비율과 배수를 다시 셈하면 맞다 */
import fs from 'fs'; import {factOf} from '../src/protofact.js';
const get = (f, k) => { globalThis.window = {}; (0, eval)(fs.readFileSync(new URL('../public/' + f, import.meta.url), 'utf8')); return window[k]; }, P = get('prokr.js', 'PROKR'), T = get('today.js', 'PROTODAY'), L = Array.isArray(T.r) ? T.r : Object.values(T).find(v => Array.isArray(v) && v.length > 1000), st = {}, bad = [];
const amt = s => { const m = /([−]?)(?:([\d,]+)조 ?)?(?:([\d,.]+)억)?/.exec(s); return (+(m[2] || '0').replace(/,/g, '') * 1e4 + +(m[3] || '0').replace(/,/g, '')) * (m[1] ? -1 : 1); };
for (const r of L) { if (!P.co[r[0]]) continue; const s = factOf(P, r), k = r[3]; if (!s) continue; st[k] = (st[k] || 0) + 1; const a = r[6]?.[0] / 1e8;
  if (/NaN|undefined|null|Infinity/.test(s)) bad.push(['빈 값', s]); if (/큰|작은|좋|나쁘|위험|우려|기대|유리|불리|부담/.test(s)) bad.push(['판단', s]); if (r[4] & 1) bad.push(['자회사의 일', s]);
  const m = /(?:현금|매출|순이익|자본총계) ([−\d,조억 .]+)의 ([\d,.]+)(배|%)$/.exec(s); if (m && a) { const y = /기간 ([\d.]+)년/.exec(s), b = amt(m[1]), h = b < 10 ? .051 : .51, u = m[3] === '%' ? 100 : 1, f = (n, t) => (y ? a / t : a) / n * u, Y = y ? +y[1] : 1, x = f(b, Y), v = +m[2].replace(/,/g, ''), e = u === 100 ? .51 : v >= 10 ? .51 : .051; if (v < f(b + h, Y + (y ? .051 : 0)) - e || v > f(Math.max(b - h, .01), Y - (y ? .051 : 0)) + e) bad.push(['다시 셈', P.co[r[0]][0], s, x.toFixed(2)]); } }
/* 공시유보 해제는 철회가 아니다 (필에너지, LS). 법원이 없앤 판결은 회사가 거둬들인 것이 아니고 금액을 새로 낼 돈처럼 보이지 않는다 (이오플로우) */
const row = (c, no) => L.find(r => r[0] === c && r[2] === no), pil = row('378340', '20261224900317'), eo = row('294090', '20261224900834'); if (pil && (pil[4] & 4 || /매출/.test(factOf(P, pil)))) bad.push(['필에너지', pil[4], factOf(P, pil)]); if (eo && (eo[4] & 4 || eo[6]?.[0] != null || factOf(P, eo) || !/법원이 기존 판결을 취소/.test(eo[6]?.[2]))) bad.push(['이오플로우', JSON.stringify(eo)]);
for (const r of L) if (P.co[r[0]] && r[3] === 'con' && /은행|증권|보험|금융/.test(P.co[r[0]][2]) && /매출/.test(factOf(P, r))) bad.push(['금융회사 매출', P.co[r[0]][0]]);
console.log('줄', L.length, '사실을 적은 줄', Object.values(st).reduce((x, y) => x + y, 0), JSON.stringify(st), '떨어짐', bad.length); bad.slice(0, 12).forEach(b => console.log(...b)); process.exit(bad.length || !L.length ? 1 : 0);
