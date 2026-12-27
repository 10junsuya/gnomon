// 사용자가 모아 둔 것(관심 기업, 저장한 질문)을 두는 한곳. 지금은 이 브라우저에만 둔다. 로그인을 붙일 때는 plug 에 올리기와 받기를 끼운다
// 넣고 뺀 것을 때와 함께 남긴다: {id, o 처음 넣은 때, t 바뀐 때, on 1 있음 0 뺌, d 내용}. 그래야 두 기기에서 바꾼 목록을 합쳐도 뺀 것이 되살아나지 않는다
// 로그인하면 계정의 목록은 다른 자리(gnomon:이름@acct)에 둔다. 그 자리마다 who 에 어느 계정의 것인지 적는다. 이 브라우저의 목록은 묻기 전에는 계정으로 가지 않는다
// 옛 열쇠는 지우지 않는다. 처음 한 번 읽어 합치고, 그 뒤에 옛 화면이 또 바꾸면 바뀐 것만 따라간다
import {useSyncExternalStore} from 'react';
export const VER = 1, KR = /^\d{4}[\dA-Z]{2}$/;
const obj = x => !!x && typeof x === 'object' && !Array.isArray(x), J = JSON.stringify, parse = s => { try { return JSON.parse(s); } catch { return undefined; } };
const hash = s => { let a = 5381, b = 52711; for (let i = 0; i < s.length; i++) { const c = s.charCodeAt(i); a = a * 33 ^ c; b = b * 31 ^ c; } return 'h' + (a >>> 0).toString(36) + (b >>> 0).toString(36); };
const CODE = x => typeof x === 'string' && /^[A-Z0-9][A-Z0-9.-]{0,11}$/.test(x), codes = a => (Array.isArray(a) ? a.filter(CODE) : null);
const ask = q => (obj(q) && Array.isArray(q.c) && q.c.length ? {n: String(q.n || '이름 없는 질문').slice(0, 200), c: q.c, h: codes(q.h) || [], ...(typeof q.d === 'string' ? {d: q.d.slice(0, 10)} : {})} : null);

/* up 이 1인 것만 계정으로 올라갈 수 있다. 새로 더하는 것은 올리지 않는 것이 기본이다 */
export const KIND = {
  watch: {up: 1, list: 1, old: {'nomon.watch': codes, 'gnomon.watch': codes, 'gnomon-today': o => (obj(o) ? codes(o.w) : null)}},   // 관심 기업. 메인, 옛 Aleph, 데스크가 따로 두던 것
  find: {up: 1, list: 1, pick: ask, id: q => hash(q.n + J(q.c)), old: {'gnomon-find': a => (Array.isArray(a) ? a.map(ask).filter(Boolean) : null)}},   // 저장한 질문
  today: {up: 0, old: {'gnomon-today': o => (obj(o) ? {seen: o.seen, by: o.by} : null)}, pick: o => ({seen: typeof o?.seen === 'string' && /^(\d{12,20})?$/.test(o.seen) ? o.seen : '', ...(o?.by === 'd' ? {by: 'd'} : {}), ...(typeof o?.was === 'string' && /^\d{0,20}$/.test(o.was) ? {was: o.was} : {}), ...(Array.isArray(o?.ok) ? {ok: o.ok.filter(x => typeof x === 'string' && /^\d{14}[0-9A-Z]{6}$/.test(x)).slice(-400)} : {})})},   // 오늘 화면에서 어디까지 봤나, 줄 세우는 차례
  evseen: {up: 0, old: {}, pick: o => Object.fromEntries(Object.entries(obj(o) ? o : {}).filter(([k, v]) => KR.test(k) && typeof v === 'string' && /^\d{8}$/.test(v)).slice(-300))},   // 공시 탭에서 회사마다 마지막으로 본 공시의 날
  pick: {up: 0, old: {}, pick: o => Object.fromEntries(Object.entries(obj(o) ? o : {}).filter(([k, a]) => /^[\dA-Z]{6}\|\d{4}Q\d$/.test(k) && Array.isArray(a)).map(([k, a]) => [k, [...new Set(a.filter(x => typeof x === 'string' && /^[\w:~.|-]{1,60}$/.test(x)))].slice(0, 60)]).filter(([, a]) => a.length).slice(-300))},   // 실적 발표 준비에서 고른 질문. {'종목|분기': [질문 번호]}. 질문 글은 두지 않고, 계정으로 올리지 않는다
  here: {up: 0, old: {}, pick: o => (o?.y ? {y: 1} : {})}};   // 로그인하지 않고 이 브라우저에만 넣겠다고 고른 적이 있나
