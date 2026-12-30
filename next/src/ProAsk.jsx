// Pro 실적 발표 준비, 예상 질문. 가운데는 질문, 오른쪽은 그 질문이 나온 숫자와 원문, 답 메모
import {useEffect, useState} from 'react';
import {asks, cashFix, usual, evOf, words, won9} from './proask';
import {talk} from './proscript';
import {Spark} from './ProSumx';
import {FactSide, Quote, File, won} from './ProFact';
import {GenSumSide} from './ProSumGen';
import {SumSide} from './ProSum';
import {vsNear} from './ProVs';
import {again} from './proprev';
import {ASKED} from './askidx';
import {AiBox, aiList} from './ProAi';
import {aiUrl, ready, apart} from './proai';
import {AIQ} from './askaiidx';
import {jbOf} from './projb';
import {stale4} from './prowas';
import {whenOf} from './prowhen';
import {useJb, Told, Before} from './ProJb';
import {useStore, save} from './prostore';
import {headOf} from './proaskhead';
import {follow} from './proafter';
import {picksOf, usePicks} from './propick';
import {SaveWarn, Carry} from './ProKeep';
import {fyFix} from './profycal';
import {whyOf} from './proai9';
import {bmAsks} from './bigcash';
import {stakeAsk} from './stake';
import {monthFix} from './dealfix';
import './proask.css';

const KEY = 'gnomon-ask', OLD = 'q:old', Q3 = '2026Q3'; let NOTE = {}, PUT = null;
/* 스크립트 자료 하나를 부르고, 오면 다시 그리게 한다 */
const pull = (dir, box, t, done) => { if (window[box]?.[t]) return; const s = document.createElement('script'); s.src = `./${dir}/${t}.js`; s.onload = s.onerror = done; document.head.append(s); };
export function useMemoNote(t) {
  const m = NOTE = useStore(KEY), [, tick] = useState(0), c = t.split('|')[0], k = t.includes('|') ? t : `${t}|${Q3}`, old = !!(m[k]?.[OLD] || m[`${c}|${Q3}`]?.[OLD]); useJb(c);
  useEffect(() => { let on = true; const done = () => on && tick(n => n + 1); for (const [k, v] of [['BELOW', './below.js'], ['ASKFIT', './askfit.js'], ['BIGEV', './bigev.js'], ['WHYQ', './whyq.js'], ['INSIDE', './inside.js']]) if (!window[k]) { const s = document.createElement('script'); s.src = v; s.onload = done; document.head.append(s); } pull('bm', 'PROBM', c, done); if (AIQ.has(c)) pull('askai', 'PROASKAI', c, done); if (ASKED.has(c)) { pull('ask', 'PROASK', c, done); if (old) pull('asktxt', 'PROASKT', c, done); } if (old && !window.PROBACK) { const s = document.createElement('script'); s.src = './askback.js'; s.onload = done; document.head.append(s); } return () => { on = false; }; }, [c, old]);
  const put = (id, v) => save(KEY, o => { const n = {...o, [k]: {...o[k], [id]: v}}; if (v == null || (v === '' && !id.startsWith('p:') && id !== OLD)) delete n[k][id]; if (!Object.keys(n[k]).length) delete n[k]; return n; });
  PUT = put; return [m[k] || {}, put];
}
/* '0.0%에서 0.0%로'처럼 같은 값끼리 견준 질문은 묻지 않는다 */
const SAME = /(?:^|[^\d.,조억])((?:\d[\d,.]*(?:조 ?)?)+(?:억 원|%|일|만 원|조 원))에서 \1(?:으로|로)/;
/* 순이익을 가장 크게 바꾼 것을 묻는 질문은, 같은 까닭의 이름을 말한 AI 질문이 있을 때만 이미 물은 것으로 친다(동원산업: 자회사 순이익을 말한 질문은 다른 질문이다) */
const sameWhy = (x, y) => /1년 전[^.]{0,30}순(?:이익|손실)|순(?:이익|손실)[은이] 1년 전/.test(y.q) && ((/환율/.test(x.tt || '') ? /환율/ : /투자한 회사들/.test(x.tt || '') ? /지분법|투자한 회사/ : /세금/.test(x.q) ? /세금/ : /$^/).test(y.q) || (x.tt || '').match(/[\d,.]+억/)?.[0] && y.q.includes((x.tt || '').match(/[\d,.]+억/)[0]));
/* 규칙이 뽑은 큰 일 x 를 AI 질문 y 가 이미 물었나: 같은 상대 이름이나 같은 금액, 또는 같은 뒤집힘 */
const asked = (x, y) => { if (/^ni(top|big|gap)$/.test(x.id)) return !!sameWhy(x, y); const f = x.q.replace(/[^.?]*\?/g, ''), g = y.q.replace(/[^.?]*\?/g, ''); if (x.id === 'split') return false; if (x.nm) return x.nm.some(n => y.q.includes(n)); if (x.id === 'b:fine') return /과징금/.test(y.q); if (x.id === 'b:cust') return /고객.{0,6}한 ?곳|한 고객/.test(g); if (x.id.startsWith('b:')) { const A = f.match(/[\d,]+(?:조 [\d,]+)?억(?= 원)/g) || []; const w = {fund: /사채|증자/, guar: /보증/, aid: /보증|빌려/, con: /계약|주문|수주/, law: /소송/, verd: /소송|판결/, cut: /해지/, ma: /사기로|사들|인수|취득/, sell: /팔|처분|매각/}[x.id.slice(2)]; return (!w || w.test(y.q)) && A.some(n => n.length > 3 && g.includes(n)); } return x.sp === 'ni' ? (/순손실/.test(x.q) ? /순손실/.test(g) && /순이익/.test(g) : /순이익/.test(g)) && /1년 전/.test(g) : /영업손실|영업이익이? [^.]*(에서|이었)/.test(g) && /1년 전/.test(g) && !/부문|사업|1~9월/.test(g); };
/* 앞 문장이 똑같은 질문이 둘이면 하나로 줄이고, 뒤의 물음은 '이어서 나올 질문' 으로 옮긴다 */
const fold = (L, first = []) => { const seen = new Map(), out = [], said = new Set(first.flatMap(x => x.q.split(/(?<=[.?]) /).filter(q => !q.endsWith('?')))); for (const x of L) { const P = x.q.split(/(?<=[.?]) /), head = P.filter(z => !z.endsWith('?')).join(' '), z = head.length > 20 && seen.get(head); if (z && !x.pg) { z.n = [...(z.n || []), P.filter(q => q.endsWith('?')).join(' ')]; continue; } /* 앞에서 이미 말한 문장으로 시작하면 그 문장은 되풀이하지 않는다 */
  let F = P.filter(q => !q.endsWith('?')); const n0 = F.length; while (!x.pg && !x.txt && F.length > 1 && said.has(F[0]) && !(/^(그|최근 |이 |이는|같은|여기|앞|회사는|공급은|매출은|영업이익은|원가는)/.test(F[1]) && !(!/부문|사업/.test(F[0]) && /^(그런데 |매출은|영업이익은)/.test(F[1])))) F = F.slice(1); if (F.length < n0) F[0] = F[0].replace(/^그런데 /, '').replace(/^(매출은|영업이익은) (?=[\d,조 .]+억? ?원(?:에서|이었|이던|보다))/, '$1 1년 전 '); P.filter(q => !q.endsWith('?')).forEach(q => said.add(q)); const c = {...x, ...(F.length < n0 ? {q: [...F, ...P.slice(n0)].join(' ')} : {})}; if (head.length > 20) seen.set(head, c); out.push(c); } return out; };
