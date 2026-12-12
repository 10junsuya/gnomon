// Pro의 실적 발표 준비와 달력
import {useState, lazy, Suspense} from 'react';
import C from './call.json';
import M from './macro.json';
import {pro} from './pro';
import {ProShell} from './ProMore';
const ProDate = lazy(() => import('./ProDate'));

const TODAY = pro.date;
const fix = s => s.replace('달러으로', '달러로');
const copy = t => { try { navigator.clipboard.writeText(t); } catch { /* 복사를 못 쓰는 환경 */ } };

export function ProCallPage() {
  const [demo, setDemo] = useState(new URLSearchParams(location.search).get('demo') === '1');
  const [asked, setAsked] = useState([]);
  const [grade, setGrade] = useState('');
  const [note, setNote] = useState('');
  if (!demo) return (
    <ProShell on="call" title="실적 발표 준비" lead={`${pro.folder}. 내 회사 ${pro.me}`}>
      <div className="empty big"><p><b>{pro.me}는 분기 실적이 아직 다섯 분기가 안 돼요.</b></p><p>대본 뼈대와 예상 질문은 분기 실적이 다섯 분기 넘게 있어야 만들어져요. 지금 노몬에는 {pro.me}의 분기 숫자가 들어 있지 않아요.</p>
        <button type="button" className="btn sm" onClick={() => setDemo(true)}>마이크론으로 예시 보기</button></div>
    </ProShell>);
  const qs = C.qs.map(([g, q], i) => ({g, q, i})).filter(x => !grade || x.g === grade);
  const script = C.script.map(([a, b, t]) => [a, b, fix(t)]);
  return (
    <ProShell on="call" title="실적 발표 준비" lead={`예시: ${C.sub}`}
      acts={<><button type="button" className="btn" onClick={() => copy(script.map(s => `[${s[0]}] ${s[2]}`).join('\n\n'))}>대본 복사</button><button type="button" className="btn pri" onClick={() => copy(C.qs.map((x, i) => `${i + 1}. ${x[1]}`).join('\n'))}>질문 목록 복사</button></>}>
      <p className="alert" role="status"><b>내 회사가 아니라 예시예요</b><span>내 회사 {pro.me}는 분기 숫자가 없어서, 화면 모양을 보여 드리려고 마이크론으로 채웠어요. <button type="button" className="linkb" onClick={() => setDemo(false)}>내 회사로 돌아가기</button></span></p>
      <div className="split callsplit">
        <section aria-labelledby="sc">
          <h2 id="sc">대본 뼈대</h2>
          <ol className="script">{script.map(([sec, who, t]) => { const blank = t === '직접 쓰기'; return (
            <li key={sec}><div className="shead"><b>{sec}</b><span className="chip">{who}</span></div>
              {blank ? <textarea className="field area" rows={2} placeholder="직접 써 넣는 칸이에요" aria-label={sec + ' 내용'} /> : <p>{t.replace(' 원인 직접 쓰기', '')}</p>}
              {t.includes('원인 직접 쓰기') && <textarea className="field area" rows={2} placeholder="원인을 직접 써 넣는 칸이에요" aria-label={sec + ' 원인'} />}</li>); })}</ol>
          <p className="note">숫자가 든 문장은 공시값과 계산값으로 채운 것이에요. 원인, 사업별 설명, 전망은 회사가 직접 써야 해요.</p>
        </section>
        <aside>
          <div className="bhd"><h2>{C.qhead}</h2>
            <div className="seg" role="group" aria-label="등급 고르기">{[['', '전체'], ['1등급', '1등급'], ['2등급', '2등급']].map(([k, n]) => <button key={k} type="button" aria-pressed={grade === k} onClick={() => setGrade(k)}>{n}</button>)}</div></div>
          <ul className="qs">{qs.map(x => (
            <li key={x.i}><label><input type="checkbox" checked={asked.includes(x.i)} onChange={() => setAsked(a => a.includes(x.i) ? a.filter(y => y !== x.i) : [...a, x.i])} aria-label="실제로 나온 질문으로 표시" />
              <span><span className={'chip' + (x.g === '1등급' ? ' on' : '')}>{x.g}</span>{x.q}</span></label></li>))}</ul>
          <h2 className="mt">발표 뒤 되짚기</h2>
          <p className="lead2">예상한 {C.qs.length}개 가운데 {asked.length}개가 나왔어요.</p>
          <p className="mut">발표가 끝난 뒤 실제로 나온 질문에 표시하면 여기에 세어져요.</p>
          <label className="find mt2">예상 못 한 질문<textarea className="field area" rows={2} value={note} onChange={e => setNote(e.target.value)} placeholder="다음 분기 준비에 쓸 수 있게 적어 두세요" /></label>
        </aside>
      </div>
    </ProShell>);
}

