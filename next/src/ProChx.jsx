// 거래 상대에 깊이를 더한다: 맨 위 한눈에, 바뀐 것(분기 15칸), 상대 회사 숫자, 오른쪽의 언제부터와 받은 돈 (tools/prohis.py)
import H from './prohis.json';
import {cos} from './ProCos';

const N = H.PER.length, qs = p => `${p.slice(2, 4)}.${+p.slice(5) / 3}Q`, dart = no => `https://dart.fss.or.kr/dsaf001/main.do?rcpNo=${no}`, won = v => (v >= 1e4 ? `${Math.floor(v / 1e4)}조 ${Math.round(v % 1e4).toLocaleString('ko-KR')}억` : `${Math.round(v).toLocaleString('ko-KR')}억`);
export const hisOf = t => H[t];
/* 회사마다 한눈에: 처음 보는 사람도 알 수 있는 두 문장 */
const SAY = {
  '009150': ['금속 가루, 필름, 이미지 센서를 사 와서 콘덴서, 반도체 기판, 카메라를 만들어요.', '스마트폰, 서버, 자동차 회사가 사 가고, 가장 큰 고객은 삼성전자예요.'],
  '000150': ['전자BG가 구리 막, 유리 섬유, 수지를 사 와서 전자기판의 바탕이 되는 동박 적층판을 만들어요.', '국내 기판 회사들이 자기 보고서에 두산에서 산다고 적었어요.'],
  '042660': ['철판과 엔진을 사 와서 배를 지어요.', '배를 주문한 선주는 대부분 이름을 숨기고 지역만 밝혀요.'],
  '259960': ['게임은 앱 장터와 대신 운영해 주는 회사를 거쳐 팔려요.', '매출의 37%가 고객 한 곳에서 나오는데, 회사는 누구인지 적지 않았어요.'],
  '196170': ['약을 직접 팔기보다, 정맥에 맞던 약을 피하주사로 바꾸는 기술을 제약사에 빌려줘요.', '이 기술을 쓴 약 가운데 지금 팔리는 것은 MSD의 키트루다예요.']};

/* 새로 적힌 분기: 앞 보고서에 없다가 나온 때. 처음부터 있으면 없음 */
const born = f => { const i = f.findIndex(v => v); return i > 0 && f.slice(0, i).some(v => v === 0) ? i : null; }, dead = f => (f[N - 1] ? null : f.findLastIndex(v => v));
export const isNew = (t, id) => { const l = H[t]?.link[id], i = l && born(l[1]); return i != null && i >= N - 4 && !H[t].hush?.includes(id); };
const groups = t => { const h = H[t], g = {}; Object.entries(h.link).forEach(([id, [k, f]]) => (g[k] ??= []).push({n: id.slice(2), side: +id[0], k, f})); h.gone.forEach(x => (g[x.k] ??= []).push(x)); return Object.entries(h.rows).filter(([k]) => g[k]).map(([k, r]) => [k, r, g[k]]); };
export const hasDiff = t => H[t] && Object.keys(H[t].link).length > 0;

/* 큰 고객 비중 막대. 누르면 숫자 탭의 그 줄로 */
function Big({x, go}) {
  if (!x) return null; const v = Object.entries(x.v), hi = Math.max(...v.map(([, a]) => a)), Q = H.PER.map(p => `${p.slice(0, 4)}Q${+p.slice(5) / 3}`), last = v.at(-1), first = v[0], lab = q => `${q.slice(2, 4)}.${q.slice(5)}Q`;
  return <button type="button" className="cxb" onClick={go}><span>{x.t}</span><b>{last[1].toFixed(last[1] % 1 ? 1 : 0)}%</b><small>{lab(first[0])}에는 {first[1].toFixed(first[1] % 1 ? 1 : 0)}%</small>
    <svg width="180" height="40" aria-hidden="true">{Q.map((q, i) => { const a = x.v[q]; return a == null ? <line key={q} x1={i * 12 + 1} x2={i * 12 + 9} y1="39.5" y2="39.5" /> : <rect key={q} x={i * 12} width="10" y={39 - a / hi * 38} height={Math.max(1, a / hi * 38)} className={i === N - 1 ? 'on' : ''} />; })}</svg></button>;
}
export function ChTop({t, name = '거래 상대', big, view, setView, toNum}) {
  const V = [['list', name], ...(hasDiff(t) ? [['diff', '바뀐 것']] : []), ['nums', '상대 회사 숫자']];
  return <header className="cx"><div className="cxs"><p>{SAY[t].map(s => <span key={s}>{s} </span>)}</p><Big x={big} go={toNum} /></div>
    <div className="cxv" role="tablist" aria-label="보기">{V.map(([k, n]) => <button key={k} type="button" role="tab" aria-selected={view === k} onClick={() => setView(k)}>{n}</button>)}</div></header>;
}

