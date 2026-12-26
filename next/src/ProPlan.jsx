// 요금, 결제, 결제 끝, 결제 실패. 값과 규칙은 acct.js 의 PLAN 에서만 읽는다. 비어 있으면 점선 빈자리로 보이고 결제 단추가 꺼진다
// 카드 번호를 적는 칸은 만들지 않는다. 결제 회사의 창에서만 적는다
import {useState} from 'react';
import {PLAN, LOOK, blanks, canPay, go, subscribe} from './acct.js';
import {Btn, Row, Say, Tab, useDo} from './ProAcct';

export const Blank = ({t = '정할 값'}) => <span className="ac-tbd">({t})</span>;
export const won = () => (PLAN.price > 0 ? `${PLAN.price.toLocaleString('ko-KR')}원` : <><Blank />원</>);
const DF = new Intl.DateTimeFormat('ko-KR', {year: 'numeric', month: 'long', day: 'numeric', timeZone: 'Asia/Seoul'}), YMD = new Intl.DateTimeFormat('en-CA', {timeZone: 'Asia/Seoul'});
export const day = d => DF.format(d);
/* 한 달 뒤 같은 날. 그날이 없는 달은 마지막 날 */
export function dates(from) { const now = from ? new Date(from) : new Date(), [y, m, d] = YMD.format(now).split('-').map(Number), last = new Date(Date.UTC(y, m + 1, 0)).getUTCDate(); return {now, next: new Date(Date.UTC(y, m, Math.min(d, last), 3)), md: d > 28 ? `${d}일(없는 달은 마지막 날)` : `${d}일`}; }
const only = () => PLAN.rows.filter(r => r.desk && r.free === false).map(r => r.t);

const SHOT = {sum: '아모레퍼시픽 개요', num: '한화오션 재무. 숫자를 누르면 오른쪽에 원문이 나와요', day: '관심 기업 다섯 곳의 공시', find: '영업이익률 10% 넘는 회사 찾기', vs: '삼성전기와 반도체 기판 회사 비교', ask: '실적 발표에서 나올 질문 준비'};
const Can = ({v}) => (v === null ? <td><Blank t="정할 것" /></td> : <td className={v ? '' : 'mu'}>{v ? '돼요' : '안 돼요'}</td>);
export function Plan({me}) {
  const [k, set] = useState('vs');
  return <><Row h="요금" /><div className="ac-plan"><div className="l"><table><thead><tr><th scope="col"><span className="ac-vh">할 수 있는 일</span></th><th scope="col"><b>무료</b><span>0원</span></th><th scope="col"><b>데스크</b><span>월 {won()}</span></th></tr></thead><tbody>{PLAN.rows.map(r => <tr key={r.k}><th scope="row">{SHOT[r.k] ? <button type="button" aria-pressed={k === r.k} onClick={() => set(r.k)}>{r.t}</button> : <span>{r.t}</span>}</th><Can v={r.free} /><Can v={r.desk} /></tr>)}</tbody></table>
    <div className="buy"><div className="ac-row"><Btn pri onClick={() => go(me ? 'pay' : 'login')}>{me ? '데스크 구독하기' : '로그인하고 구독하기'}</Btn><Btn onClick={() => go('')}>무료로 계속 쓰기</Btn></div><p>구독은 매달 자동으로 결제돼요. 계정에서 한 번 누르면 해지되고, 낸 기간은 끝까지 쓸 수 있어요.</p></div></div>
    <figure><figcaption>{SHOT[k]}</figcaption><div><img src={`./plan/${k}.webp`} width="1473" height="1323" alt={`데스크 화면: ${SHOT[k]}`} /></div></figure></div></>;
}

