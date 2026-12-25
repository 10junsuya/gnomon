// 회사 페이지: 회사마다 파일 하나(public/co/<기호>.js)를 불러와 같은 틀에 담는다
import {useEffect, useMemo, useState} from 'react';
import Hairline from './Hairline';
import {useWatch} from './watch';
import {coHref} from './find';
import {Art, Gens, Plate} from './CoParts';
import EarnChart from './EarnChart';
import Overview from './Overview';
import {prevYear} from './metrics';

const PARAM = new URLSearchParams(location.search);
const TABS = ['개요', '제품', '실적', '거래 상대', '비교'];
const load = t => new Promise((ok, no) => {
  if (window.NOMON?.[t]) return ok(window.NOMON[t]);
  const s = document.createElement('script'); s.src = `co/${encodeURIComponent(t)}.js`;
  s.onload = () => (window.NOMON?.[t] ? ok(window.NOMON[t]) : no()); s.onerror = no; document.head.append(s);
});

/* 1억 단위. 통화는 공시에 적힌 그대로. 음수는 괄호 */
const CUR = {USD: '달러', CAD: '캐나다달러', EUR: '유로', JPY: '엔', TWD: '대만달러', CNY: '위안', KRW: '원', GBP: '파운드', NOK: '크로네', SEK: '크로나', DKK: '크로네', CHF: '프랑'};
const paren = (v, s) => (v < 0 ? `−${s}` : s);
const eok = v => { if (v == null) return '—'; const a = Math.abs(v / 1e8); return paren(v, a >= 100 ? Math.round(a).toLocaleString('ko-KR') : a >= 1 ? a.toFixed(1) : a.toFixed(2)); };
/* 석 달 매출이 1억이 안 되는 회사(원화 아님)는 1만 단위로 */
const man = v => (v == null ? '—' : paren(v, Math.round(Math.abs(v) / 1e4).toLocaleString('ko-KR')));
const jo = v => (v == null ? '—' : paren(v, (Math.abs(v) / 1e12).toLocaleString('ko-KR', {minimumFractionDigits: 1, maximumFractionDigits: 1})));
const pct = v => (v == null || !isFinite(v) ? '—' : paren(v, Math.abs(v).toFixed(1) + '%'));
/* 1,000%가 넘으면 배로 읽는 편이 쉬워요 */
const times = (v, add) => (v == null || !isFinite(v) || Math.abs(v) < 1000 ? pct(v) : paren(v, Math.round(Math.abs(v) / 100 + (v > 0 ? add : 0)).toLocaleString('ko-KR') + '배'));
const qn = k => `${k.slice(0, 4)} ${k.slice(5)}분기`;

function Products({c, cat, setCat}) {
  const [open, setOpen] = useState(0);
  const g = c.cats[cat] || c.cats[0];
  if (!g) return <div className="wide"><p className="note">아직 정리한 제품 정보가 없어요.</p></div>;
  const it = g.items[Math.min(open, g.items.length - 1)];
  return (
    <div className="wide prodp">
      <div className="tabs basis" role="tablist" aria-label="제품 분류">{c.cats.map((x, i) => <button type="button" key={x.k} role="tab" aria-selected={x === g} onClick={() => { setCat(i); setOpen(0); }}>{x.k}<span>{x.items.length}</span></button>)}</div>
      <div className={g.items.length > 1 ? 'pick2' : ''}>
        {g.items.length > 1 && <ul className="plist">{g.items.map((x, i) => (
          <li key={x.name + i}><button type="button" aria-pressed={x === it} onClick={() => setOpen(i)}><Art c={c} k={x.art} /><span><b>{x.name}</b><small>{x.one}</small></span></button></li>))}</ul>}
        <article className="pcard" key={it.name}>
          {it.art !== 'none' && <div className="band pfig"><Art c={c} k={it.art} /></div>}
          <h2>{it.name}{it.tag && <span className="chip">{it.tag}</span>}</h2>
          {it.en && it.en !== it.name && <p className="mut en">{it.en}</p>}
          <p className="colead">{it.one}</p>
          {it.specs?.length > 0 && <dl className="dl specs">{it.specs.map(([k, v], i) => <div key={k + i}><dt>{k}</dt><dd>{v}</dd></div>)}</dl>}
          {it.body && <p className="body">{it.body}</p>}
          <Gens g={it.gen} />
          {it.px && Object.entries(it.px).map(([k, d]) => <section key={k} className="sub3"><h3>{k}</h3>{Array.isArray(d.list) && <dl className="dl specs">{d.list.map((r, i) => <div key={i}><dt>{r[0]}</dt><dd>{r[1]}</dd></div>)}</dl>}{d.note && <p className="note">{d.note}</p>}</section>)}
        </article>
      </div>
      <Sources c={c} />
    </div>);
}

