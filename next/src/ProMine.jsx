// 실적 발표 준비, 내 숫자. 공시하기 전 숫자를 표 안에서 바로 넣는다. 넣은 값은 이 브라우저에만 남고 밖으로 보내지 않는다
import {useState} from 'react';
import {back} from './proask';
import {XlOpen, XlRead} from './ProXl';
import {useStore, save, failed} from './prostore';
import {SaveWarn} from './ProKeep';
import {saveXlsx} from './proxlout';
import {opWhy, mineSheet} from './promine.js';
import {old4} from './scope.js';
import './promine.css';
export const MQ = '2026Q4';
const KEY = 'gnomon-mine';
const ROW = [['손익'], ['rev', '매출', 1], ['cogs', '매출원가', 1], ['sga', '판매비와관리비', 1], ['op', '영업이익', 1], ['ni', '순이익', 1], ['현금흐름'], ['cfo', '영업현금흐름', 1], ['capex', '설비투자', 1], ['분기 말'], ['cash', '가진 현금'], ['inv', '재고자산'], ['ar', '매출채권'], ['liab', '부채총계'], ['eq', '자본총계']], K = ROW.filter(r => r.length > 1).map(r => r[0]), FLOW = ROW.filter(r => r[2]).map(r => r[0]);
const UNIT = [['십억 원', 10], ['억 원', 1], ['백만 원', .01], ['천 원', .00001]], mul = u => UNIT.find(x => x[0] === u)?.[1] || 1;
export const num = s => { const z = String(s ?? '').trim(), neg = /^\(.*\)$|^[-−△▲]/.test(z), v = parseFloat(z.replace(/[^0-9.]/g, '')); return isNaN(v) ? null : neg ? -v : v; };
export function useMine() { const m = useStore(KEY); return [m, (t, f) => save(KEY, o => { const n = {...o, [t]: f(o[t] || {v: {}, u: '억 원', use: true})}; if (!n[t] || !Object.keys(n[t].v).length && n[t].u === '억 원' && !n[t].cum) delete n[t]; return n; })]; }