const WD = ['일', '월', '화', '수', '목', '금', '토'];
const dayK = d => { const x = new Date(d + 'T00:00:00'); return `${x.getMonth() + 1}월 ${x.getDate()}일 ${WD[x.getDay()]}요일`; };
export function ProCalPage() {
  const [ym, setYm] = useState(TODAY.slice(0, 7));
  const [mine, setMine] = useState([]);
  const [withNomon, setWithNomon] = useState(true);
  const [open, setOpen] = useState(false);
  const [d, setD] = useState(TODAY); const [title, setTitle] = useState('');
  const [y, m] = ym.split('-').map(Number);
  const first = new Date(y, m - 1, 1), n = new Date(y, m, 0).getDate();
  const cells = [...Array(first.getDay()).fill(null), ...Array.from({length: n}, (_, i) => `${ym}-${String(i + 1).padStart(2, '0')}`)];
  while (cells.length % 7) cells.push(null);
  const peers = ['MU', 'SNDK', 'WDC', 'STX'];
  const nomon = withNomon ? M.events.filter(e => peers.includes(e.t)).map(e => ({d: e.d, title: e.title, kind: 'nomon', when: e.when})) : [];
  const all = [...mine.map(e => ({...e, kind: 'mine'})), ...nomon];
  const of = x => all.filter(e => e.d === x);
  const move = k => { const x = new Date(y, m - 1 + k, 1); setYm(`${x.getFullYear()}-${String(x.getMonth() + 1).padStart(2, '0')}`); };
  const coming = all.filter(e => e.d >= TODAY).sort((a, b) => a.d.localeCompare(b.d));
  const add = e => { e.preventDefault(); if (!title.trim()) return; setMine(v => [...v, {d, title: title.trim()}]); setTitle(''); setOpen(false); setYm(d.slice(0, 7)); };
  return (
    <ProShell on="cal" title="달력" lead={`${pro.folder}. 내 일정과 비교 묶음 회사의 발표 일정을 한 달력에 놓았어요.`}
      acts={<button type="button" className="btn pri" onClick={() => setOpen(o => !o)} aria-expanded={open}>일정 넣기</button>}>
      {open && <form className="addev" onSubmit={add}>
        <div className="dlg-date"><Suspense fallback={<label className="find">날짜<input className="field" type="date" value={d} onChange={e => setD(e.target.value)} /></label>}><ProDate label="날짜" value={d} onChange={v => v && setD(v)} /></Suspense></div>
        <label className="find grow">제목<input className="field" value={title} onChange={e => setTitle(e.target.value)} placeholder="예: 3분기 실적 발표" autoComplete="off" /></label>
        <button className="btn pri">달력에 넣기</button><button type="button" className="btn" onClick={() => setOpen(false)}>닫기</button>
      </form>}
      <div className="mwrap">
        <div className="mcal">
          <div className="mnav"><button type="button" className="btn sm" onClick={() => move(-1)}>이전 달</button><h2 aria-live="polite">{y}년 {m}월</h2><button type="button" className="btn sm" onClick={() => move(1)}>다음 달</button>
            <button type="button" className="btn sm" onClick={() => setYm(TODAY.slice(0, 7))}>오늘</button>
            <label className="check push"><input type="checkbox" checked={withNomon} onChange={e => setWithNomon(e.target.checked)} />비교 묶음 회사 일정 같이 보기</label></div>
          <div className="mgrid" role="grid" aria-label={`${y}년 ${m}월`}>
            {WD.map(w => <div key={w} className="mwd" role="columnheader">{w}</div>)}
            {cells.map((x, i) => x ? (
              <div key={x} className={'mday still' + (x === TODAY ? ' today' : '') + (x < TODAY ? ' past' : '')}>
                <span className="mnum">{+x.slice(8)}</span>
                {of(x).slice(0, 3).map((e, k) => <span key={k} className={'mev ' + (e.kind === 'mine' ? 't-mine' : 't-earn')}>{e.title.length > 9 ? e.title.slice(0, 8) + '…' : e.title}</span>)}
              </div>) : <div key={i} className="mday off" />)}
          </div>
          <p className="key mkey"><span><b className="k-mine" />내 일정</span><span><b className="k-earn" />비교 묶음 회사 일정</span></p>
        </div>
        <aside aria-live="polite">
          <h2>다가오는 일정</h2>
          {coming.length ? <ul className="cev">{coming.map((e, i) => <li key={i}><span className={'chip ' + (e.kind === 'mine' ? 't-mine' : 't-earn')}>{e.kind === 'mine' ? '내 일정' : '회사'}</span><div><b>{e.title}</b><p className="mut">{dayK(e.d)}{e.when ? ` · ${e.when}` : ''}</p></div></li>)}</ul>
            : <div className="empty"><p>다가오는 일정이 없어요.</p><button type="button" className="btn sm" onClick={() => setOpen(true)}>일정 넣기</button></div>}
        </aside>
      </div>
      <ul className="notes"><li>이 시안에서 넣은 일정은 화면을 떠나면 사라져요. 실제 앱에서는 폴더에 저장돼요.</li></ul>
    </ProShell>);
}
