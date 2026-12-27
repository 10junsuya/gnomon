// 개요에 실을 줄을 고른다. 여기 없는 줄은 화면에 나오지 않는다. 틀마다 원문과 맞춰 본 표는 /tmp/ai30/틀-화면.md 에 있다 (문장 틀 검사)
// 통과한 틀만 켠다. 새 틀을 넣으려면 30곳을 원문과 맞춰 본 다음 여기에 적는다. 시험: node tools/test_gate.mjs
const OFFG = /^(?:계절과 업종|재고와 외상)$/;   // 셈은 맞지만 투자자가 물은 것에 답하지 않는 묶음
const id = x => String(x.id).replace(/^y:/, '');
const OFF = [
  x => /^noonce$/.test(id(x)),
  x => /방향을 바꾼 것은/.test(x.s),
  x => /까닭은 (?:보고서에서 )?찾지 못했어요/.test(x.s) && !/원/.test(x.s),
  x => /영업비용률/.test(x.s),   // 원가를 나눠 적지 않은 회사의 '영업비용률이 내려서'는 같은 말을 되풀이하는 것이라 까닭이 아니다 (SK텔레콤)
];
/* 비용이 둘 다 마이너스로 적힌 줄은 부호를 떼고(LG헬로비전), 수익이나 비용이 한 쪽만 마이너스면 무슨 뜻인지 붙인다(신풍 금융수익 −24억: 앞 분기까지 적은 것을 3분기에 줄여 적음) */
const sign = s => { if (/빼기는/.test(s)) return s; const m = /^([^.]*?(?:수익|이익|비용|손실|원가)(?: 가운데 [^.]*?)?)(?:은|는) (−?)([\d,.조억 ]+ 원)에서 (−?)([\d,.조억 ]+ 원)(?:으로|로) 바뀌어/.exec(s); if (!m || /손익/.test(m[1]) || !m[2] && !m[4]) return s; if (/비용|손실|원가/.test(m[1]) && m[2] && m[4]) return s.replace('−', '').replace('−', ''); return `${s} 마이너스는 그 석 달에 앞서 적은 금액을 줄여 적었다는 뜻이에요.`; };
export function lean(G, out9) {
  let told = 0; const out = []; for (const g0 of G) { const g = {...g0, a: g0.a.map(x => (/바뀌어/.test(x.s) && /−/.test(x.s) ? {...x, s: sign(x.s)} : x)).map(x => { if (!/ 마이너스는 그 석 달에/.test(x.s)) return x; return told++ ? {...x, s: x.s.replace(/ 마이너스는 그 석 달에.*$/, '')} : x; })};
    if (OFFG.test(g.h)) continue; let a = g.a.filter(x => !OFF.some(f => f(x))).map(x => (/까닭은 찾지 못했어요/.test(x.s) ? {...x, s: x.s.replace(/\.? *회사가 적은 까닭은 찾지 못했어요\.?/, '')} : x));
    if (g.h === '그 밖에 크게 움직인 것') a = a.filter(x => id(x) === 'owe');
    if (/큰 공시$/.test(g.h)) a = a.slice(0, 3); if (a.length) out.push({...g, h: g.h === '그 밖에 크게 움직인 것' || g.h === '어긋난 곳' ? '돈의 형편' : g.h, a});
  }
  if (out9 && !out.some(g => g.a.some(x => /영업으로 (?:들어온 )?현금/.test(x.s)))) { const g = out.find(g => g.h === '돈의 형편'); if (g) g.a = [...g.a, out9]; else out.push({h: '돈의 형편', a: [out9]}); }
  return out;
}
