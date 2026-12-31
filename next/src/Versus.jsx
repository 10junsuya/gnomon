// 비교 화면: 두 회사를 고르면 둘 다 있는 가장 최근 분기의 숫자를 나란히 놓는다. 숫자는 회사 페이지와 같은 파일에서 온다
import {useEffect, useId, useState} from 'react';
import LIST from './coindex.json';
import {CoA} from './find';
import {lastBoth, load, say, vals} from './colive';
import {quarter} from './metrics';

const Q = new URLSearchParams(location.search), NAME = new Map(LIST.map(c => [c[0], c[1]]));
const ROWS = [['rev', '매출'], ['op', '영업이익'], ['ni', '순이익'], ['yr', '1년 매출', '최근 네 분기를 더한 값'], ['opm', '영업이익률', '영업이익 ÷ 매출'], ['g', '매출 성장', '1년 전 같은 분기보다']];
const MONEY = ['rev', 'op', 'ni', 'yr'];
const end = (n, a, b) => { const c = n.charCodeAt(n.length - 1); return (c >= 0xac00 && c <= 0xd7a3 ? (c - 0xac00) % 28 : /[lmnrLMNR136780]$/.test(n)) ? a : b; };

function Pick({label, value, onPick, other}) {
  const [q, setQ] = useState(''); const [i, setI] = useState(0); const id = useId();
  const s = q.trim().toLowerCase(), hits = s ? LIST.filter(c => c[0] !== other && (c[1].toLowerCase().includes(s) || c[0].toLowerCase().includes(s))).sort((a, b) => b[1].toLowerCase().startsWith(s) - a[1].toLowerCase().startsWith(s)).slice(0, 7) : [];
  const take = c => { onPick(c[0]); setQ(''); };
  return (
    <div className="combo">
      <label className="find">{label}
        <input className="field big" role="combobox" aria-expanded={hits.length > 0} aria-controls={id} aria-activedescendant={hits.length ? id + i : undefined}
          value={q} placeholder={NAME.get(value)} autoComplete="off"
          onChange={e => { setQ(e.target.value); setI(0); }}
          onKeyDown={e => {
            if (e.key === 'ArrowDown') { e.preventDefault(); setI(x => Math.min(x + 1, hits.length - 1)); }
            if (e.key === 'ArrowUp') { e.preventDefault(); setI(x => Math.max(x - 1, 0)); }
            if (e.key === 'Enter' && hits[i]) take(hits[i]);
            if (e.key === 'Escape') setQ('');
          }} /></label>
      {hits.length > 0 && <ul className="opts" role="listbox" id={id}>{hits.map((c, k) => <li key={c[0]} id={id + k} role="option" aria-selected={k === i} onMouseEnter={() => setI(k)} onMouseDown={e => { e.preventDefault(); take(c); }}><b>{c[1]}</b><span>{c[0]}</span></li>)}</ul>}
    </div>);
}
const Side = ({rows}) => (rows.length ? rows.map((r, i) => <span key={r[0] + i}>{i > 0 && ', '}<CoA t={r[1]} n={r[0]} /></span>) : '아직 정리한 곳이 없어요');

