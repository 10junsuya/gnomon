// 로그인, 관심 기업 옮기기, 계정, 구독 관리와 해지. 데스크의 오른쪽 칸에서 한다. 시안: 방향 가
import {OLDCO} from './oldco.js';
import {useEffect, useRef, useState} from 'react';
import {useAcct, go, signIn, signOut, move, cancel, resume, quit, waiting, list} from './acct.js';
import {Plan, Pay, Blank, won, day, dates} from './ProPlan';
import './proacct.css';

/* 단추: 기다릴 때 글이 바뀌어도 폭은 그대로 */
export function Btn({pri, full, small, w, wait, children, ...p}) {
  return <button type="button" className={`ac-b${pri ? ' pri' : ''}${full ? ' full' : ''}${small ? ' s' : ''}${wait ? ' wait' : ''}`} {...p} disabled={wait || p.disabled}><span className="t">{children}</span>{w && <span className="w" aria-hidden={!wait}><i aria-hidden="true" />{w}</span>}</button>;
}
/* 누르고 기다리고 답을 보여 주는 일. 답이 온 뒤에도 화면이 남아 있을 때만 적는다 */
export function useDo() {
  const [s, set] = useState({}), live = useRef(true); useEffect(() => { live.current = true; return () => { live.current = false; }; }, []);
  return [s, async (k, f) => { set({k, wait: 1}); const r = await f(); if (live.current) set(r?.ok ? {} : {k, ...r}); return r; }];
}
export const Say = ({s, k}) => <p className="ac-say" role="status">{s.say && !s.wait && (!k || k.includes(s.k)) ? s.say : ''}</p>;
export const Tab = ({t, x = 1}) => <div className="ac-tab"><b>{t}</b>{x ? <button type="button" className="ac-ln" onClick={() => go('')}>닫기</button> : null}</div>;
export const Row = ({h, r}) => <div className="tco ac-tco"><h1 tabIndex={-1}>{h}</h1><span className="r">{r}<button type="button" className="ac-ln" onClick={() => go('')}>닫기</button></span></div>;
const nameOf = c => window.PROKR?.co?.[c]?.[0] || OLDCO[c] || c;

