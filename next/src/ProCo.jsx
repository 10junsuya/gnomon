// Pro 회사 작업 화면 (시안). 왼쪽 회사 목록, 가운데 분기 숫자, 오른쪽 셈법과 원문이 한 화면에서 같이 움직인다
import {useState, useEffect, useMemo, useRef} from 'react';
import demo from './prodemo.json';
import {ProdMid, ProdSide} from './ProProd';
import './proco.css';

const loadCo = t => new Promise(ok => { const s = document.createElement('script'); s.src = `./co/${t}.js`; s.onload = () => ok(window.NOMON?.[t]); s.onerror = () => ok(null); document.head.append(s); });
const load = () => new Promise((ok, no) => { if (window.PROKR) return ok(window.PROKR); const s = document.createElement('script'); s.src = './prokr.js'; s.onload = () => ok(window.PROKR); s.onerror = no; document.head.append(s); });
const div = (a, b) => (a == null || !b ? null : a / b);
/* k 칸, t 이름, u 단위(won 억 원, pct, day), how 셈법, sub 들여쓰기 */
const ROWS = [
  ['손익'], {k: 'rev', t: '매출'}, {k: 'revg', t: '1년 전보다', sub: 1, u: 'pct', of: ['rev'], how: '(이번 매출 − 1년 전 매출) ÷ 1년 전 매출', f: (r, y) => (y?.rev > 0 && r.rev != null ? (r.rev / y.rev - 1) * 100 : null)},
  {k: 'cogs', t: '매출원가'}, {k: 'gp', t: '매출총이익'}, {k: 'sga', t: '판매비와관리비'}, {k: 'op', t: '영업이익'}, {k: 'opm', t: '영업이익률', sub: 1, u: 'pct', of: ['op', 'rev'], how: '영업이익 ÷ 매출', f: r => { const v = div(r.op, r.rev); return v == null ? null : v * 100; }}, {k: 'ni', t: '순이익'},
  ['재고와 외상'], {k: 'inv', t: '재고자산', bs: 1}, {k: 'invd', t: '재고 일수', sub: 1, u: 'day', of: ['inv', 'cogs'], how: '재고자산 ÷ 석 달 매출원가 × 91일', f: r => (r.cogs > 0 && r.inv != null ? r.inv / r.cogs * 91 : null)}, {k: 'ar', t: '매출채권', bs: 1}, {k: 'ard', t: '외상 일수', sub: 1, u: 'day', of: ['ar', 'rev'], how: '매출채권 ÷ 석 달 매출 × 91일', f: r => (r.rev > 0 && r.ar != null ? r.ar / r.rev * 91 : null)},
  ['현금과 투자'], {k: 'cfo', t: '영업현금흐름'}, {k: 'capex', t: '설비투자'}, {k: 'fcf', t: '쓰고 남은 현금', of: ['cfo', 'capex'], how: '영업현금흐름 − 설비투자', f: r => (r.cfo != null && r.capex != null ? r.cfo - r.capex : null)}, {k: 'cash', t: '가진 현금', bs: 1},
  ['재무 상태'], {k: 'assets', t: '자산총계', bs: 1}, {k: 'liab', t: '부채총계', bs: 1}, {k: 'eq', t: '자본총계', bs: 1}, {k: 'debt', t: '부채비율', sub: 1, u: 'pct', of: ['liab', 'eq'], how: '부채총계 ÷ 자본총계', f: r => { const v = div(r.liab, r.eq); return v == null ? null : v * 100; }}];
