// 회사 찾기의 '지금 상태'. 개요 맨 위와 같은 자료(prostate.js 의 stateOf)에서 뽑는다: 30분 멈춤, 우선주만, 이전 상장, 풀린 곳은 거기서 이미 걸러져 있다
// 돌려주는 꼴: {종목코드: {상태: [짧은 말, 날짜, 접수번호, 화면 문장]}}
export function stateMap(P, stateOf) {
  const o = {}, day = d => (d ? `${d.slice(2, 4)}.${d.slice(4, 6)}.${d.slice(6)}` : '');
  Object.keys(P.co).forEach(c => { const m = {}; stateOf(c).forEach(x => { const z = [`${x.t}${x.d ? `, ${day(x.d)}` : ''}`, x.d || '', x.no || '', x.s], on = (...k) => k.forEach(n => { m[n] ||= z; });
    if (x.k === 'halt') on(x.live ? 'halt' : 'open'); if (!x.live) return;
    if (x.k === 'list') { on('risk'); if (x.t === '상장폐지 심사') on('exam'); if (x.t === '상장폐지') on('delist'); }
    if (x.k === 'mgmt') on(x.t === '관리종목' ? 'mgmt' : 'warn'); if (x.k === 'warn') on('warn'); if (x.k === 'reorg' && /신청|중/.test(x.t)) on('reorg'); if (x.k === 'bank') on('bank'); if (x.k === 'miss') on('miss'); if (x.k === 'dish') on('dish'); if (x.k === 'gc') on('gc');
    if (x.k === 'audit') on('opin', /거절/.test(x.t) ? 'refuse' : 'limit'); }); if (Object.keys(m).length) o[c] = m; });
  /* 1년 안에 갚을 빌린 돈이 바로 쓸 돈보다 많은 곳. 값은 재무 화면과 같은 owe.js(P.dt): [바로 쓸 돈, 갚을 돈, …, 접수번호] */ const W = v => (v >= 1e4 ? `${(v / 1e4).toFixed(1)}조` : `${Math.round(v).toLocaleString('ko-KR')}억`); Object.entries(P.dt || {}).forEach(([c, z]) => { if (P.co[c] && z[1] > z[0]) (o[c] ||= {}).short = [`${W(z[1])} > ${W(z[0])}`, '', z[4] || '', `2026년 9월 말에 1년 안에 갚을 빌린 돈이 ${W(z[1])} 원, 바로 쓸 돈이 ${W(z[0])} 원이에요.`]; });
  return o;
}
