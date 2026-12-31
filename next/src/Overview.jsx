// 회사 개요: 회사마다 고른 칸을 고른 차례로 놓아요 (tools/invest). 아직 안 짠 회사는 있는 자료로 자리를 잡아요
import {createContext, useCallback, useContext, useEffect, useRef, useState} from 'react';
import {coHref} from './find';
import {METRIC, now, series, scale, show, quarter} from './metrics';
import {Art, Gens, Hundred, Plate} from './CoParts';

const Ctx = createContext(null);
const tidy = v => Math.abs(v) >= 10 ? Math.round(v).toLocaleString('ko-KR') : v.toLocaleString('ko-KR', {maximumFractionDigits: 1});
const neg = s => (s === '-0' ? '0' : s.replace('-', '−'));

/* 숫자 하나를 어디서나 같은 모양으로: 직접 모은 숫자(m)와 공시로 셈한 숫자(METRIC) */
export function fact(c, k) {
  const own = c.inv?.m[k];
  if (own) return {k, ...own, own: 1, peers: own.peers.map(p => ({n: p[0], t: '', now: p[1], was: p[2], why: p[3] || ''}))};
  const M = METRIC[k], rows = c.f || (c.q?.q || []).map(r => r.slice(0, 4)), v = rows.length ? now(rows, k) : null, cur = c.q?.cur || 'USD', x = c.inv?.x[k];
  if (!M || !v) return null;
  const ser = series(rows, k), sc = scale(k, ser, cur);
  return {k, t: M.t, now: show(k, v.v, cur), was: v.was == null ? '' : show(k, v.was, cur), d: x?.d || M.d, warn: x?.warn || '', calc: M.calc, q: v.q, raw: v.v,
    ser: ser.map(s => [s[0], s[1] / sc.d]), unit: sc.unit, peers: (c.vs[k] || []).map(p => ({n: p[0], t: p[1], now: p[2], was: p[3], q: p[4], why: p[5]}))};
}

/* 앞선 값 한 줄: '1년 전 136억 달러', '2025년 말 957억 달러', '1년 새 27% 증가' */
const was = f => (!f.was ? '' : /증가|감소/.test(f.was) ? (/^1년 새/.test(f.was) ? f.was : `1년 새 ${f.was}`) : `${f.wq || '1년 전'} ${f.was}`);
function Num({f, children}) {
  const {open, cur} = useContext(Ctx);
  return <button type="button" className="nb" aria-expanded={cur === f.k} aria-controls="numpanel" onClick={e => open(f, e.currentTarget)}>{children || f.now}</button>;
}

/* 지난 분기 막대. 강조는 마지막 하나, 글자는 처음 · 마지막 · 가장 높은 때와 낮은 때만 */
export function Bars({ser, unit, label, wide}) {
  const W = Math.min(wide ? 760 : 390, innerWidth - 80), H = wide ? 210 : 176, B = 24, T = 20, v = ser.map(s => s[1]), hi = Math.max(0, ...v), lo = Math.min(0, ...v), y = n => T + (hi - n) / (hi - lo || 1) * (H - T - B - (lo < 0 ? 14 : 0));
  const step = Math.min(44, W / v.length), bw = Math.max(3, Math.min(24, step - 3)), x0 = 0, end = v.length - 1, top = v.indexOf(hi), low = v.indexOf(Math.min(...v)), mark = new Set([end]);
  const far = (a, b) => Math.abs(a - b) * step > 42; if (top >= 0 && far(top, end)) mark.add(top); if (far(low, end) && (low === top || far(low, top))) mark.add(low);
  const X = i => x0 + i * step + (step - bw) / 2, span = v.length * step, short = k => `${k.slice(2, 4)}년 ${k.slice(5)}분기`;
  return (
    <svg className="qbars" viewBox={`0 0 ${Math.max(span, 200)} ${H}`} style={{maxInlineSize: Math.max(span, 200)}} role="img" aria-label={`${label}, ${quarter(ser[0][0])}부터 ${quarter(ser[end][0])}까지. 마지막 ${neg(tidy(v[end]))}${unit}`}>
      {ser.map((s, i) => <g key={s[0]}><title>{`${quarter(s[0])} ${neg(tidy(s[1]))}${unit}`}</title><rect className={i === end ? 'end' : s[1] < 0 ? 'loss' : ''} x={X(i)} width={bw} y={Math.min(y(s[1]), y(0))} height={Math.max(1, Math.abs(y(s[1]) - y(0)))} />
        {mark.has(i) && <text x={i === end ? span : Math.max(16, X(i) + bw / 2)} textAnchor={i === end ? 'end' : 'middle'} y={s[1] < 0 ? y(s[1]) + 13 : y(s[1]) - 6}>{neg(tidy(s[1]))}</text>}</g>)}
      <line x1="0" x2={span} y1={y(0)} y2={y(0)} /><text className="ax" x="0" y={H - 4}>{short(ser[0][0])}</text>{end > 2 && <text className="ax" x={span} y={H - 4} textAnchor="end">{short(ser[end][0])}</text>}
    </svg>);
}