const BANKQ = /은행|증권|보험/;   // 금융회사에는 제품이나 고객을 묻지 않는다
export function askList({P, t, D, f, C, LQ}) {
  const A = evOf(t, LQ), text = NOTE[`${t}|${LQ}`]?.[OLD] ?? NOTE[`${t}|${Q3}`]?.[OLD] ?? '', p = text ? again({text, P, t, D, f, A: LQ === '2026Q3' ? A : null, X: window.PROASKT?.[t], LQ}) : [], a = asks({P, t, D, f, LQ, A, J: jbOf(t, LQ)}), s = (C?.inv?.sec || []).filter(x => x.a).map((x, i) => ({id: `s${i}`, sec: 'page', q: monthFix(t, x.h), a: monthFix(t, x.a, 1), i}));
  const ctx = {P, t, D, f, A, LQ}, ai = aiList(ctx, `${t}|${LQ}`), r = LQ === Q3 ? ready(t, D[LQ], D, P) : [], held = s.map(x => x.q).join('\n'), st = a.filter(x => x.sec === 'state'), a1 = a.filter(x => x.sec !== 'state' && x.sec !== 'big' && !PAGE.some(([k, re]) => x.k === k && re.test(held))), own = apart(a1, r), near = vsNear(P, t, 1).n, u = usual([...(r.length ? own : a), ...r], words(near, f, D[LQ], t), t).map(x => ({...x, sec: 'usual'}));
  /* 노몬이 답을 써 둔 일을 AI 도 물었으면 한 질문으로: 질문에 답을 붙이고 아래 묶음에서는 뺀다 */
  /* 큰 일을 AI 가 이미 물었으면 그 질문을 맨 위로 올리고, 아니면 규칙이 뽑은 것을 맨 위에 둔다 */
  const up = new Set(), BG = a.filter(x => x.sec === 'big').map(x => { const z = r.find(y => !up.has(y) && asked(x, y)); if (!z) return x; up.add(z); return x.id === 'b:fine' && !/과징금[^.]{0,20}억/.test(z.q) ? x : {...z, sec: 'big'}; }), BM = LQ === Q3 && P.co[t][4] === '12' && !P.fy?.[t] ? [...bmAsks(t, P.co[t][2], v => `${won(v)} 원`, [...BG, ...r].flatMap(x => won9(x.q))), ...[LQ === Q3 && stakeAsk(t, v => `${won(v)} 원`)].filter(Boolean)] : [];
  const met = new Set(), R = fold(r.filter(x => !up.has(x)), BG).map(x => { const z = x.pg && s.find(y => y.q === x.pg && !met.has(y)); if (!z) return x; met.add(z); return {...x, a: z.a, i: z.i}; }), S = s.filter(x => !met.has(x));
  const old4 = x => LQ === Q3 && (stale4(P, t, x.q) || x.ev?.some(e => stale4(P, t, e[0])));   // 표가 비운 최근 1년 값을 말하는 질문은 뺀다
  return Object.assign([...st, ...fold([...BG.slice(0, 2), ...BM, ...BG.slice(2)]).filter(x => !SAME.test(x.q)), ...p, ...[...ai, ...R, ...own, ...S].filter(x => !old4(x) && !SAME.test(x.q)), ...u].map(x => (LQ === Q3 && x.sec !== 'page' && D[LQ] ? cashFix(x, t, D[LQ]) : x)).map(x => follow(x, t)).map(x => (BANKQ.test(P.co[t][2]) && /늘어난 매출은 어느 제품이나 고객에서/.test(x.q) ? {...x, q: x.q.replace('늘어난 매출은 어느 제품이나 고객에서', '늘어난 영업수익은 어느 사업에서')} : x)).map(x => (P.co[t][4] === '12' || x.sec === 'page' ? x : {...x, q: fyFix(P, t, x.q)})), {old: text, read: ASKED.has(t), hid: r.length > 0 && a1.some(x => x.sec === 'gap'), key: `${t}|${LQ}`, ctx});
}
/* 손으로 쓴 답이 이미 있는 일은 규칙 질문으로 다시 묻지 않는다 */
const PAGE = [['cash', /현금.{0,14}(안|못|왜|적)|왜.{0,14}현금/], ['rate', /가동률|공장이? ?(꽉|다 ?찼|놀)/], ['cust', /고객 ?한 ?곳|큰 고객/], ['invd', /재고.{0,10}(왜|쌓|늘)/], ['ni', /순이익.{0,14}(왜|적|많|다르)|순(이익|손실).{0,24}환율이/]];
const SEC = [['state', '회사 상황부터 묻는 질문'], ['big', '이번 분기의 큰 일'], ['prev', '지난 분기에 받은 질문'], ['ai', 'AI가 새로 쓴 질문'], ['floor', '발표장에서 나올 질문'], ['gap', '보고서에서 어긋난 곳'], ['page', '노몬이 답을 찾아 둔 것'], ['usual', '업종에서 늘 묻는 것']], NOTES = {big: '공시와 숫자에서 이번 분기에 가장 크게 바뀐 것만 뽑았어요. 투자자가 먼저 물을 만한 일이에요.', state: '공시와 분기보고서에 적힌 회사의 지금 상황이에요. 발표장에서 맨 먼저 나올 수 있어요.', ai: '숫자와 방향, 이름은 검사했지만 묻는 뜻이 이상할 수 있어요. 읽어 보고 고르세요.', usual: '이 회사 숫자에서 나온 것이 아니에요. 같은 업종에서 늘 묻는 말 가운데 이 회사 보고서에 있는 일만 남겼어요.', gap: '분기보고서와 공시를 서로 견줘 보고 눈에 걸린 곳이에요. 질문마다 원문을 열어 볼 수 있어요.', prev: '무엇의 숫자인지 분명한 것만 이번 것으로 바꿨어요. 못 찾은 것은 그대로 두고 그렇다고 적었어요.'};