const Sources = ({c}) => c.src.length > 0 && (
  <details className="srcs"><summary>출처 {c.src.length}곳 보기{c.asof && <span className="mut"> {c.asof} 기준. 그림은 이해를 돕는 그림이에요</span>}</summary>
    <ul>{c.src.map(([n, u], i) => <li key={i}><a href={u} target="_blank" rel="noopener noreferrer">{n}</a></li>)}</ul></details>);

function Earn({c}) {
  const [n, setN] = useState(12); const E = c.q, up = useMemo(() => (n ? (E?.q || []).slice(-n) : E?.q || []), [E, n]);
  if (c.priv) return (
    <div className="wide"><section className="band"><h2>회사가 밝혔거나 보도된 숫자</h2>
      {c.stated.length ? <div className="tblwrap"><table className="tbl wraps"><thead><tr><th scope="col">항목</th><th scope="col">내용</th><th scope="col">누가 밝혔나</th><th scope="col">언제</th></tr></thead><tbody>{c.stated.map((r, i) => <tr key={i}><th scope="row">{r[0]}</th><td data-h="내용">{r[1]}</td><td data-h="누가 밝혔나">{r[2]}</td><td data-h="언제">{r[3]}</td></tr>)}</tbody></table></div> : <p>아직 정리한 숫자가 없어요.</p>}
      <p className="note">비상장 회사라 분기 재무제표를 공시하지 않아요. 공시값이 아니어서 다른 회사와 비교하는 표에는 넣지 않아요.</p></section></div>);
  if (!E?.q?.length) return <div className="wide"><section className="band"><h2>분기별 실적</h2><p>분기마다 실적을 내지 않거나 아직 모으지 못한 회사예요. 최근 숫자는 개요에 있어요.</p></section></div>;
  const all = E.q, rows = (n ? all.slice(-n) : all).slice().reverse(), max = Math.max(1, ...rows.map(r => r[1] || 0));
  const big = E.cur === 'KRW' && Math.max(...all.map(r => r[1] || 0)) >= 1e13, small = E.cur !== 'KRW' && Math.max(...all.map(r => r[1] || 0)) < 1e8, f = big ? jo : small ? man : eok, unit = big ? '조' : small ? '만' : '억';
  const by = new Map(all.map(r => [r[0], r[1]])), grow = r => { const y = by.get(prevYear(r[0])); return y > 0 && r[1] != null ? (r[1] / y - 1) * 100 : null; };
  const F = new Map((c.f || []).map(r => [r[0], r])), cashRows = rows.map(r => F.get(r[0])).filter(r => r && (r[6] != null || r[8] != null)), debt = cashRows.some(r => r[13] != null);
  const src = E.src === 'DART' ? `금융감독원 전자공시(DART) 공시 숫자예요. ${E.fs || '연결'} 재무제표 기준이에요.` : / 발표$/.test(E.src || '') ? `${E.src} 숫자예요. 회사가 낸 실적 자료에서 옮겼고, 분기는 달력 기준으로 맞췄어요.` : '미국 증권거래위원회(SEC) 공시 숫자예요. 분기는 달력 기준으로 맞췄어요.';
  return (
    <div className="wide">
      {rows.length > 3 && <section className="earnc">
        <div className="ehd"><h2>분기별 실적</h2><span className="unit">단위 {unit} {CUR[E.cur] || E.cur}</span><div className="rng" role="group" aria-label="기간">{[[4, '1년'], [12, '3년'], [0, `전체, ${all[0][0].slice(0, 4)}년부터`]].map(([v, l]) => <button type="button" key={v} aria-pressed={n === v} onClick={() => setN(v)}>{l}</button>)}</div></div>
        <EarnChart rows={up} div={big ? 1e12 : small ? 1e4 : 1e8} unit={unit} cur={CUR[E.cur] || E.cur} name={c.n} />
      </section>}
      <section className="band">
        {rows.length > 3 ? <div className="bhd in rngh"><h2>분기마다 숫자로</h2><span className="unit">단위 {unit} {CUR[E.cur] || E.cur}</span></div> : <div className="bhd in rngh"><h2>분기별 실적</h2><span className="unit">단위 {unit} {CUR[E.cur] || E.cur}</span><div className="rng" role="group" aria-label="기간">{[[4, '1년'], [12, '3년'], [0, `전체, ${all[0][0].slice(0, 4)}년부터`]].map(([v, l]) => <button type="button" key={v} aria-pressed={n === v} onClick={() => setN(v)}>{l}</button>)}</div></div>}
        <div className="tblwrap"><table className="tbl earn">
          <thead><tr><th>분기</th><th><span className="sr">매출 크기</span></th><th className="num">매출</th><th className="num">1년 새 변화</th><th className="num">영업이익</th><th className="num">영업이익률</th><th className="num ni">순이익</th></tr></thead>
          <tbody>{rows.map(r => (
            <tr key={r[0]}><th scope="row">{qn(r[0])}{r[4] ? '*' : ''}</th><td className="bars" aria-hidden="true">{r[1] > 0 && <i style={{inlineSize: `${Math.max(0.5, r[1] / max * 100)}%`}} />}</td>
              <td className="num fig">{f(r[1])}</td><td className="num">{grow(r) > 0 ? '+' : ''}{times(grow(r), 1)}</td><td className="num">{f(r[2])}</td><td className="num">{times(r[1] && r[2] != null ? r[2] / r[1] * 100 : null, 0)}</td><td className="num ni">{f(r[3])}</td></tr>))}</tbody>
        </table></div>
        <p className="note">{src}{E.note ? ' ' + E.note : ''} 앞에 −가 붙은 돈은 손실이에요.{rows.some(r => r[1] && r[2] != null && r[2] / r[1] < -10) ? ' 이익률 칸의 배는 손실이 매출의 몇 배인지예요.' : ''}{rows.some(r => r[4]) ? ' * 연간이나 누적 숫자에서 나머지 분기를 빼서 구한 값이에요.' : ''}{rows.every(r => r[2] == null) ? ' 이 회사는 공시에 영업이익을 따로 적지 않아서 그래프에는 순이익을 그렸어요.' : ''}</p>
      </section>
      {cashRows.length > 1 && <section className="cashq">
        <h2>들어오고 나간 현금</h2>
        <div className="tblwrap"><table className="tbl earn">
          <thead><tr><th>분기</th><th className="num">영업으로 들어온 현금 ({unit})</th><th className="num">시설과 장비에 쓴 돈</th><th className="num">쓰고 남은 현금</th><th className="num">가진 현금</th>{debt && <th className="num ni">장기 빚</th>}</tr></thead>
          <tbody>{cashRows.map(r => <tr key={r[0]}><th scope="row">{qn(r[0])}</th><td className="num">{f(r[6])}</td><td className="num">{f(r[7])}</td><td className="num fig">{f(r[6] != null && r[7] != null ? r[6] - r[7] : null)}</td><td className="num">{f(r[8])}</td>{debt && <td className="num ni">{f(r[13])}</td>}</tr>)}</tbody>
        </table></div>
        <p className="note">쓰고 남은 현금은 앞의 두 칸을 뺀 값이라 회사가 따로 발표하는 숫자와 다를 수 있어요. 앞에 −가 붙으면 나간 돈이 더 많았다는 뜻이고, 줄표는 공시에서 아직 모으지 못한 자리예요.</p>
      </section>}
    </div>);
}

