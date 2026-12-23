// Pro 제품 화면의 깊은 부분: 부문의 분기 흐름, 한 척 값, 2021년부터 이어진 공시, 사업 모두 견주기. 자료는 proqx.json 과 prohev.json
import {useState, useRef, useLayoutEffect} from 'react';
import {evAll, K as EK, won} from './ProEvh';

const LQ = '2026Q3', U = {pct: '%', pct2: '%', day: '일', yr: '년'}, qn = q => `${q.slice(2, 4)}.${q.slice(5)}Q`, dd = d => `${d.slice(2, 4)}.${d.slice(4, 6)}.${d.slice(6)}`;
/* 부문 번호 → 숫자 탭의 업종 줄 */
const FLOW = {'009150': [['xcap', 'xcapo', 'xcapm', 'xcu'], ['xsub', 'xsubo', 'xsubm', 'xsu'], ['xcamm', 'xcamo', 'xcamx', 'xmu']], '042660': [['xbks'], ['xbkn']], '105560': [['xbk'], ['xsec'], ['xins'], ['xcard'], ['xlife']], '196170': [['xtech', 'xprodt'], ['xgood']], '259960': [['xmob'], ['xpc', 'xcon'], ['xad']], '000150': [['xdbg', 'xcclu'], ['xdbc'], ['xdee'], ['xdfc'], null, ['xdet']]};
/* 제품 → 공시 제목. 공시가 제품을 콕 집지 않으면 note 로 적는다 */
const cap = [/^콘덴서/, '공시에는 MLCC라고만 적혀 있어서 어느 제품인지는 알 수 없어요.'], sub = [/기판/, '공시에는 반도체 기판이라고만 적혀 있어서 어느 제품인지는 알 수 없어요.'], cam = [/카메라 모듈/, '금액과 수량은 정해지지 않았다고 적었어요.'], adk = [/ADK/];
const EV = {'009150': {'0.0': cap, '0.1': cap, '0.2': cap, '0.3': [/실리콘/], '1.0': sub, '1.1': sub, '1.2': sub, '1.3': [/글라셈/], '2.0': cam, '2.1': cam, '2.2': cam},
  '042660': {'0.0': [/^LNG 운반선/, '', 1], '0.1': [/유조선|원유운반선/, '', 1], '0.2': [/컨테이너선/, '', 1], '1.0': [/잠수함/], '1.1': [/구축함|KDDX|수상함/, '수상함이라고만 적힌 계약은 구축함이 아닐 수도 있어요.'], '1.3': [/쇄빙/], '2.0': [/해상풍력/], '2.1': [/FPSO|FPU|가스전|플랫폼|LNG 저장/i], '3.0': [/Philly|필리|Hanwha Ocean USA/]},
  '196170': {'0.0': [/ALT-B4/, '2024년에 끝낸 산도즈 계약도 들어 있어요'], '0.1': [/MSD/], '0.2': [/테르가제|Tergase/i], '1.0': [/MSD/], '1.1': [/권리 넘김/, '', 0, '2026'], '2.0': [/ALT-L9|아이젠피|EYZANFY|알토스/], '3.0': [/공장 신설|바이오로직스 합병/]},
  '259960': {'1.0': [/Unknown Worlds|언노운/], '1.3': [/Eleventh/], '2.0': adk, '2.1': adk, '2.2': [/넵튠/]},
  '000150': {'0.4': [/동박 적층판|창수/], '1.0': [/실트론/], '1.1': [/테스나/], '2.0': [/밥캣|Bobcat/], '2.1': [/./, '두산에너빌리티가 낸 공급계약이에요. 원전과 가스터빈 말고 담수 설비 같은 다른 공사도 들어 있어요.', 0, '', 'con'], '2.2': [/퓨얼셀|하이액시엄/], '3.0': [/로보틱스/]},
  '105560': {'1.0': [/KB증권/], '2.1': [/생명보험/], '4.0': [/PRASAC/], '4.1': [/부코핀/]}};
