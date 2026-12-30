// Pro 개요: 여섯 곳에서 확인받은 순서 그대로, 다른 회사는 읽은 자료로 채운다. 없는 칸은 비워 두지 않고 뺀다
import {Art} from './CoParts';
import {shutAt} from './nowbig';
import {shareOf, nameOf as shareName, market, NOMK} from './share';
import {SumNums} from './ProSumx';
import {SumSide} from './ProSum';
import {JbNews, One, Three} from './ProJb';
import {evEvery} from './ProEvh';
import {fx0, partOf, FactSide, FactChainSide, File, Quote, rateOf, n0, won, pc, chainPick} from './ProFact';
import {ASOF as ASOF_} from './live';

const NOW = ASOF_, ms = d => Date.UTC(+d.slice(0, 4), +d.slice(4, 6) - 1, +d.slice(6)), day = d => `${d.slice(0, 4)}.${d.slice(4, 6)}.${d.slice(6)}`;
const WHO = {org: '바깥 기관 조사', own: '회사가 추정', calc: '공시된 매출로 셈', none: '출처 안 적힘'};
const yl = h => { const m = h.match(/20(\d\d)|['’](\d\d)|(\d\d)년|(\d\d)\.\d/), g = h.match(/제? ?(\d+) ?\(?(?:당|전|전전)?\)? ?기/); const q = /([1-3]) ?분기/.exec(h), w = q ? ` ${q[1]}분기` : ''; return m ? `${m[1] || m[2] || m[3] || m[4]}년${w}` : g ? `${g[1]}기${w}` : ''; };

/* 자회사마다 표가 따로 있는 회사는 누가 샀는지 앞에 붙여요 */
const own = (r, f) => { const a = r.co || ''; return a.length <= 40 && a && (f.buy || []).some(b => (b.co || '') !== a) ? a.replace(/㈜|\(주\)|주식회사/g, '').trim() : ''; };
/* 이름이 같은 매입 품목이 여럿이면 갈라 주는 말(나라나 부문, 매입처, 쓰는 곳)을 붙여요 */
const twin = (r, B) => { const T = B.map(([x]) => x).filter(x => x.i === r.i && own(x, {buy: B.map(b => b[0])}) === own(r, {buy: B.map(b => b[0])})); if (T.length < 2) return ''; const F = [x => x.g, x => x.d, x => x.s?.[0]?.[0], x => x.use].find(k => k(r) && k(r).length <= 30 && T.filter(x => k(x) === k(r)).length === 1); return F ? F(r) : r.g && r.g.length <= 30 ? r.g : r.d || ''; };
/* 오른쪽 표에 넣을 묶음 */
export function factRows(f, ch, t, ind) {
  const RP = z => (z.no ? '3분기보고서' : `${f.y}년 사업보고서`);   // 해 이름이 없으면 어느 보고서에 적힌 값인지
  const out = [], Y = [f.y - 2, f.y - 1, f.y].map(String), T = [...(f.comp || []), ...(f.comp3 || [])].map((z, i) => ({...z, i}));
  T.filter(z => z.k === 'share' || z.k === 'own').map(z => shareOf(z, ind)).filter(Boolean).slice(0, 2).forEach(z => {
    const me = z.r.map((r, j) => [r, j]).filter(([r]) => r[0] === 'me'), ot = z.r.map((r, j) => [r, j]).filter(([r]) => r[0] !== 'me' && r[0] !== 'etc').sort((a, b) => (b[0][3][0] || 0) - (a[0][3][0] || 0)), seg = new Set(z.r.map(r => r[2])).size > 1, s0 = z.r[0]?.[2], pick = (z.k === 'share' && seg && me.length > 1 ? me.slice(0, 5) : z.k === 'share' && seg && !me.length ? ot.filter(([r]) => r[2] === s0).slice(0, 5) : z.k === 'share' ? [...me.slice(0, 2), ...ot.slice(0, 5 - Math.min(2, me.length))] : me.slice(0, 5)).sort((a, b) => (z.k === 'share' && !(seg && me.length > 1) ? (b[0][3][0] || 0) - (a[0][3][0] || 0) : 0));
    const lab = z.yl?.length ? z.yl : z.y.map(yl), good = lab.every(Boolean) && new Set(lab).size === lab.length, n = good ? Math.min(3, z.y.length) : 1;
    if (pick.length) out.push({h: '시장 점유율', s: [z.mk && !z.r.every(r => r[0] !== 'me' || shareName(r, z, t) === z.mk) && z.mk, WHO[z.who], z.no && !good && z.y[0] && !/점유[율률]|비율|M\/?S|추산/.test(z.y[0].replace(/[수송시장]*점유율$/, '')) && z.y[0], (z.no || !good) && RP(z)].filter(Boolean).join(', '), cols: good ? lab.slice(0, n).reverse() : [''], r: pick.map(([r, j]) => ({k: `c${z.i}.${z.j ? z.j[j] : j}`, t: r[0] === 'me' && z.k === 'own' ? shareName(r, z, t) : [r[1], r[2]].filter(Boolean).join(', ') || '이 회사', me: r[0] === 'me' && z.k === 'share', v: r[3].slice(0, n).reverse().map(v => (v == null ? '' : pc(v)))}))});
  });
  if (!out.length) { const z = T.find(q => q.k === 'me'); if (z) out.push({h: '시장 점유율', s: [WHO[z.who], (z.no || !z.yl?.length) && RP(z)].filter(Boolean).join(', '), cols: [z.yl?.[0] || ''], r: [{k: `c${z.i}.0`, t: market(t, z) || NOMK, v: [z.vs || pc(z.v)]}]}); }
  const say = T.find(z => z.k === 'say' && !z.pr), pr = say ? [] : T.filter(z => z.pr).flatMap(z => z.pr.map(([a, b]) => ({k: `c${z.i}.${z.n.indexOf(b)}`, t: b, v: [a]}))).filter((x, i, a) => a.findIndex(y => y.t === x.t) === i).slice(0, 5); if (pr.length) out.push({h: '회사가 적은 경쟁 제품', cols: ['제품'], r: pr}); if (say) out.push({h: '회사가 밝힌 경쟁사', cols: [''], r: say.n.slice(0, 5).map((n, j) => ({k: `c${say.i}.${j}`, t: n, v: ['']}))});
  const rev = T.find(z => z.k === 'rev'); if (rev && !say) { const lab = rev.y.map(yl); out.push({h: '회사가 견준 곳의 매출', s: rev.u, cols: [lab[0] || ''], r: rev.r.map((r, j) => [r, j]).sort((a, b) => (b[0][3][0] || 0) - (a[0][3][0] || 0)).slice(0, 5).map(([r, j]) => ({k: `c${rev.i}.${j}`, t: r[1], me: r[0] === 'me', v: [n0(r[3][0])]}))}); }
  const M = (f.make || []).map((r, i) => [r, i]).filter(([r]) => (rateOf(r, Y[2]) || r.q3) && !r.s).slice(0, 5); const YR = M.some(([r]) => r.q3) ? Y.slice(1) : Y; if (M.length) out.push({h: '공장 가동률', s: [partOf(f, 'make') && '일부만 읽음', M.some(([r]) => r.q3?.[5] || YR.some(y => rateOf(r, y)?.[1])) && '기운 글씨는 실적을 능력으로 나눠 셈한 값'].filter(Boolean).join(', '), cols: [...YR.map(y => `${y.slice(2)}년`), `${String(f.y + 1).slice(2)}년 1~9월`], more: ['prod', '제품 탭에서 모두 보기'], r: M.map(([r, i]) => ({k: `m${i}`, note: shutAt(t, r.t), t: r.t.split(' > ').slice(-2).join(', '), v: [...YR.map(y => { const v = rateOf(r, y); return v ? pc(v[0]) : ''; }), r.q3 ? pc(r.q3[0]) : ''], mk: [...YR.map(y => rateOf(r, y)?.[1]), r.q3?.[5] || 0]}))});
  const B = (f.nobig ? [] : f.buy || []).map((r, i) => [r, i]).filter(([r]) => (r.a > 0 || r.w > 0) && !/^기 ?타/.test(r.i)).sort((a, b) => (b[0].a || b[0].w) - (a[0].a || a[0].w)).slice(0, 5); if (B.length) out.push({h: '매입액이 큰 품목', s: partOf(f, 'buy') && '일부만 읽음', cols: [`${f.y}년`], more: ['prod', '제품 탭에서 모두 보기'], r: B.map(([r, i]) => ({k: `b${i}`, t: [own(r, f), twin(r, B), r.i].filter(Boolean).join(', '), v: [r.a > 0 ? won(r.a) : fx0(r.a0, r.u)]}))});
  if (ch) { const up = ch.up.slice(0, 5), dn = ch.g.flatMap(q => q[1]).filter(r => !r.old && (r.p9 == null || r.p9 >= 9.95)).slice(0, 5); if (dn.length) out.push({h: '고객사', s: (ch.g.every(q => q[1][0]?.t9 && !q[1][0].ct) ? '매출의 10%를 넘는 고객' : ch.g.some(q => q[1].some(r => r.t9 && !r.noa)) ? '1~9월에 판 금액이고, 계약이라고 적은 것은 계약 기간 전체 금액' : '금액은 계약 기간 전체 금액, %는 매출에서 차지하는 비중'), cols: [''], more: ['chain', '공급망 탭에서 모두 보기'], r: dn.map(r => ({k: `1|${r.id || r.n}`, t: r.n, v: [[r.amt, r.t9 ? r.now || r.what : r.gone ? '' : r.tag, r.nd > 1 ? `계약 ${r.nd}건 합` : r.nd === 1 && !r.t9 && r.p == null && '계약'].filter(Boolean).join(', ')]}))}); if (up.length) out.push({h: '매입처', cols: [''], more: ['chain', '공급망 탭에서 모두 보기'], r: up.map(r => ({k: `0|${r.n}`, t: r.n, v: [r.many && r.amt ? `${r.amt}, 여러 곳 합` : r.amt]}))}); }
  out.forEach(g => { if (g.cols.length > 1) { const keep = g.cols.map((_, i) => g.r.some(r => r.v[i])); g.cols = g.cols.filter((_, i) => keep[i]); g.r.forEach(r => { r.v = r.v.filter((_, i) => keep[i]); if (r.mk) r.mk = r.mk.filter((_, i) => keep[i]); }); } if (g.s?.startsWith('금액은') && !g.r.some(r => r.v[0])) g.s = ''; });
  return out;
}

/* 이름이 같은 계약이 여럿이면 상대 이름을 붙인다 */
export const deal1 = s => (s || '').replace(/^[-·*\s]*계약 ?명 ?: ?/, '').replace(/\s*[-·]\s*계약 ?(?:물품|내용|기간|금액|수량).*$/, '').trim();
const nameOf = (d, a) => { const n = deal1(d.n) || '이름을 밝히지 않은 계약'; if (d.sub) return `${d.sub}, ${n}`; return d.w && a.filter(x => x.n === d.n).length > 1 ? `${d.w}, ${n}` : n; };
function On({f, sel, setSel}) {
  const all = (f.deal || []).map((d, i) => ({...d, i})).filter(d => d.live && d.a && d.s && d.e), L = all.slice(0, 8); if (!L.length) return null;
  const y0 = Math.max(2023, Math.min(2026, ...L.map(x => +x.s.slice(0, 4)))), y1 = +L.map(x => x.e).sort().at(-1).slice(0, 4), lo = ms(`${y0}0101`), hi = ms(`${y1 + 1}0101`), X = d => (Math.min(Math.max(ms(d), lo), hi) - lo) / (hi - lo) * 100, yrs = [...Array(y1 - y0 + 1).keys()].map(n => y0 + n), step = Math.ceil(yrs.length / 5), con = L.some(x => x.k === 'con');
  return <section className="evo"><h2>진행 중인 일 <small>{con && '파란 막대는 계약 기간'}{con && L.some(x => x.k === 'inv') && ', '}{L.some(x => x.k === 'inv') && '검은 막대는 투자 기간'}. 세로줄은 오늘</small></h2>
    <div className="gx"><i>{yrs.filter((y, n) => n % step === 0).map(y => <span key={y} style={{left: `${X(`${y}0101`)}%`}}>{y}</span>)}</i></div>
    {L.map(x => <button key={x.no} type="button" aria-pressed={sel === 'd' + x.i} onClick={() => setSel('d' + x.i)}><b title={nameOf(x, L)}>{nameOf(x, L)}</b><span className="gt">{yrs.filter((y, n) => n && n % step === 0).map(y => <i key={y} style={{left: `${X(`${y}0101`)}%`}} />)}<em className={x.k === 'con' ? '' : 'bd'} style={{left: `${X(x.s)}%`, width: `${Math.max(.6, X(x.e) - X(x.s))}%`}} /><i className="td" style={{left: `${X(NOW)}%`}} /></span><span className="ge">{x.e.slice(0, 4)}년 {+x.e.slice(4, 6)}월까지</span><span className="ga">{won(x.a / 1e8)}</span></button>)}
    <p>{con && '금액은 계약한 전체 금액이라, 이미 매출로 적은 몫도 들어 있어요.'}{all.length > 8 && ` 이 밖에 ${all.length - 8}건이 더 있어요.`}{L.some(x => x.sub) && ' 앞에 회사 이름이 있는 것은 그 자회사가 맺은 계약이에요.'}</p></section>;
}

/* 개요의 끝: 이어서 볼 두 곳 */
export const Onward = ({t, tab}) => <p className="sgo sgo2"><button type="button" className="open" onClick={() => tab('ask')}>이 회사에 물을 것</button><button type="button" className="open" onClick={() => tab('ev')}>공시{evEvery(t).length > 0 && ` ${evEvery(t).length.toLocaleString('ko-KR')}건`}</button></p>;
export function GenSum({P, t, D, Q, c, f, ch, item, fmt, toNum, list, news, kpi, sel, setSel, tab}) {
  const has = c?.inv?.sec?.some(s => s.a), gs = window.PROONE?.[t]?.gs, rows = f?.r ? factRows(f, ch, t, P.co[t]?.[2]).filter(g => g.h === '고객사').map(g => (gs && g.h === '시장 점유율' ? {...g, s: [g.s, gs].filter(Boolean).join(', ')} : g)) : [], half = Math.ceil(rows.reduce((n, g) => n + g.r.length + 2, 0) / 2), L = [], R = [];
  { let n = 0; rows.forEach(g => { (n < half ? L : R).push(g); n += g.r.length + 2; }); }
  const Tab = ({g}) => <table><thead><tr><th colSpan={g.cols.some(Boolean) ? 1 : 4}>{g.h}{g.s && <small>{g.s}</small>}</th>{g.cols.some(Boolean) && g.cols.map((x, i) => <th key={i}>{x}</th>)}</tr></thead><tbody>{g.r.map(r => <tr key={r.k} className={(sel === r.k ? 'on' : '') + (r.me ? ' me' : '')} onClick={() => setSel(r.k)}><th scope="row" colSpan={g.cols.some(Boolean) ? 1 : 3}><button type="button">{r.t}</button>{r.note && <small className="shut">{r.note}</small>}</th>{r.v.map((v, i) => <td key={i} className={(i === r.v.length - 1 ? 'now' : '') + (r.mk?.[i] ? ' cal' : '')}>{v}</td>)}</tr>)}{g.more && <tr className="mr"><td colSpan="4"><button type="button" onClick={e => { e.stopPropagation(); tab(g.more[0]); }}>{g.more[1]}</button></td></tr>}</tbody></table>;
  return <>
    {c?.one && <section className="sh"><Art c={c} k={c.cats[0].items[0].art} /><div><p className="s1">{c.one}</p></div></section>}{!c?.one && <One t={t} P={P} sel={sel} setSel={setSel} />}
    <Three t={t} P={P} D={D} c={c} sel={sel} setSel={setSel} />
    {kpi.length > 2 && <section className="skpi">{kpi.map(k => <button key={k.k} type="button" aria-pressed={sel === k.k} onClick={() => (k.go ? k.go() : setSel(k.k))}><span>{k.t}</span><b>{k.now}</b><small>{k.was}</small></button>)}</section>}
    <SumNums P={P} t={t} D={D} Q={Q} item={item} fmt={fmt} toNum={toNum} note={setSel} />
    <JbNews t={t} P={P} D={D} c={c} sel={sel} setSel={setSel} />
    {/* 답이 공시 목록과 계약 막대보다 먼저 */}{has && <section className="sqw"><h2>투자자가 묻는 것</h2><ol className="sq">{c.inv.sec.filter(s => s.a).map((s, i) => <li key={s.h}><button type="button" aria-pressed={sel === 'q' + i} onClick={() => setSel('q' + i)}><b>{s.h}</b><span>{s.a}</span></button></li>)}</ol></section>}
    {f?.r && <On f={f} sel={sel} setSel={setSel} />}
    {rows.length > 0 && <div className={R.length ? 's2' : ''}><section className="sf">{L.map(g => <Tab key={g.h + g.r[0].k} g={g} />)}</section>{R.length > 0 && <section className="sf">{R.map(g => <Tab key={g.h + g.r[0].k} g={g} />)}</section>}</div>}
    {has && c.inv.rail?.length > 0 && <section className="srail">{c.inv.rail.map(([h, a]) => <div key={h}><h2>{h}</h2>{a.map(([n, , d]) => <p key={n}><b>{n}</b> {d}</p>)}</div>)}</section>}
    <Onward t={t} tab={tab} />
  </>;
}

export function GenSumSide({c, f, ch, sel, toNum, go, see, t = ''}) {
  const x = sel || '';
  if (/^q\d+$/.test(x) && c?.inv?.sec?.filter(s => s.a)[+x.slice(1)] || c?.inv?.m?.[x]) return <SumSide c={c} sel={x} toNum={toNum} />;
  if (/^[mb]\d+$/.test(x) && f?.r) return <FactSide f={f} sel={{k: x[0], i: +x.slice(1)}} go={see} />;
  if (/^[012]\|/.test(x) && ch && chainPick(ch, x)) return <FactChainSide f={f} c={ch} sel={x} go={go} see={see} />;
  const d = /^d\d+$/.test(x) && f?.deal?.[+x.slice(1)];
  if (d) return <div className="tsrc"><h2>{deal1(d.n) || '이름을 밝히지 않은 계약'}</h2><p className="big">{d.a ? won(d.a / 1e8) + ' 원' : '금액 비공개'}</p><dl className="psp">{[[d.k === 'inv' ? '종류' : '상대', d.k === 'inv' ? '시설이나 사업에 투자' : d.w || '밝히지 않음'], d.sub && ['맺은 자회사', d.sub], ['기간', d.e ? `${day(d.s)}부터 ${day(d.e)}까지` : ''], d.p && [d.k === 'inv' ? '자기자본의' : '최근 매출의', pc(d.p)], [d.fix ? '고친 공시' : '공시한 날', day(d.d)]].filter(q => q && q[1]).map(([a, b]) => <div key={a}><dt>{a}</dt><dd>{b}</dd></div>)}</dl><a className="open" href={`https://dart.fss.or.kr/dsaf001/main.do?rcpNo=${d.no}`} target="_blank" rel="noopener noreferrer">공시 원문 열기</a></div>;
  const m = x.match(/^c(\d+)\.(\d+)$/), z = m && [...(f?.comp || []), ...(f?.comp3 || [])][+m[1]];
  if (z && (z.k === 'me' || z.k === 'say' && z.n[+m[2]] || z.r?.[+m[2]])) { const r = z.r?.[+m[2]], Y = z.y || [], i0 = Math.max(0, (r?.[3] || []).findIndex(v => v != null));   // 가장 새 칸이 비면 그다음 해
    return <div className="tsrc"><h2>{z.k === 'say' ? (z.pr ? '회사가 적은 경쟁 제품' : '회사가 밝힌 경쟁사') : z.k === 'rev' ? `${r[1]} 매출` : `${r ? (z.k === 'own' && r[0] === 'me' ? shareName(r, z, t) : [r[1], r[2]].filter(Boolean).join(', ')) : market(t, z) || NOMK} 점유율`}</h2>{z.k === 'say' ? <><p className="big nm">{z.n[+m[2]]}</p>{z.pr && <p className="chw">{z.pr.filter(q => q[1] === z.n[+m[2]]).map(q => q[0]).join(', ')}</p>}</> : <p className="big">{z.k === 'rev' ? n0(r[3][0]) : r ? pc(r[3][i0] ?? 0) : z.vs || pc(z.v)}<small>{z.k === 'rev' ? z.u : z.yl?.[i0] || yl(Y[i0] || '') || (z.no ? '3분기보고서' : `${f.y}년 사업보고서`)}</small></p>}{z.mk && z.k === 'share' && <p className="chw">{z.mk} 점유율</p>}
      {(z.k === 'share' || z.k === 'own' || z.k === 'me') && <><h3>누가 조사했나</h3><p className="how">{{org: '협회나 조사 회사 같은 바깥 기관의 자료예요.', own: '회사가 스스로 추정한 숫자예요. 다른 자료와 다를 수 있어요.', calc: '공시된 매출을 견주어 셈한 숫자예요.', none: '보고서에서 출처를 찾지 못했어요. 회사가 적은 숫자로만 보세요.'}[z.who]}</p>{z.src && <p className="tno">{z.src}</p>}</>}
      {z.k === 'share' && <><h3>같은 표의 회사</h3><dl className="shr">{z.r.map((q, i) => <div key={i} className={i === +m[2] ? 'hit' : ''}><dt>{[q[1], q[2]].filter(Boolean).join(', ')}</dt><dd>{q[3][0] != null ? pc(q[3][0]) : ''}</dd></div>)}</dl></>}
      <h3>원문</h3>{z.t && <p className="tno">{z.t}</p>}<Quote q={r ? r[4] : z.q} hit={z.k === 'say' ? z.n[+m[2]] : null} />{z.no ? <a className="open" href={`https://dart.fss.or.kr/dsaf001/main.do?rcpNo=${z.no}`} target="_blank" rel="noopener noreferrer">3분기보고서 열기</a> : <File f={f} />}</div>; }
  return <div className="tsrc"><p className="tno">줄을 누르면 산식과 원문을 여기에 보여 줘요.</p>{f?.r && <File f={f} />}</div>;
}
