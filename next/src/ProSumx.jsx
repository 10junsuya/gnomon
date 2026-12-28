// Pro 개요의 앞부분: 핵심 숫자 12개 분기와 이번에 달라진 것. 다른 탭의 자료를 규칙으로 모은다 (사람이 쓴 문장이 아니라 셈으로 나온 것만)
import {vsPlace, vsYear} from './ProVs';
import {evAfter, evFixed, won} from './ProEvh';
import {roQ} from './ProFact';
import {chNews} from './ProChx';
import {cutNow, splitNote} from './prosplit.js';
import {agoOf, prevOf, reOf, eqSay, fySay, noNum, reSay, wasOf} from './prowas';

const LQ = '2026Q3', QE = '20260930', U = {pct: '%', pct2: '%', day: '일', yr: '년'};
const ROWS = {'009150': ['rev', 'op', 'opm', 'xcapm', 'xsubm', 'ni', 'fcf', 'invd', 'debt'], '042660': ['rev', 'op', 'opm', 'xbk', 'ni', 'fcf', 'invd', 'debt'], '105560': ['op', 'ni', 'xii', 'xfee', 'xnim', 'xprov', 'xnpl', 'xcet'], '196170': ['rev', 'xtech', 'op', 'opm', 'ni', 'xrd', 'cfo', 'cash'], '259960': ['rev', 'xmob', 'xpc', 'op', 'opm', 'ni', 'fcf', 'cash'], '000150': ['rev', 'op', 'xdbg', 'opm', 'ni', 'fcf', 'invd', 'debt']};
const prev = (Q, q, n) => Q[Q.indexOf(q) - n], STOCK = ['assets', 'cash', 'inv', 'ar', 'liab', 'eq', 'xbk'];
const gap = (m, a, b) => { if (a == null || b == null) return null; if (m.u) { const d = a - b, r = Math.abs(d).toFixed(m.u === 'day' ? 0 : m.u === 'pct2' ? 2 : 1); return {v: d, s: +r === 0 ? '같음' : `${d > 0 ? '+' : '−'}${r}${U[m.u] === '%' ? '%p' : U[m.u]}`}; } if ((b <= 0 || a <= 0) && !['op', 'ni', 'fcf', 'cfo'].includes(m.k)) return null; if (b <= 0 || a <= 0) return {v: a - b, s: b <= 0 && a > 0 ? '흑자로' : b > 0 && a <= 0 ? '적자로' : '적자'}; const x = (a / b - 1) * 100; return {v: x, s: x >= 1000 ? `${Math.round(a / b).toLocaleString('ko-KR')}배` : `${x >= 0 ? '+' : '−'}${Math.abs(x) >= 1000 ? Math.round(Math.abs(x)).toLocaleString('ko-KR') : Math.abs(x).toFixed(1)}%`}; };
export function Spark({v, line}) {
  const n = v.filter(x => x != null); if (!n.length) return null; const W = 150, H = 26, w = W / v.length, hi = line ? Math.max(...n) : Math.max(0, ...n), lo = line ? Math.min(...n) : Math.min(0, ...n), Y = z => 3 + (hi - z) / (hi - lo || 1) * (H - 6), X = i => i * w + w / 2;
  if (!line) return <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} preserveAspectRatio="none" aria-hidden="true">{v.map((z, i) => z != null && <rect key={i} x={i * w + 1.5} width={w - 3} y={Math.min(Y(z), Y(0))} height={Math.max(1, Math.abs(Y(z) - Y(0)))} className={(z < 0 ? 'neg' : '') + (i === v.length - 1 ? ' on' : '')} />)}</svg>;
  let d = '', pen = 0; v.forEach((z, i) => { if (z == null) pen = 0; else { d += `${pen ? 'L' : 'M'}${X(i)} ${Y(z).toFixed(1)}`; pen = 1; } }); return <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} preserveAspectRatio="none" aria-hidden="true"><path d={d} />{v.at(-1) != null && <circle cx={X(v.length - 1)} cy={Y(v.at(-1))} r="3" />}</svg>;
}
/* 핵심 숫자. 줄을 누르면 숫자 탭의 그 항목 */
/* 표 아래에 있던 안내. 칸 이름을 누르면 옆 칸에 나온다 */
export const NOTE = {ltm: '', rank: ''};
export function SumNums({P, t, D, Q, item, fmt, toNum, note}) {
  const noCap = k => k === 'fcf' && !ROWS[t] && P.co[t][4] === '12' && D[LQ]?.cfo != null && D[LQ].fcf == null && !/은행|증권|보험|금융|카드|캐피탈|투자|리츠/.test(P.co[t][2]);   // 줄이 말없이 사라지지 않게 까닭을 적는다
  const q12 = Q.slice(-12), rows = (ROWS[t] || ['rev', 'op', 'opm', 'ni', 'fcf', 'invd', 'debt']).map(k => item(t, k)).filter(m => m && (D[LQ]?.[m.k] != null || m.k === 'debt' && eqSay(D[LQ]) || noCap(m.k))), f = (m, v) => (v == null ? '–' : `${fmt(v, m.u)}${U[m.u] || ''}`);
  const flow = k => k !== 'debt' && k[0] !== 'x' && !STOCK.includes(k), none = noNum(P, t) ? [] : rows.filter(m => D[LQ]?.[m.k] != null && flow(m.k) && vsYear(P, t, m.k) == null), parts = {opm: ['op', 'rev'], invd: ['cogs', 'rev'], fcf: ['cfo', 'capex']};
  const whyNo = none.length > 0 && (none.flatMap(m => reSay(P, t, LQ, parts[m.k] || [m.k], '4', D)).find(x => /비웠/.test(x)) || (reOf(P, t) || wasOf(P, t) ? '회사가 지난해 숫자를 다시 적었는데 분기마다 얼마인지 알 수 없어서, 네 분기를 더하면 두 기준이 섞여요. 그래서 비웠어요.' : '네 분기 가운데 받지 못한 숫자가 있어요.'));
  if (!rows.length || noNum(P, t) && rows.every(m => D[LQ]?.[m.k] == null)) return <section className="sn"><h2>핵심 지표</h2><p className="tno">{fySay(P, t) || '받은 자료에 2026년 3분기 숫자가 없어요.'}</p></section>;
  NOTE.ltm = `최근 네 분기를 더한 값이에요.${whyNo ? ` ${none.map(m => m.ft || m.t).join(', ')} 칸이 빈 까닭: ${whyNo}` : ''}`; NOTE.rank = `값이 큰 쪽이 1이에요. 3/79면 79곳 가운데 셋째로 커요.${rows.some(m => ['debt', 'invd'].includes(m.k)) ? ' 부채비율과 재고일수는 1에 가까울수록 빚과 재고가 많은 쪽이에요.' : ''}`; const Nt = ({k, x}) => (note ? <button type="button" onClick={() => note(`j:y:nt${k}`)}>{x}</button> : x);
  return <section className="sn"><h2>핵심 지표 <small>억 원</small></h2><table><colgroup><col className="n0" /><col className="n1" /><col /><col /><col /><col /><col className="n5" /></colgroup><thead><tr><th scope="col">항목</th><th scope="col">{q12[0].slice(2, 4)}.{q12[0].slice(5)}Q부터 12개 분기</th><th scope="col">26.3Q</th><th scope="col">QoQ</th><th scope="col">YoY</th><th scope="col"><Nt k="ltm" x="LTM" /></th><th scope="col"><Nt k="rank" x="업종 내 순서" /></th></tr></thead>
    <tbody>{rows.map(m => { const v = D[LQ][m.k], a = gap(m, v, prevOf(P, t, D, LQ, prev(Q, LQ, 1))?.[m.k]), b = gap(m, v, agoOf(D, LQ)?.[m.k]), last4 = Q.slice(-4).map(q => D[q]?.[m.k]), y = m.k === 'debt' ? null : m.k[0] !== 'x' && !STOCK.includes(m.k) ? vsYear(P, t, m.k) : !m.u && !STOCK.includes(m.k) && last4.every(z => z != null) ? last4.reduce((s, z) => s + z, 0) : null, r = vsPlace(P, t, m.k);
      if (v == null) return <tr key={m.k} onClick={() => toNum(m.k)}><th scope="row"><button type="button">{m.ft || m.t}</button></th><td className="sp"><Spark v={q12.map(q => D[q]?.[m.k] ?? null)} line /></td><td className="eqn" colSpan="5">{noCap(m.k) ? '설비에 쓴 돈을 석 달로 나눠 읽지 못해 비웠어요' : eqSay(D[LQ], 1)}</td></tr>;
      return <tr key={m.k} onClick={() => toNum(m.k)}><th scope="row"><button type="button">{m.ft || m.t}</button></th><td className="sp"><Spark v={q12.map(q => D[q]?.[m.k] ?? null)} line={!!m.u} /></td><td className={`b${v < 0 ? ' neg' : ''}`}>{f(m, v)}</td><td>{a?.s || '–'}</td><td>{b?.s || '–'}</td><td>{y == null ? (none.includes(m) ? '–' : '') : f(m, y)}</td><td title={r ? `${r.g} ${r.n}곳 가운데 값이 큰 쪽에서 ${r.i}번째` : undefined}>{r && `${r.i}/${r.n}`}</td></tr>; })}</tbody></table>{splitNote(P, t) && <p className="tno was">{splitNote(P, t)}</p>}{fySay(P, t) && <p className="tno">{fySay(P, t)}</p>}</section>;
}

