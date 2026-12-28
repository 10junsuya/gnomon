// 회사 상황 장부(public/jb/<코드>.js, tools/projb/make.py)를 읽는 함수. 개요, 예상 질문, 대본, 오늘이 같이 쓴다.
// 장부에 있는 줄만 고른다. 새 숫자나 까닭을 만들지 않는다. near(같은 때 난 일)는 까닭이 아니라서 여기서 내보내지 않는다.
const won = v => { if (Math.abs(v) < .05) return '0원'; const a = Math.abs(v), s = v < 0 && a >= .05 ? '−' : ''; return s + (a >= 1e4 ? `${(a / 1e4).toFixed(2)}조` : a >= 10 || a < .05 ? `${Math.round(a).toLocaleString('ko-KR')}억` : `${a.toFixed(1)}억`) + ' 원'; };
const bat = s => { const c = s.replace(/\([^)]*\)$|[^가-힣A-Za-z0-9]+$/g, '').trim().at(-1)?.charCodeAt(0); return c >= 0xac00 && c <= 0xd7a3 ? (c - 0xac00) % 28 : /[lmnr136780]$/i.test(s) ? 1 : 0; }, iga = s => s + (bat(s) ? '이' : '가'), eun = s => s + (bat(s) ? '은' : '는'), eul = s => s + (bat(s) ? '을' : '를');
const NM = {rev: '매출', op: '영업이익', ni: '순이익', inv: '재고', ar: '매출채권'};
/* 한 회사의 장부. 다른 분기의 장부면 없는 것으로 친다 */
export const jbOf = (t, LQ = '2026Q3') => { const J = globalThis.PROJB?.[t]; return J && J.q === LQ && J.head ? J : null; };
export const lineOf = (J, id) => ['where', 'tie', 'why', 'move', 'unk'].flatMap(b => J[b]).find(x => x.id === id) || null;
/* 원문 줄마다 문서 이름과 접수번호 */
/* 손익계산서와 재무상태표 줄의 칸 이름. 분기보고서 2,292곳의 표 머리가 모두 이 차례다 */
const headOf = s => { if (s.c?.some(Boolean) || s.doc !== 'R') return s.c; const n = (s.q || '').split('|').length - 1; return n === 4 && /손익계산서/.test(s.sec || '') ? ['이번 석 달', '올해 쌓인 값', '1년 전 석 달', '지난해 쌓인 값'] : n === 2 && /재무상태표/.test(s.sec || '') ? ['이번 분기 말', '지난 결산 말'] : s.c; };
export const srcs = (J, x) => (x?.src || []).map(s => ({...s, c: headOf(s), t: s.doc === 'F' ? '노몬 재무 자료' : J.doc[s.doc]?.t, no: s.doc === 'F' ? null : J.doc[s.doc]?.no}));
/* 확인된 까닭. 켠 종류만 있고, 회사가 한 말은 금액이 회사 숫자와 맞은 것만 있다. 없으면 null */
const own = q => q.replace(/^(?:매출액|영업이익) ?: ?[\d,]+(?:백만|천|억)?원(?=제)/, '');
const told = (J, x) => { const said = x.grade === '회사 말'; return {id: x.id, said, span: x.span || (said ? '이번 석 달' : ''), text: said ? own(x.src[0].q) : `${x.t}. ${x.pro.join(' ')}`, miss: x.miss, src: srcs(J, x)}; };
/* 까닭이라는 금액의 방향이 이번 석 달의 방향과 거꾸로면 까닭이 아니다: 손실이 줄었는데 손실을 키운 평가손실 39억을 까닭이라고 했다 (에치에프알) */
const against = (J, z) => { const h = J?.head?.[z.of]; return !!h && h[0] != null && h[1] != null && !!z.amt && (h[0] - h[1]) * z.amt < 0; };
/* 회사가 적은 말을 먼저 */
export const reasons = (J, of) => (J?.why || []).filter(z => z.kind === 'cause' && z.of === of && (z.fit == null || z.fit === 1) && !against(J, z)).map(x => told(J, x)).sort((a, b) => b.said - a.said);
export const because = (J, of) => reasons(J, of)[0] || null;
/* 지난해 사업보고서에서 회사가 적은 까닭. 지난해 이야기라고 꼭 같이 적는다 */
export const before = (J, of) => { const x = (J?.past || []).find(z => z.of === of); return x ? {year: x.q, text: x.src[0].q, src: srcs(J, x)} : null; };

