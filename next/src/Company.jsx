// 회사 페이지: 회사마다 파일 하나(public/co/<기호>.js)를 불러와 같은 틀에 담는다
import {useEffect, useState} from 'react';
import Hairline from './Hairline';
import {useWatch} from './watch';
import {coHref} from './find';

const PARAM = new URLSearchParams(location.search);
const TABS = ['개요', '제품', '실적', '거래 상대', '비교'];
const load = t => new Promise((ok, no) => {
  if (window.NOMON?.[t]) return ok(window.NOMON[t]);
  const s = document.createElement('script'); s.src = `co/${encodeURIComponent(t)}.js`;
  s.onload = () => (window.NOMON?.[t] ? ok(window.NOMON[t]) : no()); s.onerror = no; document.head.append(s);
});

/* 1억 단위. 통화는 공시에 적힌 그대로. 음수는 괄호 */
const CUR = {USD: '달러', CAD: '캐나다달러', EUR: '유로', JPY: '엔', TWD: '대만달러', CNY: '위안', KRW: '원'};
const paren = (v, s) => (v < 0 ? `(${s})` : s);
const eok = v => { if (v == null) return '—'; const a = Math.abs(v / 1e8); return paren(v, a >= 100 ? Math.round(a).toLocaleString('ko-KR') : a >= 1 ? a.toFixed(1) : a.toFixed(2)); };
const jo = v => (v == null ? '—' : paren(v, (Math.abs(v) / 1e12).toLocaleString('ko-KR', {minimumFractionDigits: 1, maximumFractionDigits: 1})));
const pct = v => (v == null || !isFinite(v) ? '—' : paren(v, Math.abs(v).toFixed(1) + '%'));
const qn = k => `${k.slice(0, 4)} ${k.slice(5)}분기`;

const Art = ({c, k}) => (k && k !== 'none' && c.art[k] ? <svg className="art" viewBox="0 0 120 80" aria-hidden="true" dangerouslySetInnerHTML={{__html: c.art[k]}} /> : null);
const Plate = ([n, t, d, kr]) => (
  <li key={n + d} className={kr ? 'kr' : ''}>{t ? <a href={coHref(t)}><b>{n}</b><span>{d}</span></a> : <><b>{n}</b><span>{d}</span></>}</li>);

function Gens({g}) {
  const steps = g?.steps || []; if (!steps.length) return null;
  return (
    <section className="band"><h2>{g.title || '세대 흐름'}</h2>
      <ol className="gens steps" style={{gridTemplateColumns: `repeat(${steps.length}, minmax(0, 1fr))`}}>{steps.map(s => (
        <li key={s[0]} className={s[2] === 'now' ? 'now' : s[2] === 'plan' ? 'plan' : ''}><b>{s[0]}</b><span>{s[1]}</span></li>))}</ol>
      {g.note && <p className="note">{g.note}</p>}</section>);
}

