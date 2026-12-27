// Pro 숫자 화면의 깊은 부분: 무엇이 움직였나, 더한 네 분기, 보고서 링크
import {useState, useEffect, useMemo} from 'react';
import {drive, season, among, cashOf, round, back} from './prodrive';
import {agoOf, reOf, ltm} from './prowas';
import {loadRc, vsSpot} from './ProVs';

const ql = q => `${q.slice(0, 4)}년 ${q.slice(5)}분기`, dart = no => `https://dart.fss.or.kr/dsaf001/main.do?rcpNo=${no}`, ok = (...a) => a.every(x => x != null);
const won = v => { const a = Math.round(Math.abs(v)), j = Math.floor(a / 1e4), r = a % 1e4; return `${j ? `${j}조${r ? ' ' : ''}` : ''}${r || !j ? `${r.toLocaleString('ko-KR')}억` : ''}`; };
const sg = (v, u) => { const z = u === 'pct' ? Math.abs(v).toFixed(1) : u === 'day' ? String(Math.round(Math.abs(v))) : won(v); return /^0(\.0)?억?$/.test(z) ? '0' : `${v < 0 ? '−' : '+'}${z}${u === 'pct' ? '%p' : u === 'day' ? '일' : ''}`; };
/* 사업별 줄이 있는 항목 */
const SEG = {'009150': {rev: ['cap', 'sub', 'camm'], op: ['capo', 'subo', 'camo']}, '259960': {rev: ['mob', 'pc', 'con', 'ad']}, '196170': {rev: ['tech', 'prodt', 'good']}, '000150': {op: ['dbg', 'dbc', 'dee', 'dfc', 'det']}, '105560': {ni: ['bk', 'sec', 'ins', 'card', 'life']}, '042660': {xbk: ['bks', 'bkn']}};
/* 영업이익 아래 줄과 주석의 처분, 손상 같은 줄 (tools/probelow.py) */
let blw; const loadBelow = () => (blw ??= new Promise(ok => { if (window.BELOW) return ok(window.BELOW); const s = document.createElement('script'); s.src = './below.js'; s.onload = () => ok(window.BELOW); s.onerror = () => { blw = null; ok(null); }; document.head.append(s); }));
const FIN = /은행|증권|보험|금융|투자/, pc = (v, d = 1) => (+Math.abs(v).toFixed(d) === 0 ? '0' : `${v < 0 ? '−' : '+'}${Math.abs(v) >= 1000 ? Math.round(Math.abs(v)).toLocaleString('ko-KR') : Math.abs(v).toFixed(d)}`), one = v => (v == null ? '–' : `${v < 0 ? '−' : ''}${Math.abs(v) < 100 ? Math.abs(v).toFixed(1) : won(Math.abs(v)).replace(/억$/, '')}`), nth = q => +q[5];
const dec = (T, u) => (u ? (u === 'day' ? 0 : 1) : Math.abs(T) < 100 ? 1 : 0), put = (v, u, d) => { if (u === 'day' && d) return v === 0 ? '0' : `${v < 0 ? '−' : '+'}${Math.abs(v).toFixed(1)}일`; if (u || !d) return sg(v, u); return v === 0 ? '0' : `${v < 0 ? '−' : '+'}${Math.abs(v).toFixed(1)}억`; }, fit = (g, T) => { const u = g.u, d = u === 'day' && Math.abs(T) < 1 ? 1 : dec(T, u), z = round(g.r.map(x => x[1]), T, d); return [z, d]; };
const between = (a, b) => (+a.slice(0, 4) - +b.slice(0, 4)) * 4 + +a[5] - +b[5];
/* 칸 k 의 변동 요인. now, was, prev 는 이번, 1년 전, 바로 앞. q0 은 바로 앞의 분기 */
const VK = {opm: 'opm', gpm: 'gpm', sgam: 'sgam', nir: 'nim', roe: 'roe', invd: 'invd', ard: 'ard', cfom: 'cfom', debt: 'debt', cur: 'cur', revg: 'revg'}, yeo = w => { const c = w.replace(/\s*\([^)]*\)$/, '').charCodeAt(w.replace(/\s*\([^)]*\)$/, '').length - 1); return c >= 0xac00 && c <= 0xd7a3 && (c - 0xac00) % 28 ? '이에요' : '예요'; };
/* 표 위의 한 문장: 얼마나 움직였고, 같은 쪽으로 가장 크게 민 줄이 무엇인지. 아래 표에 있는 숫자만 쓴다 */
function top1(Y) {
  const g = Y.find(x => /이익률로 나누면/.test(x.h)) || Y[0]; if (!g) return ''; const [z, d] = fit(g, g.T), T = z.reduce((a, b) => a + b, 0), tx = put(T, g.u, d); if (tx === '0') return '';
  const i = z.map((v, j) => [v, j]).filter(([v, j]) => v * T > 0 && g.r[j][0] !== '반올림').sort((a, b) => Math.abs(b[0]) - Math.abs(a[0]))[0]?.[1], won9 = s => s.replace(/억$/, '억 원').replace(/조$/, '조 원'), V = {pct: ['올랐어요', '내렸어요', '올린', '내린'], day: ['길어졌어요', '짧아졌어요', '늘린', '줄인']}[g.u] || ['늘었어요', '줄었어요', '늘린', '줄인'], s = T < 0 ? 1 : 0; if (i == null) return '';
  return `1년 전보다 ${won9(tx.slice(1))} ${V[s]}. 가장 크게 ${V[2 + s]} 것은 ${g.r[i][0]}${yeo(g.r[i][0])} (${won9(put(z[i], g.u, d))}).`;
}
/* 1년 안에 갚을 빚과 바로 쓸 돈: 무엇을 더했는지 줄마다 */
export function Owe({z, k, q, dec, t}) {
  if (!z) return null; const now = q === '2026Q3', L = k === 'due' ? z[5] : z[6], [c, d] = now ? [z[0], z[1]] : dec && q === '2025Q4' ? [z[2], z[3]] : []; if (c == null || d == null) return <p className="tno">이 줄은 3분기 보고서의 두 칸, 2026년 9월 말과 지난 결산일 것만 읽었어요. 다른 분기는 비워 뒀어요.</p>;
  const nm = z[7] || '차입금과 사채', gap = c - d;
  const w = dec ? '지난해 말' : '지난 결산일', two = z[2] != null && z[3] != null, H = <thead><tr><th scope="col" />{two && <th scope="col">{w}</th>}<th scope="col">26년 9월 말</th></tr></thead>, ln = (n, a, b, x) => <tr key={n}><th scope="row">{n}</th>{two && <td>{one(a)}</td>}<td><b>{x}{one(b)}</b></td></tr>;
  return <><section className="why"><h3>두 돈을 나란히 <small>억 원</small></h3><table>{H}<tbody>{ln(`1년 안에 갚을 ${nm}`, z[3], z[1], z[8] ? '적어도 ' : '')}{ln('바로 쓸 돈', z[2], z[0])}</tbody></table><p className="tno">{d === 0 ? '재무상태표의 유동부채에 차입금이나 사채 줄이 없어요.' : Math.abs(gap) < .5 ? '두 돈이 거의 같아요.' : `${now ? '9월 말' : w} 바로 쓸 돈이 갚을 돈보다 ${won(gap)} 원 ${gap > 0 ? '많아요' : '적어요'}.`} 아직 쓰지 않은 대출 한도와 앞으로 벌 돈은 넣지 않았어요. 3분기 보고서에는 9월 말과 {w}만 있어서 다른 분기는 비웠어요.</p></section>
    {L.length > 0 && <section className="why"><h3>더한 줄 <small>재무상태표, 억 원</small></h3><table>{H}<tbody>{L.map(r => ln(r[0], r[2], r[1]))}</tbody></table></section>}<p className="tno">{k === 'due' ? '리스부채, 매입채무, 우선주는 넣지 않았어요.' : '현금및현금성자산과 유동자산에 적힌 금융상품을 더했어요.'}</p>{z[4] && <a className="open" href={dart(z[4])} target="_blank" rel="noopener noreferrer">2026년 3분기 보고서 열기</a>}</>;
}
export function Why({P, t, k, q, per, n = 1, rank, now, was, prev, q0, D, m, item, go, labs, tab, dart: no}) {
  const [B, setB] = useState(window.BELOW || null); useEffect(() => { let on = 1; loadBelow().then(b => on && setB(b)); return () => { on = 0; }; }, []);
  const bl = B?.q === q && per === 'q' ? B.co[t] : null, flow = (a, b) => kk => { const n = between(a, b); let s = 0; for (let i = 0; i < n; i++) { const v = D[back(a, i)]?.[kk]; if (v == null) return null; s += v; } return n > 0 ? s : null; }, span = per === 'q' ? 1 : 4, y = back(q, 4), at = m?.xk, name = x => item(t, x)?.ft || item(t, x)?.t;
  const xo = {u: m?.u, seg: SEG[t]?.[k]?.map(x => ['x' + x, item(t, 'x' + x)?.t]), parts: at && m.parts?.map(x => [x, name(x)]), below: null, etc: per === 'q' && q === '2026Q3' ? P.etc?.[t]?.[1]?.map(z => z[0]) : null};
  const run = (b, qb, below) => drive(k, now, b, {...xo, below, a0: D[back(q, span)], b0: D[back(qb, span)], flow: flow(q, qb)});
  const same = bl?.b && was && Math.abs(bl.p[0] - was.op) <= Math.max(1, Math.abs(was.op) * .002) && Math.abs(bl.p[1] - was.ni) <= Math.max(1, Math.abs(was.ni) * .002), Y = run(was, y, same ? bl.b : null), V = q0 ? run(prev, q0) : [], key = g => g.r.filter(x => x[2]).map(x => x[0]).join(), pair = g => V.find(x => x.h === g.h && key(x) === key(g)), A = [...Y, ...V.filter(x => !Y.some(g => pair(g) === x))];   // 나눈 모양이 다르면 한 표에 섞지 않는다
  const S = useMemo(() => (per === 'q' && !at && !m?.f && !Object.values(reOf(P, t)?.b || {}).some(b => b.includes(k)) ? season(D, q, k) : null), [D, q, k, per]), I = useMemo(() => (per === 'q' && !at && P.co[t][4] === '12' ? peers(P, t, k, q, m, tab, D) : null), [P, t, k, q, per]);
  const y4 = (x, k2) => ltm(P, t, D, x, k2), C = ['op', 'ni', 'nir', 'cfo', 'cfom', 'fcf', 'capex'].includes(k) && !FIN.test(P.co[t][2]) ? [cashOf(D, q, y4), cashOf(D, y, y4)] : null, YT = was && ok(now?.[k], was[k]) ? now[k] - was[k] : null;
  if (k === 'rev' && I?.g && YT != null && was.rev > 0) A.unshift({h: '업종과 견주면', u: '', T: YT, r: [['업종 가운데 회사만큼', was.rev * I.g.md / 100], ['이 회사만의 몫', YT - was.rev * I.g.md / 100]], only: 1});
  const spot = useMemo(() => (VK[k] ? vsSpot(P, t, VK[k], q, n) : null), [P, t, k, q, n]), one1 = top1(Y), CX = C?.[0] && [q, y].map(x => y4(x, 'capex'));
  const q3 = nth(q), up = S?.n >= 3 && (S.up === S.n ? `해마다 늘었어요` : S.up === 0 ? `해마다 줄었어요` : `${S.up}번 늘고 ${S.n - S.up}번 줄었어요`);
  return <>{one1 && <p className="pone">{one1}</p>}{spot && <section className="why"><h3>업종 안 자리 <small>{spot.g} {spot.n}곳</small></h3><p className="tno"><b>높은 쪽부터 {spot.i}번째</b>예요.{spot.was != null && ` 1년 전에는 ${spot.wn !== spot.n ? `${spot.wn}곳 가운데 ` : ''}${spot.was}번째였어요.`}</p><table><tbody>{[['위 25%', 2], ['가운데', 1], ['아래 25%', 0]].map(([w, i]) => <tr key={w}><th scope="row">{w}</th><td><b>{spot.q[i]}</b></td></tr>)}</tbody></table><p className="tno">높은 순서일 뿐이고, 좋다거나 나쁘다는 뜻은 아니에요.</p><button type="button" className="open" onClick={() => rank(VK[k])}>업종 전체 보기</button></section>}{A.map(g => { const isY = Y.includes(g) || g.only, o = isY && !g.only ? pair(g) : null, [z, d] = fit(g, g.T), [z2, d2] = o ? fit(o, o.T) : [], mx = Math.max(...g.r.map(x => Math.abs(x[1])), 1e-9), two = !!o, R = [...g.r.map(x => x[0]), ...(o ? o.r.map(x => x[0]).filter(w => !g.r.some(x => x[0] === w)) : [])];
    return <section key={g.h} className="why"><h3>변동 요인 <small>{g.h}</small></h3><table><thead><tr><th scope="col" /><th scope="col" colSpan="2">{isY ? labs[0] : labs[1]}</th>{two && <th scope="col">{labs[1]}</th>}</tr></thead>
      <tbody>{R.map(w => { const i = g.r.findIndex(x => x[0] === w), v = i < 0 ? 0 : g.r[i][1], j = o ? o.r.findIndex(x => x[0] === w) : -1, kk = (g.r[i] || o?.r[j])?.[2]; return w === '반올림' && !z[i] && !(o && z2[j]) ? null : <tr key={w}><th scope="row">{kk && item(t, kk) ? <button type="button" onClick={() => go(kk)}>{w}</button> : w}</th><td className="wb"><i className={v < 0 ? 'dn' : ''} style={{width: `${Math.abs(v) / mx * 50}%`, [v < 0 ? 'right' : 'left']: '50%'}} /></td><td><b>{i < 0 ? '0' : put(z[i], g.u, d)}</b></td>{two && <td>{j < 0 ? '0' : put(z2[j], o.u, d2)}</td>}</tr>; })}
        <tr className="sum"><th scope="row">모두</th><td /><td><b>{put(z.reduce((a, b) => a + b, 0), g.u, d)}</b></td>{two && <td>{put(z2.reduce((a, b) => a + b, 0), o.u, d2)}</td>}</tr></tbody></table>{g.note && <p className="tno">{g.note}</p>}</section>; })}
    {S && (S.s || S.n >= 4 && (S.up === 0 || S.up === S.n)) && <section className="why"><h3>{S.s ? '계절' : `해마다 ${q3}분기`} <small>전 분기와 견줌</small></h3>{S.s && <table><tbody>{(([z, d]) => S.s.r.map((r, i) => <tr key={r[0]}><th scope="row">{r[0]}</th><td><b>{put(z[i], '', d)}</b></td></tr>))(fit({r: S.s.r}, S.s.T))}<tr className="sum"><th scope="row">전 분기보다 모두</th><td><b>{put(round([S.s.T], S.s.T, dec(S.s.T))[0], '', dec(S.s.T))}</b></td></tr></tbody></table>}<p className="tno">지난 {S.n}년 {q3}분기는 전 분기보다 {up}.{S.raw.every(r => r[1] != null) && ` ${[...S.raw].reverse().map(r => `${r[0].slice(2)}년 ${pc(r[1], 0)}%`).join(', ')}.`}{S.s ? ' 해마다 뚜렷해서 계절 몫을 나눴어요.' : ''}</p></section>}
    {I?.g && !spot && <section className="why"><h3>업종 <small>{P.co[t][2]} {I.g.n}곳, YoY</small></h3><p className="tno">{I.g.up}곳이 늘고 {I.g.n - I.g.up}곳이 줄거나 그대로예요. 가운데 회사는 {pc(I.g.md)}{I.u}, {P.co[t][0]}{josa(P.co[t][0])} {pc(I.g.me)}{I.u}{I.u === '일' ? '이에요' : '예요'}. 많이 는 순서로 {I.g.rank}번째예요.{I.lost > 0 && ` 지난해 값이 0보다 작거나 빈 ${I.lost}곳은 뺐어요.`}</p></section>}
    {bl?.o && ['ni', 'nir', 'roe', 'eq'].includes(k) && <section className="why"><h3>처분과 손상 <small>주석에 적힌 큰 줄, 억 원</small></h3><table><thead><tr><th scope="col" /><th scope="col">이번</th><th scope="col">1년 전</th></tr></thead><tbody>{bl.o.map(r => <tr key={r[0]} title={r[3]}><th scope="row">{r[0]}</th><td><b>{one(r[1])}</b></td><td>{one(r[2])}</td></tr>)}</tbody></table><p className="tno">해마다 되풀이되는지는 원문을 보고 판단해 주세요. <a href={dart(bl.no)} target="_blank" rel="noopener noreferrer">보고서 열기</a></p></section>}
    {C?.[0] && <section className="why"><h3>이익과 현금 <small>최근 네 분기, 억 원</small></h3><table><thead><tr><th scope="col" /><th scope="col">{q.slice(2, 4)}.{q3}Q까지</th>{C[1] && <th scope="col">1년 전</th>}</tr></thead><tbody>{[['순이익', 'ni'], ['영업현금흐름', 'cfo'], ['순이익과 현금의 차이', 'acc'], ['매출채권이 는 몫', 'ar', 1], ['재고가 는 몫', 'inv', 1], ['감가상각과 그 밖의 것', 'rest', 1]].map(([w, x, s]) => (C[0][x] == null ? null : <tr key={x} className={s ? 'in' : ''}><th scope="row">{w}</th><td><b>{one(C[0][x])}</b></td>{C[1] && <td>{one(C[1][x])}</td>}</tr>))}{C[0].pct != null && <tr><th scope="row">차이 ÷ 평균 자산</th><td><b>{pc(C[0].pct).replace('+', '')}%</b></td>{C[1] && <td>{C[1].pct == null ? '–' : `${pc(C[1].pct).replace('+', '')}%`}</td>}</tr>}{CX[0] != null && <><tr><th scope="row">CAPEX</th><td><b>{one(CX[0])}</b></td>{C[1] && <td>{one(CX[1])}</td>}</tr><tr><th scope="row">영업현금흐름 − CAPEX</th><td><b>{one(C[0].cfo - CX[0])}</b></td>{C[1] && <td>{CX[1] == null ? '–' : one(C[1].cfo - CX[1])}</td>}</tr></>}</tbody></table><p className="tno">차이는 순이익에서 영업현금흐름을 뺀 값이고, 회계에서는 발생액이라고 불러요. 감가상각이 큰 회사는 보통 0보다 작아요.</p></section>}</>;
}
const josa = n => { const c = n.charCodeAt(n.length - 1); return c >= 0xac00 && c <= 0xd7a3 ? ((c - 0xac00) % 28 ? '은' : '는') : '는'; };
/* 같은 업종 12월 결산 회사들의 1년 전 대비 움직임 */
function peers(P, t, k, q, m, tab, D) {
  const ind = P.co[t][2], ix = P.cols.indexOf(k), L = []; let lost = 0; if (k === 'revg') return null;
  for (const c in P.co) { if (P.co[c][2] !== ind || P.co[c][4] !== '12') continue; const d = c === t ? D : tab(P, c), a = d[q]?.[k], b = agoOf(d, q)?.[k]; if (a == null) continue; if (b == null || (!m.u && b <= 0)) { lost++; continue; } L.push([c, m.u ? a - b : (a / b - 1) * 100]); }
  const g = among(L, t); return g && (ix >= 0 || m.f) ? {g, lost, u: m.u === 'pct' ? '%p' : m.u === 'day' ? '일' : '%'} : null;
}
/* 셈이 안 맞아 고치거나 비운 칸의 까닭, 연결 숫자가 따로 있는 개별 회사 */
export function Mark({P, t, q, k, of}) {
  const i = P.Q.indexOf(q), L = (P.mark?.[t] || []).filter(x => x[0] === i).flatMap(([, w, fix, cut]) => (of || [k]).map(z => [z, P.cols.indexOf(z)]).filter(([, j]) => fix.includes(j) || cut.includes(j)).map(([z]) => [P.names[z], P.why?.[w]])), S = P.sep?.[t]?.find(x => x[0] === i), W = [...new Map(L.map(x => [x[1], x[0]]))], src = (P.acct?.[t] || []).filter(x => x[0] === i && (of || [k]).includes(P.cols[x[1]])), row = P.co[t]?.[7]?.[i - P.co[t][6]], none = row ? (of || [k]).filter(z => P.cols.includes(z) && row[P.cols.indexOf(z)] == null && !L.some(x => x[0] === P.names[z])).map(z => P.names[z]) : [];
  return <>{W.map(([w, n]) => <p key={w} className="tno"><b>{n}</b> {w}</p>)}{src.map(([, j, nm, v]) => <p key={'s' + j} className="tno">보고서에는 ‘{nm.replace(/\s*\(주[^)]*\)|^[(ⅠⅡⅢIV\d]+[.)]\s*/g, '')}’ 줄에 {P.mark?.[t]?.some(x => x[0] === i && (x[1] === 21 || x[1] === 26) && x[2].includes(j)) ? '1월부터 쌓인 숫자가 ' : ''}{v}으로 적혀 있어요.</p>)}{none.length > 0 && !P.fy?.[t]?.off && !P.cur?.[t] && <p className="tno">{none.join(', ')}: 이 분기 숫자를 받은 자료와 보고서의 표에서 찾지 못해 비웠어요. 0이라는 뜻은 아니에요.{(z => z && ` 2025년 10월부터 2026년 9월까지 한 해로는 ${z}이에요.`)(q === '2026Q3' ? none.map(n => ['cfo', 'capex'].filter(x => P.names[x] === n && P.fy?.[t]?.cf?.[x] != null).map(x => `${n} ${P.fy[t].cf[x] < 0 ? '−' : ''}${Math.abs(P.fy[t].cf[x]).toLocaleString('ko-KR', {maximumFractionDigits: 0})}억 원`)).flat().join(', ') : '')}</p>}{S && ['rev', 'op', 'opm', 'assets', 'revg'].includes(k) && <p className="tno">이 표는 개별 재무제표예요. DART 주요 계정에는 같은 분기 {k === 'assets' ? `자산총계가 ${won(S[3])}` : `매출이 ${won(S[1] ?? 0)}`} 원으로 적혀 있어요(연결이 있으면 연결).</p>}</>;
}