/* 몇 %인지는 바로 위 핵심 지표에 있어서 되풀이하지 않는다 */
/* 반올림하면 같은 말이 되는 두 금액은 소수 한 자리까지 */
export const pair = (a, b) => { const x = won(a), y = won(b); return x === y && a !== b && Math.abs(a) < 1e4 ? [a, b].map(v => `${v < 0 ? '−' : ''}${Math.abs(v).toLocaleString('ko-KR', {minimumFractionDigits: 1, maximumFractionDigits: 1})}억 원`) : [x, y]; };
const turn = ([a, b]) => { const [A1, B1] = pair(a, b), f = `1년 전 ${B1}에서 ${A1}으로`; if (Math.abs(a) < .05 && Math.abs(b) >= .05) return b < 0 ? `1년 전 ${won(-b)} 손실에서 거의 0원이 됐어요` : `1년 전 ${B1}에서 거의 0원으로 줄었어요`; if (Math.abs(b) < .05 && Math.abs(a) >= .05) return `1년 전에는 거의 0원이었고 이번에는 ${A1}이에요`; if (A1 === B1) return `1년 전 ${B1}, 이번 ${A1}으로 거의 그대로예요`; if (b > 0 && a > 0) { const g = a / b; return Math.abs(g - 1) < .005 ? `1년 전 ${won(b)}, 이번 ${won(a)}으로 거의 그대로예요` : g >= 3 && g < 30 && b >= 10 ? `${f} ${g.toFixed(1)}배가 됐어요` : `${f} ${g > 1 ? '늘었어요' : '줄었어요'}`; } return b <= 0 && a > 0 ? `${f} 바뀌어 흑자가 됐어요` : b > 0 && a <= 0 ? `${f} 바뀌어 적자가 됐어요` : `${f} 손실이 ${a < b ? '커졌어요' : '줄었어요'}`; };
/* '매출이 는', '영업손실이 커진' */
const how = (k, [a, b]) => (a < 0 && b < 0 ? `${NM[k].replace('이익', '손실')}이 ${a < b ? '커진' : '줄어든'}` : `${NM[k]}이 ${a >= b ? '늘어난' : '줄어든'}`);
/* 화면 위 표(D)와 기준이 다른가: 표는 별도, 장부는 연결인 회사가 몇 곳 있다 */
export const apart = (J, r) => ['rev', 'op', 'ni'].some(k => J.head[k] && r?.[k] != null && Math.abs(J.head[k][0] - r[k]) > Math.max(5, Math.abs(r[k]) * .01));
/* 순이익 항목은 둘을 먼저 말하고, 영업이익의 변화와 말한 항목을 더해도 순이익 변화와 30% 넘게 어긋나면 다음 항목까지 말한다 (여섯까지). 하나 더해서 더 멀어지는 항목도 셈에 들어간다 */
const left = (w, T, op) => T - op - w.reduce((s, x) => s + (x.d || 0), 0);
export const enough = (w, T, op = 0) => { let n = Math.min(2, w.length); while (n < w.length && n < 6 && Math.abs(left(w.slice(0, n), T, op)) > Math.abs(T) * .3) n++; return w.slice(0, n); };
/* 개요의 '이번 분기에 달라진 것'. [{h: 묶음, a: [{id, s, big, dim}]}] */
export function news(J, page) {
  const out = [], put = (h, a) => a.length && out.push({h, a}), L = x => ({id: x.id, s: x.say.replace(/(^|[^\d,.])[−-]?0(?:\.0)?억 원/g, '$10원')}), at = (b, of) => J[b].filter(x => x.of === of);
  /* 부문 숫자의 방향이 회사 전체의 석 달과 다르면 까닭처럼 읽히므로 적지 않는다 */
  const turnAway = x => x.k === '부문' && J.head[x.of] && (h => x.d * h < 0 || /늘어난 곳/.test(x.say) !== /줄어든 곳/.test(x.say) && /늘어난 곳/.test(x.say) !== h > 0)(J.head[x.of][0] - J.head[x.of][1]);
  for (const of of ['rev', 'op', 'ni']) {
    if (!J.head[of]) continue; const w0 = at('where', of), w = w0.filter(x => !turnAway(x)), a = [{id: `h:${of}`, s: of === 'rev' && !(J.head.rev[1] > 0) && J.head.rev[0] > 0 ? `1년 전 ${won(J.head.rev[1])}에서 ${won(J.head.rev[0])}으로 늘었어요` : turn(J.head[of]), big: 1}];
    a.push(...J.move.filter(m => m.k === of && m.t.startsWith('고쳐')).map(m => ({id: m.id, s: J.own ? `이번 보고서에는 자회사를 뺀 회사 숫자만 있어요. 1년 전 숫자도 그 보고서의 ${won(m.cur)}이고, 그때 연결로 낸 ${won(m.prev)}과 달라요.` : J.bas ? `1년 전 숫자는 이번 보고서에 적힌 연결 숫자 ${won(m.cur)}이에요. 그때 자회사를 빼고 낸 숫자는 ${won(m.prev)}이었어요.` : `1년 전 숫자는 회사가 이번 보고서에서 ${won(m.prev)}을 ${won(m.cur)}으로 고쳐 적은 값이에요.`})));
    if (of === 'ni') { const T = J.head.ni[0] - J.head.ni[1], op = J.head.op ? J.head.op[0] - J.head.op[1] : 0, N = enough(w.filter(x => x.k !== '영업이익'), T, op), r = left(N, T, op); a.push(...N.map(L), ...(N.length && Math.abs(r) > Math.max(10, Math.abs(T) * .5) ? [{id: 'r:ni', dim: 1, s: `영업이익과 위 항목을 더해도 순이익이 움직인 금액과 ${won(Math.abs(r))} 어긋나요. 나머지 줄은 보고서의 표에서 확실하게 읽지 못했어요.`}] : []), ...(w.length < 3 ? J.unk.filter(x => x.of === 'ni' && x.t === 'half').slice(0, 1).map(x => ({...L(x), dim: 1})) : [])); }
    else a.push(...[...w.filter(x => x.k === '부문'), ...w.filter(x => x.k !== '부문')].slice(0, of === 'op' ? 2 : 1).map(L), ...(w.length < w0.length ? [{id: `p:${of}`, dim: 1, s: w0.find(turnAway).per === '누적' ? '석 달 부문 숫자는 보고서에 없어요. 1~9월 부문 숫자는 석 달과 방향이 달라 여기에 적지 않았어요.' : '보고서의 부문 숫자는 회사 전체와 방향이 달라 여기에 적지 않았어요. 부문끼리 뺀 금액이나 본사 비용이 따로 있어요.'}] : []));
    put(NM[of], a);
  }
  const st = ['inv', 'ar'].flatMap(of => [...J.why.filter(x => x.kind === 'cause' && x.of === of).slice(0, 1).map(x => ({id: x.id, s: `${x.t}이 있어요. ${x.pro[0]}`})), ...at('where', of).slice(0, 1).map(L), ...at('tie', of).filter(x => x.k === 'clash').slice(0, 1).map(L)].slice(0, 2)); put('재고와 외상', st);
  put('어긋난 곳', J.tie.filter(x => x.k === 'clash' && !['inv', 'ar'].includes(x.of)).slice(0, 3).map(L));
  const Y = ['rev', 'op'].filter(k => J.head[k]).flatMap(k => { const a = reasons(J, k); return a.length ? a.map(y => [k, y]) : [[k, null]]; }), no = Y.filter(([, y]) => !y).map(([k]) => k), up = k => how(k, J.head[k]);
  const bare = Y.length && no.length === Y.length && !page;   // 까닭 문장을 못 찾은 회사(열에 여덟 넘게)는 줄을 따로 두지 않고 영업이익 줄 끝에
  if (Y.length && !bare) put('까닭', [...Y.filter(([, y]) => y).map(([k, y]) => ({id: y.id, s: y.said ? `${eul(`${up(k)} 까닭`)} 회사가 이렇게 적었어요${y.span && y.span !== '이번 석 달' ? ` (${y.span} 이야기)` : ''}. “${y.text}”` : `${up(k)} 데 닿은 것이에요. ${y.text}`})), ...(no.length ? [{id: `n:${no.join('.')}`, dim: 1, s: page ? `${no.map(k => NM[k]).join('과 ')}이 움직인 까닭은 금액까지 맞는 문장을 보고서에서 찾지 못했어요. 회사가 말한 배경은 아래 ‘투자자가 묻는 것’에 있어요.` : `${up(no[0])} 까닭은 보고서에서 찾지 못했어요.`}] : [])]);
  if (bare) { const x = ['영업이익', '매출'].map(h => out.find(g => g.h === h)?.a[0]).find(Boolean); if (x) x.s += '. 회사가 적은 까닭은 찾지 못했어요.'; }
  return out;
}

