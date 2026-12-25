// 실적 발표 준비에서 쓴 것(답 메모, 대본, 내 숫자)을 이 브라우저에 두는 곳. 밖으로 보내지 않는다.
// 쓸 때마다 저장된 것을 다시 읽어 그 칸만 고쳐 넣는다. 그래서 두 탭에서 같이 써도 서로 지우지 않는다. 저장이 안 되면 숨기지 않고 알린다.
import {useEffect, useState} from 'react';
const obj = x => !!x && typeof x === 'object' && !Array.isArray(x), MEM = {}, SUB = new Set(); let bad = '';
const tell = () => SUB.forEach(f => f());
/* 꼴이 깨진 칸은 버리고 나머지를 살린다 */
const FIX = {
  'gnomon-ask': o => Object.fromEntries(Object.entries(o).filter(([k, v]) => obj(v) && /^\d{5}[\dA-Z]/.test(k)).map(([k, v]) => [k, Object.fromEntries(Object.entries(v).filter(([, s]) => typeof s === 'string'))])),
  'gnomon-mine': o => Object.fromEntries(Object.entries(o).filter(([k, v]) => obj(v) && obj(v.v) && /^\d{5}[\dA-Z]/.test(k)).map(([k, v]) => [k, {...v, v: Object.fromEntries(Object.entries(v.v).filter(([, s]) => typeof s === 'string')), u: ['억 원', '십억 원', '백만 원', '천 원', '원'].includes(v.u) ? v.u : '억 원'}]))};
/* 분기를 적지 않던 때의 메모는 3분기 것이다 */
const MOVE = {'gnomon-ask': o => { Object.keys(o).filter(k => !k.includes('|')).forEach(k => { const n = `${k}|2026Q3`; o[n] = {...o[k], ...o[n]}; delete o[k]; }); return o; }};
const disk = key => { let s; try { s = localStorage.getItem(key); } catch { bad ||= 'off'; return null; } if (s == null) return {}; let o; try { o = JSON.parse(s); } catch { o = null; } if (!obj(o)) return {}; o = FIX[key] ? FIX[key](o) : o; return MOVE[key] ? MOVE[key](o) : o; };
export const load = key => { const d = disk(key); if (!d || bad && MEM[key]) return MEM[key] ||= {}; return (MEM[key] = d); };
/* f 는 지금 저장된 것을 받아 고친 것을 준다. 저장하지 못하면 이 화면에만 남기고 알린다 */
export function save(key, f) {
  const n = f(bad && MEM[key] ? MEM[key] : disk(key) || MEM[key] || {}); MEM[key] = n;
  try { localStorage.setItem(key, JSON.stringify(n)); if (bad) { bad = ''; Object.keys(MEM).forEach(k => { if (k !== key) try { localStorage.setItem(k, JSON.stringify(MEM[k])); } catch { bad = 'full'; } }); } } catch (e) { bad = /quota|exceed|full/i.test(`${e?.name} ${e?.message}`) ? 'full' : 'off'; }
  tell(); return n;
}
export const failed = () => bad;
/* 같은 창의 다른 곳과 다른 탭에서 바뀌면 다시 읽는다 */
export function useStore(key) {
  const [v, set] = useState(() => load(key)); useEffect(() => { const again = () => set(bad ? {...MEM[key]} : load(key)), far = e => { if (e.key === key || e.key === null) again(); }; SUB.add(again); window.addEventListener('storage', far); return () => { SUB.delete(again); window.removeEventListener('storage', far); }; }, [key]);
  return v;
}
/* 저장이 되는지 미리 본다: 막힌 브라우저에서는 쓰기 전에 알려야 한다 */
export function probe() { try { localStorage.setItem('gnomon-try', '1'); localStorage.removeItem('gnomon-try'); if (bad === 'off') bad = ''; } catch (e) { bad ||= /quota|exceed|full/i.test(`${e?.name} ${e?.message}`) ? 'full' : 'off'; } return bad; }

const KEYS = ['gnomon-ask', 'gnomon-mine'];
export function backup(t, name) {
  const has = k => !t || k.startsWith(t), o = {v: 1, app: '노몬', when: new Date().toISOString().slice(0, 10)}; KEYS.forEach(k => { o[k] = Object.fromEntries(Object.entries(load(k)).filter(([c]) => has(c))); });
  const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([JSON.stringify(o, null, 1)], {type: 'application/json'})); a.download = `노몬-${name || '모든-회사'}-준비-기록-${o.when}.json`; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
/* 받아 둔 파일을 다시 넣기: 빈 칸만 채우고, 지금 쓴 것과 다른 것은 지우지 않고 뒤에 붙인다 */
export async function restore(file) {
  if (file.size > 5e6) throw new Error('파일이 너무 커요.'); let o; try { o = JSON.parse(await file.text()); } catch { o = null; } if (!obj(o) || o.app !== '노몬' || !KEYS.some(k => obj(o[k]))) throw new Error('노몬에서 받은 기록 파일이 아니에요.'); let n = 0;
  if (obj(o['gnomon-ask'])) save('gnomon-ask', cur => { const z = {...cur}; for (const [k, v] of Object.entries(MOVE['gnomon-ask'](FIX['gnomon-ask'](o['gnomon-ask'])))) { const w = {...z[k]}; for (const [id, s] of Object.entries(v)) { if (w[id] === s) continue; if (!w[id]) w[id] = s; else if (/^[po]:/.test(id)) continue; else w[id] = `${w[id]}\n${s}`; if (!/^[oq]:/.test(id)) n++; } z[k] = w; } return z; });
  if (obj(o['gnomon-mine'])) save('gnomon-mine', cur => { const z = {...cur}; for (const [k, v] of Object.entries(FIX['gnomon-mine'](o['gnomon-mine']))) if (!z[k]) { z[k] = v; n++; } return z; });
  return n;
}