export const MineBar = ({on, flip}) => <p className="mb">{on ? '내가 넣은 2026년 4분기 숫자로 만들었어요.' : '공시된 2026년 3분기 숫자로 만들었어요.'}<button type="button" onClick={flip}>{on ? '공시된 3분기로 보기' : '내 4분기 숫자로 보기'}</button></p>;
/* 지난 분기 질문을 붙여 넣는 칸 */
function OldBox({v, set}) {
  const [on, open] = useState(false), [w, put] = useState(v); useEffect(() => { put(v); }, [v]);
  if (!on) return <p className="mb">{v ? '지난 분기에 받은 질문을 이번 숫자로 바꿔 봤어요.' : '지난 분기에 받은 질문을 넣으면 이번 숫자로 바꿔 보여 드려요.'}<button type="button" onClick={() => open(true)}>{v ? '질문 고치기' : '질문 붙여 넣기'}</button>{v && <button type="button" onClick={() => set(null)}>지우기</button>}</p>;
  return <form className="obx" onSubmit={e => { e.preventDefault(); set(w.trim() ? w : null); open(false); }}><label htmlFor="obx">지난 분기에 받은 질문</label><textarea id="obx" autoFocus rows={6} value={w} onChange={e => put(e.target.value)} placeholder={'한 줄에 하나씩 붙여 넣으세요\n예: 가동률은 언제 회복됩니까?'} /><div><button type="submit">이번 숫자로 바꾸기</button><button type="button" onClick={() => { put(v); open(false); }}>그만두기</button><span>이 브라우저에만 저장되고 밖으로 나가지 않아요.</span></div></form>;
}
/* 고른 질문은 번호만 남긴다. AI 질문은 자료를 다시 만들면 같은 번호가 다른 질문이 되니 공시로 만든 글의 짧은 표시를 붙이고, 내가 붙여 넣은 질문과 내 숫자로 만든 질문은 글자 수만 붙인다 */
const sumOf = s => { let h = 7; for (const c of s.replace(/[^가-힣]/g, '')) h = h * 31 + c.charCodeAt(0) | 0; return (h >>> 0).toString(36); }, PICKED = '고른 것';
export const pid = x => (/^p\d/.test(x.id) ? `${x.id}~${x.q.length}` : /^(am:|s\d|u\d)/.test(x.id) ? `${x.id}~${sumOf(x.q)}` : x.id);
export const picked = L => { const a = picksOf(L.key); return L.filter(x => a.includes(pid(x))); };
const usePick = L => { const [a, flip, clear] = usePicks(L.key); return [x => a.includes(pid(x)), x => flip(pid(x)), clear, L.filter(x => a.includes(pid(x)))]; };
/* 들고 나갈 글: 질문 그대로, 숫자, 원문 주소 */
export const pickText = (L, name) => [name ? `${name}에 물을 것` : '', ...L.map((x, i) => { const n = (x.ev || []).slice(0, 4).map(([l, a, b]) => `${l} ${a}${b ? ` (이전 ${b})` : ''}`), no = [...new Set([x.txt?.n, ...(x.docs || []).map(d => d[1])].filter(z => /^\d{14}$/.test(z || '')))].slice(0, 2); return [`${i + 1}. ${x.q}`, n.length ? `   숫자: ${n.join(', ')}` : '', ...no.map(z => `   원문: https://dart.fss.or.kr/dsaf001/main.do?rcpNo=${z}`)].filter(Boolean).join('\n'); })].filter(Boolean).join('\n\n');
function PickBar({P, clear, name}) {
  const [ok, setOk] = useState(''); useEffect(() => { setOk(''); }, [P.length]);
  const copy = async () => { try { await navigator.clipboard.writeText(pickText(P, name)); setOk('복사했어요'); } catch { setOk('복사하지 못했어요. 엑셀로 받아 주세요'); } };
  return P.length ? <p className="mb pkb" role="status"><b>고른 질문 {P.length}개</b><button type="button" onClick={copy}>고른 것 복사하기</button><button type="button" onClick={clear}>모두 빼기</button><span>{ok || '엑셀로 받아도 고른 것만 들어가요'}</span></p> : <p className="mb pkb"><span>물을 것을 고르면 고른 것만 복사하거나 엑셀로 받을 수 있어요.</span></p>;
}
const PickBtn = ({on, flip, q}) => <button type="button" className="pk" aria-pressed={on} aria-label={`${on ? '빼기' : '고르기'}: ${q}`} onClick={flip}>{on ? '골랐어요' : '고르기'}</button>;
export function AskMid({L, sel, setSel, memo, setMemo = PUT, who, bar}) {
  const on = L.some(x => x.id === sel) ? sel : L[0]?.id, [isP, flipP, clearP, PK] = usePick(L), [full, setFull] = useState(false), show = L.filter(x => (who === PICKED ? isP(x) : !who || x.who === who)), nm = L.ctx?.P?.co?.[L.key.split('|')[0]]?.[0];
  /* 중요한 차례로 여섯 개만 먼저 보인다. 고른 것, 지금 보는 것, 답을 적은 것, 내가 붙여 넣은 것은 늘 보인다 */
  const rank = SEC.flatMap(([k]) => show.filter(x => x.sec === k)), hide = new Set(full || who || rank.length <= 7 ? [] : rank.slice(6).filter(x => x.sec !== 'prev' && x.id !== sel && !isP(x) && !memo?.[x.id]).map(x => x.id));
  const none = !who && !L.some(x => x.sec !== 'usual' && x.sec !== 'prev'), dq = L.ctx?.D?.[L.ctx.LQ]; return <div className="ak"><SaveWarn />{bar}<Carry k={L.key} />{L.length > 0 && <PickBar P={PK} clear={clearP} name={nm} />}{who === PICKED && !PK.length && <p className="akx akn1">고른 질문이 없어요.</p>}{none && <p className="akx akn1">{dq && (dq.rev != null || dq.op != null || dq.ni != null) ? '숫자와 공시를 봤는데, 따로 물을 만큼 크게 달라진 것을 찾지 못했어요. 질문을 억지로 채우지 않았어요.' : '받은 자료에 이 회사의 이번 분기 숫자가 없어서 질문을 만들지 못했어요. 보고서 원문은 공시에서 볼 수 있어요.'}</p>}{setMemo && <OldBox key={L.key} v={L.old || ''} set={v => setMemo(OLD, v ?? (L.key.endsWith('2026Q3') ? null : ''))} />}{setMemo && L.ctx && aiUrl() && <AiBox key={`ai${L.key}`} ctx={L.ctx} k={L.key} bump={v => setMemo('q:ai', v)} />}{L.some(x => x.sec === 'floor' || x.sec === 'gap') && <p className="akx akn1">{L.some(x => x.chk) ? '‘AI가 확인’이 붙은 질문은 AI가 만들고 다시 읽어 봤어요. 사람이 확인한 것은 아니에요. 나머지는 자동으로 만든 질문이에요.' : '자동으로 만든 질문이에요. 이 회사와 안 맞는 것이 섞여 있을 수 있어요.'}</p>}{SEC.map(([k, h]) => { const all = show.filter(x => x.sec === k), a = all.filter(x => !hide.has(x.id)); if (!a.length && all.length) return null; if (!a.length) return k === 'gap' && !who && L.read && !L.hid ? <section key={k}><h2>{h}</h2><p className="akx">분기보고서와 공시를 봤는데 따로 걸린 곳이 없어요.</p></section> : null; return <section key={k}><h2>{h} <small>{all.length}개{a.length < all.length ? ` 가운데 ${a.length}개` : ''}</small></h2>{(NOTES[k] || (k === 'floor' && !L.read)) && <p className="akx">{(k === 'gap' && a.some(x => x.id.startsWith('am:')) ? '숫자끼리 서로 어긋나거나, 계약과 공시가 바뀐 곳이에요.' : NOTES[k]) || '이 회사는 분기보고서에서 세부 항목을 자동으로 읽어 내지 못해, 재무 숫자와 공시로만 만들었어요.'}</p>}<ol>{a.map(x => { const h = headOf(x), F = [h.f, h.more].filter(Boolean).join(' '); return <li key={x.id} className="ql"><PickBtn on={isP(x)} flip={() => flipP(x)} q={h.a} /><button type="button" className="qm" aria-pressed={on === x.id} onClick={() => setSel(x.id)}>{h.front ? <><b className="aq">{h.a}</b>{F && <span className="af">{F}</span>}</> : <><span className="af">{h.f}</span><b className="aq">{h.a}</b>{h.more && <span className="af">{h.more}</span>}</>}{x.sec === 'prev' && <span className="ae"><span className="wr">{x.none ? '이번 숫자를 찾지 못했어요. 질문은 그대로 뒀어요.' : x.turn ? '이번에는 반대로 움직였어요. 이 질문은 그대로는 맞지 않아요.' : x.kept ? `바꿀 숫자는 없지만 보고서에 “${x.txt.hit}” 문장이 있어요.` : `지난번: ${x.old}`}{x.left?.length > 0 && ` ${x.left.join(', ')} 부분은 이번 것을 찾지 못해 그대로예요.`}</span></span>}{x.ev?.length > 0 && !(x.sec === 'prev' && x.none) && <span className="ae">{x.ev.slice(0, 3).map(([l, v, w]) => <span key={l}>{l} <b>{v}</b>{w && `, 이전 ${w}`}</span>)}</span>}{x.id.startsWith('am:') && L.ctx && (w => w && <span className="ae"><span className="wr">{w}.</span></span>)(whenOf(x, L.ctx.D))}{x.a && <span className="ae">{x.sec !== 'page' && '노몬이 찾은 답: '}{x.a}</span>}<span className="aw">{x.who || ''}{x.chk && <small className="ack">AI가 확인</small>}{memo[x.id] && <em>답 적음</em>}</span></button></li>; })}</ol></section>; })}{(hide.size > 0 || full && !who && rank.length > 7) && <p className="mb mrq"><button type="button" onClick={() => setFull(!full)}>{full ? '중요한 것만 보기' : `덜 중요한 질문 ${hide.size}개 더 보기`}</button></p>}</div>;
}