/* 옆 칸: 누른 숫자 하나의 지난 분기, 경쟁사, 이어진 곳, 셈법과 원문 */
export function NumBody({c, f}) {
  const src = f.src || (c.q?.src === 'DART' ? ['금융감독원 전자공시에서 이 회사 공시 보기', `https://dart.fss.or.kr/dsab007/main.do?option=corp&textCrpNm=${encodeURIComponent(c.n)}`] : c.q?.cik ? ['미국 증권거래위원회에서 이 회사 공시 보기', `https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=${c.q.cik}&type=10-`] : null);
  return (<>
    <p className="bigv">{f.now}</p>
    <p className="note was">{[f.nq || (f.q && quarter(f.q)), was(f)].filter(Boolean).join(', ')}</p>
    <p>{f.d}</p>
    {f.ser?.length > 2 && <><h3>지난 분기 ({f.unit})</h3><Bars ser={f.ser} unit={f.unit} label={f.t} /></>}
    {f.peers.length > 0 && <><h3>겨루는 회사와 견주기</h3><table className="ptab"><thead><tr><th scope="col"><span className="sr">회사</span></th><th scope="col">최근 분기</th><th scope="col">1년 전</th></tr></thead><tbody>
      <tr className="me"><th scope="row">{c.n}</th><td>{f.now}</td><td>{f.was || '없음'}</td></tr>
      {f.peers.map(p => <tr key={p.n}><th scope="row">{p.t ? <a href={coHref(p.t)}>{p.n}</a> : p.n}<small>{p.why}{p.q && p.q !== f.q ? ` (${quarter(p.q)})` : ''}</small></th><td>{p.now}</td><td>{p.was || '없음'}</td></tr>)}</tbody></table></>}
    {f.warn && <><h3>잘못 읽기 쉬운 자리</h3><p>{f.warn}</p></>}
    <h3>셈법과 원문</h3><p>{f.calc}</p>{src && <p><a className="ext" href={src[1]} target="_blank" rel="noopener noreferrer">{src[0]}</a></p>}
  </>);
}
/* 넓은 화면에서는 옆에 붙어 본문을 계속 누를 수 있고, 좁은 화면에서는 아래에서 올라와 뒤를 막아요 */
export function Panel({c, f, close}) {
  const ref = useRef(null);
  useEffect(() => { const d = ref.current; if (f && !d.open) { if (matchMedia('(max-width: 60rem)').matches) d.showModal(); else d.show(); } if (!f && d.open) d.close(); if (f) { d.querySelector('.cl').focus({preventScroll: true}); } }, [f]);
  useEffect(() => { const k = e => { if (e.key === 'Escape' && f) { e.preventDefault(); close(); } }; addEventListener('keydown', k); return () => removeEventListener('keydown', k); }, [f, close]);
  return (
    <dialog ref={ref} id="numpanel" className="npan" aria-labelledby="npan-t" onCancel={e => { e.preventDefault(); close(); }} onClick={e => { if (e.target === ref.current && matchMedia('(max-width: 60rem)').matches) close(); }}>
      <header className="nph"><h2 id="npan-t">{f?.t}</h2><button type="button" className="btn cl" onClick={close}>닫기</button></header><div className="npin" key={f?.k}>{f && <NumBody c={c} f={f} />}</div>
    </dialog>);
}

