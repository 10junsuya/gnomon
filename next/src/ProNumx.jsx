// Pro 숫자 화면의 깊은 부분: 무엇이 움직였나, 더한 네 분기, 보고서 링크
import {useState, useEffect} from 'react';
import {loadRc} from './ProVs';

const ql = q => `${q.slice(0, 4)}년 ${q.slice(5)}분기`, dart = no => `https://dart.fss.or.kr/dsaf001/main.do?rcpNo=${no}`, ok = (...a) => a.every(x => x != null);
const won = v => { const a = Math.round(Math.abs(v)), j = Math.floor(a / 1e4), r = a % 1e4; return `${j ? `${j}조${r ? ' ' : ''}` : ''}${r || !j ? `${r.toLocaleString('ko-KR')}억` : ''}`; };
const sg = (v, u) => { const z = u === 'pct' ? Math.abs(v).toFixed(1) : u === 'day' ? String(Math.round(Math.abs(v))) : won(v); return /^0(\.0)?억?$/.test(z) ? '0' : `${v < 0 ? '−' : '+'}${z}${u === 'pct' ? '%p' : u === 'day' ? '일' : ''}`; };
/* 사업별 줄이 있는 항목 */
const SEG = {'009150': {rev: ['cap', 'sub', 'camm'], op: ['capo', 'subo', 'camo']}, '259960': {rev: ['mob', 'pc', 'con', 'ad']}, '196170': {rev: ['tech', 'prodt', 'good']}, '000150': {op: ['dbg', 'dbc', 'dee', 'dfc', 'det']}, '105560': {ni: ['bk', 'sec', 'ins', 'card', 'life']}, '042660': {xbk: ['bks', 'bkn']}};
/* 두 때를 견줘 무엇이 얼마나 움직였는지. 나눈 것을 더하면 전체와 같다 */
function split(t, k, a, b, item) {
  if (!a || !b) return []; const d = x => (ok(a[x], b[x]) ? a[x] - b[x] : null), T = d(k), out = [], put = (h, rows, u, note) => { const r = rows.filter(x => x[1] != null); if (r.length > 1 && r.length === rows.length) out.push({h, r, u, note}); };
  const s = SEG[t]?.[k]; if (s && T != null) { const r = s.map(x => [item(t, 'x' + x).t, a['x' + x] == null && b['x' + x] == null ? 0 : ok(a['x' + x], b['x' + x]) ? a['x' + x] - b['x' + x] : null, 'x' + x]); if (r.every(x => x[1] != null)) { const rest = T - r.reduce((n, x) => n + x[1], 0); put('사업으로 나누면', Math.abs(rest) > Math.max(2, Math.abs(T) * .001) ? [...r, ['그 밖과 서로 뺀 금액', rest]] : r); } }
  const neg = v => (v == null ? null : -v);
  if (k === 'op') put('비용으로 나누면', d('cogs') != null ? [['매출이 바뀐 만큼', d('rev'), 'rev'], ['매출원가', neg(d('cogs')), 'cogs'], ['판매비와관리비', neg(d('sga')), 'sga']] : [['매출이 바뀐 만큼', d('rev'), 'rev'], ['모든 영업비용', ok(d('rev'), T) ? T - d('rev') : null]], '', '비용이 늘면 이익이 줄어서 −로 적어요.');
  if (k === 'gp') put('나누면', [['매출이 바뀐 만큼', d('rev'), 'rev'], ['매출원가', neg(d('cogs')), 'cogs']], '', '비용이 늘면 이익이 줄어서 −로 적어요.');
  if (k === 'ni') put('나누면', [['영업이익', d('op'), 'op'], ['영업 밖 손익과 세금', ok(T, d('op')) ? T - d('op') : null]]);
  if (k === 'opm') put('나누면', [['매출총이익률', d('gpm'), 'gpm'], ['판매비와관리비가 매출에서 차지하는 몫', neg(d('sgam')), 'sgam']], 'pct');
  if (k === 'fcf') put('나누면', [['영업현금흐름', d('cfo'), 'cfo'], ['설비투자', neg(d('capex')), 'capex']], '', '투자가 늘면 남는 현금이 줄어서 −로 적어요.');
  const two = (n, m, w, f) => { if (!ok(a[n], b[n], a[m], b[m], T)) return; const x = f(a[n], b[m], b) - b[k]; put('나누면', [[w[0], x, n], [w[1], T - x, m]], w[2]); };
  if (k === 'invd') two('inv', 'cogs', ['재고가 바뀐 만큼', '파는 속도(매출원가)가 바뀐 만큼', 'day'], (i, c, r) => i / c * (r.days || 91));
  if (k === 'ard') two('ar', 'rev', ['받을 돈이 바뀐 만큼', '매출이 바뀐 만큼', 'day'], (i, c, r) => i / c * (r.days || 91));
  if (k === 'debt') two('liab', 'eq', ['부채가 바뀐 만큼', '자본이 바뀐 만큼', 'pct'], (i, c) => i / c * 100);
  if (k === 'assets') put('나누면', [['부채로 늘거나 준 몫', d('liab'), 'liab'], ['자본으로 늘거나 준 몫', d('eq'), 'eq']]);
  return out;
}
export function Why({t, k, now, was, prev, item, go, labs}) {
  const Y = split(t, k, now, was, item), Pv = split(t, k, now, prev, item), A = Y.length ? Y : Pv; if (!A.length) return null; const T = was && ok(now[k], was[k]) ? now[k] - was[k] : null, T2 = prev && ok(now[k], prev[k]) ? now[k] - prev[k] : null;
  return <>{A.map((g, n) => { const p = Pv.find(x => x.h === g.h), main = Y.length ? Y[n] : p, mx = Math.max(...main.r.map(x => Math.abs(x[1])), 1e-9); return <section key={g.h} className="why"><h3>무엇이 움직였나 <small>{g.h}</small></h3><table><thead><tr><th scope="col" /><th scope="col" colSpan="2">{Y.length ? labs[0] : labs[1]}</th>{Y.length > 0 && p && <th scope="col">{labs[1]}</th>}</tr></thead>
    <tbody>{main.r.map(([w, v, kk]) => { const o = p?.r.find(x => x[0] === w); return <tr key={w}><th scope="row">{kk ? <button type="button" onClick={() => go(kk)}>{w}</button> : w}</th><td className="wb"><i className={v < 0 ? 'dn' : ''} style={{width: `${Math.abs(v) / mx * 50}%`, [v < 0 ? 'right' : 'left']: '50%'}} /></td><td><b>{sg(v, g.u)}</b></td>{Y.length > 0 && p && <td>{o ? sg(o[1], g.u) : '–'}</td>}</tr>; })}
      <tr className="sum"><th scope="row">모두</th><td /><td><b>{sg(Y.length ? T : T2, g.u)}</b></td>{Y.length > 0 && p && <td>{T2 == null ? '–' : sg(T2, g.u)}</td>}</tr></tbody></table>{g.note && <p className="tno">{g.note}</p>}</section>; })}</>;
}

