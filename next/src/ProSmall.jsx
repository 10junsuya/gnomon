// Pro의 작은 화면들: 자료함, 내 회사, 작업 폴더, 관계 찾기, 두 회사 관계, 바뀐 것, 출처 목록
import {useState, useId} from 'react';
import S from './prosmall.json';
import CH from './chain.json';
import all from './vsall.json';
import {pro} from './pro';
import {ProShell} from './ProMore';

const Q = new URLSearchParams(location.search);
const L = all.labels, ix = k => L.findIndex(l => l.startsWith(k)), v = (t, k) => all.co[t] ? all.co[t].r[ix(k)] : '';
const LIST = Object.entries(all.co).map(([t, c]) => ({t, n: c.n}));
const BYNAME = Object.fromEntries(LIST.map(c => [c.n, c.t]));
const blank = x => !x || x.length < 2 && isNaN(parseFloat(x));

function Pick({label, onPick, placeholder}) {
  const [q, setQ] = useState(''); const [i, setI] = useState(0); const id = useId();
  const hits = q ? LIST.filter(c => c.n.includes(q) || c.t.toLowerCase().includes(q.toLowerCase())).slice(0, 7) : [];
  const take = c => { onPick(c.t); setQ(''); };
  return (
    <div className="combo">
      <label className="find">{label}<input className="field" role="combobox" aria-expanded={hits.length > 0} aria-controls={id} aria-activedescendant={hits.length ? id + i : undefined} value={q} placeholder={placeholder} autoComplete="off"
        onChange={e => { setQ(e.target.value); setI(0); }}
        onKeyDown={e => { if (e.key === 'ArrowDown') { e.preventDefault(); setI(x => Math.min(x + 1, hits.length - 1)); } if (e.key === 'ArrowUp') { e.preventDefault(); setI(x => Math.max(x - 1, 0)); } if (e.key === 'Enter' && hits[i]) { e.preventDefault(); take(hits[i]); } if (e.key === 'Escape') setQ(''); }} /></label>
      {hits.length > 0 && <ul className="opts" role="listbox" id={id}>{hits.map((c, k) => <li key={c.t} id={id + k} role="option" aria-selected={k === i} onMouseEnter={() => setI(k)} onMouseDown={e => { e.preventDefault(); take(c); }}><b>{c.n}</b><span>{c.t}</span></li>)}</ul>}
    </div>);
}

export function ProBoard() {
  const [items, setItems] = useState([]); const [co, setCo] = useState(''); const [scope, setScope] = useState('회사 전체 (항상 최신)'); const [memo, setMemo] = useState('');
  const add = e => { e.preventDefault(); if (!co && !memo.trim()) return; setItems(x => [...x, {co, scope, memo: memo.trim()}]); setCo(''); setMemo(''); };
  return (
    <ProShell on="today" title="자료함" lead={`${pro.folder}. 담은 자료 ${items.length}개`}>
      <form className="addev" onSubmit={add}>
        <Pick label="회사" onPick={setCo} placeholder={co ? all.co[co].n : '회사 이름이나 기호'} />
        <label className="find">범위<select className="field" value={scope} onChange={e => setScope(e.target.value)}>{['회사 전체 (항상 최신)', '특정 연도', '특정 분기'].map(x => <option key={x}>{x}</option>)}</select></label>
        <label className="find grow">메모<input className="field" value={memo} onChange={e => setMemo(e.target.value)} autoComplete="off" placeholder="왜 담았는지 적어 두세요" /></label>
        <button className="btn pri">담기</button>
      </form>
      {items.length ? <div className="tblwrap"><table className="tbl"><thead><tr><th>회사</th><th>범위</th><th>메모</th><th><span className="sr">빼기</span></th></tr></thead>
        <tbody>{items.map((x, i) => <tr key={i}><th scope="row">{x.co ? all.co[x.co].n : '메모만'}</th><td>{x.scope}</td><td className="wrap">{x.memo}</td><td className="num"><button type="button" className="btn sm" onClick={() => setItems(a => a.filter((_, k) => k !== i))}>빼기</button></td></tr>)}</tbody></table></div>
        : <div className="empty"><p>아직 담은 자료가 없어요. 위에서 회사를 고르거나 회사 찾기에서 담아요.</p><a className="btn sm" href="?s=pro&p=find">회사 찾기</a></div>}
    </ProShell>);
}