const ITEMS = ROWS.filter(r => !Array.isArray(r)), BY = Object.fromEntries(ITEMS.map(r => [r.k, r]));
/* 항목을 부르는 말: 긴 말부터 */
const WORDS = [...ITEMS.map(m => [m.t.replace(/\s/g, ''), m.k]), ['재고', 'inv'], ['성장률', 'revg'], ['현금', 'cash'], ['부채', 'liab'], ['이익률', 'opm']].sort((a, b) => b[0].length - a[0].length);
const paren = (v, s) => (v < 0 ? `(${s})` : s);
const fmt = (v, u) => v == null ? '–' : u === 'pct' ? paren(v, Math.abs(v).toFixed(1)) : u === 'day' ? (v > 999 ? '999 넘음' : v.toFixed(0)) : paren(v, Math.abs(v) >= 10 ? Math.round(Math.abs(v)).toLocaleString('ko-KR') : Math.abs(v).toFixed(1));
const UNIT = {pct: '%', day: '일'}, qn = q => `${q.slice(2, 4)}.${q.slice(5)}Q`, ql = q => `${q.slice(0, 4)}년 ${q.slice(5)}분기`;
const dart = no => `https://dart.fss.or.kr/dsaf001/main.do?rcpNo=${no}`, day = d => `${d.slice(2, 4)}.${d.slice(4, 6)}.${d.slice(6)}`;
const FILE = {'2026Q3': ['20261116001915', '분기보고서 (2026.09)'], '2025Q3': ['20261116001915', '분기보고서 (2026.09)의 1년 전 칸'], '2025Q4': ['20261116001915', '분기보고서 (2026.09)의 지난해 말 칸']};

function table(P, t) {
  const c = P.co[t], out = {};
  c[7].forEach((r, i) => { const o = {calc: r?.[17] || 0}; P.cols.forEach((k, j) => { o[k] = r ? r[j] : null; }); out[P.Q[c[6] + i]] = o; });
  Object.keys(out).forEach(q => { const y = out[`${+q.slice(0, 4) - 1}${q.slice(4)}`]; ITEMS.forEach(m => { if (m.f) out[q][m.k] = m.f(out[q], y); }); });
  return out;
}

function Chart({Q, sets, u, at, onAt}) {
  const W = 860, H = 168, L = 4, R = 124, T = 12, B = 20, all = sets.flatMap(s => Q.map(q => s.d[q]?.[s.k])).filter(v => v != null);
  if (!all.length) return <p className="tnone">이 항목은 공시에 없어요.</p>;
  let lo = Math.min(...all), hi = Math.max(...all); if (lo > 0 && lo / hi < 0.6) lo = 0; if (hi < 0) hi = 0; const pad = (hi - lo || 1) * 0.08; hi += pad; if (lo !== 0) lo -= pad;
  const x = i => L + i * (W - L - R) / (Q.length - 1), y = v => T + (hi - v) / (hi - lo) * (H - T - B);
  const ends = sets.map((s, n) => { const i = Q.findLastIndex(q => s.d[q]?.[s.k] != null); return {n, i, v: s.d[Q[i]]?.[s.k], y: y(s.d[Q[i]]?.[s.k])}; }).sort((a, b) => a.y - b.y); ends.forEach((e, i) => { if (i && e.y - ends[i - 1].y < 15) e.y = ends[i - 1].y + 15; });
  return (
    <svg className="tchart" viewBox={`0 0 ${W} ${H}`} role="img" aria-label={sets.map(s => s.n).join(', ')}>
      {[hi - pad, (hi + lo) / 2].map((v, i) => <g key={i}><line x1={L} x2={W - R} y1={y(v)} y2={y(v)} className="gl" /><text x={L} y={y(v) - 4} className="gt hl">{fmt(v, u)}{UNIT[u] || ''}</text></g>)}
      <line x1={L} x2={W - R} y1={H - B} y2={H - B} className="ax" />
      <line x1={x(Q.indexOf(at))} x2={x(Q.indexOf(at))} y1={T} y2={H - B} className="cur" />
      {sets.map((s, n) => { let d = '', pen = false; Q.forEach((q, i) => { const v = s.d[q]?.[s.k]; if (v == null) pen = false; else { d += `${pen ? 'L' : 'M'}${x(i).toFixed(1)} ${y(v).toFixed(1)}`; pen = true; } }); return <path key={s.t} d={d} className={'ln l' + n} />; })}
      {sets[0].d[at]?.[sets[0].k] != null && <circle cx={x(Q.indexOf(at))} cy={y(sets[0].d[at][sets[0].k])} r="4" className="pt" />}
      {ends.map(e => <text key={e.n} x={W - R + 8} y={e.y + 4} className={'nm l' + e.n}>{sets[e.n].n} <tspan>{fmt(e.v, u)}{UNIT[u] || ''}</tspan></text>)}
      {Q.map((q, i) => q.endsWith('1') && <text key={q} x={x(i)} y={H - 5} className="gt">{q.slice(0, 4)}</text>)}
      {Q.map((q, i) => <rect key={q} x={x(i) - (W - L - R) / Q.length / 2} y="0" width={(W - L - R) / Q.length} height={H} fill="transparent" onClick={() => onAt(q)} />)}
    </svg>);
}

