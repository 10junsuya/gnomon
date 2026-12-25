// Pro의 비교와 밸류업 진단. 값은 지금 노몬 Pro(첫 폴더: 마이크론, 샌디스크, 웨스턴디지털, 씨게이트)에 나오는 그대로
import {useState} from 'react';
import T from './protables.json';
import {pro} from './pro';
import TS from './vuts.json';

const num = v => { const n = parseFloat(String(v).replace(/[,%+배]/g, '')); return isNaN(n) ? null : n; };
const lab = s => { const [a, ...b] = s.replace(' (계산값)', '').split(' '); return s.includes('ROE 쪼개기') || s.includes('÷') || s.includes('최근 4분기') || s.includes('사업보고서') ? [a + (b[0] && !/^(ROE|최근|부채|사업보고서)/.test(b[0]) ? ' ' + b[0] : ''), s.slice((a + (b[0] && !/^(ROE|최근|부채|사업보고서)/.test(b[0]) ? ' ' + b[0] : '')).length).trim()] : [s.replace(' (계산값)', ''), '']; };
const NAV = {today: '오늘', grid: '비교', call: '실적 발표 준비', vu: '밸류업 진단', cal: '달력', find: '회사', map: '산업', out: '내려받기'};

export function ProShell({on, title, lead, acts, children}) {
  return (
    <main className="page pro">
      <div className="tabs sub" role="tablist" aria-label="Desk 메뉴">{Object.entries(NAV).map(([k, n]) => <a key={k} role="tab" aria-selected={k === on} href={'?s=pro' + (k === 'today' ? '' : '&p=' + k)}>{n}</a>)}</div>
      <header className="chd"><div><h1>{title}</h1><p className="lead">{lead}</p></div>{acts && <div className="acts">{acts}</div>}</header>
      <div className="wide">{children}</div>
    </main>);
}