const Riv = ({r}) => <ul className="riv">{r.map(([m, t, x]) => <li key={m}>{t ? <a href={coHref(t)}>{m}</a> : <b>{m}</b>}<span>{x}</span></li>)}</ul>;
const Facts = ({r}) => <dl className="facts">{r.map(([k, v], i) => <div key={k + i}><dt>{k}</dt><dd>{v}</dd></div>)}</dl>;
const Years = ({s}) => <ol className="years" style={{'--n': s.time.length <= 6 ? s.time.length : Math.min(6, Math.ceil(s.time.length / 2))}}>{s.time.map(([y, x]) => <li key={y + x}><b>{y}</b><span>{x}</span></li>)}</ol>;
const IntroSec = ({s}) => <>{s.riv.length > 0 && <Riv r={s.riv} />}{s.rows.length > 0 && <Facts r={s.rows} />}{s.time.length > 0 && <Years s={s} />}{s.p && !s.rows.length && !s.riv.length && !s.time.length && <p>{s.p}</p>}</>;
const News = ({c}) => <ul className="feed">{c.news.map((n, i) => <li key={i}><time dateTime={n.d}>{n.d}</time><b>{n.kind}</b><span>{n.t} {n.src?.[0] && <a className="ext" href={n.src[0][1]} target="_blank" rel="noopener noreferrer">원문<span className="sr"> ({n.src[0][0]}, 새 창)</span></a>}</span></li>)}</ul>;
function Goods({c, go}) {
  const pic = c.cats.filter(x => x.items.some(i => i.art !== 'none')), real = pic.filter(x => !/^사업보고서|^실적|부 실적|한 해|고유 사안|지원과 주주|와 실적/.test(x.k)), lead = real.length ? real : pic;   // 파는 것만 (실적 묶음은 제품 탭에서)
  return <ul className="pgrid">{lead.map(x => {
    const i = x.items.find(y => c.art[y.art]?.includes('x3')) || x.items.find(y => y.art !== 'none');
    return <li key={x.k}><button type="button" onClick={() => go('제품', c.cats.indexOf(x))}><Art c={c} k={i.art} /><b>{x.k}</b><span>{[...x.items].sort((a, b) => (a.art === 'none') - (b.art === 'none')).slice(0, 3).map(y => y.name).join(', ')}{x.items.length > 3 ? ` 외 ${x.items.length - 3}개` : ''}</span></button></li>;
  })}</ul>;
}
function Nums({c, ks}) {
  const fs = ks.map(k => fact(c, k)).filter(Boolean); if (!fs.length) return null;
  return (
    <div className="tblwrap"><table className="tbl ntab"><thead><tr><th scope="col"><span className="sr">숫자</span></th><th scope="col" className="num">지금</th><th scope="col" className="num">1년 전</th><th scope="col">무엇을 보여 주나</th></tr></thead>
      <tbody>{fs.map(f => <tr key={f.k}><th scope="row">{f.t}<small>{f.d.split(/(?<=요)\. /)[0].replace(/\.?$/, '')}</small></th><td className="num"><Num f={f} /></td><td className="num">{f.was || <span className="muted">–</span>}{f.wq && <small>{f.wq}</small>}</td><td className="wrap">{f.d.split(/(?<=요)\. /)[0].replace(/\.?$/, '')}</td></tr>)}</tbody></table></div>);
}
function Chart({c, b}) {
  const own = c.inv?.m[b.m], rows = c.f || (c.q?.q || []).map(r => r.slice(0, 4)), ser = own ? own.ser.slice(-b.n) : series(rows, b.m, b.n); if (ser.length < 3) return null;
  const sc = own ? {d: 1, unit: own.unit} : scale(b.m, ser, c.q?.cur || 'USD');
  return <figure className="fig"><figcaption>{b.cap}, {sc.unit}</figcaption><Bars ser={ser.map(s => [s[0], s[1] / sc.d])} unit={sc.unit} label={b.cap} wide={!b.half} /></figure>;
}
/* 크기 견주기와, 매출에서 이익까지 빼 나가는 막대 */
function HBars({b, steps}) {
  let run = 0; const seg = b.r.map(([, v,,, sum]) => { const a = steps && !sum ? run : 0; run = a + v; return [Math.min(a, run), Math.max(a, run)]; });   // 막대마다 왼쪽 끝과 오른쪽 끝. 손실은 0의 왼쪽으로
  const lo = Math.min(0, ...seg.map(x => x[0])), all = Math.max(0, ...seg.map(x => x[1])) - lo || 1;
  return (
    <figure className="fig"><figcaption>{b.cap}, {b.u}</figcaption>
      <ul className="hbars">{b.r.map(([n, v, t, w], i) => <li key={n}><span>{n}{w && <small>{w}</small>}</span><i aria-hidden="true">{lo < 0 && <s style={{insetInlineStart: `${-lo / all * 100}%`}} />}<u className={v < 0 ? 'loss' : ''} style={{insetInlineStart: `${(seg[i][0] - lo) / all * 100}%`, inlineSize: `${Math.max(0.6, (seg[i][1] - seg[i][0]) / all * 100)}%`}} /></i><b>{v < 0 && /^\d/.test(t) ? '−' : ''}{t}</b></li>)}</ul></figure>);
}
const Table = ({b}) => <div className="tblwrap"><table className="tbl wraps"><thead><tr>{b.h.map(h => <th key={h} scope="col">{h}</th>)}</tr></thead><tbody>{b.r.map((r, i) => <tr key={i}>{r.map((x, j) => j ? <td key={j} data-h={b.h[j]}>{x === '-' ? <span className="muted">–</span> : x}</td> : <th key={j} scope="row">{x}</th>)}</tr>)}</tbody></table></div>;

