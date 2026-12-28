// 올해 새로 연결에 들어온 회사. 표는 newco.json (tools/newco.py). 개요, 질문, 대본이 같은 말을 하도록 여기서만 읽는다
//   buys(t)   → 남의 회사를 산 일 [{...줄, st: 'in' 9월 말 숫자에 들어 있음, 'late' 9월 뒤에 끝나 아직 숫자에 없음, 'plan' 앞으로 끝남, 'said' 끝났다고 적었지만 분기보고서에서 합친 글을 못 찾음, s: '해요' 문장, say: '습니다' 문장}] 큰 차례
//   bigBuys(t) → 그 가운데 개요, 질문, 대본에서 말할 만큼 큰 것 (자기자본의 5%, 한 해 매출의 5% 따위)
//   moves(t)  → 남의 회사를 산 것이 아닌 것: k 'more' 이미 자회사인 곳에 돈을 더 넣거나 지분을 더 삼, 'new' 새로 세움. 이것을 '인수'라고 부르지 않는다
//   outs(t)   → 나간 회사 [[이름, 'sell'|'merge'|'close'|'', 까닭 원문]]
//   mixOf(t, {rev, was}) → 이번 분기 숫자에 섞인 새 회사 {L: [줄…], n: 이름, one: 1이면 하나, s: 석 달 매출 몫(7월 1일 뒤에 합쳐진 곳만) 또는 null, rev, inv, cost: '해요' 문장, revSay, invSay, costSay: '습니다' 문장} 또는 null
//     섞인 매출이 없는 곳(매출이 0이거나 9월 25일 뒤에 합친 곳)과 이번 분기 매출의 1%도 안 되는 곳은 뺀다. 지난해 10~12월에 합친 곳(co[t].was)은 1년 전 3분기에 없었으므로 함께 넣는다 (was: 1)
//   lastYear(t) → 지난해 10~12월에 합친 회사 가운데 매출의 5%가 넘는 곳
//   kindOf(접수번호) → 그 공시가 'buy' | 'more' | 'new' | ''
// 시험: node tools/test_newco.mjs
import {whoOf} from './evwho.js';
import N from './newco.json' with {type: 'json'};
export const ASOF = N.asof; const QS = '20260701', QE = '20260930', day = d => (d.slice(6) === '00' ? `${d.slice(0, 4)}년 ${+d.slice(4, 6)}월` : d.slice(0, 4) === ASOF.slice(0, 4) ? `${+d.slice(4, 6)}월 ${+d.slice(6)}일` : `${d.slice(0, 4)}년 ${+d.slice(4, 6)}월 ${+d.slice(6)}일`);
const bat = s => { if (/%$/.test(String(s).trim())) return 0; const c = String(s).replace(/\([^)]*\)$|[^가-힣A-Za-z0-9]+$/g, '').trim(), z = c.at(-1) || '', k = z.charCodeAt(0); if (k >= 0xac00 && k <= 0xd7a3) return (k - 0xac00) % 28; const w = /[A-Za-z]+$/.exec(c)?.[0] || ''; return w ? (/[aeiou]/i.test(w) && w.length > 3 ? (/l$/i.test(w) ? 8 : /[ckptmngb]$/i.test(w) ? 1 : 0) : /[lr]$/i.test(w) ? 8 : /[mn]$/i.test(w) ? 1 : 0) : /[178]/.test(z) ? 8 : /[036]/.test(z) ? 1 : 0; }, iga = s => s + (bat(s) ? '이' : '가'), eul = s => s + (bat(s) ? '을' : '를'), eun = s => s + (bat(s) ? '은' : '는'), wa = s => s + (bat(s) ? '과' : '와');
const won = v => { if (Math.abs(v) < .05) return '0원'; const a = Math.round(Math.abs(v)); return (a >= 1e4 ? `${Math.floor(a / 1e4)}조${a % 1e4 ? ` ${(a % 1e4).toLocaleString('ko-KR')}억` : ''}` : Math.abs(v) >= 10 ? `${a.toLocaleString('ko-KR')}억` : `${Math.abs(v).toFixed(1)}억`) + ' 원'; }, pc = p => `${+p.toFixed(p >= 10 ? 1 : 2)}%`;
const yo = t => t.replace(/어렵습니다/g, '어려워요').replace(/([^\s]+)입니다/g, (_, w) => w + (/%$/.test(w) || !bat(w) ? '예요' : '이에요')).replace(/않습니다/g, '않아요').replace(/못합니다/g, '못해요').replace(/됩니다/g, '돼요').replace(/줄었습니다/g, '줄었어요').replace(/있습니다/g, '있어요').replace(/습니다/g, '어요').replace(/했어요어요/g, '했어요');
const state = z => (z.c ? 'in' : !z.e ? 'plan' : z.e > ASOF ? 'plan' : z.e > QE ? 'late' : 'said'), end = z => z.e && z.e < '20290000' ? z.e : '';
const name = z => { const n = z.n.replace(/,? ?(?:Co\.?,? ?)?(?:Ltd|Inc|LLC|Corp)\.?$/i, '').replace(/(.{3,}?)\s*\([^()]*\)$/, '$1').replace(/^([A-Z]{3,})\(.*$/, '$1').trim(); return n.length > 34 ? n.slice(0, 32) + '…' : n; };
const work = z => { const w = String(z.w || '').replace(/\s*등\.?$/, '').replace(/\s*및\s*/g, '·').trim(); return w && w.length <= 26 && !/투자|기타|^-/.test(w) ? w : ''; };
const tail = z => (z.f || (z.e <= QE ? z.e : '') || '') >= '20260925', zero = z => z.rv === 0 || !(z.rv > 0) && z.tv === 0 || tail(z);
function tell(z) {
  const st = state(z), n = name(z), who = z.sub ? `자회사 ${iga(z.sub.replace(/^자회사$/, '').replace(/,? ?(?:In?c?|Lt?d?|Co?)?\.?…$/, '')).trim()} ` : '', w = work(z), part = z.p && z.p < 99.95 ? `${n}${w ? `(${w})` : ''} 지분 ${pc(z.p)}` : `${n}${w ? `(${w})` : ''}`, whole = !(z.p && z.p < 99.95) ? (z.p ? '통째로 ' : '') : '', A = [];
  const wo = z.sub ? whoOf(z.no) : null, r9 = wo ? wo.p : z.r, R = r9 ? ` ${z.sub ? '이 회사 연결 ' : ''}자기자본의 ${pc(r9)}입니다.` : '';
  if (z.own) A.push(`${eul(n)} 올해부터 지배하게 돼 연결에 넣었습니다.`);
  else if ((z.b > 0 || z.bn) && z.p) A.push(`${who}${z.bn ? '전부터 지분 일부를' : `이미 ${pc(z.b)}를`} 가진 ${n}${w ? `(${w})` : ''}의 지분을 ${pc(z.p)}까지 ${st === 'plan' ? '늘리기로 했습니다' : '늘렸습니다'}.${z.a && !z.an ? ` ${st === 'plan' ? '드는' : '든'} 돈은 ${won(z.a)}입니다.` : ''}${R}`);
  else A.push(`${who}${z.a && !z.an ? `${eul(part)} ${won(z.a)}에 ${whole}` : `${eul(part)} ${whole}`}${st === 'plan' ? '사기로 했습니다' : '샀습니다'}.${R}`);
  if (z.a && z.an) A.push(`보고서에 적은 값(이전대가)은 ${won(z.a)}입니다.`);
  if (st === 'in') { if (z.f) A.push(z.own ? '' : `${day(z.f)}부터 이 회사의 숫자에 합쳐졌습니다.`); else A.push(`${!z.own && z.e >= '20260101' && z.e <= QE ? `거래가 끝난 날은 ${day(z.e)}입니다. ` : ''}올해 이 회사의 숫자에 합쳐졌습니다.`);
    if (z.rv > 0) A.push(`합쳐진 뒤 9월 말까지 보탠 매출은 ${won(z.rv)}입니다.`); else if (tail(z)) A.push('9월 말에 합쳐져 보탠 매출이 거의 없습니다.'); else if (zero(z)) A.push('9월 말까지 보탠 매출은 없습니다.'); if (z.gone) A.push('9월 말에는 연결에서 빠져 있습니다.'); }
  else if (st === 'late') A.push(`${day(z.e)}에 끝나는 것으로 적었습니다. 3분기 숫자에는 아직 들어 있지 않습니다.`);
  else if (st === 'plan') A.push(end(z) ? `끝나는 날은 ${day(z.e)}로 적었습니다.` : '끝나는 날은 아직 정해지지 않았습니다.');
  else A.push(`${end(z) ? `거래가 끝나는 날은 ${day(z.e)}로 적었습니다. ` : ''}분기보고서에서 숫자를 합쳤다는 글은 찾지 못했습니다.`);
  return A.filter(Boolean).join(' ');
}
const memo = {}, sz = z => Math.max(z.a || 0, z.as || 0, (z.rv || 0) * 4);
export function buys(t) { return memo[t] ||= (N.co[t]?.in || []).filter(z => z.k === 'buy').map(z => { const say = tell(z); return {...z, st: state(z), name: name(z), say, s: yo(say)}; }).sort((a, b) => (b.m || 0) - (a.m || 0) || sz(b) - sz(a)); }
export const bigBuys = t => buys(t).filter((z, i, L) => z.m && L.findIndex(y => y.m && y.name === z.name) === i);
export const lastYear = t => (N.co[t]?.was || []).map(z => { const n = name(z), say = `${day(z.f)}에 ${z.a > 0 ? `${eul(z.p > 0 && z.p < 99.95 ? `${n} 지분 ${pc(z.p)}` : n)} ${won(z.a)}에 사서 ` : `${eul(n)} `}새로 합쳤습니다. 1년 전 3분기 숫자에는 없던 회사입니다.`; return {...z, k: 'buy', c: 1, m: 1, was: 1, st: 'in', name: n, say, s: yo(say), z: z.tz || z.z}; });
export const moves = t => (N.co[t]?.in || []).filter(z => z.k !== 'buy').map(z => ({...z, name: name(z)}));
export const outs = t => N.co[t]?.out || [];
let KN; export const kindOf = no => (KN ||= Object.fromEntries(Object.values(N.co).flatMap(o => (o.in || []).filter(z => z.no).map(z => [z.no, z.k]))))[no] || '';
let Y1; /* 그 공시의 회사가 올해 처음 그룹의 연결에 들었나 (코나아이의 KONA America Holdings) */ export const newKin = no => (Y1 ||= new Set(Object.values(N.co).flatMap(o => (o.in || []).filter(z => z.y1 && z.no).map(z => z.no)))).has(no);
export function mixOf(t, {rev, was} = {}) {
  const small = z => rev > 0 && (z.rv > 0 ? z.rv : z.tv > 0 ? z.tv : 1e9) < rev * .01, W0 = lastYear(t), L0 = bigBuys(t).filter(z => z.st === 'in' && !zero(z) && !small(z)), L = [...L0, ...W0]; if (!L.length) return null;
  const S = L0.filter(z => z.rv > 0 && z.f >= '20260630'), s = S.length ? S.reduce((a, z) => a + z.rv, 0) : null, E = L0.filter(z => z.rv > 0 && !(z.f >= '20260630')), T = L0.filter(z => !(z.rv > 0) && z.tv > 0).sort((p, q) => q.tv - p.tv), nm = A => (A.length === 1 ? A[0].name : `${A[0].name} 등 ${A.length}곳`), n = nm(L), sn = S.length ? nm(S) : '', o = {L, n, one: L.length === 1 ? 1 : 0, s, head: L0.length ? `올해 새로 합친 ${nm(L0)}` : `지난해 말에 합친 ${nm(W0)}`}, jan = z => z.f && z.f <= '20260115';
  const old = () => { const z = W0[0]; return z ? `${z.f.slice(0, 4)}년 ${+z.f.slice(4, 6)}월에 합친 ${z.name}의 매출이 들어 있어 1년 전과 그대로 견주기 어렵습니다. ${z.tv > 0 ? `이 회사의 올해 1월부터 9월까지 매출은 ${won(z.tv)}이고, 1년 전 3분기 숫자에는 없었습니다.` : '1년 전 3분기 숫자에는 없던 회사입니다. 얼마를 보탰는지는 보고서에서 찾지 못했습니다.'}` : ''; };
  if (s != null && rev > 0 && s <= rev * 1.02) { const d = was > 0 ? rev - was : null, from = S.length === 1 && S[0].f ? `${day(S[0].f)}부터 합친 ` : '새로 합친 ';
    o.rev = d == null || Math.abs(d) < 1 ? `이번 분기 매출 ${won(rev)} 가운데 ${won(s)}은 ${from}${sn}의 몫입니다.` : d > 0 && s <= d ? `늘어난 매출 ${won(d)} 가운데 ${won(s)}은 ${from}${sn}의 몫입니다.` : `이번 분기 매출에는 ${from}${sn}의 매출 ${won(s)}이 들어 있습니다. 그것을 빼면 매출은 1년 전보다 ${d - s < 0 ? '줄었습니다' : '늘었습니다'}(${won(was)}에서 ${won(rev - s)}).`; }
  else if (E.length) { const z = E[0]; o.rev = `${z.f ? `${day(z.f)}부터 ` : '올해 '}합친 ${iga(z.name)} 9월 말까지 보탠 매출이 ${won(z.rv)}입니다. 7월부터 9월까지의 몫은 보고서에 따로 적혀 있지 않습니다.`; }
  else if (T.length) { const z = T[0]; o.rev = jan(z) ? `올해 1월에 합친 ${z.name}의 9월 말까지 매출은 ${won(z.tv)}입니다. 1년 전에는 없던 매출이라 그대로 견주기 어렵습니다.` : `올해 새로 합친 ${z.name}의 매출이 섞여 있어 1년 전과 그대로 견주기 어렵습니다. 보고서의 종속기업 표에 적힌 이 회사의 올해 매출은 ${won(z.tv)}입니다. 합치기 전 몫까지 든 값일 수 있습니다.`; }
  else if (L0.length) o.rev = `올해 새로 합친 ${nm(L0)}의 매출이 섞여 있어 1년 전과 그대로 견주기 어렵습니다. 얼마를 보탰는지는 보고서에서 찾지 못했습니다.`;
  if (W0.length) o.rev = o.rev ? `${o.rev} ${old()}` : old();
  const I = L.filter(z => z.iv > 0), v = I.reduce((a, z) => a + z.iv, 0), inm = I.length === 1 ? I[0].name : I.length ? `${I[0].name} 등 ${I.length}곳` : '';
  o.inv = I.length ? `새로 합친 ${inm}의 재고도 들어 있습니다. 합칠 때 그 재고는 ${won(v)}이었습니다.` : `새로 합친 ${n}의 재고가 섞였을 수 있습니다. 얼마인지는 보고서에서 찾지 못했습니다.`; o.iv = I.length ? v : null; o.cost = `새로 합친 ${n}의 매출과 원가가 섞인 숫자입니다.`;
  for (const k of ['rev', 'inv', 'cost']) { o[k + 'Say'] = o[k]; o[k] = yo(o[k]); } return o;
}
/* 공시에 처음 적은 금액과, 다 산 뒤 3분기보고서에 적은 값(이전대가)이 5% 넘게 다른 것 (DN오토모티브 Heller 2,533억 → 3,350억). 공시 줄 → 억 원 또는 null */
const LT = {}; export const laterOf = i => { if (!i?.amt || i.ty !== 'ma') return null; if (!LT.m) { LT.m = new Map(); for (const c of Object.values(N.co)) for (const z of c.in || []) if (z.no && z.k === 'buy' && z.c === 1 && !z.b) LT.m.set(z.no, z); } const z = LT.m.get(i.no) || (i.fix || []).map(f => LT.m.get(f[1])).find(Boolean), v = z && (z.pr || z.a), a = i.amt / 1e8; return v > 0 && Math.abs(v / a - 1) > .05 && v / a < 5 && v / a > .2 ? v : null; };