/* 공식 단추로 바꿀 자리. 구글: 흰 바탕 #FFFFFF, 테두리 #747775, 받은 G 로고 그대로. 카카오: 바탕 #FEE500, 말풍선 기호, 모서리 12px, "카카오 로그인". 로고는 두 회사가 주는 파일만 쓰고 그리지 않는다 */
const VIA = [['google', '구글로 계속하기', '구글 창에서 기다리고 있어요'], ['kakao', '카카오로 계속하기', '카카오 창에서 기다리고 있어요']];
function Social({st, after}) {
  const [s, run] = useDo(), k = st === 'wait' ? 'google' : s.wait ? s.k : '';
  const sh = (v, here) => run(v, () => signIn(v, here)).then(r => { if (r?.ok) after?.(); }), no = s.why === 'blocked' || st === 'blocked';
  return <><div className="ac-stk">{no && <div className="ac-note" role="alert"><b>브라우저가 로그인 창을 막았어요</b>창 없이 이 화면에서 이어 갈 수 있어요.<div className="ac-row"><Btn onClick={() => sh(s.k || 'google', true)}>이 화면에서 계속하기</Btn></div></div>}{VIA.map(([v, n, w]) => <Btn key={v} full w={w} wait={k === v} disabled={!!k} onClick={() => sh(v)}>{n}</Btn>)}</div>{!no && <Say s={s} />}</>;
}
function Login({st}) {
  return <aside className="ac-side" aria-label="로그인"><Tab t="로그인" /><section><h1 tabIndex={-1}>보던 화면에서 바로 로그인해요</h1><p>처음이면 계정이 새로 만들어져요.</p><Social st={st} /></section>
    <section><table><thead><tr><th scope="col">남는 곳</th><th scope="col">지금</th><th scope="col">로그인하면</th></tr></thead><tbody>{['관심 기업', '저장한 질문'].map(x => <tr key={x}><th scope="row">{x}</th><td>이 브라우저</td><td><b>계정</b></td></tr>)}</tbody></table>
      <p className="ac-gap">공시 전에 넣은 숫자와 실적 발표 메모, 대본은 계정에 올라가지 않고 이&nbsp;컴퓨터에만 남아요.</p><p className="ac-gap"><button type="button" className="ac-ln" onClick={() => go('plan')}>요금 보기</button></p></section></aside>;
}
/* 관심 기업에 넣기를 눌렀을 때 */
function Ask({ask, shut}) {
  const box = useRef(null), r = ask.by.getBoundingClientRect(), done = useRef(false);
  useEffect(() => { const d = box.current; try { d.showModal(); } catch { d.setAttribute('open', ''); } }, []);
  const close = () => { if (done.current) return; done.current = true; shut(); setTimeout(() => ask.by.focus?.(), 0); };
  const hide = () => { try { box.current.close(); } catch { /* 대화창을 모르는 브라우저 */ } close(); };
  return <dialog ref={box} className="ac-dlg at" style={{'--x': `${Math.max(16, Math.min(r.left, innerWidth - 436))}px`, '--y': `${r.bottom + 8}px`}} aria-labelledby="ac-ask" onClose={close}>
    <h2 id="ac-ask">{ask.name}{(ask.name.charCodeAt(ask.name.length - 1) - 0xac00) % 28 > 0 ? '을' : '를'} 어디에 남길까요?</h2>
    <h3>계정에 남기기</h3><p>다른 컴퓨터에서 로그인해도 같은 목록이 보여요.</p><Social after={() => { ask.run(); hide(); }} />
    <h3 className="ac-hr">이 브라우저에만 남기기</h3><p>로그인하지 않아도 돼요. 브라우저 기록을 지우면 목록도 지워져요.</p><Btn full onClick={() => { ask.run(); hide(); }}>로그인 없이 넣기</Btn>
    <button type="button" className="ac-ln x" onClick={hide}>닫기</button></dialog>;
}
/* 처음 로그인한 뒤 */
function Move({st, got}) {
  const [L] = useState(waiting), [s, run] = useDo(), w = L?.watch || [], f = L?.find || [], done = st === 'done', wait = st === 'wait' || s.wait, all = [w.length && `관심 기업 ${w.length}곳`, f.length && `저장한 질문 ${f.length}개`].filter(Boolean).join('과 ');
  const n = done && got ? [got.watch && `관심 기업 ${got.watch}곳`, got.find && `저장한 질문 ${got.find}개`].filter(Boolean).join('과 ') : all;
  if (!all && !done) return <aside className="ac-side" aria-label="옮기기"><Tab t="옮기기" /><section><h1 tabIndex={-1}>옮길 것이 없어요</h1><p>이 브라우저에 모아 둔 관심 기업과 질문이 없어요.</p></section></aside>;
  return <aside className="ac-side" aria-label="옮기기"><Tab t="옮기기" /><section><h1 tabIndex={-1}>{done ? (n ? `${n}${n.endsWith('개') ? '를' : '을'} 계정으로 옮겼어요` : '옮길 것이 없었어요') : `이 브라우저에 있던 ${all}${all.endsWith('개') ? '를' : '을'} 옮길까요?`}</h1><p>{done ? '다른 컴퓨터에서 로그인해도 보여요.' : '계정으로 옮기면 다른 컴퓨터에서도 보여요.'}</p>
    <ul className="ac-list">{w.map(c => <li key={c}><b>{nameOf(c)}</b><span>{c}</span></li>)}{f.map(q => <li key={q.id}><b>{q.n}</b><span>질문</span></li>)}</ul>
    {done ? <Btn pri onClick={() => go('')}>보던 화면으로</Btn> : <div className="ac-row"><Btn pri w="옮기고 있어요" wait={wait} onClick={() => run('y', () => move(true))}>옮기기</Btn><Btn disabled={wait} onClick={() => run('n', () => move(false))}>옮기지 않기</Btn></div>}<Say s={s} />
    {!done && <p className="mu">옮기지 않아도 이 브라우저에는 그대로 있어요.</p>}</section><section><p>공시 전에 넣은 숫자와 실적 발표 메모, 대본은 옮기지 않아요. 이&nbsp;컴퓨터에만 남아요.</p></section></aside>;
}
const Nav = ({c}) => <nav className="ac-nav" aria-label="계정">{[['acct', '계정'], ['sub', '구독과 결제'], ['plan', '요금']].map(([k, n]) => <button key={k} type="button" aria-current={k === c ? 'page' : undefined} onClick={() => go(k)}>{n}</button>)}</nav>;
function Acct({st, me}) {
  const [L] = useState(() => (me.id === 'look' ? waiting() : {watch: list('watch'), find: list('find')})), [s, run] = useDo(), [ask, setAsk] = useState(st === 'leave'), box = useRef(null), w = L.watch, f = L.find;
  useEffect(() => { if (ask) try { box.current.showModal(); } catch { box.current?.setAttribute('open', ''); } }, [ask]);
  const down = () => window.__desk.saveXlsx([['무엇', '이름', '종목 번호나 저장한 날'], ...w.map(c => ['관심 기업', nameOf(c), c]), ...f.map(q => ['저장한 질문', q.n, q.d || ''])], '노몬-내-자료', '내 자료'), hide = () => { try { box.current.close(); } catch { /* 대화창을 모르는 브라우저 */ } setAsk(false); };
  return <><Row h="계정" r={<Btn small w="나가고 있어요" wait={s.wait && s.k === 'out'} onClick={() => run('out', () => signOut(s.why === 'unsent'))}>{s.why === 'unsent' ? '그래도 로그아웃' : '로그아웃'}</Btn>} />
    <div className="ac-body nv"><Nav c="acct" /><div className="ac-main"><Say s={s} k={['out']} /><h2>계정에 저장된 것</h2>
      {w.length || f.length ? <table><thead><tr><th scope="col">무엇</th><th scope="col">담긴 것</th><th scope="col" className="n">개수</th></tr></thead><tbody><tr><th scope="row">관심 기업</th><td>{w.slice(0, 3).map(nameOf).join(', ')}{w.length > 3 ? ` 외 ${w.length - 3}곳` : ''}{!w.length && '아직 없어요'}</td><td className="n">{w.length}곳</td></tr><tr><th scope="row">저장한 질문</th><td>{f.slice(0, 2).map(q => q.n).join(', ')}{f.length > 2 ? ` 외 ${f.length - 2}개` : ''}{!f.length && '아직 없어요'}</td><td className="n">{f.length}개</td></tr></tbody></table> : <p>아직 저장한 것이 없어요. 회사 화면에서 ‘관심 기업에 넣기’를 누르면 여기에 모여요.</p>}
      <h2>이 컴퓨터에만 있는 것</h2><p>공시 전에 넣은 숫자와 실적 발표 메모, 대본은 계정에 올라가지 않아요. 로그아웃하거나 탈퇴해도 이&nbsp;컴퓨터에 남아요.</p>
      <h2>로그인 방법</h2><table><tbody><tr><th scope="row">{me.via === 'kakao' ? '카카오' : '구글'}</th><td>{me.name}</td></tr></tbody></table></div>
      <aside className="ac-side" aria-label="내 자료"><Tab t="내 자료" x={0} /><section><h3>모두 내려받기</h3><p>관심 기업과 저장한 질문을 엑셀 파일 하나로 받아요.</p><div className="ac-row"><Btn disabled={!w.length && !f.length} onClick={down}>내려받기</Btn></div></section><section><h3>로그아웃하면</h3><p>계정에서 받은 목록은 이 컴퓨터에서 지워져요. 계정에는 그대로 있어요.</p></section><section><h3>탈퇴</h3><p>계정에 저장된 것이 모두 지워지고 되돌릴 수 없어요.</p><div className="ac-row"><Btn onClick={() => setAsk(true)}>탈퇴하기</Btn></div></section></aside></div>
    {ask && <dialog ref={box} className="ac-dlg" aria-labelledby="ac-quit" onClose={() => setAsk(false)}><h2 id="ac-quit">탈퇴할까요?</h2><p>관심 기업 {w.length}곳과 저장한 질문 {f.length}개가 지워지고 되돌릴 수 없어요. 구독 중이면 구독도 함께 끝나요.</p>{(w.length > 0 || f.length > 0) && <p><button type="button" className="ac-ln" onClick={down}>먼저 내려받기</button></p>}<div className="ac-row"><Btn w="지우고 있어요" wait={s.wait && s.k === 'quit'} onClick={() => run('quit', quit)}>탈퇴하기</Btn><Btn onClick={hide}>그대로 두기</Btn></div><Say s={s} k={['quit']} /></dialog>}</>;
}
/* 구독 관리와 해지. 해지는 결제와 같은 칸에서 한 번에 */
function Sub({st, sub}) {
  const [s, run] = useDo(), D = dates(sub?.from), off = st === 'off' || sub && !sub.on, none = !sub && !['on', 'off', 'wait', 'error'].includes(st), next = sub?.next ? new Date(sub.next) : D.next, last = new Date(next.getTime() - 864e5), bad = st === 'error' || (s.k === 'end' && s.say && s.why !== 'closed');
  if (none) return <><Row h="구독과 결제" /><div className="ac-body nv solo"><Nav c="sub" /><div className="ac-main"><h2>구독하고 있지 않아요</h2><p>무료로 쓰고 있어요. 결제되는 것은 없어요.</p><div className="ac-row"><Btn onClick={() => go('plan')}>요금 보기</Btn></div></div></div></>;
  return <><Row h="구독과 결제" /><div className="ac-body nv"><Nav c="sub" /><div className="ac-main flush"><dl className="ac-st"><div><dt>구독</dt><dd><b>{off ? '해지했어요' : '노몬 데스크, 한 달 구독'}</b><p>{off ? `${day(last)}까지 데스크를 쓸 수 있어요.` : <>월 {won()}</>}</p></dd></div><div><dt>다음 결제일</dt><dd><b>{off ? '없어요' : day(next)}</b><p>{off ? '더 결제되지 않아요.' : `매달 ${D.md}에 결제돼요.`}</p></dd></div><div><dt>결제 카드</dt><dd><b>신용카드 {sub?.card || <Blank t="끝 네 자리" />}</b><p>카드 정보는 결제 회사에 있어요.</p></dd></div></dl>
      <h2>결제 내역</h2>{sub?.bills?.length ? <table><thead><tr><th scope="col">날짜</th><th scope="col">무엇</th><th scope="col" className="n">금액</th></tr></thead><tbody>{sub.bills.map(b => <tr key={b.id}><th scope="row">{day(new Date(b.at))}</th><td>데스크 한 달</td><td className="n">{b.won.toLocaleString('ko-KR')}원</td></tr>)}</tbody></table> : <p>아직 결제한 기록이 없어요.</p>}</div>
    <aside className="ac-side" aria-label="해지"><Tab t={off ? '해지 취소' : '해지'} x={0} /><section>{bad && <div className="ac-note bad" role="alert"><b>해지하지 못했어요</b>구독이 그대로예요. {s.say || '연결이 끊겼어요. 다시 눌러 주세요.'}</div>}<h2>{off ? '해지를 마쳤어요' : '지금 해지하면'}</h2><dl className="ac-two"><dt>데스크</dt><dd>{day(last)}까지</dd><dt>그 뒤 결제</dt><dd>없음</dd><dt>저장한 것</dt><dd>그대로 남아요</dd></dl></section>
      <section>{off ? <><Btn full w="되돌리고 있어요" wait={s.wait} onClick={() => run('back', resume)}>해지 취소하기</Btn><p className="ac-gap">{day(last)}까지는 되돌릴 수 있어요.</p></> : <><Btn full w="해지하고 있어요" wait={s.wait || st === 'wait'} onClick={() => run('end', cancel)}>해지하기</Btn><p className="ac-gap">누르면 바로 해지돼요. 까닭을 묻지 않아요.</p></>}{!bad && <Say s={s} />}</section></aside></div></>;
}

