// 데스크에 로그인과 결제를 끼우는 자리. acct.js 의 스위치가 꺼져 있으면 아무것도 그리지 않고 아무것도 내려받지 않는다
// 화면(ProAcct, ProPlan)은 따로 묶은 pro-acct.js 에 있고 처음 누를 때 받는다. React 와 상태는 이 묶음의 것을 나눠 쓴다
import * as React from 'react';
import * as jsx from 'react/jsx-runtime';
import * as acct from './acct.js';
import {saveXlsx} from './proxlout';
import {get, set} from './store';
const {SHOW, useAcct, go} = acct;
let wait = null;
const load = () => (wait ||= new Promise((ok, no) => { window.__desk = {React, jsx, acct, saveXlsx}; const s = document.createElement('script'); s.src = './pro-acct.js'; s.onload = () => ok(window.__deskAcct); s.onerror = () => { wait = null; s.remove(); no(); }; document.head.append(s); }));
const LINK = {padding: '4px 10px', color: 'var(--color-graphite-ink)', whiteSpace: 'nowrap'};
/* 머리줄 끝 */
function Link() { const {me, view} = useAcct(); return <button type="button" className="ac-link" style={LINK} aria-expanded={!!view} onClick={() => go(me ? 'acct' : 'login')}>{me ? '계정' : '로그인'}</button>; }
export const AcctLink = () => (SHOW ? <Link /> : null);
/* 관심 기업에 넣기: 로그인하지 않았으면 처음 한 번만 어디에 남길지 묻는다 */
let ASK = () => {};
export const keepAsk = (e, name, has, run) => { if (!SHOW || has || acct.state().me || get('here').y) return run(); ASK({name, by: e.currentTarget, run: () => { set('here', {y: 1}); run(); }}); };
function Host() {
  const {view} = useAcct(), [B, setB] = React.useState(null), [bad, setBad] = React.useState(0), [ask, setAsk] = React.useState(null), on = view || ask;
  React.useEffect(() => { ASK = setAsk; return () => { ASK = () => {}; }; }, []);
  React.useEffect(() => { if (on && !B) load().then(setB, () => setBad(n => n + 1)); }, [on, B]);
  if (!on) return null; if (B) return <B.Acct ask={ask} setAsk={setAsk} />;
  return <p role="status" style={{position: 'fixed', zIndex: 30, right: 0, top: 92, width: 330, padding: 16, background: 'var(--color-paper)', borderLeft: '1px solid var(--color-rule-2)'}}>{bad ? <>화면을 불러오지 못했어요. <button type="button" className="tlink" onClick={() => { setAsk(null); go(''); setBad(0); }}>닫기</button></> : '불러오는 중이에요.'}</p>;
}
export const AcctHost = () => (SHOW ? <Host /> : null);
