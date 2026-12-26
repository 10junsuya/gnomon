// 로그인, 구독, 결제의 상태와 할 일. 지금은 서버가 없어서 무엇을 눌러도 "아직 열지 않았어요"만 돌려준다
// 이 파일에 비밀 열쇠를 적지 않는다. 화면 코드는 누구나 볼 수 있다. 카드 번호도 받지 않는다. 결제 회사의 창에서만 적는다
// 설계: 설계.md. 목록을 어디에 두고 언제 지우는지는 store.js 가 맡는다
import {useSyncExternalStore} from 'react';
import {who, enter, leave, spare, adopt, sync, get} from './store.js';

/* 이 스위치 하나로 모두 숨긴다. 켜기 전에 볼 때는 주소에 acct=1 을 붙인다. ac=plan 처럼 화면을, st=wait 처럼 상태를 고를 수 있다 */
export const ON = false;
const Q = new URLSearchParams(globalThis.location?.search || '');
export const LOOK = !ON && Q.get('acct') === '1', SHOW = ON || LOOK;

/* 아직 정하지 않은 것. 하나라도 비어 있으면 결제 단추가 꺼져 있다. free, desk 는 true 나 false */
export const PLAN = {
  price: null,   // 한 달 값, 원. 부가세를 더한 값
  refund: '',    // 환불 규칙 한 문장
  seller: {상호: '', 대표자: '', 사업자등록번호: '', 통신판매업신고번호: '', 주소: '', 전화: ''},
  rows: [['sum', '회사 개요와 제품'], ['num', '재무 숫자와 원문'], ['day', '관심 기업과 공시 모아 보기'], ['find', '조건으로 회사 찾기'], ['vs', '같은 제품 만드는 회사 비교'], ['ask', '실적 발표 준비'], ['xl', '표를 엑셀로 받기']].map(([k, t]) => ({k, t, free: null, desk: null}))};
export const blanks = (p = PLAN) => [[!(p.price > 0), '값'], [!p.refund, '환불'], [Object.values(p.seller).some(v => !v), '파는 곳'], [p.rows.some(r => r.free === null || r.desk === null), '무료와 데스크 나누기']].filter(x => x[0]).map(x => x[1]);

/* 서버로 가는 문. 지금은 없다. 붙일 때 {signIn, signOut, subscribe, cancel, resume, quit} 을 끼운다. 모두 {ok, ...} 를 돌려준다 */
let DOOR = null;
export const door = o => { DOOR = o || null; };
export const canPay = () => !!DOOR && !blanks().length;
const shut = {ok: false, why: 'closed', say: '아직 열지 않았어요.'};
const call = async (f, ...a) => { if (!DOOR?.[f]) return shut; try { return await DOOR[f](...a) || {ok: false, say: '답을 받지 못했어요. 다시 눌러 주세요.'}; } catch { return {ok: false, why: 'net', say: '연결이 끊겼어요. 다시 눌러 주세요.'}; } };

/* 상태: me 로그인한 사람 {id, name, via}, sub 구독 {on, next 다음 결제일, card 끝 네 자리, bills}, view 열린 화면, st 볼 상태 */
const VIEWS = ['login', 'move', 'acct', 'sub', 'plan', 'pay', 'done', 'fail'], v0 = LOOK && VIEWS.includes(Q.get('ac')) ? Q.get('ac') : '';
let S = {me: null, sub: null, view: v0, st: v0 ? Q.get('st') || '' : '', got: null, bill: null};
if (v0 && v0 !== 'login') S.me = {id: 'look', name: '', via: 'google'};   // 보기용. 저장 자리는 건드리지 않는다
const F = new Set(), put = o => { S = {...S, ...o}; F.forEach(f => f()); };
export const state = () => S, useAcct = () => useSyncExternalStore(f => { F.add(f); return () => F.delete(f); }, state);
export const go = (view, st = '') => { put({view, st}); if (LOOK) try { const u = new URLSearchParams(location.search); u.delete('ac'); u.delete('st'); if (view) u.set('ac', view); if (st) u.set('st', st); history.replaceState(history.state, '', `?${u}${location.hash}`); } catch { /* 주소를 못 바꾸는 곳 */ } };
export const list = get;
/* 옮길지 물을 목록. 보기에서는 이 브라우저의 목록을 그대로 보여 준다 */
export const waiting = () => (S.me?.id === 'look' ? {watch: get('watch'), find: get('find')} : spare());

export async function signIn(via, here) {   // via: google, kakao. here 는 새 창 없이 이 화면에서. 창이 막히면 {why: 'blocked'} 가 온다
  const r = await call('signIn', via, !!here); if (!r.ok) return r;
  enter(r.me.id); put({me: r.me, sub: r.sub || null}); try { await sync(); } catch { /* 다음에 다시 맞춘다 */ }
  if (who() !== r.me.id) return shut; go(spare() ? 'move' : ''); return r;
}
/* 나가면 계정에서 받은 목록을 이 컴퓨터에서 지운다. 마지막에 바꾼 것을 못 올렸으면 먼저 알린다 */
export async function signOut(force) {
  if (!DOOR) return shut; if (!force) try { await sync(); } catch { return {ok: false, why: 'unsent', say: '마지막에 바꾼 것을 계정에 못 올렸어요. 지금 로그아웃하면 그것은 사라져요.'}; }
  const r = await call('signOut'); if (!r.ok && !force) return r; leave(); put({me: null, sub: null, got: null}); go(''); return {ok: true};
}
export async function move(yes) {
  if (S.me?.id === 'look' || !who()) return shut; const n = adopt(yes); put({got: n}); if (!yes) go(''); else go('move', 'done'); return {ok: true, n};
}
export async function subscribe(here) { if (!canPay() || !S.me) return shut; const r = await call('subscribe', !!here); if (r.ok) { put({sub: r.sub}); go('done'); } else if (['card', 'unknown'].includes(r.why)) { put({bill: r}); go('fail', r.why); } return r; }
export async function cancel() { const r = await call('cancel'); if (r.ok) put({sub: {...S.sub, on: false}}); return r; }
export async function resume() { const r = await call('resume'); if (r.ok) put({sub: {...S.sub, on: true}}); return r; }
export async function quit() { const r = await call('quit'); if (r.ok) { leave(); put({me: null, sub: null, got: null}); go(''); } return r; }
