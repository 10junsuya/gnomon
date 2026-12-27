// 올해 새로 연결에 들어온 회사(newco.js, 개요와 같은 표)를 질문과 대본이 어떻게 쓸지. 문장은 newco.js 것을 그대로 쓰고, 여기서는 얼마나 섞였는지만 가른다. 시험: tools/test_ir.mjs, test_say.mjs, test_newin.mjs
import {bigBuys, lastYear, mixOf} from './newco';
const gap = (a, b) => (Date.UTC(+b.slice(0, 4), +b.slice(4, 6) - 1, +b.slice(6)) - Date.UTC(+a.slice(0, 4), +a.slice(4, 6) - 1, +a.slice(6))) / 864e5;
/* 이번 석 달 매출에 섞인 몫의 어림(%): 7월 뒤에 합쳤으면 보고서의 값, 그 앞이면 보탠 매출을 날수로 나눠서, 없으면 산 회사의 지난해 매출로. 숫자를 말하는 데는 쓰지 않고 무겁고 가벼운 것만 가른다 */
const share = (z, rev) => { if (!(rev > 0) || !(z.rv > 0) && z.tv === 0) return 0; if (z.was) return z.tv > 0 ? z.tv / 3 / rev : null; if (z.rv > 0) { if (z.f >= '20260701') return z.rv / rev; const n = gap(z.f || '20260101', '20260930'); return z.rv * Math.min(1, 92 / Math.max(n, 92)) / rev; } return z.y?.[1] > 0 ? z.y[1] / 4 * (z.f >= '20260701' ? Math.max(0, gap(z.f, '20260930')) / 92 : 1) / rev : z.tv > 0 ? z.tv * Math.min(1, 92 / Math.max(gap(z.f || '20260101', '20260930'), 92)) / rev : null; };
/* {in: 숫자에 들어 있는 것, out: 아직 안 들어온 것, mix: 문장, heavy: 1년 전과 견줄 수 없을 만큼 섞임} 또는 null */
export function newIn(t, LQ, q, y) {
  if (LQ !== '2026Q3') return null; const L = [...bigBuys(t), ...lastYear(t)].sort((a, b) => (b.was ? b.tv : 0) - (a.was ? a.tv : 0) > (q?.rev || 0) * .3 ? 1 : 0); if (!L.length) return null; const I = L.filter(z => z.st === 'in' || z.st === 'said'), mix = mixOf(t, {rev: q?.rev, was: y?.rev}), S = I.filter(z => !(z.f >= '20260930')).map(z => share(z, q?.rev)), k = S.reduce((s, v) => s + (v || 0), 0), g = q?.rev > 0 && y?.rev > 0 ? q.rev / y.rev - 1 : 0;
  return {in: I, out: L.filter(z => !I.includes(z)), mix, heavy: !!mix && (k >= .05 || S.some(v => v == null) && g >= .1 || mix.iv > 0 && q?.inv > 0 && mix.iv >= q.inv * .1)};
}
/* 산 일을 말하는 문장. 보탠 매출을 다음 문장이 다시 말하면 뺀다 */
export const buySay = (z, mix) => (mix && z.rv > 0 && mix.revSay?.includes('보탠 매출') || mix?.s && z.rv > 0 ? z.say.replace(/ 합쳐진 뒤 9월 말까지 보탠 매출은 .*?입니다\./, '') : z.say);
/* 바로 뒤에 매출의 몫을 이어 말할 때: 합친 날도 그 문장이 말하면 뺀다 */
export const buyLead = (z, mix) => (/부터 합친|올해 (?:새로 )?합친/.test(mix.revSay) && !(z.f && !mix.revSay.includes('부터 합친')) ? buySay(z, mix).replace(/ (?:\d+월 \d+일부터|올해) 이 회사의 숫자에 합쳐졌습니다\./, '') : buySay(z, mix));
/* 산 회사를 부르는 이름의 앞부분: 다른 질문이 이미 그 회사를 말하는지 볼 때 */
const ALSO = {'The Fortegra Group': '포테그라', '포튜나 탑코': '캐노피우스'};   // 보고서와 다른 이름으로 부르는 것
export const heads = z => [z.name, z.n, ALSO[z.name] || ''].map(n => String(n).replace(/\s*\(.*$/, '').trim()).filter(n => n.length > 1);