/* 이번에 달라진 것 */
const jo = v => won(v * 1e8).replace(/^$/, '0억');
export function sumNews({P, t, D, Q, items}) {
  /* 앞 해를 다시 적은 칸은 여러 해를 한 줄로 견줄 수 없어 '가장 많아요' 같은 말을 하지 않는다 */
  const redo = new Set([...Object.values(reOf(P, t)?.b || {}).flat(), ...(reOf(P, t)?.h || []), ...(P.was?.[t]?.say ? ['rev', 'op', 'ni'] : [])]); if (P.own?.includes(t) || P.bas?.[t] > '2021Q1' || cutNow(P, t)) items = [];   // 자회사를 빼거나 더하면서 기준이 바뀌어 지난 해들과 한 줄로 견줄 수 없다
  items = items.filter(m => !redo.has(m.k) && !m.of?.some(x => redo.has(x)));
  const out = [], seen = new Set(), val = (m, q) => D[q]?.[m.k] ?? null, say = (m, v) => (m.u ? `${v < 0 ? '−' : ''}${Math.abs(v).toFixed(m.u === 'day' ? 0 : m.u === 'pct2' ? 2 : 1)}${U[m.u]}` : `${v < 0 ? '−' : ''}${jo(Math.abs(v))} 원`), big = m => (m.u === 'pct' || m.u === 'pct2' ? ['높아요', '낮아요'] : m.u === 'day' || m.u === 'yr' ? ['길어요', '짧아요'] : ['많아요', '적어요']);
  items.filter(m => !['revg', 'cogs', 'sga', 'gp', 'ar', 'inv', 'assets', 'liab', 'eq', 'capex', 'ca', 'cl', 'sgam', 'cfom', 'nir', 'cur'].includes(m.k) && !(m.k === 'fcf' && Q.some(q => D[q]?.capex < 0)) && val(m, LQ) != null).forEach(m => {
    const a = Q.map(q => [q, val(m, q)]).filter(x => x[1] != null), n = a.length, v = val(m, LQ), z = a.map(x => x[1]); if (n < 12) return; const nm = m.ft || m.t, w = big(m), from = a[0][0].endsWith('1') ? `${a[0][0].slice(0, 4)}년 이후` : `${a[0][0].slice(0, 4)}년 ${a[0][0].slice(5)}분기 이후`;
    if ((m.k === 'op' || m.k === 'ni') && z[n - 2] * v < 0) { out.push({g: '숫자', s: `${nm}이 ${+a[n - 2][0][5]}분기 ${v > 0 ? '적자에서 흑자' : '흑자에서 적자'}로 바뀌었어요`, v: say(m, v), go: ['num', m.k], w: 3}); seen.add(m.k); return; }
    if (v === Math.max(...z) && z.filter(x => x === v).length === 1) { out.push({g: '숫자', s: `${nm}, ${from} 가장 ${w[0]}`, v: say(m, v), go: ['num', m.k], w: 2}); seen.add(m.k); return; }
    if (v === Math.min(...z) && z.filter(x => x === v).length === 1) { out.push({g: '숫자', s: `${nm}, ${from} 가장 ${w[1]}`, v: say(m, v), go: ['num', m.k], w: 2}); seen.add(m.k); return; }
    if (m.u) { let k = 1; const up = z[n - 1] > z[n - 2]; while (n - 1 - k > 0 && (z[n - 1 - k] > z[n - 2 - k]) === up && z[n - 1 - k] !== z[n - 2 - k]) k++; if (k >= 4) out.push({g: '숫자', s: `${nm}, ${k}개 분기 내리 ${up ? '올랐어요' : '내렸어요'}`, v: `${say(m, z[n - 1 - k])} → ${say(m, v)}`, go: ['num', m.k], w: 1}); }
  });
  const nums = out.splice(0).sort((a, b) => b.w - a.w).slice(0, 6);
  const rank = ['opm', 'roe', 'invd', 'ard', 'revg', 'cfom', 'debt'].map(k => [k, vsPlace(P, t, k)]).filter(([, r]) => r && r.was && r.n > 7 && Math.abs(r.move) >= .12).sort((a, b) => Math.abs(b[1].move) - Math.abs(a[1].move)).slice(0, 2).map(([k, r]) => ({g: '업종', s: `${r.t}, ${r.g === P.co[t][2] ? r.g : `‘${r.g}’${roQ(r.g)} 묶은`} ${r.n}곳에서 큰 순서로 ${r.i}번째`, v: `전년 동기 ${r.was}번째`, go: ['vs', k]}));
  const ch = chNews(t), chain = [...ch.filter(x => x.up).map(x => ({g: '공급망', s: `${x.row} 줄에 ${x.n} 새로 적힘`, v: '이번 보고서부터', go: ['chain', x.d]})), ...ch.filter(x => x.off).map(x => ({g: '공급망', s: `${x.row} 줄에서 ${x.n} 빠짐`, v: '지난 보고서까지', go: ['chain', x.d]}))].slice(0, 4);
  const fx = evFixed(t, QE).filter(x => ['perf', 'con', 'inv', 'ma', 'guar', 'law'].includes(x.i.ty)).sort((a, b) => (b.i.ty === 'perf') - (a.i.ty === 'perf')).slice(0, 2).map(x => ({g: '고친 공시', s: `${x.i.t}, ${x.f.replace(/\(당해실적\)/, '').replace(/\(누계실적\)/, ', 쌓인 숫자')}`, v: x.gp, go: ['fix', x.i.no], d: x.d}));
  const one = {}, ev = evAfter(t, QE).reduce((a, i) => { if (!['raise', 'coco'].includes(i.ty)) return [...a, i]; if (one[i.t]) { one[i.t].n++; one[i.t].sum += i.amt; return a; } a.push(one[i.t] = {...i, n: 1, sum: i.amt}); return a; }, []).sort((a, b) => (b.sum || b.amt) - (a.sum || a.amt)).filter(i => !fx.some(x => x.go[1] === i.no)).slice(0, 4).map(i => ({g: '공시', s: i.n > 1 ? `${i.t} ${i.n}건` : i.t, v: i.n > 1 ? `${won(i.sum)} 원` : `${i.most ? '최대 ' : ''}${i.won} 원`, go: ['ev', i.no], d: i.d}));
  return [...nums, ...rank, ...chain, ...fx, ...ev];
}
export function SumNews({list, go}) {
  if (!list.length) return null; let g = '';
  return <section className="sw"><h2>주요 변동 <small>2021년부터의 분기와 같은 업종에서 눈에 띄는 자리를 셈으로 골랐어요</small></h2><ul>{list.map((x, i) => { const h = x.g !== g; g = x.g; return <li key={i} className={h ? 'h' : ''}><button type="button" onClick={() => go(...x.go)}><span>{h && x.g}</span><b>{x.s}</b>{x.d && <time>{+x.d.slice(4, 6)}월 {+x.d.slice(6)}일</time>}<em>{x.v}</em></button></li>; })}</ul></section>;
}
export {gap, ROWS};   // 새 개요(ProOver2.jsx)