/* 이어진 차트 둘은 나란히 */
const pairs = b => b.reduce((a, x) => { const l = a.at(-1); if (x.k === 'chart' && l?.k === 'chart') a[a.length - 1] = [l, {...x, half: 1}]; else a.push(x); return a; }, []).map(x => Array.isArray(x) ? [{...x[0], half: 1}, x[1]] : x);

function Block({c, b, go}) {
  const won = /^\d[0-9A-Z]{5}$/.test(c.t), sec = c.intro?.sec || [];
  if (b.k === 'rows') return <Facts r={b.r} />;
  if (b.k === 'days') return <ul className="feed">{b.r.map(([d, k, x], i) => <li key={i}><time>{d}</time><b>{k}</b><span>{x}</span></li>)}</ul>;
  if (b.k === 'table') return <Table b={b} />;
  if (b.k === 'nums') return <Nums c={c} ks={b.r} />;
  if (b.k === 'chart') return <Chart c={c} b={b} />;
  if (b.k === 'bars' || b.k === 'steps') return <HBars b={b} steps={b.k === 'steps'} />;
  if (b.k === '그림') return c.fig?.[b.f] ? <div className="cofig" dangerouslySetInnerHTML={{__html: c.fig[b.f]}} /> : null;   // 우리가 미리 그려 둔 그림 (tools/figs)
  if (b.k === 'note') return <p className="note">{b.t}</p>;
  if (b.k === 'intro') { const s = sec.find(x => x.h === b.h); return s ? <IntroSec s={s} /> : null; }
  if (b.k === '제품') return <Goods c={c} go={go} />;
  if (b.k === '세대') return <Gens g={c.gen} />;
  if (b.k === '소식') return <News c={c} />;
  if (b.k === '동전') { const s = sec.find(x => x.mix.length); return s ? <Hundred s={s} won={won} /> : null; }
  if (b.k === '연혁') { const s = sec.find(x => x.time.length); return s ? <Years s={s} /> : null; }
  if (b.k === '경쟁') { const r = sec.flatMap(x => x.riv); return r.length ? <Riv r={r} /> : null; }
  return null;
}

