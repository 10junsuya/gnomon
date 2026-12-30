// 회사 개요 (시안 나, 2026-12-28): 파는 것과 빚은 표로, 까닭은 한 문장으로, 큰일은 셋. 셈과 고르기는 over2.js
// 개요에서 뺀 것의 자리: '이번 분기에 달라진 것'(판관비 속, 이익을 나눈 셈, 자산과 빚) → 재무 탭 아래(NumMore), 큰 숫자와 점유율 → 제품 탭 아래(ProdMore), 투자자가 묻는 것 → 실적 발표 준비의 '노몬이 답을 찾아 둔 것'(ProAsk.jsx 의 askList 가 전부터 모두 담는다)
import {useEffect, useState} from 'react';
import {Art} from './CoParts';
import {WHOLE} from './whole';
import {useNews, topOf, JbNews} from './ProJb';
import {loadBelow} from './ProNumx';
import {gap, ROWS, Spark, SumNews} from './ProSumx';
import {useFile, evEvery, evFind} from './ProEvh';
import {FactSide} from './ProFact';
import {factRows} from './ProSumGen';
import {vsPlace} from './ProVs';
import {rawOf} from './evline';
import {agoOf, noNum, fySay, eqSay} from './prowas';
import {intro} from './prodelta';
import {overOf} from './live';
import {MIX, FACTS} from './prosum';
import COS from './procos.json';
import REIT9 from './reit9.json' with {type: 'json'};
import {goods, owes, whyOf, onceSay, onceRows, hardOf, yearEv, yearMore, daysOf, LQ, finOf} from './over2';
import './proover2.css';

const dart = no => `https://dart.fss.or.kr/dsaf001/main.do?rcpNo=${no}`, neg = (v, s) => (v < 0 ? `−${s}` : s), money = v => { const a = Math.abs(v), n = Math.round(a), j = Math.floor(n / 1e4), r = n % 1e4; return neg(v, a < .05 ? '0억' : a < 10 ? `${a.toFixed(1)}억` : `${j ? `${j.toLocaleString('ko-KR')}조` : ''}${j && r ? ' ' : ''}${r || !j ? `${r.toLocaleString('ko-KR')}억` : ''}`); };
/* 한 표의 단위: 10조 원이 넘는 줄이 있으면 '원'으로 적고 조와 억을 붙인다 */
const unitOf = L => L.some(v => Math.abs(v || 0) >= 1e5), cell = (v, jo, dp, u) => { if (v == null) return '–'; const a = Math.abs(v), s = u ? `${a >= 1000 ? Math.round(a).toLocaleString('ko-KR') : a.toFixed(u === 'pct2' ? 2 : 1)}%` : jo ? (a >= 1e4 ? `${(a / 1e4).toFixed(dp)}조` : `${Math.round(a).toLocaleString('ko-KR')}억`) : a >= 10 ? Math.round(a).toLocaleString('ko-KR') : a < .05 ? '0' : a.toFixed(1); return neg(/[1-9]/.test(s) ? v : 0, s); };
const qn = q => `${q.slice(2, 4)}.${q.slice(5)}Q`;

/* 받을 파일 넷이 다 와야 그린다. 줄이 하나씩 끼어들지 않게 */
function useAll(t, P, D, c) {
  const [B, setB] = useState(() => window.BELOW || null), bm = useFile('bm', 'PROBM', t), Z = useNews(t, P, D, c); useEffect(() => { let on = 1; if (!B) loadBelow().then(b => on && setB(b || {co: {}})); return () => { on = 0; }; }, [B]);
  return Z && B && bm ? {Z, B, bm: window.PROBM?.[t]} : null;
}
const Rows = ({r, sel, pick}) => r.map(x => <tr key={x.id + x.t} className={sel === x.id ? 'on' : ''} onClick={() => pick(x.id)}><th scope="row"><button type="button" aria-pressed={sel === x.id}>{x.t}</button>{x.g && <small>{x.g}</small>}</th>{x.v.map((v, i) => <td key={i} className={i === x.v.length - 1 ? 'b' : ''}>{v}</td>)}</tr>);
const One = ({id, sel, pick, cls = '', children}) => <button type="button" className={cls} aria-pressed={sel === id} onClick={() => pick(id)}>{children}</button>;

