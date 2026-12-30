// 회사가 지금 놓인 처지. 자료는 tools/prostate.py 가 만든 prostate.json (공시 제목의 마지막 단계, 보고서의 감사인 의견 표).
// 쓰는 법: stateOf('036420') → 무거운 차례로 [{k, live, t, s, say, d, no, q}]. 없으면 [].
//   k 갈래: reorg 회생, dish 부도, miss 원리금 미지급, broke 파산 신청, list 상장폐지 심사, audit 감사인 의견, bank 채권단 관리, halt 거래정지(코스피는 보고서에 회사가 적은 말로), blind 코스피라 거래정지를 알 수 없음, mgmt 관리종목 사유, gc 계속기업 불확실성, warn 관리종목 우려
//   live 1 이면 지금도 그런 것, 0 이면 끝난 것(종결). t 짧은 이름, s 화면 문장(~해요), say 대본 문장(~습니다), d 날짜, no 접수번호, q 원문 줄이나 공시 제목
// 대본과 질문은 grave(t) 를 쓴다: 첫머리에서 꼭 말해야 하는 것(회생, 부도, 미지급, 파산, 상장폐지 심사, 의견거절과 한정, 거래정지)만, 끝난 회생도 최근 1년이면 들어 있다.
import {freeOf, by90} from './live.js';
import S from './prostate.json' with {type: 'json'};
import {liqOf, saidOf} from './mktday.js';
import {factOf} from './evmore.js';
export const STATE_ASOF = S.asof;
const day = d => `${d.slice(0, 4)}년 ${+d.slice(4, 6)}월 ${+d.slice(6)}일`;
const yo = t => t.replace(/입니다/g, '이에요').replace(/습니다/g, '어요');
const REORG = {
  '개시 신청': (d, a) => ['회생절차 신청', `${d} 법원에 회생절차를 시작해 달라는 신청이 들어갔습니다. 시작하기로 했다는 공시는 아직 없습니다.`],
  '개시 결정': d => ['회생절차 중', `${d} 법원이 회생절차를 시작하기로 했습니다.`], '계획 인가': d => ['회생절차 중', `${d} 법원이 회생계획을 인가했습니다. 절차가 끝났다는 공시는 아직 없습니다.`],
  '종결 신청': d => ['회생절차 중', `${d} 법원에 회생절차를 끝내 달라고 신청했습니다.`], '폐지 결정': d => ['회생절차 폐지', `${d} 법원이 회생절차를 폐지하기로 했습니다. 회생하지 못한 채 절차를 멈춘다는 뜻입니다.`],
  '종결': d => ['회생절차 종결', `회생절차는 ${d}에 종결로 끝났습니다.`]};