/* 최근 1년으로 볼 때: 더한 네 분기를 그대로 보여 준다 */
export function Four({qs, D, m, k, fmt, go}) {
  if (m.bs) return <p className="tno">분기 말 숫자라 더하지 않고 마지막 분기 것을 써요.</p>; if (m.u) return null;
  return <><h3>셈법</h3><p className="how">네 분기를 더한 값</p><div className="oline erw">{qs.map(q => <div key={q}><span><button type="button" onClick={() => go(k, q)}>{ql(q)}</button></span><b>{D[q]?.[k] == null ? '–' : `${fmt(D[q][k])}억 원`}</b></div>)}</div></>;
}
/* 어느 회사든 그 분기 보고서로 */
export function Files({t, qs, Q, q4}) {
  const [rc, setRc] = useState(null); useEffect(() => { let on = 1; loadRc().then(v => on && setRc(v)); return () => { on = 0; }; }, []);
  const a = rc?.[t]?.split(',') || [], L = qs.map(q => [q, a[Q.indexOf(q)]]).filter(x => x[1]); if (!L.length) return null;
  return <>{q4 && <p className="tno">4분기 숫자는 사업보고서의 1년 숫자에서 9월까지를 뺀 거예요.</p>}<ul className="vd">{L.map(([q, no]) => <li key={q}><a className="open" href={dart(no)} target="_blank" rel="noopener noreferrer">{ql(q)} 보고서 열기</a></li>)}</ul></>;
}