/* 결산이 잦은 리츠는 석 달로 나눈 숫자가 없어, 보고서에 적힌 기간 그대로 */
const mon = z => { const [a, b] = z.split('~').map(x => x.split('.')); return `${a[0].slice(2)}년 ${+a[1]}월~${a[0] === b[0] ? '' : `${b[0].slice(2)}년 `}${+b[1]}월`; };
function Quarter({P, t, D, Q, item, sel, pick}) {
  const r = D[LQ], y = agoOf(D, LQ), q12 = Q.slice(-12), fin = finOf(P, t), RT = REIT9[t]?.r, special = ROWS[t]?.filter(k => !['invd', 'debt', 'cash'].includes(k)).slice(0, 6);
  const L = noNum(P, t) || !r ? [] : (special || (fin ? ['rev', 'op', 'ni', 'roe'] : ['rev', 'op', 'opm', 'ni', 'fcf'])).map(k => item(t, k)).filter(m => m && r[m.k] != null);
  if (!L.some(m => ['rev', 'op', 'ni'].includes(m.k))) return RT ? <section className="g7 two lone"><section><h2>보고서에 적힌 기간 그대로 <small>억 원</small></h2><table><thead><tr><th scope="col">기간</th><th scope="col">영업수익</th><th scope="col">영업이익</th><th scope="col">순이익</th></tr></thead><tbody>{RT.map(([z, a, b, c]) => <tr key={z} onClick={() => pick('n:rev')}><th scope="row">{mon(z)}</th>{[a, b, c].map((v, i) => <td key={i}>{cell(v)}</td>)}</tr>)}</tbody></table><p>결산을 1년에 두 번이나 네 번 하는 회사라 1년 전 같은 때와 견주지 않았어요.</p></section></section>
    : <section className="g7 g7e sn"><h2>3분기, 1년 전과 견주면</h2><p>{noNum(P, t) || (r ? '이번 분기의 매출과 이익을 보고서에서 읽지 못해 비웠어요.' : fySay(P, t) || '받은 자료에 2026년 3분기 숫자가 없어요.')}</p></section>;
  const jo = unitOf(L.filter(m => !m.u).flatMap(m => [r[m.k], y?.[m.k]])), D1 = m => { const a = r[m.k], b = y?.[m.k]; return !m.u && a != null && b != null && Math.abs(b) < 1 && Math.abs(a) >= Math.abs(b) * 10 ? '거의 0에서' : gap(m, a, b)?.s || '–'; }, u = m => (m.u ? m.u : '');
  return <section className="sn g7 qt"><h2>3분기, 1년 전과 견주면 <small>{jo ? '원' : '억 원'}</small></h2><table><colgroup><col className="n0" /><col className="n1" /><col /><col /><col /><col className="n5" /></colgroup><thead><tr><th scope="col">항목</th><th scope="col">{qn(q12[0])}부터 12개 분기</th><th scope="col">25.3Q</th><th scope="col">26.3Q</th><th scope="col">YoY</th><th scope="col">업종 내 순서</th></tr></thead>
    <tbody>{L.map(m => { const v = r[m.k], pl = vsPlace(P, t, m.k), id = `n:${m.k}`; return <tr key={m.k} className={sel === id ? 'on' : ''} onClick={() => pick(id)}><th scope="row"><button type="button" aria-pressed={sel === id}>{m.ft || m.t}</button></th><td className="sp"><Spark v={q12.map(q => D[q]?.[m.k] ?? null)} line={!!m.u} /></td><td>{cell(y?.[m.k], jo, 2, u(m))}</td><td className={`b${v < 0 ? ' neg' : ''}`}>{cell(v, jo, 2, u(m))}</td><td>{D1(m)}</td><td title={pl ? `${pl.g} ${pl.n}곳 가운데 값이 큰 쪽에서 ${pl.i}번째` : undefined}>{pl ? `${pl.i}/${pl.n}` : '–'}</td></tr>; })}</tbody></table></section>;
}

