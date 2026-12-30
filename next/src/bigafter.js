// 7월 뒤에 난 큰일(자기자본이나 석 달 매출의 10% 넘는 증자, 사채, 부동산과 회사 취득, 매각, 합병, 보증, 자기 주식)과 올해 새 주식을 팔아 받은 돈. 표는 bigafter.json (tools/bigafter.py). 개요, 공시, 질문, 대본이 이것만 읽는다
//   bigAfter(t) → [{k, d 처음 낸 날, f 고친 날 또는 '', no, a 억 원, pe 자기자본의 %, pq 석 달 매출의 %, e, t, who, sub, g, done, s '해요' 문장, say '습니다' 문장}] 큰 차례. 끝나거나 거둬들인 일은 없다
//   capOf(t) → {n, a, pe, ipo, L, s, say} 또는 null: 올해 새 주식을 팔아 받은 돈 (비용을 빼기 전)
//   SOLID 는 부동산이나 회사를 사는 일, 새로 짓는 일
// 시험: node tools/test_bigafter.mjs
import {cashSwap} from './kinev.js';
import {wasOf, wasSay} from './live.js';
import {whoOf, takeOf} from './evwho.js';
import {hide} from './people.js';
import B from './bigafter.json' with {type: 'json'};
import NF from './newfac.json' with {type: 'json'};   // 새 시설을 짓는 공시. '사기로'라고 하지 않는다 (tools/newfac.py)
const FAC = new Set(NF);
export const ASOF = B.asof; const md = d => `${d.slice(0, 4) === ASOF.slice(0, 4) ? '' : `${d.slice(0, 4)}년 `}${+d.slice(4, 6)}월 ${+d.slice(6)}일`;
const bat = s => { if (/%$/.test(s)) return 0; const c = String(s).replace(/\([^)]*\)$|[^가-힣A-Za-z0-9]+$/g, '').trim(), z = c.at(-1) || '', k = z.charCodeAt(0); return k >= 0xac00 && k <= 0xd7a3 ? (k - 0xac00) % 28 : /[lmnrLMNR]/.test(z) ? 1 : /[013678]/.test(z) ? 1 : 0; }, eul = s => s + (bat(s) ? '을' : '를'), wa = s => s + (bat(s) ? '과' : '와'), iga = s => s + (bat(s) ? '이' : '가');
export const won = v => { const a = Math.round(v); return (a >= 1e4 ? `${Math.floor(a / 1e4)}조${a % 1e4 ? ` ${(a % 1e4).toLocaleString('ko-KR')}억` : ''}` : v >= 10 ? `${a.toLocaleString('ko-KR')}억` : `${v.toFixed(1)}억`) + ' 원'; }, pc = p => (p >= 1000 ? `${Math.round(p / 100)}배` : `${p >= 10 ? Math.round(p) : +p.toFixed(1)}%`);
const NAME = t => t.replace(/\(\*[^)]*\)/g, '').replace(/^신규시설투자$/, '새 시설').replace(/ ?\((?=[^)]*[A-Za-z])[^)가-힣]*\)?/g, '').replace(/\(?이하 ?['‘“"(].*$/, '').replace(/ 지분 취?(?:득)?…?$|, (?:제3자배정증자|주주배정증자|사모|공모).*$/, '').replace(/…$/, '').replace(/ ?\([^()]*$/, '').trim(), LAND = /토지|건물|부동산|빌딩|사옥|타워|센터|창고|부지|\d+-\d+|[가-힣]동 \d|공장(?! ?(?:증설|신설|신축))/;
const yo = s => s.replace(/했습니다/g, '했어요').replace(/있습니다/g, '있어요').replace(/지났습니다/g, '지났어요').replace(/됐습니다/g, '됐어요').replace(/었습니다/g, '었어요').replace(/였습니다/g, '였어요').replace(/냈습니다/g, '냈어요').replace(/받았습니다/g, '받았어요').replace(/팔았습니다/g, '팔았어요').replace(/왔습니다/g, '왔어요').replace(/났습니다/g, '났어요').replace(/팔았고/g, '팔았고').replace(/([췄겼])습니다/g, '$1어요').replace(/해서입니다/g, '해서예요').replace(/([^\s]+)입니다/g, (_, w) => w + (/[%배]$/.test(w) && !/배$/.test(w) || !bat(w) ? '예요' : '이에요'));
/* '회사 분할, 카카오에이아이 (가칭) (KakaoAI Corp.)' 에서 새 회사 이름 */
const newco = t => { const n = (t.split(/분할, /)[1] || '').replace(/\([^)]*(?:\([^)]*\)[^)]*)*\)?|㈜|주식회사|…/g, ' ').replace(/\s+/g, ' ').trim(); return n.length > 1 && n.length <= 24 && !/분할|합병|미정/.test(n) ? `회사를 나눠 새 회사 ${eul(n)} 만들기로` : '회사를 나누기로'; };
/* 고쳐서 금액이나 끝나는 날이 바뀐 것: 처음 금액으로 말하고, 바뀐 날과 지금 금액을 이어 말한다 (live.js wasOf) */
const KT = {lend: 'guar', con: 'con', inv: 'inv', ma: 'ma', sell: 'sell', paid: 'paid', cb: 'cb', coco: 'coco', guar: 'guar', loan: 'loan', burn: 'burn', buy: 'buy'};
function tell(x0) {
  const x = x0.done && x0.done < x0.d ? {...x0, done: ''} : x0;   // 정한 날보다 앞선 납입일은 다른 증자의 것이다 (한솔아이원스)
  const w = KT[x.k] ? wasOf(x.no) : null, S = w ? wasSay(x.no, KT[x.k], won).slice(0, x.done && w.a0 ? 1 : x.done ? 0 : 2) : [], n0 = w?.a0 && !w.k && x.a && Math.abs(x.a - w.a) <= Math.max(.1, w.a * .01); if (!S.length || w.a0 && !w.k && !n0) return tell0(x);
  const s = tell0({...x, f: '', ...(n0 ? {a: w.a0, pe: 0, pq: 0} : {})}), p = n0 && /했습니다\((.*?)\)\.|습니다\((.*?)\)\./.exec(tell0(x)), q = p && (p[1] || p[2]), m = /습니다(?:\([^)]*\))?\./.exec(s), k = m ? m.index + m[0].length : s.length; if (q) S[0] = S[0].replace(/\.$/, `(${q}).`); return `${s.slice(0, k)} ${S.join(' ')}${s.slice(k).replace(/ (?:끝나는 날은|돈이 들어오는 날은) [^.]*\./, z => (w.e0 ? '' : z))}`;
}
function tell0(x) {
  if (whoOf(x.no)?.unk) x = {...x, pe: 0, pq: 0}; const A = x.a ? won(x.a) : '', by = x.sub ? (x.sub === '자회사' ? '자회사가 ' : `자회사 ${iga(/…$/.test(x.sub) ? x.sub.replace(/\s*\S*…$/, '').replace(/[\s,]+$/, '') || x.sub.replace(/…$/, '') : x.sub)} `) : '', n = NAME(x.t), OW = x.sub ? '이 회사 연결 ' : '', P = x.pe >= 10 ? `${OW}자기자본의 ${pc(x.pe)}` : x.pq >= 10 ? `${x.sub ? '이 회사 3분기 연결' : '3분기'} 매출의 ${pc(x.pq)}` : '', p = P ? `(${P})` : '', D = md(x.d), gone = x.e && x.e <= ASOF;
  const how = /주주배정/.test(x.t) ? '주주에게 먼저 ' : /일반공모/.test(x.t) ? '널리 사람을 모아 ' : /제3자/.test(x.t) ? '정해 둔 상대에게 ' : '';
  const M = [P, x.e && `기일 ${md(x.e)}`, x.f && `${md(x.f)}에 고쳐 냄`].filter(Boolean);
  let s = ''; switch (x.k) {
    case 'paid': s = `${D}, ${by}새 주식을 ${how}팔아 ${eul(A)} 받기로 했습니다${p}.${x.done ? ` 돈은 ${md(x.done)}에 들어왔습니다.` : x.e && !gone ? ` 돈이 들어오는 날은 ${md(x.e)}입니다.` : ''}`; break;
    case 'cb': s = `${D}, ${by}${/^교환/.test(x.t) ? '교환사채' : /^신주인수권/.test(x.t) ? '신주인수권부사채' : '전환사채'} ${eul(A)} 내기로 했습니다${p}.`; break;
    case 'coco': s = `${D}, ${by}자본으로 쳐 주는 빚(조건부자본증권 따위) ${eul(A)} 내기로 했습니다${p}.`; break;
    case 'inv': s = /(?<!팰)리스|임차/.test(n) ? `${D}, ${by}${eul(n.replace(/ ?(?:(?<!팰)리스|임차)$/, '') || n)} 빌리기로 했습니다. 공시에 적은 금액은 ${A}${P ? `, ${P}` : ''}입니다.` : LAND.test(n) && !FAC.has(x.no) && !/증설|신설|신축|증축|시설/.test(n) ? `${D}, ${by}‘${n}’${bat(n) ? '을' : '를'} ${A}에 사기로 했습니다${p}.${x.e && !gone ? ` 끝나는 날은 ${md(x.e)}로 적었습니다.` : ''}` : `${D}, ${by}‘${n}’에 ${eul(A)} 들이기로 했습니다${p}.${FAC.has(x.no) && x.e && !gone ? ` 끝나는 날은 ${md(x.e)}로 적었습니다.` : ''}`; break;
    case 'ma': s = /양수$/.test(n) ? `${D}, ${by}‘${n.replace(/ ?양수$/, '')}’${bat(n.replace(/ ?양수$/, '')) ? '을' : '를'} ${A}에 넘겨받기로 했습니다${p}.` : `${D}, ${by}${/영업/.test(x.t) ? `${n}` : `${n} 지분`}을 ${A}에 사기로 했습니다${p}.`; break;
    case 'sell': s = `${D}, ${by}‘${n.replace(/ ?(?:지분 )?(?:처분|양도|매각)$/, '')}’${bat(n.replace(/ ?(?:지분 )?(?:처분|양도|매각)$/, '')) ? '을' : '를'} ${A}에 팔기로 했습니다${p}.`; break;
    case 'merge': s = gone && x.e > x.d && x.d < '20260701' ? `${md(x.e)}, ${/분할/.test(x.t) ? '회사를 나누기로' : cashSwap(x.no) ? '남은 주식을 현금을 주고 모두 가져오기로' : /교환|이전/.test(x.t) ? '주식을 맞바꾸기로' : `${x.who ? wa(x.who.replace(/\(\*[^)]*\)|…$/g, '')) : '다른 회사와'} 합치기로`} 한 날이 지났습니다. 처음 공시한 날은 ${md(x.d)}입니다.` : `${D}, ${/분할/.test(x.t) ? newco(x.t) : /교환|이전/.test(x.t) ? '주식을 맞바꾸기로' : `${x.who ? `${x.who.replace(/\(\*[^)]*\)|…$/g, '')}${bat(x.who.replace(/\(\*[^)]*\)/g, '')) ? '과' : '와'} ` : '다른 회사와 '}합치기로`} 했습니다${M.length ? `(${M.join(', ')})` : ''}.${/분할|교환|이전/.test(x.t) || x.who ? '' : ' 상대 이름은 공시 원문에 있습니다.'}`; break;
    case 'red': s = `${D}, 자본금을 줄이기로 했습니다(감자).`; break;
    case 'guar': s = `${D}, ${by}${/담보/.test(x.t) ? `${x.who ? `${x.who.replace(/…$/, '')}의 ` : '다른 회사의 '}빚에 ${A}어치 담보를 대 주기로 했습니다${p}` : x.g === 'pre' ? `분양받은 사람들의 중도금 대출 ${A}에 보증을 서기로 했습니다${p}` : takeOf(x.no) != null ? `${takeOf(x.no) === 2 ? '맡은 공사를 약속한 날까지 다 짓지 못하면 ' : ''}${x.who ? `${x.who.replace(/…$/, '')}의 ` : '다른 회사의 '}빚 ${eul(A)} 떠안기로 했습니다${p}${takeOf(x.no) === 1 ? '. 맡은 공사를 약속한 날까지 다 짓지 못해서입니다' : ''}` : `${x.who ? `${x.who.replace(/…$/, '')}의 ` : '다른 회사의 '}빚 ${eul(A)} 대신 갚겠다고 약속했습니다${p}`}.`; break;
    case 'lend': s = `${D}, ${by}${x.who ? `${x.who.replace(/…$/, '')}에 ` : ''}${eul(A)} 빌려주기로 했습니다${p}.`; break;
    case 'loan': s = `${D}, ${by}1년 안에 갚을 빚을 ${A} 늘리기로 했습니다${p}.`; break;
    case 'con': s = `${D}, ${by}‘${n}’${/계약$/.test(n) ? '을' : ' 계약을'} ${A}에 맺었습니다${p}.`; break;
    case 'end': s = `${D}, ${by}‘${n}’${/계약$/.test(n) ? '' : ' 계약'} ${iga(A)} 해지됐다고 공시했습니다${p}.`; break;
    case 'burn': s = `${D}, ${by}자기 주식 ${A}어치를 없애기로 했습니다${p}.`; break;
    case 'buy': s = `${D}, ${by}자기 주식 ${A}어치를 사기로 했습니다${p}.`; break;
    case 'law': s = `${D}, ${x.sub ? (x.sub === '자회사' ? '자회사의 ' : `자회사 ${x.sub.replace(/…$/, '')}의 `) : ''}‘${n.replace(/^(?:소송 제기|판결)[^,]*, ?/, '')}’ ${/^판결/.test(x.t) ? '판결이 났습니다' : '소송이 났습니다'}. 공시에 적힌 금액은 ${A}${P ? `, ${P}` : ''}입니다.`; break;
  }
  return s + (x.f && x.k !== 'merge' ? ` ${md(x.f)}에 고쳐 낸 공시입니다.` : '');
}
const memo = {}; export const SOLID = new Set(['inv', 'ma']);
export const bigAfter = t => memo[t] ||= (B.co[t]?.ev || []).filter(z => !whoOf(z[3])?.out).map(/* 연결에 안 드는 회사가 한 일은 이 회사 돈이 아니라 뺀다 (LX홀딩스의 LX인터내셔널 1,440억 담보) */ ([k, d, f, no, a, pe, pq, e, n = '', who = '', sub = '', g = '', done = '']) => { const x = {k, d, f, no, a, pe, pq, e, t: n, who, sub, g, done}, say = hide(no, tell(x)); return {...x, who: who && hide(no, who), say, s: yo(say)}; });
export function capOf(t) { const c = B.co[t]?.cap; if (!c) return null; const last = c.L.at(-1), say = c.ipo ? `올해 상장하면서 새 주식을 팔${c.n > 1 ? '았고, 올해 판 것을 모두 더해' : '아'} ${eul(won(c.a))} 받았습니다(자기자본의 ${pc(c.pe)}, 비용을 빼기 전).` : `올해 새 주식을 ${c.n > 1 ? `${c.n}번 ` : ''}팔아 ${eul(won(c.a))} 받았습니다(자기자본의 ${pc(c.pe)}, 비용을 빼기 전). ${c.n > 1 ? '마지막은' : '들어온 날은'} ${md(last[0])}입니다.`; return {...c, say, s: yo(say)}; }

/* 합병 공시(접수번호)의 상대 이름을 빠짐없이. 여럿일 때만 돌려준다 (진에어: 에어부산, 에어서울). 질문, 대본, 개요, 재무가 모두 이것을 쓴다 */
const MANY = {}; for (const t in B.co) for (const x of B.co[t].ev || []) if (x[0] === 'merge' && /,/.test(x[9] || '')) MANY[x[3]] = x[9];
export const mergeWho = no => MANY[no] || '';
