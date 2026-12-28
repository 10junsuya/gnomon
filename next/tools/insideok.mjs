// "그 안에서는", "여기에는", "…손익에는"이라고 말한 금액이 정말 그 묶음의 속인지: tools/inside.json 의 원문 줄에서 다시 더해 본다. test_ir, test_say, test_inside 가 같이 쓴다
import fs from 'fs'; import path from 'path'; import {fileURLToPath} from 'url';
const H = path.dirname(fileURLToPath(import.meta.url)), RAW = JSON.parse(fs.readFileSync(path.join(H, 'inside.json'), 'utf8'));
const amt = s => { const m = /^(약 )?(?:([\d,]+)조 ?)?(?:([\d,.]+)억 ?)?(?:([\d,]+)(천)?만 ?)?원?$/.exec(String(s).trim().replace(/(\d+)천억/, '$1,000억')); if (!m) return null; const f = z => +(z || '0').replace(/,/g, ''); return [f(m[2]) * 1e4 + f(m[3]) + f(m[4]) * (m[5] ? 1e3 : 1) / 1e4, m[1] ? 500 : m[5] ? .0501 : m[4] ? .0051 : /\./.test(m[3] || '') ? .051 : m[2] && !m[3] ? 50 : .51]; };
const KIND = [[/^이것저것 묶은 잡(?:손실|이익)$/, n => /^잡(?:이익|손실|수익|비용|수입|손익)$/.test(n)], [/^환율로 난/, n => n === '환율'], [/^환율을 묶어 둔/, n => /확정계약/.test(n)], [/^사채를 갚으며/, n => /사채상환|사채의?상환/.test(n)], [/^투자 부동산의 값/, n => /투자부동산.*평가/.test(n)], [/^다른 회사를 싸게/, n => /^염가매수|^부의영업권/.test(n)], [/^다른 회사 지분을 판/, n => /기업.*(처분|매각)|지분.*처분/.test(n)], [/^땅, 건물, 설비를 판/, n => /(유형|무형|사용권|고정|비유동|리스|투자부동산).*(처분|매각)|매각예정/.test(n)], [/손상(?!각)/, n => /손상(?!각)/.test(n)], [/^금융자산을 팔아/, n => /(금융|증권|투자자산|투자주식|출자금|채권).*(처분|매각)/.test(n)], [/^금융상품의 값/, n => /평가|파생|선물|선도|스왑|공정가치|거래일/.test(n)], [/^낸 이자$/, n => /이자.*(비용|원가)$|^이자$/.test(n)], [/^받은 이자$/, n => /이자.*수익$|이자수익/.test(n)]];
/* 공정가치나 파생이라는 이름이 붙은 줄 가운데 값이 바뀐 것이 아닌 것 */
const DER = /파생|선도|선물|스왑|옵션/, FVN = n => DER.test(n) || /공정가치/.test(n), SPLIT = [[/^받은 배당/, n => /배당/.test(n)], [/^받은 이자$/, n => /이자(?!율)/.test(n) && /(수익|이익)$/.test(n)], [/^낸 이자$/, n => /이자(?!율)/.test(n) && /비용|원가/.test(n)], [/^파생상품 거래에서/, n => DER.test(n) && !/평가/.test(n) && /거래(?!일)|처분|정산|결제|청산/.test(n)], [/^파생상품에서/, n => DER.test(n) && !/평가/.test(n)], [/^금융자산을 팔아/, n => FVN(n) && !/평가/.test(n) && /처분|매각|상환/.test(n)], [/^금융상품에서/, n => FVN(n) && !/평가/.test(n) && /이익|손실|손익/.test(n)]];
const flat = n => n.replace(/\([^)]*\)|\s|^[ⅠⅡⅢⅣIVX\d.가-하]+\./g, '').replace(/^기타의(?=대손)/, ''), kind = n => { const q = flat(n); if (/매출채권/.test(q)) return q; const z = SPLIT.find(([, f]) => f(q)) || KIND.find(([, f]) => f(q)); return z ? String(z[0]) : q; };
const nameKind = n => { const z = SPLIT.find(([r]) => r.test(n)) || KIND.find(([r]) => r.test(n)); return z && !/매출채권/.test(n) ? String(z[0]) : kind(n); };
const loss = n => !/(이익|수익|차익|환입액?|보험금|임대료|보조금|받은 이자|받은 배당|값이 오른 몫|되돌린 몫)$/.test(n);
/* 묶음 g 에서 이름 n 의 [이번, 1년 전, 묶음, 다른 갈래들] */
function sum(t, g, n) { const z = RAW[t]?.[g]; if (!z) return null; const k = nameKind(n), S = {}; for (const i of z.i) { const q = S[kind(i[0])] ||= [0, 0]; q[0] += i[1]; q[1] += i[2]; } return S[k] ? {v: S[k], S, k, z} : null; }
export const FORM = /그 안에서(?!는 .+에서 .+(?:으로|로) 가장 많이)|^여기에는 |^(기타|금융)손익(?:에는|에도|을 모두 더해) /;
/* s 문장, before 앞 글(어느 묶음 이야기인지), next 바로 뒤 문장. 맞으면 '', 틀리면 까닭 */
export function insideBad(t, s, before = '', next = '') {
  const g0 = /^(기타|금융)손익/.exec(s)?.[0], P = [...before.matchAll(/금융자산 처분|금융(?:손익|비용|수익|원가)|기타(?:손익|비용|수익|영업외\S*|손실|이익)|영업외(?:비용|수익|손익)|순금융\S*|지분법과 관계기업|법인세|중단영업|관계기업\S*/g)].at(-1)?.[0], g = g0 || (P && (/금융/.test(P) ? '금융손익' : /기타|영업외/.test(P) ? '기타손익' : P)); if (!g) return '어느 묶음인지 모름';
  const near = (a, v) => { const z = amt(a); return z && Math.abs(z[0] - Math.abs(v)) <= z[1] + .011; }; let m;
  if (m = /손익에(도|는 거꾸로) 환율로 난 (손실|이익) (.+?)이 (?:따로 있습니다|있어, 둘을 더하면 (손실|이익) (.+)입니다)\.$/.exec(s)) { const a = sum(t, g, '환율로 난 손실'), b = sum(t, g === '금융손익' ? '기타손익' : '금융손익', '환율로 난 손실'); if (!a || !b) return '환율 줄이 없음'; if (!near(m[3], a.v[0]) || (m[2] === '손실') !== a.v[0] < 0) return `환율 ${a.v[0]}`; if ((a.v[0] * b.v[0] > 0) !== (m[1] === '도')) return '방향'; return m[4] && (!near(m[5], a.v[0] + b.v[0]) || (m[4] === '손실') !== a.v[0] + b.v[0] < 0) ? `더하면 ${a.v[0] + b.v[0]}` : ''; }
  if (m = /(?:가장 크게 달라진 것은 (.+), ((?:약 )?\d[\d,.조억천만 ]*원)입니다|(?:그 안에서는|모두 더해 보면) (.+)[이가] ((?:약 )?\d[\d,.조억천만 ]*원)(?:으로|로) 가장 큽니다|(?:여기에는|손익에는) (.+?) ((?:약 )?\d[\d,.조억천만 ]*원)도 들어 있습니다)\.$/.exec(s)) {
    const n = m[1] || m[3] || m[5], a = m[2] || m[4] || m[6], x = sum(t, g, n); if (!x) return `${g} 안에 없음`; if (!near(a, x.v[0])) return `${g} 안에서는 ${x.v[0].toFixed(2)}`; if (loss(n) !== x.v[0] < 0) return '손실인지 이익인지'; if (m[5]) return '';
    if (!x.z.ok) return '속을 다 읽지 못한 묶음'; const d = Math.sign(x.v[0]), f = m[1] ? v => (v[0] - v[1]) * d : v => v[0] * d; return Object.values(x.S).some(v => f(v) > f(x.v) + .06) ? '더 큰 것이 있음' : ''; }
  if (m = /가장 크게 달라진 것은 (.+)입니다\.$/.exec(s)) { const x = sum(t, g, m[1]), q = /^1년 전 (.+? 원)에서 이번 석 달 (.+? 원)(?:으로|로) 줄었습니다\.$/.exec(next); if (!x || !q) return '없음'; if (!near(q[1], x.v[1]) || !near(q[2], x.v[0]) || loss(m[1]) !== x.v[1] < 0) return `${x.v}`; const d = Math.sign(x.v[0] - x.v[1]); return Object.values(x.S).some(v => (v[0] - v[1]) * d > (x.v[0] - x.v[1]) * d + .06) ? '더 크게 달라진 것이 있음' : ''; }
  return '모르는 꼴';
}
/* '1년 전에는 N A이 있었지만, 이번에는 거의 없습니다.' */
export const goneOk = (t, n, a) => ['기타손익', '금융손익'].some(g => { const x = sum(t, g, n), z = amt(a); return !!x && z && Math.abs(z[0] - Math.abs(x.v[1])) <= z[1] + .011 && loss(n) === x.v[1] < 0 && Math.abs(x.v[0]) < Math.abs(x.v[1]) * .051; });
/* 'A에서 B로 줄었습니다.' */
export const insAny = (t, a, b) => ['기타손익', '금융손익'].some(g => { const z = RAW[t]?.[g]; if (!z) return false; const S = {}; for (const i of z.i) { const q = S[kind(i[0])] ||= [0, 0]; q[0] += i[1]; q[1] += i[2]; } const A = amt(a), B = amt(b); return !!A && !!B && Object.values(S).some(v => Math.abs(A[0] - Math.abs(v[1])) <= A[1] + .011 && Math.abs(B[0] - Math.abs(v[0])) <= B[1] + .011); });
/* '이번 순이익에는 N A도 들어 있습니다.': 개요와 같은 자료(whyai 의 b), below 의 o, prokr 의 big */
export const inNi = (P, t, n, a) => { const z = amt(a), f = s => s.replace(/\s/g, '').slice(0, 3), ok = v => z && Math.abs(z[0] - v) <= z[1] + .011; return !!(globalThis.WHYAI9?.[t]?.b || []).some(b => b.per === '3' && ok(b.v) && (b.d < 0) === loss(n)) || !!globalThis.BELOW?.co?.[t]?.o?.some(o => o[0] === n && ok(o[1])) || !!P.big?.[t]?.some(b => ok(b.q) && f(b.n) === f(n)); };
/* 이름 없이 '잡이익'으로만 적은 줄이 정말 있나 */
export const hasItem = (t, n) => ['기타손익', '금융손익'].some(g => RAW[t]?.[g]?.i.some(i => flat(i[0]) === flat(n)));
/* 환율로 난 손익: g 묶음의 것, g 가 없으면 두 묶음을 더한 것 */
export const fxIn = (t, w, a, g) => { const f = g => sum(t, g, '환율로 난 손실')?.v[0] ?? null, v = g ? f(g) : f('금융손익') + f('기타손익'), z = amt(a); return v != null && !!z && Math.abs(z[0] - Math.abs(v)) <= z[1] + .011 && (w === '손실') === v < 0; };
/* '거꾸로 깎은 항목도 있어, 모두 더하면 그보다 작습니다': 어느 갈래 하나가 그 묶음 전체보다 큰 곳이 있나 */
export const overOk = (t, w) => ['기타손익', '금융손익'].some(g => { const z = RAW[t]?.[g]; if (!z) return false; const S = {}; for (const i of z.i) S[kind(i[0])] = (S[kind(i[0])] || 0) + i[1]; const a = z.t[0]; return (w === '깎은') === a > 0 && Object.values(S).some(v => v * a > 0 && Math.abs(v) > Math.abs(a) * 1.09); });