const size = f => { const o = useRef(null), [w, setW] = useState(0); useLayoutEffect(() => { const g = () => setW(o.current?.clientWidth || 0); g(); const r = new ResizeObserver(g); r.observe(o.current); return () => r.disconnect(); }, []); return [o, w]; };
const val = (m, v, fmt) => (v == null ? '–' : m.u ? `${v < 0 ? '−' : ''}${fmt(Math.abs(v), m.u)}${U[m.u]}` : Math.abs(v) < .05 ? '0' : `${v < 0 ? '−' : ''}${Math.abs(v) < 10 ? `${Math.abs(v).toFixed(1)}억` : won(Math.abs(v) * 1e8)}`), diff = (m, a, b) => { if (a == null || b == null) return ''; if (m.u) { const d = a - b, r = Math.abs(d).toFixed(m.u === 'pct2' ? 2 : 1); return +r === 0 ? '같음' : `${d > 0 ? '+' : '−'}${r}${U[m.u] === '%' ? '%p' : U[m.u]}`; } if (b <= 0) return a > 0 ? '적자에서 흑자' : '적자'; if (Math.abs(a) < .05) return '−100%'; if (a < 0) return '적자로'; const x = (a / b - 1) * 100; return `${x >= 0 ? '+' : '−'}${Math.abs(x).toFixed(1)}%`; };

function One({m, D, Q, fmt, go}) {
  const [box, w] = size(), [h, setH] = useState(null), v = Q.map(q => D[q]?.[m.k] ?? null), n = v.filter(x => x != null), i = h ?? Q.length - 1, H = 118, B = 20, T = 6, line = !!m.u; if (n.length < 3) return null;
  let hi = Math.max(...n), lo = Math.min(...n); if (!line) { hi = Math.max(0, hi); lo = Math.min(0, lo); } else { const p = (hi - lo || 1) * .12; hi += p; lo -= p; }
  const s = w / Q.length, X = j => j * s + s / 2, Y = z => T + (hi - z) / (hi - lo || 1) * (H - T - B); let d = '', pen = 0; v.forEach((z, j) => { if (z == null) pen = 0; else { d += `${pen ? 'L' : 'M'}${X(j).toFixed(1)} ${Y(z).toFixed(1)}`; pen = 1; } });
  return <figure ref={box}><figcaption><button type="button" onClick={() => go(m.k)}>{{xbks: '상선 수주잔고', xbkn: '특수선과 해양 수주잔고'}[m.k] || m.ft || m.t}</button><b className={v[i] < 0 ? 'neg' : ''}>{val(m, v[i], fmt)}</b><span>{qn(Q[i])}{diff(m, v[i], v[i - 4]) && `, 1년 전보다 ${diff(m, v[i], v[i - 4])}`}</span></figcaption>
    {w > 0 && <svg width={w} height={H} role="img" aria-label={`${m.t} 분기 흐름`} onMouseLeave={() => setH(null)} onMouseMove={e => setH(Math.max(0, Math.min(Q.length - 1, Math.floor((e.clientX - e.currentTarget.getBoundingClientRect().left) / s))))} onClick={() => go(m.k, Q[i])}>
      {Q.map((q, j) => j > 0 && q.endsWith('1') && <line key={q} x1={Math.round(j * s) + .5} x2={Math.round(j * s) + .5} y1="0" y2={H - B + 4} className="yr" />)}{!line && <line x1="0" x2={w} y1={Math.round(Y(0)) + .5} y2={Math.round(Y(0)) + .5} className="z" />}
      {line ? <><path d={d} />{v.map((z, j) => z != null && <circle key={j} cx={X(j)} cy={Y(z)} r={j === i ? 4 : 2} className={j === i ? 'on' : ''} />)}</> : v.map((z, j) => z != null && <rect key={j} x={j * s + s * .16} width={s * .68} y={Math.min(Y(z), Y(0))} height={Math.max(1, Math.abs(Y(z) - Y(0)))} className={(z < 0 ? 'neg' : '') + (j === i ? ' on' : '')} />)}
      {Q.map((q, j) => (q.endsWith('1') || j === 0) && !(j === 0 && Q[1].endsWith('1')) && <text key={q} x={j * s + 4} y={H - 4}>{q.slice(0, 4)}</text>)}</svg>}</figure>;
}
/* 부문의 분기 흐름 */
export function ProdFlow({t, seg, name, D, Q, item, fmt, go}) {
  const a = (FLOW[t]?.[seg] || []).map(k => item(t, k)).filter(Boolean); if (!a.length) return null; const Q2 = Q.filter(q => q >= '2023Q1');
  return <section className="px"><h3>{name} 흐름 <small>분기마다. 이 제품만이 아니라 부문 전체예요. 누르면 셈법과 원문이 있는 숫자 탭으로 가요</small></h3><div className={`pf n${Math.min(a.length, 4)}`}>{a.map(m => <One key={m.k} m={m} D={D} Q={Q2} fmt={fmt} go={go} />)}</div>{t === '042660' && <p className="tno">2024년 1분기 보고서는 받지 못해 비웠어요.</p>}</section>;
}