/* 실적 발표 준비에서 넣은 공시 전 숫자, 그 메모와 대본, 그것으로 AI 가 쓴 질문. 이 컴퓨터를 떠나면 안 된다. prostore.js 와 proai.js 가 맡고 여기서는 읽지도 쓰지도 않는다 */
export const PRIVATE = ['gnomon-mine', 'gnomon-ask', 'gnomon-ask-ai'];
const kind = name => { if (!Object.hasOwn(KIND, name)) throw new Error(`store 에 없는 이름: ${name}`); return KIND[name]; };
/* 지금 로그인한 계정(who)과, 옮기지 않겠다고 답한 계정(no) */
const WHOK = 'gnomon:who', ID = x => typeof x === 'string' && /^[\w-]{1,100}$/.test(x) ? x : '';
let WMEM = null;   // 저장이 막힌 곳에서는 이 창만 기억한다
const whoAt = () => { const o = WMEM || parse(grab(WHOK) ?? ''); return {who: ID(o?.who), no: ID(o?.no)}; }, putWho = o => { try { localStorage.setItem(WHOK, J({v: VER, ...o})); WMEM = null; } catch { WMEM = o; } };
export const who = () => whoAt().who;
const UP = Object.keys(KIND).filter(k => KIND[k].up === 1), mineKey = name => `gnomon:${name}`, acctKey = name => `gnomon:${name}@acct`, keyOf = name => (KIND[name].up === 1 && who() ? acctKey(name) : mineKey(name));

const MEM = {}, VIEW = {}, SUB = {}, BAD = {};   // MEM 과 BAD 는 저장 자리마다. BAD: off 저장이 막힘, full 꽉 참, new 더 새 노몬이 쓴 자료라 덮어쓰지 않음
export const failed = name => (name ? BAD[keyOf(name)] : Object.values(BAD).find(Boolean)) || '';
const tell = name => { delete VIEW[name]; SUB[name]?.forEach(f => f()); };
const grab = key => { try { return localStorage.getItem(key); } catch { return null; } };

/* 같은 것의 두 줄 가운데 남길 것: 나중에 바꾼 쪽, 같은 때면 뺀 쪽, 그것도 같으면 글자 차례. 어느 기기에서 합쳐도 같은 답이 나온다 */
const newer = (a, b) => (a.t !== b.t ? a.t > b.t : a.on !== b.on ? !a.on : J([a.o, a.d]) >= J([b.o, b.d]));
export function merge(a, b) { const m = new Map(); [...a, ...b].forEach(x => { const y = m.get(x.id); if (!y || newer(x, y)) m.set(x.id, x); }); return [...m.values()].sort((x, y) => x.o - y.o || (x.id < y.id ? -1 : 1)); }
/* 모양이 맞는 줄만, 아는 칸만 */
const tidy = (K, a) => (Array.isArray(a) ? a : []).flatMap(x => { if (!obj(x) || typeof x.id !== 'string' || !x.id || !Number.isFinite(x.t) || !Number.isFinite(x.o)) return []; const r = {id: x.id, o: x.o, t: x.t, on: x.on ? 1 : 0}; if (!r.on) return [r]; if (!K.pick) return CODE(x.id) ? [r] : []; const d = K.pick(x.d); return d ? [{...r, d}] : []; });
const tick = L => L.reduce((m, x) => Math.max(m, x.t + 1), Date.now());   // 기기의 시계가 늦어도 방금 한 일이 이미 본 것보다 나중이 된다
const idOf = (K, v) => (K.pick ? v.id || K.id(v) : v);

