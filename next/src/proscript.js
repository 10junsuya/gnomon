// 실적 발표 대본. 소리 내어 읽을 수 있는 문장만 넣는다. 숫자가 든 문장은 공시된 숫자로 채우고, 까닭과 전망은 회사만 아는 것이라 "[… 적어 주세요]"로 비워 둔다.
// 읽을 수 없는 이름(잘린 이름, 여러 공장을 붙인 이름), 어느 것인지 모를 숫자(같은 이름이 둘), 견준 기준이 없는 숫자는 문장에 넣지 않는다. 시험: tools/test_say.mjs
import {rateOf, won, pc} from './ProFact';
import {called, who, con, bat as bat0, back, evOf, plant, shifted, SOFT, statesOf, spoken, fitOf} from './proask';
import {vsNear} from './ProVs';
import {prevOf} from './prowas';
import {scriptAid, because} from './projb';
import {sayAi, whyOf, bigOf} from './proai9';
/* 영어로 끝나는 이름은 읽는 소리로 받침을 가린다: Rock과, Sequencing은 */
const bat = s => { const m = /([A-Za-z]{3,})[)\s]*$/.exec(s || ''); return m && /[a-z]/.test(m[1]) ? (/(ng|[mn]|[aeiou][mn]e|[aeiou]ck|[aeiou][kp])$/.test(m[1]) ? 1 : /l$/.test(m[1]) ? 8 : 0) : bat0(s); };
const W = v => `${v < 0 ? '−' : ''}${won(Math.abs(v))} 원`, P1 = v => `${v < 0 ? '−' : ''}${Math.abs(v).toFixed(1)}%`, ro = s => { const b = bat(s); return s + (b && b !== 8 ? '으로' : '로'); }, eun = s => s + (bat(s) ? '은' : '는'), iga = s => s + (bat(s) ? '이' : '가'), wa = s => s + (bat(s) ? '과' : '와');
/* 소리 내어 읽는 돈: 8.9억 원이 아니라 8억 9천만 원 */
export function say(v) {
  const a = Math.abs(v); if (a >= 9.95) return `${won(a >= 10 ? a : 10).replace(/억$/, '억')} 원`; const m = a >= .95 ? Math.round(a * 10) * 1000 : a >= .095 ? Math.round(a * 100) * 100 : Math.round(a * 1e4), e = Math.floor(m / 1e4), r = m % 1e4;
  return `${[e && `${e}억`, r && (r % 1000 === 0 ? `${r / 1000}천만` : `${r.toLocaleString('ko-KR')}만`)].filter(Boolean).join(' ') || '0'} 원`;
}
const pt = v => `${Math.abs(v).toFixed(1)}%포인트`, pct = v => `${Math.abs(v).toFixed(1)}%`;
/* 1조 원이 넘으면 귀로 듣기 쉽게 끊어 '약' 을 붙인다. 정확한 값은 옆 표(n)에 있다. 1조 원 밑은 그대로 */
export const loud = v => { const a = Math.abs(v); if (a < 9999.5) return say(v); const u = a >= 1e5 ? 1000 : 100, m = Math.round(a / u) * u, j = Math.floor(m / 1e4), r = m % 1e4; return `약 ${j}조${r ? ` ${r % 1000 === 0 ? `${r / 1000}천억` : `${r.toLocaleString('ko-KR')}억`}` : ''} 원`; };
const HUGE = 10;   // 견줄 숫자가 너무 작아 '89.0배' 가 되면 배수 대신 1년 전 숫자를 말한다
/* a 를 b 와 견준 말: '1년 전보다 7.0% 늘' + '었습니다' 나 '었고'. 거의 같으면 null */
const chg = (a, b, w) => { const g = (a / b - 1) * 100; return Math.abs(g) < .5 ? null : g >= 100 ? `${w}의 ${(a / b).toFixed(1)}배로 늘` : `${w}보다 ${pct(g)} ${g > 0 ? '늘' : '줄'}`; };
/* 이익 한 문장. 흑자와 적자가 바뀐 것까지. tail 은 뒤에 이어 붙일 말(이익률) */
function profit(n, a, b, tail = '') {
  const L = n.replace('이익', '손실'), v = loud(a), T = z => (tail ? `${z}고, ${tail}.` : `${z}습니다.`); if (b == null) return tail ? `${a < 0 ? L : n}은 ${v}이고, ${tail}.` : `${a < 0 ? L : n}은 ${v}입니다.`;
  if (a >= 0 && b > 0) { if (a / b > HUGE) return `${n}은 1년 전 ${loud(b)}에서 ${ro(v)} ${T('크게 늘었')}`; const c = chg(a, b, '1년 전'); return `${n}은 ${ro(v)} ${c ? T(c + '었') : tail ? `1년 전과 거의 같고, ${tail}.` : '1년 전과 거의 같습니다.'}`; }
  if (a < 0 && b < 0) return Math.abs(a / b - 1) < .005 || loud(a) === loud(b) ? `${L}은 ${ro(v)} 1년 전과 거의 같습니다.` : `${L}은 1년 전 ${loud(b)}에서 ${ro(v)} ${-a < -b ? '줄었습니다' : '늘었습니다'}.`;
  return a >= 0 ? `1년 전에는 ${loud(b)} ${L}이었는데, 이번에는 ${n} ${v}을 내 흑자로 돌아섰습니다.` : `1년 전에는 ${loud(b)} ${n}이었는데, 이번에는 ${L} ${v}을 냈습니다.`;
}
/* 부문 이름을 말하기 좋게. 회사 이름이면 '부문'을 붙이지 않는다 */
function segName(s, names, sub) { const z = s.replace(/\(([^)]*)\)/g, sub ? ' $1' : '').replace(/\s+/g, ' ').replace(/^㈜|㈜$|주식회사/g, '').trim(); if (!z || z.length > 24 || /^(대한민국|한국|미국|중국|일본|베트남|인도|유럽|북미|미주|아시아|독일|기타국가)/.test(z) || /…|[|/*※◇]|외 ?\d|^\d|^(국내|해외|계|합 ?계|소계|기타|조정|공통)|제거/.test(z)) return null; return /(부문|사업|사업부|본부|그룹)$/.test(z) ? z : names.has(z.replace(/\s/g, '')) || /홀딩스|전자$|화학$|비전$/.test(z) ? z : `${z} 부문`; }
let NAMES = null;
const REPQ = '2026Q3';   // 보고서에서 읽은 자료(ask, whyai, jb, below)의 분기
/* 빈칸 하나: 무엇을, 왜 적는지와 보기 한 줄. 보기의 ○ 는 회사가 채울 자리라 숫자를 지어내지 않는다 */
const ask1 = (what, why, ex) => `${what} 적어 주세요. ${why} 보기: “${ex}.”`;

const NOWQ = '노몬은 공시된 데까지만 적었어요. 그 뒤에 바뀐 것이 있으면 위 문장도 고쳐 주세요.', STATEQ = [['after', ['절차가 끝난 뒤에 달라진 것을', NOWQ, '갚을 빚은 ○억 원으로 줄었고, 남은 것은 ○년 동안 나눠 갚습니다']], ['reorg', ['절차가 어디까지 왔고 다음에 무엇이 있는지를', NOWQ, '회생계획은 ○월까지 법원에 내고, 진행하던 일은 그대로 이어 갑니다']], ['list', ['거래소에 무엇을 언제까지 내는지를', NOWQ, '거래소에는 ○월까지 고친 것을 내고, 결과는 ○월에 나옵니다']], ['audit', ['다음 감사 전까지 무엇을 고치는지를', NOWQ, '감사인이 확인하지 못한 ○○ 자료를 ○월까지 내고 다시 의견을 받겠습니다']], ['dish', ['못 갚은 돈을 언제 어떻게 갚는지를', NOWQ, '못 갚은 ○억 원은 ○월까지 갚기로 이야기하고 있습니다']], ['miss', ['못 갚은 돈을 언제 어떻게 갚는지를', NOWQ, '못 갚은 ○억 원은 ○월까지 갚기로 이야기하고 있습니다']]];
/* 매출에서 원가와 판관비를 빼면 영업이익이 되나. 회사가 연구개발비를 다른 줄로 옮겨 적은 해에는 두 해의 비율을 견줄 수 없다 */
export const sameCost = (q, y) => { const g = o => (o.op == null ? 0 : (o.rev - o.cogs - o.sga - o.op) / o.rev * 100); return Math.abs(g(q) - g(y)) <= .6; };

export function script({P, t, D, f, LQ = '2026Q3', J = null, below = globalThis.BELOW?.co?.[t] || null}) {
  const A = evOf(t, LQ), PQ = back(LQ, 1), YQ = back(LQ, 4), nz = r => r && Object.fromEntries(Object.entries(r).map(([k, v]) => [k, typeof v === 'number' && Math.abs(v) < .005 ? null : v])), c = P.co[t], q = nz(D[LQ]), y = nz(D[YQ]) || {}, p = nz((LQ === '2026Q3' && prevOf?.(P, t, D, LQ, PQ)) || D[PQ]) || {}, near = vsNear(P, t, 1).n, bank = /은행|증권|보험|금융/.test(near), soft = SOFT.test(c[2]) || SOFT.test(near), nm = c[0], yy = LQ.slice(0, 4), qq = +LQ.slice(5), when = c[4] === '12' ? `${yy}년 ${qq}분기` : `${yy}년 ${qq * 3 - 2}월부터 ${qq * 3}월까지의`, term = c[4] === '12' ? `${qq}분기` : '이번 석 달';
  if (!q || (q.rev == null && q.op == null && q.ni == null)) return [];
  /* 문장마다 어느 분기의 자료인지 들고 다닌다. 표시가 없으면 이번 분기 숫자(LQ)에서 셈한 것, ''이면 날짜를 말하는 공시라 어느 분기에나 쓴다. 3분기보고서에서 읽은 세부와 까닭은 rep() 을 거치고, 분기가 다르면 맨 끝에서 빠진다 */
  const FROM = new Map(), rep = z => { if (z) FROM.set(z, REPQ); return z; }, dated = z => { FROM.set(z, ''); return z; }, mine = LQ !== REPQ, OLDQ = '앞 분기 보고서에 적힌 까닭은 이번 분기 것이 아니라서 넣지 않았어요.';
  NAMES ??= new Set(Object.values(P.co).map(v => v[0].replace(/\s/g, '')));
  const CEO = '대표', CFO = '재무 책임자', BIZ = '사업 책임자', IR = 'IR 담당자', out = [], add = o => out.push({ask: [], n: [], s: [], ...o}), row = (l, k, F) => q[k] != null && [l, F(q[k]), p[k] != null ? F(p[k]) : '', y[k] != null ? F(y[k]) : '', k], rows = (...a) => a.filter(Boolean);
const ST = statesOf(t), aud = ST.find(x => x.k === 'audit' && x.live);
  add({id: 'open', who: IR, h: '여는 말', s: [`안녕하십니까. ${nm} ${when} 실적 발표를 시작하겠습니다.`, ...(aud && !mine ? [] : ['오늘 말씀드리는 숫자에는 회계법인의 검토가 끝나지 않은 것이 있을 수 있습니다.']), '앞으로에 대한 말씀은 지금의 판단이며, 실제 결과는 다를 수 있습니다.']});
  /* 회생, 부도, 상장폐지 심사, 감사인 의견, 거래정지, 관리종목: 숫자보다 먼저 말한다. 문장은 prostate.js 의 것이고 날짜가 들어 있다 */
  if (ST.length) add({id: 'state', who: CEO, h: '회사의 지금 상황', s: ['숫자보다 먼저 회사의 지금 상황을 말씀드리겠습니다.', ...ST.slice(0, 6).map(x => dated(spoken(x)))], n: ST.slice(0, 6).filter(x => x.d).map(x => [x.t, `${x.d.slice(0, 4)}년 ${+x.d.slice(4, 6)}월 ${+x.d.slice(6)}일`, '', '', null]), ask: ST.map(x => `st:${x.k}`), blank: ask1(...STATEQ.find(([k]) => (ST[0].k === 'reorg' && /종결$/.test(ST[0].t) ? 'after' : ST[0].k) === k)?.[1] || ['다음 일정을', NOWQ, '○월에 다음 결정이 나옵니다'])});

  /* 회사가 보고서에 적은 까닭(public/whyai, 장부). 회사 전체 이야기이고, 방향이 이번 숫자와 같고, 소리 내어 읽을 만한 길이일 때만 문장으로 넣는다. 나머지는 옆 칸(told)에서 골라 넣는다 */
  const SAID = whyOf(t, LQ).filter(r => r.cmp === 'y' || r.cmp === '9'), neat = z => z.replace(/^\s*(?:[가-하]\.|\(?\d+\)|[-·○※]|다만,?|또한,?|그러나|기간별 재무정보|주된 증가사유는(?= .*있으며)|한편,?|아울러,?|이에 따라,?)\s*/, '').replace(/\s+/g, ' ').trim(), read = z => z.length >= 20 && z.length <= 170 && /(습니다|입니다)\.?$/.test(z) && !/[가-힣]\d+월|백만 ?원|천원|[%％].*[%％].*[%％]|\([^)]{18,}\)|상기|아래|다음과/.test(z) && !/습니다\. .+습니다\. .+습니다/.test(z), dot = z => (/\.$/.test(z) ? z : `${z}.`);
  /* 문장에 금액이나 %가 들어 있으면 이번 석 달 숫자와 섞여 들린다. 그때는 회사가 적은 까닭 도막만 그대로 옮긴다 */
  const CUT = [[/영향으로/, ' 영향으로 보고 있습니다'], [/에 힘입어/, '에 힘입은 것으로 보고 있습니다'], [/(?:으로|로) (?:인해|인하여|인한)/, ' 때문으로 보고 있습니다'], [/에 따라|에 따른/, '에 따른 것으로 보고 있습니다'], [/ 등으로/, ' 등에 따른 것으로 보고 있습니다']], bare = (r, z, d) => { if (/더불어 .*(시차|변화|영향)|(국내|내수) 매출.*(해외|수출) 매출/.test(z)) return null; for (const [re, end] of CUT) { const m = re.exec(z); if (!m) continue; const w = z.slice(0, m.index).split(/ 대비 |매출액?은 |영업이익은 |실적은 |순이익은 |[회당]사는 |[회당]사의 |원인은 |증가는 |감소는 |이는 .*수치로, |나아가 /).at(-1).trim(); if (w.length < 6 || w.length > 80 || /\d|[()“”"]|[은는]$|다\./.test(w)) continue; return `${r.cmp === '9' ? '1월부터 9월까지 ' : ''}${{rev: '매출', op: '영업이익', ni: '순이익'}[r.of]}이 ${d > 0 ? '늘어난' : '줄어든'} 것은 ${w}${end}.`; } return null; }, plain = z => !/\d[\d,.]*\s*(억|조|만|원|%|％|백만|천|배)/.test(z);
  const lead = (r, z) => (r.cmp === '9' && !/^(올해|당기|당분기|2026|제\d|1 ?~ ?9|누적|3분기)/.test(z) ? '1월부터 9월까지를 놓고 보면, ' : ''), said = (of, d) => { for (const r of SAID.filter(r => !r.who && r.of === of && d && r.d * d > 0)) { const z = neat(r.q); if (read(z) && plain(z)) return `${lead(r, z)}${dot(z)}`; const w = bare(r, z, d); if (w && !(r.of !== 'rev' && (q[of] < 0 || y[of] < 0))) return w; } const y1 = d && J ? because(J, of) : null; if (!y1?.said) return null; const z = neat(y1.text); return read(z) && plain(z) ? dot(z) : of === 'rev' || q[of] > 0 && y[of] > 0 ? bare({of, cmp: y1.span === '1~9월' ? '9' : 'y'}, z, d) : null; };
  const up = (k, a, b) => (a != null && b != null ? a - b : 0), E = (A?.e || []).filter(e => e[2] != null);

  /* 한눈에: 숫자 둘과, 있으면 가장 눈에 띄는 일 하나 */
  const A0 = [], all = Object.keys(D).filter(k => k <= LQ), top = k => { const a = all.map(z => D[z]?.[k]).filter(v => v != null); return !shifted(P, t) && a.length >= 12 && q[k] > 0 && q[k] >= Math.max(...a) ? a.length : 0; };
  const mainP = q.op != null ? ['영업이익', q.op] : q.ni != null ? ['순이익', q.ni] : null, nameP = mainP && (mainP[1] < 0 ? mainP[0].replace('이익', '손실') : mainP[0]);
  if (q.rev > 0 && mainP) A0.push(`${term} 매출은 ${loud(q.rev)}, ${eun(nameP)} ${loud(mainP[1])}입니다.`); else if (q.rev > 0) A0.push(`${term} 매출은 ${loud(q.rev)}입니다.`); else if (mainP) A0.push(`${term} ${eun(nameP)} ${loud(mainP[1])}입니다.`);
  const best = top('op') && top('op') === top('rev') ? ['매출과 영업이익 모두', top('op')] : top('op') ? ['영업이익은', top('op')] : top('rev') ? ['매출은', top('rev')] : null; if (best) A0.push(`${best[0]} 최근 ${best[1]}개 분기 가운데 가장 많습니다.`);
  add({id: 'sum', who: CEO, h: '이번 분기 한눈에', s: A0, n: rows(row('매출', 'rev', W), row('영업이익', 'op', W)), ask: ['best', 'peer', 'grow', 'fall']});

  if (q.rev > 0 && !bank) {
    const s = ['먼저 매출입니다.'], c = y.rev > 0 && q.rev / y.rev <= HUGE ? chg(q.rev, y.rev, '1년 전') : null, g = p.rev > 0 && q.rev / p.rev <= HUGE ? chg(q.rev, p.rev, '앞 분기') : null, d = up('rev', q.rev, y.rev), big = y.rev > 0 && Math.abs(q.rev / y.rev - 1) >= .03, why = big && said('rev', d);
    s.push(!(y.rev > 0) ? `${term} 매출은 ${loud(q.rev)}입니다.` : q.rev / y.rev > HUGE ? `${term} 매출은 1년 전 ${loud(y.rev)}에서 ${ro(loud(q.rev))} 크게 늘었습니다.` : c ? `${term} 매출은 ${ro(loud(q.rev))} ${c}었습니다.` : `${term} 매출은 ${ro(loud(q.rev))} 1년 전과 거의 같습니다.`);
    if (y.rev > 0 && g) s.push(`${(q.rev > p.rev) === (q.rev > y.rev) && c ? g.replace(/^앞 분기보다/, '앞 분기보다도').replace(/^앞 분기의/, '앞 분기와 견주어도') : g.replace(/^앞 분기보다/, '앞 분기보다는').replace(/^앞 분기의/, '앞 분기와 견주면')}었습니다.`); if (why) s.push(rep(why));
    add({id: 'rev', who: CFO, h: '매출', s, blank: !big || why ? null : ask1(q.rev > y.rev ? '매출이 늘어난 까닭을' : '매출이 줄어든 까닭을', mine ? OLDQ : '투자자가 맨 먼저 묻는 것이에요.', soft ? (d > 0 ? '새 고객 ○곳이 늘고, 있던 고객도 ○% 더 썼습니다' : '○○ 사업의 일감이 ○월에 끝난 영향이 컸습니다') : d > 0 ? '○○의 판매량이 ○% 늘었고, 판매가격은 거의 그대로였습니다' : '○○의 판매량이 ○% 줄었고, 판매가격도 ○% 내렸습니다'), n: rows(row('매출', 'rev', W)), ask: ['cross', 'cust', 'grow', 'fall']});
  }

  /* 영업이익: 이익률이 왜 바뀌었는지를 원가와 판관비의 몫으로 나눠 말한다. 셈으로 알 수 있는 데까지만 */
  if (q.op != null) {
    const ok = q.cogs > 0 && y.cogs > 0 && q.sga > 0 && y.sga > 0 && q.rev > 0 && y.rev > 0 && !bank && sameCost(q, y), dc = ok ? q.cogs / q.rev * 100 - y.cogs / y.rev * 100 : 0, ds = ok ? q.sga / q.rev * 100 - y.sga / y.rev * 100 : 0, dm = q.opm != null && y.opm != null ? q.opm - y.opm : 0, rate = !bank && q.op > 0 && y.op > 0 && Math.abs(dm) >= .25 ? `영업이익률은 ${P1(y.opm)}에서 ${ro(P1(q.opm))} ${dm > 0 ? '높아졌습니다' : '낮아졌습니다'}` : !bank && q.op > 0 && q.opm != null && !(y.op < 0) ? `영업이익률은 ${P1(q.opm)}입니다` : '';
    const s = [...(q.rev > 0 && !bank ? ['다음은 이익입니다.'] : []), profit('영업이익', q.op, y.op, rate)]; if (!bank && q.op > 0 && y.op < 0 && q.opm != null) s.push(`영업이익률은 ${P1(q.opm)}입니다.`);
    const m = Math.abs(dc) >= Math.abs(ds) ? ['매출에서 원가가 차지하는 몫', dc, 'c'] : ['매출에서 판매비와 관리비가 차지하는 몫', ds, 's'], d = up('op', q.op, y.op), part = ok && !(q.op > 0 && y.op > 0 && Math.abs(dm) < .25) && !(q.op < 0 && loud(q.op) === loud(y.op)) && (q.op > 0 && y.op > 0 || d * dm > 0) && Math.abs(m[1]) >= .5 && Math.abs(m[1]) < 60 && m[1] * dm < 0 && Math.abs(m[1]) >= Math.abs(dm) * .5; if (part) s.push(`${q.op < 0 && y.op < 0 ? `손실이 ${d > 0 ? '줄어든' : '늘어난'} 데는` : q.op < 0 !== y.op < 0 ? `${d > 0 ? '흑자' : '적자'}로 돌아선 데는` : `이익률이 ${dm > 0 ? '높아진' : '낮아진'} 데는`} ${m[0]}이 ${pt(m[1])} ${m[1] > 0 ? '커진' : '작아진'} 영향이 가장 큽니다.`);
    /* 판관비가 움직였으면 그 안에서 가장 크게 움직인 항목 하나 */
    const it = part && m[2] === 's' ? E.filter(e => e[0] === 'sga' && e[2] >= 0 && e[3] > 0 && !/합 ?계|총계|소계|기타|판매비|관리비/.test(e[1]) && e[1].length <= 12 && (e[2] - e[3]) * ds > 0 && (e[2] - e[3]) * (q.sga - y.sga) > 0 && Math.abs(e[2] - e[3]) >= Math.abs(q.sga - y.sga) * .25 && Math.abs(q.sga - y.sga) > 1).sort((a, b) => Math.abs(b[2] - b[3]) - Math.abs(a[2] - a[3]))[0] : null; if (it) s.push(rep(`판매비와 관리비 가운데서는 ${iga(it[1])} ${loud(it[3])}에서 ${ro(loud(it[2]))} ${it[2] > it[3] ? '늘었습니다' : '줄었습니다'}.`));
    /* 항목 하나가 이익이 움직인 것의 40% 넘게를 말해 주면, 원가의 몫을 말한 뒤에도 그 항목을 말한다 */
    const ci = !mine && !it && !bank && y.op != null ? fitOf(t)?.i : null, cc = ci && ci[1] - ci[2], cs0 = ci && cc * d < 0 && Math.abs(cc) >= Math.abs(d) * .4; if (cs0) s.push(rep(`${ci[3]} 가운데서는 ${iga(ci[0])} ${loud(ci[2])}에서 ${ro(loud(ci[1]))} ${cc > 0 ? '늘었습니다' : '줄었습니다'}.`));
    const calm = y.op != null && loud(q.op) === loud(y.op) && q.op * y.op > 0 || y.op != null && Math.abs(d) <= Math.abs(y.op) * .1 && Math.abs(dm) < 1, why = !calm && said('op', d); const core = z => z.replace(/^.*?(늘어난|줄어든|좋아진|나빠진) 것은 /, ''); if (why && !out.some(o => o.s.some(z => core(z) === core(why)))) s.push(rep(why));
    const L0 = q.op < 0 && y.op > 0 ? '영업손실이 난 까닭을' : q.op > 0 && y.op < 0 ? '흑자로 돌아선 까닭을' : q.op < 0 && y.op < 0 ? `영업손실이 ${d > 0 ? '줄어든' : '늘어난'} 까닭을` : `영업이익이 ${d > 0 ? '늘어난' : '줄어든'} 까닭을`;
    add({id: 'op', who: CFO, h: '영업이익', s, blank: (it || cs0) && !mine || why || calm || y.op == null ? null : ask1(L0, mine ? OLDQ : '한 번뿐인 비용이나 이익이면 다음 분기를 다르게 봐요.', bank ? '○○에서 난 이익이 ○억 원 늘었습니다' : d > 0 ? '○○ 비용이 ○억 원 줄었고, 이 가운데 한 번뿐인 것은 없습니다' : '○○ 비용 ○억 원이 이번에 한 번 들었습니다'), n: rows(row('영업이익', 'op', W), !bank && row('영업이익률', 'opm', P1), !bank && row('매출총이익률', 'gpm', P1), !bank && row('판관비율', 'sgam', P1)), ask: ['opm', 'cross', 'base', 'lossrun', 'sgaup', 'buy', 'v:sub', 'v:sga', 'v:move']});
  }
  /* 순이익: 영업이익과 많이 다르면 그 사이에 든 것을 손익계산서의 줄로 말한다 */
  if (q.ni != null) {
    const d = q.op != null ? q.ni - q.op : null, far = d != null && (q.op >= 10 ? q.ni < q.op * .5 || q.ni > q.op * 1.25 : Math.abs(d) > Math.max(10, Math.abs(q.op) * .4)), fit = LQ === '2026Q3' && below?.b?.length && d != null && Math.abs(below.b.reduce((s, z) => s + z[1], 0) - d) <= Math.max(2, Math.abs(d) * .02), Z = fit ? [...below.b].filter(z => z[1] * d > 0).sort((a, b) => Math.abs(b[1]) - Math.abs(a[1]))[0] : null;
    const g2 = (a, b) => (a > 0 && b > 0 ? a / b - 1 : 0), split = !far && g2(q.op, y.op) * g2(q.ni, y.ni) < 0 && Math.min(Math.abs(g2(q.op, y.op)), Math.abs(g2(q.ni, y.ni))) >= .05, s = [profit('순이익', q.ni, y.ni)], why = said('ni', up('ni', q.ni, y.ni));
    const B = LQ === '2026Q3' && far ? bigOf(t, LQ).find(b => b.per === '3' && b.d * d > 0 && b.v >= Math.abs(d) * .3) : null; let got = 0;
    const T = LQ === '2026Q3' && J?.head?.ni && Math.abs(J.head.ni[0] - q.ni) <= Math.max(1, Math.abs(q.ni) * .01) ? J.where.filter(z => z.of === 'ni' && z.k !== '영업이익' && z.cur != null && z.per === '석달').map(z => ({n: z.k.replace(/^.* 가운데 /, '').replace(/\(.*?\)/g, '').trim(), v: z.cur, d: z.d})).filter(z => z.n.length > 1 && z.n.length <= 16 && !/순이익|영업이익/.test(z.n)) : [];
    if (far && Z && Math.abs(Z[1]) >= Math.abs(d) * .4) { got = 1; const n = Z[0], O = Math.abs(Z[1]) > Math.abs(d) * 1.5 ? [...below.b].filter(z => z[1] * d < 0).sort((a, b) => Math.abs(b[1]) - Math.abs(a[1]))[0] : null; s.push(O && Math.abs(O[1]) >= Math.abs(Z[1]) * .3 ? `${O[0]}에서 ${loud(O[1])}이 ${O[1] < 0 ? '빠졌지만' : '더해졌지만'}, ${n}에서 ${loud(Z[1])}이 ${Z[1] < 0 ? '빠졌습니다' : '더해졌습니다'}.` : `영업${q.op < 0 ? '손실' : '이익'}과 차이가 나는 것은 ${n}에서 ${loud(Z[1])}이 ${Z[1] < 0 ? '빠진' : '더해진'} 영향이 가장 큽니다.`); } const IN = !mine && !B && got && fitOf(t)?.s; if (IN && IN[2] === Z[0]) s.push(`그 안에서는 ${iga(IN[0])} ${ro(loud(IN[1]))} 가장 큽니다.`); if (B) { got = 1; s.push(`여기에는 ${B.n.replace(/^환율로 난/, '환율 변동으로 난').replace('금융자산, 파생상품, 가상자산의', '금융자산이나 파생상품의')} ${loud(B.v)}이 들어 있습니다.`); }
    if (split && fit) { const w = [...below.b].map(z => [z[0], z[1] - (z[2] ?? 0)]).filter(z => z[1] * (q.ni - y.ni) > 0).sort((a, b) => Math.abs(b[1]) - Math.abs(a[1]))[0]; if (w && Math.abs(w[1]) >= Math.abs(q.ni - y.ni) * .4) { got = 1; s.push(`영업이익과 방향이 다른 것은 ${iga(w[0])} 1년 전보다 이익을 ${loud(w[1])} 더 ${w[1] < 0 ? '줄인' : '늘린'} 영향이 가장 큽니다.`); } }
    if (far && !got) { const w = T.filter(z => z.v * d > 0 && !(/(수익|이익)$/.test(z.n) && z.v < 0) && !(/(비용|원가|손실)$/.test(z.n) && z.v > 0)).sort((a, b) => Math.abs(b.v) - Math.abs(a.v))[0]; if (w && Math.abs(w.v) >= Math.abs(d) * .4) { got = 1; s.push(`영업${q.op < 0 ? '손실' : '이익'}과 차이가 나는 것은 ${/(비용|원가|손실|이익|수익)$/.test(w.n) ? `${w.n} ${loud(w.v)}이` : `${w.n}에서 ${loud(w.v)}이`} ${w.v < 0 ? '빠진' : '더해진'} 영향이 가장 큽니다.`); } }
    if (split && !got) { const c0 = q.ni - y.ni, w = T.filter(z => z.d * c0 > 0).sort((a, b) => Math.abs(b.d) - Math.abs(a.d))[0]; if (w && Math.abs(w.d) >= Math.abs(c0) * .4) { got = 1; s.push(`영업이익과 방향이 다른 것은 ${iga(w.n)} 1년 전보다 이익을 ${loud(w.d)} 더 ${w.d < 0 ? '줄인' : '늘린'} 영향이 가장 큽니다.`); } }
    s.slice(1).forEach(rep); if (why) { got = 1; s.push(rep(why)); }
    add({id: 'ni', who: CFO, h: '순이익', s, blank: (far || split) && !got ? ask1('영업이익과 순이익이 다르게 나온 까닭을', mine ? OLDQ : '되풀이될 돈인지에 따라 다음 분기 순이익이 달라져요.', d < 0 ? '환율로 ○억 원을 잃었고, 이자로 ○억 원이 나갔습니다' : '○○ 지분을 팔아 ○억 원이 들어왔고, 한 번뿐인 이익입니다') : null, n: rows(row('순이익', 'ni', W), row('영업이익', 'op', W)), ask: ['ni', 'fin', 'roe', 'v:mid', 'v:fx', 'v:tax', 'v:fgap']});
  }

  /* 재고와 외상: 날짜 수의 앞뒤를 그대로 말한다 (반올림한 차이는 어긋나 들린다) */
  const st = [], R0 = Math.round, days = (n, a, b) => (b == null ? `${n} ${R0(a)}일입니다.` : Math.abs(R0(a) - R0(b)) < 3 ? `${n} ${R0(a)}일로 1년 전과 비슷합니다.` : `${n} 1년 전 ${R0(b)}일에서 ${R0(a)}일로 ${a > b ? '길어졌습니다' : '짧아졌습니다'}.`), iv0 = q.inv > 0 && q.invd != null && q.invd < 900 && q.inv >= q.rev * (soft ? .1 : .03);
  if (!bank && iv0) st.push(`재고자산은 ${loud(q.inv)}입니다.`, days('재고가 팔리는 데 걸리는 날은', q.invd, y.invd < 900 ? y.invd : null)); if (!bank && q.ar > 0 && q.ard != null && q.ard < 900 && (y.ard == null || Math.abs(q.ard - y.ard) >= 5)) st.push(days(st.length ? '판 돈을 받는 데 걸리는 날은' : '매출이 현금으로 들어오는 데 걸리는 날은', q.ard, y.ard < 900 ? y.ard : null));
  if (st.length) {
    const far = iv0 && y.invd != null && q.invd - y.invd >= 12, more = far && y.inv > 0 && q.inv > y.inv, I = E.filter(e => e[0] === 'inv' && e[3] != null && !/합 ?계|총계|소계|재고자산$|평가|충당/.test(e[1]) && e[1].length <= 14), sum = I.reduce((s, e) => s + e[2] - e[3], 0), w = more && LQ === '2026Q3' && sum > 0 ? [...I].sort((a, b) => b[2] - b[3] - a[2] + a[3])[0] : null, ok = w && w[3] > 0 && w[2] - w[3] >= sum * .4; if (ok) st.push(rep(`지난해 말과 견주면 ${iga(w[1].trim())} ${loud(w[3])}에서 ${ro(loud(w[2]))} 가장 많이 늘었습니다.`));
    add({id: 'stock', who: CFO, h: '재고와 외상', s: st, blank: !far || ok ? null : ask1(more ? '재고가 늘어난 까닭과 언제 줄어드는지를' : '파는 데 더 오래 걸리게 된 까닭을', '안 팔린 것인지, 미리 만들어 둔 것인지를 가려 묻는 자리예요.', more ? '○월에 넘길 주문을 미리 만들었고, 다음 분기에 줄어듭니다' : '○○의 판매가 느려졌고, 생산을 ○% 줄였습니다'), n: rows(row('재고 일수', 'invd', v => `${R0(v)}일`), row('재고자산', 'inv', W), row('외상 일수', 'ard', v => `${R0(v)}일`), row('매출채권', 'ar', W)), ask: ['invd', 'ard', 'v:invq', 'v:res', 'v:resx', 'v:arq']});
  }

  /* 현금 */
  /* 석 달 현금흐름은 누적에서 앞 분기를 뺀 값이다. 세 분기를 더해 보고서의 1~9월 누적과 다르면(회사가 앞 숫자를 고쳤거나 부호가 떨어진 것) 말하지 않는다 */
  if (!mine) for (const [k, i] of [['cfo', 0], ['capex', 2]]) { const n = fitOf(t)?.n?.[i], a = [LQ, PQ, back(LQ, 2)].map(z => D[z]?.[k]); if (n != null && a.every(v => v != null) && Math.abs(a[0] + a[1] + a[2] - n) > Math.max(2, Math.abs(n) * .05)) q[k] = null; }
  const cs = [], cx = q.capex > 0 ? loud(q.capex) : null; if (q.cfo != null) cs.push(q.cfo >= 0 ? `영업활동으로 현금 ${loud(q.cfo)}이 들어왔${cx ? `고, 설비투자에 ${cx}을 썼습니다.` : '습니다.'}` : `영업활동에서 현금 ${loud(q.cfo)}이 나갔${cx ? `고, 설비투자에 ${cx}을 썼습니다.` : '습니다.'}`); else if (cx) cs.push(`설비투자에 ${cx}을 썼습니다.`);
  /* 나간 현금의 절반 넘게를 재고와 외상이 앞 분기보다 늘어난 것으로 셈할 수 있으면 그것을 말한다 */
  const p0 = nz(D[PQ]) || {}, di = q.inv > 0 && p0.inv > 0 ? q.inv - p0.inv : 0, da = q.ar > 0 && p0.ar > 0 ? q.ar - p0.ar : 0, tie = q.cfo < 0 && Math.max(di, 0) + Math.max(da, 0) >= -q.cfo * .5 && di + da >= -q.cfo * .4; if (tie) cs.push(Math.min(di, da) > Math.max(di, da) * .05 ? `앞 분기보다 재고가 ${loud(di)}, 매출채권이 ${loud(da)} 늘어 현금이 묶였습니다.` : `앞 분기보다 ${di > da ? `재고가 ${loud(di)}` : `매출채권이 ${loud(da)}`} 늘어 현금이 묶였습니다.`);
  const dbt = q.debt > 0 && q.debt < 3000 && q.rev > 0 ? P1(q.debt) : null; if (q.cash > 0) cs.push(dbt ? `분기 말에 가진 현금은 ${loud(q.cash)}, 부채비율은 ${dbt}입니다.` : `분기 말에 가진 현금은 ${loud(q.cash)}입니다.`); else if (dbt) cs.push(`부채비율은 ${dbt}입니다.`);
  const drain = q.cfo < 0 && !tie && (-q.cfo > (q.cash || 0) * .1 || q.op > 0); if (cs.length && !bank) add({id: 'cash', who: CFO, h: '현금과 투자', s: ['다음은 현금입니다.', ...cs], blank: drain ? ask1('현금이 나간 까닭과 언제 다시 들어오는지를', '이익이 나도 현금이 마르면 돈을 새로 빌려야 하는지를 물어요.', '세금 ○억 원과 재료값 ○억 원을 이번 분기에 치렀고, ○월에 대금이 들어옵니다') : null, n: rows(row('영업현금흐름', 'cfo', W), row('설비투자', 'capex', W), row('재고자산', 'inv', W), row('매출채권', 'ar', W), row('가진 현금', 'cash', W), row('부채비율', 'debt', P1)), ask: ['cash', 'capex', 'capcut', 'pile', 'debt', 'liqr', 'run', 'inv', 'j:liq']});

  /* 새로 받은 일. 매출로 잡히는 때는 공시한 계약 기간으로 말한다 */
  const L = (f?.deal || []).map((d, i) => ({...d, i})), ym = d => `${d.slice(0, 4) === yy ? '' : `${d.slice(0, 4)}년 `}${+d.slice(4, 6)}월`, nmd = d => { const z = called(d.n, 60).replace(/([가-힣])등(?= ?(공급|판매|제조|납품|제작)[^가-힣]?)/, '$1 등'); return `${d.sub && !z.startsWith(d.sub) ? d.sub + '의 ' : ''}${z}`; }, seen = new Set(), nw = L.filter(d => d.k === 'con' && !d.fix && d.d > '20260930' && d.a > 0 && !seen.has(d.no) && seen.add(d.no)).sort((a, b) => b.a - a.a), cut = L.filter(d => d.k === 'end' && d.a > 0 && d.d >= '20260701').sort((a, b) => b.a - a.a)[0], iv = L.filter(d => d.k === 'inv' && d.live && d.a > 0 && d.d >= '20250101').sort((a, b) => b.a - a.a)[0];
  let ct = null; if (nw.length || cut) {
    const s = [], z = nw[0], w = z && who(z.w), many = nw.length > 1, till = z?.e?.length === 8 && z.e > '20261231' ? ` 계약 기간은 ${z.e.slice(0, 4)}년 ${+z.e.slice(4, 6)}월까지입니다.` : ''; if (z) s.push(...(many ? [`10월 이후 공급계약 ${nw.length}건, 모두 ${loud(nw.reduce((x, d) => x + d.a, 0) / 1e8)}어치를 공시했습니다.`] : []), `${many ? '가장 큰 것은 ' : '10월 이후 새로 공시한 공급계약은 '}${ym(z.d)}에 ${w ? wa(w) + ' 맺은 ' : '맺은 '}${ro(con(nmd(z)))}, 금액은 ${loud(z.a / 1e8)}입니다.${till}`);
    if (cut) s.push(`${z ? '한편 ' : ''}${ym(cut.d)}에는 ${con(nmd(cut))} ${loud(cut.a / 1e8)}어치가 해지됐습니다.`);
    s.forEach(dated); ct = {id: 'deal', who: BIZ, h: z ? '새로 받은 일' : '해지된 계약', s, blank: cut ? ask1('계약이 해지된 까닭과 매출에 미칠 영향을', '이미 들인 돈을 돌려받는지까지 물어요.', '고객이 ○○ 사업을 접어 해지했고, 내년 매출이 ○억 원 줄어듭니다') : null, n: nw.slice(0, 4).map(d => [nmd(d), W(d.a / 1e8), '', '', null]), ask: ['new', 'end', 'cut', 'v:lta', 'v:end', 'v:amt', 'v:slow', 'v:late'], d: z ? 'd' + z.i : null};
  }

  /* 가동률: 올해 숫자만 읽는다. 없으면 이 문단을 두지 않는다 */
  const RR = (A?.r || []).map(([n, a, b]) => [PL.test(n) ? '공장' : plant(n, 24)?.replace(/[()]/g, ' ').replace(/\s+/g, ' ').trim(), a, b]).filter(([n, a]) => n && !NOTP.test(n) && !/제 ?\d+ ?기|\d분기/.test(n) && a >= 5 && a <= 130), R = RR.filter(r => RR.filter(z => z[0] === r[0]).length === 1).slice(0, 3), rs = [], tok = R.map(r => r[0].split(' ')), pre = R.length > 1 ? tok[0].filter((w, i) => tok.every(z => z.length > i + 1 && z.slice(0, i + 1).join(' ') === tok[0].slice(0, i + 1).join(' '))).join(' ') : ''; if (pre) R.forEach(r => { r[0] = r[0].slice(pre.length + 1); });
  if (R.length === 1 && R[0][2] > 0 && R[0][2] <= 130) { const [n, a, b] = R[0]; rs.push(`올해 1월부터 9월까지 ${n === '공장' ? '' : n + ' '}가동률은 ${P1(a)}로, 지난해 ${Math.abs(a - b) < 2 ? '와 비슷합니다'.replace(/^/, `${P1(b)}`) : `${P1(b)}보다 ${a > b ? '높아졌습니다' : '낮아졌습니다'}`}.`); } else if (R.length === 1) rs.push(`올해 1월부터 9월까지 ${R[0][0] === '공장' ? '' : R[0][0] + ' '}가동률은 ${P1(R[0][1])}입니다.`); else if (R.length) { rs.push(`올해 1월부터 9월까지 ${pre && pre + ' '}가동률은 ${R.map(([n, a]) => `${n === '공장' ? '' : n + ' '}${P1(a)}`).join(', ')}입니다.`); const m = R.filter(r => r[2] > 0 && r[2] <= 130 && Math.abs(r[1] - r[2]) >= 2).sort((a, b) => Math.abs(b[1] - b[2]) - Math.abs(a[1] - a[2]))[0]; if (m) rs.push(`${eun(m[0])} 지난해 ${P1(m[2])}보다 ${m[1] > m[2] ? '높아졌습니다' : '낮아졌습니다'}.`); }
  const ivn = iv ? nmd(iv).replace(/( ?추진| ?등)$/, '').replace(/(신규 ?)?시설투자 ?(및|-) ?(?=\S)/, '').replace(/^신규 ?투자 ?및 ?/, '') : '', ive = iv?.e?.length === 8 ? `, ${iv.e.slice(0, 4)}년 ${+iv.e.slice(4, 6)}월에 마칠 예정입니다` : null, vs = iv ? [`${ym(iv.d)}에는 ${/^(신규 ?)?(시설|설비)? ?투자$|^신규 ?시설$/.test(ivn) ? '시설투자를' : /투자$/.test(ivn) ? `${ivn}를` : `${ivn}에 투자하기로`} 공시했습니다.`, `금액은 ${loud(iv.a / 1e8)}${ive ? `이고${ive}` : '입니다'}.`] : [];
  const mk = R.length || iv ? {id: 'make', who: BIZ, h: R.length ? '생산과 투자' : '투자', s: [...rs.map(rep), ...vs.map(dated)], n: [...R.map(([n, a, b]) => [n, pc(a), '', b ? pc(b) : '', null]), ...(iv ? [[nmd(iv), W(iv.a / 1e8), '', '', null]] : [])], ask: ['rate', 'inv', 'capex', 'v:rate', 'v:inv'], d: iv ? 'd' + iv.i : null} : null;
  const biz = [ct && {...ct}, mk && {...mk}].filter(Boolean).map(o => ({ask: [], n: [], s: [], ...o}));
  /* 일감이 먼저인 업종은 계약을 이익보다 앞에 둔다 */
  if (/조선|건설|방산|기계|전선|전동기|장비|로봇/.test(c[2])) out.splice(2, 0, ...biz); else out.push(...biz);

  /* 사업별. 부문 매출과 이익은 같은 기간, 같은 이름의 줄끼리만. 회사가 부문마다 적은 까닭이 있으면 이어 읽는다 */
  const SR = E.filter(e => e[0] === 'seg_rev' && e[2] > 0 && e[3] > 0), SO = E.filter(e => e[0] === 'seg_op'), sum = SR.reduce((s, e) => s + e[2], 0), dup = (a, e) => a.filter(z => z[1] === e[1] && z[5] === e[5]).length > 1, bs = [], line = [];
  const B0 = SR.length ? SR : SO, sn = e => { const n = segName(e[1], NAMES); return n && B0.some(z => z !== e && z[5] === e[5] && segName(z[1], NAMES) === n) ? segName(e[1], NAMES, 1) : n; }, S0 = B0.filter(e => !dup(B0, e) && sn(e) && (!SR.length || e[2] >= sum * .02)).sort((a, b) => Math.abs(b[2]) - Math.abs(a[2])), per = S0[0]?.[5], pw = {'1~9월': '올해 1월부터 9월까지', '3분기': '3분기 석 달'}[per];
  if (pw && S0.length > 1) { const opOf = e => (SR.length ? SO.find(z => z[1] === e[1] && z[5] === e[5] && !dup(SO, z)) : e), S1 = S0.filter(e => e[5] === per), U = [...S1.slice(0, 3), ...S1.slice(3).filter(e => opOf(e)?.[2] < 0).slice(0, 2)];   // 손실이 난 사업은 작아도 빼놓지 않는다
     line.push(`사업별로는 ${pw}의 숫자를 말씀드리겠습니다.`); U.forEach(e => { const n = sn(e), o = SR.length ? SO.find(z => z[1] === e[1] && z[5] === e[5] && !dup(SO, z)) : null; if (SR.length) { const g = e[2] / e[3] <= HUGE ? chg(e[2], e[3], '1년 전') : null; line.push(`${eun(n)} 매출이 ${ro(loud(e[2]))} ${g ? `${g}었` : '1년 전과 비슷했'}${o ? `고, ${o[2] < 0 ? '영업손실은' : '영업이익은'} ${loud(o[2])}입니다.` : '습니다.'}`); } else line.push(`${n} ${e[2] < 0 ? '영업손실은' : '영업이익은'} ${loud(e[2])}입니다.`); bs.push([`${n}${SR.length ? ' 매출' : ' 영업이익'}`, W(e[2]), '', e[3] != null ? W(e[3]) : '', null]); if (o) bs.push([`${n} 영업이익`, W(o[2]), '', o[3] != null ? W(o[3]) : '', null]); }); }
  /* 부문끼리 주고받은 매출이 든 표면 그렇다고 말한다. 셋을 더하면 회사 매출보다 커서 듣는 사람이 헷갈린다 */
  const whole = per === '3분기' ? q.rev : [LQ, PQ, back(LQ, 2)].every(z => D[z]?.rev > 0) ? D[LQ].rev + D[PQ].rev + D[back(LQ, 2)].rev : null; if (SR.length && line.length && whole && sum > whole * 1.02) line.splice(1, 0, '사업끼리 주고받은 매출이 들어 있어, 모두 더하면 회사 매출보다 큽니다.');
  /* 회사가 적은 말의 방향이 위에서 말한 부문 숫자와 다르면(밖에 판 것만 놓고 적은 말일 수 있다) 그 말은 읽지 않는다 */
  const stem = z => z.replace(/\s|부문|사업부?|소재|군$|\(.*?\)/g, '').slice(0, 4), clash = r => { const h = stem(r.who.split(' ').at(-1)), e = (pw ? S0 : []).find(e => h.length > 1 && (stem(e[1]).startsWith(h) || h.startsWith(stem(e[1])))); if (!e) return false; const o = SO.find(z => z[1] === e[1] && z[5] === e[5]), z = neat(r.q); return [['매출', SR.length ? e[2] - e[3] : 0], ['영업이익', o?.[3] != null ? o[2] - o[3] : 0]].some(([w, d]) => d && new RegExp(`${w}[^.]{0,24}(증가|늘|개선|상승)`).test(z) && d < 0 || d && new RegExp(`${w}[^.]{0,24}(감소|줄|악화|하락)`).test(z) && d > 0); };
  const note = SAID.filter(r => !(r.who && clash(r))).filter(r => r.who && !/별도/.test(r.who) && r.of !== 'ni' && read(neat(r.q)) && plain(neat(r.q))).slice(0, 3).map(r => { const z = neat(r.q), h = r.who.split(' ').at(-1); return `${z.replace(/\s/g, '').includes(h.replace(/\s|부문|사업/g, '').slice(0, 4)) ? '' : `${r.who}의 경우, `}${dot(z)}`; }); if (note.length) line.push(...(line.length ? [] : ['사업별로 말씀드리겠습니다.']), ...note);
  line.forEach(rep); const need = line.length && !mine ? null : mine && !bank ? ask1('사업마다 매출과 이익이 어땠는지를', '앞 분기 보고서의 사업별 숫자는 이번 분기 것이 아니라서 넣지 않았어요.', '○○ 사업의 매출은 ○억 원으로 늘었고, ○○ 사업은 ○억 원 손실이 났습니다') : /바이오|의약품|연구개발/.test(c[2]) && !(q.op > 0) ? ask1('임상과 허가가 어디까지 왔는지를', '이 업종은 다음 결과가 나오는 때로 회사를 봐요.', '○○의 임상 ○상 환자 모집을 마쳤고, 결과는 ○년 ○월에 나옵니다') : /게임/.test(c[2]) ? ask1('큰 게임의 매출 비중과 다음 게임이 나오는 때를', '게임 하나가 매출을 크게 움직여서 물어요.', '○○이 매출의 ○%이고, ○○을 ○월에 내놓습니다') : bank ? ask1(/보험/.test(near) ? '보험과 투자에서 난 이익이 각각 어땠는지를' : /증권/.test(near) ? '수수료와 투자에서 난 이익이 각각 어땠는지를' : '이자와 수수료에서 난 이익이 각각 어땠는지를', '어디에서 번 돈인지에 따라 다음 분기를 다르게 봐요.', '○○에서 ○억 원을 벌었고, 1년 전보다 ○억 원 늘었습니다') : null;
  if (line.length || need) add({id: 'biz', who: BIZ, h: '사업별 설명', blank: need, n: bs, ask: ['share', 'cust', 'v:seg', 'v:segb', 'v:cust', 'v:fs0', 'v:fs1', 'v:fs2'], s: line});
  add({id: 'next', who: CEO, h: '앞으로', blank: ask1('다음 분기를 어떻게 보는지를', '숫자를 말하려면 먼저 공시해야 하는지 확인하세요.', '○○ 주문이 이어지고 있고, ○월부터 새 공장이 돌아갑니다')});
  add({id: 'close', who: IR, h: '맺는 말', s: ['이상으로 발표를 마치겠습니다. 이제 질문을 받겠습니다.']});
  /* 다른 분기의 보고서에서 온 문장은 여기서 모두 빠진다. from: 문장마다 자료의 분기('' 는 날짜를 말하는 공시) */
  for (const x of out) { x.s = x.s.filter(z => !FROM.get(z) || FROM.get(z) === LQ); x.from = x.s.map(z => FROM.get(z) ?? LQ); }
  const L1 = out.filter(x => x.s.length || x.blank).map(x => (x.id === 'state' || !mine || x.id !== 'biz' ? x : {...x, n: []}));
  return Object.assign(sayAi(t, scriptAid(J, L1), LQ), {key: `${t}|${LQ}`});
}
const PL = /^(공장|모두|전체|합 ?계|계|평균|제조)$/, NOTP = /지붕|태양광|갤러리|파운드리서울|호텔|골프|전시|병원|학원|물류|운송/;
export const mark = b => `[${b}]`;
export const scriptText = (L, m) => L.map(x => `[${x.who}] ${x.h}\n${[m['p:' + x.id] ?? x.s.join(' '), m['b:' + x.id] || (x.blank ? mark(x.blank) : '')].filter(Boolean).join('\n')}`).join('\n\n');
export const talk = (L, m) => L.reduce((n, x) => n + (m['p:' + x.id] ?? x.s.join(' ')).length + (m['b:' + x.id] || '').length, 0);