/* 판관비를 1년 전과 바로 견줄 수 없는 때 (tools/prosga.py) */
let sgw; const loadSga = () => (sgw ??= new Promise(ok => { if (window.PROSGA) return ok(window.PROSGA); const s = document.createElement('script'); s.src = './sgam.js'; s.onload = () => ok(window.PROSGA); s.onerror = () => { sgw = null; ok(null); }; document.head.append(s); }));
export function Sga({t, q, k, of, per}) {
  const mine = (of || [k]).includes('sga'), [S, setS] = useState(window.PROSGA || null); useEffect(() => { if (!mine) return; let on = 1; loadSga().then(v => on && setS(v)); return () => { on = 0; }; }, [mine]);
  const c = S?.co?.[t]; return mine && c && (per === 'q' ? c.q?.includes(q) : q.endsWith('Q4') && c.y?.includes(q.slice(0, 4))) ? <p className="tno">{S.say}</p> : null;
}

/* 최근 1년으로 볼 때: 더한 네 분기를 그대로 보여 준다 */
export function Four({qs, D, m, k, fmt, go}) {
  if (m.bs) return <p className="tno">분기 말 숫자라 더하지 않고 마지막 분기 것을 써요.</p>; if (m.u) return null;
  return <><h3>산식</h3><p className="how">네 분기를 더한 값</p><div className="oline erw">{qs.map(q => <div key={q}><span><button type="button" onClick={() => go(k, q)}>{ql(q)}</button></span><b>{D[q]?.[k] == null ? '–' : `${fmt(D[q][k])}억 원`}</b></div>)}</div></>;
}
/* 어느 회사든 그 분기 보고서로 */
export function Files({t, qs, Q, q4}) {
  const [rc, setRc] = useState(null); useEffect(() => { let on = 1; loadRc().then(v => on && setRc(v)); return () => { on = 0; }; }, []);
  const a = rc?.[t]?.split(',') || [], L = qs.map(q => [q, a[Q.indexOf(q)]]).filter(x => x[1]); if (!L.length) return null;
  return <>{q4 && <p className="tno">4분기 숫자는 사업보고서의 1년 숫자에서 9월까지를 뺀 거예요.</p>}<ul className="vd">{L.map(([q, no]) => <li key={q}><a className="open" href={dart(no)} target="_blank" rel="noopener noreferrer">{ql(q)} 보고서 열기</a></li>)}</ul></>;
}
