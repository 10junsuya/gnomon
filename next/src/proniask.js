// 순이익을 가장 크게 바꾼 것을 맨 먼저 묻는 질문. 이름과 금액은 개요, 대본과 같은 것(nicname.js)만 쓴다. 뻔한 것(번 돈에 맞게 낸 세금)과 묶음까지만 아는 것은 묻지 않는다
// 시험: tools/test_ir.mjs (문장마다 상황 장부의 묶음으로 다시 셈한다)
import {niName, niFrom, thOf} from './nicname.js';
import {HEDGE} from './proopw.js';
const bat = s => { const c = String(s).replace(/\([^)]*\)$|[^가-힣A-Za-z0-9]+$/g, '').trim().at(-1)?.charCodeAt(0); return c >= 0xac00 && c <= 0xd7a3 ? (c - 0xac00) % 28 : 0; }, iga = s => s + (bat(s) ? '이' : '가');
/* 매출원가율: 1,000억이 넘는 매출과 원가는 억 원에서 끊겨 있어 둘을 나누면 0.1 어긋난다. 더 잘게 적힌 매출총이익으로 셈한다 (재무 탭의 매출총이익률과 더하면 100) */
export const costOf = q => (q.gp != null && q.rev >= 1000 && q.gp < 1000 && Math.abs(q.rev - q.cogs - q.gp) <= Math.max(2, q.rev * .001) ? 100 - q.gp / q.rev * 100 : q.cogs / q.rev * 100);
/* 세금이 번 돈의 10~35%쯤이면(손실이면 그만큼 돌려받는 것이면) 여느 때의 세금이다 */
export const plainTax = (ni, tax) => { const pre = ni - tax, r = Math.abs(tax / pre); return pre * tax < 0 && r >= .1 && r <= .35; };
const ASK = {tax: a => (a > 0 ? '이번에 세금을 돌려받는 것으로 잡은 까닭은 무엇이고, 다음 분기에도 있습니까?' : '번 돈에 견줘 세금이 이만한 까닭은 무엇이고, 다음 분기에도 이만큼 냅니까?'), stop: () => '그 사업은 어디까지 정리됐고, 앞으로 더 들어갈 돈이 있습니까?'};
const NEXT = {fx: '환율이 10% 움직이면 순이익은 얼마나 달라집니까?', tax: '평소에는 이익의 몇 %를 세금으로 냅니까?', eq: '그 회사들에서 올해 배당으로 받은 현금은 얼마입니까?', stop: '그만둔 뒤에 남는 사업만 보면 순이익은 얼마입니까?', item: '이것을 빼면 이번 순이익은 얼마입니까?'};
const big = (d, q, y) => Math.abs(d) >= 5 && (q.rev > 0 && Math.abs(d) >= q.rev * .03 || Math.abs(d) >= Math.abs(y.ni) * .2);
/* 순이익을 가장 크게 바꾼 것이 영업이익이고, 그 크기가 물을 만한가 */
export const opTop = (N, q, y) => { const X = niName(N, q, y); return X?.k === 'op' && big(X.d, q, y); };
/* {id, q 물음, lead 굵은 줄 앞에 둘 이름과 금액, ev, big, w} 또는 null. W 는 금액 쓰는 법, item 은 항목을 두고 묻는 말(proask itemAsk) */
/* 환율, 파생상품, 환율을 묶어 둔 계약은 서로 메우려고 든 것이라 하나만 떼어 말하면 거꾸로 읽힌다. 셋을 더해 절반 넘게 지워지면 묻지 않는다 */
export function hedged(N, X) { if (!X || !(X.k === 'fx' || HEDGE.test(X.raw))) return false; const fx = N.fx ? Object.values(N.fx).reduce((s, z) => s + z[0] - z[1], 0) : 0, d = (N.i || []).filter(z => HEDGE.test(z[0])).reduce((s, z) => s + z[1] - z[2], 0) + fx; return d * X.d <= 0 || Math.abs(d) < Math.abs(X.d) * .5; }
/* 가장 큰 까닭이라고 말해도 되나: 다른 것이 메워서 순이익은 그 3분의 1도 안 움직였으면 하나만 떼어 말하지 않는다 */
export const fair = (N, X) => (X && !hedged(N, X) && Math.abs(X.d) <= Math.abs(X.T) * 3 ? X : null);
export function niQ({N, q, y, W, item}) {
  const X0 = niName(N, q, y), X = fair(N, X0), opw = `영업${q.op < 0 ? '손실' : '이익'}은 ${W(Math.abs(q.op))}입니다.`, sd = v => (Math.abs(v) < .05 ? '0원' : `${W(Math.abs(v))} ${v > 0 ? '이익' : '손실'}`);
  if (X && !['op', 'grp'].includes(X.k) && (big(X.d, q, y) || Math.abs(X.d) >= Math.max(2, q.rev > 0 ? q.rev * .01 : Math.abs(y.ni) * .1)) && !(X.k === 'tax' && plainTax(q.ni, X.a))) {
    const gone = Math.abs(X.a) < Math.abs(X.b) * .2, a = gone && X.k !== 'tax' ? (X.b > 0 ? '이런 이익이 다시 날 일이 있습니까, 지금 모습이 보통 때입니까?' : '같은 손실이 다시 날 수 있습니까?') : ASK[X.k]?.(X.a) || item(X.k === 'eq' ? '지분법' : X.raw, X.a);
    const nm = X.k === 'eq' ? '투자한 회사들의 실적을 반영한 몫' : X.k === 'stop' ? '그만둔 사업의 손익' : X.k === 'tax' ? '세금' : X.k === 'fx' ? '환율' : X.n.replace(/손익$/, (gone ? X.b : X.a) > 0 ? '이익' : '손실');
    const lead = X.k === 'tax' ? '' : gone ? `1년 전의 ${X.k === 'fx' || X.k === 'eq' || X.k === 'stop' ? `${nm} ` : ''}${/(이익|손실)$/.test(nm) ? `${nm} ${W(Math.abs(X.b))}` : sd(X.b)}` : /(이익|손실|비용|이자)$/.test(nm) ? `${nm} ${W(Math.abs(X.a))}` : `${nm} ${sd(X.a)}`;
    return {id: 'nitop', q: `${niFrom(q, y, 1)} ${opw} ${X.da} ${a}`, lead, ev: [['순이익', W(q.ni), W(y.ni), 'ni'], ['영업이익', W(q.op), W(y.op), 'op'], [X.k === 'tax' ? '세금 (이익에 준 몫)' : `${nm} (이익에 준 몫)`, W(X.a), W(X.b)]], n: [NEXT[X.k]], raw: X.raw, k: X.k, d: X.d, small: !big(X.d, q, y)};
  }
  /* 가장 큰 까닭은 아니어도 매출의 8%를 넘는 한 줄 */
  if (!(q.rev > 0) || !N?.i?.length) return null; const fam = N.i.filter(z => HEDGE.test(z[0])).reduce((s, z) => s + z[1], 0) + (N.fx ? Object.values(N.fx).reduce((s, z) => s + z[0], 0) : 0); const Z = thOf(N).map(z => [z.t === 'fx' ? '환율 이익과 손실' : z.raw, z.a, z.b, z.n]).filter(z => Math.abs(z[1]) >= Math.max(10, q.rev * .08) && Math.abs(z[1] - z[2]) >= Math.abs(z[1]) * .5 && !/^(?:[IVX]+\. ?)?(?:기타(?!의 ?대손)|그 ?밖|차감|순금융|금융(?:수익|비용|원가|손익)$)|이자/.test(z[0]) && (!HEDGE.test(z[0]) || /환율 이익과 손실$/.test(z[0]) && fam * z[1] > 0 && Math.abs(fam) >= Math.abs(z[1]) * .5) && !(z[1] > 0 ? /손실$|비용$/ : /이익$|수익$/).test(z[0]) && /이익|손실|손익|수익|비용|차익|차손|환입|전입|상각|배상|기부|과징|벌금|평가|처분/.test(z[0]) && !/계$/.test(z[0])).sort((a, b) => Math.abs(b[1]) - Math.abs(a[1]))[0]; if (!Z) return null;
  const fx = /환율/.test(Z[0]), n = fx ? `환율로 난 ${Z[1] > 0 ? '이익' : '손실'}` : Z[3]; if (X?.raw === Z[0]) return null;
  return {id: 'nibig', q: `이번 석 달 손익에는 ${iga(`${n} ${W(Math.abs(Z[1]))}`)} 들어 있습니다. 매출의 ${(Math.abs(Z[1]) / q.rev * 100).toFixed(1)}%입니다. ${item(Z[0], Z[1])}`, lead: `${n} ${W(Math.abs(Z[1]))}`, ev: [[n, W(Math.abs(Z[1])), Z[2] ? (Z[2] * Z[1] < 0 ? `${Z[2] > 0 ? '이익' : '손실'} ${W(Math.abs(Z[2]))}` : W(Math.abs(Z[2]))) : ''], ['순이익', W(q.ni), W(y.ni), 'ni']], n: [NEXT.item], raw: Z[0], k: fx ? 'fx' : 'item'};
}
/* 까닭의 이름은 모르지만, 영업이익 아래에서 크게 바뀐 것은 셈으로 안다: 순이익이 바뀐 돈에서 영업이익이 바뀐 돈을 뺀 것. 이름을 아는 물음이 하나도 없을 때만 */
export function niGap({q, y, W, name = null}) {
  if ([q?.op, y?.op, q?.ni, y?.ni].some(v => v == null)) return null; const T = q.ni - y.ni, O = q.op - y.op, g = T - O; if (Math.abs(g) < Math.max(5, (q.rev > 0 ? q.rev : 0) * .01) || Math.abs(g) < Math.max(Math.abs(T), Math.abs(O)) * .5 || Math.abs(g) < Math.max(Math.abs(y.ni), Math.abs(q.ni)) * .25) return null;
  return {id: 'nigap', q: `${W(q.ni) === W(y.ni) ? `순${q.ni < 0 ? '손실' : '이익'}은 ${W(Math.abs(q.ni))}으로 1년 전과 거의 같은데, 영업이익은 ${W(Math.abs(O))} ${O > 0 ? '늘었습니다' : '줄었습니다'}.` : `${niFrom(q, y, 1)} 영업${q.op < 0 ? '손실' : '이익'}은 ${W(Math.abs(q.op))}입니다.`} 1년 전과 견주면 영업이익 아래에서 ${W(Math.abs(g))}이 ${g > 0 ? '더해졌습니다' : '더 빠졌습니다'}. ${name ? `${name.s} ${name.ask}` : g > 0 ? '무엇에서 난 이익이고, 다음 분기에도 들어옵니까?' : '무엇에 나간 돈이고, 이번 한 번입니까?'}`, lead: name?.lead || `영업이익 아래에서 ${g > 0 ? '더해진' : '더 빠진'} ${W(Math.abs(g))}`, ev: [['순이익', W(q.ni), W(y.ni), 'ni'], ['영업이익', W(q.op), W(y.op), 'op']], n: ['이 가운데 실제로 오간 현금은 얼마입니까?'], k: 'gap', d: g, m: Math.abs(T) >= Math.abs(y.ni) * .3 && Math.abs(g) >= (q.rev > 0 ? q.rev : 0) * .02};
}
