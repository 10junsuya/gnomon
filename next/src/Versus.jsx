// 비교 화면: 두 회사를 검색해서 고르면 지금 노몬 앱과 같은 항목을 나란히 놓는다
import {CoA, search} from './find';
import {money} from './metrics.js';
import {useState, useId} from 'react';
import all from './vsall.json';

const Q = new URLSearchParams(location.search);
const L = all.labels, ix = k => L.findIndex(l => l.startsWith(k));
const num = v => { const n = parseFloat(String(v).replace(/[,%+]/g, '').replace('−', '-')); return isNaN(n) ? null : n; };
const AT = {'매출': 0, '영업이익': 1, '순이익': 2, '최근 4개 분기': 3}, CODE = {원: 'KRW', 달러: 'USD', 유로: 'EUR', 엔: 'JPY', 파운드: 'GBP'};
const MONEY = [['매출', '매출'], ['영업이익', '영업이익'], ['순이익', '순이익'], ['최근 4개 분기', '최근 4개 분기 매출 합']];
const RATIO = [['영업이익률', '영업이익률'], ['매출, 1년 전', '매출 성장 (1년 전 같은 분기 대비)']];
const wa = n => { const c = n.charCodeAt(n.length - 1); return c >= 0xac00 && c <= 0xd7a3 ? ((c - 0xac00) % 28 ? '과' : '와') : (/[lmnrLMNR136780]$/.test(n) ? '과' : '와'); };
const split = s => num(s) === null && s.length < 2 ? [] : s.split(/[,·]/).map(x => x.trim()).filter(Boolean);

function Pick({label, value, onPick, other}) {
  const [q, setQ] = useState(''); const [i, setI] = useState(0); const id = useId();
  const hits = q ? search(q, 9).hits.map(h => ({t: h.c[0], n: h.c[1]})).filter(c => c.t !== other && all.co[c.t]).slice(0, 7) : [];
  const take = c => { onPick(c.t); setQ(''); };
  return (
    <div className="combo">
      <label className="find">{label}
        <input className="field big" role="combobox" aria-expanded={hits.length > 0} aria-controls={id} aria-activedescendant={hits.length ? id + i : undefined}
          value={q} placeholder={all.co[value].n} autoComplete="off"
          onChange={e => { setQ(e.target.value); setI(0); }}
          onKeyDown={e => {
            if (e.key === 'ArrowDown') { e.preventDefault(); setI(x => Math.min(x + 1, hits.length - 1)); }
            if (e.key === 'ArrowUp') { e.preventDefault(); setI(x => Math.max(x - 1, 0)); }
            if (e.key === 'Enter' && hits[i]) take(hits[i]);
            if (e.key === 'Escape') setQ('');
          }} /></label>
      {hits.length > 0 && <ul className="opts" role="listbox" id={id}>{hits.map((c, k) => <li key={c.t} id={id + k} role="option" aria-selected={k === i} onMouseEnter={() => setI(k)} onMouseDown={e => { e.preventDefault(); take(c); }}><b>{c.n}</b><span>{c.t}</span></li>)}</ul>}
    </div>);
}