const evOf = (t, i, j) => { const r = EV[t]?.[`${i}.${j}`]; return r ? [evAll(t).filter(x => (r[4] ? x.ty === r[4] : r[0].test(x.t) || (x.who && r[0].test(x.who) && t === '196170')) && x.ty !== 'perf' && (!r[3] || x.d.startsWith(r[3]))), r] : [[], null]; };
const cnt = x => { const m = /(\d+)척/.exec(x.t); return m && x.ty === 'con' && !x.x && x.amt ? +m[1] : 0; };
/* 배 한 척 값: 계약 금액 ÷ 척 수. 점 하나가 계약 하나 */
function Unit({a, name, open}) {
  const [box, w] = size(), [h, setH] = useState(null), P = a.map(x => ({x, n: cnt(x), v: x.amt / Math.max(1, cnt(x)) / 1e8})).filter(p => p.n).sort((p, q) => (p.x.d < q.x.d ? -1 : 1)); if (P.length < 4) return null;
  const T0 = Date.UTC(2021, 0, 1), T1 = Date.UTC(2027, 0, 1), ms = d => Date.UTC(+d.slice(0, 4), +d.slice(4, 6) - 1, +d.slice(6)), H = 210, L = 58, R = 12, B = 24, T = 12, hi0 = Math.max(...P.map(p => p.v)), lo0 = Math.min(...P.map(p => p.v)), st = [100, 200, 250, 500, 1000, 2000].find(s => (hi0 - lo0) / s <= 4) || 5000, lo = Math.floor(lo0 / st) * st, hi = Math.ceil(hi0 / st) * st, X = d => L + (w - L - R) * (ms(d) - T0) / (T1 - T0), Y = v => T + (hi - v) / (hi - lo || 1) * (H - T - B);
  const Ys = ['2021', '2022', '2023', '2024', '2025', '2026'], avg = Ys.map(y => { const b = P.filter(p => p.x.d.startsWith(y)), n = b.reduce((s, p) => s + p.n, 0); return [y, n, n ? b.reduce((s, p) => s + p.v * p.n, 0) / n : null]; }), c = h || P.at(-1), n0 = v => Math.round(v).toLocaleString('ko-KR'), tk = []; for (let v = lo; v <= hi; v += st) tk.push(v);
  return <section className="px" ref={box}><h3>{name} 한 척 값 <small>계약 금액을 척 수로 나눈 것. 점은 계약 하나, 클수록 척 수가 많아요. 짧은 줄은 그해 평균</small></h3>
    <p className="pu"><b>{n0(c.v)}억 원</b> {c.x.t}, {dd(c.x.d)}, {c.x.who || '상대를 밝히지 않음'}. 모두 {c.x.won} 원</p>
    {w > 0 && <svg width={w} height={H} role="img" aria-label={`${name} 한 척 값 흐름`} onMouseLeave={() => setH(null)}>{tk.map(v => <g key={v}><line x1={L} x2={w - R} y1={Math.round(Y(v)) + .5} y2={Math.round(Y(v)) + .5} className="yr" /><text x={L - 8} y={Y(v) + 4} textAnchor="end">{n0(v)}억</text></g>)}
      {Ys.map((y, i) => { const x0 = X(`${y}0101`), x1 = X(`${+y + 1}0101`); return <g key={y}>{i > 0 && <line x1={Math.round(x0) + .5} x2={Math.round(x0) + .5} y1={T} y2={H - B} className="yr" />}<text x={(x0 + x1) / 2} y={H - 6} textAnchor="middle">{y}</text>{avg[i][2] && <line x1={x0 + 4} x2={x1 - 4} y1={Y(avg[i][2])} y2={Y(avg[i][2])} className="av" />}</g>; })}
      {[...P].sort((p, q) => q.n - p.n).map(p => <circle key={p.x.no} cx={X(p.x.d)} cy={Y(p.v)} r={3 + Math.sqrt(p.n) * 2} className={p === c ? 'on dot' : 'dot'} onMouseEnter={() => setH(p)} onClick={() => open(p.x.no)} />)}</svg>}
    <table><thead><tr><th scope="col" /> {avg.map(([y]) => <th key={y} scope="col">{y}{y === '2026' && <small> 지금까지</small>}</th>)}</tr></thead><tbody><tr><th scope="row">한 척 평균</th>{avg.map(([y,, v]) => <td key={y}><b>{v ? `${n0(v)}억` : '–'}</b></td>)}</tr><tr><th scope="row">계약한 척 수</th>{avg.map(([y, n]) => <td key={y}>{n ? `${n}척` : '–'}</td>)}</tr></tbody></table>
    <p className="tno">달러로 맺은 계약을 그때 환율로 바꿔 적은 원화라서 환율이 섞여 있어요. 배 크기와 사양도 계약마다 달라요. 2021년 전에 처음 낸 계약은 뺐어요.</p></section>;
}
/* 이 제품에 이어진 공시, 2021년부터 */
export function ProdEv({t, i, j, name, open}) {
  const [a, r] = evOf(t, i, j), [more, setMore] = useState(''), at = `${t}.${i}.${j}`; if (!a.length) return null; const all = more === at, amt = a.filter(x => !x.x && ['con', 'lic'].includes(x.ty)), s = amt.reduce((z, x) => z + (x.amt || 0), 0), lic = amt.length && amt[0].ty === 'lic';
  return <>{r[2] === 1 && <Unit a={a} name={name} open={open} />}<section className="px"><h3>이어진 공시 <small>2021년부터 {a.length}건{amt.length > 1 && s > 0 && `. ${lic ? '기술 계약' : '공급계약'} ${amt.length}건 ${lic ? '최대 ' : ''}${won(s)} 원`}{r[1] && `. ${r[1]}`}{a.some(x => x.ty === 'end') && `. 나중에 해지한 계약 ${a.filter(x => x.ty === 'end').length}건의 금액도 들어 있어요`}</small></h3>
    <ul className="pe">{(all ? a : a.slice(0, 7)).map(x => <li key={x.no}><button type="button" onClick={() => open(x.no)}><time>{dd(x.d)}</time><span>{EK[x.ty]}</span><b>{x.t}</b><small>{x.who || x.sub || ''}</small><em>{x.most ? '최대 ' : ''}{x.won || ''}</em><i>{x.end && x.ty === 'con' ? `${dd(x.end)}까지` : ''}</i></button></li>)}</ul>{a.length > 7 && <button type="button" className="open pm" onClick={() => setMore(all ? '' : at)}>{all ? '접기' : `${a.length - 7}건 더 보기`}</button>}</section></>;
}