const MEF = [['rev4', '최근 4분기 매출'], ['op4', '최근 4분기 영업이익'], ['ni4', '최근 4분기 순이익'], ['rev4p', '1년 전 4분기 매출'], ['eq', '자본총계'], ['assets', '자산총계'], ['liab', '부채총계']];
export function ProMe() {
  const [me, setMe] = useState({t: 'SKHY'}); const [val, setVal] = useState({}); const [name, setName] = useState(''); const [saved, setSaved] = useState(false);
  const has = me && me.t && !blank(v(me.t, '매출'));
  return (
    <ProShell on="today" title="내 회사" lead={`${pro.folder}. 이 브라우저 안에만 저장해요.`}>
      <div className="split mesplit">
        <section><h2>노몬에 있는 회사에서 고르기</h2>
          <p className="mut">지금 내 회사: <b>{me ? (me.t ? all.co[me.t].n : me.name) : '정하지 않음'}</b></p>
          <div className="addev"><Pick label="회사" onPick={t => { setMe({t}); setSaved(false); }} placeholder="회사 이름이나 기호" /><button type="button" className="btn" onClick={() => setMe(null)}>지우기</button></div>
          {me && me.t && !has && <p className="alert" role="status"><b>{all.co[me.t].n}는 노몬에 분기 숫자가 없어요</b><span>비교 표의 내 회사 줄과 실적 발표 준비가 비어 있어요. 옆의 칸에 직접 넣으면 밸류업 진단에서 비교 묶음과 나란히 볼 수 있어요.</span></p>}
        </section>
        <section><h2>직접 넣기</h2><p className="mut">단위는 억 원이에요. 비상장 회사나 노몬에 숫자가 없는 회사에 써요.</p>
          <form className="mef" onSubmit={e => { e.preventDefault(); setMe({name: name.trim() || '내 회사', v: val}); setSaved(true); }}>
            <label className="find">회사 이름<input className="field" value={name} onChange={e => setName(e.target.value)} placeholder="내 회사" autoComplete="off" /></label>
            {MEF.map(([k, l]) => <label className="find" key={k}>{l}<input className="field" inputMode="decimal" value={val[k] ?? ''} onChange={e => setVal(x => ({...x, [k]: e.target.value}))} autoComplete="off" /></label>)}
            <div className="acts"><button type="button" className="btn" disabled>엑셀에서 읽기 (시안에서는 준비 중)</button><button className="btn pri">저장</button></div>
            {saved && <p className="count2" role="status">저장했어요. 이 시안에서는 화면을 떠나면 사라져요.</p>}
          </form></section>
      </div>
    </ProShell>);
}

export function ProFolder() {
  const [rows, setRows] = useState([{name: pro.folder, mode: '기획, 전략, IR', peers: 4, board: 0, cal: 1, ev: 0, qs: 0, me: pro.me, open: true}]);
  const [name, setName] = useState(''); const [mode, setMode] = useState('기획, 전략, IR');
  return (
    <ProShell on="today" title="작업 폴더" lead={`${rows.length}개. 이 브라우저 안에만 저장해요.`}>
      <form className="addev" onSubmit={e => { e.preventDefault(); if (!name.trim()) return; setRows(r => [...r, {name: name.trim(), mode, peers: 0, board: 0, cal: 1, ev: 0, qs: 0, me: '정하지 않음'}]); setName(''); }}>
        <label className="find grow">새 폴더 이름<input className="field" value={name} onChange={e => setName(e.target.value)} placeholder="예: 3분기 실적 발표" autoComplete="off" /></label>
        <label className="find">모드<select className="field" value={mode} onChange={e => setMode(e.target.value)}><option>기획, 전략, IR</option><option>컨설턴트, 리서치</option></select></label>
        <button className="btn pri">만들기</button>
      </form>
      <div className="tblwrap"><table className="tbl"><thead><tr><th>폴더</th><th>모드</th><th className="num">비교 묶음</th><th className="num">자료함</th><th className="num">달력</th><th className="num">일정</th><th className="num">질문</th><th>내 회사</th><th><span className="sr">하기</span></th></tr></thead>
        <tbody>{rows.map((r, i) => <tr key={i}><th scope="row">{r.name}{r.open && <span className="chip on">열려 있음</span>}</th><td>{r.mode}</td><td className="num">{r.peers}</td><td className="num">{r.board}</td><td className="num">{r.cal}</td><td className="num">{r.ev}</td><td className="num">{r.qs}</td><td>{r.me} <a className="lk" href="?s=pro&p=me">바꾸기</a></td>
          <td className="num">{r.open ? <a className="btn sm" href="?s=pro">열기</a> : <button type="button" className="btn sm" onClick={() => setRows(a => a.filter((_, k) => k !== i))}>지우기</button>}</td></tr>)}</tbody></table></div>
      <p className="more"><button type="button" className="btn" disabled>폴더 전체를 파일로 받기</button><button type="button" className="btn" disabled>파일에서 가져오기</button><span className="mut">이 두 가지는 시안에서 준비 중이에요.</span></p>
    </ProShell>);
}

