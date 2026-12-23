// Pro 공시 탭의 전문가용 표: 목록(머리줄로 정렬), 해마다(갈래 x 연도), 고친 것(정정 전과 후), 다가올 날짜 (tools/prohev.py)
import H from './prohev.json';

const NOW = '20261223', Y = ['2021', '2022', '2023', '2024', '2025', '2026'];
export const K = {con: '공급계약', end: '계약 해지', lic: '기술 계약', recv: '받은 기술료', inv: '시설과 부동산', ma: '지분 취득과 합병', sell: '지분 처분', div: '배당', buy: '자기 주식 취득', burn: '자기 주식 소각', give: '자기 주식 처분', raise: '새 주식과 전환사채', coco: '조건부 자본증권', guar: '보증, 담보, 대여', law: '소송과 과징금', halt: '사고와 생산 중단', plan: '회사가 밝힌 계획', etc: '그 밖의 경영사항', perf: '잠정 실적'};
const G = [['사업', ['con', 'end', 'lic', 'recv']], ['투자', ['inv', 'ma', 'sell']], ['주주', ['div', 'buy', 'burn', 'give']], ['돈', ['raise', 'coco', 'guar']], ['위험', ['law', 'halt']], ['그 밖', ['plan', 'etc', 'perf']]];
const DAY = {con: '계약 끝', inv: '투자 끝', ma: '거래 마치는 날', sell: '거래 마치는 날', burn: '소각', guar: '보증 끝', raise: '돈 들어오는 날'};
const P2 = n => String(n).padStart(2, '0'), dd = d => (d ? `${d.slice(2, 4)}.${d.slice(4, 6)}.${d.slice(6)}` : ''), dart = no => `https://dart.fss.or.kr/dsaf001/main.do?rcpNo=${no}`, ms = d => Date.UTC(+d.slice(0, 4), +d.slice(4, 6) - 1, +d.slice(6)), days = (a, b) => Math.round((ms(b) - ms(a)) / 864e5);
export const won = v => { const e = Math.round(v / 1e8), j = Math.floor(e / 1e4), r = e % 1e4; return v ? `${j ? `${j.toLocaleString('ko-KR')}조` : ''}${j && r ? ' ' : ''}${r || !j ? `${r.toLocaleString('ko-KR')}억` : ''}` : ''; };
const all = t => H[t] || [], S = {d: i => i.d, amt: i => i.amt || 0, pct: i => i.pct || 0, end: i => i.end || '', fix: i => i.fix?.length || 0};
const has = (i, w) => !w || `${i.t} ${i.who || ''} ${i.sub || ''} ${i.title}`.toLowerCase().includes(w.toLowerCase());
export const evFind = (t, id) => all(t).find(i => i.no === id || i.no0 === id || i.fix?.some(f => f[1] === id));
/* 지금 조건에 맞는 줄. 다른 화면에서 한 건을 눌러 들어오면 그 건이 꼭 보이게 조건을 푼다 */
export const evRows = (t, s) => { const a = all(t).filter(i => (s.k === 'all' || i.ty === s.k) && (s.y === 'all' || i.d.startsWith(s.y)) && has(i, s.w)), f = S[s.by] || S.d, m = s.up ? 1 : -1; return [...a].sort((x, y) => { const p = f(x), q = f(y); if (s.by === 'end' && (!p || !q)) return p ? -1 : q ? 1 : 0; return (p < q ? -1 : p > q ? 1 : 0) * m || (x.d < y.d ? 1 : -1); }); };
/* 고친 줄: 무엇이, 전, 후, 차이 */
const D8 = s => { const m = /^(\d{4})-(\d\d)-(\d\d)$/.exec(s.trim()); return m && m[1] + m[2] + m[3]; }, NUM = s => { const x = s.trim().replace(/,/g, ''); return /^\d+(\.\d+)?$/.test(x) ? +x : null; };
const kindOf = (f, a, b) => (D8(a) || D8(b) ? 'date' : /금액|총액|가액|배당금|자금|잔액|매출|이익|지분/.test(f) && !/%|비율|주식수/.test(f) && (NUM(a) || NUM(b)) ? 'amt' : 'etc');
const gap = (f, a, b) => { const p = D8(a), q = D8(b); if (p && q) { const n = days(p, q); return n > 0 ? `${n.toLocaleString('ko-KR')}일 늦춤` : `${-n}일 당김`; } const x = NUM(a), y = NUM(b); if (kindOf(f, a, b) === 'amt' && x && y) { const r = (y / x - 1) * 100; return Math.abs(r) < .05 ? '거의 같음' : `${r > 0 ? '+' : '−'}${Math.abs(r).toFixed(1)}%`; } return !p && q ? '날짜 정해짐' : p && !q ? '날짜 못 정함' : ''; };
const show = (f, v) => (D8(v) ? dd(D8(v)) : kindOf(f, v, v) === 'amt' && NUM(v) >= 1e8 ? `${won(NUM(v))} 원` : v);
const fixes = t => all(t).flatMap(i => (i.fix || []).flatMap(([d, no, rs]) => rs.map(([f, a, b], n) => ({i, d, no, f: f.replace(/\(원\)/g, '').replace(/^.*?내역\s*-?\s*(?=\S)/, '').trim() || f, a, b, n, kd: kindOf(f, a, b), gp: gap(f, a, b)})))).filter(x => !/자기자본대비|매출액대비|발행주식총수|자본금/.test(x.f)).sort((a, b) => (a.d < b.d ? 1 : -1));
const next = t => all(t).filter(i => i.end && i.end >= NOW && DAY[i.ty]).sort((a, b) => (a.end < b.end ? -1 : 1));