export function AskLeft({L, who, setWho, memo}) {
  const PK = usePick(L)[3], W = ['재무 책임자', '대표', '사업 책임자'], done = L.filter(x => memo[x.id]).length;
  return <section className="pl akl"><h3>답할 사람<small>{done ? `${done}개 적음` : ''}</small></h3><ul><li><button type="button" aria-pressed={!who} onClick={() => setWho('')}>모두<small>{L.length}</small></button></li>{W.map(w => <li key={w}><button type="button" aria-pressed={who === w} onClick={() => setWho(w)}>{w}<small>{L.filter(x => x.who === w).length}</small></button></li>)}<li><button type="button" aria-pressed={who === PICKED} onClick={() => setWho(PICKED)}>{PICKED}<small>{PK.length}</small></button></li></ul></section>;
}

export function AskSide({L, sel, D, Q, f, c, ch, memo, setMemo, toNum, go, see}) {
  const x = L.find(z => z.id === sel) || L[0]; if (!x) return null; const v = memo[x.id] || '', lines = (x.docs && x.src || []).filter(z => z[2]), dart = no => `https://dart.fss.or.kr/dsaf001/main.do?rcpNo=${no}`;
  const rep9 = (globalThis.PROJB?.[L.key?.split('|')[0]]?.q === L.key?.split('|')[1] && globalThis.PROJB[L.key.split('|')[0]].niw?.n) || (L.key?.endsWith('2026Q3') && globalThis.BELOW?.co?.[L.key.split('|')[0]]?.no) || L.ctx?.f?.now?.no; const Src = () => (!x.docs && !x.quote && !x.txt && x.sec !== 'usual' && x.sec !== 'page' && /^\d{14}$/.test(rep9 || '') ? <div className="tsrc"><h3>원문</h3><div className="asr"><a href={dart(rep9)} target="_blank" rel="noopener noreferrer">분기보고서 (2026.09) 열기</a></div></div> : x.docs ? (!lines.length && !x.txt ? (x.docs.some(d => /^\d{14}$/.test(d[1])) ? <div className="tsrc"><h3>원문</h3>{x.docs.filter(d => /^\d{14}$/.test(d[1])).map(d => <div className="asr" key={d[1]}><a href={dart(d[1])} target="_blank" rel="noopener noreferrer">{d[0]} 열기</a></div>)}</div> : null) : <div className="tsrc"><h3>원문</h3>{x.txt && <div className="asr"><p>{x.txt.t}</p><a href={dart(x.txt.n)} target="_blank" rel="noopener noreferrer">분기보고서 열기</a>{x.txt.new && <small>지난 사업보고서에는 없던 문장이에요</small>}</div>}{lines.map(([d, , r], i) => <div className="asr" key={i}><p>{r.split('|').map(z => z.trim()).filter(Boolean).join(' , ').replace(/ , /g, ' · ')}</p>{r.split('|').filter(z => /^[\s\d,.()%−-]+$/.test(z) && /\d/.test(z)).length > 2 && <small>보고서 표의 한 줄이에요. 칸의 이름은 아래 원문에서 볼 수 있어요.</small>}<a href={dart(x.docs[d][1])} target="_blank" rel="noopener noreferrer">{x.docs[d][0]} 열기</a></div>)}</div>) : x.quote ? <div className="tsrc"><h3>원문</h3><Quote q={x.quote} hit={x.hit} /><File f={f} /></div> : !x.src ? null : x.src[0] === 'm' || x.src[0] === 'b' ? <FactSide f={f} sel={{k: x.src[0], i: x.src[1]}} go={see} /> : <GenSumSide c={null} f={f} ch={ch} sel={x.src[0] + x.src[1]} toNum={toNum} go={go} see={see} />);
  return <><div className="tsrc aks">{x.sec !== 'page' && <p className="akq">{x.q}</p>}{x.sec === 'prev' && !x.kept && <><h3>지난번 질문</h3><p className="akx0">{x.old}</p></>}
    {x.why && <><h3>왜 묻나</h3><p className="akx0">{x.why}</p></>}{x.ev?.length > 0 && <><h3>질문이 나온 숫자</h3><table><tbody>{x.ev.map(([l, a, b, k]) => <tr key={l}><th scope="row">{k ? <button type="button" onClick={() => toNum(k)}>{l}</button> : l}</th><td>{b}</td><td><b>{a}</b></td></tr>)}</tbody></table></>}
    {x.sp && <div className="akp"><Spark v={Q.slice(-12).map(q => D[q]?.[x.sp] ?? null)} line={['opm', 'invd', 'ard', 'debt'].includes(x.sp)} /><span>{Q.at(-12).slice(0, 4)}년 {Q.at(-12).slice(5)}분기부터 12개 분기</span></div>}
    {x.cand?.length > 0 && <><h3>가능한 까닭<small>회사가 확인해야 해요</small></h3><dl className="akc">{x.cand.map(([h, then, yes, no]) => <div key={h}><dt>{h}</dt><dd>{then}</dd>{yes.map(z => <dd key={z} className="y">맞는 숫자: {z}</dd>)}{no.map(z => <dd key={z} className="y">안 맞는 숫자: {z}</dd>)}</div>)}</dl></>}{x.n?.length > 0 && <><h3>이어서 나올 질문</h3><ul className="akn">{x.n.map(z => <li key={z}>{z}</li>)}</ul></>}
    <Told y={x.told} put={y => setMemo(x.id, v ? `${v}\n${y}` : y)} />
    <h3><label htmlFor="akm">들은 답이나 내 생각</label><small>{v ? `${v.length}자` : ''}</small></h3><textarea id="akm" value={v} rows={v ? 6 : 3} onChange={e => setMemo(x.id, e.target.value)} placeholder="들은 답, 확인할 것" /></div>
    {x.sec !== 'page' && <Src />}{(x.sec === 'page' || x.a) && <SumSide c={c} sel={`q${x.i}`} toNum={toNum} />}</>;
}
const KO = Object.fromEntries(SEC);
export const askSheet = (L0, memo) => { const pk = picked(L0), L = pk.length ? pk : L0; return [['번호', '묶음', '질문', '나온 숫자', '이어서 나올 질문', '답할 사람', '답 메모'], ...L.map((x, i) => [i + 1, KO[x.sec] || '', x.q, (x.ev || []).map(([l, a, b]) => `${l} ${a}${b ? ` (전 ${b})` : ''}`).join(' / ') + (x.a ? `${x.ev?.length ? ' / 노몬이 찾은 답: ' : ''}${x.a}` : ''), (x.n || []).join(' / '), x.who || '', memo[x.id] || ''])]; };