/* 동전 100개: 번 돈을 동전 100개로 놓고 누가 냈고 어디에 썼고 몇 개가 남는지. 입체 선 그림, 한 더미는 열 개 */
const share = (a, sum, n) => {   // 합이 꼭 n 이 되게 나눈다
  const r = a.map(v => (v / sum) * n), f = r.map(Math.floor); let left = n - f.reduce((x, y) => x + y, 0);
  r.map((v, i) => [v - f[i], i]).sort((x, y) => y[0] - x[0]).forEach(([, i]) => { if (left-- > 0) f[i]++; }); return f;
};
function Coins({n, k, over = 0}) {   // over: 끝에서부터 모자란 돈으로 칠할 개수
  const RX = 17, RY = 7, T = 5.4, W = 40, H = 72, cols = Math.max(1, Math.ceil(n / 10)), out = [];
  for (let i = 0; i < n; i++) {
    const x = (Math.floor(i / 10) + 0.5) * W, y = H - RY - 2 - (i % 10) * T, c = i >= n - over ? 'lack' : k;
    out.push(<g key={i} className={c}><path d={`M${x - RX},${y - T} V${y} A${RX},${RY} 0 0 0 ${x + RX},${y} V${y - T}`} /><ellipse cx={x} cy={y - T} rx={RX} ry={RY} /></g>);
    if (i === n - 1 || i % 10 === 9) out.push(<ellipse key={'r' + i} className="rim" cx={x} cy={y - T} rx={RX - 4.5} ry={RY - 2.2} />);
  }
  return <svg className="coins" viewBox={`0 0 ${cols * W} ${H}`} style={{inlineSize: `calc(${cols} * var(--coin))`, aspectRatio: `${cols * W} / ${H}`}} aria-hidden="true">{out}</svg>;
}
function Hundred({s, won}) {
  const tot = a => a.reduce((x, m) => x + m[1], 0), keep = s.out.find(o => o[0] === '본업 이익'), rev = keep ? tot(s.out) : tot(s.mix);
  const spend = Math.round((tot(s.out) / rev) * 100), U = won ? '원' : '달러', O = won ? '원을' : '달러를', I = won ? '원이' : '달러가', Y = won ? '원이에요' : '달러예요';
  const flip = spend > 200, got = Math.max(1, Math.round(10000 / spend));   // 번 돈의 두 배 넘게 쓰는 회사는 쓰는 돈을 동전 100개로 놓아요
  const inn = share(s.mix.map(m => m[1]), tot(s.mix), flip ? got : 100), out = share(s.out.map(o => o[1]), tot(s.out), flip ? 100 : Math.max(100, spend));
  const lack = flip ? 100 - got : Math.max(0, spend - 100); let rest = lack; const over = out.map(() => 0);
  for (let i = out.length - 1; i >= 0 && rest > 0; i--) { over[i] = Math.min(out[i], rest); rest -= over[i]; }
  const kept = keep ? out[s.out.indexOf(keep)] : 0;
  const Group = ({name, n, t, who, k, ov}) => <li className={n ? k : k + ' tiny'}><Coins n={n || 1} k={k} over={ov} /><div><b>{name}</b><strong>{n || '1 미만'}{n ? U : ''}</strong>{!t.includes('%') && <span>{t}</span>}{who && <small>{who}</small>}</div></li>;
  return (
    <figure className="hund">
      <h3 className="big">{flip ? <>100{O} 쓸 때 {got}{O} 벌어요</> : lack ? <>100{O} 버는 동안 {spend}{O} 써요</> : <>100{O} 벌면 {kept}{I} 남아요</>}</h3>
      <h4>{flip ? `${got}${O} 내는 곳` : `100${O} 내는 곳`}</h4>
      <ul>{s.mix.map((m, i) => <Group key={m[0]} name={m[0]} n={inn[i]} t={m[2]} k="in" />)}</ul>
      <h4>{lack ? `쓰는 곳, 노란 동전 ${lack}개는 번 돈을 넘겨 쓴 돈` : '쓰는 곳과 남는 돈'}</h4>
      <ul>{s.out.map((o, i) => <Group key={o[0]} name={o[0] === '본업 이익' ? '남는 돈 (본업 이익)' : o[0]} n={out[i]} t={o[2]} who={o[3]} k={o[0] === '본업 이익' ? 'keep' : 'out'} ov={over[i]} />)}</ul>
      <figcaption className="note">동전 하나가 1{U}, 한 더미가 10{Y}. {s.note.replace(/[.]?$/, '.')}</figcaption>
    </figure>);
}

/* 회사 소개: 문단 대신 동전 100개, 이름과 값, 겨루는 회사, 연도로 풀어 한눈에. 접지 않고 다 보여 준다 */
function Intro({d, won}) {
  const money = d.sec.find(s => s.mix.length), time = d.sec.find(s => s.time.length), rest = d.sec.filter(s => s !== time);
  const Rows = ({s}) => (<>
    {s.riv.length > 0 && <ul className="riv">{s.riv.map(([m, t, x]) => <li key={m}>{t ? <a href={coHref(t)}>{m}</a> : <b>{m}</b>}<span>{x}</span></li>)}</ul>}
    {s.rows.length > 0 && <dl className="facts">{s.rows.map(([k, v]) => <div key={k}><dt>{k}</dt><dd>{v}</dd></div>)}</dl>}
    {s.p && <p>{s.p}</p>}</>);
  return (
    <section className="cointro">
      <h2>어떤 회사인가요</h2>
      <p className="colead">{d.sum}</p>
      {money && <Hundred s={money} won={won} />}
      <div className="blks">{rest.map(s => <div key={s.h} className="blk"><h3>{s.h}</h3><Rows s={s} /></div>)}
        {time && time.rows.length > 2 && <div className="blk"><h3>{time.h}</h3><Rows s={time} /></div>}</div>
      {time && <div className="blk"><h3>{time.rows.length > 2 ? '걸어온 길' : time.h}</h3>
        <ol className="years" style={{'--n': time.time.length <= 6 ? time.time.length : Math.min(6, Math.ceil(time.time.length / 2))}}>{time.time.map(([y, x]) => <li key={y + x}><b>{y}</b><span>{x}</span></li>)}</ol>{time.rows.length > 0 && time.rows.length < 3 && <Rows s={time} />}</div>}
    </section>);
}

