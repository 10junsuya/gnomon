// 이번 분기의 큰 일을 질문 맨 위와 대본 앞쪽이 빠짐없이 말하나. 뽑는 코드(tools/bigev.mjs)를 믿지 않고, 공시 줄(public/evx)과 재무 표를 여기서 따로 훑어 '꼭 말해야 할 일' 을 만든 뒤 나온 글에 있는지 본다.
// 그리고 큰 일의 문장마다 날짜, 금액, 비율, 이름이 그 접수번호의 공시 줄에 있는지 맞춘다.
// node tools/test_big.mjs 묶은파일 [회사코드 …]      앞서 뽑아 둔 글로 세기: OUT=dump.json node tools/test_big.mjs 묶은파일
import fs from 'fs';
const file = process.argv[2], only = process.argv.slice(3); process.argv = [process.argv[0], process.argv[1], file, '000000']; const {ctxOf, L, P, ld, evxOf} = await import('./test_ir.mjs');
const FROM = '20260701', NOW = '20261224', all = only.length ? only : Object.keys(P.co).filter(c => P.co[c][7]), old = process.env.OUT ? Object.fromEntries(JSON.parse(fs.readFileSync(process.env.OUT, 'utf8')).map(r => [r.t, r])) : null;
const DEAL = JSON.parse(fs.readFileSync(new URL('./evdeal.json', import.meta.url), 'utf8')), WQ = JSON.parse(fs.readFileSync(new URL('../public/whyq.js', import.meta.url), 'utf8').replace(/^window\.WHYQ=/, '')).co;
const num = s => +String(s).replace(/,/g, ''), raw = (e, k) => (e.raw || []).find(x => x[0] === k)?.[1] || '';
/* 글에 든 금액을 억 원으로 [값, 끝자리 폭] */
const monies = s => [...s.matchAll(/(약 )?(?<![\d,.])(?:([\d,]+)조)? ?(?:([\d,.]+)(천)?억)?(?: ?([\d,]+)(천)?만)? 원/g)].filter(m => m[2] || m[3] || m[5]).map(m => { const v = (m[2] ? num(m[2]) * 1e4 : 0) + (m[3] ? num(m[3]) * (m[4] ? 1000 : 1) : 0) + (m[5] ? num(m[5]) * (m[6] ? 1000 : 1) / 1e4 : 0); return [v, m[1] ? (v >= 1e5 ? 501 : 51) : m[5] ? .051 : v >= 1e4 && !m[3] ? .51 : /\./.test(m[3] || '') ? .051 : .51]; });
/* 꼭 말해야 할 일 [갈래, 글에 있어야 할 꼴] */
export function must(t, x) {
  const E = evxOf(t).filter(e => e.d >= FROM && !e.off && !e.sub && !(e.old && e.old < FROM)), R = E.filter(e => !e.u), M = [], q = x.q, y = x.y, eq = q.eq, put = (k, re, e) => M.push([k, re, e]), hit = f => R.find(f);
  const big = Math.max(...R.filter(e => e.ty === 'con' && e.pct >= 10 && e.amt > 0).map(e => e.pct), 0); if (big) put('큰 계약', /계약/, R.find(e => e.ty === 'con' && e.pct === big));
  const law = R.filter(e => e.ty === 'law' && e.pct >= 5 && !/취하|화해/.test(raw(e, '판결 내용')) && !/^벌금/.test(e.t) && !/경영권/.test(e.t)), dead = e => /^소송/.test(e.t) && R.some(z => /^판결/.test(z.t) && z.d >= e.d && z.who === e.who && /취하|화해|각하|기각/.test(raw(z, '판결 내용'))); const l1 = law.find(e => !dead(e)); if (l1) put('큰 소송', /소송/, l1);
  const own = hit(e => e.t === '최대주주 변경' && raw(e, '바뀐 뒤') && raw(e, '바뀌기 전').replace(/ ?外.*| ?외 .*|\s*[\d.]+%.*/g, '') !== raw(e, '바뀐 뒤').replace(/ ?外.*| ?외 .*|\s*[\d.]+%.*/g, '')); if (own) put('최대주주', /최대주주/, own);
  const guar = hit(e => e.ty === 'guar' && /^채무보증/.test(e.t) && e.pct >= 10 && (!e.end || e.end > NOW)); if (guar) put('채무보증', /보증/, guar);
  const fund = hit(e => ['paid', 'cb'].includes(e.ty) && e.amt > 0 && (e.pct >= 10 || eq > 0 && e.amt / 1e8 >= eq * .1)); if (fund) put('유상증자·사채', /유상증자|사채/, fund);
  const mg = hit(e => /^합병/.test(e.t) && !/철회/.test(e.t) && !/자회사|종속/.test(raw(e, '상대와의 관계')) && !/: ?0\.0{3}/.test(raw(e, '합병 비율'))); if (mg) put('합병', /합치기로|합병|합칠|합쳤/, mg); const sp = hit(e => /^회사 분할/.test(e.t)); if (sp) put('분할', /나누기로|분할|떼어|나눌/, sp);
  const cut = hit(e => e.ty === 'end' && e.pct >= 10); if (cut) put('계약 해지', /해지/, cut); const st = hit(e => /^영업정지/.test(e.t) && e.pct >= 10); if (st) put('영업정지', /영업정지|그만둔다/, st);
  const fr = E.find(e => /^횡령·배임 (혐의 발생|사실 확인)/.test(e.t) && !(e.u && e.old)); if (fr) put('횡령·배임', /횡령|배임/, fr);
  const F = (a, b) => a != null && b != null && a < 0 !== b < 0 && Math.max(Math.abs(a), Math.abs(b)) >= 5 && Math.min(Math.abs(a), Math.abs(b)) >= .1; if (F(q.op, y.op)) put('영업 흑자·적자', /영업손실.*영업이익|영업이익.*영업손실|영업손익.*이었는데|순이익.*순손실|순손실.*순이익/, null); else if (F(q.ni, y.ni)) put('순이익 흑자·적자', /순손실.*순이익|순이익.*순손실|순손익.*이었는데/, null);
  /* 나뉘거나 합쳐진 일, 매출과 이익이 크게 준 것, 과징금 */
  const sv = (P.spl?.[t] || []).find(e => e.eff && !(e.k === 'sell' && P.was?.[t]) && e.d >= '20251001' && e.d <= '20260930'); if (sv) put('나뉨·합침', /떼어|합쳤|넘겼|사 왔|빠졌|갈라져/, null);
  const fell = (a, b, r) => a > 0 && b > 0 && a <= b * r && b - a >= 20, bk = !(q.rev > 0) || /은행|증권|보험|투자|리츠|금융/.test(P.co[t][2] + L.vsNear(P, t, 1).n); if (!sv && !bk && fell(q.rev, y.rev, .7)) put('매출 급감', /매출(?:[^.]|\.\d)*(줄었|줄어)/, null); if (!sv && !bk && fell(q.op, y.op, .6)) put('영업이익 급감', /영업이익(?:[^.]|\.\d)*(줄었|내렸|작아졌)/, null); if (!bk && fell(q.ni, y.ni, .55) && q.op != null && !(q.op <= y.op * .65) && !(q.op < 0 !== y.op < 0)) put('순이익 급감', /순이익(?:[^.]|\.\d)*(줄었|줄인|줄어)/, null);
  if (globalThis.WHYQ?.co?.[t]?.f) put('과징금', /과징금/, null);
  const v = globalThis.BIGEV?.co?.[t]?.v; if (v) put('큰 고객 몫', /고객|에서 나왔습니다/, null); for (const s of L.ask.statesOf(t)) if (s.live && !(s.k === 'halt' && L.ask.statesOf(t).some(z => z.k === 'list')) && !(s.k === 'dish' && L.ask.statesOf(t).some(z => z.k === 'miss'))) put('회사 처지', new RegExp({reorg: '회생', list: '상장폐지|상장적격성|심사', audit: '의견', halt: '거래', mgmt: '관리종목', warn: '관리종목', miss: '원금|이자', bank: '채권단', broke: '파산', dish: '부도'}[s.k] || '.'), null);
  return M;
}
const miss = {q: {}, s: {}}, sum = {}, bad = [], lost = []; let n = 0, nb = 0, zero = 0, z0 = 0;
for (const t of all) {
  const x = ctxOf(t); for (const [d, g] of [['ask', 'PROASK'], ['jb', 'PROJB'], ['whyai', 'WHYAI9'], ['askai', 'PROASKAI']]) ld(d, g, t); let Q, S;
  if (old) { Q = old[t]?.q || []; S = old[t]?.s || []; } else { Q = L.askList({P, t, D: x.D, f: x.f || {}, C: null, LQ: '2026Q3'}); S = L.script({P, t, D: x.D, f: x.f || {}, LQ: '2026Q3', J: L.jbOf(t, '2026Q3')}); }
  if (!Q.length) z0++; if (!Q.filter(q => q.sec !== 'usual').length) zero++;
  /* 질문은 상황과 큰 일 묶음(옛 글은 앞 셋), 대본은 재고와 외상 앞까지 */
  const T = (old && !Q.some(q => q.sec === 'big') ? Q.slice(0, 3) : Q.filter(q => ['state', 'big'].includes(q.sec))).map(q => q.q).join(' '), cutAt = S.findIndex(z => z.id === 'stock' || z.id === 'cash'), H = S.slice(0, cutAt < 0 ? S.length : cutAt).flatMap(z => z.s).join(' ');
  for (const [k, re, e] of must(t, x)) { n++; sum[k] = (sum[k] || 0) + 1; if (!re.test(T) && !(k === '매출 급감' && Q.some(q => q.chk && re.test(q.q)))) { miss.q[k] = (miss.q[k] || 0) + 1; lost.push(['질문', t, k, e?.t || '', e?.d || '']); } if (S.length && !re.test(H)) { miss.s[k] = (miss.s[k] || 0) + 1; lost.push(['대본', t, k, e?.t || '', e?.d || '']); } }
  if (old) continue;
  /* 문장마다 공시 줄과 맞추기 */
  const ev = evxOf(t), dates = s => [...s.matchAll(/^(?:(\d{4})년 )?(\d+)월 (\d+)일 /g)].map(m => `${m[1] || 2026}${m[2].padStart(2, '0')}${m[3].padStart(2, '0')}`)[0], one = (fact, where) => {
    const d = dates(fact), D = ev.filter(e => e.d === d || e.old === d || e.no?.startsWith(d) || e.no0?.startsWith(d)), W = ev.filter(e => e.d >= FROM && ['paid', 'cb'].includes(e.ty) && !e.sub && !e.off && !e.u && !e.old && e.amt), pool = [...D.flatMap(e => [e.amt, num(raw(e, '거둬들인 금액').replace(/\D/g, '') || 0), ...(DEAL[e.no]?.f ? [DEAL[e.no].f[5], DEAL[e.no].f[3]].map(v => Math.abs(v || 0) * 1e8) : [])]), W.reduce((s, e) => s + e.amt, 0)].filter(Boolean).map(v => v / 1e8); nb++;
    if (!D.length) return bad.push([t, where, '그날의 공시가 없음: ' + fact]); if (/undefined|NaN|null|…|[○*]|\(\s*\)| {2}/.test(fact)) bad.push([t, where, '읽을 수 없는 글자: ' + fact]);
    for (const [v, w] of monies(fact)) if (!pool.some(p => Math.abs(p - v) <= w + .001)) bad.push([t, where, `금액 ${v}: ${fact}`]);
    const yr = x.S('rev'); for (const m of fact.matchAll(/([\d,.]+)%/g)) if (!D.some(e => Math.abs((e.pct || -9) - num(m[1])) <= .0501 || (e.raw || []).some(r => (r[1].match(/[\d.]+(?=%)/g) || []).some(z => Math.abs(z - num(m[1])) <= .0501)) || e.sub && e.amt && [x.q.eq, yr].some(b => b > 0 && Math.abs(e.amt / 1e6 / b - num(m[1])) <= .06))) bad.push([t, where, `비율 ${m[1]}: ${fact}`]); };
  for (const q of Q.filter(q => q.id.startsWith('b:') && !['b:cust', 'b:fine', 'b:aid'].includes(q.id))) { one(q.q.replace(/[^.?]*\?/g, '').trim(), '질문'); if (!q.q.endsWith('?')) bad.push([t, '질문', '물음으로 끝나지 않음: ' + q.q]); }
  const B = S.find(z => z.id === 'big'); if (B) B.s.slice(1).join(' ').replace(/(?<=^|다\. )[^.]*에 빌려준 돈 .*?공시는 .*?나왔습니다\. ?/, '').split(/(?<=다\.) (?=(?:\d{4}년 )?\d+월 \d+일 )/).filter(f => dates(f)).forEach(f => one(f, '대본'));
  /* 나뉘거나 합쳐진 회사에는 '언제 돌아옵니까' 를 묻지 않는다 */
  if ((P.spl?.[t] || []).some(e => e.eff && !(e.k === 'sell' && P.was?.[t]) && e.d >= '20251001' && e.d <= '20260930' && !(e.a && e.a < x.S('rev') * .03)) && !P.was?.[t]) for (const q of Q) if (/줄어든 매출은 언제|줄어든 자리를 채울/.test(q.q)) bad.push([t, '떼어 낸 회사에 ' + q.q]);
  for (const q of Q.filter(q => q.id === 'b:aid')) { nb++; const e = globalThis.BIGEV.co[t].e.find(e => e.k === 'aid'), has = v => ev.some(z => z.ty === 'guar' && z.amt && Math.abs(z.amt / 1e8 - v) < .02 && z.end > NOW); if (!has(e.l) || !has(e.g) || Math.abs(e.l + e.g - e.a) > .05 || Math.abs(e.a / x.q.eq * 100 - e.p) > .06) bad.push([t, 'aid', q.q]); }
  for (const q of Q.filter(q => q.id === 'b:cust' && /고객 \d+곳에서/.test(q.q))) { nb++; const g = globalThis.BIGEV.co[t].g, m = monies(q.q), T = x.f?.top?.r || WQ[t].c, all3 = x.f?.top?.r ? null : T.reduce((s, z) => s + z[1], 0); if (Math.abs(m[0][0] - g[1]) > m[0][1] + .06 || !(T.some(r => Math.abs(r[1] - g[1]) < .06) || all3 && Math.abs(all3 - g[1]) < .1 || Math.abs(T.map(r => r[1]).sort((a, b) => b - a).slice(0, 2).reduce((s, v) => s + v, 0) - g[1]) < .2)) bad.push([t, '고객 여럿', q.q]); }
  for (const q of Q.filter(q => q.id === 'b:cust' && !/고객 \d+곳에서/.test(q.q))) { const c = globalThis.BIGEV.co[t], r = c.v || c.c, y = x.f?.top?.r ? x.f.top.r.find(z => z[0] === r[0]) : (z => z && [z[0], z[1], z[2], z[5]])(WQ[t].c.find(z => Math.abs(z[1] - r[1]) < .01)), dg = z => String(z).replace(/\D/g, ''); nb++; const m = monies(q.q); if (!y || Math.abs(m[0][0] - y[1]) > m[0][1] + .06 || !q.q.includes(`${y[2].toFixed(1)}%`) || r[3] != null && !y[3].split('|').some(z => { const v = num(z.trim()), k = Math.log10(v / r[3]); return v > 0 && Math.abs(k - Math.round(k)) < .01; })) bad.push([t, '큰 고객', q.q]); }
}
const S = o => Object.values(o).reduce((s, v) => s + v, 0); console.log(`${old ? '앞서 뽑은 글' : '지금'}: 회사 ${all.length}곳, 꼭 말해야 할 일 ${n}건, 질문이 놓침 ${S(miss.q)}, 대본이 놓침 ${S(miss.s)}, 질문 0개 ${z0}곳(업종에서 늘 묻는 것 빼면 ${zero}곳)${old ? '' : `, 공시와 맞춰 본 글 ${nb}개, 틀림 ${bad.length}`}`);
if (old || process.env.SHOW || S(miss.q) + S(miss.s)) { console.log('  있는 것', sum); console.log('  질문이 놓친 것', miss.q); console.log('  대본이 놓친 것', miss.s); if (!old) lost.slice(0, +process.env.N || 30).forEach(b => console.log('  놓침', b.join(' | '))); } bad.slice(0, 40).forEach(b => console.log('  틀림', b.join(' | '))); if (!old && (bad.length || S(miss.q) + S(miss.s))) process.exitCode = 1;