function csv(rows, name) {
  const text = '﻿' + rows.map(r => r.map(c => '"' + String(c).replace(/"/g, '""') + '"').join(',')).join('\n');
  const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([text], {type: 'text/csv'})); a.download = name; a.click(); URL.revokeObjectURL(a.href);
}

export function ProGrid() {
  const t = T.grid.tables[0], names = t[0].slice(1);
  const [off, setOff] = useState([]);
  const cols = names.map((n, i) => i).filter(i => !off.includes(i));
  const NUMS = ['매출', '영업이익', '영업이익률', '순이익', '매출 1년 전 대비', '최근 4분기 매출'];
  const isNum = r => NUMS.some(k => r[0].replace(' (계산값)', '') === k);
  const numRows = t.slice(1).filter(isNum), txtRows = t.slice(1).filter(r => !isNum(r));
  const cur = t.find(r => r[0] === '통화');
  return (
    <ProShell on="grid" title="비교" lead={`${pro.folder}. 회사를 가로로, 같은 질문을 세로로 놓았어요. 최대 6곳까지 담을 수 있어요.`}
      acts={<><button type="button" className="btn">관심 회사 넣기</button><button type="button" className="btn pri" onClick={() => csv([['', ...cols.map(i => names[i])], ...t.slice(1).map(r => [r[0], ...cols.map(i => r[i + 1])])], '노몬-비교.csv')}>엑셀용 파일로 받기</button></>}>
      {cols.length ? <>
        <section className="band" aria-labelledby="gn">
          <h2 id="gn">숫자</h2>
          <div className="tblwrap"><table className="tbl gridt">
            <thead><tr><th>항목</th>{cols.map(i => <th key={i} className="num">{names[i]}<small>{t.find(r => r[0] === '최근 분기')[i + 1]}</small></th>)}</tr></thead>
            <tbody>{numRows.map(r => { const max = Math.max(...cols.map(i => Math.abs(num(r[i + 1]) || 0))) || 1; const pct = r[1].includes('%'); return (
              <tr key={r[0]}><th scope="row">{r[0].replace(' (계산값)', '')}{r[0].includes('계산값') && <span className="chip">계산값</span>}</th>
                {cols.map(i => <td key={i} className="num fig">{r[i + 1]}{!pct && num(r[i + 1]) !== null && <small className="unit"> 억 {cur[i + 1]}</small>}
                  <i className="cellbar" aria-hidden="true" style={{inlineSize: `${Math.max(num(r[i + 1]) || 0, 0) / max * 100}%`}} /></td>)}</tr>); })}</tbody>
          </table></div>
          <p className="key"><span>막대는 그 줄에서 가장 큰 값을 기준으로 한 길이예요</span><span>순위나 판단은 넣지 않았어요</span></p>
        </section>
        <section className="gtext">
          <h2>글로 된 항목</h2>
          <div className="tblwrap"><table className="tbl">
            <thead><tr><th>항목</th>{cols.map(i => <th key={i}>{names[i]} <button type="button" className="btn sm" aria-label={names[i] + ' 빼기'} onClick={() => setOff(o => [...o, i])}>빼기</button></th>)}</tr></thead>
            <tbody>{txtRows.filter(r => r[0] !== '최근 분기').map(r => <tr key={r[0]}><th scope="row">{r[0]}</th>{cols.map(i => <td key={i} className="wrap">{r[i + 1]}</td>)}</tr>)}</tbody>
          </table></div>
        </section>
      </> : <div className="empty"><p>비교 표에 담긴 회사가 없어요.</p><button type="button" className="btn sm" onClick={() => setOff([])}>다시 담기</button></div>}
      <ul className="notes">{T.grid.notes.map((n, i) => <li key={i}>{n}</li>)}</ul>
    </ProShell>);
}


function Trend() {
  const [k, setK] = useState('roe');
  const m = TS.m[k], unit = TS.tsm[k][1], W = 900, H = 280, L = 48, R = 170, T = 14, B = 28;
  // 눈금은 중앙값이 움직인 폭의 1.5배 안쪽 값까지 담는다. 그보다 멀리 튀는 값은 그림 밖으로 잘린다.
  const mv = m.med.filter(v => v != null), span = Math.max(...mv) - Math.min(...mv), cap = [Math.min(...mv) - span * 1.5, Math.max(...mv) + span * 1.5];
  const vals = [...mv, ...m.co.flat().filter(v => v != null && v >= cap[0] && v <= cap[1])];
  let lo = Math.min(0, ...vals), hi = Math.max(...vals); const pad = (hi - lo) * 0.08; hi += pad; if (lo < 0) lo -= pad;
  const cut = TS.peers.filter((n, i) => m.co[i].some(v => v != null && (v > hi || v < lo)));
  const x = i => L + (W - L - R) * i / (m.keys.length - 1), y = v => T + (H - T - B) * (1 - (v - lo) / (hi - lo));
  const fmt = v => unit === '%' ? v.toFixed(0) + '%' : v.toFixed(2) + '배', f1 = v => unit === '%' ? v.toFixed(1) + '%' : v.toFixed(2) + '배';
  const path = a => { let d = '', pen = false; a.forEach((v, i) => { if (v == null) { pen = false; return; } d += (pen ? 'L' : 'M') + x(i).toFixed(1) + ' ' + y(v).toFixed(1); pen = true; }); return d; };
  const last = a => { for (let i = a.length - 1; i >= 0; i--) if (a[i] != null) return [i, a[i]]; return null; };
  const ticks = [0, 1, 2, 3, 4].map(i => lo + (hi - lo) * i / 4);
  const years = m.keys.map((q, i) => [q, i]).filter(([q]) => q.endsWith('Q1'));
  // 끝 이름표가 겹치지 않게 세로로 벌린다
  const ends = [{n: '중앙값', a: m.med, c: 'md'}, ...TS.peers.map((n, i) => ({n, a: m.co[i], c: 'c' + i}))].map(o => ({...o, e: last(o.a)})).filter(o => o.e).sort((p, q) => y(p.e[1]) - y(q.e[1]));
  let py = -99; for (const o of ends) { o.ly = Math.max(Math.min(Math.max(y(o.e[1]), T), H - B) + 4, py + 15); py = o.ly; }
  return (
    <section className="gtext trend" aria-labelledby="tr">
      <div className="bhd"><h2 id="tr">흐름</h2>
        <div className="seg" role="group" aria-label="지표 고르기">{Object.entries(TS.tsm).map(([q, v]) => <button key={q} type="button" aria-pressed={q === k} onClick={() => setK(q)}>{v[0]}</button>)}</div></div>
      <p className="mut">분기마다 최근 4분기 기준으로 계산한 값이에요. {m.keys[0].replace('Q', '년 ')}분기부터 {m.keys[m.keys.length - 1].replace('Q', '년 ')}분기까지예요.</p>
      <svg className="tchart" viewBox={`0 0 ${W} ${H}`} role="img" aria-label={`${TS.tsm[k][0]} 추이: ${TS.peers.join(', ')}와 비교 묶음 중앙값`}>
        {ticks.map((v, i) => <g key={i}><line x1={L} x2={W - R} y1={y(v)} y2={y(v)} className={Math.abs(v) < 1e-9 ? 'z' : 'gr'} /><text x={L - 8} y={y(v) + 4} textAnchor="end">{fmt(v)}</text></g>)}
        {years.map(([q, i]) => <text key={q} x={x(i)} y={H - 8} textAnchor="middle">{q.slice(0, 4)}</text>)}
        <clipPath id="tclip"><rect x={L} y={T} width={W - L - R} height={H - T - B} /></clipPath>
        <g clipPath="url(#tclip)">{m.co.map((a, i) => <path key={i} d={path(a)} className={'c' + i} />)}<path d={path(m.med)} className="md" /></g>
        {ends.map(o => <text key={o.n} x={x(o.e[0]) + 8} y={o.ly} className={'lab ' + o.c}>{o.n} {f1(o.e[1])}</text>)}
      </svg>
      <p className="note">굵은 점선이 비교 묶음 중앙값이에요. 값이 없는 분기는 선이 끊겨요.{cut.length > 0 && ` ${cut.join(', ')}의 일부 분기는 값이 눈금 범위를 크게 벗어나서 그림 밖으로 잘렸어요. 끝의 숫자는 실제 값이에요.`}</p>
    </section>);
}

export function ProVu() {
  const t = T.vu.tables[0], head = t[0], rows = t.slice(2), base = t[1];
  const [mode, setMode] = useState('mgmt');
  const [toc, setToc] = useState([]);
  const TOC = ['기업개요', '현황진단', '목표설정', '계획수립', '이행평가', '소통'];
  const dupont = rows.filter(r => r[0].includes('ROE'));
  const rest = rows.filter(r => !r[0].includes('ROE'));
  const Row = ({r}) => { const [a, b] = lab(r[0]); const med = num(r[r.length - 1]); const vals = r.slice(1, -1).map(num); const max = Math.max(...vals.map(v => Math.abs(v || 0)), Math.abs(med || 0)) || 1; return (
    <tr><th scope="row">{a}{b && <small className="sub">{b}</small>}</th>
      {r.slice(1, -1).map((v, i) => <td key={i} className="num fig">{v}{vals[i] !== null && med !== null && <span className="medbar" aria-hidden="true"><i style={{inlineSize: `${Math.max(vals[i], 0) / max * 100}%`}} /><b style={{insetInlineStart: `${Math.max(med, 0) / max * 100}%`}} /></span>}</td>)}
      <td className="num med">{r[r.length - 1]}</td></tr>); };
  const Tbl = ({rs, id, title}) => (
    <div className="tblwrap"><table className="tbl vut" aria-labelledby={id}>
      <thead><tr><th id={id}>{title}</th>{head.slice(1, -1).map((n, i) => <th key={n} className="num">{n}<small>{base[i + 1]}</small></th>)}<th className="num">중앙값</th></tr></thead>
      <tbody>{rs.map(r => <Row key={r[0]} r={r} />)}</tbody></table></div>);
  return (
    <ProShell on="vu" title="밸류업 진단" lead={`${pro.folder}. 비교 묶음 ${head.length - 2}곳의 수익성과 재무 구조를 같은 계산으로 나란히 놓았어요.`}
      acts={<div className="seg" role="group" aria-label="보고 대상"><button type="button" aria-pressed={mode === 'mgmt'} onClick={() => setMode('mgmt')}>경영진 보고용</button><button type="button" aria-pressed={mode === 'inv'} onClick={() => setMode('inv')}>투자자 설명용</button></div>}>
      <section className="band" aria-labelledby="dp">
        <h2 id="dp">ROE와 그 쪼개기</h2>
        <p className="how">자기자본이익률은 순이익률, 자산 회전, 레버리지 세 가지를 곱한 값이에요. 어느 것이 이 값을 끌어올렸는지 볼 수 있어요.</p>
        <Tbl rs={dupont} id="t1" title="지표" />
        <p className="key"><span><b className="ka" />회사 값</span><span><b className="km" />세로 금은 비교 묶음의 중앙값</span></p>
      </section>
      <section className="gtext"><h2>수익성과 재무 구조</h2><Tbl rs={rest} id="t2" title="지표" /></section>
      <Trend />
      <section className="gtext">
        <h2>계획서 여섯 목차</h2>
        <p className="mut">밸류업 계획서에 들어가는 목차예요. 쓴 것을 표시해 두세요. {toc.length}개 표시했어요.</p>
        <div className="tocs">{TOC.map(x => <label key={x} className="check"><input type="checkbox" checked={toc.includes(x)} onChange={() => setToc(c => c.includes(x) ? c.filter(y => y !== x) : [...c, x])} />{x}</label>)}</div>
      </section>
      <ul className="notes"><li>모든 값은 공시값으로 계산한 계산값이에요. 배당성향은 사업보고서 공시값인데 이 묶음에는 아직 없어요.</li><li>{mode === 'mgmt' ? '경영진 보고용: 숫자와 계산 방법을 그대로 보여 줘요.' : '투자자 설명용: 같은 숫자를 쓰고, 설명 문구만 달라져요.'}</li></ul>
    </ProShell>);
}
