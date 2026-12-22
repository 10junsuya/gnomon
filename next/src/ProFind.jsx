// Pro의 회사 찾기와 내려받기. 회사 값은 지금 노몬 앱의 408곳 그대로
import {CoA} from './find';
import {useState, useMemo} from 'react';
import all from './vsall.json';
import T from './protables.json';
import {ProShell} from './ProMore';

const L = all.labels, ix = k => L.findIndex(l => l.startsWith(k));
const num = v => { const n = parseFloat(String(v).replace(/[,%+]/g, '').replace('−', '-')); return isNaN(n) ? null : n; };
const ROWS = Object.entries(all.co).map(([t, c]) => { const v = k => c.r[ix(k)]; return {
  t, n: c.n, cat: v('분야').split(' · ')[0], one: v('하는 일'), q: v('최근 분기'), cur: c.cur,
  rev: num(v('매출')), op: num(v('영업이익')), opm: num(v('영업이익률')), ni: num(v('순이익')), yoy: num(v('매출, 1년 전')), s4: num(v('최근 4개 분기')), yoyT: v('매출, 1년 전'), opmT: v('영업이익률')}; });
const CATS = [...new Set(ROWS.map(r => r.cat))].sort((a, b) => a.localeCompare(b, 'ko'));
const CURS = [...new Set(ROWS.map(r => r.cur).filter(Boolean))];
const f = v => v == null ? '' : v.toLocaleString('ko-KR', {maximumFractionDigits: 1});
const COLS = [['rev', '매출'], ['op', '영업이익'], ['opm', '영업이익률'], ['ni', '순이익'], ['yoy', '매출 1년 전 대비'], ['s4', '최근 4분기 매출']];
function csv(rows, name) {
  const text = '﻿' + rows.map(r => r.map(c => '"' + String(c ?? '').replace(/"/g, '""') + '"').join(',')).join('\n');
  const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([text], {type: 'text/csv'})); a.download = name; a.click(); URL.revokeObjectURL(a.href);
}
const sheet = rows => [['기호', '회사', '분야', '하는 일', '최근 분기', '통화', '매출(억)', '영업이익(억)', '영업이익률(%)', '순이익(억)', '매출 1년 전 대비(%)', '최근 4분기 매출(억)'], ...rows.map(r => [r.t, r.n, r.cat, r.one, r.q, r.cur, r.rev, r.op, r.opm, r.ni, r.yoy, r.s4])];
function Arrow({on, dir}) { return <svg aria-hidden="true" width="8" height="12" viewBox="0 0 8 12"><path d="M4 0 8 5H0Z" opacity={on && dir > 0 ? 1 : 0.3} /><path d="M4 12 0 7h8Z" opacity={on && dir < 0 ? 1 : 0.3} /></svg>; }

export function ProFind() {
  const [q, setQ] = useState(''); const [cat, setCat] = useState(''); const [cur, setCur] = useState('달러');
  const [has, setHas] = useState(false); const [plus, setPlus] = useState(false); const [up, setUp] = useState(false);
  const [sort, setSort] = useState({k: 'rev', dir: -1}); const [n, setN] = useState(30);
  const [grid, setGrid] = useState(['MU', 'SNDK', 'WDC', 'STX']);
  const rows = useMemo(() => { const s = q.trim().toLowerCase(); return ROWS.filter(r => (!cat || r.cat === cat) && (!cur || r.cur === cur) && (!has || r.rev != null) && (!plus || r.op > 0) && (!up || r.yoy > 0) && (!s || r.n.toLowerCase().includes(s) || r.t.toLowerCase().includes(s) || r.one.toLowerCase().includes(s)))
    .sort((a, b) => { const x = a[sort.k], y = b[sort.k]; return x == null ? 1 : y == null ? -1 : (x - y) * sort.dir; }); }, [q, cat, cur, has, plus, up, sort]);
  const flip = k => setSort(s => ({k, dir: s.k === k ? -s.dir : -1}));
  const tog = t => setGrid(g => g.includes(t) ? g.filter(x => x !== t) : g.length < 6 ? [...g, t] : g);
  const any = q || cat || has || plus || up;
  return (
    <ProShell on="find" title="회사 찾기" lead="조건으로 걸러서 비교 표에 담아요. 숫자 단위는 억이고, 통화는 회사 공시 그대로예요."
      acts={<button type="button" className="btn pri" onClick={() => csv(sheet(rows), '노몬-회사찾기.csv')}>엑셀용 파일로 받기</button>}>
      <div className="filters ffind">
        <label className="find grow">찾기<input className="field" type="search" value={q} onChange={e => { setQ(e.target.value); setN(30); }} placeholder="회사 이름, 기호, 하는 일 (예: 엔비디아, MU, 방화벽)" autoComplete="off" /></label>
        <label className="find">분야<select className="field" value={cat} onChange={e => setCat(e.target.value)}><option value="">모든 분야</option>{CATS.map(c => <option key={c}>{c}</option>)}</select></label>
        <label className="find">통화<select className="field" value={cur} onChange={e => setCur(e.target.value)}><option value="">모든 통화</option>{CURS.map(c => <option key={c}>{c}</option>)}</select></label>
        <label className="check"><input type="checkbox" checked={has} onChange={e => setHas(e.target.checked)} />실적 숫자 있는 회사</label>
        <label className="check"><input type="checkbox" checked={plus} onChange={e => setPlus(e.target.checked)} />영업이익 흑자</label>
        <label className="check"><input type="checkbox" checked={up} onChange={e => setUp(e.target.checked)} />매출이 1년 전보다 늘어난 회사</label>
      </div>
      <p className="count2" role="status"><b>{rows.length}곳</b>, 비교 표에 {grid.length}곳 담음 (최대 6곳){!cur && ' · 통화가 섞여 있어 금액 순서는 통화가 같은 회사끼리만 뜻이 있어요'}</p>
      <div className="tblwrap"><table className="tbl findt">
        <thead><tr><th>비교</th><th>회사</th><th>분야</th><th>최근 분기</th>{COLS.map(([k, l]) => <th key={k} className="num" aria-sort={sort.k === k ? (sort.dir < 0 ? 'descending' : 'ascending') : 'none'}><button type="button" className="sortb" onClick={() => flip(k)}>{l}<Arrow on={sort.k === k} dir={sort.dir} /></button></th>)}</tr></thead>
        <tbody>{rows.slice(0, n).map(r => (
          <tr key={r.t}><td><button type="button" className={'btn sm' + (grid.includes(r.t) ? ' pri' : '')} aria-pressed={grid.includes(r.t)} onClick={() => tog(r.t)}>{grid.includes(r.t) ? '담음' : '담기'}</button></td>
            <th scope="row"><CoA t={r.t} n={r.n} /><span className="chip">{r.t}</span></th><td>{r.cat}</td><td>{r.q}</td>
            <td className="num fig">{f(r.rev)}{r.rev != null && <small className="unit2"> {r.cur}</small>}</td><td className="num">{f(r.op)}</td><td className="num">{r.opm != null ? r.opmT : ''}</td><td className="num">{f(r.ni)}</td>
            <td className="num">{r.yoy != null ? r.yoyT : ''}</td><td className="num">{f(r.s4)}</td></tr>))}</tbody>
      </table></div>
      {rows.length > n && <p className="more"><button type="button" className="btn" onClick={() => setN(x => x + 30)}>{Math.min(30, rows.length - n)}곳 더 보기</button><span className="mut">{n}곳 보는 중</span></p>}
      {!rows.length && <div className="empty"><p>조건에 맞는 회사가 없어요.</p>{any && <button type="button" className="btn sm" onClick={() => { setQ(''); setCat(''); setHas(false); setPlus(false); setUp(false); }}>조건 풀기</button>}</div>}
      <ul className="notes"><li>빈 칸은 공시 데이터에 없다는 뜻이에요. 영업이익률과 매출 1년 전 대비는 공시값으로 계산한 계산값이에요.</li></ul>
    </ProShell>);
}

export function ProOut() {
  const t = T.grid.tables[0];
  const items = [
    ['회사 목록', `${ROWS.length}곳. 분야, 하는 일, 최근 분기 매출·영업이익·순이익, 계산값`, () => csv(sheet(ROWS), '노몬-회사목록.csv')],
    ['비교 표', `지금 비교 표에 담긴 ${t[0].length - 1}곳`, () => csv(t, '노몬-비교.csv')],
    ['분기 실적 전체', '회사마다 모든 분기. 한 줄에 회사 한 곳의 한 분기', null],
    ['거래 관계 전체', '회사, 방향(사 오는 곳·파는 곳), 상대 이름, 무엇을', null],
    ['바뀐 것', '최근 소식. 날짜, 회사, 한 줄, 출처 주소', null],
  ];
  return (
    <ProShell on="out" title="내려받기" lead="엑셀에서 바로 열리는 파일(CSV)로 받아요.">
      <ul className="outs">{items.map(([n, d, fn]) => (
        <li key={n}><div><b>{n}</b><p className="mut">{d}</p></div>
          {fn ? <button type="button" className="btn pri" onClick={fn}>받기</button> : <button type="button" className="btn" disabled>시안에서는 준비 중</button>}</li>))}</ul>
      <p className="more"><a className="btn" href="?s=pro&p=news">바뀐 것 보기</a><a className="btn" href="?s=pro&p=src">출처 목록 보기</a><a className="btn" href="?s=pro&p=rel">관계 찾기</a></p>
      <ul className="notes"><li>아래 세 가지는 지금 앱에는 있는 기능이에요. 이 시안에는 그 자료를 아직 옮기지 않아서 버튼을 꺼 뒀어요.</li><li>PPT로 내보내기와 지형도 그림 저장은 지금 앱에도 아직 없어요.</li></ul>
    </ProShell>);
}