function Chain({c}) {
  const Col = ({h, rows, open}) => <section><h2>{h}</h2><ul className={'plates' + (open ? ' open' : '')}>{rows.length ? rows.map(Plate) : <li><span>정리한 곳이 아직 없어요</span></li>}</ul></section>;
  return (
    <div className="wide">
      {c.chain && <p className="lead chl">{c.chain}</p>}
      <div className="three3"><Col h={c.lab[0]} rows={c.up} />
        <section className="band me3"><p className="note">이 회사</p><h2>{c.n}</h2><p>{c.role}</p></section>
        <Col h={c.lab[1]} rows={c.down} /></div>
      {c.rel.length > 0 && <section className="relp"><h2>경쟁, 관련 회사</h2><ul className="cos lite">{c.rel.map(([n, t,, kr]) => <li key={t}><a className={kr ? 'kr' : ''} href={coHref(t)}>{n}</a></li>)}</ul></section>}
    </div>);
}

const Compare = ({c}) => (
  <div className="wide"><section><h2>나란히 놓고 볼 회사</h2><ul className="plates open cmp3">{c.peers.map(([n, t, d]) => <li key={t}><a href={`?s=vs&a=${c.t}&b=${t}`}><b>{n}</b><span>{d}</span></a></li>)}</ul>
    <p><a className="btn" href={`?s=vs&a=${c.t}`}>다른 회사 고르기</a></p></section></div>);

