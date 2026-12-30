// 공시 한 건이 무슨 일인지 한 줄. 원문에서 읽은 칸(tools/proevx.py)만 쓰고, 못 읽은 칸은 말하지 않는다. 시험: node tools/test_evline.mjs
import {cashSwap, inOf} from './kinev.js';
import {hide, ceoSay, ceoWhy, ownMove} from './people.js';
import {saidOf} from './mktday.js';
import {subRate, takeOf} from './evwho.js';
import {laterOf} from './newco.js';
import {termOf, isGift, isRen, spanSay, factOf, gamSay, isExt, limOf} from './evmore.js';
import {overOf} from './live.js';
import {ASOF as ASOF_} from './live.js';
const bat = s => { const c = String(s).replace(/\([^)]*\)$|[^가-힣A-Za-z0-9]+$/g, '').trim().at(-1)?.charCodeAt(0); return c >= 0xac00 && c <= 0xd7a3 ? (c - 0xac00) % 28 : /[lmnr136780]$/i.test(s) ? 1 : 0; };
const iga = s => s + (bat(s) ? '이' : '가'), ro = s => s + ((n => n && n !== 8)(bat(s)) && !/%$/.test(s) ? '으로' : '로'), eul = s => s + (bat(s) ? '을' : '를'), wa = s => s + (bat(s) ? '과' : '와');
export const money = v => { const e = Math.round(v / 1e8), j = Math.floor(e / 1e4), r = e % 1e4; return v < 1e6 ? `${Math.round(v).toLocaleString('ko-KR')}원` : v < 1e8 ? `${Math.round(v / 1e4).toLocaleString('ko-KR')}만 원` : `${j ? `${j.toLocaleString('ko-KR')}조` : ''}${j && r ? ' ' : ''}${r || !j ? `${r.toLocaleString('ko-KR')}억` : ''} 원`; };
const ym = d => `${d.slice(0, 4)}년 ${+d.slice(4, 6)}월`, day = d => `${ym(d)} ${+d.slice(6)}일`, KIN = /^(?:해외 ?)?(?:종속회사|종속기업|자회사|계열회사|계열사|손자회사)$/;
/* 원문의 긴 글을 뜻이 끊기지 않게 줄인다 */
/* 옆 칸에 보일 원문 칸. 시가배당률은 주가를 넣은 값이라 보이지 않는다 (주가 값은 쓰지 않는다) */
export const rawOf = i => (i?.raw || []).filter(([a]) => !/시가 ?배당/.test(a));
/* 글 가운데 낀 번호('기각한다. 2. 소송비용은', '다음과 같습니다. 1. 날짜')는 뺀다. 날짜(2026. 4. 22. 이사회)는 둔다. 문장은 날짜 한가운데서 자르지 않는다 */
const plain = s => String(s || '').replace(/(?<!\d\.? ?)(^|[.:;)\]] ?| )\d{1,2}[.)] ?(?=[가-힣[「(‘“"'])/g, (m, a) => (a ? `${a.trimEnd()} ` : '')).replace(/^[\s.,:;·*-]+/, '');
const cut = (s, n = 90) => { const x = plain(String(s || '').replace(/^\s*(?:[-*·]|\d+[.)]|[가-하][.)])\s*/, '')).trim(); if (x.length <= n) return x.replace(/[.…:]+$/, ''); const m = [...x.slice(0, n).matchAll(/(?<![\d])[.;,]\s/g)].at(-1)?.index ?? -1; return m > n * .45 ? x.slice(0, m) : x.slice(0, n).replace(/\s\S*$/, '').replace(/(?: \d{1,2}\.?)+$|[\s,(:]+$/, '') + '…'; };
const join = a => a.filter(Boolean).join(', ');
/* '증자 전 주식의 17667.15%'처럼 뜻 없는 비율은 말하지 않는다. 자회사의 증자 비율은 3배가 넘으면 빼고, 나머지는 10배가 넘으면 몇 배로 */
/* 공시의 '최근 매출액'은 공시할 때 지난 사업연도의 매출이라, 옆에 적는 최근 1년 매출과 다르다. 어느 때 매출인지 이름으로 밝힌다 */
export const ofName = of => (of === '최근 매출' ? '공시에 적힌 매출' : of);
export const rateOf = (i, of = ofName(i.of)) => { const {pct, of: of0, sub} = i, s = pct && pct < 1000 ? subRate(i, `${pct.toLocaleString('ko-KR')}%`) : ''; return s || (!pct || !of || sub && /증자 전/.test(of) && pct > 300 ? '' : pct >= 1000 ? `${of}의 ${(pct / 100).toLocaleString('ko-KR', {maximumFractionDigits: 1})}배` : `${of}의 ${pct.toLocaleString('ko-KR')}%`); };
const PER = i => rateOf(i);
/* 거래중단 공시의 사유가 법 조항뿐인 것: 국가계약법 27조, 지방계약법 31조, 공공기관운영법 39조는 모두 '공공 입찰에 참가하지 못하게 하는' 조항이다 */
const BID = /국가를 ?당사자로|지방자치단체를 ?당사자로|공공기관의 ?운영에 ?관한 ?법률|입찰 ?참가 ?자격/;
export const bidSay = s => (BID.test(s || '') ? '나라나 공공기관의 입찰에 한동안 참가하지 못하게 됨' : '');

/* 원문을 못 읽은 공시라도 제목에 적힌 까닭과 그 뒤의 공시로 알 수 있는 것. 까닭의 뜻은 거래소 공시규정의 말을 쉽게 푼 것이고, 그 뒤(nx)는 tools/proevx2.py 가 공시 목록에서 하나로 정해질 때만 단다 */
const NX = {'풀림': d => `${d} 거래정지가 풀렸다는 공시가 나옴`, '지정': d => `${d} 불성실공시법인으로 지정됨`, '지정 안 함': d => `${d} 지정하지 않기로 함`, '끝냄': d => `${d} 발행을 마쳤다는 공시가 나옴`, '시작': d => `${d} 법원이 회생절차를 시작하기로 함`, '안 받음': d => `${d} 신청이 받아들여지지 않았거나 거둬들임`};
const WHYT = [[/실질심사.*개선 ?계획/, '상장폐지 심사를 받는 동안 무엇을 고칠지 계획을 알림'], [/거래 ?정지.*(?:병합|분할|전자등록)/, '주식을 합치거나 나누어 새로 올릴 때까지 매매를 멈춤'], [/거래 ?정지.*(?:자본감소|감자)/, '주식 수를 줄여 새로 올릴 때까지 매매를 멈춤'], [/거래 ?정지.*(?:풍문|보도)/, '소문이나 보도가 사실인지 확인될 때까지 매매를 멈춤'], [/거래 ?정지.*(?:실질심사|상장폐지)/, '상장을 이어 가도 되는지 가려질 때까지 매매를 멈춤'],
  [/불성실공시법인.*공시번복/, '앞서 낸 공시의 내용을 뒤집었다는 까닭'], [/불성실공시법인.*공시불이행/, '알려야 할 일을 제때 또는 바르게 알리지 않았다는 까닭'], [/불성실공시법인.*공시변경/, '앞서 낸 공시의 내용을 크게 바꿨다는 까닭'],
  [/관리종목지정우려.*시가총액/, '시가총액이 기준에 못 미치는 날이 이어지면 관리종목이 될 수 있다고 알림'], [/관리종목지정우려.*주가/, '주가가 기준에 못 미치는 날이 이어지면 관리종목이 될 수 있다고 알림'], [/심사 ?대상 ?제외/, '상장폐지 심사를 하지 않기로 함'], [/심사 ?대상 ?결정 ?기한/, '상장폐지 심사를 할지 정하는 날짜를 알림'], [/심사 ?대상 ?결정/, '상장을 이어 가도 되는지 심사하기로 함'], [/이의신청서 ?접수.*개선기간 ?부여/, '회사가 이의를 신청했고, 고칠 기간을 받음'], [/이의신청서 ?접수/, '상장폐지 사유에 회사가 이의를 신청함'], [/개선기간 ?종료/, '고칠 기간이 끝나 상장폐지를 할지 다시 정함']];
const NOT = (d, e) => (d === e ? '같은 날' : `${d.slice(0, 4) === e.slice(0, 4) ? '' : `${e.slice(0, 4)}년 `}${+e.slice(4, 6)}월 ${+e.slice(6)}일`);
export const guess = i => { const w = i.ty === 'mkt' && !i.off ? WHYT.find(([k]) => k.test(i.t || ''))?.[1] : '', n = i.nx && NX[i.nx[0]] ? NX[i.nx[0]](NOT(i.d, i.nx[1])) : ''; return [w, n && (w ? `그 뒤 ${n}` : n)].filter(Boolean).join('. '); };
/* 쓸 곳은 큰 돈부터. 표의 줄 순서대로 적으면 가장 큰 것이 뒤로 밀려 잘린다 (비트맥스 다른 회사 주식 317억) */
const uses = s => { const A = String(s).split(/원,? */).map(z => /^\s*(.+?)\s+([\d,]+)$/.exec(z)).filter(Boolean).map(m => [m[1], +m[2].replace(/,/g, '')]); return A.length > 1 ? A.sort((a, b) => b[1] - a[1]).map(([n, v]) => `${n} ${money(v)}`).join(', ') : String(s).replace(/ ?[\d,]+원/g, ''); };
/* 적어 둔 날이 지난 일은 '사기로 함'으로 끝내지 않는다. 끝났다고 적은 공시가 있으면 끝났다고, 없으면 날이 지났다고만 (블루콤, 엠아이텍) */
const DONE = /완료|종결|취득 ?금액 ?확정|거래 ?종료/, ASOF9 = ASOF_;
const past = (i, s) => { if (!['ma', 'sell', 'buy'].includes(i.ty) || !(i.fin || String(i.end || '').length === 8 && i.end <= ASOF9) || overOf(i.no)) return s; const f = i.fin ? '종결' : (i.fix || []).filter(z => z[0] >= i.end).map(z => String(z[3] || '')).find(z => DONE.test(z)), tail = f ? `했고, ${day(i.fin || i.fix.at(-1)[0])} 공시에 마쳤다고 적음` : `했고, 적어 둔 날(${day(i.end)})은 지남`; return s.replace(/(사기로|팔기로|넘겨받기로|넘기기로) 함(?!께)/, `$1 ${tail}`); };
export const evLine = i => (i ? hide(i.no, past(i, line0(i))) : '');
function line0(i) {
  if (!i) return ''; const r = k => (i.raw || []).find(x => x[0] === k)?.[1] || '', any = (...k) => k.map(r).find(Boolean) || '', why = (i.fix || []).map(f => f[3]).filter(Boolean).at(-1), A = i.amt > 0 ? money(i.amt) : i.won ? `${i.won} 원` : '', P = PER(i), kin = KIN.test(r('회사와의 관계')) ? `${r('회사와의 관계').replace(/^해외 ?/, '')} ` : '', W = i.who ? (['ma', 'sell', 'inv'].includes(i.ty) ? '' : kin) + i.who.replace(/^\s*\d{1,2}[.)] ?/, '').replace(/ ?(?<![\d제])\d{1,2}[.)] ?(?=[가-힣(㈜])/g, ', ') : '', by = i.sub ? `${i.sub === '자회사' ? '자회사' : `자회사 ${i.sub}`}의 일. ` : '', goal = k => (k ? `. ${cut(k)}` : '');
  const IN = {who: '사고파는 쪽이 모두 같은 그룹', pair: '사고파는 쪽이 모두 같은 그룹', paid: '새 주식을 받는 쪽도 같은 그룹', say: '새 주식을 받는 쪽도 같은 그룹', own: '지금 주주에게만 팖'}[i.ty === 'con' ? '' : inOf(i.no)], say = s0 => { const s = String(s0 || '').replace(/^[\s.,]+/, ''); return s ? (by + s + (IN ? `. ${IN}` : '')).replace(/\.\. /g, '. ').replace(/\.\s*$/, '')  .replace(/\s{2,}/g, ' ') : ''; };
  if (factOf(i.no)) return say(factOf(i.no));
  if (i.u && i.ty === 'mkt' && saidOf(i.no)) return say(saidOf(i.no));
  if (i.u) return [guess(i), why && `고친 까닭: ${cut(why)}`].filter(Boolean).join('. ');
  if (i.ty === 'mkt' && saidOf(i.no)) return say(saidOf(i.no));
  if (i.ln && !i.off) return say(i.ln.replace('{A}', A || '돈'));
  if (i.off && r('정한 날') && (r('까닭') || r('거둬들인 금액') || r('처음 정한 날'))) { const d = r('처음 정한 날').replace(/\D/g, ''), a = +r('거둬들인 금액').replace(/\D/g, ''); return say(`${d ? `${day(d)}에 정한 ` : '앞서 정한 '}${a ? `${money(a)}짜리 ` : ''}일을 거둬들임${r('까닭') ? goal(cut(r('까닭'), 90)) : ''}`); }
  if (r('내용') && r('정한 날') && !['etc', 'plan'].includes(i.ty)) return say(cut(r('내용'), 110));   // 철회 알림처럼 글로만 적은 것
  switch (i.ty) {
    case 'guar': if (i.gk === 'ship' && A) return say(join([`새로 들여올 배의 값 ${A}에 보증`, P, i.end && `${ym(i.end)}까지`])); if (i.gk === 'pre' && A) return say(join([`분양받은 사람들의 중도금 대출 ${A}에 보증`, P, i.end && `${ym(i.end)}까지`])); if (i.gk === 'deal' && A) return say(join([`${W ? `${W}의 ` : ''}계약 대금과 의무 ${A}에 보증`, P, i.end && `${ym(i.end)}까지`]));
      if (/^채무보증/.test(i.t)) return say(join([A ? `${W ? `${W}의` : '남의'} 빚 ${eul(A)} 대신 갚겠다고 약속` : W ? `${W}의 빚을 대신 갚겠다고 약속` : '', P, i.end && `${ym(i.end)}까지`]));
      if (/^담보/.test(i.t)) return say(join([`${W ? `${W}의` : '남의'} 빚에 ${A ? `${A}어치 ` : ''}담보를 대 주기로 함`, P, i.end && `${ym(i.end)}까지`]));
      if (/^금전/.test(i.t) && isExt(i.no)) return say(join([A && `${W ? `${W}에 ` : ''}빌려준 ${A}의 갚을 날을 늦추기로 함`, P, i.end && `${ym(i.end)}까지`]) + goal(r('대여 목적')));
      if (/^금전/.test(i.t)) return say(join([A && `${W ? `${W}에 ` : ''}${eul(A)} 빌려주기로 함`, P, i.end && `${ym(i.end)}까지`]) + goal(r('대여 목적')));
      return say(join([A && `${takeOf(i.no) === 2 ? '맡은 공사를 제때 다 짓지 못하면 ' : ''}${W ? `${W}의 ` : ''}빚 ${eul(A)} 떠안기로 함`, P]));
    case 'con': { const T = termOf(i), y = T ? T.m / 12 : 0, long = y >= 1.95 && i.amt > 0; return say(join([`${W ? `${wa(W)} ` : ''}${A ? `${A}짜리 계약` : '맺은 계약'}${long ? `(기간 ${T.after || ''}${spanSay(T.m)}, 고르게 나누면 한 해 ${money(i.amt / y)})` : ''}`, isRen(i.no) && '있던 계약이 자동으로 이어진 것', P, !i.amt && i.fl && `금액은 공개하지 않음(최근 매출의 ${i.fl}% 이상)`, i.end && `${ym(i.end)}까지`]) + (!long && T && !i.end ? `. 기간은 ${T.after || ''}${spanSay(T.m)}` : '')); }
    case 'end': return say(join([`${W ? `${wa(W)} 맺은 ` : ''}${A ? `${A}짜리 ` : ''}계약이 끊김`, P]) + goal(r('해지 사유')));
    case 'inv': if (i.rent === 1) return say(join([A ? `${eul(A)} 내고 빌리기로 함 (시설투자로 공시)` : '빌리기로 함 (시설투자로 공시)', P, i.end && `${ym(i.end)}까지`]) + goal(r('투자 목적'))); if (i.rent === 2 && A) return say(join([`${eul(A)} 들이는 투자, 빌리는 값도 들어 있음`, P, i.end && `${ym(i.end)}까지`]) + goal(r('투자 목적')));
    case 'inv': return say(join([A && (/시설투자/.test(i.b || '') || r('투자 목적') || r('투자 구분') ? `${eul(A)} 들이는 투자` : `${W ? `${W}에게서 ` : ''}${A}에 사기로 함`), P, i.end && `${ym(i.end)}까지`]) + goal(any('투자 목적', '취득 목적', '목적')));
    case 'ma': if (!A && (i.fix || []).some(f => /지위 ?이전/.test((f[2] || []).map(z => z[0]).join(' ') + (f[3] || '')))) return say('사기로 한 계약에서 사는 쪽 자리를 다른 회사로 넘김. 이 회사가 바로 사지는 않기로 고침'); if (i.got) return say(join([`돈을 주고 산 것이 아니라 나눠 받음${A ? ` (${A}어치)` : ''}`, P, r('거래 뒤 지분율') && `거래 뒤 지분율 ${r('거래 뒤 지분율')}`]) + goal(any('취득 방법', '취득 목적'))); return say(join([A ? `${W ? `${W}에게서 ` : ''}${A}에 사기로 함` : '사기로 함', laterOf(i) && `공시에 적은 금액은 ${A}, 다 산 뒤 3분기보고서에 적은 값(이전대가)은 ${money(laterOf(i) * 1e8)}`, P, r('거래 뒤 지분율') && `거래 뒤 지분율 ${r('거래 뒤 지분율')}`]) + goal(any('취득 목적', '목적')));
    case 'sell': return say(join([A ? `${W ? `${W}에 ` : ''}${A}에 팔기로 함` : '팔기로 함', P, r('거래 뒤 지분율') && `거래 뒤 지분율 ${r('거래 뒤 지분율')}`]) + goal(any('처분 목적', '목적')));
    case 'merge': { const cs = cashSwap(i.no), q = any('방식', '새 회사가 할 일'), n = any('비율', '합병 비율'); if (cs) return say(`${cs.p ? `${iga(cs.p)} ` : ''}새 주식 없이 현금만 주고 ${cs.s ? `${cs.s}의 ` : ''}남은 주식을 모두 가져오기로 함${goal(cut(r('목적'), 60))}`); if (!q && /^\d*\.?\d+$/.test(n.trim())) return say(`바꾸는 비율은 1 대 ${n.trim()}${goal(cut(r('목적'), 60))}`); }
    case 'merge': return say(cut(any('방식', '새 회사가 할 일', '비율', '합병 비율'), 100) + goal(cut(r('목적'), 60)));
    case 'div': return say(join([A && `모두 ${eul(A)} 나눠 주기로 함`, r('나눠 줄 보통주') && `보통주 ${eul(r('나눠 줄 보통주'))} 나눠 주기로 함`, r('한 주에 (보통주)') && `보통주 한 주에 ${r('한 주에 (보통주)').replace(/ ?원$/, '')}원`, i.end && `${day(i.end)}에 지급`, gamSay(i.no)]));
    case 'burn': return say(join([r('소각할 보통주') ? `보통주 ${eul(r('소각할 보통주'))} 없애기로 함` : '자기주식을 없애기로 함', A && `${A}어치`, P]));
    case 'buy': if (isGift(i.no)) return say(join([`자기 주식 ${eul(r('살 보통주'))} 돈을 내지 않고 받기로 함(무상수증)`, i.end && `${ym(i.end)}까지`]) + goal(r('목적'))); return say(join([A ? `${A}어치 자기 주식을 사기로 함` : `자기 주식 ${eul(r('살 보통주'))} 사기로 함`, i.end && `${ym(i.end)}까지`]) + goal(r('목적')));
    case 'unbuy': return say(join([`${A ? `${A}짜리 ` : ''}자기주식 신탁을 끝내기로 함`]) + goal(any('사유')));
    case 'give': return say(join([`${r('누구에게') && r('누구에게').length < 40 ? `${r('누구에게')}에게 ` : ''}${A ? `${A}어치 ` : ''}자기 주식을 팔거나 주기로 함`]) + goal(r('목적')));
    case 'paid': return say(join([A ? `새 주식을 찍어 ${eul(A)} 받기로 함` : '새 주식을 찍기로 함', P && `새 보통주가 ${i.sub ? '그 자회사의 ' : ''}${P}`]) + (r('자금 용도') ? `. 쓸 곳: ${uses(r('자금 용도'))}` : ''));
    case 'cb': return say(join([`주식으로 바꿀 수 있는 빚 ${eul(A)} 내기로 함`, P && `모두 바꾸면 새 주식이 ${P}`]) + (r('자금 용도') ? `. 쓸 곳: ${uses(r('자금 용도'))}` : '')).replace('주식으로 바꿀 수 있는 빚', /^신주인수권/.test(i.t) ? '새 주식을 살 권리가 붙은 빚' : /^교환/.test(i.t) ? '갖고 있는 주식과 바꿀 수 있는 빚' : '주식으로 바꿀 수 있는 빚').replace('새 주식이', /^교환/.test(i.t) ? '그 주식이' : '새 주식이');
    case 'coco': return say(`${A} 규모의 ${/^신종|^영구/.test(i.t) ? `${i.t.replace(/ 제\d+회$/, '')}(자본으로 쳐 주는 빚)` : '조건부자본증권'}을 내기로 함`.replace(')을', ')를').replace('빚)를', '빚)을'));
    case 'free': return say(join([r('배정 (한 주에)') || r('무상 배정 (한 주에)') ? `한 주에 ${r('배정 (한 주에)') || r('무상 배정 (한 주에)')}씩 공짜로 나눠 주기로 함` : '새 주식을 공짜로 나눠 주기로 함', P && `새 보통주가 ${P}`]));
    case 'red': return say(join([P ? `주식 수나 자본금을 줄이기로 함, ${P}` : '자본금을 줄이기로 함', r('방법') && cut(r('방법'), 50)]) + goal(r('사유')));
    case 'loan': if (/한도/.test(r('차입 형태')) || limOf(i.no) === 1) return say(join([A && `짧게 빌릴 수 있는 한도 ${eul(A)} 정하거나 늘림`, P]) + goal(r('차입 목적'))); return say(join([A && `짧게 빌린 돈이 ${A} 늘어남`, P]) + goal(r('차입 목적')));
    case 'law': if (r('법원이 한 일')) return say(join([r('법원이 한 일'), A && r('적힌 금액에 든 것') && `공시에 적힌 ${A}은 ${eul(r('적힌 금액에 든 것'))} 더한 금액`])); return say(/^벌금/.test(i.t) && i.fre ? join([`${W ? `${W}에서 ` : ''}${A ? `${A}을 ` : ''}매겼다가 내지 않아도 된다고 고쳐 알림(면제)`]) : /^벌금/.test(i.t) ? join([`${W ? `${iga(W)} ` : ''}${A ? `${eul(A)} 물림` : '벌금이나 과징금을 물림'}`, P]) : join([W && `소송을 낸 쪽 ${W}`, A && (/^판결/.test(i.t) ? `판결 금액 ${A}` : `청구 금액 ${A}`), P]) + goal(cut(any('판결 내용', '청구 내용'), 70)));
    case 'own': if (/계약 해제$/.test(i.t)) return say(join([`${r('파는 쪽') && r('사는 쪽') ? `${iga(r('파는 쪽'))} ${r('사는 쪽')}에 ` : ''}${A ? `${A}어치 ` : ''}주식을 넘기기로 한 계약이 깨짐`, r('깨진 날') && `깨진 날 ${day(r('깨진 날').replace(/\D/g, '').slice(0, 8))}`]) + goal(cut(r('사유'), 90))); if (!/주식 계약/.test(i.t) && ownMove(i)) { const m = ownMove(i); return say(join(['최대주주가 한 사람에서 다른 사람으로 바뀜', m.how, m.x && m.y && (m.same ? `함께 세는 사람까지 더한 지분은 ${m.x}% 그대로` : `함께 세는 사람까지 더한 지분은 ${m.x}%에서 ${m.y}%로`)]) + (m.how ? '' : goal(r('사유')))); } return /주식 계약/.test(i.t) ? say(join([r('파는 쪽') && r('사는 쪽') && `${iga(r('파는 쪽'))} ${r('사는 쪽')}에 ${A ? `${A}어치 ` : ''}주식을 넘기기로 함`, r('바뀐 뒤 지분율') && `새 최대주주 지분율 ${r('바뀐 뒤 지분율')}`])) : say(join([r('바뀌기 전') && r('바뀐 뒤') && `${r('바뀌기 전')}에서 ${ro(r('바뀐 뒤'))}`, !r('바뀐 뒤') && r('바뀌기 전') && `앞 최대주주 ${r('바뀌기 전')}`]) + goal(r('사유')));
    case 'pledge': return say(join([r('담보로 맡긴 주식') && `최대주주가 주식 ${eul(r('담보로 맡긴 주식'))} 담보로 맡김`, i.who && !/^\(?주 ?\d*\)?$/.test(i.who.trim()) && `맡은 곳 ${i.who.replace(/ ?\(주 ?\d+\)/g, '')}`, r('빌린 돈') && `빌린 돈 ${money(+r('빌린 돈').replace(/\D/g, ''))}`, r('담보를 다 잃으면 지분율') && `다 잃으면 지분율 ${r('담보를 다 잃으면 지분율')}`]));
    case 'stop': if (/^거래중단/.test(i.t) && bidSay(`${r('내용')} ${r('사유')}`)) return say(join([bidSay('입찰참가자격'), A && `관련 매출 ${A}`, P])); return say(/중대재해/.test(i.t) ? join([r('다치거나 숨진 사람'), cut(r('무슨 일'), 80)]) : join([A && `관련 매출 ${A}`, P, r('중단한 날') && `${day(r('중단한 날').replace(/\D/g, '').slice(0, 8))}부터`, i.end && /중단|정지/.test(i.t) && `다시 여는 날로 적은 날 ${day(i.end)}`]) + goal(cut(any('내용', '무슨 정지') || r('사유'), 80)) + (any('내용', '무슨 정지') && r('사유') ? goal(`까닭: ${cut(r('사유'), 80)}`) : ''));
    case 'ceo': return say((ceoSay(i) || (r('사유') ? '' : '대표이사가 바뀜')) + goal(ceoWhy(i)));
    case 'perf': return say(join([...['매출', '영업이익', '순이익'].map(k => r(k) && `${k} ${r(k)}`), r('이달')]) + (r('까닭') ? goal(cut(r('까닭'), 60)) : ''));
    case 'mkt': return say(/거래정지/.test(i.t) ? join([r('멈춘 때') && `${r('멈춘 때').replace(/:\d\d$/, '').replace(/^(\d+)-0?(\d+)-0?(\d+)/, '$1년 $2월 $3일')}부터 멈춤`, r('풀리는 때') && !i.nx && `풀리는 때: ${r('풀리는 때')}`, i.nx && guess({...i, t: ''})]) : cut(r('내용'), 100));
    case 'etc': return say(r('회사의 답') ? `회사의 답: ${cut(r('회사의 답').replace(/^본 공시는.*?(?:해명 ?공시|답변|재공시|공시)(?:입니다|사항임|임)?\.?\s*(?:-\s*)?/, ''), 110)}` : /^주식 (?:분할|병합)/.test(i.t) ? join([r('주식 수'), r('새 주식 상장') && `새 주식 상장 ${r('새 주식 상장')}`]) : cut(r('내용'), 110));
    case 'plan': return say(cut(any('내용', '목적'), 110));
    case 'reorg': if (/원리금 미지급/.test(i.t)) return say(join([A && `${eul(A)} 제때 갚지 못함`, P]) + goal(cut(r('사유'), 80))); if (/^보증을 서 준/.test(i.t)) return say(join([W, A && `보증 ${A}`, P])); if (/^채권은행 관리/.test(i.t) && r('기간')) return say(`관리 기간 ${r('기간').replace(/(\d{4})년 0?(\d+)월 0?(\d+)일/g, '$1년 $2월 $3일')}${r('사유') ? goal(cut(r('사유'), 70)) : ''}`); return say(cut(any('사유', '내용'), 110));
    case 'cbback': return say(join([A && `${A}에 ${/되팔기/.test(i.t) ? '팖' : /결정|되사기/.test(i.t) ? '되사기로 함' : '되삼'}`.replace('되사기로 함', r('취득한 날') ? '되삼' : '되사기로 함').replace('팖', '팔기로 함'), r('취득한 사채의 액면') || r('사채의 액면') ? `사채 액면 ${money(+(r('취득한 사채의 액면') || r('사채의 액면')).replace(/\D/g, ''))}` : '', r('남은 사채의 액면') && `남은 사채 ${money(+r('남은 사채의 액면').replace(/\D/g, ''))}`]) + goal(cut(any('매도 목적', '취득 목적', '사유'), 70)));
    case 'refix': return say(join([r('바꿀 수 있는 주식') && `바꿀 수 있는 주식은 ${r('바꿀 수 있는 주식')}`]) + goal(r('사유')));
    case 'loss': return say(join([r('무엇에서'), A, P]) + goal(cut(r('까닭'), 80)));
    case 'fraud': return say(join([A, P]) + goal(cut(r('내용'), 90)));
    default: return '';
  }
}