export function Over2({P, t, D, Q, c, f, item, kind, sel, setSel: pick, tab}) {
  const A = useAll(t, P, D, c), on = useFile('one', 'PROONE', t), wh = useFile('whole', 'PROWHOLE', t, WHOLE.has(t)) && window.PROWHOLE?.[t]; if (!A || !on || !D) return <p className="tnone">불러오는 중이에요.</p>;
  const {Z, B, bm} = A, {G, X} = Z, r = D[LQ], y = agoOf(D, LQ), g = goods(P, t, f), w = owes(P, t, D, bm), ind = kind || P.co[t][2], sub = [ind && ind !== '기타' ? `${ind}${/업종|회사$/.test(ind) ? '' : ' 업종'}` : '', g?.note].filter(Boolean).join(', ');
  const [s, nn] = topOf(Z, P, t, D), why = whyOf(s, G, r, y), all = G.flatMap(q => q.a), to = /^영업/.test(why) ? all.find(x => /opw$/.test(x.id)) || all.find(x => /op$/.test(x.id)) : (nn && ['item', 'fx', 'grp'].includes(nn.k) ? all.find(x => (nn.k === 'fx' ? /nif$/ : /nis$/).test(x.id)) : null) || all.find(x => /niw$/.test(x.id)), whyId = to ? `j:${to.id}` : /^영업/.test(why) ? 'n:op' : 'n:ni';
  const none = !r || noNum(P, t) || ['rev', 'op', 'ni'].every(k => r[k] == null), hard = none ? null : hardOf(P, t, D), bl = B.q === LQ ? B.co?.[t] : null, once = none || r.ni == null ? null : onceSay(bl?.o, bl?.b, globalThis.PROJB?.[t]?.niw, r.ni, t, +P.co[t][4] || 12), ev = X ? yearEv(P, t, X) : [], more = X ? yearMore(P, t, X) : 0, day = X ? daysOf(P, t, X) : [];
  /* 그림은 첫 제품의 것. 돈을 다루는 회사는 그림이 회사 전체로 읽혀 엉뚱해지므로 싣지 않음 */const i0 = c?.cats?.[0]?.items?.[0], pic = i0?.art && i0.art !== 'none' && c.art?.[i0.art] && !/금융|은행|보험|증권|카드|지주|투자/.test(`${c.cat || ''} ${ind || ''}`) ? i0 : null;
  const o0 = g ? null : intro(P, t, window.PROONE?.[t]), o1 = c?.one && !/%/.test(o0?.s || '') || /^\S+(?: \S+)? 업종이에요\.$/.test(o0?.s || '') ? null : o0, jw = w && unitOf(w.r.filter(x => !x.u).flatMap(x => [x.a, x.b])), n = evEvery(t).length;
  return <>
    {wh?.svg ? <section className="whole"><p className="s1">{c.one}</p><div className="wg"><div dangerouslySetInnerHTML={{__html: wh.svg}} /><div className="wl">{wh.rows.map(([y, r]) => <div key={y} style={{top: `${y}%`}}>{r.map(([n, v, hot]) => <span key={n} className={hot ? 'on' : undefined}>{n} <b>{v}</b></span>)}</div>)}</div></div><p className="wn">{wh.note} <a href={wh.src[1]} target="_blank" rel="noreferrer">{wh.src[0]}</a></p></section> : c?.one && (pic ? <section className="sh"><figure><Art c={c} k={pic.art} /><figcaption>{pic.name}</figcaption></figure><div><p className="s1">{c.one}</p></div></section> : <section className="sh nop"><p className="s1">{c.one}</p></section>)}
    {(g || o1 || w) && <div className={`g7 two${(g || o1) && w ? '' : ' lone'}`}>
      {g ? <section><h2>{g.h} <small>{sub}</small></h2><table><thead><tr><th scope="col">{g.first}</th>{!g.pct && <th scope="col">{g.col}</th>}<th scope="col">비중</th></tr></thead><tbody><Rows sel={sel} pick={pick} r={g.r.map(x => ({id: x.id, t: x.n, g: x.g, v: [...(g.pct ? [] : [money(x.a)]), cell(x.p, 0, 1, 'pct')]}))} /></tbody></table></section>
        : o1 && <section><h2>무엇을 팔아 버나</h2><p>{o1.s}</p></section>}
      {w && <section><h2>{w.h} <small>{jw ? '원' : '억 원'}{!g && !o1 && sub && `, ${sub}`}</small></h2><table><thead><tr><th scope="col">항목</th>{w.two && <th scope="col">{w.was}</th>}<th scope="col">{w.now}</th></tr></thead><tbody><Rows sel={sel} pick={pick} r={w.r.map(x => ({id: x.id, t: x.t, g: x.g, v: [...(w.two ? [cell(x.b, jw, 1, x.u)] : []), `${x.least ? '적어도 ' : ''}${cell(x.a, jw, 1, x.u)}`]}))} /></tbody></table>{r?.debt == null && eqSay(r) && <p>{eqSay(r).replace('셈하지 않아요', '부채비율은 셈하지 않았어요')}.</p>}</section>}
    </div>}
    <Quarter P={P} t={t} D={D} Q={Q} item={item} sel={sel} pick={pick} />
    {(hard || why || once) && <section className="jb top3 g7 g7n" aria-label="까닭">
      {hard && <div><h3>견줄 때</h3><ul><li><One id={hard.id} sel={sel} pick={pick}>{hard.s}</One></li></ul></div>}
      {why && <div><h3>가장 큰 까닭</h3><ul><li><One id={whyId} sel={sel} pick={pick}>{why}</One></li></ul></div>}
      {once && <div><h3>한 번뿐인 돈</h3><ul><li><One id="o:once" cls="st" sel={sel} pick={pick}><b>{once[0]}</b><span>{once[1]}</span></One></li></ul></div>}</section>}
    <section className="jb top3 g7 g7n" aria-label="큰일과 날짜">
      <div><h3>올해 큰일</h3><ul>{ev.length ? ev.map(x => <li key={x.id}><One id={x.id} cls="er" sel={sel} pick={pick}><time>{x.d}</time><span>{x.t}{x.s && <small>{x.s}</small>}</span><b>{x.a}</b></One></li>) : <li><p>{X?.length ? '올해 낸 공시에서 크게 볼 일은 찾지 못했어요.' : '받아 둔 공시 목록에 이 회사의 주요 공시가 없어요.'}</p></li>}{more > 0 && <li><p>이만큼 큰 일이 {more}건 더 있어요. <button type="button" className="open" onClick={() => tab('ev')}>공시 탭에서 모두 보기</button></p></li>}</ul></div>
      {day.length > 0 && <div><h3>다가오는 날</h3><ul>{day.map(x => <li key={x.id + x.d}><One id={x.id} cls="er" sel={sel} pick={pick}><time>{x.d}</time><span>{x.t}{x.s && <small>{x.s}</small>}</span><b>{x.a}</b></One></li>)}</ul></div>}</section>
    <p className="sgo sgo2"><button type="button" className="open" onClick={() => tab('ask')}>이 회사에 물을 것</button><button type="button" className="open" onClick={() => tab('prod')}>제품</button><button type="button" className="open" onClick={() => tab('num')}>재무</button><button type="button" className="open" onClick={() => tab('ev')}>공시{n > 0 && ` ${n.toLocaleString('ko-KR')}건`}</button></p>
  </>;
}
/* 화살표로 줄 옮기기: 누른 줄의 위아래 */
export function overStep(key) {
  const d = {ArrowDown: 1, ArrowUp: -1}[key]; if (!d) return false; const L = [...document.querySelectorAll('.tmid :is(.g7 tbody tr button, .g7 li button)')], i = L.findIndex(e => e.getAttribute('aria-pressed') === 'true'), e = L[i < 0 ? (d > 0 ? 0 : L.length - 1) : Math.min(L.length - 1, Math.max(0, i + d))]; if (!e) return false; e.click(); setTimeout(() => e.scrollIntoView({block: 'nearest'}), 0); return true;
}

