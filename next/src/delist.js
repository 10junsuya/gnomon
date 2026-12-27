// 상장폐지 결정을 멈춰 달라고 낸 가처분이 지금 어디까지 왔나(delist.json, tools/delist.py). 공시에 답이 있는 "이 결정을 다투고 있습니까?"를 묻지 않는다. 질문과 대본이 같이 쓴다. 시험: tools/test_big.mjs, test_say.mjs
import D from './delist.json' with {type: 'json'};
const day = d => `${d.slice(0, 4) === '2026' ? '' : `${d.slice(0, 4)}년 `}${+d.slice(4, 6)}월 ${+d.slice(6)}일`;
/* x 는 prostate 의 '상장폐지 심사' 줄. {k, s 덧붙일 문장, only 1이면 앞 문장 대신, q 물음, no} 또는 null */
export function delistOf(t, x) {
  const z = D[t]; if (!z || !x?.live || x.k !== 'list' || !/상장폐지/.test(x.t)) return null; const [k, d, no, run, rno] = z, filed = /가처분/.test(x.say), sale = run ? ` 정리매매는 ${day(run[0])}부터 ${day(run[1])}까지입니다.` : '';
  if (k === 'ask') return {k, no, s: filed ? '' : `이 결정을 멈춰 달라는 가처분을 ${day(d)} 법원에 냈습니다.`, q: `법원의 결정은 ${d < '20261015' ? '나왔습니까' : '언제 나온다고 봅니까'}? 받아들여지지 않으면 지금 주주는 주식을 어떻게 합니까?`};
  if (k === 'ok') return {k, no, only: 1, s: `거래소가 상장폐지를 결정했지만, 법원이 ${day(d)} 본안 판결 때까지 그 효력을 멈추기로 했습니다.`, q: '본안 재판은 언제 끝나고, 그때까지 상장 요건을 어떻게 채웁니까?'};
  if (k === 'no') return {k, no, only: 1, s: `상장폐지 결정을 멈춰 달라고 낸 가처분을 법원이 ${day(d)} 받아들이지 않았습니다.${sale}`, q: '다시 다툽니까? 상장이 없어지면 지금 주주는 주식을 어떻게 합니까?'};
  return {k, no: rno || no, only: 1, s: `상장폐지가 정해졌습니다. 회사는 이 결정을 멈춰 달라고 낸 가처분을 ${day(d)} 거둬들였습니다.${sale}`, q: `가처분을 거둬들인 까닭은 무엇이고, ${run ? '정리매매가 끝난 뒤' : '상장이 없어지면'} 주주는 주식을 어떻게 합니까?`};
}
