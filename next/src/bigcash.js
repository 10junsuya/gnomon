// 재무제표에서 크게 움직인 줄 가운데 물을 만한 것: 투자한 회사에 넣은 돈, 빌려준 돈, 땅과 건물의 재평가, 세금 이익 (public/bm, window.PROBM. 만드는 것 tools/bigmove.py)
// 질문과 대본이 이것만 쓴다. 현금흐름표의 줄과 이어진 것(r[0] 이 cf)만 '썼다'고 말한다. 시험: tools/test_ir.mjs, test_say.mjs
//   outOf(t) → {S 습니다 문장들, q 물음, ev, no, a 금액들} 또는 null    revalOf(t), taxOf(t) → {s, q, v, p, no} 또는 null
const O = t => globalThis.PROBM?.[t] || null, MIN = 15, pc = p => `${p >= 10 ? Math.round(p) : +p.toFixed(1)}%`, flat = s => String(s).replace(/\s|\([^)]*\)/g, '');
const KIN = /관계기업|공동기업|지분법/, LEND = /대여금/, BANK = /은행|보험|증권|금융|저축|카드|캐피탈|투자조합|창업투자/;
export function outOf(t, ind, W) {
  const o = O(t); if (!o || !(o.eq > 0) || BANK.test(ind || '')) return null;
  const G = [[KIN, '투자한 회사(관계기업, 공동기업)의 지분을 사는 데', '썼습니다'], [LEND, '다른 곳에 빌려주는 데', '썼습니다']].map(([re, w], i) => { const m = o.m.filter(m => m.z === 'bs' && m.r?.[0] === 'cf' && m.r[2] < 0 && re.test(flat(m.k)) && re.test(flat(m.r[1])) && !/수취채권|감소\(증가\)|증가\(감소\)/.test(flat(m.r[1])) && m.b > m.a), v = Math.max(0, ...m.map(m => -m.r[2])); return m.length ? {i, w, v, p: v / o.eq * 100, m: m.find(m => -m.r[2] === v)} : null; }).filter(z => z && z.p >= MIN);
  if (!G.length) return null; const B = o.m.filter(m => m.z === 'bs' && m.r?.[0] === 'cf' && m.r[2] > 0 && /차입|사채/.test(flat(m.k)) && /차입|사채|발행/.test(flat(m.r[1]))).map(m => m.r).filter((r, i, L) => L.findIndex(z => z[1] === r[1]) === i), bv = B.length === 1 && B[0][2] >= G[0].v * .3 ? B[0][2] : 0;
  const S = [`올해 1월부터 9월까지 ${G.map(g => `${g.w} ${W(g.v)}`).join(', ')}을 썼습니다. 9월 말 자기자본의 ${G.map(g => pc(g.p)).join(', ')}입니다.`, ...(bv ? [`같은 기간에 빚으로 새로 마련한 돈은 ${W(bv)}입니다.`] : [])];
  return {S, a: G.map(g => g.v), q: G.length > 1 ? '이 돈은 언제부터 이익으로 돌아오고, 빌려준 돈은 언제까지 돌려받습니까?' : G[0].i ? '누구에게 빌려줬고, 언제까지 돌려받습니까?' : '이 투자에서 이익은 언제부터 들어오고, 돈을 더 넣을 계획이 있습니까?', ev: [...G.map(g => [g.m.r[1], W(g.v), '']), ...(bv ? [[B[0][1], W(bv), '']] : [])], no: o.no};
}
/* 질문 묶음. said: 다른 질문이 이미 말한 금액들(억) */
export function bmAsks(t, ind, W, said = []) {
  const near = v => said.some(z => Math.abs(z - v) <= Math.max(1, v * .02)), out = [], add = (id, w, tt, s, x, n) => out.push({id, k: id, sec: 'big', big: w, w, g: '큰 일', who: '재무 책임자', tp: [id], tt, q: `${s} ${x.q}`, ev: x.ev, docs: [['분기보고서', x.no]], src: [], n});
  const a = outOf(t, ind, W); if (a && !a.a.every(near)) add('m:out', 14.5, '투자하고 빌려준 돈', a.S.join(' '), a, ['이 회사는 지금 이익을 내고 있습니까?']);
  const b = taxOf(t, W); if (b) add('m:tax', 12, '이익이 된 법인세', b.s, b, ['다음 분기 세금은 얼마로 봅니까?']);
  const c = revalOf(t, W); if (c) add('m:land', 11, '땅과 건물의 재평가', c.s, c, ['빌린 돈의 담보나 조건이 달라집니까?']);
  return out;
}
export function revalOf(t, W) {
  const o = O(t), m = o?.m.find(m => m.z === 'oci' && o.eq > 0 && /재평가/.test(flat(m.k)) && !/재측정|확정급여|파생|금융/.test(flat(m.k)) && m.b > 0 && m.p >= 10); if (!m) return null;
  return {v: m.b, p: m.p, no: o.no, s: `올해 1월부터 9월까지 가진 땅이나 건물의 값을 다시 매겨 ${W(m.b)}이 자본에 더해졌습니다. 9월 말 자기자본의 ${pc(m.p)}이고, 들어온 현금은 없습니다.`, q: '값을 다시 매긴 까닭은 무엇이고, 앞으로도 해마다 다시 매깁니까?', ev: [[m.k, W(m.b), '']]};
}
export function taxOf(t, W) {
  const o = O(t), m = o?.m.find(m => m.z === 'tax' && o.eq > 0 && m.b > 5 && m.p >= 10); if (!m) return null;
  return {v: m.b, p: m.p, no: o.no, s: `올해 1월부터 9월까지 법인세는 비용이 아니라 이익 ${W(m.b)}입니다. 9월 말 자기자본의 ${pc(m.p)}입니다.`, q: '왜 이익이 됐고, 앞으로 내는 세금은 얼마나 줄어듭니까?', ev: [[m.k, W(m.b), '']]};
}