/* ── 오른쪽 ── */
const Ev = ({x, t, openEv}) => { const i = x.i || evFind(t, x.no), o = overOf(x.no), a = i ? rawOf(i).slice(0, 6) : []; return <div className="tsrc aks"><h2>{i?.t || '큰 공시'}</h2><p className="pone">{x.s}</p>{o?.s && !x.s.includes(o.s) && <p className="pone">{o.s}</p>}{a.length > 0 && <div className="oline erw">{a.map(([k, v]) => <div key={k} className={String(v).length > 60 ? 'long' : ''}><span>{k}</span><b>{v}</b></div>)}</div>}{x.no && <><a className="open" href={dart(x.no)} target="_blank" rel="noopener noreferrer">공시 원문 열기</a>{i && <button type="button" className="open" onClick={() => openEv(i.no)}>공시 탭에서 보기</button>}</>}<p className="tno">올해 낸 공시 가운데 셋이에요. 상장이나 회사의 존속에 걸린 일을 먼저 보고, 나머지는 계약이면 최근 한 해 매출, 그 밖에는 9월 말 자기자본에 견준 비율이 큰 순서로 골랐어요. 비율이 10%를 넘는데 자리가 없어 못 적은 것은 몇 건인지 적었어요.</p></div>; };
export function Over2Side({P, t, D, f, sel, jb, num, openEv, toNum}) {
  const X = evEvery(t), k = String(sel || ''), m = /^g:([wvs]):([\d,]+)$/.exec(k), Def = <div className="tsrc"><p className="tno">줄을 누르면 산식과 원문을 여기에 보여 줘요.</p>{f?.r && <a className="open" href={dart(f.r)} target="_blank" rel="noopener noreferrer">{f.y}년 사업보고서 열기</a>}</div>;
  if (/^j:/.test(k)) return jb; if (/^n:/.test(k)) return D?.[LQ] ? num : Def;
  if (m && f) return m[2].split(',').slice(0, 6).map(i => <FactSide key={i} dec={P.co[t][4] === '12'} f={f} sel={{k: m[1], i: +i}} />);
  if (k === 'o:once') { const b = window.BELOW?.q === LQ ? window.BELOW.co?.[t] : null, L = onceRows(b?.o, b?.b); return <div className="tsrc aks"><h2>한 번뿐인 돈</h2><p className="pone">회사나 땅을 판 손익, 자산의 값을 깎은 손실, 소송이나 과징금처럼 해마다 있지는 않은 돈이에요.</p>{L.length > 0 && <><h3>찾은 줄<small>석 달, 억 원</small></h3><table><thead><tr><th /><td>1년 전</td><td>26.3Q</td></tr></thead><tbody>{L.map(r => <tr key={r[0]}><th scope="row">{r[0]}</th><td>{cell(r[2])}</td><td><b>{cell(r[1])}</b></td></tr>)}</tbody></table></>}<p className="tno">분기보고서의 주석 표에서 찾아요. 표의 줄을 더해 손익계산서와 맞고 그런 항목이 없을 때만 ‘없음’이라고 해요. 그 표로 가리지 못하면 기타수익과 기타비용 주석의 석 달 칸, 현금흐름표의 조정 줄에서 찾아요. 그래도 모르면 ‘확인 못 함’이에요.{L.length > 0 && ' 해마다 되풀이되는지는 원문을 보고 판단해 주세요.'}</p>{b?.no && <a className="open" href={dart(b.no)} target="_blank" rel="noopener noreferrer">2026년 3분기 보고서 열기</a>}<button type="button" className="open" onClick={() => toNum('ni')}>재무 탭에서 순이익 보기</button></div>; }
  if (k === 'o:hard') { const h = hardOf(P, t, D); return h ? <div className="tsrc aks"><h2>1년 전과 견줄 때</h2><p className="pone">{h.all || h.s}</p><button type="button" className="open" onClick={() => toNum('rev')}>재무 탭에서 보기</button></div> : Def; }
  if (/^e:/.test(k)) { const x = yearEv(P, t, X).find(z => z.id === k); return x ? <Ev x={x.x} t={t} openEv={openEv} /> : Def; }
  if (/^d:/.test(k)) { const x = daysOf(P, t, X).find(z => z.id === k), i = x && (x.x?.i || evFind(t, x.no)), a = i ? rawOf(i).slice(0, 6) : []; return x ? <div className="tsrc aks"><h2>{x.t}</h2><p className="big">{x.d}</p>{x.s && <p className="pone">{x.s}{x.a && `, ${x.a} 원`}</p>}{a.length > 0 && <div className="oline erw">{a.map(([p, v]) => <div key={p} className={String(v).length > 60 ? 'long' : ''}><span>{p}</span><b>{v}</b></div>)}</div>}{x.no && <><a className="open" href={dart(x.no)} target="_blank" rel="noopener noreferrer">공시 원문 열기</a>{i && <button type="button" className="open" onClick={() => openEv(i.no)}>공시 탭에서 보기</button>}</>}<p className="tno">공시에 적힌 예정일이에요. 바뀌면 고친 공시가 나와요.</p></div> : Def; }
  return Def;
}