/* 바뀐 것: 줄은 회사, 칸은 분기. 보고서 그 줄에 이름이 있으면 칠한다 */
const first = t => { const a = groups(t).flatMap(([, , l]) => l).filter(x => !H[t].hush?.includes(`${x.side}|${x.n}`)); return [...a].sort((x, y) => Math.max(born(y.f) ?? 0, dead(y.f) ?? 0) - Math.max(born(x.f) ?? 0, dead(x.f) ?? 0))[0]; };
const key = x => `${x.k}|${x.side}|${x.n}`, find = (t, d) => groups(t).flatMap(([, , l]) => l).find(x => key(x) === d) || first(t);
export function ChDiff({t, d, setD}) {
  const cur = key(find(t, d)), all = groups(t).flatMap(([, , l]) => l), up = all.filter(x => born(x.f) != null).length, off = all.filter(x => dead(x.f) != null).length;
  return <div className="cd"><p className="lead">보고서 {N}개에서 같은 줄을 견줬어요. 새로 적힌 곳 {up}, 지금은 안 적힌 곳 {off}. 안 적혔다고 거래가 끝났다는 뜻은 아니에요.</p>
    <table><thead><tr><th>보고서에 적힌 때</th>{H.PER.map(p => <th key={p}>{p.endsWith('03') && <span>{p.slice(0, 4)}</span>}</th>)}<th /></tr></thead>
      <tbody>{groups(t).map(([k, r, l]) => { const hi = Math.max(...r.q.filter(v => v != null), 1), amt = r.q.some(v => v != null); return [
        <tr key={k} className="g"><th scope="rowgroup">{r.t}{amt && !/돈$/.test(r.t) && <small>산 돈</small>}</th>{r.q.map((v, i) => <td key={i}>{v != null && <i style={{height: `${Math.max(2, v / hi * 24)}px`}} title={`${qs(H.PER[i])} ${won(v)} 원`} />}</td>)}<td className="r">{amt && won(r.q[N - 1])}</td></tr>,
        ...l.map(x => { const b = born(x.f), z = dead(x.f); return <tr key={key(x)} className={(key(x) === cur ? 'on' : '') + (z != null ? ' off' : '')} onClick={() => setD(key(x))}><th scope="row"><button type="button">{x.n}</button></th>{x.f.map((v, i) => <td key={i}><u className={v ? 'y' : v === null ? 'x' : ''} /></td>)}<td className="r">{z != null ? `${qs(H.PER[z])}까지` : b != null ? `${qs(H.PER[b])}부터` : ''}</td></tr>; })]; })}</tbody></table>
    {t === '009150' && <p className="tno">구동장치는 2024년부터 따로 적었어요. 고객 줄은 2024년에 회사가 이름을 다시 골라 적었어요.</p>}{t === '042660' && <p className="tno">2024년 1분기 보고서는 받지 못해 비웠어요. 한화엔진은 HSD엔진이 이름을 바꾼 곳이에요. 고객 줄은 대표로 한두 곳만 적은 것이고, 페트로브라스는 2023년 보고서에도 공사 상대로 따로 적혀 있어요.</p>}</div>;
}
const Strip = ({f}) => <div className="cst"><div>{f.map((v, i) => <u key={i} className={v ? 'y' : v === null ? 'x' : ''} title={qs(H.PER[i])} />)}</div><p><span>{qs(H.PER[0])}</span><span>{qs(H.PER[N - 1])}</span></p></div>;
const when = f => { const b = born(f), z = dead(f); return z != null ? `${qs(H.PER[z])} 보고서까지 적혀 있었어요.${f[0] ? '' : ` ${qs(H.PER[b ?? f.findIndex(v => v)])}부터였어요.`}` : b != null ? `${qs(H.PER[b])} 보고서부터 적혔어요.${f.slice(b).some(v => v === 0) ? ' 중간에 빠진 때도 있어요.' : ''}` : f.some(v => v === 0) ? '중간에 빠진 때도 있어요.' : `${qs(H.PER[0])}부터 빠짐없이 적혀 있어요.`; };
function Spend({r}) {
  if (!r.q.some(v => v != null)) return null; const hi = Math.max(...r.q.filter(v => v != null)), a = r.q[N - 1], b = r.q[N - 5];
  return <><h3>{/돈$/.test(r.t) ? r.t : `${r.t}에 쓴 돈`}, 분기마다</h3><p className="how num">{won(a)} 원{b > 0 && <small> 1년 전보다 {a >= b ? '+' : '−'}{Math.abs((a / b - 1) * 100).toFixed(1)}%</small>}</p><div className="cst"><div className="b">{r.q.map((v, i) => <i key={i} className={i === N - 1 ? 'on' : ''} style={{height: v == null ? 0 : `${Math.max(2, v / hi * 36)}px`}} title={v == null ? '' : `${qs(H.PER[i])} ${won(v)} 원`} />)}</div><p><span>{qs(H.PER[0])}</span><span>{qs(H.PER[N - 1])}</span></p></div><p className="tno">이 재료를 파는 곳을 모두 합친 금액이에요. 1월부터 쌓인 숫자에서 앞 분기를 뺐어요.</p></>;
}
export function ChDiffSide({t, d}) {
  const x = find(t, d), r = H[t].rows[x.k], mate = groups(t).find(([k]) => k === x.k)[2].filter(y => y !== x && y.side === x.side), spend = H[t].rows[r.of] || r;
  return <div className="tsrc"><h2>{x.n}</h2><p className="chw">{r.t}</p><Strip f={x.f} /><p className="pone">{when(x.f)}</p><Spend r={spend} />
    {mate.length > 0 && <><h3>같은 줄에 적힌 곳</h3><ul className="cm">{mate.map(y => <li key={y.n}><b>{y.n}</b><span>{dead(y.f) != null ? `${qs(H.PER[dead(y.f)])}까지` : born(y.f) != null ? `${qs(H.PER[born(y.f)])}부터` : '계속'}</span></li>)}</ul></>}
    {x.line && <><h3>마지막으로 적힌 줄</h3><div className="oline"><blockquote>{x.line}</blockquote></div></>}
    <a className="open" href={dart(x.no || r.no[N - 1])} target="_blank" rel="noopener noreferrer">{x.no ? x.per : H.PER[N - 1]} 보고서 열기</a></div>;
}