/* 앞뒤 두 목록의 다른 것만 L 에 적는다 */
function apply(K, L, was, now, t) {
  const W = new Map(was.map(v => [idOf(K, v), v])), N = new Map(now.map(v => [idOf(K, v), v])), m = new Map(L.map(x => [x.id, x])); let k = 0;
  N.forEach((v, id) => { const d = K.pick?.(v); if (K.pick ? !d : !CODE(id)) return; if (W.has(id) && (!d || J(d) === J(K.pick(W.get(id))))) return; const x = m.get(id); m.set(id, {id, o: x?.on ? x.o : t + k, t: t + k, on: 1, ...(d ? {d} : {})}); k++; });
  W.forEach((v, id) => { if (!N.has(id)) m.set(id, {id, o: m.get(id)?.o ?? t, t: t + k, on: 0}); });
  return merge([...m.values()], []);
}
/* 저장된 것을 읽고 옛 열쇠를 합친다. 옛 목록에는 때가 없어서 1, 2, 3 으로 둔다. 그래야 다른 기기에서 정말로 뺀 것을 옛 목록이 되살리지 않는다 */
function load(name, key = keyOf(name)) {
  const K = kind(name), s = grab(key), me = key === mineKey(name) ? '' : who(); let o = s == null ? null : parse(s), lost = false;
  if (s != null && !obj(o)) { lost = true; o = null; try { localStorage.setItem(`${key}.bad`, s); } catch { /* 깨진 것을 따로 두지 못함 */ } }
  if (me && o && o.who !== me) o = null;   // 다른 계정의 것이면 읽지 않는다
  if (o?.v > VER) BAD[key] = 'new';
  const from = obj(o?.from) ? {...o.from} : {}, S = {v: VER, from, ...(me ? {who: me} : {})}; let dirty = lost;
  if (!K.list) { S.at = Number.isFinite(o?.at) ? o.at : 0; S.d = K.pick(o?.d); if (!o) for (const [k, f] of Object.entries(K.old)) { const v = f(parse(grab(k) ?? '')); if (v) { S.d = K.pick(v); dirty = true; } } if (MEM[key]?.at > S.at) { S.at = MEM[key].at; S.d = MEM[key].d; } return [S, dirty]; }
  let L = tidy(K, o?.L), n = 0;
  if (!me) for (const [k, f] of Object.entries(K.old)) {   // 옛 열쇠는 이 브라우저의 것이라 계정에 섞지 않는다
    const v = f(parse(grab(k) ?? '')); if (!v) continue;   // 옛 열쇠가 없거나 깨졌으면 모두 뺀 것으로 읽지 않는다
    const ids = [...new Set(v.map(x => idOf(K, x)))]; if (J(ids) === J(from[k])) continue; dirty = true;
    if (!Array.isArray(from[k])) L = merge(L, tidy(K, ids.map(id => ({id, o: ++n, t: n, on: 1, d: v.find(x => idOf(K, x) === id)}))));
    else { const gone = from[k].filter(id => !ids.includes(id)), add = v.filter(x => !from[k].includes(idOf(K, x))), t = tick(L); L = apply(K, L, K.pick ? gone.map(id => ({...L.find(x => x.id === id)?.d, id})) : gone, add, t); }
    from[k] = ids;
  }
  S.L = MEM[key] ? merge(L, MEM[key].L) : L; return [S, dirty];
}
/* 저장되지 않은 것만 이 창이 들고 있다가 다음에 다시 합친다 */
const put = (key, S) => { if (BAD[key] !== 'new') try { localStorage.setItem(key, J(S)); BAD[key] = ''; delete MEM[key]; return true; } catch (e) { BAD[key] = /quota|exceed|full/i.test(`${e?.name} ${e?.message}`) ? 'full' : 'off'; } MEM[key] = S; return false; };
const keep = (name, S) => { put(keyOf(name), S); tell(name); };
const open = (name, key = keyOf(name)) => { const [S, dirty] = load(name, key); if (dirty) put(key, S); return S; };
const plain = (K, S) => (K.list ? S.L.filter(x => x.on).map(x => (K.pick ? {...x.d, id: x.id} : x.id)) : S.d);

/* watch 는 종목 코드의 목록, find 는 {id, n, c, h, d} 의 목록, today 는 {seen, by} */
export const get = name => { const K = kind(name); return (VIEW[name] ??= plain(K, open(name))); };
/* v 는 새 값이거나 지금 값을 받아 새 값을 주는 함수. base 는 화면이 보고 있던 값이다. base 와 달라진 것만 고쳐서, 그 사이 다른 탭이 넣은 것을 지우지 않는다 */
export function set(name, v, base) {
  const K = kind(name), S = open(name), cur = plain(K, S); if (typeof v === 'function') { v = v(cur); base = cur; }
  if (K.list) { if (!Array.isArray(v)) throw new Error(`${name} 은 목록이에요`); S.L = apply(K, S.L, base || cur, v, tick(S.L)); } else { S.at = Math.max(Date.now(), S.at + 1); S.d = K.pick(v); }
  keep(name, S); if (LINK.push && K.up === 1 && who()) LINK.push(name, parcel(name)); return get(name);
}
export function subscribe(name, f) { kind(name); (SUB[name] ||= new Set()).add(f); return () => { SUB[name].delete(f); }; }
globalThis.addEventListener?.('storage', e => Object.keys(KIND).forEach(n => { if (e.key === null || e.key === WHOK || e.key === mineKey(n) || e.key === acctKey(n) || Object.hasOwn(KIND[n].old, e.key)) tell(n); }));   // 다른 탭에서 바뀐 것
export const useStored = name => useSyncExternalStore(f => subscribe(name, f), () => get(name));

