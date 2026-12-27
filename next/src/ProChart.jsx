// Pro 차트: 아래 표의 분기 칸과 세로줄을 맞춘다. 위 칸은 고른 항목, 아래 칸은 그 숫자를 움직인 값. 축은 칸마다 하나
import {useState, useRef, useLayoutEffect} from 'react';
import {agoOf} from './prowas';

const H = 184, T = 20, MH = 112, SY = 146, SH = 34, U = {pct: '%', pct2: '%', day: '일', yr: '년'};
const ticks = (lo, hi, n) => { const raw = (hi - lo || Math.abs(hi) || 1) / n, p = 10 ** Math.floor(Math.log10(raw)), s = [1, 2, 2.5, 5, 10].map(v => v * p).find(v => v >= raw), a = []; for (let v = Math.floor(lo / s + 1e-9) * s; v < hi + s * 0.999; v += s) a.push(+v.toFixed(8)); return a; };
const short = (v, u) => (u ? `${+v.toFixed(u === 'pct2' ? 2 : 1)}${U[u]}` : v.toLocaleString('ko-KR').replace('-', '−'));
const ql = q => `${q.slice(0, 4)}년 ${q.slice(5)}분기`;

export default function ProChart({ctl, Q, sets, m, sub, at, onAt, fmt, tableRef, marks = {}, all, setAll, lab, pn, fix, cut, n = 12}) {
  const [hov, setHov] = useState(null), [g, setG] = useState(null), box = useRef(null);
  useLayoutEffect(() => {
    const read = () => { const o = box.current?.getBoundingClientRect(), th = [...(tableRef.current?.querySelectorAll('thead th') || [])].slice(1); if (o && th.length) setG({w: o.width, c: th.map(e => { const r = e.getBoundingClientRect(); return [r.left - o.left, r.width]; })}); };
    read(); const ro = new ResizeObserver(read); ro.observe(box.current); document.fonts?.ready.then(read); return () => ro.disconnect();
  }, [tableRef, m.k, n]);
  const qs = all ? Q : Q.slice(-n), cur = hov && qs.includes(hov) ? hov : qs.includes(at) ? at : qs.at(-1), ci = qs.indexOf(cur), u = m.u, one = sets.length === 1;
  const get = (s, q) => s.d[q]?.[m.k] ?? null, vals = sets.flatMap(s => qs.map(q => get(s, q))).filter(v => v != null);
  const y0 = q => `${+q.slice(0, 4) - 1}${q.slice(4)}`, d0 = sets[0].d, pq = Q[Q.indexOf(cur) - 1], v = get(sets[0], cur);
  const gap = (o, w = d0[o]) => { const b = w?.[m.k]; if (v == null || b == null) return '–'; if (u) { const x = v - b, r = Math.abs(x).toFixed(u === 'day' ? 0 : u === 'pct2' ? 2 : 1); return `${+r === 0 ? '' : x > 0 ? '+' : '−'}${r}${U[u] === '%' ? '%p' : U[u]}`; } if (b <= 0) return '–'; const x = (v / b - 1) * 100; return `${x >= 0 ? '+' : '−'}${Math.abs(x).toFixed(1)}%`; };
  const head = (
    <div className="chd"><h2>{m.t}{!u && <small>억 원</small>}</h2><span className="cq">{(lab || ql)(cur)}</span>
      {sets.map((s, n) => <span key={s.t} className="cs">{!one && <i className={'l' + n} />}{!one && s.n} <b>{fmt(get(s, cur), u)}{get(s, cur) != null && U[u]}</b></span>)}
      {one && <><span className="cs">{pn || 'QoQ'} <b>{cut && pq === cut ? '–' : gap(pq)}</b></span><span className="cs">YoY <b>{gap(y0(cur), agoOf(d0, cur) || null)}</b></span></>}
      {!fix && !ctl && <span className="crange" role="group" aria-label="기간">{[[false, '3년'], [true, `${Q[0].slice(0, 4)}년부터`]].map(([a, n]) => <button key={n} type="button" aria-pressed={all === a} onClick={() => setAll(a)}>{n}</button>)}</span>}</div>);
  let svg = null;
  if (g && vals.length && (all || g.c.length >= qs.length)) {
    const L = g.c[0][0], R = g.w, bw = all ? (R - L) / qs.length : 0, X = i => Math.round(all ? L + bw * (i + 0.5) : g.c[i][0] + g.c[i][1] / 2) + 0.5, cw = all ? bw : g.c[0][1], col = one && !u && (!m.bs || m.dt != null);
    let lo = Math.min(...vals), hi = Math.max(...vals); if (col || lo < 0) { lo = Math.min(0, lo); hi = Math.max(0, hi); }
    const tk = ticks(lo, hi, 3), a = tk[0], b = tk.at(-1), Y = z => T + (b - z) / (b - a) * MH, bar = Math.min(26, Math.round(cw * 0.42));
    const avg = one && u && vals.length > 7 ? vals.reduce((x, z) => x + z, 0) / vals.length : null;
    const off = a => Math.min(...a.map(q => get(sets[0], q)).filter(z => z != null).map(z => Math.abs(Y(z) - Y(avg))), 99), avl = avg != null && (ci >= qs.length - 2 || off(qs.slice(0, 2)) > off(qs.slice(-2)));// 평균 글자는 선과 먼 쪽에. 그 자리에서 선이 평균보다 위면 글자는 아래에
    const avS = avg == null ? [] : (avl ? qs.slice(0, 2) : qs.slice(-2)).map(q => get(sets[0], q)).filter(z => z != null), avu = avg != null && Y(avg) > T + 16 && (Y(avg) + 16 > SY - 8 || avS.reduce((n, z) => n + z, 0) / (avS.length || 1) <= avg);
    const sv = qs.map(q => d0[q]?.[sub.k] ?? null), sn = sv.filter(z => z != null), slo = Math.min(0, ...sn), shi = Math.max(0, ...sn), SYv = z => SY + (shi - z) / (shi - slo || 1) * SH, near = z => v != null && Math.abs(Y(z) - Y(v)) < 17, tg = v == null ? '' : `${fmt(v, u)}${U[u] || ''}`, tw = Math.max(50, [...tg].reduce((n, c) => n + (/\d/.test(c) ? 8.5 : /[,.]/.test(c) ? 4.4 : /[()−]/.test(c) ? 6.5 : 13.5), 0) + 9);
    const rect = (i, y1, y2, c) => <rect key={i} x={X(i) - 0.5 - bar / 2} width={bar} y={Math.min(y1, y2)} height={Math.max(1, Math.abs(y1 - y2))} className={c + (i === ci ? ' on' : '')} />;
    svg = (
      <svg className="pch" width={R} height={H} role="img" aria-label={`${sets.map(s => s.n).join(', ')} ${m.t}`} onMouseLeave={() => setHov(null)}>
        <rect x={X(ci) - cw / 2} width={cw} y="0" height={H} className="band" />
        {qs.map((q, i) => i > 0 && q.endsWith('1') && <line key={q} x1={Math.round(X(i) - cw / 2) + 0.5} x2={Math.round(X(i) - cw / 2) + 0.5} y1="0" y2={H} className="yr" />)}
        {cut && qs.includes(cut) && qs.indexOf(cut) < qs.length - 1 && (x => <g className="wcut"><line x1={x} x2={x} y1="0" y2={SY - 8} /><text x={x + 5} y="12">다시 적은 뒤</text></g>)(Math.round(X(qs.indexOf(cut)) + cw / 2) + 0.5)}
        {tk.map(z => <g key={z}><line x1={L} x2={R} y1={Math.round(Y(z)) + 0.5} y2={Math.round(Y(z)) + 0.5} className={z === 0 ? 'zero' : 'gl'} />{!near(z) && <text x={L - 8} y={Y(z) + 4} className="ax">{short(z, u)}</text>}</g>)}
        {avg != null && <><line x1={L} x2={R} y1={Math.round(Y(avg)) + 0.5} y2={Math.round(Y(avg)) + 0.5} className="avg" /><text x={avl ? L + 6 : R - 6} style={avl ? {textAnchor: 'start'} : undefined} y={Y(avg) + (avu ? -5 : 13)} className="avt">평균 {fmt(avg, u)}{U[u]}</text></>}
        {col ? qs.map((q, i) => { const z = get(sets[0], q); return z != null && rect(i, Y(z), Y(0), z < 0 ? 'cb neg' : 'cb'); })
          : [...sets.keys()].reverse().map(n => { const s = sets[n]; let d = '', pen = false; qs.forEach((q, i) => { const z = get(s, q); if (z == null) pen = false; else { d += `${pen ? 'L' : 'M'}${X(i)} ${Y(z).toFixed(1)}`; pen = true; } }); return <g key={s.t} className={'s l' + n}><path d={d} />{qs.map((q, i) => get(s, q) != null && (i === ci || !all) && <circle key={q} cx={X(i)} cy={Y(get(s, q))} r={i === ci ? 4 : 2} className={i === ci ? 'on' : ''} />)}</g>; })}
        {v != null && <g><rect x={L - 4 - tw} width={tw} y={Y(v) - 8.5} height="17" className="tag" /><text x={L - 8} y={Y(v) + 4} className="tagt">{tg}</text></g>}
        <line x1="0" x2={R} y1={SY - 7.5} y2={SY - 7.5} className="cut" />
        <text x="16" y={SY + 12} className="sn">{one ? sub.t : `${sets[0].n} ${sub.t}`}</text><text x="16" y={SY + 28} className="sv">{fmt(d0[cur]?.[sub.k] ?? null, sub.u)}{d0[cur]?.[sub.k] != null && (U[sub.u] || (Math.abs(d0[cur][sub.k]) >= 1e6 ? ' 원' : '억 원'))}</text>
        {sv.map((z, i) => z != null && rect(i, SYv(z), SYv(0), z < 0 ? 'sb neg' : 'sb'))}
        {all && qs.map((q, i) => (i === 0 || q.endsWith('1')) && <text key={q} x={X(i) - cw / 2 + 5} y={T + 4} className="yt">{q.slice(0, 4)}</text>)}
        {qs.map((q, i) => marks[q] && <text key={q} x={X(i)} y="13" className={'mk' + (i === ci ? ' on' : '')}>공시 {marks[q]}</text>)}
        {qs.map((q, i) => <rect key={q} x={X(i) - cw / 2} width={cw} y="0" height={H} fill="transparent" onMouseEnter={() => setHov(q)} onClick={() => onAt(q)} />)}
      </svg>);
  }
  return <div className="tch" ref={box}>{head}{svg || (vals.length ? <div style={{height: H}} /> : <p className="tnone">이 항목은 공시에 없어요.</p>)}</div>;
}