/* ── 예상 질문 ── */
const CFO = '재무 책임자', CEO = '대표', BIZ = '사업 책임자', OF = {cross: 'op', opm: 'op', base: 'op', best: 'op', 'v:sub': 'op', 'v:move': 'op', invd: 'inv', ard: 'ar'};
const WHATIF = [[/손상/, '어느 자산이고, 더 깎을 것이 남아 있습니까?'], [/소송/, '어느 소송이고, 끝나면 돈은 언제 나갑니까?'], [/평가손실/, '어느 투자이고, 지금 값으로는 얼마입니까?'], [/처분손실/, '무엇을 넘겼고, 더 넘길 것이 있습니까?'], [/처분이익|매각이익/, '무엇을 팔았고, 더 팔 것이 남아 있습니까?'], [/환입/, '한 번뿐인 이익입니까?']];
/* A(증거 파일)와 규칙 질문이 이미 물은 것은 다시 묻지 않는다. 장부에 답이 있으면 told 로 붙인다 */
export function jbAsks(J, list) {
  if (!J) return []; const D = [], ix = d => { const x = J.doc[d]; let i = D.findIndex(z => z[1] === x.no); if (i < 0) i = D.push([x.t, x.no, x.d]) - 1; return i; }, S = x => (x.src || []).filter(s => s.doc !== 'F' && J.doc[s.doc]).slice(0, 5).map(s => [ix(s.doc), s.l || 0, s.q]);
  const has = r => list.some(x => r.test(x.id)), out = [], add = (id, g, who, w, q, ev, x, n = []) => { const src = S(x); if (src.length) out.push({id: `j:${id}`, k: `j:${id}`, sec: 'gap', g, who, w, q, ev, n, src, docs: D}); };
  const re = !J.own && !J.bas && J.move.find(m => m.t.startsWith('고쳐') && Math.abs(m.cur / m.prev - 1) > .03 && Math.abs(m.cur - m.prev) >= 10); if (re) add('redo', '이익', CFO, 2.4, `1년 전 ${eul(NM[re.k])} ${won(re.prev)}에서 ${won(re.cur)}으로 고쳐 적었습니다. 무엇이 빠지거나 바뀌었고, 올해 앞 분기도 같은 자로 고쳤습니까?`, [[`1년 전 ${NM[re.k]}, 고친 값`, won(re.cur), won(re.prev)]], re);
  const lq = J.tie.find(x => x.of === 'liq'); if (lq) add('liq', '현금과 투자', CFO, 2.2, `${lq.say.split('. ')[0].replace(/이에요\.?$/, '입니다').replace(/예요\.?$/, '입니다')}. 새로 빌려 갚습니까, 번 돈으로 갚습니까?`, [], lq, ['만기가 가장 큰 달은 언제입니까?']);
  const seg = J.where.find(x => x.of === 'op' && x.k === '부문' && x.it?.length > 1); if (seg && !has(/^v:(seg|segb|fs|bank)/)) {
    const Z = seg.it.filter(([n]) => !/기타|조정|제거|합 ?계|공통|국가|나라/.test(n)), tot = seg.it.reduce((s, r) => s + Math.abs(r[1] - r[2]), 0), z = Z.sort((a, b) => a[1] - a[2] - (b[1] - b[2]))[0], u = Z.at(-1), per = seg.per === '누적' ? '1~9월에' : '3분기에';
    if (z && z[1] - z[2] < -.2 * tot && z[2] - z[1] > Math.max(10, .1 * Math.abs(z[2]))) add('seg', '이익', BIZ, 2.1, `${/부문$|사업$/.test(z[0]) ? z[0] : `${z[0]} 부문`} 영업이익이 ${per} ${won(z[2])}에서 ${won(z[1])}으로 줄었습니다. ${u && u !== z && u[1] - u[2] > Math.max(10, .1 * Math.abs(u[2])) ? `같은 때 ${eun(u[0])} ${won(u[2])}에서 ${won(u[1])}으로 늘었습니다. ` : ''}${z[1] < 0 ? '언제 흑자로 돌아섭니까?' : seg.per === '누적' && J.head.op?.[0] > J.head.op?.[1] ? '회사 전체로는 3분기에 늘었습니다. 이 부문도 3분기 석 달만 보면 돌아섰습니까?' : '무엇이 줄었고, 언제 멈춥니까?'}`, [[`${z[0]} 영업이익`, won(z[1]), won(z[2])]], seg); }
  const m = J.tie.find(x => x.of === 'op' && x.k === 'clash' && /재료에 든 돈이 매출보다 빨리/.test(x.say)); if (m && !has(/^buy$/)) add('mat', '재료', BIZ, 1.9, `${m.say.split('. ')[0].replace(/어요\.?$/, '습니다')}. 재료값이 오른 것입니까, 많이 쓴 것입니까? 판매가격에는 얼마나 옮겼습니까?`, [], m);
  const one = J.why.filter(x => x.kind === 'acct' && x.t !== '환율' && !/−|이번에는 거의 없/.test(x.pro[0]) && x.cur > x.prev).map(x => [x, WHATIF.find(([r]) => r.test(x.t))]).find(([x, y]) => y && Math.abs(x.amt) >= 20 && !list.some(z => z.q.includes(x.t.slice(0, 8)))); if (one) { const [x, y] = one; add('one', '순이익', CFO, 1.8, `${eun(x.t)} ${x.pro[0].split('. ')[0].replace(/^0억 원에서 (.+?)으?로 바뀌었어요/, '1년 전에는 거의 없었는데 이번에는 $1입니다').replace('바뀌었어요', '바뀌었습니다')}. ${y[1]}`, [], x); }
  const got = because(J, 'inv'); if (got && !has(/^v:invq/)) { const x = lineOf(J, got.id); add('acq', '재고와 외상', CFO, 2, `재고 가운데 ${eun(x.t.replace(/재고자산$/, '것').replace(/에서 넘겨받은 것/, '에서 산 날 넘겨받은 것'))} ${won(x.amt)}입니다. 이것을 빼고도 재고가 늘어난 곳은 어디입니까?`, [['넘겨받은 재고', won(x.amt), '']], x); }
  return out.sort((a, b) => b.w - a.w).slice(0, 4);
}
/* 이미 보고서에 적은 답. 인수로 넘겨받은 재고가 있으면 '안 팔려 쌓였나'라는 물음은 뺀다 */
export function answered(J, list) { if (!J) return list; const inv = because(J, 'inv'), ar = because(J, 'ar'); return list.filter(x => !(x.k === 'invd' && inv) && !(x.k === 'ard' && ar)).map(x => { const y = OF[x.k] && because(J, OF[x.k]); return y ? {...x, told: y} : x; }); }

/* ── 대본 ── 문단마다 보고서에 적은 까닭과 순이익의 속. 까닭 문장을 저절로 넣지 않고 옆에 보여 준다 */
export function scriptAid(J, L) { if (!J) return L; return L.map(x => { if (x.id === 'rev' || x.id === 'op') { const y = because(J, x.id), b = y ? null : before(J, x.id); return y || b ? {...x, told: y, before: b} : x; } if (x.id === 'ni') { const w = J.where.filter(z => z.of === 'ni' && z.k !== '영업이익' && z.cur != null).slice(0, 4); return w.length ? {...x, n: [...x.n, ...w.map(z => [`${/가운데 (기타|잡)/.test(z.k) ? z.k : z.k.replace(/^.* 가운데 /, '')}, 순이익에 준 영향`, won(z.cur), '', won(z.prev), null])]} : x; } return x; }); }
export {won as jbWon};