/* 거래 상대를 골랐을 때 오른쪽 칸에 덧붙는 것 */
export function ChMore({t, id, openEv, r}) {
  const h = H[t], l = h?.link[id], g = h?.got[id], S = l && h.rows[l[0]], usd = v => (v >= 1e4 ? `${(v / 1e4).toFixed(2).replace(/0$/, '')}억 달러` : `${v.toLocaleString('ko-KR')}만 달러`);
  return <>{g?.on && <dl><dt>계약한 날</dt><dd>{g.on}</dd></dl>}{g?.a.length > 0 && <><h3>이미 받은 돈</h3><p className="big sm">{usd(g.sum)}<small>{g.a.some(v => v[2] == null) ? ' 이상, 숨긴 금액이 더 있어요' : ''}</small></p><ul className="cm">{[...g.a].sort((a, b) => b[0].localeCompare(a[0])).map(([d, n, v]) => <li key={d + n}><time>{d}</time><b>{n}</b><span>{v == null ? '비공개' : usd(v)}</span></li>)}</ul></>}
    {r?.evs && <><h3>올해 공시한 계약</h3><ul className="cm ev">{r.evs.map(([no, d, n, w]) => <li key={no}><button type="button" onClick={() => openEv(no)}><time>{+d.slice(4, 6)}월 {+d.slice(6)}일</time><b>{n}</b><span>{w}</span></button></li>)}</ul></>}
    {l && <><h3>언제부터 적혔나</h3><Strip f={l[1]} /><p className="pone">{when(l[1])}</p><Spend r={h.rows[S.of] || S} /></>}</>;
}
export const Them = ({n, x}) => <section className="say2"><h3>{n} 쪽이 적은 것</h3>{x.q.map(q => <blockquote key={q}>{q}</blockquote>)}<a href={x.url} target="_blank" rel="noopener noreferrer">{x.src}</a></section>;