export default function Company() {
  const t = (PARAM.get('t') || 'NVDA').toUpperCase();
  const [c, setC] = useState(null), [bad, setBad] = useState(false);
  const [tab, setTab] = useState(TABS.includes(PARAM.get('tab')) ? PARAM.get('tab') : '개요'), [cat, setCat] = useState(+PARAM.get('cat') || 0);
  const [watch, toggle] = useWatch();
  useEffect(() => { const f = () => { const p = new URLSearchParams(location.search); setTab(TABS.includes(p.get('tab')) ? p.get('tab') : '개요'); setCat(+p.get('cat') || 0); }; addEventListener('popstate', f); return () => removeEventListener('popstate', f); }, []);
  useEffect(() => { load(t).then(x => { document.title = `${x.n}: 노몬`; setC(x); }, () => setBad(true)); }, [t]);
  if (bad) return <main className="page"><header className="chd"><div><h1>찾는 회사가 없어요</h1><p className="colead">{t} 자료를 열지 못했어요. 위 검색 칸에서 이름으로 찾아보세요.</p></div></header></main>;
  if (!c) return <main className="page" aria-busy="true" />;
  const np = c.cats.reduce((a, x) => a + x.items.length, 0), cnt = {제품: np, 실적: c.q?.q?.length ? c.q.q.length + '분기' : 0, '거래 상대': c.up.length + c.down.length};
  const figs = c.cats.flatMap(x => x.items).filter(i => i.art && i.art !== 'none');
  const hero = figs.find(i => c.art[i.art]?.includes('x3')) || figs[0];
  /* 탭을 주소에 적어 새로 고침과 뒤로 가기가 보던 탭으로 돌아오게 해요 */
  const go = (n, k) => { if (k != null) setCat(k); setTab(n); const u = new URL(location.href), P = u.searchParams; if (n === '개요') P.delete('tab'); else P.set('tab', n); if (k != null && n === '제품') P.set('cat', k); else P.delete('cat'); if (u.href !== location.href) history.pushState(null, '', u); };
  const on = watch.includes(t);
  return (
    <main className="page co" data-tab={tab}>
      <header className="chd">
        <div>
          <a className="crumb" href="?">회사 / {c.cat}</a>
          <h1>{c.n}</h1>
          <p className="chips"><span className="chip">{c.priv ? '비상장' : t}</span>{c.mkt && <span className="chip">{c.mkt}</span>}</p>
          <p className="colead">{c.one}</p>
          <div className="acts"><button type="button" className="btn pri" aria-pressed={on} onClick={() => toggle(t)}>{on ? '관심 회사에서 빼기' : '관심 회사에 추가'}</button></div>
        </div>
        {t === 'NVDA' ? <figure className="fig-hero"><Hairline name="rack" label="서버를 층층이 쌓은 AI 서버 랙 그림" /><figcaption>AI 서버 랙. 서버에 마우스를 올리면 빠져나와요</figcaption></figure>
          : hero && <figure className="fig-hero flat"><Art c={c} k={hero.art} /><figcaption>{hero.name}</figcaption></figure>}
      </header>
      <div className="tabs" role="tablist" aria-label="회사 정보">{TABS.map(n => <button type="button" key={n} role="tab" aria-selected={tab === n} onClick={() => go(n)}>{c.priv && n === '실적' ? '밝힌 숫자' : n}{cnt[n] ? <span>{cnt[n]}</span> : null}</button>)}</div>
      {tab === '개요' ? <Overview c={c} go={go} /> : tab === '제품' ? <Products c={c} cat={cat} setCat={setCat} /> : tab === '실적' ? <Earn c={c} /> : tab === '거래 상대' ? <Chain c={c} /> : <Compare c={c} />}
    </main>);
}