/* 넣은 글자를 억 원 단위 4분기 숫자로. 누적으로 넣었으면 앞 세 분기를 뺀다 */
export function mineOf(m, D) {
  if (!m) return {}; const o = {}, k = mul(m.u);
  K.forEach(x => { let v = num(m.v[x]); if (v == null) return; v *= k; if (m.cum && FLOW.includes(x)) { const z9 = D.n9?.[x]?.[0], p = [1, 2, 3].map(n => D[back(MQ, n)]?.[x]); if (z9 == null && p.some(z => z == null)) return; v -= z9 ?? p[0] + p[1] + p[2];   /* 회사가 상반기를 다시 적었으면 이번 보고서의 1~9월을 뺀다 */ } o[x] = v; });
  if (o.op == null && o.rev != null && o.cogs != null && o.sga != null) { o.op = o.rev - o.cogs - o.sga; o.auto = 1; }
  return o;
}
export function withMine(D, m, ITEMS) {
  const o = mineOf(m, D); if (o.rev == null && o.op == null && o.ni == null) return null;
  if (o.rev != null && o.cogs != null) o.gp = o.rev - o.cogs; const y = D[back(MQ, 4)], q = {calc: 0, days: 92, ...o}; ITEMS.forEach(x => { if (x.f) q[x.k] = x.f(q, y); }); return {...D, [MQ]: q};
}
const N = (v, u) => { if (v == null) return ''; const z = v / mul(u), a = Math.abs(z); return (z < 0 ? '−' : '') + (u !== '십억 원' && (a >= 10 || u !== '억 원') ? Math.round(a).toLocaleString('ko-KR') : a.toFixed(1)); };
export function MineMid({name, D, m, set, dec, fs, P: PK, t: code}) {
  const O4 = PK && code ? old4(PK, code) : null;
  const u = m?.u || '억 원', v = m?.v || {}, cum = !!m?.cum, o = mineOf(m, D), P = back(MQ, 1), Y = back(MQ, 4), has = k => [P, Y].some(q => D[q]?.[k] != null), rows = ROW.filter(r => r.length === 1 || has(r[0])), keys = rows.filter(r => r.length > 1).map(r => r[0]);
  const put = (k, s) => set(x => { const n = {...x.v}; if (s.trim()) n[k] = s; else delete n[k]; return {...x, v: n, use: true}; });
  const paste = (k, e) => { const a = e.clipboardData.getData('text').replace(/\r/g, '').split('\n').map(s => s.split('\t').find(z => num(z) != null) ?? ''); while (a.length && !a.at(-1)) a.pop(); if (a.length < 2) return; e.preventDefault(); set(x => { const n = {...x.v}; a.forEach((s, i) => { const kk = keys[keys.indexOf(k) + i]; if (kk && num(s) != null) n[kk] = s.trim(); }); return {...x, v: n, use: true}; }); };
  const move = (k, e) => { const d = {ArrowDown: 1, Enter: 1, ArrowUp: -1}[e.key]; if (!d || e.nativeEvent.isComposing) return; e.preventDefault(); document.getElementById('mi-' + keys[keys.indexOf(k) + d])?.focus(); };
  const unit = z => set(x => ({...x, u: z, v: Object.fromEntries(Object.entries(x.v).map(([k, s]) => { const w = num(s); return [k, w == null ? s : (+(w * mul(x.u) / mul(z)).toFixed(z === '십억 원' ? 3 : z === '억 원' ? 2 : 0)).toLocaleString('ko-KR', {maximumFractionDigits: 3})]; }))}));
  const gap = o.op != null && !o.auto && o.rev != null && o.cogs != null && o.sga != null ? o.rev - o.cogs - o.sga : null, bad = gap != null && Math.abs(gap - o.op) > Math.max(1, Math.abs(o.op) * .01), lost = cum && FLOW.some(k => num(v[k]) != null && o[k] == null);
  const r3 = D[P]?.rev, less = cum && ['rev', 'cogs', 'sga'].some(k => o[k] < 0), more = !cum && dec && r3 > 0 && o.rev > r3 * 2.3;
  const [X, setX] = useState(null), [bad2, setBad2] = useState('');
  if (X) return <XlRead X={X} set={setX} rows={rows.filter(r => r.length > 1)} u={u} mul={z => mul(z)} close={() => setX(null)} past={D[P]} D={D} dec={dec} put={(w, c) => { set(x => ({...x, v: {...x.v, ...w}, use: true, ...(FLOW.some(k => w[k] != null) ? {cum: !!c} : {})})); setX(null); }} />;
  return <div className="mn"><SaveWarn /><header><h2>{name}의 2026년 4분기 숫자</h2><XlOpen on={setX} bad={setBad2} fs={fs} past={D[P]} /><div className="tseg" role="group" aria-label="단위">{UNIT.map(([a]) => <button key={a} type="button" aria-pressed={u === a} onClick={() => unit(a)}>{a}</button>)}</div>{dec && <div className="tseg" role="group" aria-label="넣는 숫자">{[[false, '4분기만'], [true, '1년 누적']].map(([a, n]) => <button key={n} type="button" aria-pressed={cum === a} onClick={() => set(x => ({...x, cum: a}))}>{n}</button>)}</div>}{Object.keys(o).some(k => k !== 'auto' && o[k] != null) && <button type="button" className="tlink" onClick={() => saveXlsx(mineSheet(D, o, rows, MQ), `노몬-${name}-지난 분기와 내 4분기`, '내 숫자')}>엑셀로 받기</button>}{Object.keys(v).length > 0 && <button type="button" className="tlink" onClick={() => set(() => ({v: {}, u: '억 원', use: true}))}>모두 지우기</button>}</header>{bad2 && <p className="warn">{bad2}</p>}
    <table><thead><tr><th scope="col">{u}</th><th scope="col">2025년 4분기</th><th scope="col">2026년 3분기</th><th scope="col" className="me">{cum ? '2026년 1년' : '2026년 4분기'}</th>{cum && <th scope="col">4분기만</th>}<th scope="col">1년 전보다</th></tr></thead>
      <tbody>{rows.map(r => { if (r.length === 1) return <tr key={r[0]} className="g"><th colSpan={cum ? 6 : 5}>{r[0]}</th></tr>; const [k, t, fl] = r, a = o[k], b0 = D[Y]?.[k], b = O4?.k.includes(k) ? null : b0, g = a != null && a >= 0 && b > 0 ? (a / b - 1) * 100 : null; return <tr key={k}><th scope="row"><label htmlFor={'mi-' + k}>{t}</label></th><td>{N(b0, u)}</td><td>{N(D[P]?.[k], u)}</td>
        <td className="me"><input id={'mi-' + k} inputMode="decimal" autoComplete="off" value={v[k] ?? ''} placeholder={k === 'op' && o.auto && !cum ? N(o.op, u) : ''} onChange={e => put(k, e.target.value)} onPaste={e => paste(k, e)} onKeyDown={e => move(k, e)} onBlur={e => { const s = e.target.value.trim(), w = num(s); if (s && w != null && !/[,(△▲]/.test(s)) put(k, w.toLocaleString('ko-KR', {maximumFractionDigits: 2}).replace('-', '−')); }} /></td>
        {cum && <td>{fl ? N(a, u) : ''}</td>}<td>{g == null ? (a != null && b != null && (a < 0 || b < 0) ? (['op', 'ni', 'cfo'].includes(k) ? (a >= 0 && b < 0 ? '흑자로' : a < 0 && b >= 0 ? '적자로' : '적자') : '') : '') : g > 999 ? `${(a / b).toFixed(1)}배` : `${g < 0 ? '−' : '+'}${Math.abs(g).toFixed(1)}%`}</td></tr>; })}</tbody></table>
    {O4 && <p className="tno">{O4.s}</p>}{less && <p className="warn">1년 누적이 앞 세 분기를 더한 것보다 작은 줄이 있어요. 4분기만의 숫자라면 위에서 "4분기만"을 골라 주세요.</p>}{more && <p className="warn">매출이 앞 분기의 {(o.rev / r3).toFixed(1)}배예요. 1년 누적 숫자라면 위에서 "1년 누적"을 골라 주세요.</p>}
    {bad && !less && <p className="warn">매출에서 원가와 판관비를 빼면 {N(gap, u)} {u}인데, 넣은 영업이익은 {N(o.op, u)} {u}이에요.</p>}{lost && <p className="warn">앞 세 분기 숫자가 비어 있어서 4분기만 떼어 내지 못한 줄이 있어요. 그 줄은 4분기 숫자로 넣어 주세요.</p>}
    <p className="tno">엑셀에서 한 줄을 복사해 붙이면 아래 칸까지 채워져요. {failed() ? '' : '넣은 숫자는 이 컴퓨터의 브라우저에만 남아요.'}{cum && ' 앞 세 분기는 억 원에서 반올림한 숫자라 떼어 낸 4분기가 1~2억 원 다를 수 있어요.'}</p></div>;
}
export function MineSide({D2: D0, L, ask, go, P: PK, t: code}) {
  const O4 = PK && code ? old4(PK, code) : null, yq = back(MQ, 4), D2 = O4 && D0?.[yq] ? {...D0, [yq]: {...D0[yq], ...Object.fromEntries([...O4.k, 'opm', 'gpm', 'sgam', 'nir', 'invd', 'ard', 'cfom'].map(k => [k, null]))}} : D0;
  const q = D2?.[MQ], y = D2?.[back(MQ, 4)], F = [['opm', '영업이익률', '%'], ['gpm', '매출총이익률', '%'], ['sgam', '판관비율', '%'], ['invd', '재고 일수', '일'], ['ard', '외상 일수', '일'], ['debt', '부채비율', '%']], s = (v, u) => (v == null ? '' : u === '일' ? `${Math.round(v)}일` : `${v < 0 ? '−' : ''}${Math.abs(v).toFixed(1)}%`), a = q ? F.filter(([k]) => q[k] != null) : [], n = L.filter(x => x.sec === 'num'), W = opWhy(q, y), void0 = q ? ROW.filter(r => r.length > 1 && D2[back(MQ, 1)]?.[r[0]] != null && q[r[0]] == null).map(r => r[1]) : [];
  if (!q) return <div className="tsrc"><p className="tno">매출이나 영업이익을 넣으면 여기에 이익률과 나올 질문이 바로 보여요.</p></div>;
  return <div className="tsrc aks mns">{W && <><h3>영업이익이 바뀐 까닭<small>억 원, 1년 전과</small></h3><p className="mnw">{W.say}</p><table><tbody>{W.r.map(([t, x]) => <tr key={t}><th scope="row">{t}</th><td><b>{x}</b></td></tr>)}<tr><th scope="row">모두</th><td><b>{W.all}</b></td></tr></tbody></table><p className="tno">매출 몫은 이익률이 1년 전 그대로였다면 매출만으로 바뀌었을 금액이에요.</p></>}{a.length > 0 && <><h3>넣은 숫자로 셈한 것</h3><table><thead><tr><th /><td>1년 전</td><td>이번</td></tr></thead><tbody>{a.map(([k, t, u]) => <tr key={k}><th scope="row">{t}</th><td>{s(y?.[k], u)}</td><td><b>{s(q[k], u)}</b></td></tr>)}</tbody></table></>}
    <h3>이 숫자에서 나올 질문<small>{n.length}개</small></h3>{n.length ? <ul className="akn aka">{n.slice(0, 5).map(x => <li key={x.id}><button type="button" onClick={() => ask(x.id)}>{x.q}</button></li>)}</ul> : <p className="tno">이 숫자에 맞춰 만든 질문은 없어요.</p>}{void0.length > 0 && <p className="tno">아직 비어 있는 칸 {void0.length}개: {void0.join(', ')}</p>}<p><button type="button" className="open" onClick={go}>이 숫자로 쓴 대본 보기</button></p></div>;
}
