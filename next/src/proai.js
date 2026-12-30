import {ltm} from './prowas';
// 누를 때 새로 묻는 예상 질문. 진짜 숫자는 이 브라우저에 두고, 자리표와 방향과 크기 묶음만 노몬 서버로 보낸다. 돌아온 답의 자리표는 여기서 채운다.
// 서버 주소가 비어 있으면 화면에 아무것도 나오지 않는다. 시험할 때만 window.GNOMON_AI_URL 로 바꿔 넣는다
import {won} from './ProFact';
import {back} from './proask';
import {off} from './proaiamt';
import {SL, choose, need, core, cleanWhy, GAP, whyNot, mend} from './proaigate';
import {ASOF as ASOF_} from './live.js';
const ADDR = '';   // 준수 님이 서버를 올리기로 하면 여기에 주소를 적는다
export const aiUrl = () => globalThis.GNOMON_AI_URL || ADDR;
const W = v => `${v < 0 ? '−' : ''}${won(Math.abs(v))} 원`, P1 = v => `${v < 0 ? '−' : ''}${Math.abs(v).toFixed(1)}%`, ym = d => (String(d || '').length >= 6 ? `${d.slice(0, 4)}년 ${+d.slice(4, 6)}월` : null), FIN = /은행|보험|증권|금융|신탁/;
const DROP = /합 ?계|총계|^기타|기타비용|기타수익|감가상각|퇴직급여|복리후생|세금과|소모품|여비|통신비|잡손실|잡이익|교육훈련|도서|접대|수선비|차량|환입|주식보상/, LOOSE = /^(국내|해외|수출|내수|상품|제품|기타|합 ?계|조정|외부 ?고객|기타부문|공통|제품 ?매출|상품 ?매출|기타 ?매출)$/;
const NUM = /(?<![\d~.,])−?(?:\d[\d,]*(?:\.\d+)?조 ?원|(?:USD|EUR|US\$|\$) ?\d[\d,.]*\d(?: ?(?:백만|억|만))?|20\d\d년 ?\d{1,2}월(?: ?\d{1,2}일)?|(?:\d[\d,]*조 ?)?(?:\d[\d,.]*~)?\d[\d,]*(?:\.\d+)?(?:십억|백만|천만|천억|천|억|만)? ?(?:원|%p|%|달러|불|유로|위안|엔(?![가-힣])|주(?![가-힣])|척|MWh|GWh|MW|GW|톤|㎡|리터|개국|배(?![가-힣]))|20\d\d년|\d{1,3}(?:,\d{3})+|\d+ ?(?:조|억|만)(?= |$))/g;
/* 서버(worker.js)가 받지 않는 숫자의 꼴. 위에서 놓친 것도 여기 걸리면 자리표로 바꾼다 */
const MONEY = /\d[\d,.]*\s?(조|억|만|천|백만|십억)?\s?(원|달러|불|유로|엔|위안|%|퍼센트|배(?![가-힣]))|(USD|EUR|US\$|\$|₩)\s?\d[\d,.]*|\d{1,3}(,\d{3})+|\d[\d,.]*\s?(조|억)/g;
/* 값과 앞 값으로 방향과 크기 묶음. 부호가 바뀌면 말로 적고, 앞 값이 작아 비율이 뜻이 없으면 .d 를 주지 않는다 */
function move(n, v, p, u, base) {
  if (v == null || p == null) return {w: '', d: null, z: ''}; const cash = n.includes('현금흐름');
  if (u === '%') { const g = Math.abs(v - p); return {w: g < .05 ? '' : v > p ? '늘어남' : '줄어듦', d: g < .05 ? null : `${g.toFixed(1)}%p`, z: g < 1 ? '거의 그대로' : g < 3 ? '조금' : g < 8 ? '꽤' : '크게'}; }
  if ((p < 0) !== (v < 0) && p !== 0) return {w: p < 0 ? (cash ? '나가다가 들어옴' : /이익|손익/.test(n) ? '손실에서 이익으로' : '') : cash ? '들어오다가 나감' : /이익|손익/.test(n) ? '이익에서 손실로' : '', d: null, z: '크게'};
  if (p < 0) return {w: v < p ? '손실이나 나간 돈이 커짐' : '손실이나 나간 돈이 작아짐', d: null, z: Math.abs(v / p - 1) < .15 ? '조금' : '크게'};
  if (p === 0) return {w: '', d: null, z: ''}; const r = Math.abs(v / p - 1); return {w: v === p ? '' : v > p ? '늘어남' : '줄어듦', d: r > 3 || p < base ? null : `${(r * 100).toFixed(0)}%`, z: r < .03 ? '거의 그대로' : r < .15 ? '조금' : r < .5 ? '꽤' : r < 1.5 ? '크게' : '몇 배'};
}
/* flat: 방향과 크기를 빼고 보낼 때. 크기로 고르거나 줄 세우면 그것만으로 새기 때문에, 있는 항목을 늘 같은 차례로 다 적는다 */
/* 증거 장부. 순서와 이름은 tools 의 mat.py 와 같은 꼴이라 검사기가 그대로 돈다. low: 보내는 줄(숫자 없음), rows: 이 브라우저에만 있는 줄 */
export function book({P, t, D, f, A, LQ, X, flat = false}) {
  const co = P.co[t], ind = co[2] || '', L = {name: co[0], ind, LQ, slots: {}, rows: {}, grp: {}, dir: {}, low: {}, bare: {}, tp: [], say: {}}; let n = 0;
  const add = (g, head, name, slots, w = '', z = '', show, tail = '') => { const e = `e${++n}`, V = {}, sw = m => { const h = Object.entries(V).find(([, v]) => v === m.trim()); if (h) return `{?.${h[0]}}`; const k = `n${Object.keys(V).length + 1}`; V[k] = m.trim(); return `{?.${k}}`; };
    if (show === undefined) { show = name.replace(MONEY, sw); tail = tail.replace(MONEY, sw); slots = {...slots, ...V}; } const s = Object.fromEntries(Object.entries(slots).filter(([, v]) => v)), k = Object.keys(s).map(x => `{${e}.${x}}`); L.slots[e] = s; L.grp[e] = g; L.dir[e] = w; L.rows[e] = [e, head, name + (w ? ` (${w})` : '') + tail.replace(/\{\?\.(n\d+)\}/g, (m, k) => V[k])].join(' | '); tail = tail.replace(/\{\?\./g, `{${e}.`); const inl = show.replace(/\{\?\./g, `{${e}.`), free = k.filter(x => !inl.includes(x)); L.low[e] = [e, head, inl + (w ? ` (${w})` : '') + tail, ...(z ? [`크기: ${z}`] : []), ...(free.length ? [free.join(' ')] : [])].join(' | '); L.bare[e] = [e, head, inl + tail, ...(free.length ? [free.filter(x => !x.endsWith('.d}')).join(' ') || `{${e}.d}`] : [])].join(' | '); return e; };
  const val = (v, u) => (v == null ? null : u === '%' ? P1(v) : W(v)), put = (g, head, name, v, p, u, base = 0) => { const m = move(name, v, p, u, base); return add(g, head, name, {v: val(v, u), p: val(p, u), d: m.d}, m.w, m.z); };
  const text = (g, head, s) => { s = s.replace(/\s+/g, ' ').replace(/\|/g, ' ').trim(); if (s.length > 200) s = s.slice(0, 200).replace(/\s\S*$/, '') + '…'; const V = {}; let k = 0; const sw = m => { const h = Object.entries(V).find(([, v]) => v === m.trim()); if (h) return `{?.${h[0]}}`; V[`n${++k}`] = m.trim(); return `{?.n${k}}`; }, show = s.replace(NUM, sw).split(/(\{\?\.n\d+\})/).map((z, i) => (i % 2 ? z : z.replace(MONEY, sw))).join(''); return add(g, head, s, V, '', '', show); };
  const a = D[LQ] || {}, b = D[back(LQ, 4)] || {}, q1 = D[back(LQ, 1)] || {}, rev = a.rev > 0 ? a.rev : Math.abs(a.op ?? a.ni ?? 0) * 5 || 1, base = rev * .004, C = [], fi = FIN.test(ind);
  const c1 = (head, name, v, p, u, k = 1, must = 0) => { if (v == null || p == null) return; if (flat) { C.push([1000 - C.length, head, name, v, p, u]); return; } const mv = u === '%' ? Math.abs(v - p) / 25 : Math.abs(v - p) / rev, rel = u === '%' ? 1 : Math.abs(v - p) / Math.max(Math.abs(p), base); if (must || (mv >= .008 && rel >= .1 && (u !== '%' || Math.abs(v - p) >= 1))) C.push([must * 100 + mv * k * Math.min(1.5, .4 + rel), head, name, v, p, u]); };
  c1('석 달 손익 (1년 전과 견줌)', '매출', a.rev, b.rev, '억', 1, 3); c1('석 달 손익 (1년 전과 견줌)', '영업이익', a.op, b.op, '억', 1, 2); c1('석 달 손익 (1년 전과 견줌)', '순이익', a.ni, b.ni, '억', 3, fi ? 1 : 0);
  if (!fi && a.rev > 0 && b.rev > 0) {
    const r = (o, k) => (o[k] == null ? null : o[k] / o.rev * 100); [['op', '영업이익률', 1.5], ['cogs', '매출원가율', 1], ['sga', '매출에서 판매비와 관리비의 몫', 1]].forEach(([k, nm, w]) => { const v = r(a, k), p = r(b, k); if (v != null && p != null && (flat || (Math.abs(v) < 100 && Math.abs(p) < 100))) c1('비율 (1년 전과 견줌)', nm, v, p, '%', w); });
    c1('분기 말 (1년 전과 견줌)', '재고자산', a.inv, b.inv, '억', .8); c1('분기 말 (1년 전과 견줌)', '매출채권', a.ar, b.ar, '억', .8); c1('분기 말 (1년 전과 견줌)', '현금및현금성자산', a.cash, b.cash, '억', .5); c1('석 달 현금 (1년 전과 견줌)', '영업활동 현금흐름', a.cfo, b.cfo, '억'); c1('석 달 현금 (1년 전과 견줌)', '유형자산 취득', a.capex, b.capex, '억');
  }
  if (!flat && a.op != null && q1.op != null && Math.abs(a.op - q1.op) > Math.max(.2 * Math.abs(q1.op), base * 2)) C.push([.35, '석 달 손익 (바로 앞 분기와 견줌)', '영업이익', a.op, q1.op, '억']);
  const E = (A?.e || []).filter(e => e[2] != null && !(e[2] === 0 && !e[3])), of = k => E.filter(e => e[0] === k);
  if (LQ === '2026Q3' && !flat) for (const [k, h, w] of [['sga', '판매비와 관리비 항목', 1.2], ['inv', '재고 속 (지난해 말과 견줌)', .7], ['sub', '정부 보조금', 1.2]]) of(k).forEach(e => !DROP.test(e[1]) && !/재고자산$/.test(e[1]) && Math.max(Math.abs(e[2]), Math.abs(e[3] || 0)) >= base * 1.5 && c1(h, e[1], e[2], e[3], '억', w));
  C.sort((x, y) => y[0] - x[0]); const S = new Set(), H = {}; let m = 0; for (const [, h, nm, v, p, u] of C) { const k = h.slice(0, 4) + nm; if (S.has(k) || (!flat && (m >= 10 || (H[h] || 0) >= 4))) continue; S.add(k); H[h] = (H[h] || 0) + 1; m++; put('ㄱ', h, nm, v, p, u, base); }
  /* 부문, 고객, 가동률: 분기보고서에서 읽은 것 */
  const LAB = {seg_rev: ['사업부 매출', 5], seg_op: ['사업부 영업이익', 5], mix: ['매출에서 차지하는 몫', 4], asp: ['평균 판매가격 바뀜', 3], rate: ['가동률', 4], cust: ['큰 고객 매출', 3], geo: ['지역 매출', 4], chan: ['판매 길 비중', 2], back: ['수주잔고', 3]};
  for (const [k, [h, lim]] of Object.entries(LAB)) { let Z = of(k).filter(e => !LOOSE.test(e[1].trim())); if (/^(seg|geo)/.test(k)) { const s = Z.reduce((x, e) => x + Math.abs(e[2]), 0); Z = Z.filter(e => Math.max(Math.abs(e[2]), Math.abs(e[3] || 0)) >= s * .03); } const top = Math.max(0, ...Z.map(e => Math.abs(e[2]))); [...Z].sort((x, y) => (k === 'rate' ? Math.abs(y[2] - (y[3] ?? y[2])) - Math.abs(x[2] - (x[3] ?? x[2])) : Math.abs(y[2]) - Math.abs(x[2]))).slice(0, lim).forEach(e => { if (k === 'asp') { const w = e[2] > 0 ? '올랐음' : '내렸음', i = add('ㄴ', h, e[1], {d: P1(Math.abs(e[2]))}, w); L.dir[i] = e[2] > 0 ? '늘어남' : '줄어듦'; } else if (k === 'back') e[2] && add('ㄴ', h, e[1], {v: W(e[2])}); else put('ㄴ', h + (e[5] && k !== 'mix' ? ` (${e[5]}, 1년 전과 견줌)` : ''), e[1], e[2], e[3], e[4], e[4] === '억' ? top * .02 : 0); }); }
  of('acq').slice(0, 2).forEach(e => add('ㄴ', '인수', e[1], {v: e[2] ? W(e[2]) : null, s: ym(e[5])}));
  (f?.cust || []).filter(c => c[0] && !/고객|기타/.test(c[0]) && c[2]?.length).slice(0, 4).forEach(c => { const x = c[2].find(z => z[1] != null && z[3] === '전체' && !z[4]); add('ㄴ', `고객 (${f.y}년, 지난 사업보고서)`, c[0].slice(0, 50), {r: x ? P1(x[1]) : null}); });
  const now = ASOF_, far = e => (!e ? '' : +e.slice(0, 4) - 2026 < 1 ? '1년 안에 끝남' : +e.slice(0, 4) - 2026 < 3 ? '한두 해 뒤 끝남' : '세 해 넘게 이어짐');
  for (const [k, h, lim] of [['con', '공급계약 공시', 5], ['inv', '시설투자 공시', 3]]) { const Z = (f?.deal || []).filter(d => d.k === k && d.live && !d.sub && d.d >= '20251224' && d.n).sort((x, y) => (y.a || 0) - (x.a || 0)), Y = [...Z.slice(0, lim - 2), ...Z.slice(lim - 2).sort((x, y) => (x.d < y.d ? 1 : -1)).slice(0, 2)]; Y.forEach(d => add('ㄴ', h, d.n.replace(/[|\n]/g, ' ').slice(0, 60), {v: d.a ? W(d.a / 1e8) : null, s: ym(d.d), t: d.e && d.e > now ? ym(d.e) : null, r: d.p ? P1(d.p) : null}, '', [d.p > 20 ? '회사 크기에 견줘 매우 큼' : d.p > 5 ? '꽤 큼' : d.p ? '작은 편' : '', d.e > now ? far(d.e) : ''].filter(Boolean).join(', '), undefined, d.w && !/유보|비공개/.test(d.w) ? `, 상대 ${d.w.replace(/[|\n]/g, ' ').slice(0, 40)}` : '')); }
  (X?.fw?.[t] || []).forEach(([k, w, s]) => text('ㄷ', `${k}, ${w}`, s));
  const T = X?.tp?.find(([r]) => new RegExp(r).test(ind))?.[1] || []; T.forEach(([s, k, r]) => { const re = new RegExp(r), e = Object.keys(L.rows).filter(i => re.test(L.rows[i].split(' | ').slice(1, 3).join(' '))).sort((x, y) => 'ㄷㄴㄱ'.indexOf(L.grp[x]) - 'ㄷㄴㄱ'.indexOf(L.grp[y])); if (e.length) L.tp.push([s, k, e.slice(0, 5)]); });
  return L;
}
const esc = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
/* 밖으로 나가는 것 전부. 화면이 이것을 그대로 보여 주고, 누르면 이것만 나간다. hide: 회사 이름 빼기, blind: 방향과 크기도 빼기 */
export function parcel(L, {hide = true, blind = false, wish = ''} = {}) {
  const head = {'ㄱ': blind ? '[ㄱ 이번 분기 숫자, 크기로 고르지 않음]' : '[ㄱ 이번 분기에 크게 움직인 것]', 'ㄴ': '[ㄴ 부문, 제품, 고객, 가동률, 계약과 공시]', 'ㄷ': '[ㄷ 보고서 글에서 앞날과 닿은 문장]'}, ev = [], nm = L.name.replace(/\(주\)|㈜|주식회사/g, '').trim(), re = new RegExp(`${/^[A-Za-z0-9]{1,3}$/.test(nm) ? `(?<![A-Za-z0-9])${esc(nm)}(?![A-Za-z0-9])` : esc(nm)}(?:㈜|\\(주\\))?`, nm.length > 3 ? 'gi' : 'g');
  const mask = s => (hide && nm.length > 1 ? s.split(/(^e\d+ \| |\{[^}]*\})/).map((z, i) => (i % 2 ? z : z.replace(re, '이 회사').replace(/이 회사(은|이(?= )|을|과|으로)/g, (m, j) => `이 회사${{'은': '는', '이': '가', '을': '를', '과': '와', '으로': '로'}[j]}`))).join('') : s);
  for (const g of 'ㄱㄴㄷ') { const x = Object.keys(L.grp).filter(e => L.grp[e] === g); if (x.length) ev.push(head[g], ...x.map(e => mask((blind ? L.bare : L.low)[e]))); }
  if (L.tp.length) ev.push('[ㄹ 이 업종 발표장에서 늘 나오는 주제와 이 회사에 있는 증거]', ...L.tp.map(([s, k, e]) => `- ${k}: ${s} → ${e.join(', ')}`));
  return {v: 1, ind: L.ind, quarter: L.LQ, name: hide ? '' : L.name, wish: wish.replace(NUM, '○').replace(MONEY, '○').replace(/\d[\d,.]*/g, '○').replace(/\s+/g, ' ').trim().slice(0, 120), ev};
}
/* 보내기 전 마지막 확인: 이 브라우저에만 있는 값이 한 글자라도 섞였으면 보내지 않는다 */
export function leak(L, body) { const s = JSON.stringify(body), V = [...new Set(Object.values(L.slots).flatMap(o => Object.values(o)))].filter(v => /\d.*(원|%|달러|불|유로|억|조|척|톤|W)/.test(v)); return V.filter(v => s.includes(v)); }
const post = async body => { let r; try { r = await fetch(`${aiUrl().replace(/\/$/, '')}/ask`, {method: 'POST', headers: {'content-type': 'application/json'}, body: JSON.stringify(body), credentials: 'omit', referrerPolicy: 'no-referrer', signal: AbortSignal.timeout(100000)}); } catch { throw new Error('서버에 닿지 못했어요. 지금 있는 질문은 그대로 쓸 수 있어요.'); } let o = null; try { o = await r.json(); } catch { /* 아래에서 */ } if (!r.ok || !Array.isArray(o?.questions)) throw new Error(o?.error || '답을 받지 못했어요. 잠시 뒤에 다시 해 주세요.'); return o; };
const bat = v => { const l = v.at(-1); if (l === '%' || /[2459]/.test(l)) return 0; if (l === 'p') return 0; const c = l.charCodeAt(0); return c >= 0xac00 && c <= 0xd7a3 ? (c - 0xac00) % 28 : /[lmnr013678]/i.test(l) ? 1 : 0; }, PAIR = [['으로', '로'], ['이', '가'], ['은', '는'], ['을', '를'], ['과', '와']];
export function fill(q, L) { return q.replace(/\{(e\d+)\.(\w+)\}(으로|로|이|가|은|는|을|를|과|와)?(?![가-힣])/g, (m, e, s, j) => { const v = L.slots[e][s], p = j && PAIR.find(x => x.includes(j)); return v + (p ? (bat(v) && !(bat(v) === 8 && p[1] === '로') ? p[0] : p[1]) : ''); }).replace(SL, (m, e, s) => L.slots[e][s]); }
const WHO = {'제품과 시장': '사업 책임자', '고객과 수주': '사업 책임자', '투자와 돈': '재무 책임자', '이익률의 앞길': '재무 책임자', '위험': '대표', [GAP]: '재무 책임자'};
export const sign = L => Object.values(L.slots).map(o => Object.values(o).join()).join('|');
const show = (z, i, L) => ({id: `ai:${i}:${z.q.length}`, sec: 'ai', g: z.k, who: WHO[z.k], q: fill(z.q, L), why: cleanWhy(z.why), ev: z.ev.slice(0, 4).map(e => { const c = core(L.rows[e]), s = L.slots[e]; return [c.length > 44 ? `${c.slice(0, 43)}…` : c, s.v || s.d || s.n1 || '', s.p || '']; }).filter(x => x[1])});
/* 묻고, 거르고, 모자라면 한 번 더(방향을 뺀 때는 빼고). 두 번째에 나가는 것은 첫 번째와 같은 증거 줄과, AI 가 쓴 자리표 질문뿐 */
export async function askAi(L, opt, WHY, step = () => {}) {
  const body = parcel(L, opt), bad = leak(L, body); if (bad.length) throw new Error('보낼 글에 숫자가 섞여 있어 멈췄어요. 노몬에 알려 주세요.');
  step(1); const r = await post(body); let Q = r.questions, left = r.left, n = need(Q, L);
  if (Object.keys(n.n).length && !opt.blind) { step(2);   // 방향을 뺐을 때는 다시 묻지 않는다. "방향이 반대예요"라고 돌려주는 것만으로 방향이 새기 때문
    try { const s = await post({...body, fix: {n: n.n, bad: n.bad.slice(0, 8).map(([q, w]) => [q.replace(MONEY, '○').slice(0, 160), WHY[w] || w]), good: n.good.slice(0, 12).map(q => q.replace(MONEY, '○').slice(0, 90))}}); Q = [...Q, ...s.questions]; left = s.left ?? left; } catch { /* 처음 답만으로 */ } }
  const [p, g, out] = choose(Q, L); return {list: [...p, ...g].map((z, i) => show(z, i, L)), drop: out.length, left, sign: sign(L)};
}
const KEY = 'gnomon-ask-ai'; let MEM = null; const all = () => { if (!MEM) { try { MEM = JSON.parse(localStorage.getItem(KEY)) || {}; } catch { MEM = {}; } } return MEM; };
export const aiOf = k => all()[k] || null; export function aiPut(k, v) { const o = all(); if (v) o[k] = v; else delete o[k]; const ks = Object.keys(o); if (ks.length > 30) delete o[ks[0]]; try { localStorage.setItem(KEY, JSON.stringify(o)); } catch { /* 이 화면에서만 남는다 */ } }
/* 상장사에 미리 만들어 둔 것(public/askai/<코드>.js, 만드는 것은 toapp.py). 없으면 빈 목록이고 규칙 질문이 그대로 나온다.
   읽을 때 다시 거른다: 자리표가 남았거나, 물음이 아니거나, 쓸 수 있는 값(s)에 없는 숫자가 들었거나, 만든 뒤에 우리 재무 숫자가 바뀐 질문은 버린다 */
const TOK = /(?:\d[\d,]*조 ?)?\d[\d,]*(?:\.\d+)?(?:억|조|만)? ?(?:원|%p|%|달러)/g, KEYS = {'매출': 'rev', '영업이익': 'op', '순이익': 'ni', '재고자산': 'inv', '매출채권': 'ar'};
/* "−1조 2,345억 원"을 억으로. 질문은 원문에서 한 번만 반올림해서, 우리 재무 칸과 끝자리 1이 다를 수 있다 */
const eok = v => { const m = /^(−?)(?:([\d,]+)조)? ?(?:([\d,.]+)(억|만))? ?원$/.exec(String(v).trim()); if (!m) return NaN; const n = x => +String(x || 0).replace(/,/g, ''); return (m[1] ? -1 : 1) * (n(m[2]) * 1e4 + n(m[3]) * (m[4] === '만' ? 1e-4 : 1)); };
export function sound(x, now) {
  if (!x || typeof x.q !== 'string' || !/[?？]$/.test(x.q.trim()) || /[{}]|undefined|NaN/.test(x.q) || !Array.isArray(x.ev) || !WHO[x.k]) return false;
  if (Array.isArray(x.s)) { const s = x.s.join(' ').replace(/\s/g, ''); if ((x.q.match(TOK) || []).some(n => !s.includes(n.replace(/\s/g, '')))) return false; }
  return !now || x.ev.every(([l, v]) => { const k = KEYS[String(l).trim()]; return !k || now[k] == null || W(now[k]) === v || Math.abs(eok(v) - now[k]) <= Math.max(1, Math.abs(now[k]) * .002); });
}
/* 답할 사람: 돈 이야기는 재무, 공장과 제품과 고객은 사업 책임자. 나머지는 갈래대로 */
const MAN = x => (/환율|파생|순이익|순손실|현금|차입|빚|부채|전환사채|유상증자|매출채권|평가손실|원가율|이익률|재고자산/.test(x.q) ? '재무 책임자' : /가동|공장|임상|고객|입점|제품|증설|출시|요금제|수주|주문|양산|개발|납품|생산/.test(x.q) ? '사업 책임자' : WHO[x.k]);
/* 회사 전체의 금액이 지금 표와 다른 질문도 버린다. 1년 안에 갚을 빚은 개요가 쓰는 값(P.owe)과 견준다 */
const tableOf = (t, D, P) => { const o = P?.owe?.[t]; return D && {now: {...D['2026Q3'], due: o?.[1], ready: o?.[0]}, ago: D['2026Q3']?.ago || D['2025Q3'], ye: {...D['2025Q4'], due: o?.[2] || null}}; };
/* 계약이 매출의 몇 %인지는 공시에 적힌 값이라 맺을 때의 매출이 기준이다. 지금 최근 1년 매출로 셈한 것이 다섯에 하나 넘게 다르면 그것도 말한다. 시험: tools/test_askai.mjs */
export function atSign(q, r4) {
  return q.replace(/최근 1년 매출의 ([\d.]+)%에 맞먹고 /, (z, p, i) => { const m = /(?:([\d,]+)조 ?)?(?:([\d,.]+)억)? ?원에 [^.]*맺었다고 알렸습니다\. $/.exec(q.slice(0, i)), n = x => +String(x || 0).replace(/,/g, ''), a = m ? n(m[1]) * 1e4 + n(m[2]) : 0, c = a > 0 && r4 > 0 ? a / r4 * 100 : 0, f = v => (v >= 10 ? Math.round(v) : +v.toFixed(1)); return c && Math.abs(c / p - 1) >= .2 ? `맺을 때 매출의 ${p}%이고, 지금 최근 1년 매출로 셈하면 ${f(c)}%입니다. ` : `맺을 때 매출의 ${p}%이고 `; });
}
/* AI 질문 가운데 보고서와 맞춰 보고 고친 것 [종목, 그 질문에만 있는 글, 바꿀 글(없으면 뺀다), 넣을 글]. 자료(public/askai)를 다시 만들어도 남게 여기 둔다 (2026-12-27) */
export const AMFIX = [
  ['138040', '투자에서 6,955억 원과 4,509억 원 손실이 났습니다'],   // 보험 쪽 한 줄씩이라 그룹 전체로는 손실이 아니다(금융상품투자손익 143억 이익)
  ['014280', '회사는 수출과 국내 임대 물량이 늘고 단가가 올랐다고 적었습니다.', '회사는 수출과 국내 임대 물량이 줄었지만 단가가 올랐다고 적었습니다.'],   // 보고서: "수출, 내수 임대 물량 감소 및 단가 상승"
  ['014280', '수출과 국내 임대 가운데 판넬부문을 이익으로 돌려놓은 쪽은 어디입니까?', ''],   // 사실이 없고 같은 부문을 앞에서 물음
  ['138040', '영업 밖 이익은 무엇입니까?', '늘어난 영업 밖 이익은 이번 한 번뿐입니까, 다음 분기에도 이어집니까?'],
  ['004020', '값을 깎아 적어야 할 재고가 있습니까?', '9월 말까지 제품 값을 깎아 적어 둔 돈은 454억 원입니다. 철강 값이 내리면 더 깎아야 합니까?'],   // 재고자산 평가충당금 (45,427,716)천원
];
const amfix = (t, L) => L.map(x => { const f = AMFIX.find(z => z[0] === t && x.q.includes(z[1])); return !f ? x : f[2] ? {...x, q: x.q.replace(f[1], f[2])} : null; }).map((x, i) => [x, i]).filter(([x]) => x);
export const ready = (t, now, D, P) => { const r4 = P && D ? ltm(P, t, D, '2026Q3', 'rev') : null; const T = tableOf(t, D, P); const F = globalThis.PROASKAI?.[t]; if (!F || (F.lq && F.lq !== '2026Q3')) return []; const seen = new Set(); return amfix(t, F.q || []).filter(([x]) => sound(x, now) && !(T && off(x.q, T).length) && !seen.has(x.q) && seen.add(x.q)).map(([x, i]) => ({id: `am:${i}`, sec: x.k === GAP ? 'gap' : 'floor', g: x.k, who: MAN(x), q: atSign(x.q, r4), why: x.why, ev: x.ev, pg: x.pg, chk: !!(x.chk || F.by), ...(x.txt ? {txt: x.txt, docs: [['분기보고서 (2026.09)', x.txt.n]], src: []} : {})})); };
/* 질문이 무엇을 묻나: 이익, 순이익, 재고, 외상, 현금, 투자, 빚, 가동률, 부문 하나. AI 질문이 물은 것은 규칙이 다시 묻지 않게 견준다 */
const ONE = l => {
  l = String(l).replace(/\([^)]*\)|,.*$/g, '').trim();
  if (/현금흐름|영업으로 들어온 현금/.test(l)) return 'cash'; if (/현금/.test(l)) return 'pile'; if (/매출채권|외상/.test(l)) return 'ar'; if (/재고|재공품|반제품|미착품|저장품|원재료$|부재료|^(제품|상품)$/.test(l)) return 'inv';
  if (/갚을|차입|부채|빚|이자/.test(l)) return 'debt'; if (/유형자산|시설|증설|신설/.test(l)) return 'capex'; if (/가동률/.test(l)) return 'rate';
  if (/순이익|환율|파생|지분법|평가|법인세|세금|영업 ?밖|영업외|세후|처분이익|금융손익|기타손익|기타비용|투자손익|외환/.test(l)) return 'ni';
  if (/^(매출|영업이익|영업손실|영업이익률|영업손실률|매출원가율|판매비와 관리비|판매비와 관리비 ÷ 매출|매출 100원에)/.test(l) && !/매출 .*(고객|부문)/.test(l) || /사용액|광고선전비|급여|수수료|연구개발비/.test(l)) return 'profit';
  const m = /^(.{2,}?)(?: 부문| 사업)?,? ?(매출 비중|매출|영업이익|영업손실|비중|평균 판매가격)/.exec(l); return m ? `s:${m[1].replace(/\s|부문|사업/g, '').slice(0, 6)}` : null;
};
const TPS = {loss: 'profit', rev: 'profit', buy: 'profit', sga: 'profit', profit: 'profit', ni: 'ni', inv: 'inv', ar: 'ar', cash: 'cash', pile: 'pile', fund: 'cash', capex: 'capex', invest: 'capex', debt: 'debt', rate: 'rate'};
const names = s => (s.match(/[가-힣A-Za-z0-9]{3,}/g) || []).map(w => w.replace(/(으로|에서|에게|에는|에|의|과|와|을|를|은|는|이|가)$/, '')).filter(w => w.length > 2 && !/^\d+$|^\d+(년|월|일|억|조)|공급계약|공장|사업|부문|시설투자|투자|설비|제조|생산|건설|매출|영업|이익|손실|지난해|이번|분기|재고|가동률|현금|얼마|있습니|입니|했습니|늘었|줄었|높아|낮아|고객|올해|계약|언제|무엇|까닭/.test(w));
const SAY = [[/재고(?!를 줄인)/, 'inv'], [/매출채권/, 'ar'], [/현금흐름/, 'cash'], [/가동률/, 'rate'], [/순이익|순손실/, 'ni'], [/환율/, 'ni'], [/갚을 빚|부채비율/, 'debt'], [/영업이익률|매출원가율|판매비와 관리비/, 'profit']];
const first = q => q.replace(/[^.?]*\?/g, '');   // 사실을 말한 문장만. 묻는 말에 든 낱말은 주제가 아니다
export function about(x, rule) { const T = new Set((x.ev || []).map(e => ONE(e[0])).filter(Boolean)); if (rule) { (x.tp || []).forEach(z => TPS[z] && T.add(TPS[z])); } else SAY.forEach(([r, k]) => r.test(first(x.q)) && T.add(k)); return T; }
/* AI 질문이 있는 회사: 규칙 질문은 '보고서에서 어긋난 곳'을 앞에 두고, AI 가 이미 물은 일·부문·계약이면 뺀다. 발표장 질문은 계약, 투자, 빚처럼 AI 가 놓친 것만 둘까지 */
const PLUS = /^((cut|end|new|inv|debt|liqr|owe|imp|run|lossrun|kics|mna|b:buy)$|v:(inv(?!q)|lta|cust|bank)|j:)/, num = q => new Set(q.match(/\d[\d,.]*(?=조|억|%|일)/g) || []);
export function apart(rules, ai) {
  if (!ai.length) return rules; const A = ai.map(x => ({t: about(x), n: num(x.q + ' ' + x.ev.map(e => e.slice(1).join(' ')).join(' ')), w: new Set(names(x.q + ' ' + x.ev.map(e => e[0]).join(' ')))})), all = new Set(A.flatMap(x => [...x.t]));
  const hit = r => { if (r.nm) return ai.some(x => r.nm.some(n => x.q.includes(n))); if (r.id === 'kics') return ai.some(x => /지급여력/.test(x.q)); if (r.id === 'owe') return ai.some(x => /갚|만기/.test(x.q)); const T = [...about(r, true)], n = [...num(r.q)], w = names((r.ev || []).map(e => e[0]).join(' ')); if (T.some(k => all.has(k))) return true; return A.some(a => n.filter(z => a.n.has(z)).length >= Math.min(2, n.length || 9) || w.some(z => a.w.has(z))); };
  const L = rules.filter(r => !hit(r)); const PQ = L.filter(x => x.sec !== 'gap' && PLUS.test(x.id)), two = new Set(PQ.filter(x => !/^(owe|kics|mna|b:buy)/.test(x.id)).slice(0, 2)); /* 1년 안에 갚을 빚은 개요가 경고하는 것이라 언제나 남긴다 */ return [...PQ.filter(x => x.id === 'owe' || x.id === 'kics' || /^(mna|b:buy)/.test(x.id) || two.has(x)), ...L.filter(x => x.sec === 'gap').slice(0, 5)];
}
export {whyNot, mend};