function reverse(t) { const n = all.co[t].n, out = []; for (const [k, c] of Object.entries(CH)) { if (k === t) continue; for (const r of c.up) if (r[0] === n) out.push([k, c.n, `${n}에서 사 온다`, r[1]]); for (const r of c.down) if (r[0] === n) out.push([k, c.n, `${n}에 판다`, r[1]]); } return out; }
export function ProRel() {
  const t = all.co[Q.get('t')] ? Q.get('t') : 'NVDA', u = all.co[Q.get('u')] ? Q.get('u') : '';
  const c = CH[t] || {n: all.co[t].n, role: '', one: v(t, '하는 일'), up: [], down: [], lab: ['사 오는 곳', '파는 곳']};
  if (u) {
    const what = ((CH[t] || {}).down || []).find(r => r[0] === all.co[u].n), back = ((CH[u] || {}).up || []).find(r => r[0] === all.co[t].n);
    const Side = ({k, title}) => <section><h2>{title}: {all.co[k].n}</h2><dl className="dl side">{[['전체 매출 (최근 4개 분기)', '최근 4개 분기'], ['최근 분기 매출', '매출'], ['영업이익률', '영업이익률'], ['매출, 1년 전 같은 분기 대비', '매출, 1년 전']].map(([l, q]) => <div key={l}><dt>{l}</dt><dd>{blank(v(k, q)) ? <span className="mut">공시에 없음</span> : v(k, q)}</dd></div>)}</dl><a className="lk" href={'?s=pro&p=rel&t=' + k}>{all.co[k].n}의 모든 관계 보기</a></section>;
    return (
      <ProShell on="find" title={`${all.co[t].n} → ${all.co[u].n}`} lead={(what && what[1]) || (back && back[1]) || '무엇을 거래하는지는 적혀 있지 않아요'} acts={<a className="btn" href={`?s=pro&p=rel&t=${u}&u=${t}`}>방향 바꾸기</a>}>
        <p className="alert" role="status"><b>이 관계는 아직 가장 낮은 등급의 정보예요</b><span>관계가 있다는 사실은 노몬이 정리한 것이고, 공시 원문 대조는 아직 하지 않았어요. 거래 금액과 비중은 공시에서 찾지 못했어요. 아래 숫자는 두 회사 각자의 전체 실적이지, 둘 사이의 거래 금액이 아니에요.</span></p>
        <section className="band"><h2>확인한 것과 못 한 것</h2>
          <dl className="dl chk">{[['둘 사이 거래 금액', '공시에 없음'], ['파는 쪽이 상대 이름을 적었나', what ? `예 (노몬 정리, ${all.co[t].n} 쪽 목록)` : '아니요'], ['사는 쪽이 상대 이름을 적었나', back ? `예 (노몬 정리, ${all.co[u].n} 쪽 목록)` : '아니요'], ['공시 원문 대조', '확인 전']].map(([a, b]) => <div key={a}><dt>{a}</dt><dd>{b}</dd></div>)}</dl></section>
        <div className="vcols"><Side k={t} title="파는 쪽" /><Side k={u} title="사는 쪽" /></div>
      </ProShell>);
  }
  const rev = reverse(t);
  const Row = ({r, dir}) => { const k = BYNAME[r[0]]; return <tr><th scope="row">{k ? <a href={`?s=pro&p=rel&t=${dir === 'up' ? k : t}&u=${dir === 'up' ? t : k}`}>{r[0]}</a> : r[0]}</th><td className="wrap">{r[1]}</td><td className="mut">노몬 정리</td></tr>; };
  return (
    <ProShell on="find" title="관계 찾기" lead="한 회사를 가운데 두고 상대를 골라요. 상대를 누르면 두 회사 사이의 관계 화면이 열려요.">
      <div className="addev"><Pick label="가운데 둘 회사" onPick={k => { location.search = '?s=pro&p=rel&t=' + k; }} placeholder={c.n} /></div>
      <section className="band"><h2>{c.n} <span className="chip">{t}</span></h2><p className="how">{c.role}</p><p className="relone">{c.one}</p></section>
      <div className="vcols">
        <section><h2>{c.lab[0]} {c.up.length}</h2>{c.up.length ? <div className="tblwrap"><table className="tbl"><tbody>{c.up.map(r => <Row key={r[0]} r={r} dir="up" />)}</tbody></table></div> : <p className="mut">정리된 곳이 없어요.</p>}</section>
        <section><h2>{c.lab[1]} {c.down.length}</h2>{c.down.length ? <div className="tblwrap"><table className="tbl"><tbody>{c.down.map(r => <Row key={r[0]} r={r} dir="down" />)}</tbody></table></div> : <p className="mut">정리된 곳이 없어요.</p>}</section>
      </div>
      <section className="gtext"><h2>이 회사를 거래 상대로 적은 회사 {rev.length}</h2>
        {rev.length ? <div className="tblwrap"><table className="tbl"><thead><tr><th>회사</th><th>그 회사 쪽에서 본 관계</th><th>무엇을</th></tr></thead><tbody>{rev.map((r, i) => <tr key={i}><th scope="row"><a href={'?s=pro&p=rel&t=' + r[0]}>{r[1]}</a><span className="chip">{r[0]}</span></th><td>{r[2]}</td><td className="wrap">{r[3]}</td></tr>)}</tbody></table></div> : <p className="mut">없어요.</p>}</section>
    </ProShell>);
}