/* 개요에서 한 갈래를 눌러 들어오면 그 갈래의 끝나지 않은 계약만 */
const nextOf = (t, s) => { const g = s.g && evLive(t).find(x => x.k === s.g); return g ? [...g.a].sort((a, b) => (a.end < b.end ? -1 : 1)) : next(t); };

export function EvhLeft({t, sel, setSel, noise}) {
  const a = all(t), inY = a.filter(i => (sel.y === 'all' || i.d.startsWith(sel.y)) && has(i, sel.w)), n = k => inY.filter(i => i.ty === k).length, set = o => setSel(s => ({...s, v: 'list', noise: false, ...o}));
  return <><label className="ehf"><span>공시 안에서 찾기</span><input type="search" value={sel.w} onChange={e => set({w: e.target.value})} placeholder="상대, 계약 이름" /></label>
    <section className="pl"><h3>기간</h3><ul className="ehy">{[['all', '전체'], ...[...Y].reverse().map(y => [y, y])].map(([y, x]) => <li key={y}><button type="button" aria-pressed={sel.y === y} onClick={() => set({y})}>{x}</button></li>)}</ul></section>
    <section className="pl"><h3>갈래</h3><ul><li><button type="button" aria-pressed={sel.k === 'all' && !sel.noise} onClick={() => set({k: 'all'})}>전체<small>{inY.length}</small></button></li>{G.flatMap(([, ks]) => ks).filter(k => a.some(i => i.ty === k)).map(k => <li key={k}><button type="button" disabled={!n(k)} aria-pressed={sel.k === k && !sel.noise} onClick={() => set({k})}>{K[k]}<small>{n(k)}</small></button></li>)}
      <li><button type="button" aria-pressed={sel.noise} onClick={() => set({noise: !sel.noise})}>올해 단순 알림<small>{noise}</small></button></li></ul></section></>;
}

export function EvhTabs({t, sel, setSel}) {
  const n = {list: all(t).length, year: null, fix: fixes(t).length, next: next(t).length};
  return <div className="cxv" role="tablist" aria-label="보기">{[['list', '목록'], ['year', '해마다'], ['fix', '고친 것'], ['next', '다가올 날짜']].filter(([k]) => n[k] !== 0).map(([k, x]) => <button key={k} type="button" role="tab" aria-selected={sel.v === k} onClick={() => setSel(s => ({...s, v: k, noise: false, g: ''}))}>{x}{n[k] != null && <small>{n[k]}</small>}</button>)}</div>;
}