/* 상대 회사 숫자: 국내 상장사만. 머리줄을 누르면 그 순서로 */
const COL = [['rev', '매출', ''], ['revg', '1년 전보다', 'pct'], ['opm', '영업이익률', 'pct'], ['invd', '재고 일수', 'day'], ['ard', '외상 일수', 'day'], ['debt', '부채비율', 'pct']];
export function ChNums({list, P, tab, fmt, see, me, by = 'rev', setBy}) {
  const seen = new Set(), rows = list.filter(r => r.t && P.co[r.t] && !seen.has(r.t) && seen.add(r.t)).map(r => ({...r, d: tab(r.t)['2026Q3'] || {}})).sort((a, b) => (b.d[by] ?? -1e12) - (a.d[by] ?? -1e12));
  if (!rows.length) return <p className="tnone">상대 가운데 국내 상장사가 없어요. 해외 회사 숫자는 아직 넣지 않았어요.</p>;
  const cell = (d, k, u) => <td key={k} className={(k === by ? 'by' : '') + (d[k] < 0 ? ' neg' : '')}>{fmt(d[k], u)}{d[k] != null && u ? (u === 'day' ? '일' : '%') : ''}</td>;
  return <div className="cn"><p className="lead">국내 상장사 {rows.length}곳의 2026년 3분기예요. 회사를 누르면 오른쪽에 자세히 나와요. 매출은 억 원.</p>
    <table><thead><tr><th>상대</th><th>어떤 사이</th>{COL.map(([k, n]) => <th key={k} aria-sort={by === k ? 'descending' : undefined}><button type="button" onClick={() => setBy(k)}>{n}</button></th>)}</tr></thead>
      <tbody><tr className="me"><th scope="row">{me.n}</th><td>이 회사</td>{COL.map(([k, , u]) => cell(me.d['2026Q3'], k, u))}</tr>{rows.map(r => <tr key={r.t}><th scope="row"><button type="button" onClick={() => see(r.t)}>{P.co[r.t][0]}</button></th><td>{r.side ? '사 가는 곳' : '사 오는 곳'}<small>{P.co[r.t][0] !== r.n && /현대스틸/.test(r.n) ? `자회사 ${r.n}, ` : ''}{r.what}</small></td>{COL.map(([k, , u]) => cell(r.d, k, u))}</tr>)}</tbody></table></div>;
}

/* 자료에 더한 줄을 다섯 회사 화면에 끼운다 */
const CACHE = {};
export function chainOf(t) {
  const D = cos(t), h = H[t]; if (!D?.chain || !h) return D?.chain; if (CACHE[t]) return CACHE[t];
  const cols = D.chain.cols.map((q, n) => ({...q, g: q.g.map(([a, l]) => [a, l.map(r => ({...r, ...(h.them[`${n}|${r.n}`] ? {amt: h.them[`${n}|${r.n}`].amt, note: h.them[`${n}|${r.n}`].note, them: h.them[`${n}|${r.n}`]} : {})}))])}));
  h.add.forEach(x => { if (x.into == null) cols.splice(1, 0, {t: x.t, s: x.s, g: x.g}); else x.g.forEach(([a, l]) => { const o = cols[x.into].g.find(([b]) => b === a); if (o) o[1] = [...o[1], ...l]; else cols[x.into].g.push([a, l]); }); });
  cols.forEach(q => q.g.forEach(([, l]) => l.forEach(r => { r.raw ??= []; })));
  return (CACHE[t] = {...D.chain, cols});
}

/* 개요의 '이번에 달라진 것': 이번 보고서에 처음 적힌 이름과, 지난 보고서까지만 적힌 이름 */
export const chNews = t => (!hasDiff(t) ? [] : groups(t).flatMap(([, r, l]) => l.filter(x => !H[t].hush?.includes(`${x.side}|${x.n}`)).map(x => ({d: key(x), n: x.n, row: r.t, up: born(x.f) === N - 1, off: dead(x.f) === N - 2})).filter(x => x.up || x.off)));