export default function Versus() {
  const ok = t => { if (!t) return null; const u = t.toUpperCase(); return all.co[u] ? u : search(t, 1).hits[0]?.c[0] || null; };
  const [a, setA] = useState(ok(Q.get('a')) || 'NVDA');
  const [b, setB] = useState(ok(Q.get('b')) || 'AMD');
  const A = all.co[a], B = all.co[b], v = (c, k) => c.r[ix(k)];
  const sameCur = A.cur === B.cur;
  const noData = [A, B].filter(c => c.m[0] === null).map(c => c.n).join(', ');
  const Row = ({k, label, bars}) => {
    const cell = c => (k in AT && c.m[AT[k]] != null ? money(c.m[AT[k]], CODE[c.cur] || c.cur) : v(c, k));
    const x = k in AT ? A.m[AT[k]] : num(v(A, k)), y = k in AT ? B.m[AT[k]] : num(v(B, k)), max = Math.max(Math.abs(x || 0), Math.abs(y || 0)) || 1;
    return (
      <tr>
        <th scope="row">{label}{L[ix(k)].includes('계산값') && <span className="chip">계산값</span>}</th>
        <td className={'num fig' + (x === null ? ' nov' : '')} data-n={A.n}>{cell(A)}</td>
        <td className="bars" aria-hidden="true">{bars && x !== null && y !== null && <><i style={{inlineSize: `${Math.max(x, 0) / max * 100}%`}} /><i className="b" style={{inlineSize: `${Math.max(y, 0) / max * 100}%`}} /></>}</td>
        <td className={'num fig' + (y === null ? ' nov' : '')} data-n={B.n}>{cell(B)}</td>
      </tr>);
  };
  const both = k => { const p = split(v(A, k)), q = split(v(B, k)); return p.filter(x => q.includes(x)); };
  return (
    <main className="page vs">
      <header className="chd vhd">
        <div>
          <h1>회사 비교</h1>
          <p className="lead">같은 칸에 같은 기준의 숫자를 나란히 놓았어요. 어느 쪽이 낫다는 판단은 넣지 않았어요.</p>
        </div>
        <div className="picks">
          <Pick label="첫 번째 회사" value={a} onPick={setA} other={b} />
          <button type="button" className="btn" onClick={() => { setA(b); setB(a); }}>좌우 바꾸기</button>
          <Pick label="두 번째 회사" value={b} onPick={setB} other={a} />
        </div>
      </header>
      <div className="wide">
        <section className="band" aria-labelledby="vn">
          <h2 id="vn">{A.n}<span className="vsx">{wa(A.n)}</span>{B.n}</h2>
          <div className="tblwrap"><table className="tbl vst">
            <thead><tr><th>항목</th><th className="num">{A.n}<small>{v(A, '최근 분기')}</small></th><th><span className="sr">크기 비교</span></th><th className="num">{B.n}<small>{v(B, '최근 분기')}</small></th></tr></thead>
            <tbody>
              {MONEY.map(([k, l]) => <Row key={k} k={k} label={l} bars={sameCur} />)}
              {RATIO.map(([k, l]) => <Row key={k} k={k} label={l} bars />)}
            </tbody>
          </table></div>
          <p className="key"><span><b className="ka" />{A.n}</span><span><b className="kb" />{B.n}</span>
            <span>{noData ? `${noData}는 매출 칸이 비어 있어요. 은행처럼 매출이라는 줄을 따로 쓰지 않는 회사일 수 있어요.` : sameCur ? '막대는 두 회사 중 큰 쪽을 기준으로 한 길이예요.' : `돈의 단위가 달라서(${A.cur}, ${B.cur}) 금액에는 막대를 그리지 않았어요.`}{!noData && v(A, '최근 분기') !== v(B, '최근 분기') && ' 두 회사의 최근 분기가 달라요.'}</span></p>
        </section>
        <div className="vcols">
          {[[a, A], [b, B]].map(([t, c]) => (
            <section key={t} aria-labelledby={'v' + t}>
              <h2 id={'v' + t}><CoA t={t} n={c.n} /> <span className="chip">{t}</span></h2>
              <dl className="dl">{['분야', '하는 일', '돈은 어디서 버나', '사 오는 곳', '파는 곳', '정리된 제품'].map(k => <div key={k}><dt>{k}</dt><dd>{v(c, k)}</dd></div>)}</dl>
            </section>))}
        </div>
        <section className="shared" aria-labelledby="sh">
          <h2 id="sh">두 회사가 겹치는 곳</h2>
          <dl className="dl">{['사 오는 곳', '파는 곳'].map(k => <div key={k}><dt>{k}</dt><dd>{both(k).length ? both(k).join(', ') : '겹치는 곳이 없어요'}</dd></div>)}</dl>
        </section>
        <ul className="notes"><li>실적은 공시값이고, '계산값'이라고 적힌 줄은 공시값으로 계산했어요. '밝히지 않음'은 회사가 분기마다 그 숫자를 내지 않는 곳이고, '노몬에 아직 없음'은 노몬이 아직 옮기지 못한 곳이에요.</li></ul>
      </div>
    </main>);
}