const Head = ({c, x, sel, setSel, r}) => <th scope="col" className={r ? 'r' : ''} aria-sort={sel.by === c ? (sel.up ? 'ascending' : 'descending') : undefined}><button type="button" onClick={() => setSel(s => ({...s, by: c, up: s.by === c ? !s.up : c === 'end'}))}>{x}</button></th>;
function List({t, sel, setSel, now}) {
  const a = evRows(t, sel), sum = a.filter(i => !i.x).reduce((s, i) => s + (i.amt || 0), 0), old = a.filter(i => i.old).length, one = sel.k !== 'all' && !['perf', 'etc', 'halt', 'plan'].includes(sel.k);
  if (!a.length) return <p className="tnone">조건에 맞는 공시가 없어요. 기간이나 찾는 말을 바꿔 보세요.</p>;
  return <div className="eh"><table><colgroup><col className="c1" /><col className="c2" /><col /><col className="c4" /><col className="c5" /><col className="c6" /><col className="c7" /><col className="c8" /></colgroup>
    <thead><tr><Head c="d" x="처음 낸 날" sel={sel} setSel={setSel} /><th scope="col">갈래</th><th scope="col">내용</th><th scope="col">상대</th><Head c="amt" x="금액(원)" sel={sel} setSel={setSel} r /><Head c="pct" x="크기" sel={sel} setSel={setSel} r /><Head c="end" x="끝나는 날" sel={sel} setSel={setSel} r /><Head c="fix" x="고침" sel={sel} setSel={setSel} r /></tr></thead>
    <tbody>{a.map(i => <tr key={i.no} data-no={i.no} className={now?.no === i.no ? 'on' : ''} onClick={() => setSel(s => ({...s, id: i.no}))}><td>{dd(i.d)}</td><td className="m">{K[i.ty]}</td><th scope="row"><button type="button" title={i.t}>{i.t}</button></th><td className="w" title={i.who}>{i.who || i.sub || ''}</td><td className="r n">{i.most ? '최대 ' : ''}{i.won || ''}</td><td className="r m">{i.pct ? `${i.of.replace('최근 ', '')} ${i.pct}%` : ''}</td><td className={`r${i.end && i.end >= NOW ? '' : ' m'}`}>{dd(i.end)}</td><td className="r m">{i.fix?.length || ''}</td></tr>)}</tbody>
    {one && sum > 0 && <tfoot><tr><td colSpan="4">{a.filter(i => !i.x).length}건 합계{old > 0 && `. 2021년 전에 처음 낸 ${old}건은 뺌`}</td><td className="r n">{won(sum)}</td><td colSpan="3" /></tr></tfoot>}</table></div>;
}

function Year({t, sel, setSel}) {
  const a = all(t).filter(i => !i.x), cell = (k, y) => { const b = a.filter(i => i.ty === k && i.d.startsWith(y)); return [b.length, b.reduce((s, i) => s + (i.amt || 0), 0)]; }, go = (k, y) => setSel(s => ({...s, v: 'list', k, y, w: '', by: 'd', up: false, id: null}));
  return <div className="ey"><table><thead><tr><th scope="col">갈래</th>{Y.map(y => <th key={y} scope="col">{y}{y === '2026' && <small>12월 23일까지</small>}</th>)}</tr></thead>
    {G.map(([g, ks]) => { const on = ks.filter(k => k !== 'perf' && a.some(i => i.ty === k)); return on.length > 0 && <tbody key={g}>{on.map((k, n) => { const c = Y.map(y => cell(k, y)), hi = Math.max(...c.map(x => x[1])), hn = Math.max(...c.map(x => x[0])); return <tr key={k}><th scope="row">{K[k]}{k === 'lic' && <small>가장 많이 받을 때</small>}{n < 0 && g}</th>{c.map(([m, v], j) => <td key={j}>{m > 0 && <button type="button" onClick={() => go(k, Y[j])}><i style={{height: `${Math.max(2, (hi ? v / hi : m / hn) * 26)}px`}} className={Y[j] === '2026' ? 'on' : ''} /><b>{v ? won(v) : `${m}건`}</b><small>{v ? `${m}건` : hi ? '금액 없음' : ''}</small></button>}</td>)}</tr>; })}</tbody>; })}</table>
    <p className="tno">처음 공시한 해에 넣었고, 금액은 나중에 고친 것까지 반영한 지금 값이에요. 2021년 전에 처음 낸 공시와, 자회사끼리 지분을 사고판 공시는 뺐어요.{t === '000150' && ' 두산의 공급계약은 자회사 두산에너빌리티가 맺은 것이에요.'}{t === '009150' && ' 2023년 9월에는 미국 자동차 회사와 카메라 모듈 공급계약을 맺었다고 알렸지만, 금액은 정해지지 않았다고 적었어요. 그 밖의 경영사항에 있어요.'}</p></div>;
}

