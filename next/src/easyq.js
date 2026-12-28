// 회사가 적은 어려운 문장을 화면에서만 쉬운 말 요지로 바꾼다. 요지는 tools/easyq.txt 에 사람이 쓰고 tools/easyq.py 가 숫자와 방향을 원문과 맞춘다. 원문은 줄을 누르면 옆 칸에 그대로 나온다
import E from './easyq.json' with {type: 'json'};
export const keyOf = q => { let h = 5381; for (const c of String(q).replace(/[^가-힣A-Za-z0-9]/g, '')) h = (Math.imul(h, 33) + c.codePointAt(0)) >>> 0; return h.toString(16); };
export function easy(s) {
  const z = String(s), a = z.indexOf('“'), b = z.lastIndexOf('”'); if (a < 0 || b < a) return s; const g = E[keyOf(z.slice(a + 1, b))]; if (!g) return s;
  const head = z.slice(0, a).replace('회사가 이렇게 적었어요', '회사는 이렇게 설명해요').replace('회사가 사업보고서에 적은 말: ', '회사가 사업보고서에서 이렇게 설명해요. ').replace(/보고서에는 $/, ''), tail = z.slice(b + 1).replace(/^라고 적었어요\./, ''); return head + g + tail;
}
