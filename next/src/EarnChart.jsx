// 분기 매출, 영업이익, 이익률. 실적 탭에서만 불러와요 (Apache ECharts)
import {useEffect, useRef, useState} from 'react';

let lib;
const load = () => (lib ||= new Promise((ok, no) => { if (window.NomonChart) return ok(window.NomonChart); const s = document.createElement('script'); s.src = 'lib/chart.js'; s.onload = () => ok(window.NomonChart); s.onerror = () => { lib = null; no(); }; document.head.append(s); }));

/* 색은 앱의 토큰을 그대로. ECharts가 oklch를 읽지 못해 rgb로 바꿔요 */
const cv = document.createElement('canvas').getContext('2d', {willReadFrequently: true});
const rgb = n => { cv.fillStyle = getComputedStyle(document.documentElement).getPropertyValue(n); cv.fillRect(0, 0, 1, 1); const [r, g, b] = cv.getImageData(0, 0, 1, 1).data; return `rgb(${r},${g},${b})`; };
const num = (v, d) => (v < 0 ? '−' : '') + Math.abs(v).toLocaleString('ko-KR', {minimumFractionDigits: d, maximumFractionDigits: d});

export default function EarnChart({rows, div, unit, cur, name}) {
  const box = useRef(null), ch = useRef(null), last = rows.length - 1, [sel, setSel] = useState(last), [w, setW] = useState(0);
  const i = Math.min(sel, last), r = rows[i], y = rows[i - 4], K = rows.some(x => x[2] != null) ? 2 : 3, L = K === 2 ? '영업이익' : '순이익', hasOp = rows.some(x => x[K] != null);
  const mar = x => (x && x[1] > 0 && x[K] != null ? x[K] / x[1] * 100 : null), M = rows.map(mar), hasM = M.some(v => v != null && Math.abs(v) <= 100) && M.every(v => v == null || Math.abs(v) <= 100);
  useEffect(() => { setSel(rows.length - 1); }, [rows.length]);
  useEffect(() => {
    let c, ro, off = false;
    load().then(E => {
      if (off) return;
      c = ch.current = E.init(box.current, null, {renderer: 'svg'}); setW(box.current.clientWidth);
      ro = new ResizeObserver(() => { c.resize(); setW(box.current.clientWidth); }); ro.observe(box.current);
      c.on('updateAxisPointer', e => { const v = e.axesInfo?.[0]?.value; if (v != null) setSel(v); });
      c.on('globalout', () => setSel(-1));
    }, () => setW(-1));
    return () => { off = true; ro?.disconnect(); c?.dispose(); };
  }, []);
  useEffect(() => { if (sel < 0) setSel(last); }, [sel, last]);
  useEffect(() => {
    if (w <= 0) return;
    const C = {ink: rgb('--color-ink'), ink2: rgb('--color-ink-2'), mut: rgb('--color-muted'), rule: rgb('--color-rule'), wash: rgb('--color-accent-wash'), acc: rgb('--color-accent'), g1: rgb('--color-glyph-1'), g2: rgb('--color-glyph-2'), g3: rgb('--color-glyph-3'), g4: rgb('--color-glyph-4')};
    const font = getComputedStyle(document.body).fontFamily, tx = {color: C.mut, fontSize: 14, fontFamily: font}, top = 34, h1 = hasM ? 230 : 300, t2 = top + h1 + 46, n = rows.length;
    const every = Math.max(1, Math.ceil(n * 74 / (w - 60) / 4)), lab = (v, k) => { const q = v.slice(5); const yr = q === '1' || k === 0; return n <= 13 ? (w > 620 ? q + '분기' : n < 6 ? q + '분기' : '') + (yr && (q === '1' || w > 620 || n < 6) ? (w > 620 || n < 6 ? '\n' : '') + v.slice(0, 4) + '년' : '') : q === '1' ? v.slice(0, 4) + '년' : ''; };
    const x = (g, show) => ({type: 'category', gridIndex: g, data: rows.map(a => a[0].replace('Q', ' ')), axisTick: {show: false}, axisLine: {onZero: true, lineStyle: {color: C.ink2}}, axisLabel: {show, ...tx, interval: 0, hideOverlap: true, margin: 12, lineHeight: 20, formatter: (v, k) => (n > 13 && v.endsWith('1') && (+v.slice(0, 4) - +rows[0][0].slice(0, 4)) % every ? '' : lab(v, k))}, axisPointer: {type: 'shadow', shadowStyle: {color: C.wash, opacity: 1}, label: {show: false}, z: -1}});
    const Y = (g, u) => ({type: 'value', gridIndex: g, splitNumber: g ? 2 : 4, name: u, nameLocation: 'end', nameGap: 14, nameTextStyle: {...tx, align: 'left', padding: [0, 0, 0, -52]}, axisLabel: {...tx, formatter: v => num(v, Number.isInteger(v) ? 0 : 1) + (g ? '%' : '')}, splitLine: {lineStyle: {color: C.rule}}});
    ch.current.setOption({
      animation: false, textStyle: {fontFamily: font}, axisPointer: {link: [{xAxisIndex: 'all'}], show: true, triggerOn: 'mousemove|click'},
      grid: [{left: 56, right: 4, top, height: h1}, ...(hasM ? [{left: 56, right: 4, top: t2, height: 92}] : [])],
      xAxis: [x(0, !hasM), ...(hasM ? [x(1, true)] : [])], yAxis: [Y(0, `${unit} ${cur}`), ...(hasM ? [Y(1, `${L}률`)] : [])],
      series: [
        {type: 'bar', barWidth: '64%', silent: true, emphasis: {disabled: true}, data: rows.map(a => (a[1] == null ? '-' : a[1] / div)), itemStyle: {color: p => (p.dataIndex === i ? C.g3 : p.dataIndex === i - 4 ? C.g2 : C.g1)}},
        ...(hasOp ? [{type: 'bar', barWidth: '64%', barGap: '-100%', silent: true, emphasis: {disabled: true}, data: rows.map(a => (a[K] == null ? '-' : a[K] / div)), itemStyle: {color: p => (p.dataIndex === i ? C.acc : p.dataIndex === i - 4 ? C.g4 : C.g3)}}] : []),
        ...(hasM ? [{type: 'line', xAxisIndex: 1, yAxisIndex: 1, silent: true, emphasis: {disabled: true}, data: M.map((v, k) => ({value: v ?? '-', symbolSize: k === i ? 9 : k === i - 4 ? 7 : 0, itemStyle: {color: k === i ? C.acc : C.g4}})), symbol: 'circle', showAllSymbol: true, lineStyle: {color: C.acc, width: 2}}] : [])],
    }, true);
  }, [rows, div, unit, cur, i, hasOp, hasM, w, K, L]);
  const a = v => (v == null ? '—' : num(v / div, Math.abs(v / div) >= 1000 ? 0 : 1)), up = y?.[1] > 0 && r[1] != null ? (r[1] / y[1] - 1) * 100 : null;
  const key = e => { const d = {ArrowLeft: -1, ArrowRight: 1}[e.key]; if (d) { e.preventDefault(); setSel(Math.max(0, Math.min(last, i + d))); } };
  if (w < 0) return null;
  return (
    <figure className="ech">
      <figcaption>
        <p className="q" aria-live="polite">{r[0].slice(0, 4)}년 {r[0].slice(5)}분기</p>
        <p className="k0"><span>매출</span><b>{a(r[1])}<small>{unit} {cur}</small></b><em>{up == null ? '1년 전 값 없음' : `1년 전 ${a(y[1])}, ${up > 0 ? '+' : ''}${num(up, 1)}%`}</em></p>
        {hasOp && <p className="k1"><span>{L}</span><b>{a(r[K])}<small>{unit} {cur}</small></b><em>{y ? `1년 전 ${a(y[K])}` : '1년 전 값 없음'}</em></p>}
        {hasM && <p className="k2"><span>{L}률</span><b>{mar(r) == null ? '—' : num(mar(r), 1) + '%'}</b><em>{mar(y) == null ? '1년 전 값 없음' : `1년 전 ${num(mar(y), 1)}%`}</em></p>}
      </figcaption>
      <div ref={box} className="ecb" style={{blockSize: hasM ? 456 : 390}} role="img" tabIndex={0} onKeyDown={key} aria-label={`${name} 분기 매출과 ${L} 그래프. 왼쪽, 오른쪽 화살표로 분기를 옮겨요. 같은 숫자가 아래 표에 있어요.`} />
      <p className="note">가장 짙은 막대는 고른 분기, 그다음 짙은 막대는 1년 전 같은 분기예요. 그래프에 마우스를 올리거나 누르면 분기가 바뀌어요.</p>
    </figure>);
}