const NO = {card: {t: '카드 회사가 결제를 거절했어요'}, unknown: {t: '결제됐는지 아직 몰라요'}};
export function Pay({view, st, sub, bill}) {
  const [ok, setOk] = useState(false), [miss, setMiss] = useState(st === 'error'), [s, run] = useDo(), done = view === 'done', D = dates(sub?.from), next = sub?.next ? new Date(sub.next) : D.next, S = PLAN.seller, B = blanks(), open = canPay(), wait = s.wait || st === 'wait', no = s.why === 'blocked' || st === 'blocked', it = only();
  const pay = () => { if (!ok) { setMiss(true); document.querySelector('.ac-ck input')?.focus(); return; } run('pay', () => subscribe()); };
  const unknown = (bill?.why || st) === 'unknown';
  return <><Row h="데스크 구독" /><div className="ac-body pay"><div className="ac-main flush"><h2 className="ac-vh">{done ? '구독한 내용' : '결제하기 전에 볼 것'}</h2><dl className="ac-st">
    <div><dt>무엇을</dt><dd><b>노몬 데스크, 한 달 구독</b><p>{it.length ? `${it.join(', ')}까지 쓸 수 있어요.` : <Blank t="정할 내용" />}</p></dd>{!done && <button type="button" className="ac-ln" onClick={() => go('plan')}>요금 다시 보기</button>}</div>
    <div><dt>언제부터</dt><dd><b>{day(D.now)}</b><p>{done ? '지금부터 쓸 수 있어요.' : '결제가 끝나면 바로 쓸 수 있어요.'}</p></dd></div>
    <div><dt>{done ? '오늘 낸 돈' : '오늘 내는 돈'}</dt><dd><b>{won()}</b>{PLAN.price > 0 && <p>부가세까지 더한 값이에요.</p>}</dd></div>
    <div><dt>다음 결제일</dt><dd><b>{day(next)}</b><p>해지할 때까지 매달 {D.md}에 같은 값이 결제돼요.</p></dd></div>
    <div><dt>끊는 법</dt><dd><b>계정의 ‘구독과 결제’에서 ‘해지하기’</b><p>한 번 누르면 끝나요. 해지해도 낸 기간은 끝까지 쓰고, 그 뒤로는 결제되지 않아요.</p></dd></div>
    <div><dt>환불</dt><dd><b>{PLAN.refund || <Blank t="정할 내용" />}</b></dd></div>
    <div><dt>파는 곳</dt><dd>{Object.values(S).every(Boolean) ? <p>{Object.entries(S).map(([k, v]) => `${k} ${v}`).join(', ')}</p> : <b><Blank t="상호, 대표자, 사업자등록번호, 주소" /></b>}</dd></div></dl></div>
  <aside className="ac-side" aria-label="결제"><Tab t="결제" x={0} />
    {view === 'done' ? <><section role="status"><h2>구독을 시작했어요</h2><p>결제 내역은 ‘구독과 결제’에서 볼 수 있어요.</p><dl className="ac-two"><dt>오늘 낸 돈</dt><dd>{won()}</dd><dt>다음 결제일</dt><dd>{day(next)}</dd></dl></section><section className="ac-stk"><Btn pri full onClick={() => go('')}>보던 화면으로 돌아가기</Btn><Btn full onClick={() => go('sub')}>구독과 결제 보기</Btn></section></>
      : view === 'fail' ? <section><div className={unknown ? 'ac-note' : 'ac-note bad'} role="alert"><b>{(unknown ? NO.unknown : NO.card).t}</b>{unknown ? '결제 회사의 답을 못 받았어요. 다시 결제하면 두 번 나갈 수 있으니 먼저 확인해 주세요.' : `${bill?.say ? `알려 온 까닭: ${bill.say} ` : ''}나간 돈은 없고 구독도 시작되지 않았어요.`}</div><div className="ac-stk">{unknown ? <Btn pri full onClick={() => go('sub')}>구독과 결제에서 확인하기</Btn> : <Btn pri full onClick={() => go('pay')}>다시 결제하기</Btn>}</div>{!unknown && <p className="ac-gap">다른 카드는 결제 창에서 고를 수 있어요. 자세한 까닭은 카드 회사만 볼 수 있어요.</p>}</section>
        : <><section><p className="ac-big">월 {won()}</p><dl className="ac-two"><dt>오늘</dt><dd>{won()}</dd><dt>다음 결제일</dt><dd>{day(next)}</dd></dl></section>
          <section className="grow"><label className="ac-ck"><input type="checkbox" checked={ok} disabled={wait} aria-invalid={miss || undefined} aria-describedby="ac-miss" onChange={e => { setOk(e.target.checked); setMiss(false); }} /><span>해지할 때까지 매달 {D.md}에 자동으로 결제되는 데 동의해요</span></label><p id="ac-miss" className="ac-err" role="alert">{miss ? '자동 결제에 동의해야 구독할 수 있어요.' : ''}</p>
            <Btn pri full w="결제 창에서 기다리고 있어요" wait={wait} disabled={!open} aria-describedby="ac-why" onClick={pay}>결제 창 열기</Btn>{!open && !wait && <p id="ac-why" className="ac-gap">아직 열지 않았어요.{LOOK && B.length ? ` 비어 있는 것: ${B.join(', ')}` : ''}</p>}{!no && <Say s={s} />}
            <div className="ac-slot" role="status">{no ? <><b>브라우저가 결제 창을 막았어요</b><span>창 없이 이 자리에서 결제할 수 있어요.</span><Btn disabled={!open} onClick={() => run('pay', () => subscribe(true))}>이 화면에서 결제하기</Btn></> : wait ? <><b>열린 창에서 마무리해 주세요</b><span>창이 안 보이면 다른 창 뒤에 있는지 봐 주세요.</span></> : <><b>결제 회사 창이 뜨는 자리</b><span>카드 번호는 그 창에만 적어요.<br />노몬에는 저장되지 않아요.</span></>}</div></section></>}</aside></div></>;
}
