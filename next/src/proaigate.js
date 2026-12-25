// 언어 모델이 쓴 질문을 거르는 곳. tools 의 파이썬 판(gate.py)을 그대로 옮긴 것이라 둘을 같이 고쳐야 한다. 같은지는 live/test.mjs 가 잰다
export const SL = /\{\s*(e\d+)\s*\.\s*(\w+)\s*\}/g;
const UP = /늘어|늘었|늘고|늘면|늘린|늘며|늘렸|증가|급증|올랐|오른|올라|오르|커졌|커진|커지|높아|상승|불어|뛰었|뛴|확대|성장/, DN = /줄어|줄었|줄고|줄면|줄인|줄며|줄어드|줄였|감소|급감|내렸|내린|내려|작아|낮아|하락|떨어|축소|둔화|빠졌/;
export const BAN = /(?<!주)주가|목표가|저평가|고평가|(?<![판구])매수|매도 ?의견|사야|팔아야|투자 ?의견|종목 ?추천|밸류에이션|투자 ?매력/;
const CAUSE = /(?:으?로 인해|으?로 인한|때문에|영향으로|여파로|덕분에|덕에|탓에|힘입어|기인(?:하여|해|한))/g, SURE = /(때문|덕분|탓|영향)입니다|원인입니다|결과입니다|기인합니다|으로 (해석|풀이|분석)됩니다/;
const OURS = /(전망|예상|기대|예측|추정)(됩니다|되는데|되며|되고|되나|되지만|된다)|(할|될|질|날|를|릴) 것(입니다|으로 보입니다|으로 보이는데)|(좋아|나빠|늘어|줄어)(질|날|들) 것/;
const GEN = /(전망|계획|전략|방안|대책|목표|이유|배경|원인|까닭|의미|영향|상황)(은|이|을|는)?\s*(무엇|어떻|어떠|있습|있으|말씀|설명|궁금)/;
const FAM = [/매출|영업이익|이익률|원가|판매비|수수료|급여|광고|사업부|판매가격|보조금|비용|연구/, /재고|매출채권|현금흐름|매출|원재료|재공품|제품|상품|원가|가동률/, /취득|현금|부채|차입|시설투자|인수|배당|자기주식|금융|가동률|증설|투자/, /순이익|(?:^| )매출(?: |$)|현금흐름|이익률|보조금|환율|파생|외환|외화|법인세|세금|금융|지분|이자|영업이익|평가|처분|배당/, /계약|수주|고객|매출|척|납품|가동률|증설|제품|사업부|지역|선급|선수/];
const OKNUM = /1년 전|한 해 전|1~9월|[1-4]분기|\d차|두 |세 |한 번|하반기|상반기/g, sq = s => s.replace(/[\s().,·㈜'"“”‘’&/-]/g, '').toLowerCase();
const STOP = new Set('무엇 어떻게 언제 얼마 까닭 이유 배경 이번 다음 분기 회사 계획 전망 앞으로 향후 있습니까 무엇입니까 어떻습니까 됩니까 합니까 입니다 습니다 현재 관련 대한 위한 통해 따른 이후 가운데 예정 진행 늘어 줄어 증가 감소 매출 이익 사업 시장 제품 고객 투자 영향 수준 규모 추가 구체 주요 실적 1년 견줌 새로 적은 분기보고서 지난 사업보고서 당사'.split(' '));
const JO = /(으로부터|에서의|으로의|입니까|습니까|합니까|됩니까|입니다|습니다|에서|에게|까지|부터|으로|이나|보다|에는|에도|과의|와의|이며|하고|하는|하며|은|는|이|가|을|를|의|에|로|과|와|도|만)$/;
const uniq = a => [...new Set(a)], esc = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), slots = q => [...q.matchAll(SL)];
export function toks(s) {
  const o = []; for (let w of s.replace(SL, ' ').match(/[A-Za-z][A-Za-z0-9.+-]*|[가-힣]{2,}|\d+[A-Za-z]+/g) || []) { for (let i = 0; i < 2; i++) { const z = w.replace(JO, ''); if (z.length >= 2) w = z; } if (w.length >= 2 && !STOP.has(w) && !/^(늘|줄|올랐|내렸|높아|낮아|커졌)/.test(w)) o.push(w.toLowerCase()); }
  return uniq(o);
}
const strip = t => t.split(/ \((?:늘어남|줄어듦|손실에서|이익에서|손실이나|들어오다가|나가다가|올랐|내렸)|, 상대|, 지역/)[0].trim();
export const core = t => { const p = t.split(' | '); return strip(p.length > 2 ? p[2] : p.at(-1)); };
export const dirw = w => (['늘어남', '손실에서 이익으로', '나가다가 들어옴'].includes(w) ? '늘' : ['줄어듦', '이익에서 손실로', '들어오다가 나감'].includes(w) ? '줄' : '');
const segDir = t => { const a = t.search(UP), b = t.search(DN); return a >= 0 && (b < 0 || a < b) ? '늘' : b >= 0 ? '줄' : ''; };
export function mend(z0, L) {
  const z = {...z0}; let q = String(z.q || '').replace(/\s+/g, ' ').trim();
  q = q.replace(/\{\s*(e\d+)\s*\.\s*(\w+)\s*\}/g, '{$1.$2}').replace(/(\{e\d+\.\w+\})\s?(억 ?원|조 ?원|%p|퍼센트|%|원)(?=[\s,.은는이가을를의에로으]|$)/g, '$1');
  const n = L.name || ''; if (n.length > 1) q = q.replace(new RegExp(`(^|\\s)${esc(n)}(의|은|는|이|가)?\\s`, 'g'), '$1').trim(); if (/까$/.test(q)) q += '?';
  const ids = uniq([...slots(q).map(m => m[1]), ...(Array.isArray(z.ev) ? z.ev : [])].flatMap(x => String(x).match(/e\d+/g) || [])).filter(e => L.rows[e]);
  return {...z, q, ev: ids, names: (Array.isArray(z.names) ? z.names : []).map(String), k: String(z.k || ''), why: String(z.why || '').replace(/\s+/g, ' ').trim()};
}
export function whyNot(z, L) {
  const q = z.q, V = L.slots, R = L.rows, D = L.dir || {}, S = slots(q).map(m => [m[1], m[2]]), rest = q.replace(SL, ' '), has = (e, s) => V[e] && V[e][s] != null;
  if (q.length < 18 || q.length > 330) return '길이';
  if (/[{}]/.test(rest) || S.some(([e, s]) => !has(e, s))) return '없는 자리표';
  if (BAN.test(q)) return '투자 말';
  const P = q.split(/(?<=[.?!])\s+/).filter(Boolean), isQ = p => p.trimEnd().endsWith('?'), decl = P.filter(p => !isQ(p)), ask = P.filter(isQ);
  if (!ask.length || !isQ(P.at(-1))) return '물음 아님';
  if (/[一-鿿぀-ヿЀ-ӿ]/.test(q)) return '한국말이 아님';
  const st = sq(Object.values(R).map(t => t.split(' | ').slice(0, 3).join(' | ')).join(' '));
  const r = rest.replace(OKNUM, ' ').replace(/[A-Za-z][A-Za-z0-9.&+-]*|\d+(?:[&~/-]\d+)+[가-힣]*|\d+[A-Za-z][A-Za-z0-9]*|\d+[가-힣]{1,}/g, m => { if (st.includes(sq(m))) return ' '; for (let k = m.length - 1; k > 1; k--) if (m.length - k <= 2 && st.includes(sq(m.slice(0, k)))) return ' '; return m; });
  if (/\d/.test(r) || /[일이삼사오육칠팔구]십 ?(억|조|%|퍼)|조 원|억 원/.test(rest)) return '숫자를 직접 씀';
  if ((r.match(/[A-Za-z]{2,}/g) || []).some(w => !['ess', 'ai', 'it', 'ev', 'capex', 'lng', 'b2b', 'b2c', 'ir'].includes(w.toLowerCase()))) return '증거에 없는 이름';
  for (const n of z.names) { const k = sq(n.replace(SL, '')); if (k.length > 1 && sq(q).includes(k) && !st.includes(k) && !n.split(/\s+/).filter(Boolean).every(w => st.includes(sq(w)))) return '증거에 없는 이름'; }
  if ((L.name || '').length > 2 && q.includes(L.name)) return '회사 이름';
  if (SURE.test(q)) return '까닭 단정';
  for (const m of q.matchAll(CAUSE)) { const e = m.index + m[0].length; if (st.includes(sq(q.slice(Math.max(0, m.index - 9), e)))) continue; if (/(했|었|았|였|졌|됐|렸)(는데|으나|지만|습니다|고|음에도|으며)/.test(q.slice(e, e + 60))) return '까닭 단정'; }
  if (decl.some(p => OURS.test(p) && !/회사는|보고서에|적었|밝혔|고 (했|합)/.test(p)) || /(증가|감소|개선|악화|하락|상승|성장)(할|될) 것으로 (전망|예상)되는데/.test(q)) return '우리가 전망';
  for (const m of slots(q)) {
    const [, e, s] = m, w = D[e] || '', end = m.index + m[0].length, t = q.slice(end, end + 34).split(/[,.?]|\{|데 반해|반면|지만|으나|는데|고 /)[0], dd = segDir(/^(과|와|의|이|가|을|를)\s/.test(t) ? t.slice(0, 6) : t), dw = dirw(w), vd = s === 'v' || s === 'd';
    const cost = /원가|비용|부채|재고|손실|차손|판매비|차입/.test(core(R[e])), gb = /^(만큼|으로|로|나|포인트)?\s?(크게|다소|소폭)?\s?개선/.test(t) ? '좋' : /^(만큼|으로|로|나)?\s?(크게|다소|소폭)?\s?악화/.test(t) ? '나' : '';
    if (vd && dd && !gb && dw && dd !== dw) return '방향이 거꾸로';
    if (vd && gb && dw && (gb === '좋') !== ((dw === '늘') !== cost)) return '방향이 거꾸로';
    if (vd && /손실|비용|나간/.test(w) && (w.includes('커짐') ? /개선/ : /악화/).test(t)) return '방향이 거꾸로';
    if (s[0] === 'n') { const v = V[e][s], row = R[e].split(' | ')[2], j = row.indexOf(v), a = j >= 0 ? segDir(row.slice(j + v.length, j + v.length + 14).split(/[,.]|는데|고 /)[0]) : ''; if (a && dd && a !== dd) return '방향이 거꾸로'; }
  }
  if (/\{(e\d+)\.v\}\s?에서[^{}]{0,10}\{\1\.p\}/.test(q)) return '방향이 거꾸로';
  const named = new Map(); for (const [e, w] of Object.entries(D)) { const c = core(R[e]), d = dirw(w); if (d && c.length >= 2 && c.length <= 24) named.set(c, (named.get(c) || new Set()).add(d)); }
  const q0 = q.replace(SL, '#');
  for (const [c, w] of named) { if (w.size !== 1) continue; for (const m of q0.matchAll(new RegExp(`(?:^|[,.?!]\\s*|지만 |으나 |는데 |했고 |반면 |[가운]데 )${esc(c)}(?:은|는|이|가|도)\\s([^,.?{}]{0,16})`, 'g'))) {
    if (m[1].includes('#')) continue; const t = m[1].split(/지만|으나|는데|고 |데도|에도|반면/)[0], dd = segDir(t);
    if (dd && !w.has(dd) && !/개선|악화|둔화|성장/.test(t) && !/율|몫|비중|부문|사업/.test(t.slice(0, 8)) && !/(까지|으로|로|면|릴|일|할|키|시킬|려|기|수 ?있|계획)/.test(t)) return '방향이 거꾸로'; }
    for (const m of q0.matchAll(new RegExp(`(?:^|[,.?!]\\s*|[은는이가을를서인한된난로]\\s)${esc(c)}(?:의|이|가)?\\s?(증가|감소|급증|급감|늘어난|줄어든|늘어나|줄어드)`, 'g'))) if (!w.has(segDir(m[1])) && !/(으로|로|면|시킬|할|려)/.test(q0.slice(m.index + m[0].length, m.index + m[0].length + 3))) return '방향이 거꾸로'; }
  const b = bind(q, R); if (b) return b;
  const E = uniq(S.map(x => x[0])), big = E.filter(e => L.grp[e] === 'ㄱ');
  if (big.length >= 2 && /불구|반면|상충|인데도|했는데도|데도|모순|괴리/.test(q)) { const F = big.slice(0, 3).map(e => R[e].split(' | ').slice(1, 3).join(' ')); if (!FAM.some(p => F.every(t => p.test(t)))) return '거짓 이음'; }
  if (/매출원가(?!율)/.test(q) && /매출원가율/.test(q) && /불구|반면/.test(q)) return '거짓 이음';
  const tq = new Set(toks(q)), real = S.some(x => x[1] !== 's'), ov = Math.max(0, ...z.ev.filter(e => L.grp[e] === 'ㄷ' || core(R[e]).length > 60).map(e => toks(R[e].split(' | ')[2]).filter(w => tq.has(w)).length));
  if (!real && ov < 3) return '알맹이 없음';
  const la = ask.at(-1), ta = toks(la).filter(w => !/(전망|계획|전략|방안|대책|목표|이유|배경|원인|까닭|의미|영향|상황|구체|수익|성장|향후|미래|기여|전체|효과)/.test(w)), g = GEN.test(la), ls = slots(la).length > 0;
  if (g && ta.length < 1 && !ls && P.length > 1 && toks(decl.join(' ')).length < 2) return '물음이 뻔함';
  if (g && decl.length && ta.length && !ls && !/(이|그|해당|이런|이러한) /.test(la.slice(0, 14))) {
    const dt = (toks(decl.join(' ')).join(' ') + ' ' + S.map(x => core(R[x[0]])).join(' ')).toLowerCase(), lab = Object.keys(R).filter(e => L.grp[e] !== 'ㄱ').map(e => core(R[e])).join(' ').toLowerCase(), dw = dt.split(/\s+/).filter(Boolean);
    if (!ta.some(w => dt.includes(w) || dw.some(x => x.length > 2 && w.includes(x))) && ta.some(w => lab.includes(w))) return '물음이 뻔함';
  }
  if (g && P.length === 1 && !real && ta.length < 3) return '물음이 뻔함';
  return '';
}
const ENT = /^(?:사업부|큰 고객|지역|매출에서|가동률|판매 길|재고|고객|진행|공급계약|시설투자|인수|해지|수주잔고|정부)/, METR = /^(매출|매출액|영업이익|순이익|영업이익률|매출원가|매출총이익|매출원가율|판매비와관리비|재고자산|매출채권|현금및현금성자산|부채비율|유형자산|유형자산 취득|영업활동 현금흐름|부채총계|자본총계|매출에서 판매비와 관리비의 몫)$/;
function bind(q, T) {
  const L = Object.fromEntries(Object.entries(T).map(([e, t]) => [e, core(t)])), hd = Object.fromEntries(Object.entries(T).map(([e, t]) => [e, t.includes(' | ') ? t.split(' | ')[1] : ''])), mt = t => (t.includes('영업이익') ? '영업이익' : t.includes('매출') ? '매출' : '');
  for (const s of q.split(/(?<=[.?]) /)) {
    const seen = new Set(), M = slots(s);
    for (const m of M) {
      const e = m[1]; if (seen.has(e)) continue; seen.add(e); const pre = s.slice(0, m.index).replace(SL, ' '), cut = Math.max(0, ...M.filter(z => z.index + z[0].length <= m.index && z[1] !== e).map(z => z.index + z[0].length)), win = s.slice(cut, m.index), free = L[e].length > 40 || m[2][0] === 'n' || m[2] === 'r' || (s.includes('각각') && pre.includes(L[e]));
      let best = null, top = []; for (const [k, l] of Object.entries(L)) { if (l.length <= 1 || l.length > 40) continue; const i = win.lastIndexOf(l); if (i < 0) continue; const a = i + l.length; if (!best || a > best[0] || (a === best[0] && l.length > best[1])) { best = [a, l.length]; top = [k]; } else if (a === best[0] && l.length === best[1]) top.push(k); }
      top.sort((a, b) => (a < b ? 1 : -1)); const mw = (win.match(/매출원가|매출총|매출채권|영업이익|매출/g) || []).at(-1), he = mt(hd[e]);
      if (hd[e].startsWith('사업부') && mw && he && (mw === '매출' || mw === '영업이익') && mw !== he) return '이름과 숫자가 어긋남';
      if (top.length && !free) {
        if (!top.includes(e) && L[e] !== L[top[0]]) { const tm = METR.test(L[top[0]]), ent = ENT.test(hd[e]) && tm && (pre.includes(L[e]) || q.includes(L[e]) || (a => toks(L[e]).some(x => a.has(x)))(new Set(toks(win)))), w = new Set(toks(win.slice(best[0] - best[1]))); if (!ent && (tm || METR.test(L[e]) || !toks(L[e]).some(x => w.has(x)))) return '이름과 숫자가 어긋남'; }
        const i = q.indexOf(s), before = q.slice(0, i > 0 ? i : 0); if (METR.test(L[e]) && !ENT.test(hd[e]) && !/전체|전사|회사|연결|합계|총/.test(win) && Object.entries(L).some(([k, l]) => hd[k].startsWith('사업부') && pre.includes(l) && hd[k].includes(L[e]) && l.length > 1 && !METR.test(l)) && ![...'은는이가'].some(x => before.includes(L[e] + x))) return '이름과 숫자가 어긋남'; }
      else {
        const W = ((L[e] + ' ' + hd[e].replace(/석 달|분기 말|견줌|1년 전과?|지난해 말과?|순이익을 움직인 줄|크게|항목|비율/g, ' ')).match(/[A-Za-z0-9.&-]{2,}|[가-힣]{2,}/g) || []).map(w => w.toLowerCase()).filter(w => !['까지', '이번', '새로', '적은', '분기', '보고서'].includes(w)); if (L[e].includes('현금')) W.push('현금');
        const near = (pre + ' ' + s.slice(m.index + m[0].length, m.index + m[0].length + 30)).toLowerCase(); if (!W.some(w => near.includes(w))) return '무엇의 숫자인지 안 적음';
      }
    }
  }
  return '';
}
export const KIND = ['제품과 시장', '이익률의 앞길', '투자와 돈', '고객과 수주', '위험'], GAP = '어긋난 곳';
function score(z, L, i) {
  const g = z.ev.map(e => L.grp[e]), t = toks(z.q).filter(w => /[A-Za-z]/.test(w) || w.length > 2).length; let s = 2 - i * .06 + Math.min(t, 6) * .12;
  if (z.k !== GAP) s += (g.includes('ㄷ') ? .9 : 0) + (g.includes('ㄴ') ? .7 : 0) - (g.length && g.every(x => x === 'ㄱ') ? .9 : 0) + ((L.tp || []).some(([, , e]) => e.some(x => z.ev.includes(x))) ? .4 : 0);
  else s += .5 * new Set(slots(z.q).map(m => m[1])).size + (z.ev.some(e => L.rows[e].includes('어긋난')) ? .6 : 0);
  if (GEN.test(z.q)) s -= .5; if (/언제|얼마|어느|몇|어디|어떤 (고객|제품|조건)/.test(z.q)) s += .5; if (/부채비율|현금및현금성자산/.test(z.q)) s -= .8; return s;
}
function same(a, b) {
  const E = z => new Set(slots(z.q).length ? slots(z.q).map(m => m[1]) : z.ev), g = s => { const o = new Set(); for (let i = 0; i < s.length - 2; i++) o.add(s.slice(i, i + 3)); return o; }, A = E(a), B = E(b), x = g(a.q.replace(SL, '')), y = g(b.q.replace(SL, '')), n = (p, q) => [...p].filter(v => q.has(v)).length, r = n(x, y) / Math.max(1, Math.min(x.size, y.size)), k = n(A, B);
  return (A.size && B.size && k / (A.size + B.size - k) > .5) || r > .55 || (a.ev.length && b.ev.length && a.ev[0] === b.ev[0] && r > .3);
}
export function cleanWhy(w) { return w.length < 8 || w.length > 160 || /[{}\d]/.test(w.replace(/(?<![\d가-힣])(HBM\d?|LFP|B2B|2차)|[A-Za-z]+\d+/g, '')) || BAN.test(w) || OURS.test(w) || SURE.test(w) ? '' : w; }
export function choose(Q, L, nf = 5, ng = 3) {
  const ok = [], bad = []; (Array.isArray(Q) ? Q : []).forEach((z0, i) => { if (!z0 || typeof z0 !== 'object') return; const z = mend(z0, L); z.why_not = whyNot(z, L); z.s = score(z, L, i); if (![...KIND, GAP].includes(z.k)) z.k = z.ev.length && z.ev.every(e => L.grp[e] === 'ㄱ') ? GAP : KIND[0]; (z.why_not ? bad : ok).push(z); });
  ok.sort((a, b) => b.s - a.s); const U = []; for (const z of ok) if (!U.some(u => same(z, u))) U.push(z); else { z.why_not = '같은 일을 또 물음'; bad.push(z); }
  const F = U.filter(z => z.k !== GAP), G = U.filter(z => z.k === GAP), pick = []; for (let r = 0; r < 3; r++) for (const k of KIND) { const z = F.find(z => z.k === k && !pick.includes(z)); if (z && pick.length < nf && pick.filter(p => p.k === k).length <= r) pick.push(z); }
  const g = G.slice(0, ng), left = nf + ng - pick.length - g.length; if (left > 0) for (const z of U.filter(z => !pick.includes(z) && !g.includes(z)).slice(0, left)) (z.k === GAP ? g : pick).push(z);
  return [pick, g, bad];
}
/* 모자란 묶음. 한 번 더 부탁할 때 쓴다 */
export function need(Q, L) {
  const [p, g, bad] = choose(Q, L, 99, 99), n = {}, have = k => p.some(z => z.k === k), miss = KIND.filter(k => !have(k)), lack = Math.max(0, 5 - p.length);
  for (const k of [...miss, ...KIND, ...KIND].slice(0, Math.max(lack, Math.min(miss.length, 2)))) n[k] = (n[k] || 0) + 1; if (g.length < 3) n[GAP] = 3 - g.length;
  return {n, bad: bad.map(z => [z.q, z.why_not]), good: [...p, ...g].map(z => z.q)};
}