/* 아직 따로 짜지 않은 회사: 가진 자료에 맞는 숫자를 고르고, 소개 글의 제목과 차례를 그대로 써요 */
function auto(c) {
  const v = k => fact(c, k), ok = k => v(k) != null, m = k => v(k)?.raw, has = k => c.cats.length && k, kpi = [];
  const loss = ok('op') && Math.abs(m('opm') ?? 999) > 100, burn = m('fcf4') < 0;
  if (ok('rev')) kpi.push('rev'); if (ok('opm') || loss) kpi.push(loss ? 'op' : 'opm'); if (kpi.length < 2 && ok('ni')) kpi.push('ni');
  if (burn && ok('cash')) kpi.push('fcf4', 'cash'); else { if (ok('fcf4')) kpi.push('fcf4'); kpi.push(...['inv', 'revg', 'debt', 'ni'].filter(k => ok(k) && !kpi.includes(k) && (k !== 'inv' || (m('inv') > 25 && m('inv') < 200)) && (k !== 'debt' || !['금융', '지주회사'].includes(c.cat))).slice(0, 4 - kpi.length)); }
  const S = c.intro?.sec || [], sec = [], done = new Set();
  const goods = has(c.cats.some(x => x.items.some(i => i.art !== 'none'))) && {h: '무엇을 파나', b: [{k: '제품'}]};
  const fin = c.cat === '금융'; const cash = {h: burn ? '가진 돈과 쓰는 빠르기' : '들어온 현금과 빚', b: [{k: 'nums', r: (burn ? ['cfo', 'capex', 'cash', 'ltd', 'rndp'] : ['cfo', 'capex', 'cash', 'ltd', ...(fin ? [] : ['debt'])]).filter(k => ok(k) && !kpi.includes(k))}]};
  const chart = !c.priv && {h: '분기마다 어떻게 움직였나', b: [{k: 'chart', m: loss ? 'op' : ok('opm') ? 'opm' : 'ni', n: 24, cap: loss ? '본업 이익 (분기)' : ok('opm') ? '본업 이익률 (분기)' : '순이익 (분기)'}]};
  if (S.length) { S.forEach((s, i) => { done.add(s.h); sec.push({h: s.h, b: s.mix.length ? [{k: '동전'}] : [{k: 'intro', h: s.h}], pair: !s.mix.length && !s.time.length}); if (!i && goods) sec.push(goods); if (!i && ok(chart?.b?.[0].m)) sec.push(chart); }); if (cash.b[0].r.length) sec.splice(Math.min(sec.length, 5), 0, cash); }
  else { if (c.does.length) sec.push({h: '하는 일', b: [{k: 'rows', r: c.does.filter(d => d[1])}, ...c.does.filter(d => !d[1]).map(d => ({k: 'text', t: d[0]}))]}); if (goods) sec.push(goods); if (c.money) sec.push({h: '돈은 어디서 버나', a: c.money, b: []}); if (ok(chart?.b?.[0].m)) sec.push(chart); if (cash.b[0].r.length) sec.push(cash); }
  if (c.gen?.steps?.length) sec.push({h: '', b: [{k: '세대'}]});
  if (c.news.length) sec.splice(S.length ? 3 : 2, 0, {h: '최근 일', b: [{k: '소식'}]});
  return {kpi: [...new Set(kpi)].slice(0, 4), sec, rail: []};
}