function Fix({t, sel, setSel, now}) {
  const f = fixes(t), a = f.filter(x => sel.fk === 'all' || x.kd === sel.fk), c = k => f.filter(x => x.kd === k).length;
  return <div className="eh"><div className="ehk" role="group" aria-label="무엇을 고쳤나">{[['all', '전체', f.length], ['date', '날짜', c('date')], ['amt', '금액', c('amt')], ['etc', '그 밖', c('etc')]].map(([k, x, n]) => <button key={k} type="button" disabled={!n} aria-pressed={sel.fk === k} onClick={() => setSel(s => ({...s, fk: k}))}>{x}<small>{n}</small></button>)}</div>
    <table className="fx"><colgroup><col className="c1" /><col /><col className="f3" /><col className="f4" /><col className="f4" /><col className="f6" /></colgroup><thead><tr><th scope="col">고친 날</th><th scope="col">공시, 처음 낸 날</th><th scope="col">고친 항목</th><th scope="col" className="r">고치기 전</th><th scope="col" className="r">고친 뒤</th><th scope="col" className="r">차이</th></tr></thead>
      <tbody>{a.map((x, j) => { const same = a[j - 1]?.no === x.no && a[j - 1].i === x.i; return <tr key={x.no + x.f + x.n} className={(now?.no === x.i.no ? 'on' : '') + (same ? ' in' : '')} onClick={() => setSel(s => ({...s, id: x.i.no}))}><td>{!same && dd(x.d)}</td><th scope="row">{!same && <button type="button" title={`${x.i.t}, ${dd(x.i.d)}에 처음 냄`}>{x.i.t}<small>{dd(x.i.d)}</small></button>}</th><td className="w" title={x.f}>{x.f}</td><td className="r w m" title={x.a}>{show(x.f, x.a)}</td><td className="r w" title={x.b}>{show(x.f, x.b)}</td><td className="r n">{x.gp}</td></tr>; })}</tbody></table></div>;
}

function Next({t, sel, setSel, now}) {
  const a = nextOf(t, sel); let y = '';
  return <div className="eh">{sel.g && <p className="lead">{sel.g} {a.length}건, {won(a.reduce((x, i) => x + (i.amt || 0), 0))} 원만 보고 있어요. <button type="button" className="open" onClick={() => setSel(s => ({...s, g: '', id: null}))}>모두 보기</button></p>}<table className="nx"><colgroup><col className="c1" /><col className="n2" /><col className="n3" /><col /><col className="c4" /><col className="c5" /></colgroup><thead><tr><th scope="col">날짜</th><th scope="col" className="r">남은 날</th><th scope="col">무슨 날</th><th scope="col">공시</th><th scope="col">상대</th><th scope="col" className="r">금액(원)</th></tr></thead>
    <tbody>{a.map(i => { const h = i.end.slice(0, 4) !== y; y = i.end.slice(0, 4); return [h && <tr key={y} className="g"><th colSpan="6" scope="rowgroup">{y}년<small>{a.filter(x => x.end.startsWith(y)).length}건</small></th></tr>, <tr key={i.no} className={now?.no === i.no ? 'on' : ''} onClick={() => setSel(s => ({...s, id: i.no}))}><td>{dd(i.end)}</td><td className="r m">{i.end === NOW ? '오늘' : `${days(NOW, i.end).toLocaleString('ko-KR')}일`}</td><td className="m">{DAY[i.ty]}</td><th scope="row"><button type="button" title={i.t}>{i.t}</button></th><td className="w" title={i.who}>{i.who || i.sub || ''}</td><td className="r n">{i.won || ''}</td></tr>]; })}</tbody></table><p className="tno">공시에 적힌 예정일이에요. 실제로는 앞당겨지거나 늦춰질 수 있고, 그때는 고친 공시가 나와요.</p></div>;
}
/* 지금 고른 건: 목록 밖의 것이면 맨 위 줄 */
export const evNow = (t, s) => { const f = s.id && evFind(t, s.id); if (s.v === 'fix') return f || fixes(t)[0]?.i; if (s.v === 'next') return f || nextOf(t, s)[0]; const a = evRows(t, s); return (f && a.find(i => i.no === f.no)) || a[0]; };
export function EvhMid({t, sel, setSel}) {
  const now = evNow(t, sel), V = {list: List, year: Year, fix: Fix, next: Next}[sel.v] || List; return <V t={t} sel={sel} setSel={setSel} now={now} />;
}
/* 위아래 화살표로 줄 옮기기 */
export const evStep = (t, s, n) => { const a = s.v === 'fix' ? fixes(t).filter(x => s.fk === 'all' || x.kd === s.fk).map(x => x.i).filter((x, i, l) => l.indexOf(x) === i) : s.v === 'next' ? nextOf(t, s) : evRows(t, s), now = evNow(t, s), i = a.findIndex(x => x.no === now?.no); return a[Math.min(Math.max(i + n, 0), a.length - 1)]?.no || null; };
/* 엑셀로 받을 표 */
export const evSheet = (t, s) => [['처음 낸 날', '갈래', '내용', '상대', '금액(원)', '크기(%)', '무엇에 견준', '끝나는 날', '고친 횟수', '원문'], ...evRows(t, s).map(i => [i.d, K[i.ty], i.t, i.who || i.sub || '', i.amt || '', i.pct || '', i.of || '', i.end || '', i.fix?.length || 0, dart(i.no)])];