/* 사업 모두 견주기 */
const SEGS = {'105560': ['부문별 순이익', ['xbk', 'xsec', 'xins', 'xcard', 'xlife']], '196170': ['매출 갈래', ['xtech', 'xprodt', 'xgood']], '259960': ['놀이 기기별 매출', ['xmob', 'xpc', 'xcon', 'xad']], '042660': ['수주잔고', ['xbks', 'xbkn']], '000150': ['회사별 영업이익', ['xdbg', 'xdbc', 'xdee', 'xdfc', 'xdet']]};
export const hasAll = t => !!SEGS[t];
export function ProdAll({t, D, Q, item, fmt, go}) {
  const [h, ks] = SEGS[t], a = ks.map(k => item(t, k)).filter(Boolean), i = Q.indexOf(LQ), at = (m, n) => D[Q[i - n]]?.[m.k] ?? null, stock = t === '042660', R = a.map(m => ({m, v: at(m, 0), p: at(m, 1), y: at(m, 4), s: [0, 1, 2, 3].map(n => at(m, n)), s0: [4, 5, 6, 7].map(n => at(m, n))})).sort((x, y) => (y.v ?? -1e9) - (x.v ?? -1e9)), S = z => (z.every(x => x != null) ? z.reduce((p, q) => p + q, 0) : null), gap = (v, y) => (v == null || y == null ? null : v - y), mx = Math.max(...R.map(r => Math.abs(gap(r.v, r.y) || 0)), 1), sg = v => (v == null ? '–' : `${v < 0 ? '−' : '+'}${won(Math.abs(v) * 1e8) || '0억'}`);
  return <article className="p1 pall"><h2>{h}, 모두 견주기</h2><p className="lead">2026년 3분기{stock ? ' 말' : ' 석 달'}, 큰 것부터. 가운데 막대는 1년 전보다 늘거나 준 금액이라, 어느 사업이 회사를 움직였는지 보여요.</p>
    <table><thead><tr><th scope="col">사업</th><th scope="col">26.3Q</th><th scope="col">앞 분기보다</th><th scope="col">1년 전보다</th><th scope="col" className="gb">늘거나 준 금액</th>{!stock && <><th scope="col">최근 1년</th><th scope="col">그 앞 1년</th></>}</tr></thead><tbody>{R.map(r => { const g = gap(r.v, r.y); return <tr key={r.m.k} onClick={() => go(r.m.k)}><th scope="row"><button type="button">{r.m.t}</button></th><td className={r.v < 0 ? 'neg b' : 'b'}>{val(r.m, r.v, fmt)}</td><td>{diff(r.m, r.v, r.p) || '–'}</td><td>{diff(r.m, r.v, r.y) || '–'}</td><td className="gb"><span><i className={g < 0 ? 'dn' : ''} style={{width: `${Math.abs(g || 0) / mx * 50}%`, [g < 0 ? 'right' : 'left']: '50%'}} /></span><b>{sg(g)}</b></td>{!stock && <><td>{val(r.m, S(r.s), fmt)}</td><td>{val(r.m, S(r.s0), fmt)}</td></>}</tr>; })}</tbody></table>
    <div className="px"><h3>분기 흐름 <small>칸마다 자가 달라요</small></h3><div className="pf n2">{R.map(r => <One key={r.m.k} m={r.m} D={D} Q={Q.filter(q => q >= '2023Q1')} fmt={fmt} go={go} />)}</div></div>
    {t === '105560' && <p className="tno">그 밖의 회사와 서로 뺀 금액은 분기마다 따로 적혀 있지 않아 넣지 않았어요. 그래서 더해도 그룹 순이익과 같지 않아요.</p>}{t === '000150' && <p className="tno">서로 거래한 금액을 빼기 전이라 더해도 연결 영업이익과 같지 않아요.</p>}</article>;
}