/* ── 개요에서 옮겨 온 것 ── */
/* 재무 탭의 표 아래 */
export const NumMore = ({P, t, D, c, sel, setSel, news, go}) => <>{D[LQ] && <JbNews t={t} P={P} D={D} c={c} sel={sel} setSel={setSel} />}{news?.length > 0 && <SumNews list={news} go={go} />}</>;
/* 손으로 쓴 회사의 큰 숫자, 점유율, 메모: 제품 탭 아래 */
const factsOf = (c, t) => (t === '009150' ? {mix: MIX, facts: FACTS} : COS[t] ? {mix: COS[t].mix, facts: COS[t].facts} : null);
export function ProdMore({c, f, t, P, kpi, sel, setSel}) {
  const z = factsOf(c, t), rows = !z && f?.r ? factRows(f, null, t, P.co[t]?.[2]).filter(g => /점유율|경쟁|견준/.test(g.h)) : [], rail = c?.inv?.rail, half = Math.ceil(rows.length / 2);
  const T1 = ({g, wide}) => <table><thead><tr><th colSpan={wide ? 1 : 4}>{g.h}{g.s && <small>{g.s}</small>}</th>{wide && g.cols.map((x, i) => <th key={i}>{x}</th>)}</tr></thead><tbody>{g.r.map(r => <tr key={r.k} className={(sel === r.k ? 'on' : '') + (r.me ? ' me' : '')} onClick={() => setSel(r.k)}><th scope="row" colSpan={wide ? 1 : 3}><button type="button">{r.t}</button></th>{r.v.map((v, i) => <td key={i} className={i === r.v.length - 1 ? 'now' : ''}>{v}</td>)}</tr>)}</tbody></table>, W = g => (g.cols || []).some(Boolean);
  if (!kpi.length && !z && !rows.length && !rail?.length) return null;
  return <div className="g7m">{kpi.length > 2 && <section className="skpi">{kpi.map(k => <button key={k.k} type="button" aria-pressed={sel === k.k} onClick={() => (k.go ? k.go() : setSel(k.k))}><span>{k.t}</span><b>{k.now}</b><small>{k.was}</small></button>)}</section>}
    {z && <section className="sh g7x"><div className="mix">{z.mix.map(([n, a], i) => <button key={n} type="button" aria-pressed={sel === `mix${i}`} onClick={() => setSel(`mix${i}`)}><b>{n}</b><span className="mbar">{a.map(([x, v], j) => <span key={x} className={`m${j}`} title={`${x} ${v}%`} style={{width: `${v}%`}}>{v > x.length * 2.2 + 6 && <><em>{x}</em> {v.toFixed(0)}%</>}</span>)}</span></button>)}</div></section>}
    {z && <div className="s2">{[z.facts.filter((_, i) => i % 2 === 0), z.facts.filter((_, i) => i % 2)].map((L, i) => <section key={i} className="sf">{L.map(g => <T1 key={g.h} g={g} wide={!!g.cols} />)}</section>)}</div>}
    {rows.length > 0 && <div className={rows.length > 1 ? 's2' : ''}>{[rows.slice(0, half), rows.slice(half)].filter(L => L.length).map((L, i) => <section key={i} className="sf">{L.map(g => <T1 key={g.h + g.r[0].k} g={g} wide={W(g)} />)}</section>)}</div>}
    {rail?.length > 0 && <section className="srail">{rail.map(([h, a]) => <div key={h}><h2>{h}</h2>{a.map(([n, , d]) => <p key={n}><b>{n}</b> {d}</p>)}</div>)}</section>}
  </div>;
}
