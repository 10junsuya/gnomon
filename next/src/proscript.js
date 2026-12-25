// 실적 발표 대본. 소리 내어 읽을 수 있는 문장만 넣는다. 숫자가 든 문장은 공시된 숫자로 채우고, 까닭과 전망은 회사만 아는 것이라 "[여기에 ... 적어 주세요]"로 비워 둔다.
// 읽을 수 없는 이름(잘린 이름, 여러 공장을 붙인 이름), 어느 것인지 모를 숫자(같은 이름이 둘), 견준 기준이 없는 숫자는 문장에 넣지 않는다. 시험: tools/test_say.mjs
import {rateOf, won, pc} from './ProFact';
import {called, who, con, bat, back, evOf, plant, plants, shifted, words, SOFT} from './proask';
import {vsNear} from './ProVs';
import {prevOf} from './prowas';
import {scriptAid} from './projb';
import {sayAi} from './proai9';
const W = v => `${v < 0 ? '−' : ''}${won(Math.abs(v))} 원`, P1 = v => `${v < 0 ? '−' : ''}${Math.abs(v).toFixed(1)}%`, ro = s => { const b = bat(s); return s + (b && b !== 8 ? '으로' : '로'); }, eun = s => s + (bat(s) ? '은' : '는'), wa = s => s + (bat(s) ? '과' : '와');
/* 소리 내어 읽는 돈: 8.9억 원이 아니라 8억 9천만 원 */
export function say(v) {
  const a = Math.abs(v); if (a >= 9.95) return `${won(a >= 10 ? a : 10).replace(/억$/, '억')} 원`; const m = a >= .95 ? Math.round(a * 10) * 1000 : a >= .095 ? Math.round(a * 100) * 100 : Math.round(a * 1e4), e = Math.floor(m / 1e4), r = m % 1e4;
  return `${[e && `${e}억`, r && (r % 1000 === 0 ? `${r / 1000}천만` : `${r.toLocaleString('ko-KR')}만`)].filter(Boolean).join(' ') || '0'} 원`;
}
const pt = v => `${Math.abs(v).toFixed(1)}%포인트`, pct = v => `${Math.abs(v).toFixed(1)}%`;
/* a 를 b 와 견준 말. s 는 '1년 전' 같은 때. 끝은 '~습니다' 가 되기 전까지 */
function than(a, b, s) { const g = (a / b - 1) * 100; return Math.abs(g) < .5 ? `${wa(s)} 거의 같습니다` : g >= 200 ? `${s}의 ${(a / b).toFixed(1)}배입니다` : `${s}보다 ${pct(g)} ${g > 0 ? '늘었습니다' : '줄었습니다'}`; }
const HUGE = 10;   // 견줄 숫자가 너무 작아 '89.0배' 가 되면 배수 대신 1년 전 숫자를 말한다
/* 이익 한 문장. 흑자와 적자가 바뀐 것까지 */
function profit(n, a, b) {
  const L = n.replace('이익', '손실'), v = say(a); if (b == null) return `${a < 0 ? L : n}은 ${v}입니다.`;
  if (a >= 0 && b > 0 && a / b > HUGE) return `${n}은 ${v}입니다. 1년 전 이익 ${say(b)}보다 크게 늘었습니다.`;
  if (a >= 0 && b > 0) return `${n}은 ${ro(v)} ${than(a, b, '1년 전')}.`;
  if (a < 0 && b < 0) return `${L}은 ${v}입니다. 1년 전 손실 ${say(b)}보다 ${Math.abs(a / b - 1) < .005 ? '거의 줄지 않았습니다' : -a < -b ? '줄었습니다' : '늘었습니다'}.`;
  return a >= 0 ? `${n}은 ${v}입니다. 1년 전에는 ${say(b)} 손실이었는데 이번에 흑자로 돌아섰습니다.` : `${L}은 ${v}입니다. 1년 전에는 ${say(b)} 이익이었습니다.`;
}
/* 부문 이름을 말하기 좋게. 회사 이름이면 '부문'을 붙이지 않는다 */
function segName(s, names, sub) { const z = s.replace(/\(([^)]*)\)/g, sub ? ' $1' : '').replace(/\s+/g, ' ').replace(/^㈜|㈜$|주식회사/g, '').trim(); if (!z || z.length > 24 || /^(대한민국|한국|미국|중국|일본|베트남|인도|유럽|북미|미주|아시아|독일|기타국가)/.test(z) || /…|[|/*※◇]|외 ?\d|^\d|^(국내|해외|계|합 ?계|소계|기타|조정|공통)|제거/.test(z)) return null; return /(부문|사업|사업부|본부|그룹)$/.test(z) ? z : names.has(z.replace(/\s/g, '')) || /홀딩스|전자$|화학$|비전$/.test(z) ? z : `${z} 부문`; }
let NAMES = null;

/* 매출에서 원가와 판관비를 빼면 영업이익이 되나. 회사가 연구개발비를 다른 줄로 옮겨 적은 해에는 두 해의 비율을 견줄 수 없다 */
export const sameCost = (q, y) => { const g = o => (o.op == null ? 0 : (o.rev - o.cogs - o.sga - o.op) / o.rev * 100); return Math.abs(g(q) - g(y)) <= .6; };

export function script({P, t, D, f, LQ = '2026Q3', J = null, below = globalThis.BELOW?.co?.[t] || null}) {
  const A = evOf(t, LQ), PQ = back(LQ, 1), YQ = back(LQ, 4), nz = r => r && Object.fromEntries(Object.entries(r).map(([k, v]) => [k, typeof v === 'number' && Math.abs(v) < .005 ? null : v])), c = P.co[t], q = nz(D[LQ]), y = nz(D[YQ]) || {}, p = nz((LQ === '2026Q3' && prevOf?.(P, t, D, LQ, PQ)) || D[PQ]) || {}, near = vsNear(P, t, 1).n, X = words(near, f, q), bank = /은행|증권|보험|금융/.test(near), soft = SOFT.test(c[2]) || SOFT.test(near), nm = c[0], yy = LQ.slice(0, 4), qq = +LQ.slice(5), when = c[4] === '12' ? `${yy}년 ${qq}분기` : `${yy}년 ${qq * 3 - 2}월부터 ${qq * 3}월까지의`, term = c[4] === '12' ? `${qq}분기` : '이번 석 달';
  if (!q || (q.rev == null && q.op == null && q.ni == null)) return [];
  NAMES ??= new Set(Object.values(P.co).map(v => v[0].replace(/\s/g, '')));
  const CEO = '대표', CFO = '재무 책임자', BIZ = '사업 책임자', IR = 'IR 담당자', out = [], add = o => out.push({ask: [], n: [], s: [], ...o}), row = (l, k, F) => q[k] != null && [l, F(q[k]), p[k] != null ? F(p[k]) : '', y[k] != null ? F(y[k]) : '', k], rows = (...a) => a.filter(Boolean);
  add({id: 'open', who: IR, h: '여는 말', s: [`안녕하십니까. ${nm} ${when} 실적 발표를 시작하겠습니다.`, '오늘 말씀드리는 숫자에는 회계법인의 검토가 끝나지 않은 것이 있을 수 있습니다.', '앞으로에 대한 말씀은 지금의 판단이며, 실제 결과는 다를 수 있습니다.']});

  /* 한눈에 */
  const A0 = [], all = Object.keys(D).filter(k => k <= LQ), top = k => { const a = all.map(z => D[z]?.[k]).filter(v => v != null); return !shifted(P, t) && a.length >= 12 && q[k] > 0 && q[k] >= Math.max(...a) ? a.length : 0; };
  const mainP = q.op != null ? ['영업이익', q.op] : q.ni != null ? ['순이익', q.ni] : null, nameP = mainP && (mainP[1] < 0 ? mainP[0].replace('이익', '손실') : mainP[0]);
  if (q.rev > 0 && mainP) A0.push(`${term} 매출은 ${say(q.rev)}, ${eun(nameP)} ${say(mainP[1])}입니다.`); else if (q.rev > 0) A0.push(`${term} 매출은 ${say(q.rev)}입니다.`); else if (mainP) A0.push(`${term} ${eun(nameP)} ${say(mainP[1])}입니다.`);
  const best = top('op') && top('rev') ? ['매출과 영업이익 모두', top('op')] : top('op') ? ['영업이익은', top('op')] : top('rev') ? ['매출은', top('rev')] : null; if (best) A0.push(`${best[0]} 최근 ${best[1]}개 분기 가운데 가장 많습니다.`);
  add({id: 'sum', who: CEO, h: '이번 분기 한눈에', s: A0, blank: '이번 분기에 가장 중요했던 일 하나를 한 문장으로', n: rows(row('매출', 'rev', W), row('영업이익', 'op', W)), ask: ['best', 'peer', 'grow', 'fall']});

  if (q.rev > 0 && !bank) add({id: 'rev', who: CFO, h: '매출', s: ['먼저 매출입니다.', y.rev > 0 && q.rev / y.rev > HUGE ? `${term} 매출은 ${say(q.rev)}입니다. 1년 전 매출은 ${say(y.rev)}이었습니다.` : y.rev > 0 ? `${term} 매출은 ${ro(say(q.rev))} ${than(q.rev, y.rev, '1년 전')}.` : `${term} 매출은 ${say(q.rev)}입니다.`, ...(p.rev > 0 && y.rev > 0 ? [q.rev / p.rev > HUGE ? `앞 분기 매출은 ${say(p.rev)}이었습니다.` : `앞 분기와 견주면 ${than(q.rev, p.rev, '그때').replace(/^그때(와 거의 같습니다|보다 )/, (m, z) => (z[0] === '와' ? '거의 같습니다' : '')).replace(/^그때의 /, '')}.`] : [])], blank: y.rev > 0 && Math.abs(q.rev / y.rev - 1) < .005 ? soft ? '매출이 늘어난 사업과 줄어든 사업을' : '매출이 늘어난 제품과 줄어든 제품을' : y.rev > 0 ? `매출이 ${q.rev >= y.rev ? '늘어난' : '줄어든'} 까닭을 ${soft || !X.p ? '사업이나 고객별로' : `판매량과 ${/[와과] /.test(X.p) ? '값으로' : ro(X.p)}`} 나눠서` : '매출을 이끈 제품이나 사업을', n: rows(row('매출', 'rev', W)), ask: ['cross', 'cust', 'grow', 'fall']});

  /* 영업이익과 이익률, 원가와 판관비 */
  if (q.op != null) {
    const s = [`${q.rev > 0 && !bank ? '다음은 이익입니다. ' : ''}${profit('영업이익', q.op, y.op)}`], ok = q.cogs > 0 && y.cogs > 0 && q.sga > 0 && y.sga > 0 && q.rev > 0 && y.rev > 0 && !bank && sameCost(q, y), dc = ok ? q.cogs / q.rev * 100 - y.cogs / y.rev * 100 : 0, ds = ok ? q.sga / q.rev * 100 - y.sga / y.rev * 100 : 0, big = v => Math.abs(v) >= .5 && Math.abs(v) < 60;
    if (q.opm != null && q.op > 0 && !bank) s.push(y.op > 0 && y.opm != null && Math.abs(q.opm - y.opm) >= .25 ? `영업이익률은 ${ro(P1(q.opm))} 1년 전보다 ${pt(q.opm - y.opm)} ${q.opm > y.opm ? '높아졌습니다' : '낮아졌습니다'}.` : y.op > 0 && y.opm != null ? `영업이익률은 ${ro(P1(q.opm))} 1년 전과 비슷합니다.` : `영업이익률은 ${P1(q.opm)}입니다.`);
    if (big(dc) && big(ds)) s.push(dc * ds > 0 ? `매출에서 차지하는 비율로 보면 매출원가가 ${pt(dc)}, 판매비와 관리비가 ${pt(ds)} ${dc > 0 ? '높아졌습니다' : '낮아졌습니다'}.` : `매출에서 차지하는 비율로 보면 매출원가는 ${pt(dc)} ${dc > 0 ? '높아졌고' : '낮아졌고'}, 판매비와 관리비는 ${pt(ds)} ${ds > 0 ? '높아졌습니다' : '낮아졌습니다'}.`); else if (big(dc)) s.push(`매출원가율은 1년 전보다 ${pt(dc)} ${dc > 0 ? '높아졌습니다' : '낮아졌습니다'}.`); else if (big(ds)) s.push(`매출에서 판매비와 관리비가 차지하는 비율은 1년 전보다 ${pt(ds)} ${ds > 0 ? '높아졌습니다' : '낮아졌습니다'}.`);
    const w = big(dc) && Math.abs(dc) >= Math.abs(ds) ? `매출원가율이 ${dc > 0 ? '높아진' : '낮아진'} 까닭을` : big(ds) ? `판매비와 관리비의 비율이 ${ds > 0 ? '높아진' : '낮아진'} 까닭을` : y.op == null ? '이익을 만든 사업을' : (q.op < 0 && y.op < 0 ? `영업손실이 ${q.op > y.op ? '줄어든' : '늘어난'} 까닭을` : `영업이익이 ${q.op > y.op ? '늘어난' : '줄어든'} 까닭을`);
    add({id: 'op', who: CFO, h: '영업이익', s, blank: `${w}, 한 번뿐인 비용이나 이익이 있으면 금액까지`, n: rows(row('영업이익', 'op', W), !bank && row('영업이익률', 'opm', P1), !bank && row('매출총이익률', 'gpm', P1), !bank && row('판관비율', 'sgam', P1)), ask: ['opm', 'cross', 'base', 'lossrun', 'sgaup', 'buy', 'v:sub', 'v:sga', 'v:move']});
  }
  if (q.ni != null) {
    const d = q.op != null ? q.ni - q.op : null, far = d != null && (q.op >= 10 ? q.ni < q.op * .5 || q.ni > q.op * 1.25 : Math.abs(d) > Math.max(10, Math.abs(q.op) * .4)), Z = far && LQ === '2026Q3' && below?.b?.length && Math.abs(below.b.reduce((s, z) => s + z[1], 0) - d) <= Math.max(2, Math.abs(d) * .02) ? [...below.b].filter(z => z[1] * d > 0).sort((a, b) => Math.abs(b[1]) - Math.abs(a[1]))[0] : null;
    const g2 = (a, b) => (a > 0 && b > 0 ? a / b - 1 : 0), split = !far && g2(q.op, y.op) * g2(q.ni, y.ni) < 0 && Math.min(Math.abs(g2(q.op, y.op)), Math.abs(g2(q.ni, y.ni))) >= .05;   // 영업이익과 순이익이 반대로 움직였나
    add({id: 'ni', who: CFO, h: '순이익', s: [profit('순이익', q.ni, y.ni), ...(split ? [`영업이익은 ${q.op > y.op ? '늘었는데 순이익은 줄었습니다' : '줄었는데 순이익은 늘었습니다'}.`] : []), ...(far ? [q.op >= 0 && q.ni >= 0 ? `영업이익보다 ${say(d)} ${d < 0 ? '적습니다' : '많습니다'}.` : `${q.op < 0 ? '영업손실' : '영업이익'}과는 ${say(d)} 차이가 납니다.`] : []), ...(Z && Math.abs(Z[1]) >= Math.abs(d) * .4 ? [`그 사이에서 가장 큰 것은 ${ro(Z[0] === '법인세' ? '법인세' : Z[0])}, 이익을 ${say(Z[1])} ${Z[1] < 0 ? '줄였습니다' : '늘렸습니다'}.`] : [])], blank: far || split ? '영업이익과 차이가 난 까닭을 환율, 이자, 투자자산, 세금으로 나눠서' : null, n: rows(row('순이익', 'ni', W), row('영업이익', 'op', W)), ask: ['ni', 'fin', 'roe', 'v:mid', 'v:fx', 'v:tax', 'v:fgap']});
  }

  /* 재고와 외상: 날짜 수의 앞뒤를 그대로 말한다 (반올림한 차이는 어긋나 들린다) */
  const st = [], R0 = Math.round, days = (n, a, b) => (b == null || R0(a) === R0(b) ? `${n} ${R0(a)}일입니다.` : `${n} ${R0(a)}일로, 1년 전 ${R0(b)}일보다 ${a > b ? '길어졌습니다' : '짧아졌습니다'}.`), iv0 = q.inv > 0 && q.invd != null && q.invd < 900 && q.inv >= q.rev * (soft ? .1 : .03);
  if (!bank && iv0) st.push(`재고자산은 ${say(q.inv)}입니다.`, days('재고가 팔리기까지 걸리는 날은', q.invd, y.invd < 900 ? y.invd : null)); if (!bank && q.ar > 0 && q.ard != null && q.ard < 900 && (y.ard == null || Math.abs(q.ard - y.ard) >= 5)) st.push(days(soft ? '매출이 돈으로 들어오기까지 걸리는 날은' : '물건을 팔고 돈을 받기까지 걸리는 날은', q.ard, y.ard < 900 ? y.ard : null));
  if (st.length) { const up = iv0 && y.invd != null && q.invd - y.invd >= 12, more = up && y.inv > 0 && q.inv > y.inv; add({id: 'stock', who: CFO, h: '재고와 외상', s: st, blank: !up ? null : more ? '재고가 늘어난 까닭과 언제 줄어드는지를' : '재고 금액은 늘지 않았는데 파는 데 더 오래 걸리는 까닭을', n: rows(row('재고 일수', 'invd', v => `${R0(v)}일`), row('재고자산', 'inv', W), row('외상 일수', 'ard', v => `${R0(v)}일`), row('매출채권', 'ar', W)), ask: ['invd', 'ard', 'v:invq', 'v:res', 'v:resx', 'v:arq']}); }

  /* 현금 */
  const cs = []; if (q.cfo != null) cs.push(q.cfo >= 0 ? `영업활동으로 들어온 현금은 ${say(q.cfo)}입니다.` : `영업활동에서는 현금 ${say(q.cfo)}이 나갔습니다.`); if (q.capex > 0) cs.push(`설비투자에는 ${say(q.capex)}을 썼습니다.`);
  const dbt = q.debt > 0 && q.debt < 3000 && q.rev > 0 ? P1(q.debt) : null; if (q.cash > 0) cs.push(dbt ? `분기 말에 가진 현금은 ${say(q.cash)}, 부채비율은 ${dbt}입니다.` : `분기 말에 가진 현금은 ${say(q.cash)}입니다.`); else if (dbt) cs.push(`부채비율은 ${dbt}입니다.`);
  if (cs.length && !bank) add({id: 'cash', who: CFO, h: '현금과 투자', s: ['현금 흐름을 말씀드리겠습니다.', ...cs], blank: q.cfo < 0 ? '현금이 나간 까닭과 언제 다시 들어오는지를' : null, n: rows(row('영업현금흐름', 'cfo', W), row('설비투자', 'capex', W), row('가진 현금', 'cash', W), row('부채비율', 'debt', P1)), ask: ['cash', 'capex', 'capcut', 'pile', 'debt', 'liqr', 'run', 'inv', 'j:liq']});

  /* 새로 받은 일 */
  const L = (f?.deal || []).map((d, i) => ({...d, i})), ym = d => `${d.slice(0, 4) === yy ? '' : `${d.slice(0, 4)}년 `}${+d.slice(4, 6)}월`, nmd = d => { const z = called(d.n, 60).replace(/([가-힣])등(?= ?(공급|판매|제조|납품|제작)[^가-힣]?)/, '$1 등'); return `${d.sub && !z.startsWith(d.sub) ? d.sub + '의 ' : ''}${z}`; }, seen = new Set(), nw = L.filter(d => d.k === 'con' && !d.fix && d.d > '20260930' && d.a > 0 && !seen.has(d.no) && seen.add(d.no)).sort((a, b) => b.a - a.a), cut = L.filter(d => d.k === 'end' && d.a > 0 && d.d >= '20260701').sort((a, b) => b.a - a.a)[0], iv = L.filter(d => d.k === 'inv' && d.live && d.a > 0 && d.d >= '20250101').sort((a, b) => b.a - a.a)[0];
  let ct = null; if (nw.length || cut) { const s = [], z = nw[0], w = z && who(z.w); if (z) s.push(nw.length > 1 ? `10월 이후 공시한 공급계약은 ${nw.length}건이고, 금액을 더하면 ${say(nw.reduce((x, d) => x + d.a, 0) / 1e8)}입니다.` : `10월 이후 공급계약을 한 건 공시했습니다.`, `${nw.length > 1 ? '가장 큰 계약은 ' : ''}${ym(z.d)}에 ${w ? wa(w) + ' 맺은 ' : '맺은 '}${ro(con(nmd(z)))}, 금액은 ${say(z.a / 1e8)}입니다.`); if (cut) s.push(`${z ? '한편 ' : ''}${ym(cut.d)}에는 ${con(nmd(cut))} ${say(cut.a / 1e8)}어치가 해지됐습니다.`); ct = {id: 'deal', who: BIZ, h: z ? '새로 받은 일' : '해지된 계약', s, blank: !z ? '해지된 까닭과 매출에 미칠 영향을' : cut ? '새 계약이 언제부터 매출로 잡히는지와, 해지된 까닭을' : '이 계약이 언제부터 매출로 잡히는지를', n: nw.slice(0, 4).map(d => [nmd(d), W(d.a / 1e8), '', '', null]), ask: ['new', 'end', 'cut', 'v:lta', 'v:end', 'v:amt', 'v:slow', 'v:late'], d: z ? 'd' + z.i : null}; }

  /* 가동률: 올해 숫자만 읽는다. 지난해 것뿐이면 옆에 숫자로만 두고 직접 쓰게 한다 */
  const RR = (A?.r || []).map(([n, a, b]) => [PL.test(n) ? '공장' : plant(n, 24), a, b]).filter(([n, a]) => n && !NOTP.test(n) && a >= 5 && a <= 130), R = RR.filter(r => RR.filter(z => z[0] === r[0]).length === 1).slice(0, 3), M = R.length || soft ? [] : plants(f).sort((a, b) => b.a - a.a).slice(0, 3), rs = [];
  if (R.length) { rs.push('올해 1월부터 9월까지의 가동률입니다.'); R.forEach(([n, a, b]) => rs.push(b > 0 && b <= 130 && Math.abs(a - b) >= .5 ? `${eun(n)} ${ro(P1(a))}, 지난해 ${P1(b)}보다 ${a > b ? '높아졌습니다' : '낮아졌습니다'}.` : b > 0 && b <= 130 ? `${eun(n)} ${ro(P1(a))}, 지난해와 비슷합니다.` : `${eun(n)} ${P1(a)}입니다.`)); }
  const ivn = iv ? nmd(iv).replace(/( ?추진| ?등)$/, '') : '', vs = iv ? [/^(신규 ?)?(시설|설비)? ?투자$|^신규 ?시설$/.test(ivn) ? `${ym(iv.d)}에 시설투자를 공시했습니다.` : /투자$/.test(ivn) ? `${ym(iv.d)}에 ${ivn}를 공시했습니다.` : `${ym(iv.d)}에 ${ivn}에 투자하기로 공시했습니다.`, iv.e?.length === 8 ? `공시한 금액은 ${say(iv.a / 1e8)}이고, 끝나는 날은 ${iv.e.slice(0, 4)}년 ${+iv.e.slice(4, 6)}월로 적었습니다.` : `공시한 금액은 ${say(iv.a / 1e8)}입니다.`] : [];
  const mk = R.length || M.length || iv ? {id: 'make', who: BIZ, h: R.length || M.length ? '생산과 투자' : '투자', s: [...rs, ...vs], blank: [R.length ? '이번 석 달만의 가동률을' : M.length ? '올해 가동률을' : '', iv ? '지금까지 쓴 돈을, 공시한 금액이 한도라면 실제로 쓸 돈까지' : ''].filter(Boolean).join(', 그리고 '), n: [...(R.length ? R.map(([n, a, b]) => [n, pc(a), '', b ? pc(b) : '', null]) : M.map(x => [`${x.n} (${f.y}년)`, pc(x.a), '', '', null])), ...(iv ? [[nmd(iv), W(iv.a / 1e8), '', '', null]] : [])], ask: ['rate', 'inv', 'capex', 'v:rate', 'v:inv'], d: iv ? 'd' + iv.i : null} : null;
  const biz = [ct && {...ct}, mk && {...mk}].filter(Boolean).map(o => ({ask: [], n: [], s: [], ...o}));
  /* 일감이 먼저인 업종은 계약을 이익보다 앞에 둔다 */
  if (/조선|건설|방산|기계|전선|전동기|장비|로봇/.test(c[2])) out.splice(2, 0, ...biz); else out.push(...biz);

  /* 사업별. 부문 매출과 이익은 같은 기간, 같은 이름의 줄끼리만 */
  const E = (A?.e || []).filter(e => e[2] != null), SR = E.filter(e => e[0] === 'seg_rev' && e[2] > 0 && e[3] > 0), SO = E.filter(e => e[0] === 'seg_op'), sum = SR.reduce((s, e) => s + e[2], 0), dup = (a, e) => a.filter(z => z[1] === e[1] && z[5] === e[5]).length > 1, bs = [], line = [];
  const B0 = SR.length ? SR : SO, sn = e => { const n = segName(e[1], NAMES); return n && B0.some(z => z !== e && z[5] === e[5] && segName(z[1], NAMES) === n) ? segName(e[1], NAMES, 1) : n; }, S0 = B0.filter(e => !dup(B0, e) && sn(e) && (!SR.length || e[2] >= sum * .02)).sort((a, b) => Math.abs(b[2]) - Math.abs(a[2])), per = S0[0]?.[5], pw = {'1~9월': '올해 1월부터 9월까지', '3분기': '3분기 석 달'}[per];
  if (pw && S0.length > 1) { const U = S0.filter(e => e[5] === per).slice(0, 4); line.push(`사업별로 보겠습니다. ${pw}의 숫자입니다.`); U.forEach(e => { const n = sn(e), o = SR.length ? SO.find(z => z[1] === e[1] && z[5] === e[5] && !dup(SO, z)) : null; if (SR.length) line.push(`${n} 매출은 ${ro(say(e[2]))} 1년 전 같은 기간${than(e[2], e[3], '').replace(/^과? 거의|^와 거의/, '과 거의')}.${o ? ` ${o[2] < 0 ? '영업손실은' : '영업이익은'} ${say(o[2])}입니다.` : ''}`); else line.push(`${n} ${o || e[2] < 0 ? '영업손실은' : '영업이익은'} ${say(e[2])}입니다.`); bs.push([`${n}${SR.length ? ' 매출' : ' 영업이익'}`, W(e[2]), '', e[3] != null ? W(e[3]) : '', null]); }); }
  add({id: 'biz', who: BIZ, h: '사업별 설명', blank: line.length ? '부문마다 매출과 이익이 움직인 까닭을' : /바이오|의약품/.test(c[2]) ? '임상과 허가 진행, 기술료가 들어올 조건을' : /게임/.test(c[2]) ? '게임별 매출과 다음 게임이 나오는 때를' : /보험/.test(near) ? '보험에서 난 이익과 투자에서 난 이익이 왜 움직였는지를' : /증권/.test(near) ? '주식 거래 수수료, 투자은행, 가진 채권과 주식에서 난 손익을' : bank ? '이자와 수수료에서 난 이익, 못 받을 돈에 쌓은 돈을' : '사업마다 매출과 이익이 얼마이고 왜 움직였는지를', n: bs, ask: ['share', 'cust', 'v:seg', 'v:segb', 'v:cust', 'v:fs0', 'v:fs1', 'v:fs2'], s: line});
  add({id: 'next', who: CEO, h: '앞으로', blank: '다음 분기와 올해 전체를 어떻게 보는지를(숫자를 말하려면 공시해야 하는지 먼저 확인하고)'});
  add({id: 'close', who: IR, h: '맺는 말', s: ['이상으로 발표를 마치겠습니다. 이제 질문을 받겠습니다.']});
  return Object.assign(sayAi(t, scriptAid(J, out), LQ), {key: `${t}|${LQ}`});
}
const PL = /^(공장|모두|전체|합 ?계|계|평균|제조)$/, NOTP = /지붕|태양광|갤러리|파운드리서울|호텔|골프|전시|병원|학원|물류|운송/;
export const mark = b => `[여기에 ${b} 적어 주세요]`;
export const scriptText = (L, m) => L.map(x => `[${x.who}] ${x.h}\n${[m['p:' + x.id] ?? x.s.join(' '), m['b:' + x.id] || (x.blank ? mark(x.blank) : '')].filter(Boolean).join('\n')}`).join('\n\n');
export const talk = (L, m) => L.reduce((n, x) => n + (m['p:' + x.id] ?? x.s.join(' ')).length + (m['b:' + x.id] || '').length, 0);
