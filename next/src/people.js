// 화면의 우리 말에서 사람 이름을 가린다 (tools/people.py → people.json). 원문 칸은 그대로 둔다
//   hide(접수번호, 글) → 이름을 '개인', '개인 3명'으로    ceoSay(공시 줄) → 대표이사가 몇 명에서 몇 명으로 바뀌었나 ('함' 말끝), 못 읽으면 ''    ceoWhy(공시 줄) → 이름을 뺀 까닭
// 시험: node tools/test_people.mjs
import N from './people.json' with {type: 'json'}; import {limOf} from './evmore.js';
const esc = z => z.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), JO = {가: '이', 를: '을', 는: '은', 와: '과', 로: '으로', 랑: '이랑'};
/* 최대주주가 사람에서 다른 사람으로 바뀐 것: 이름은 말하지 않고 어떻게(증여, 상속, 매매), 지분이 몇 %에서 몇 %로. 둘 다 사람이 아니면 ''. e 는 '해요' 여부 (와이지-원) */
export function ownMove(i) {
  const g = k => (i.raw || []).find(x => x[0] === k)?.[1] || '', a = g('바뀌기 전'), b = g('바뀐 뒤'), w = g('사유'), man = s => /^개인/.test(hide(i.no, s).trim()), pc = s => /([\d.]+)%\s*$/.exec(s.trim())?.[1]; if (!a || !b || !man(a) || !man(b)) return null;
  const kin = /특수 ?관계|친인척|가족|배우자|자녀|장남|차남|부친|모친/.test(w), how = /증여|수증/.test(w) ? `${kin ? '특수관계인 사이에 ' : ''}주식을 증여해서` : /상속|사망|부고/.test(w) ? '상속으로 주식이 넘어가서' : /장내 ?매도/.test(w) ? '앞 최대주주가 시장에서 주식을 팔아서' : /장내 ?매수/.test(w) ? '새 최대주주가 시장에서 주식을 사서' : /유상증자|신주/.test(w) ? '새 주식을 받아서' : /양수도|매매 ?계약|장외/.test(w) ? '주식을 사고팔아서' : '', x = pc(a), y = pc(b);
  return {how, x, y, same: x && x === y};
}
export function hide(no, s) {
  const L = N[no]; if (!L || !s) return s; const n = `(?:${[...L].sort((a, b) => b.length - a.length).map(esc).join('|')})(?:\\s*\\([^)]{0,20}\\))?`;
  return String(s).replace(new RegExp(`(?:주주 )?${n} (?=(?:대표이사|대표|회장|의장|사장|이사)(?![가-힣]))`, 'g'), '').replace(new RegExp(`(?<![가-힣])${n}(?:\\s*(?:,|및|과|와|·)\\s*${n})*(?:\\s*[外외] ?(?:특수관계인 ?)?(\\d+) ?(?:인|명)?)?(가(?![가-힣])|를(?![가-힣])|는(?![가-힣])|와(?![가-힣])|로(?![가-힣]))?`, 'g'), (m, x, j) => { const c = (m.match(new RegExp(n, 'g')) || []).length + (+x || 0); return (c > 1 ? `개인 ${c}명` : '개인') + (j ? JO[j] : ''); }).replace(/개인(?: \d+명)?(?:, 개인(?: \d+명)?)+/g, m => `개인 ${m.split(', ').reduce((a, z) => a + +(z.match(/\d+/)?.[0] || 1), 0)}명`);
}
const raw = (i, k) => (i.raw || []).find(x => x[0] === k)?.[1] || '', set = z => [...new Set(String(z).replace(/\([^)]*\)?/g, '').replace(/(?:각자|공동|단독)? ?대표(?:이사)?/g, '').split(/[,/;·\n]| 및 | 외 /).map(x => x.replace(/\s/g, '')).filter(x => x.length > 1 && !/^\d/.test(x)))];
export function ceoOf(i) { const b = set(raw(i, '바뀌기 전')), a = set(raw(i, '바뀐 뒤')); if (!b.length || !a.length) return null; const keep = b.filter(x => a.includes(x)).length; return {b: b.length, a: a.length, keep, out: b.length - keep, add: a.length - keep, names: [...new Set([...a, ...b])]}; }
/* verb: [바뀌었, 늘었, 줄었] 에 붙는 말끝은 부르는 쪽이 정한다 */
export function ceoSay(i, E = ['바뀜', '늘어남', '줄어듦']) {
  const z = ceoOf(i); if (!z) return ''; if (!z.out && !z.add) return `대표이사의 맡은 일이나 방식이 ${E[0]}`; if (!z.out) return `대표이사가 ${z.b}명에서 ${z.a}명으로 ${E[1]}`; if (!z.add) return `대표이사가 ${z.b}명에서 ${z.a}명으로 ${E[2]}`;
  const how = z.a === z.b ? '' : `(${z.b}명에서 ${z.a}명으로)`; return z.keep ? `대표이사 ${z.b}명 가운데 ${z.out}명이 ${E[0]}${how}` : `대표이사가 ${z.b > 1 ? '모두 ' : ''}${E[0]}${how}`;
}
export function ceoWhy(i) {
  const z = ceoOf(i), q = raw(i, '사유'); if (!q) return ''; const M = '\u0001', FX = {을: '를', 이: '가', 은: '는', 과: '와', 으로: '로'};
  return (z?.names || []).reduce((s, n) => s.replace(new RegExp(`${esc(n)}(?:\\s*\\([^)]*\\))?\\s*(?:님|씨)?`, 'g'), M), q).replace(new RegExp(`${M}(?:\\s*(?:,|및|·|/|와|과)\\s*${M})+`, 'g'), M).replace(new RegExp(`이사\\s*${M}\\s*(을|이|은|과|으로)(?![가-힣])`, 'g'), (m, j) => `이사${FX[j]}`).replace(new RegExp(`\\s*${M}\\s*(?:을|를|이|가|은|는|의|과|와|으로|로)?(?=[\\s,.)]|$)|\\s*${M}\\s*`, 'g'), ' ').replace(/\(\s*\)/g, '').replace(/\s+(?=[,.)])/g, '').replace(/^[\s,:및·]+(?=\S)/, '').replace(/\s{2,}/g, ' ').trim();
}
/* 오늘 자료(today.js)의 줄과 다가오는 날에서도 이름을 가린다. 한 번만 바꾼다 */
export function veil(T) {
  if (!T || T.veiled) return T; T.veiled = 1;
  for (const r of T.r || []) { const e = r[6]; if (!e) continue; if (r[3] === 'loan' && limOf(r[2])) e[2] = limOf(r[2]) === 1 ? '빌릴 수 있는 한도를 늘림(빌린 돈이 아님)' : '단기차입금 증가(빌리지 않은 한도도 들어 있음)'; if (r[3] === 'ceo') { const m = /^대표이사 변경\. 바뀌기 전 (.*)$/.exec(e[2] || ''), s = m && ceoSay({raw: [['바뀌기 전', m[1]], ['바뀐 뒤', e[3] || '']]}); e[2] = s || '대표이사 변경'; e[3] = ''; e[4] = ''; } else if (N[r[2]]) { e[2] = hide(r[2], e[2]); e[3] = hide(r[2], e[3]); } }
  return T;
}
