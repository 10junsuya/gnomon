// 잠깐 보기: 다른 회사로 넘어가지 않고 오른쪽 칸에서 그 회사 숫자를 본다. 지금 회사와 나란히 놓는다
import {agoOf, eqSay} from './prowas';
const ROW = [['rev', '매출'], ['revg', 'YoY', 'pct'], ['op', '영업이익'], ['opm', '영업이익률', 'pct'], ['ni', '순이익'], ['invd', '재고일수 (DIO)', 'day'], ['ard', '매출채권일수 (DSO)', 'day'], ['capex', 'CAPEX'], ['debt', '부채비율', 'pct']], U = {pct: '%', day: '일'};
const qn = q => `${q.slice(2, 4)}.${q.slice(5)}Q`;

/* 연결로 적는 회사와 개별로 적는 회사가 섞일 수 있다 */
const fsLine = (a, b) => { const V = Object.values(window.PROKR?.co || {}), k = n => (V.find(v => v[0] === n)?.[3] === '개별' ? '개별' : '연결'), x = k(a), y = k(b); return x === y ? `두 회사 모두 금융감독원에 낸 ${x} 숫자예요.` : `금융감독원에 낸 숫자예요. ${a}는 ${x}, ${b}는 ${y} 기준이라 견줄 때 주의하세요.`.replace(/([가-힣])는 /g, (m, c) => c + ((c.charCodeAt(0) - 44032) % 28 ? '은 ' : '는 ')); };
function Bars({d, Q, k, t, fmt}) {
  const v = Q.map(q => d[q]?.[k] ?? null), n = v.filter(x => x != null); if (!n.length) return null;
  const hi = Math.max(0, ...n), lo = Math.min(0, ...n), Y = x => 4 + (hi - x) / (hi - lo || 1) * 52, last = v.at(-1), ago = agoOf(d, Q.at(-1))?.[k] ?? null, W = 288, w = W / Q.length;
  return <figure className="pkb"><figcaption>{t}<b>{fmt(last)}<small>억 원</small></b>{last != null && ago > 0 && <span>YoY {last >= ago ? '+' : '−'}{Math.abs((last / ago - 1) * 100).toFixed(1)}%</span>}</figcaption>
    <svg viewBox={`0 0 ${W} 74`} role="img" aria-label={`${t}, ${qn(Q[0])}부터 ${qn(Q.at(-1))}까지`}>
      {v.map((x, i) => x != null && <rect key={i} x={i * w + 4} width={w - 8} y={Math.min(Y(x), Y(0))} height={Math.max(1, Math.abs(Y(x) - Y(0)))} className={(x < 0 ? 'neg' : '') + (i === Q.length - 1 ? ' on' : '')}><title>{`${qn(Q[i])} ${fmt(x)}억 원`}</title></rect>)}
      <line x1="0" x2={W} y1={Math.round(Y(0)) + 0.5} y2={Math.round(Y(0)) + 0.5} />
      <text x="4" y="72">{qn(Q[0])}</text><text x={W - 4} y="72" textAnchor="end">{qn(Q.at(-1))}</text></svg></figure>;
}

export default function ProPeek({me, it, Q, q, hide = [], fmt, close, over, go}) {
  const rows = ROW.filter(([k]) => !hide.includes(k) && (it.d[q]?.[k] != null || k === 'debt' && eqSay(it.d[q])));
  return <div className="tsrc pk"><button type="button" className="pkx" onClick={close}><svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M13 8H3M7 4L3 8l4 4" /></svg>보던 내용으로</button>
    <h2>{it.n}<small>{it.g}</small></h2>
    <Bars d={it.d} Q={Q.slice(-12)} k="rev" t="매출" fmt={fmt} /><Bars d={it.d} Q={Q.slice(-12)} k="op" t="영업이익" fmt={fmt} />
    <table className="pkt"><thead><tr><th>{`${q.slice(0, 4)}년 ${q.slice(5)}분기`}<small>억 원</small></th><th>{it.n}</th><th>{me.n}</th></tr></thead>
      <tbody>{rows.map(([k, t, u]) => <tr key={k}><th scope="row">{t}</th>{[it, me].map((s, i) => { const v = s.d[q]?.[k]; return <td key={i} className={v < 0 ? 'neg' : ''}>{fmt(v, u)}{v != null && U[u]}</td>; })}</tr>)}</tbody></table>
    {[it, me].filter(s => eqSay(s.d[q])).map(s => <p key={s.n} className="tno">{s.n}: {eqSay(s.d[q], 1).replace('셈하지', '부채비율을 셈하지')}.</p>)}<p className="tno">{fsLine(it.n, me.n)}</p>
    <div className="pkg"><button type="button" onClick={over}>{me.n} 그래프에 겹치기</button><button type="button" onClick={go}>{it.n} 화면으로 가기</button></div></div>;
}