export default function Overview({c, go}) {
  const [f, setF] = useState(null), from = useRef(null);
  const L = c.inv || auto(c), top = L.kpi.map(k => fact(c, k)).filter(Boolean);
  const open = (x, el) => { if (f?.k === x.k) return shut(); from.current = el; setF(x); };
  const shut = () => { setF(null); from.current?.focus({preventScroll: true}); };
  /* 옆 칸은 스크롤을 따라와요. 화면보다 길면 끝이 보이는 데서 멈춰요 */
  const stick = useCallback(el => { if (!el) return; const o = new ResizeObserver(() => el.style.setProperty('--rt', `${Math.min(0, innerHeight - el.offsetHeight)}px`)); o.observe(el); o.observe(document.documentElement); return () => o.disconnect(); }, []);
  const riv = c.peers.slice(0, 4), rail = L.rail.length ? L.rail.map(([h, r]) => [h, r.map(([n, t, d]) => [n, t, d, /^\d[0-9A-Z]{5}$/.test(t) ? 1 : 0])]) : [[c.lab[0], c.up.slice(0, 5)], [c.lab[1], c.down.slice(0, 5)]];
  if (!rail.some(([h]) => /겨루/.test(h)) && riv.length && !L.sec.some(s => s.b.some(b => b.k === '경쟁'))) { const near = riv.filter(r => /^같은 분야/.test(r[2])), foe = riv.filter(r => !near.includes(r)); if (foe.length) rail.push(['겨루는 곳', foe]); if (near.length) rail.push(['같은 분야의 회사', near]); }
  const qs = [...new Set(top.map(x => x.q).filter(Boolean))];
  return (
    <Ctx.Provider value={{open, cur: f?.k}}>
      {top.length > 0 && <div className="kpis" style={{'--n': top.length}}>{top.map(x => <button type="button" key={x.k} className="kp" aria-expanded={f?.k === x.k} aria-controls="numpanel" onClick={e => open(x, e.currentTarget)}><span>{x.t}</span><b>{x.now}</b><small>{was(x) || x.nq || '1년 전 숫자 없음'}</small></button>)}</div>}
      {top.length > 0 && <p className="note kn">{c.priv ? '비상장 회사라 매출과 이익을 공개하지 않아요. 정부 기록과 거래하는 회사의 자료에서 확인한 숫자예요. 숫자를 누르면 뜻과 원문이 열려요.' : <>{qs.length ? `${quarter(qs.sort().at(-1))} 숫자예요. 분기는 달력 기준으로 맞췄어요. ` : ''}{c.q?.rs ? `1년 전 값은 회사가 올해 기준으로 다시 적은 값이에요. ` : ''}숫자를 누르면 지난 분기와 겨루는 회사, 원문이 열려요.</>}</p>}
      <div className="cols">
        <div className="mainc ov">
          {!c.inv && c.intro && <p className="colead">{c.intro.sum}</p>}
          {L.sec.map((s, i) => s.h === '' ? <Block key={i} c={c} b={s.b[0]} go={go} /> : (
            <section key={s.h} className={s.b.some(b => b.k === '제품') ? 'band' : ''}><h2>{s.h}</h2>{s.a && <p className="ans">{s.a}</p>}
              {pairs(s.b).map((b, j) => Array.isArray(b) ? <div key={j} className="figs">{b.map((x, n) => <Block key={n} c={c} b={x} go={go} />)}</div> : b.k === 'text' ? <p key={j}>{b.t}</p> : <Block key={j} c={c} b={b} go={go} />)}</section>))}
        </div>
        <aside className="rail" ref={stick}>{rail.filter(x => x[1].length).map(([h, r]) => <div key={h}><h2>{h}</h2><ul className="plates open">{r.map(Plate)}</ul></div>)}</aside>
      </div>
      <Panel c={c} f={f} close={shut} />
    </Ctx.Provider>);
}