/* 대본: 가운데는 말할 글, 오른쪽은 그 문단의 숫자와 뒤에 나올 질문 */
const Area = ({v, on, ...p}) => <textarea value={v} rows={1} ref={e => { if (e && !CSS.supports('field-sizing', 'content')) { e.style.height = 'auto'; e.style.height = `${e.scrollHeight}px`; } }} onChange={e => on(e.target.value)} {...p} />;
/* 이 문단 뒤에 나올 질문 */
const qsOf = (x, L) => L.filter(z => x.ask.some(a => z.id === a || (a.startsWith('v:') && z.id.startsWith(a) && /^\d+$/.test(z.id.slice(a.length)))) || (/^am:/.test(z.id) && (x.id === 'op' ? z.g === '이익률의 앞길' : x.id === 'rev' && /^(제품과 시장|고객과 수주)$/.test(z.g))) || (z.sec === 'usual' && (x.id === 'next' ? z.who !== '사업 책임자' : x.id === 'biz' && z.who === '사업 책임자')));
/* 비워 둔 자리가 무엇인지. 자료는 까닭을 찾은 회사만 담고 있어서 '보고서에 없다'고 잘라 말할 수 없다. 못 찾았다고 말하고, 1~9월이나 한 사업을 두고 회사가 적은 말이 있으면 그 문장을 보여 준다 */
const isWhy = x => /까닭/.test((x.blank || '').split(' 적어 주세요')[0]);
export function gapOf(x, key) {
  const m = /^(.+?)[을를]? 적어 주세요\. (.*?)(?: 보기: “(.+)”)?$/.exec(x.blank) || [], [t, lq] = key.split('|'), ex = m[3] || ''; if (!isWhy(x)) return {h: `${m[1]}, 발표할 회사가 말할 자리예요.`, s: '', ex};
  const w = m[1].replace(/까닭과 .*$/, '까닭'), s = '발표할 회사가 채울 자리예요.'; if (lq !== Q3) return {h: `${w}, 직접 적을 자리예요.`, s: '', ex}; if (x.told) return {h: `${w}, 회사가 적은 말이 옆 칸에 있어요.`, s, ex};
  const of = /^매출/.test(w) ? 'rev' : /^(영업|흑자)/.test(w) ? 'op' : '', up = /^영업손실/.test(w) ? /줄/.test(w) : /늘|흑자/.test(w), z = of && whyOf(t, lq).find(r => r.of === of && r.d === (up ? 1 : -1) && r.cmp !== 'q');
  return z ? {h: `3분기 석 달의 ${w}은 따로 찾지 못했어요.`, s, ex, said: z.q, on: [z.cmp === '9' ? '1~9월 이야기' : z.cmp === 'y' ? '1년 전과 견준 이야기' : '언제와 견준 말인지는 안 적혀 있어요', z.who].filter(Boolean).join(', ')} : {h: `보고서에서 ${w}을 찾지 못했어요.`, s, ex};
}
/* 첫 화면의 세 줄: 대본의 문장을 그대로 옮긴다. 새로 셈하지 않는다. [이름, 글, 문단 번호] */
/* 은행, 보험, 증권: 1년 전보다 가장 크게 움직인 줄 */
const most = L => L.map(s => { const m = /1년 전 (?:(손실|이익) )?(.+? 원)에서 (?:이번에는 )?(?:(손실|이익) )?(.+? 원)(?:으로|로) /.exec(s), v = (w, z) => (won9(z.replace('약 ', ''))[0] || 0) * (w === '손실' ? -1 : 1); return [s, m ? Math.abs(v(m[3], m[4]) - v(m[1], m[2])) : 0]; }).filter(z => z[1] > 0).sort((a, b) => b[1] - a[1])[0]?.[0];
export function coreOf(S) {
  const g = id => S.find(x => x.id === id)?.s || [], sum = g('sum'), op = g('op'), ni = g('ni'), out = []; if (!sum.length) return [];
  const W1 = /영향이 가장|때문|힘입|영향으로|따른 것|합친|가운데서는|적은 까닭은|되돌아와|영업비용은/, W2 = /가장 크게|때문|내려오는 동안|바뀐 .*원입니다|영향이 가장|더해졌지만|빠졌지만|도 들어 있습니다|크게 움직인 줄|영향으로|힘입|영업이익 아래/, SAME9 = /1년 전과 거의 같/, i = sum.findIndex(s => W2.test(s)), n = i >= 0 ? sum[i] : ni.find(s => W2.test(s)) || ni.find(s => SAME9.test(s)), a = op.find(s => W1.test(s)) || op.find(s => SAME9.test(s)) || most(g('earn'));
  if (g('state')[1]) out.push(['회사 상황', g('state')[1], 'state']);
  out.push(['숫자', sum.filter(s => /^(\d분기|이번 석 달|매출|영업|순이익|순손실)/.test(s) && !/가장/.test(s)).slice(0, 2).join(' ') || sum[0], 'sum']);
  const none = (L, n0) => (L.find(s => s.startsWith(n0) && (/1년 전보다 [0-4]\.\d%/.test(s) || !/1년 전/.test(s))) || `${n0}을 무엇이 바꿨는지 보고서에서 찾지 못했어요.`); if (op.length) out.push(['영업이익', a || none(op, '영업이익'), 'op']); if (n || ni.length) out.push(['순이익', n || none(ni, '순이익'), i >= 0 ? 'sum' : 'ni']);
  return out;
}
export function ScriptMid({S, L = [], sel, setSel, memo, setMemo, bar}) {
  const [at, setAt] = useState('');
  if (!S.length) return <p className="tnone">2026년 3분기 숫자가 아직 없어서 대본을 만들지 못했어요.</p>;
  const n = talk(S, memo), left = S.filter(x => x.blank && !memo['b:' + x.id]).length, on = S.some(x => x.id === sel) ? sel : (S[1] || S[0]).id, W = S.filter(x => x.blank && isWhy(x) && !x.told && !memo['b:' + x.id]), no = W.findIndex(x => x.id === at), jump = () => { const i0 = S.findIndex(x => x.id === at), z = W.find(x => S.indexOf(x) > i0) || W[0]; setAt(z.id); setSel(z.id); document.getElementById(`sc-${z.id}`)?.scrollIntoView({block: 'center'}); };
  return <div className="sc"><SaveWarn />{bar}<Carry k={S.key} /><header><h2>발표 대본</h2><p>지금 {n.toLocaleString('ko-KR')}자, 읽으면 {Math.max(1, Math.round(n / 300))}분쯤 (1분에 300자).{left > 0 && ` 비워 둔 ${left}군데는 직접 써야 해요.`}</p>{W.length > 0 && <button type="button" className="skp" onClick={jump}>{S.key?.endsWith(Q3) ? '까닭을 못 찾은 곳' : '까닭을 적을 곳'} {W.length}{W.length > 1 ? `${no >= 0 ? ` 가운데 ${no + 1}번째` : ''}, 다음으로` : ', 보기'}</button>}</header>
    {coreOf(S).length > 0 && <dl className="s3" aria-label="먼저 볼 것">{coreOf(S).map(([h, v]) => <div key={h}><dt>{h}</dt><dd>{v}</dd></div>)}</dl>}
    <ol>{S.map(x => { const o = x.s.join(' '), v = memo['p:' + x.id] ?? o; const Qn = qsOf(x, L).filter(z => z.sec !== 'usual').length, g = x.blank && gapOf(x, S.key); return <li key={x.id} id={`sc-${x.id}`} className={on === x.id ? 'on' : ''} onFocus={() => on !== x.id && setSel(x.id)} onClick={() => on !== x.id && setSel(x.id)}><div className="sh2"><b>{x.h}</b><span>{x.who}</span>{v !== o && <button type="button" onClick={() => { setMemo('p:' + x.id, null); setMemo('o:' + x.id, null); }}>처음 문장으로</button>}</div>
      <div>{o && <Area v={v} on={z => { setMemo('p:' + x.id, z === o ? null : z); setMemo('o:' + x.id, z === o ? null : o); }} aria-label={`${x.h} 문장`} />}{v !== o && memo['o:' + x.id] && memo['o:' + x.id] !== o && <p className="shf">이 문장을 고친 뒤에 자료가 바뀌었어요. 지금 자료로 쓴 문장은 이래요: {o}</p>}{g && <p className="gp"><b>{g.h}</b>{g.s && <span>{g.s}</span>}</p>}{g?.said && <p className="gp gs">보고서에는 이런 말이 있어요. “{g.said}” <span>{g.on}</span></p>}{g && <Area className="bl" v={memo['b:' + x.id] || ''} on={z => setMemo('b:' + x.id, z)} placeholder={on === x.id && g.ex ? `보기: ${g.ex}` : '여기에 적기'} aria-label={`${x.h}, 직접 쓸 것`} />}{Qn > 0 && <button type="button" className="qn" onClick={() => setSel(x.id)}>물을 것 {Qn}</button>}</div></li>; })}</ol></div>;
}
export function ScriptSide({S, L, sel, D, f, c, ch, toNum, go, see, ask, put = PUT}) {
  const x = S.find(z => z.id === sel) || S[1] || S[0], [isP, flipP] = usePick(L); if (!x) return null; const Qs = qsOf(x, L), q3 = x.n.some(r => r[2] || r[3]);
  return <><div className="tsrc aks"><h2>{x.h}</h2>{x.n.length > 0 && <>{x.id === 'state' ? <h3>공시와 보고서의 날짜</h3> : <h3>이 문단의 숫자<small>{S.key.endsWith(Q3) ? '2026년 3분기' : '내가 넣은 4분기'}</small></h3>}<table>{q3 && <thead><tr><th /><td>1년 전</td><td>앞 분기</td><td>이번</td></tr></thead>}<tbody>{x.n.map(([l, a, b, y, k], i) => <tr key={i}><th scope="row">{k ? <button type="button" onClick={() => toNum(k)}>{l}</button> : l}</th>{q3 && <><td>{y}</td><td>{b}</td></>}<td><b>{a}</b></td></tr>)}</tbody></table></>}
    {(x.docs?.length ? x.docs : S.docs || []).length > 0 && <>{(x.docs?.length ? x.docs : S.docs).map(([l, n]) => <div className="asr" key={n}><a href={`https://dart.fss.or.kr/dsaf001/main.do?rcpNo=${n}`} target="_blank" rel="noopener noreferrer">{l} 열기</a></div>)}</>}
    <Told y={x.told} put={put && x.blank ? y => put(`b:${x.id}`, y) : null} /><Before y={x.before} />
    {(x.ask.length > 0 || Qs.length > 0) && <h3>이 말 뒤에 나올 질문</h3>}{!x.ask.length && !Qs.length ? null : Qs.length ? <ul className="akn aka">{Qs.map(z => <li key={z.id}><button type="button" onClick={() => ask(z.id)}>{(h => (h.front ? h.a : z.q))(headOf(z))}</button><PickBtn on={isP(z)} flip={() => flipP(z)} q={z.q} /></li>)}</ul> : <p className="tno">숫자와 공시에서 따로 걸린 것이 없어요.</p>}</div>
    {x.d && <GenSumSide c={null} f={f} ch={ch} sel={x.d} toNum={toNum} go={go} see={see} />}</>;
}
