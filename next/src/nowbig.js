// 지금 벌어지고 있는 큰 일: 공장 멈춤과 거래중단, 상장폐지 개선기간, 판결의 결과. 표는 nowbig.json (tools/nowbig.py). 개요, 질문, 대본, 제품 탭이 같은 말을 하도록 여기서만 읽는다
//   stops(t)  → [{...줄, st: 'now' 지금 멈춤, 'next' 곧 멈춤, 'held' 법원이 처분을 멈춰 둠, 'past' 끝남, s: '해요' 문장, say: '습니다' 문장}] 무거운 차례. 하루이틀 멈춘 것은 short: 1
//   nowStops(t) → 개요, 질문, 대본에서 말할 만한 것만 (지금, 곧, 멈춰 둔 것. 끝난 것은 7월 뒤에 매출의 10% 넘게 걸린 것만)
//   impOf(t)  → {e: 끝나는 날, y: 까닭, s, say, no, q} 또는 null    verdict(접수번호) → '법원이 …했어요' 또는 '', mineLaw(접수번호) → 이 회사가 낸 소송인가    shutAt(t, 이름) → 가동률 줄 옆에 붙일 말 또는 ''
// 시험: node tools/test_nowbig.mjs
import {whoOf} from './evwho.js';
import {courtOf} from './live.js';
import N from './nowbig.json' with {type: 'json'};
export const ASOF = N.asof; const day = d => `${d.slice(0, 4)}년 ${+d.slice(4, 6)}월 ${+d.slice(6)}일`, md = d => (d.slice(0, 4) === ASOF.slice(0, 4) ? `${+d.slice(4, 6)}월 ${+d.slice(6)}일` : day(d));
const bat = s => { const c = String(s).replace(/\([^)]*\)$|[^가-힣A-Za-z0-9]+$/g, '').trim().at(-1)?.charCodeAt(0); return c >= 0xac00 && c <= 0xd7a3 ? (c - 0xac00) % 28 : 0; }, iga = s => s + (bat(s) ? '이' : '가'), eul = s => s + (bat(s) ? '을' : '를');
const won = v => (v >= 1e4 ? (n => `${Math.floor(n / 1e4)}조${n % 1e4 ? ` ${(n % 1e4).toLocaleString('ko-KR')}억` : ''}`)(Math.round(v)) : v >= 10 ? `${Math.round(v).toLocaleString('ko-KR')}억` : `${v.toFixed(1)}억`) + ' 원', pc = p => `${p >= 10 ? Math.round(p) : +p.toFixed(1)}%`;
const gap = (a, b) => (Date.UTC(+b.slice(0, 4), +b.slice(4, 6) - 1, +b.slice(6)) - Date.UTC(+a.slice(0, 4), +a.slice(4, 6) - 1, +a.slice(6))) / 864e5;
const WHY = {fix: '정기 보수', hack: '사이버 공격', fire: '화재', strike: '파업', safe: '사고 뒤의 안전 교육과 점검', acc: '중대재해', gmp: '의약품 제조 기준을 맞추는 공사', raw: '원재료가 모자라서', tool: '설비 교체', move: '생산을 다른 곳으로 옮기거나 합쳐서', loss: '손실이나 줄어든 매출', old: '낡은 설비', law: '법을 어겨 받은 처분'};
export const stateNow = (x, now = ASOF) => (x.held ? 'held' : x.re && x.re <= now || x.part ? 'past' : x.f > now ? 'next' : x.e && x.e <= now ? 'past' : 'now');
/* '…습니다' 문장을 '…해요'로 */
const ye = w => (/%$/.test(w) || !bat(w) ? '예요' : '이에요');
const yo = t => t.replace(/([^\s]+)입니다/g, (_, w) => w + ye(w)).replace(/못합니다/g, '못해요').replace(/졌습니다/g, '졌어요').replace(/이겼습니다/g, '이겼어요').replace(/끝냅니다/g, '끝내요').replace(/멈춥니다/g, '멈춰요').replace(/끝납니다/g, '끝나요').replace(/이어집니다/g, '이어져요').replace(/습니다/g, '어요');
const sq = z => z.replace(/[^가-힣A-Za-z0-9]/g, ''), place = x => { const w = x.w.replace(/\s*\((?:주|국내)\)\s*/g, ' ').replace(/^종속회사인\s*/, '').replace(/에 대한 영업정지$/, '').replace(/ 의 /g, '의 ').trim(); return w; };
/* 걸린 매출이 무엇의 몇 %인지. 자회사 일은 이 회사 최근 1년 연결 매출로 다시 셈한 값(stops 가 cp 를 단다), 연결에 안 드는 회사면 그 회사 매출의 몫이라고 말한다 */
const part = x => (x.cp ? `이 회사 최근 1년 연결 매출의 ${pc(x.p)}` : x.out ? `공시에 적힌 그 자회사 매출의 ${pc(x.p0)}이고, 이 회사 연결에는 안 드는 곳` : `공시에 적힌 ${x.own ? '그 자회사 ' : ''}매출의 ${pc(x.p)}`);
const revOf = t => { const K = globalThis.PROKR, c = K?.co?.[t], i = c && K.Q.indexOf('2026Q3') - c[6], j = K?.cols.indexOf('rev'), L = c ? [0, 1, 2, 3].map(n => c[7]?.[i - n]?.[j]) : [null]; return L.every(v => v > 0) ? L.reduce((a, b) => a + b, 0) : 0; };
function tell(x, st) {
  const S = x.sub ? `자회사 ${x.sub === '자회사' ? '' : x.sub}`.trim() : '', w = place(x), own = S, at = !S ? w : sq(w.replace(/\([^)]*\)/g, '').replace(/HD/g, '에이치디')).startsWith(sq(x.sub).replace(/HD/g, '에이치디')) ? `자회사 ${w}` : `${S} ${w}`, F = x.f && md(x.f), E = x.e && md(x.e), y = x.y === 'safe' && /중대 ?재해|사망/.test(x.q || '') ? '중대재해 뒤의 안전 교육과 점검' : WHY[x.y], cost = x.p == null ? '' : `${x.a ? `여기에 걸린 한 해 매출은 ${won(x.a)}, ` : '여기에 걸린 한 해 매출은 '}${part(x)}입니다.`, A = [];
  if (x.k === 'bid') { const who = own ? iga(own) : '이 회사가'; if (st === 'held') return [`${who} 나라와 공공기관 입찰에 들어가지 못하게 하는 처분을 받았지만, 법원이 판결이 날 때까지 그 처분을 멈춰 두었습니다.`, courtOf(x.no)?.say, cost && `지면 막힐 곳에서 나온 한 해 매출은 ${x.a ? `${won(x.a)}, ` : ''}${part(x)}입니다.`].filter(Boolean).join(' ');
    A.push(st === 'past' ? `${who} ${F}부터 ${x.e ? `${md(x.re || x.e)}까지` : ''} 나라와 공공기관 입찰에 들어가지 못했고, 지금은 끝났습니다.` : `${who} ${F}부터 ${E ? `${E}까지 ` : ''}나라와 공공기관 입찰에 들어가지 못합니다.`); if (cost) A.push(`그쪽에서 나온 한 해 매출은 ${x.a ? `${won(x.a)}, ` : ''}${part(x)}입니다.`); return A.join(' '); }
  if (x.k === 'deal') { A.push(`${w ? `${w}${bat(w) ? '과' : '와'}의 ` : ''}거래가 ${F}${st === 'next' ? '에 끝납니다' : '부터 끊겼습니다'}.`); if (cost) A.push(cost.replace('여기에 걸린 한 해 매출', '여기에서 나온 한 해 매출')); return A.join(' '); }
  const what = x.k === 'make' ? (/제조업무 ?정지/.test(w) ? '알약 같은 약의 제조' : `${at.replace(/ ?생산$/, '')} 생산`) : '', biz = x.k === 'sell' ? at.replace(/ ?(?:일시 )?영업정지$/, '') : '';
  if (x.k === 'sell' && x.y === 'law' || x.k === 'sell' && x.y === 'acc') { const T = `‘${biz}${/정지|취소/.test(biz) ? '’' : '’ 영업정지'} 처분`; if (st === 'held') return [`${T}을 받았지만, 법원이 판결이 날 때까지 그 처분을 멈춰 두었습니다.`, courtOf(x.no)?.say, cost].filter(Boolean).join(' '); A.push(`${T}${x.f ? `이 ${F}부터 ${E ? `${E}까지` : ''}${st === 'past' ? '였고, 지금은 끝났습니다' : st === 'next' ? ' 이어집니다' : ' 이어지고 있습니다'}` : '을 받았습니다'}.`); if (cost) A.push(cost); return A.join(' ').replace(/ {2,}/g, ' ').replace('까지였고', '까지였고'); }
  const N1 = what || (/(?:사업|서비스|거래\)|유통사업\))$/.test(biz) ? biz : `${biz} 영업`);
  if (x.part) { A.push(`파업으로 ${what}이 ${F}과 ${E} 사이에 몇 차례 멈췄습니다. 파업이 끝났다는 공시는 아직 없습니다.`); if (cost) A.push(cost); return A.join(' '); }
  A.push(st === 'past' ? `${eul(N1)} ${F}부터 멈췄다가 ${x.re ? `${md(x.re)}에 다시 시작했다고 공시했습니다` : `${E}에 다시 시작한다고 했습니다`}.` : x.end ? `${eul(N1)} ${F}${st === 'next' ? '에' : '에'} 끝${st === 'next' ? '냅니다' : '냈습니다'}.` : `${iga(N1)} ${F}부터 ${st === 'next' ? '멈춥니다' : '멈춰 있습니다'}.${st === 'past' ? '' : E ? ` 다시 여는 날은 ${E}로 적었습니다.` : st === 'next' ? ' 다시 여는 날은 적지 않았습니다.' : ' 다시 시작했다는 공시는 찾지 못했습니다.'}`);
  if (x.e0 && x.ed && st !== 'past') A.push(x.e ? `처음에는 ${md(x.e0)}에 다시 연다고 적었다가 ${md(x.ed)}에 고쳤습니다.` : `처음에는 ${md(x.e0)}에 다시 시작한다고 적었다가, ${md(x.ed)}에 날을 정하지 못했다고 고쳤습니다.`); if (x.un) A.push(`${md(x.un)}에도 고쳐 냈는데, 그 본문은 받아 두지 않아 무엇을 고쳤는지 확인하지 못했습니다.`);
  if (y) A.push(`까닭은 ${/서$/.test(y) ? { raw: '원재료가 모자란 것', move: '생산을 다른 곳으로 옮기거나 합치는 것' }[x.y] : y}입니다.`); if (cost) A.push(cost); return A.join(' ');
}
const memo = {};
export function stops(t) { return memo[t] ||= (N.co[t]?.stop || []).map(x0 => { const w = x0.sub ? whoOf(x0.no) : null, R = x0.sub && x0.a > 0 && x0.p != null ? revOf(t) : 0, x = w?.out && x0.p != null ? {...x0, out: 1, p0: x0.p} : R ? {...x0, p: x0.a / R * 100, cp: 1} : x0; const st = stateNow(x), say = tell(x, st), end = x.re || x.e; return {...x, st, say, s: yo(say), short: x.f && end && gap(x.f, end) <= 10 ? 1 : 0}; }).sort((a, b) => 'now next held past'.indexOf(a.st) - 'now next held past'.indexOf(b.st) || (b.p || 0) - (a.p || 0)); }
/* 이번 분기 앞에 이미 끝낸 사업과 거래는 '이번에 달라진 것'이 아니다 */
const stale = x => x.st === 'now' && !x.e && x.f < '20260701' && x.d < '20260701';
export const nowStops = t => stops(t).filter(x => !x.short && !stale(x) && (x.st === 'past' ? (x.re || x.e) >= '20260701' && x.p >= 10 : true));
export function impOf(t) { const z = N.co[t]?.imp; if (!z) return null; const say = `개선기간은 ${day(z.e)}까지입니다.${z.y ? ` 보고서에 적힌 까닭은 ${z.y[0]}입니다.` : ''}`; return {...z, y: z.y?.[0] || '', yq: z.y?.[1] || '', say, s: yo(say)}; }
const VD = {back: ['낸 쪽이 거둬들였어요', '낸 쪽이 거둬들임'], out: ['법원이 따져 보지 않고 돌려보냈어요(각하)', '법원이 따져 보지 않고 돌려보냄(각하)'], no: ['법원이 낸 쪽의 요구를 받아들이지 않았어요(기각)', '법원이 낸 쪽의 요구를 받아들이지 않음(기각)'], part: ['법원이 낸 쪽의 요구를 일부만 받아들였어요', '법원이 낸 쪽의 요구를 일부만 받아들임'], yes: ['법원이 낸 쪽의 요구를 받아들였어요', '법원이 낸 쪽의 요구를 받아들임'], keep: ['앞 판결을 다시 다툰 것인데 법원이 받아들이지 않아 앞 판결이 그대로예요', '앞 판결을 다시 다퉜지만 그대로임'], turn: ['법원이 앞 판결을 모두 또는 일부 뒤집었어요', '법원이 앞 판결을 모두 또는 일부 뒤집음'], settle: ['끝까지 다투지 않고 화해나 조정으로 끝났어요', '화해나 조정으로 끝남'], seize: ['돈을 받을 쪽이 이 회사의 예금 같은 재산을 압류해 받아 갈 수 있게 법원이 허가했어요', '상대가 이 회사의 재산을 압류할 수 있게 됨'], seize1: ['이 회사가 상대의 예금 같은 재산을 압류해 받아 갈 수 있게 법원이 허가했어요', '상대의 재산을 압류할 수 있게 됨'], xpay: ['서로 낸 소송에서 법원이 이 회사에 돈을 물어 주라고 했어요', '서로 낸 소송에서 물어 줄 돈이 생김'], xget: ['서로 낸 소송에서 법원이 상대에게 돈을 물어 주라고 했어요', '서로 낸 소송에서 받을 돈이 생김']};
let ALL; const find = no => (ALL ||= Object.assign({}, ...Object.values(N.co).map(o => o.law || {})))[no];
/* 판결의 결과. short 면 공시 표에 쓰는 짧은 꼴 */
export const verdict = (no, short) => { const z = find(no); return z ? (VD[z[1] && VD[z[0] + '1'] ? z[0] + '1' : z[0]] || ['', ''])[short ? 1 : 0] : ''; };
/* 판결이 이 회사에 물어 주라고 한 돈(억, 이자 빼고). 여럿이 함께 진 소송에서 제 몫만 (바이오노트 10억, 에스디바이오센서 990억) */
export const owed = no => find(no)?.[2] || 0;
export const mineLaw = no => !!find(no)?.[1];   // 이 회사가 낸 소송
/* 가동률 줄의 공장 이름과 맞으면. '익산공장'과 '익산 공장'은 같고, 이름이 '공장' 앞 두 글자 이상 같아야 한다 */
const spot = s => [...String(s).replace(/\s/g, '').matchAll(/([가-힣A-Z0-9]{2,8}?)(?:제?\d?공장|사업장|제강소)/g)].map(m => m[1].replace(/^.*(?:주식회사|주\))/, '')).filter(z => z.length > 1 && !/^(?:사업|생산|제조|국내|해외|전체|본사)$/.test(z));
export function shutAt(t, name) { const k = String(name).replace(/\s/g, ''); for (const x of stops(t)) { if (x.k !== 'make' || x.short || x.st === 'past') continue; const P = spot(x.w + ' ' + (x.t || '')); if (P.some(p => k.includes(p))) return x.st === 'next' ? `${md(x.f)}에 ${x.end ? '생산을 끝낼 예정' : '멈출 예정'}` : x.end ? `${md(x.f)}에 생산을 끝냄` : `${md(x.f)}부터 멈춤${x.e ? `, ${md(x.e)}까지` : ''}`; } return ''; }