export function ProNews() {
  const [kind, setKind] = useState('');
  const rows = S.news.filter(r => !kind || r[2] === kind);
  return (
    <ProShell on="out" title="바뀐 것" lead={`${S.newsSub.replace(' · ', ', ')}. 이 시안에는 최근 ${S.news.length}건만 옮겼어요.`}>
      <div className="filters"><div className="seg" role="group" aria-label="종류">{[['', '전체'], ['공식', '공식'], ['보도', '보도']].map(([k, n]) => <button key={k} type="button" aria-pressed={kind === k} onClick={() => setKind(k)}>{n}</button>)}</div><span className="count" role="status">{rows.length}건</span></div>
      <div className="tblwrap"><table className="tbl"><thead><tr><th>날짜</th><th>회사</th><th>종류</th><th>무슨 일</th><th>출처</th></tr></thead>
        <tbody>{rows.map((r, i) => <tr key={i}><td className="fig">{r[0]}</td><th scope="row">{r[1]}</th><td><span className={'chip' + (r[2] === '공식' ? ' on' : '')}>{r[2]}</span></td><td className="wrap">{r[3]}</td><td className="mut wrap">{r[4]}</td></tr>)}</tbody></table></div>
      <ul className="notes"><li>'공식'은 회사 발표나 공시, '보도'는 언론 보도예요. 거래 관계나 계약이 바뀐 것을 자동으로 잡아내는 기능은 아직 없고, 정리된 소식을 모아 보여 줘요.</li></ul>
    </ProShell>);
}
export function ProSrc() {
  return (
    <ProShell on="out" title="출처 목록" lead={`${S.srcSub.replace(/ · /g, ', ')}. 이 시안에는 많이 쓰인 ${S.src.length}곳만 옮겼어요.`}>
      <div className="tblwrap"><table className="tbl"><thead><tr><th>사이트</th><th className="num">문서 수</th><th>쓰인 회사</th><th>예시</th></tr></thead>
        <tbody>{S.src.map((r, i) => <tr key={i}><th scope="row">{r[0]}</th><td className="num fig">{r[1]}</td><td className="wrap">{r[2]}</td><td className="mut wrap">{r[3]}</td></tr>)}</tbody></table></div>
      <ul className="notes"><li>소식과 제품 정보에 달린 출처를 모았어요. 분기 실적의 출처는 모두 미국 증권거래위원회(SEC) 공시 데이터예요.</li></ul>
    </ProShell>);
}
