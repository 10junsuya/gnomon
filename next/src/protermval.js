/* 용어의 지금 값: 보고 있는 회사의 값과 1년 전, 업종 가운데. 화면이 이미 쓰는 자료만 읽고 새로 받지 않는다. 자료가 없으면 null (빈칸을 지어내지 않는다) */
import {table} from './ProCo';
import {agoOf, perEq, yearly, thin} from './prowas';
import {nonint, ccr, yrs} from './proindnow.js';
const Q = '2026Q3', js = (src, get) => new Promise((ok, no) => { if (get()) return ok(get()); const s = document.createElement('script'); s.src = src; s.onload = () => ok(get()); s.onerror = no; document.head.append(s); });
const ko = (v, d = 0) => v.toLocaleString('ko-KR', {minimumFractionDigits: d, maximumFractionDigits: d}), won = v => { const a = Math.abs(v), r = Math.round(a), j = Math.floor(r / 1e4), m = r % 1e4; return `${v < 0 && r ? '−' : ''}${a < 10 ? ko(a, 1) + '억' : `${j ? `${ko(j)}조` : ''}${j && m ? ' ' : ''}${m || !j ? `${ko(m)}억` : ''}`} 원`; };
const F = {won, pct: v => `${v < 0 ? '−' : ''}${ko(Math.abs(v), 1)}%`, pct2: v => `${v < 0 ? '−' : ''}${ko(Math.abs(v), 2)}%`, pp: v => `${ko(v, 2)}%p`, day: v => `${ko(v)}일`, x: v => `${ko(v, 2)}배`, yr: v => `${ko(v, 1)}년 치`, fx: v => `${ko(v, 1)}원`};
const med = a => { const s = a.filter(v => v != null && isFinite(v)).sort((x, y) => x - y), n = s.length; return n < 5 ? null : n % 2 ? s[(n - 1) / 2] : (s[n / 2 - 1] + s[n / 2]) / 2; }, div = (a, b, m = 100) => (a == null || !(b > 0) ? null : a / b * m);
const X = {cogsr: r => (r.cogs > 0 ? div(r.cogs, r.rev) : null), eqr: r => div(r.eq, r.assets), roa: r => div(yearly(r, r.ni, 4, 1), r.assets), turn: r => div(r.rev, r.assets, 4)};
const UN = {cogsr: 'pct', gpm: 'pct', sgam: 'pct', opm: 'pct', nir: 'pct', cur: 'pct', debt: 'pct', eqr: 'pct', roe: 'pct', roa: 'pct2', ard: 'day', invd: 'day', turn: 'x'};
/* 지금 보고 있는 것: 회사 화면이면 그 회사, 산업 화면이면 고른 회사 */
export function where() { const h = new URLSearchParams(location.hash.slice(1)), s = new URLSearchParams(location.search), ind = s.get('p') === 'ind'; return {ind: ind ? s.get('i') || 'semi' : '', grp: ind && !['nim', 'bal', 'loan', 'aq'].includes(h.get('v') || 'now'), t: ind ? (s.get('i') === 'ship' ? h.get('o') || 'shi' : h.get('t') || (s.get('i') === 'bank' ? 'kb' : h.get('c') || '')) : ['day', 'find'].includes(h.get('v') || s.get('v')) ? h.get('fs') || '' : h.get('t') || '009150'}; }
const eul = n => { const c = n.charCodeAt(n.length - 1); return c >= 0xac00 && c <= 0xd7a3 && (c - 0xac00) % 28 ? '을' : '를'; };
export async function valueOf(term) {
  const [w, k] = term.v.split(':'), at = where(), P = window.PROKR || await js('./prokr.js', () => window.PROKR), co = P.co[at.t], name = co?.[0];
  if (w === 'n') {
    const get = r => (!r ? null : X[k] ? X[k](r) : r[k]), f = F[UN[k] || 'won'], ind = co ? co[2] : at.ind === 'semi' ? '반도체' : ''; if (!ind) return null;
    const L = Object.keys(P.co).filter(c => P.co[c][2] === ind), D = Object.fromEntries(L.map(c => [c, table(P, c)])), bad = r => ['debt', 'roe'].includes(k) && thin(r), M = UN[k] ? med(L.map(c => (D[c][Q] && !bad(D[c][Q]) ? get(D[c][Q]) : null))) : null, me = co && D[at.t]?.[Q], v = me && get(me), y = co && get(agoOf(D[at.t], Q));
    const rows = [v != null && ['이번 분기', f(v)], v != null && y != null && ['1년 전', f(y)], M != null && [`${ind} ${L.length}곳의 가운데`, f(M)]].filter(Boolean); return rows.length ? {who: v != null ? name : ind, when: '2026년 3분기', rows} : null;
  }
  if (w === 'o') { if (!co) return null; const o = (await js('./owe.js', () => window.PROOWE))?.co?.[at.t]; return !o || o[1] == null ? null : {who: name, when: '2026년 9월 말', rows: [['1년 안에 갚을 빚', won(o[1])], ...(o[3] ? [['2025년 말', won(o[3])]] : []), ['바로 쓸 돈', won(o[0])]]}; }
  if (w === 'b') { if (!co) return null; const b = (await js('./below.js', () => window.BELOW))?.co?.[at.t]?.b?.find(x => x[0] === k); return !b ? null : {who: name, when: '2026년 3분기', rows: [['순이익에 준 몫', won(b[1])], ...(b[2] != null ? [['1년 전', won(b[2])]] : [])], say: b[1] < 0 || b[2] < 0 ? '빼기는 순이익을 줄였다는 뜻이에요.' : ''}; }
  if (w === 'k') {
    if (co && at.ind !== 'bank' && !/은행/.test(co[2])) return null; const B = await js('./ind/bank.js', () => window.PROIND?.bank), g = (m, x, p) => m?.[x]?.[p]?.[0] ?? null, own0 = B.B.find(b => b.k === at.t || b.t === at.t), gt = B.G[at.t] ? at.t : own0?.k === 'jj' ? '055550' : own0?.t, grp = ['nii', 'non', 'ccr'].includes(k), G = grp || (at.grp || B.G[at.t]) && g(B.G[gt], k, 'a') != null, f = {nii: won, non: won, rwa: won, spr: F.pp}[k] || (['cov', 'lcr'].includes(k) ? F.pct : F.pct2);
    const get = (m, p) => (k === 'spr' ? (a => (a.some(v => v == null) ? null : a[0] - a[1]))([g(m, 'loanR', p), g(m, 'depR', p)]) : k === 'non' ? nonint(m, p) : k === 'ccr' ? ccr(m, p) : g(m, k, p)), m = G ? B.G[gt] : own0?.m, nm = m && (m._ || own0?.n), all = G ? Object.values(B.G) : B.B.map(b => b.m), nA = all.filter(x => get(x, 'a') != null).length, M = ['nii', 'non', 'rwa'].includes(k) ? null : med(all.map(x => get(x, 'a')));
    const v = m && get(m, 'a'), b = m && get(m, grp ? 'p' : 'b'), rows = [v != null && ['2026년 9월', f(v)], v != null && b != null && [grp ? '1년 전' : '2025년', f(b)], M != null && [`${G ? '상장 은행지주와 은행' : '은행'} ${nA}곳의 가운데`, f(M)]].filter(Boolean); return rows.length ? {who: v != null ? nm : '은행', when: grp ? '1~9월' : '', rows} : null;
  }
  if (w === 's') {
    const S = (await js('./ind/ship.js', () => window.PROIND?.ship)), o = S.Y[at.t] || Object.values(S.Y).find(x => x.t === at.t); if (!o) return null;
    if (k === 'bk') return {who: o.n, when: '2026년 9월 말', rows: [['수주잔고', won(o.bk[2])], ...(o.bk[1] ? [['2025년 말', won(o.bk[1])]] : []), ['한 해 매출로 나누면', F.yr(yrs(o))]]};
    const a = o[k]; return !a || a[1] == null ? null : {who: o.n, when: '2026년 9월 말', rows: [['지금', k === 'hr' ? F.fx(a[1]) : won(a[1])], ...(a[0] != null ? [['2025년 말', k === 'hr' ? F.fx(a[0]) : won(a[0])]] : [])]};
  }
  if (w === 'e') {
    if (!co) return null; await js(`./evx/${at.t}.js`, () => window.PROEVX?.[at.t]).catch(() => null); const L = window.PROEVX?.[at.t]?.i || [], key = {mkt: term.w, cb: term.w, merge: [term.n.includes('분할') ? '분할' : '합병'], guar: [term.n.includes('대여') ? '대여' : '보증'], stop: term.n === '중대재해' ? ['중대재해'] : ['정지', '중단'], reorg: [term.n.includes('회생') ? '회생' : '채권은행']}[k], e = L.filter(x => x.ty === k && !x.off && (!key || key.some(z => (x.t || '').includes(z)))).sort((a, b) => (a.d < b.d ? 1 : -1));
    if (!e.length) return {who: name, when: '', say: `받아 둔 최근 공시에서 이 회사의 ${term.n}${eul(term.n)} 찾지 못했어요.`}; const z = e[0], d = z.d;
    return {who: name, when: '가장 새 공시', say: `${d.slice(0, 4)}년 ${+d.slice(4, 6)}월 ${+d.slice(6)}일, ${z.t}${z.amt > 0 ? `, ${won(z.amt / 1e8)}` : ''}${e.length > 1 ? `. 이런 공시는 모두 ${e.length}건이에요` : ''}.`, link: `https://dart.fss.or.kr/dsaf001/main.do?rcpNo=${z.no}`};
  }
  return null;
}