/* 오른쪽: 이 공시의 처음부터 지금까지, 고친 것, 원문 줄 */
const RY = {con: '계약', inv: '투자', ma: '거래', sell: '거래', guar: '기간'};
export function EvhSide({i, more, go}) {
  if (!i) return null; const L = [[i.d, i.old ? '고친 공시부터 모음' : '처음 공시', i.no0 || i.no, []], ...(i.fix || []).filter(f => f[1] !== (i.no0 || i.no)).map(([d, no, rs]) => [d, '고친 공시', no, rs])];
  return <div className="tsrc"><h2>{i.t}</h2>{i.won && <p className="big">{i.most ? '최대 ' : ''}{i.won}<small>원</small></p>}<p className="chw">{[i.pct && `${i.of}의 ${i.pct}%`, i.sub && `${i.sub}가 낸 것`.replace(/([가-힣])가 낸/, (m, c) => `${c}${(c.charCodeAt(0) - 44032) % 28 ? '이' : '가'} 낸`), i.old && (i.old === 1 ? '전에 낸 공시를 고친 것' : `${String(i.old).slice(0, 4)}년에 처음 낸 공시`)].filter(Boolean).join(', ')}</p>
    <ol className="thr">{L.map(([d, a, no, rs]) => <li key={no}><time>{d.slice(0, 4)}년 {+d.slice(4, 6)}월 {+d.slice(6)}일</time><b><a href={dart(no)} target="_blank" rel="noopener noreferrer">{a}</a></b>{rs.length > 0 && <dl className="chg">{rs.map(([f, x, y], n) => <div key={n}><dt>{f.replace(/\(원\)/g, '')}</dt><dd><s>{show(f, x)}</s> {show(f, y)}{gap(f, x, y) && <em>{gap(f, x, y)}</em>}</dd></div>)}</dl>}</li>)}
      {i.end && i.end > L.at(-1)[0] && <li className={i.end > NOW ? 'fut' : ''}><time>{i.end.slice(0, 4)}년 {+i.end.slice(4, 6)}월 {+i.end.slice(6)}일</time><b>{DAY[i.ty] || '끝날 예정'}</b>{i.e0 && i.e0 !== i.end && <p>처음에는 {dd(i.e0)}이었어요. {gap('', `${i.e0.slice(0, 4)}-${i.e0.slice(4, 6)}-${i.e0.slice(6)}`, `${i.end.slice(0, 4)}-${i.end.slice(4, 6)}-${i.end.slice(6)}`)}</p>}</li>}</ol>
    {more}{i.raw?.length > 0 && <><h3>원문</h3><div className="oline erw">{i.raw.map(([a, b]) => <div key={a}><span>{a}</span><b>{b}</b></div>)}</div></>}
    <a className="open" href={dart(i.no)} target="_blank" rel="noopener noreferrer">{i.fix ? '마지막으로 고친 공시 열기' : '공시 원문 열기'}</a>{go}</div>;
}

/* 개요가 쓰는 것: 분기가 끝난 뒤의 큰 공시, 숫자를 고친 공시, 아직 끝나지 않은 계약과 투자 */
export const evAfter = (t, d) => all(t).filter(i => i.d > d && i.amt && !['div', 'give'].includes(i.ty)).sort((a, b) => b.amt - a.amt);
export const evFixed = (t, d) => { const o = {}; fixes(t).filter(x => x.d > d && x.kd === 'amt' && NUM(x.a) && NUM(x.b) && Math.abs(NUM(x.b) / NUM(x.a) - 1) >= .01).forEach(x => { const g = Math.abs(NUM(x.b) / NUM(x.a) - 1); if (!o[x.no] || g > o[x.no].g) o[x.no] = {...x, g}; }); return Object.values(o); };
export const evLive = t => { const g = {}; all(t).filter(i => ['con', 'inv', 'ma'].includes(i.ty) && i.end > NOW && (i.amt || i.ty === 'ma') && !(i.ty === 'ma' && i.sub)).forEach(i => { const k = i.ty === 'con' ? i.t.replace(/ ?\d+(척|기)$/, '').replace(/^초대형 원유운반선$/, '초대형 유조선').replace(/^초대형 LPG.*/, 'LPG 운반선') : i.no; (g[k] ??= {k, ty: i.ty, a: []}).a.push(i); }); return Object.values(g).map(x => ({...x, amt: x.a.reduce((s, i) => s + (i.amt || 0), 0), s: x.a.map(i => i.s || i.d).sort()[0], e: x.a.map(i => i.end).sort().at(-1), next: x.a.map(i => i.end).sort()[0]})).sort((a, b) => b.amt - a.amt); };

export const evAll = all;