export default function Acct_({ask, setAsk}) {
  const {me, sub, view, st, got, bill} = useAcct(), box = useRef(null), from = useRef(null), side = view === 'login' || view === 'move', full = view && !side;
  /* 열리면 제목으로, 닫히면 누른 자리로 초점을 옮긴다. 뒤에 가려진 칸은 초점이 가지 않게 한다 */
  useEffect(() => { if (!view) return; from.current ||= document.activeElement; box.current?.querySelector('h1')?.focus({preventScroll: true}); }, [view, st === 'done']);
  useEffect(() => { if (!view) return; const T = box.current?.closest('.term'); T?.classList.toggle('ac-on', true); return () => { T?.classList.remove('ac-on'); const e = from.current; from.current = null; setTimeout(() => { if (!T?.classList.contains('ac-on') && e?.isConnected) e.focus({preventScroll: true}); }, 0); }; }, [!view]);
  useEffect(() => { if (!view) return; const T = box.current?.closest('.term'), A = [...(T?.querySelectorAll(full ? ':scope > .tco:not(.ac-tco), :scope > .tgrid, :scope > .tfoot' : ':scope > .tgrid > .tright') || [])]; A.forEach(e => { e.inert = true; }); return () => A.forEach(e => { e.inert = false; }); });
  const key = e => { e.stopPropagation(); if (e.key === 'Escape' && view && !e.target.closest('dialog')) go(''); };   // 데스크의 단축키(백스페이스로 뒤로)가 여기서 먹지 않게
  return <div className="ac" ref={box} onKeyDown={key}>{ask && <Ask ask={ask} shut={() => setAsk(null)} />}
    {side && <div className="ac-v side" key={view}>{view === 'login' ? <Login st={st} /> : <Move st={st} got={got} />}</div>}
    {full && <div className="ac-v full" role="region" aria-label="계정과 결제" key={view}>{view === 'plan' ? <Plan me={me} /> : !me ? <><Row h="로그인이 필요해요" /><div className="ac-main"><p>로그인한 뒤에 볼 수 있어요.</p><div className="ac-row"><Btn pri onClick={() => go('login')}>로그인하기</Btn></div></div></> : view === 'acct' ? <Acct st={st} me={me} /> : view === 'sub' ? <Sub st={st} sub={sub} /> : <Pay key={view} view={view} st={st} sub={sub} bill={bill} />}</div>}</div>;
}