const LIST = {'상장폐지 우려 안내': '거래소가 상장폐지가 될 수 있다고 알렸습니다', '심사 사유가 생김': '상장폐지 심사를 받을 사유가 생겼습니다', '실질심사 대상으로 결정': '거래소가 상장적격성 실질심사 대상으로 정했습니다', '개선기간': '상장폐지 심사에서 개선기간을 받았습니다', '개선기간이 끝나 다시 심사': '상장폐지 심사의 개선기간이 끝나 다시 심사를 받고 있습니다', '상장폐지 통보에 이의신청': '상장폐지 사유가 생겨 이의신청을 했습니다', '상장폐지 결정': '거래소가 상장폐지를 결정했습니다', '상장폐지 결정에 가처분 신청': '거래소의 상장폐지 결정을 멈춰 달라고 법원에 가처분을 신청했습니다', '상장폐지 결정에 낸 가처분이 끝남': '상장폐지 결정을 멈춰 달라고 낸 가처분이 받아들여지지 않았거나 거둬들여졌습니다', '상장폐지 결정의 효력이 멈춤': '거래소가 상장폐지를 결정했지만 법원이 그 효력을 본안 판결 때까지 멈췄습니다', '상장폐지, 정리매매': '상장폐지가 정해졌습니다', '상장폐지가 정해졌지만 정리매매는 멈춤': '상장폐지가 정해졌지만 정리매매는 멈춰 있습니다'};
const why = q => { const m = q.replace(/\s+/g, ' ').match(/\(([^()]*(?:\([^()]*\))?[^()]*)\)\s*$/); return m ? m[1] : ''; };
const term = p => (/분기/.test(p) && !/반기/.test(p) ? '이번 분기 재무제표를 검토하고' : /반기/.test(p) ? '올해 반기 재무제표를 검토하고' : /전기/.test(p) ? '지난 사업연도 재무제표를 감사하고' : '올해 재무제표를 보고');
const ORDER = ['reorg', 'dish', 'miss', 'broke', 'list', 'audit', 'bank', 'halt', 'mgmt', 'gc', 'warn'];
function one(k, v) {
  const live = !(typeof v[3] === 'number' && v[3]), d = k === 'audit' || k === 'gc' ? '' : day(v[1]), o = (t, say, x = {}) => ({k, live, t, say, s: yo(say), d: v[1], no: v[2], q: v[6], ...x});
  if (k === 'reorg') return REORG[v[0]] ? o(...REORG[v[0]](d)) : o('회생절차 신청 끝남', `회생절차 신청은 ${d} 받아들여지지 않았거나 거둬들여 끝났습니다.`);
  if (k === 'dish') return o('부도', `${d} 부도가 났다고 공시했습니다.`);
  if (k === 'miss') return live ? o('원리금 미지급', `${d} 사채의 원금이나 이자를 갚지 못했다고 공시했습니다.`) : o('미지급 해소', `갚지 못했던 사채의 원리금은 ${d} 해결했다고 공시했습니다.`);
  if (k === 'broke') return !live ? o('파산 신청 끝남', `파산 신청은 ${d} 받아들여지지 않았거나 거둬들여 끝났습니다.`) : o(v[0] === '선고' ? '파산 선고' : '파산 신청', v[0] === '선고' ? `${d} 법원이 파산을 선고했습니다.` : `${d} 법원에 파산 신청이 들어왔다고 공시했습니다. 어떻게 됐는지는 아직 공시가 없습니다.`);
  if (k === 'bank') return live ? o('채권단 관리', `${d} 채권단이 관리하는 절차(워크아웃)에 들어갔다고 공시했습니다. 끝났다는 공시는 아직 없습니다.`) : o('채권단 관리 끝남', `채권단이 관리하는 절차는 ${d} 끝났습니다.`);
  if (k === 'list') return live ? o(/정해|결정|정리매매/.test(v[0]) && !/심사 대상/.test(v[0]) && /상장폐지/.test(v[0]) ? '상장폐지' : /우려/.test(v[0]) ? '상장폐지 우려' : '상장폐지 심사', `${LIST[v[0]]}(${day(v[1])}).`) : o('상장 유지', `상장폐지 심사는 ${d} 상장을 유지하는 것으로 끝났습니다.`);
  if (k === 'halt') return live ? o('거래정지', v[7] && !v[4] ? `주식 매매거래가 멈춰 있다고 회사가 ${d} 낸 보고서에 적었습니다.` : `주식 매매거래가 ${day(v[4])}부터 멈춰 있습니다.${v[7] ? ' 회사가 3분기보고서에 적은 말입니다.' : ''}`, v[7] ? {rep: 1} : {}) : o('거래정지 풀림', `멈췄던 주식 매매거래는 ${d} 풀렸습니다.`);
  if (k === 'mgmt') return live ? o(v[0] === '지정' ? '관리종목' : '관리종목 사유', v[0] === '지정' ? `${d} 관리종목으로 지정됐습니다.` : `${d} 관리종목으로 지정될 사유가 생겼다고 공시했습니다.`) : o('관리종목 사유 해소', `관리종목 지정 사유는 ${d} 없어졌습니다. 공시로 끝났습니다.`);
  if (k === 'warn') return o('관리종목 우려', `${d} 거래소가 관리종목이 될 수 있다고 알렸습니다${why(v[6]) ? ` (${why(v[6])})` : ''}.`.replace(/알렸습니다( \([^]*\))\.$/, (_, w) => `알렸습니다.${w}`));
  if (k === 'cons') { const N = s => +s.replace(/,/g, ''), m = N(v[4]) / N(v[5]), r = Math.abs(m - Math.round(m)) < .02 ? `${Math.round(m)}주를 1주로` : '여러 주를 한 주로'; return o(v[0] === '합침' ? '주식 병합' : '주식 병합 예정', v[0] === '합침' ? `주식 ${r} 합쳐 ${day(v[6])}부터 다시 거래되고 있습니다. 주식 수가 ${v[4]}주에서 ${v[5]}주로 줄었고, 주주가 가진 비율은 바뀌지 않았습니다.` : `주식 ${r} 합치기로 했다고 ${d} 공시했습니다. 새 주식이 상장되는 날은 ${day(v[6])}로 적었습니다.`); }
  const who = v[k === 'audit' ? 2 : 1], X = {live: 1, d: v[k === 'audit' ? 4 : 3], no: v[k === 'audit' ? 5 : 4], doc: v[k === 'audit' ? 6 : 5], line: v[k === 'audit' ? 7 : 6], q: v[k === 'audit' ? 8 : 7]}, a = `감사인${who && who.length < 16 && /회계법인/.test(who) ? `(${who})` : ''}`;
  if (k === 'audit') return o(`감사인 ${v[0]}`, v[0] === '의견거절' ? `${a}이 ${term(v[1])} 의견을 내지 않았습니다(의견거절).` : `${a}이 ${term(v[1])} '${v[0]}' 의견을 냈습니다.`, X);
  return o('계속기업 불확실성', `${a}이 ${term(v[0])} 회사가 계속 사업을 이어 갈 수 있을지 중요한 불확실성이 있다고 적었습니다.`, X);
}
export function stateOf(t) {
  const c = S.co[t]; if (!c) return [];
  const out = c.list && !c.list[3] && /정해|결정|정리매매/.test(c.list[0]) && !/심사 대상/.test(c.list[0]), O = out ? ['list', ...ORDER.filter(k => k !== 'list')] : ORDER;   // 상장폐지가 정해졌으면 회생보다 먼저
  let L = O.filter(k => c[k]).map(k => one(k, c[k])); { const z = liqOf(t), i = L.findIndex(x => x.k === 'list' && x.live); if (z && i >= 0) { const s = saidOf(z.no); L[i] = {...L[i], t: '상장폐지', s, say: s.replace(/예요\./g, '입니다.').replace(/시작해요\./, '시작합니다.'), d: z.on, no: z.no, liq: [z.d, z.z]}; } } const has = k => L.some(x => x.k === k && x.live);
  /* 주가가 1,000원에 못 미쳐 우려 안내를 받은 뒤 주식을 합쳐 다시 상장한 곳: 지금도 우려라고 말하지 않는다 (서한, 덱스터) */
  const joined = c.warn && /1,?000 ?원/.test(c.warn[6]) && c.cons?.[0] === '합침' && c.cons[6] > c.warn[1]; if (joined) L = L.filter(x => x.k !== 'warn');
  if (has('list')) L = L.filter(x => !(x.k === 'warn' || x.k === 'mgmt' && x.t !== '관리종목') && !(x.k === 'halt' && !x.live)); if (has('mgmt')) L = L.filter(x => x.k !== 'warn'); if (has('audit')) L = L.filter(x => x.k !== 'gc');
  /* 관리종목에서 풀렸다고 보고서에 적은 곳 (동일기연) */ { const f = freeOf(t); if (f) L = L.filter(x => x.k !== 'mgmt' || f.d && x.d > f.d); }
  if (c.blind) { const v = c.list; L.push({k: 'blind', live: true, t: '거래정지는 못 봄', say: '코스피는 거래정지를 아직 못 봅니다. 거래소가 까닭 있는 거래정지를 공시 목록에 따로 싣지 않고, 이 회사의 3분기보고서에서도 찾지 못했습니다.', s: '코스피는 거래정지를 아직 못 봐요. 지금 거래되는지는 거래소에서 확인하세요.', d: v[1], no: v[2], q: v[6]}); }
  /* 주식 병합은 다른 처지가 있거나 앞뒤 넉 달일 때만 */ const m = s => +s.slice(0, 4) * 365 + +s.slice(4, 6) * 30.4 + +s.slice(6), E9 = c.cons && (L.some(x => x.live) || Math.abs(m(c.cons[6]) - m(S.asof)) <= 122) ? [one('cons', c.cons)].map(x => { if (!joined) return x; const a = `${day(c.warn[1])} 거래소가 주가가 1,000원에 못 미쳐 관리종목이 될 수 있다고 `; return {...x, was: c.warn[1], say: `${a}알렸습니다. 그 뒤 회사가 ${x.say} 우려가 풀렸다고 알리는 공시는 찾지 못했습니다.`, s: `${a}알렸어요. 그 뒤 회사가 ${x.s} 우려가 풀렸다고 알리는 공시는 찾지 못했어요.`}; }) : [];
  /* 관리종목 우려: 며칠째인지까지 (거래소 안내의 규정 풀이 뒤에 있는 이 회사 이야기) */ L = L.map(x => (x.k === 'warn' && factOf(x.no) ? {...x, s: `${x.s.replace(/ ?\([^)]*\)\.?$/, '')} ${factOf(x.no)}.`} : x));
  { const z = by90(t), i = z ? L.findIndex(x => x.live && ['list', 'mgmt', 'warn'].includes(x.k)) : -1; if (i >= 0) { const x = L[i]; L[i] = {...x, say: `${x.say} ${z}`, s: `${x.s} ${yo(z).replace(/피합니다|피해요/, '피해요')}`}; } }
  return [...L.filter(x => x.live), ...E9, ...L.filter(x => !x.live)];
}
export const grave = t => stateOf(t).filter(x => ['reorg', 'dish', 'miss', 'broke', 'list', 'audit', 'halt', 'bank'].includes(x.k) && (x.live || x.k === 'reorg'));