function Line({f}) {   // 원문의 그 줄: 찾은 칸만 짚어 준다
  return <div className="oline"><p>{f[3]}</p><div><b>{f[0]}</b>{f[1].map((c, i) => (i === f[2] ? <mark key={i}>{c}</mark> : <span key={i}>{c}</span>))}</div></div>;
}

export default function ProCo() {
  const [P, setP] = useState(null), [t, setT] = useState('009150'), [k, setK] = useState('invd'), [q, setQ] = useState('2026Q3'), [over, setOver] = useState([]), [w, setW] = useState(''), [mode, setMode] = useState('won'), [side, setSide] = useState('src'); const [C, setC] = useState(null), [tab, setTab] = useState(new URLSearchParams(location.search).get('v') || 'num'), [sel, setSel] = useState({k: 'use', i: 1, p: {}}); const box = useRef(null), inp = useRef(null);
  useEffect(() => { load().then(setP); }, []);
  useEffect(() => { let on = true; setC(null); loadCo(t).then(c => on && setC(c)); return () => { on = false; }; }, [t]);
  const D = useMemo(() => (P ? table(P, t) : null), [P, t]);
  /* 회사 찾기 결과: 전자부품, 재고 일수 세 분기 연속 늘어난 곳 */
  const hits = useMemo(() => { if (!P) return []; const g = P.co[t][2], out = []; Object.keys(P.co).forEach(c => { if (P.co[c][2] !== '전자부품') return; const d = table(P, c), a = ['2025Q4', '2026Q1', '2026Q2', '2026Q3'].map(x => d[x]?.invd); if (a.every(v => v != null) && a[0] < a[1] && a[1] < a[2] && a[2] < a[3] && a[3] < 400 && d['2026Q3'].rev > 300) out.push({c, n: P.co[c][0], a, r: d['2026Q3'].rev}); }); return out.sort((a, b) => b.r - a.r).slice(0, 14); }, [P]);
  const find = useMemo(() => { const s = w.trim().toLowerCase(); if (!P || !s) return []; const flat = s.replace(/\s/g, ''), word = WORDS.find(([x]) => flat.length > x.length && flat.endsWith(x)), name = word ? flat.slice(0, -word[0].length) : flat; return Object.entries(P.co).filter(([c, v]) => v[0].replace(/\s/g, '').toLowerCase().includes(name) || c.startsWith(name)).sort((a, b) => a[1][0].length - b[1][0].length).slice(0, 7).map(([c, v]) => ({c, n: v[0], k: word?.[1], w: word && BY[word[1]].t})); }, [w, P]);
  if (!P) return <div className="term"><p className="tnone">숫자를 불러오는 중이에요</p></div>;
  const c = P.co[t], Q = P.Q.slice(0, P.Q.indexOf('2026Q3') + 1), show = Q.slice(-12), m = BY[k], cell = D[q] || {}, prev = Q[Q.indexOf(q) - 1], ago = `${+q.slice(0, 4) - 1}${q.slice(4)}`;
  const go = code => { setT(code); setW(''); setOver(o => o.filter(x => x !== code)); };
  const val = (r, mm) => { const v = r?.[mm.k]; if (mode === 'won' || mm.u || v == null) return [v, mm.u]; const b = mm.bs ? r.assets : r.rev; return [b > 0 ? v / b * 100 : null, 'pct']; };
  const key = e => {
    const i = ITEMS.findIndex(x => x.k === k), j = show.indexOf(q), mv = {ArrowDown: () => setK(ITEMS[Math.min(i + 1, ITEMS.length - 1)].k), ArrowUp: () => setK(ITEMS[Math.max(i - 1, 0)].k), ArrowLeft: () => setQ(show[Math.max(j - 1, 0)]), ArrowRight: () => setQ(show[Math.min(j + 1, show.length - 1)])}[e.key];
    if (mv) { e.preventDefault(); mv(); }
  };
  const mine = t === '009150', parts = m.of || [k], calc = i => (cell.calc >> P.cols.indexOf(i)) & 1;
  const csv = () => { const s = '\ufeff' + [['항목', ...Q.map(ql)], ...ITEMS.map(x => [x.t, ...Q.map(y => D[y]?.[x.k] ?? '')])].map(r => r.map(v => `"${v}"`).join(',')).join('\n'); const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([s], {type: 'text/csv'})); a.download = `노몬-${c[0]}.csv`; a.click(); };
  return (
    <div className="term">
      <header className="tbar">
        <a href="?" className="tw">GNOMON <b>Pro</b></a>
        <div className="tcmd"><input ref={inp} value={w} onChange={e => setW(e.target.value)} onKeyDown={e => { if (e.key === 'Enter' && find[0]) { go(find[0].c); if (find[0].k) setK(find[0].k); box.current?.focus(); } if (e.key === 'Escape') setW(''); }} placeholder="회사와 항목을 이어서 쓰기 (예: 삼성전기 재고 일수)" aria-label="회사와 항목 찾기" />
          {find.length > 0 && <ul>{find.map(f => <li key={f.c}><button type="button" onMouseDown={() => { go(f.c); if (f.k) setK(f.k); }}><b>{f.n}</b><span>{f.w || f.c}</span></button></li>)}</ul>}</div>
        <nav aria-label="Pro 메뉴">{['오늘', '회사 찾기', '비교', '산업'].map(n => <a key={n} href="#" aria-current={n === '회사 찾기' ? 'page' : undefined}>{n}</a>)}</nav><span className="tfold">첫 폴더</span>
      </header>
      <div className="tco"><h1>{c[0]}</h1><span>{t}</span><span>{c[1]}</span><span>{c[2]}</span><span>{c[3]} 기준</span><span>{c[4]}월 결산</span>
        <div className="tnav" role="tablist" aria-label="회사 화면">{[['sum', '개요'], ['prod', '제품'], ['num', '숫자'], ['chain', '거래 상대'], ['vs', '비교']].map(([a, n]) => <button key={a} type="button" role="tab" aria-selected={tab === a} disabled={!['prod', 'num'].includes(a)} onClick={() => setTab(a)}>{n}</button>)}</div>
        {tab === 'num' && <div className="tseg" role="group" aria-label="보는 법">{[['won', '금액'], ['pct', '비율로']].map(([a, n]) => <button key={a} type="button" aria-pressed={mode === a} onClick={() => setMode(a)}>{n}</button>)}</div>}<button type="button" className="tlink" onClick={csv}>엑셀로 받기</button></div>
      <div className="tgrid">
        <aside className="tleft" aria-label="찾은 회사"><h2>전자부품, 재고 일수가 세 분기 내리 늘어난 곳</h2><p>{hits.length}곳, 매출이 큰 순서</p>
          <ul>{hits.map(h => <li key={h.c} aria-current={h.c === t}><button type="button" onClick={() => go(h.c)}><b>{h.n}</b><span>{h.a.map(v => v.toFixed(0)).join(' ')}</span></button><button type="button" className="ov" aria-pressed={over.includes(h.c)} aria-label={`${h.n} 차트에 겹치기`} disabled={h.c === t} onClick={() => setOver(o => (o.includes(h.c) ? o.filter(x => x !== h.c) : [...o.slice(-2), h.c]))}>{over.includes(h.c) ? '−' : '+'}</button></li>)}</ul></aside>
        <main className="tmid" tabIndex={0} ref={box} onKeyDown={key} aria-label="분기 숫자. 화살표로 움직여요">
          {tab === 'prod' ? (mine && C ? <ProdMid c={C} sel={sel} setSel={v => { setSel(v); setSide('src'); }} /> : <p className="tnone">시안에는 삼성전기의 제품만 넣었어요.</p>) : <>
          <div className="tch"><h2>{m.t}{UNIT[m.u] ? ` (${UNIT[m.u]})` : ' (억 원)'}</h2><Chart Q={Q} u={m.u} at={q} onAt={setQ} sets={[{t, n: c[0], k, d: D}, ...over.map(o => ({t: o, n: P.co[o][0], k, d: table(P, o)}))]} /></div>
          <table className="tt"><thead><tr><th>{mode === 'won' ? '억 원' : '매출이나 자산에 견준 %'}</th>{show.map(x => <th key={x} className={x === q ? 'on' : ''}>{qn(x)}</th>)}</tr></thead>
            <tbody>{ROWS.map(r => (Array.isArray(r) ? <tr key={r[0]} className="grp"><th colSpan={13}>{r[0]}</th></tr>
              : <tr key={r.k} className={(r.k === k ? 'on ' : '') + (r.sub ? 'sub' : '')}><th scope="row"><button type="button" onClick={() => setK(r.k)}>{r.t}</button></th>{show.map(x => { const [v, u] = val(D[x], r); return <td key={x} className={(r.k === k && x === q ? 'cell' : '') + (v < 0 ? ' neg' : '')} onClick={() => { setK(r.k); setQ(x); setSide('src'); }}>{fmt(v, u)}{v != null && UNIT[u] === '%' ? '%' : ''}</td>; })}</tr>))}</tbody></table>
          </>}
        </main>
        <aside className="tright">
          <div className="ttab" role="tablist">{[['src', tab === 'prod' && sel.k === 'item' ? '제품 설명' : '셈법과 원문'], ['ev', '회사에 생긴 일']].map(([a, n]) => <button key={a} type="button" role="tab" aria-selected={side === a} onClick={() => setSide(a)}>{n}</button>)}</div>
          {side === 'src' && tab === 'prod' ? (mine && C && <ProdSide c={C} sel={sel} />) : side === 'src' ? <div className="tsrc">
            <h2>{m.t}, {ql(q)}</h2><p className="big">{fmt(cell[k], m.u)}<small>{UNIT[m.u] || '억 원'}</small></p>
            <dl><dt>앞 분기</dt><dd>{fmt(D[prev]?.[k], m.u)}{UNIT[m.u] || ''}</dd><dt>1년 전</dt><dd>{fmt(D[ago]?.[k], m.u)}{UNIT[m.u] || ''}</dd></dl>
            {m.how && <><h3>셈법</h3><p className="how">{m.how}</p><p className="how num">{k === 'invd' ? `${fmt(cell.inv)} ÷ ${fmt(cell.cogs)} × 91` : k === 'ard' ? `${fmt(cell.ar)} ÷ ${fmt(cell.rev)} × 91` : k === 'fcf' ? `${fmt(cell.cfo)} − ${fmt(cell.capex)}` : k === 'revg' ? `(${fmt(cell.rev)} − ${fmt(D[ago]?.rev)}) ÷ ${fmt(D[ago]?.rev)}` : `${fmt(cell[m.of[0]])} ÷ ${fmt(cell[m.of[1]])}`}</p></>}
            <h3>{m.how ? '들어간 숫자의 원문' : '원문'}</h3>
            {parts.map(p => { const f = mine && demo.lines[`${p}|${q}`]; return f ? <Line key={p} f={f} /> : <p key={p} className="tno"><b>{BY[p].t}</b> {calc(p) ? '누적 숫자에서 앞 분기까지를 뺀 계산값이에요.' : '이 분기의 원문 줄은 시안에 아직 잇지 않았어요.'}</p>; })}
            {mine && FILE[q] && <a className="open" href={dart(FILE[q][0])} target="_blank" rel="noopener noreferrer">{FILE[q][1]} 열기</a>}
          </div> : <ol className="tev">{mine ? demo.ev.slice(0, 22).map(e => <li key={e[1]}><time>{day(e[0])}</time><a href={dart(e[1])} target="_blank" rel="noopener noreferrer">{e[2].replace(/\(공정공시\)|\(종속회사의주요경영사항\)/g, '')}</a></li>) : <li><span>시안에는 삼성전기만 넣었어요.</span></li>}</ol>}
        </aside>
      </div>
      <footer className="tfoot"><span>화살표로 칸 이동</span><span>숫자를 누르면 셈법과 원문</span><span>＋ 로 다른 회사 겹치기</span><span className="r">금융감독원 전자공시, {P.asof.slice(0, 10)} 기준</span></footer>
    </div>);
}
