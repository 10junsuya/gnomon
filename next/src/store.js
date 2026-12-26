// 사용자가 모아 둔 것(관심 기업, 저장한 질문)을 두는 한곳. 지금은 이 브라우저에만 둔다. 로그인을 붙일 때는 plug 에 올리기와 받기를 끼운다
// 넣고 뺀 것을 때와 함께 남긴다: {id, o 처음 넣은 때, t 바뀐 때, on 1 있음 0 뺌, d 내용}. 그래야 두 기기에서 바꾼 목록을 합쳐도 뺀 것이 되살아나지 않는다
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
  today: {up: 0, old: {'gnomon-today': o => (obj(o) ? {seen: o.seen, by: o.by} : null)}, pick: o => ({seen: typeof o?.seen === 'string' && /^(\d{12,20})?$/.test(o.seen) ? o.seen : '', ...(o?.by === 'd' ? {by: 'd'} : {})})}};   // 오늘 화면에서 어디까지 봤나, 줄 세우는 차례
/* 실적 발표 준비에서 넣은 공시 전 숫자, 그 메모와 대본, 그것으로 AI 가 쓴 질문. 이 컴퓨터를 떠나면 안 된다. prostore.js 와 proai.js 가 맡고 여기서는 읽지도 쓰지도 않는다 */
export const PRIVATE = ['gnomon-mine', 'gnomon-ask', 'gnomon-ask-ai'];
const kind = name => { if (!Object.hasOwn(KIND, name)) throw new Error(`store 에 없는 이름: ${name}`); return KIND[name]; }, keyOf = name => `gnomon:${name}`;

const MEM = {}, VIEW = {}, SUB = {}, BAD = {};   // BAD[이름]: off 저장이 막힘, full 꽉 참, new 더 새 노몬이 쓴 자료라 덮어쓰지 않음
export const failed = name => (name ? BAD[name] : Object.values(BAD).find(Boolean)) || '';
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
function load(name) {
  const K = kind(name), s = grab(keyOf(name)); let o = s == null ? null : parse(s), lost = false;
  if (s != null && !obj(o)) { lost = true; o = null; try { localStorage.setItem(`${keyOf(name)}.bad`, s); } catch { /* 깨진 것을 따로 두지 못함 */ } }
  if (o?.v > VER) BAD[name] = 'new';
  const from = obj(o?.from) ? {...o.from} : {}, S = {v: VER, from}; let dirty = lost;
  if (!K.list) { S.at = Number.isFinite(o?.at) ? o.at : 0; S.d = K.pick(o?.d); if (!o) for (const [k, f] of Object.entries(K.old)) { const v = f(parse(grab(k) ?? '')); if (v) { S.d = K.pick(v); dirty = true; } } if (MEM[name]?.at > S.at) { S.at = MEM[name].at; S.d = MEM[name].d; } return [S, dirty]; }
  let L = tidy(K, o?.L), n = 0;
  for (const [k, f] of Object.entries(K.old)) {
    const v = f(parse(grab(k) ?? '')); if (!v) continue;   // 옛 열쇠가 없거나 깨졌으면 모두 뺀 것으로 읽지 않는다
    const ids = [...new Set(v.map(x => idOf(K, x)))]; if (J(ids) === J(from[k])) continue; dirty = true;
    if (!Array.isArray(from[k])) L = merge(L, tidy(K, ids.map(id => ({id, o: ++n, t: n, on: 1, d: v.find(x => idOf(K, x) === id)}))));
    else { const gone = from[k].filter(id => !ids.includes(id)), add = v.filter(x => !from[k].includes(idOf(K, x))), t = tick(L); L = apply(K, L, K.pick ? gone.map(id => ({...L.find(x => x.id === id)?.d, id})) : gone, add, t); }
    from[k] = ids;
  }
  S.L = MEM[name] ? merge(L, MEM[name].L) : L; return [S, dirty];
}
/* 저장되지 않은 것만 이 창이 들고 있다가 다음에 다시 합친다 */
const put = (name, S) => { if (BAD[name] !== 'new') try { localStorage.setItem(keyOf(name), J(S)); BAD[name] = ''; delete MEM[name]; return; } catch (e) { BAD[name] = /quota|exceed|full/i.test(`${e?.name} ${e?.message}`) ? 'full' : 'off'; } MEM[name] = S; };
const keep = (name, S) => { put(name, S); tell(name); };
const open = name => { const [S, dirty] = load(name); if (dirty) put(name, S); return S; };
const plain = (K, S) => (K.list ? S.L.filter(x => x.on).map(x => (K.pick ? {...x.d, id: x.id} : x.id)) : S.d);

/* watch 는 종목 코드의 목록, find 는 {id, n, c, h, d} 의 목록, today 는 {seen, by} */
export const get = name => { const K = kind(name); return (VIEW[name] ??= plain(K, open(name))); };
/* v 는 새 값이거나 지금 값을 받아 새 값을 주는 함수. base 는 화면이 보고 있던 값이다. base 와 달라진 것만 고쳐서, 그 사이 다른 탭이 넣은 것을 지우지 않는다 */
export function set(name, v, base) {
  const K = kind(name), S = open(name), cur = plain(K, S); if (typeof v === 'function') { v = v(cur); base = cur; }
  if (K.list) { if (!Array.isArray(v)) throw new Error(`${name} 은 목록이에요`); S.L = apply(K, S.L, base || cur, v, tick(S.L)); } else { S.at = Math.max(Date.now(), S.at + 1); S.d = K.pick(v); }
  keep(name, S); if (LINK.push && K.up) LINK.push(name, parcel(name)); return get(name);
}
export function subscribe(name, f) { kind(name); (SUB[name] ||= new Set()).add(f); return () => { SUB[name].delete(f); }; }
globalThis.addEventListener?.('storage', e => Object.keys(KIND).forEach(n => { if (e.key === null || e.key === keyOf(n) || Object.hasOwn(KIND[n].old, e.key)) tell(n); }));   // 다른 탭에서 바뀐 것
export const useStored = name => useSyncExternalStore(f => subscribe(name, f), () => get(name));

/* 서버와 맞추는 자리. 지금은 비어 있어서 아무것도 나가지 않는다. push(이름, 꾸러미), pull(이름) 은 꾸러미를 돌려준다 */
const LINK = {push: null, pull: null};
export const plug = o => { LINK.push = o?.push || null; LINK.pull = o?.pull || null; };
/* 서버로 나가는 것은 이 함수가 만든 것뿐이다. 올려도 되는 이름이 아니면 멈추고, 아는 칸만 다시 골라 담는다 */
export function parcel(name) { if (PRIVATE.includes(name) || kind(name).up !== 1) throw new Error(`${name} 은 계정으로 올리지 않아요`); return {v: VER, L: tidy(KIND[name], open(name).L)}; }
export function take(name, got) { if (kind(name).up !== 1) throw new Error(`${name} 은 계정에서 받지 않아요`); if (!obj(got) || got.v > VER) return false; const S = open(name); S.L = merge(S.L, tidy(KIND[name], got.L)); keep(name, S); return true; }
export async function sync() { if (!LINK.pull) return; for (const name of Object.keys(KIND).filter(k => KIND[k].up === 1)) { take(name, await LINK.pull(name)); LINK.push?.(name, parcel(name)); } }