export default function Versus() {
  const ok = (t, d) => (t && NAME.has(t.toUpperCase()) ? t.toUpperCase() : d);
  const [a, setA] = useState(() => ok(Q.get('a'), 'NVDA')), [b, setB] = useState(() => ok(Q.get('b'), a === 'AMD' ? 'NVDA' : 'AMD'));
  const [C, setC] = useState({});
  useEffect(() => { for (const t of [a, b]) load(t).then(c => setC(o => ({...o, [t]: c})), () => setC(o => ({...o, [t]: {n: NAME.get(t), t, up: [], down: [], cats: []}}))); history.replaceState(null, '', `?s=vs&a=${a}&b=${b}`); }, [a, b]);
  const A = C[a], B = C[b];
  const head = (
      <header className="chd vhd">
        <div>
          <h1>회사 비교</h1>
          <p className="lead">같은 분기의 숫자를 나란히 놓았어요. 어느 쪽이 낫다는 판단은 넣지 않았어요.</p>
        </div>
        <div className="picks">
          <Pick label="첫 번째 회사" value={a} onPick={setA} other={b} />
          <button type="button" className="btn" onClick={() => { setA(b); setB(a); }}>좌우 바꾸기</button>
          <Pick label="두 번째 회사" value={b} onPick={setB} other={a} />
        </div>
      </header>);
  if (!A || !B) return <main className="page vs" aria-busy="true">{head}</main>;
  const q = lastBoth(A, B), X = vals(A, q), Y = vals(B, q), same = A.q?.cur === B.q?.cur;
  const none = [A, B].filter(c => !c.q?.q?.length).map(c => c.n);
  const Cell = ({k, v, w, cur}) => { const max = Math.max(v || 0, w || 0), on = v != null && w != null && max > 0 && (same || !MONEY.includes(k)); return <td><span className="val">{say(k, v, cur)}</span>{on && <span className="bar" aria-hidden="true"><i style={{inlineSize: `${Math.max(v, 0) / max * 100}%`}} /></span>}</td>; };
  const over = (x, y) => x.filter(r => y.some(z => z[0] === r[0] || (r[1] && z[1] === r[1])));
  const buy = over(A.up || [], B.up || []), sell = over(A.down || [], B.down || []);
  return (
    <main className="page vs">
      {head}
      <div className="wide">
        <section className="band" aria-labelledby="vn">
          <h2 id="vn">{q ? `${quarter(q)} 숫자` : '분기 숫자'}</h2>
          {q ? <table className="tbl vst">
            <thead><tr><th><span className="sr">항목</span></th><th>{A.n}</th><th>{B.n}</th></tr></thead>
            <tbody>{ROWS.map(([k, h, s]) => <tr key={k}><th scope="row">{h}{s && <small>{s}</small>}</th><Cell k={k} v={X[k]} w={Y[k]} cur={A.q.cur} /><Cell k={k} v={Y[k]} w={X[k]} cur={B.q.cur} /></tr>)}</tbody>
          </table> : <p>{none.length ? `${none.join(', ')}${end(none.at(-1), '은', '는')} 분기 실적을 아직 못 모았거나 공시하지 않아서 숫자를 견줄 수 없어요.` : '두 회사에 다 있는 분기가 아직 없어요.'}</p>}
          {q && <p className="note">공시에 적힌 숫자이고, 분기는 달력 기준으로 맞췄어요. 1년 매출, 영업이익률, 매출 성장은 공시 숫자로 계산했어요.{!same && ' 돈의 단위가 달라 금액에는 막대를 그리지 않았어요.'}</p>}
        </section>
        <div className="vcols">
          {[[a, A], [b, B]].map(([t, c]) => (
            <section key={t} aria-labelledby={'v' + t}>
              <h2 id={'v' + t}><CoA t={t} n={c.n} /></h2>
              <dl className="dl">{[['분야', [c.cat, c.tag].filter(Boolean).join(', ')], ['하는 일', c.one], [c.lab?.[0] || '사 오는 곳', <Side rows={c.up || []} />], [c.lab?.[1] || '파는 곳', <Side rows={c.down || []} />]].map(([k, v]) => <div key={k}><dt>{k}</dt><dd>{v}</dd></div>)}</dl>
            </section>))}
        </div>
        <section className="shared" aria-labelledby="sh">
          <h2 id="sh">두 회사가 겹치는 곳</h2>
          <dl className="dl">{[['사 오는 곳', buy], ['파는 곳', sell]].map(([k, r]) => <div key={k}><dt>{k}</dt><dd>{r.length ? <Side rows={r} /> : '겹치는 곳이 없어요'}</dd></div>)}</dl>
        </section>
      </div>
    </main>);
}