function Overview({c, go}) {
  const lead = c.cats.filter(x => x.items.some(i => i.art !== 'none'));
  return (
    <div className="cols">
      <div className="mainc">
        {c.intro && <Intro d={c.intro} won={/^\d{6}$/.test(c.t)} />}
        <section>
          <h2>서 있는 자리</h2>
          <ol className="route three">
            <li><i aria-hidden="true" /><b>{c.lab[0]}</b><span>{c.up.map(r => r[0]).join(', ') || '정리한 곳이 아직 없어요'}</span></li>
            <li className="here"><i aria-hidden="true" /><b>{c.n}</b><span>{c.role || c.cat}</span></li>
            <li><i aria-hidden="true" /><b>{c.lab[1]}</b><span>{c.down.map(r => r[0]).join(', ') || '정리한 곳이 아직 없어요'}</span></li>
          </ol>
        </section>
        <Gens g={c.gen} />
        {lead.length > 0 && <section className="band">
          <h2>주요 제품</h2>
          <ul className="pgrid">{lead.map(x => {
            const i = x.items.find(y => c.art[y.art]?.includes('x3')) || x.items.find(y => y.art !== 'none');
            return <li key={x.k}><button type="button" onClick={() => go('제품', c.cats.indexOf(x))}><Art c={c} k={i.art} /><b>{x.k}</b><span>{x.items.slice(0, 3).map(y => y.name).join(', ')}{x.items.length > 3 ? ` 외 ${x.items.length - 3}개` : ''}</span></button></li>;
          })}</ul>
        </section>}
        {!c.intro && <section>
          <h2>하는 일</h2>
          <dl className="dl">{c.does.map(([k, v]) => <div key={k} className={v ? '' : 'one'}><dt>{k}</dt>{v && <dd>{v}</dd>}</div>)}</dl>
        </section>}
        {!c.intro && <section><h2>돈은 어디서 버나</h2><p>{c.money}</p></section>}
        {c.news.length > 0 && <section><h2>최근 일</h2><ul className="feed">{c.news.map((n, i) => <li key={i}><time dateTime={n.d}>{n.d}</time><b>{n.kind}</b><span>{n.t}</span></li>)}</ul></section>}
      </div>
      <aside className="rail">
        {c.up.length > 0 && <><h2>{c.lab[0]}</h2><ul className="plates">{c.up.slice(0, 5).map(Plate)}</ul></>}
        {c.chain && <p className="note">{c.chain}</p>}
        {c.peers.length > 0 && <><h2>비교하기</h2><ul className="plates open">{c.peers.map(([n, t, d]) => <li key={t}><a href={`?s=vs&a=${c.t}&b=${t}`}><b>{n}</b><span>{d}</span></a></li>)}</ul></>}
      </aside>
    </div>);
}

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
  const [n, setN] = useState(12); const E = c.q;
  if (c.priv) return (
    <div className="wide"><section className="band"><h2>회사가 밝혔거나 보도된 숫자</h2>
      {c.stated.length ? <div className="tblwrap"><table className="tbl"><thead><tr><th>항목</th><th>내용</th><th>누가 밝혔나</th><th>언제</th></tr></thead><tbody>{c.stated.map((r, i) => <tr key={i}><th scope="row">{r[0]}</th><td className="wrap">{r[1]}</td><td className="wrap">{r[2]}</td><td>{r[3]}</td></tr>)}</tbody></table></div> : <p>아직 정리한 숫자가 없어요.</p>}
      <p className="note">비상장 회사라 분기 재무제표를 공시하지 않아요. 공시값이 아니어서 다른 회사와 비교하는 표에는 넣지 않아요.</p></section></div>);
  if (!E?.q?.length) return <div className="wide"><section className="band"><h2>분기별 실적</h2><p>분기 실적 숫자가 아직 없어요.</p></section></div>;
  const all = E.q, rows = (n ? all.slice(-n) : all).slice().reverse(), max = Math.max(1, ...rows.map(r => r[1] || 0));
  const big = E.cur === 'KRW' && Math.max(...all.map(r => r[1] || 0)) >= 1e13, f = big ? jo : eok;
  const src = E.src === 'DART' ? `금융감독원 전자공시(DART) 공시 숫자예요. ${E.fs || '연결'} 재무제표 기준이에요.` : / 발표$/.test(E.src || '') ? `${E.src} 숫자예요. 회사가 낸 실적 자료에서 옮겼고, 분기는 달력 기준으로 맞췄어요.` : '미국 증권거래위원회(SEC) 공시 숫자예요. 분기는 달력 기준으로 맞췄어요.';
  return (
    <div className="wide">
      <section className="band">
        <div className="bhd in"><h2>분기별 실적</h2><div className="rng" role="group" aria-label="기간">{[[4, '1년'], [12, '3년'], [0, `전체, ${all[0][0].slice(0, 4)}년부터`]].map(([v, l]) => <button type="button" key={v} aria-pressed={n === v} onClick={() => setN(v)}>{l}</button>)}</div></div>
        <div className="tblwrap"><table className="tbl earn">
          <thead><tr><th>분기</th><th><span className="sr">매출 크기</span></th><th className="num">매출 ({big ? '조' : '억'} {CUR[E.cur] || E.cur})</th><th className="num">영업이익</th><th className="num">영업이익률</th><th className="num">순이익</th></tr></thead>
          <tbody>{rows.map(r => (
            <tr key={r[0]}><th scope="row">{qn(r[0])}{r[4] ? '*' : ''}</th><td className="bars" aria-hidden="true">{r[1] > 0 && <i style={{inlineSize: `${Math.max(0.5, r[1] / max * 100)}%`}} />}</td>
              <td className="num fig">{f(r[1])}</td><td className="num">{f(r[2])}</td><td className="num">{pct(r[1] && r[2] != null ? r[2] / r[1] * 100 : null)}</td><td className="num">{f(r[3])}</td></tr>))}</tbody>
        </table></div>
        <p className="note">{src}{E.note ? ' ' + E.note : ''} 괄호는 손실이에요.{rows.some(r => r[4]) ? ' * 연간이나 누적 숫자에서 나머지 분기를 빼서 구한 값이에요.' : ''}{rows.every(r => r[2] == null) ? ' 이 회사는 공시에 영업이익을 따로 적지 않아요.' : ''}</p>
      </section>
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
  useEffect(() => { load(t).then(x => { document.title = `${x.n}: 노몬`; setC(x); }, () => setBad(true)); }, [t]);
  if (bad) return <main className="page"><header className="chd"><div><h1>찾는 회사가 없어요</h1><p className="colead">{t} 자료를 열지 못했어요. 위 검색 칸에서 이름으로 찾아보세요.</p></div></header></main>;
  if (!c) return <main className="page" aria-busy="true" />;
  const np = c.cats.reduce((a, x) => a + x.items.length, 0), cnt = {제품: np, 실적: c.q?.q?.length ? c.q.q.length + '분기' : 0, '거래 상대': c.up.length + c.down.length};
  const figs = c.cats.flatMap(x => x.items).filter(i => i.art && i.art !== 'none');
  const hero = figs.find(i => c.art[i.art]?.includes('x3')) || figs[0];
  const go = (n, k) => { if (k != null) setCat(k); setTab(n); };
  const on = watch.includes(t);
  return (
    <main className="page co">
      <header className="chd">
        <div>
          <a className="crumb" href="?">알레프 / {c.cat}</a>
          <h1>{c.n}</h1>
          <p className="chips"><span className="chip">{c.priv ? '비상장' : t}</span>{c.mkt && <span className="chip">{c.mkt}</span>}</p>
          <p className="colead">{c.one}</p>
          <div className="acts"><button type="button" className="btn pri" aria-pressed={on} onClick={() => toggle(t)}>{on ? '관심 회사에서 빼기' : '관심 회사에 추가'}</button><a className="btn" href="?s=pro&p=folder">작업 폴더에 담기</a></div>
        </div>
        {t === 'NVDA' ? <figure className="fig-hero"><Hairline name="rack" label="서버를 층층이 쌓은 AI 서버 랙 그림" /><figcaption>AI 서버 랙. 서버에 마우스를 올리면 빠져나와요</figcaption></figure>
          : hero && <figure className="fig-hero flat"><Art c={c} k={hero.art} /><figcaption>{hero.name}</figcaption></figure>}
      </header>
      <div className="tabs" role="tablist" aria-label="회사 정보">{TABS.map(n => <button type="button" key={n} role="tab" aria-selected={tab === n} onClick={() => setTab(n)}>{n}{cnt[n] ? <span>{cnt[n]}</span> : null}</button>)}</div>
      {tab === '개요' ? <Overview c={c} go={go} /> : tab === '제품' ? <Products c={c} cat={cat} setCat={setCat} /> : tab === '실적' ? <Earn c={c} /> : tab === '거래 상대' ? <Chain c={c} /> : <Compare c={c} />}
    </main>);
}