/* 로그인할 때와 나갈 때. 순서: enter(계정) → sync → spare 에 무엇이 있으면 옮길지 묻고 adopt → 나갈 때 leave */
const wipe = () => UP.forEach(n => { const k = acctKey(n); delete MEM[k]; delete BAD[k]; for (const x of [k, `${k}.bad`]) try { localStorage.removeItem(x); } catch { /* 저장이 막힌 곳 */ } }), tellAll = () => UP.forEach(tell);
export function enter(id) { const x = ID(id), o = whoAt(); if (!x) throw new Error('계정 번호가 없어요'); if (o.who === x) return; wipe(); putWho({who: x, no: o.no}); tellAll(); }   // 다른 계정이 남긴 것은 여기서 지운다
export function leave() { const o = whoAt(); wipe(); putWho({who: '', no: o.no}); tellAll(); }   // 계정에서 받은 목록만 지운다. 이 브라우저의 목록과 실적 발표 준비 기록은 그대로다
/* 로그인한 뒤, 이 브라우저에 남아 있어서 옮길지 물어야 하는 것. 없으면 null */
export function spare() { const o = whoAt(); if (!o.who || o.no === o.who) return null; const r = Object.fromEntries(UP.map(n => [n, plain(KIND[n], open(n, mineKey(n)))])); return UP.some(n => r[n].length) ? r : null; }
/* 답을 받은 뒤에만 부른다. 옮기면 이 브라우저의 목록은 비운다. 그래야 다음 사람이 로그인할 때 앞사람 것을 묻지 않는다. 계정 쪽을 저장하지 못했으면 비우지 않는다. 돌려주는 것은 이름마다 옮긴 수 */
export function adopt(yes) {
  const o = whoAt(), out = {}; if (!o.who) throw new Error('로그인한 뒤에만 옮길 수 있어요'); if (!yes) { putWho({who: o.who, no: o.who}); return out; }
  for (const n of UP) { const B = open(n, mineKey(n)), L = B.L.filter(x => x.on); if (!L.length) { out[n] = 0; continue; } const A = open(n); A.L = merge(A.L, L); const ok = put(acctKey(n), A), on = new Set(A.L.filter(x => x.on).map(x => x.id)); out[n] = ok ? L.filter(x => on.has(x.id)).length : 0; if (ok) put(mineKey(n), {...B, L: []}); tell(n); LINK.push?.(n, parcel(n)); }
  return out;
}

/* 서버와 맞추는 자리. 지금은 비어 있어서 아무것도 나가지 않는다. 끼워도 로그인하기 전에는 나가지 않는다. push(이름, 꾸러미), pull(이름) 은 꾸러미를 돌려준다 */
const LINK = {push: null, pull: null};
export const plug = o => { LINK.push = o?.push || null; LINK.pull = o?.pull || null; };
/* 서버로 나가는 것은 이 함수가 만든 것뿐이다. 올려도 되는 이름이 아니면 멈추고, 아는 칸만 다시 골라 담는다 */
export function parcel(name) { if (PRIVATE.includes(name) || kind(name).up !== 1) throw new Error(`${name} 은 계정으로 올리지 않아요`); return {v: VER, L: tidy(KIND[name], open(name).L)}; }
export function take(name, got) { if (kind(name).up !== 1) throw new Error(`${name} 은 계정에서 받지 않아요`); if (!obj(got) || got.v > VER) return false; const S = open(name); S.L = merge(S.L, tidy(KIND[name], got.L)); keep(name, S); return true; }
export async function sync() { const w = who(); if (!LINK.pull || !w) return; for (const name of UP) { const got = await LINK.pull(name); if (who() !== w) return; take(name, got); LINK.push?.(name, parcel(name)); } }   // 받는 사이 다른 계정으로 바뀌었으면 버린다
