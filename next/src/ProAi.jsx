// 예상 질문, 누를 때 AI가 새로 쓰기. 무엇이 밖으로 나가는지 먼저 보여 주고, 보내기를 눌러야만 나간다
import {useEffect, useMemo, useRef, useState} from 'react';
import {aiUrl, book, parcel, askAi, aiOf, aiPut} from './proai';
import {MQ} from './ProMine';

const load = done => { if (window.PROAIX) return done(); const s = document.createElement('script'); s.src = './askfw.js'; s.onload = s.onerror = done; document.head.append(s); };
export const aiList = (ctx, key) => { if (!aiUrl()) return []; const v = aiOf(key); if (!v || !v.list?.length) return []; return v.n === stamp(ctx) ? v.list : []; };
/* 숫자가 바뀌면 전에 쓴 질문은 틀릴 수 있어 숨긴다 */
export const stamp = ({D, LQ}) => JSON.stringify(['rev', 'op', 'ni', 'cogs', 'sga', 'inv', 'ar', 'cash', 'cfo', 'capex'].map(k => D[LQ]?.[k] ?? null));

export function AiBox({ctx, k, bump}) {
  const mine = ctx.LQ === MQ, [on, open] = useState(false), [hide, setHide] = useState(true), [blind, setBlind] = useState(mine), [wish, setWish] = useState(''), [st, setSt] = useState(0), [err, setErr] = useState(''), [, tick] = useState(0), box = useRef(null), live = useRef(true);
  useEffect(() => { live.current = true; return () => { live.current = false; }; }, []);
  useEffect(() => { if (on) { load(() => live.current && tick(n => n + 1)); box.current?.focus(); } }, [on]);
  const L = useMemo(() => (on ? book({...ctx, X: window.PROAIX, flat: blind}) : null), [on, blind, ctx.t, ctx.LQ, stamp(ctx), !!window.PROAIX]);
  const old = aiOf(k), stale = old && old.n !== stamp(ctx), go = async () => { setErr(''); setSt(1); try { const r = await askAi(L, {hide, blind, wish}, window.PROAIX?.why || {}, setSt); if (!r.list.length) throw new Error('받은 질문이 모두 검사를 넘지 못했어요. 지금 있는 질문을 그대로 써 주세요.'); aiPut(k, {list: r.list, n: stamp(ctx), left: r.left, drop: r.drop}); bump(String(r.list.length)); if (live.current) { setSt(0); open(false); } } catch (e) { if (live.current) { setErr(e.message); setSt(0); } } };
  if (!on) return <p className="mb">{old && !stale ? `AI가 새로 쓴 질문 ${old.list.length}개를 넣었어요.` : stale ? '숫자가 바뀌어서 AI가 전에 쓴 질문은 숨겼어요.' : 'AI에게 이 회사에 맞춘 질문을 새로 부탁할 수 있어요.'}<button type="button" onClick={() => open(true)}>{old ? '다시 부탁하기' : 'AI에게 부탁하기'}</button>{old && <button type="button" onClick={() => { aiPut(k, null); bump(null); }}>지우기</button>}</p>;
  const P = L && parcel(L, {hide, blind, wish}), few = L && Object.keys(L.rows).length < 3;
  return <form className="obx aib" ref={box} tabIndex={-1} aria-label="AI에게 질문 부탁하기" onSubmit={e => { e.preventDefault(); if (!st && !few) go(); }}>
    <h3>보내기 전에 확인해 주세요</h3>
    <p>아래 글이 노몬 서버를 거쳐 구글의 공개 모델 Gemma를 돌리는 곳으로 나가요. 숫자는 보내지 않고 {'{e1.v}'} 같은 자리표만 보내요. 답이 오면 이 브라우저에서 숫자를 채워요.</p>
    {mine && <p className="aiw">공시하기 전 숫자로 만들어요. 늘었는지 줄었는지만 나가도 알리면 안 되는 정보일 수 있어요. 회사 규정을 먼저 확인해 주세요.</p>}
    <label className="aic"><input type="checkbox" checked={hide} onChange={e => setHide(e.target.checked)} />회사 이름 빼고 보내기</label>
    <label className="aic"><input type="checkbox" checked={blind} onChange={e => setBlind(e.target.checked)} />늘고 줄어든 방향과 크기도 빼고 보내기</label>
    {hide && <p className="aix">이름을 빼도 계약이나 제품 이름을 보면 어느 회사인지 알 수 있어요.</p>}
    <label htmlFor="aiw">더 알고 싶은 것 (선택)</label><input id="aiw" className="field" value={wish} maxLength={120} onChange={e => setWish(e.target.value)} placeholder="예: 새 공장 쪽을 더 물어 주세요" />
    <details open><summary>나가는 글 모두 보기</summary><pre>{P ? [`회사: ${P.name || '(뺌)'}`, `업종: ${P.ind}`, `분기: ${P.quarter}`, `더 알고 싶은 것: ${P.wish || '(없음)'}`, '', ...P.ev].join('\n') : ''}</pre></details>
    <p className="aix">{blind ? '' : '모자라면 같은 글을 한 번 더 보내요. '}노몬 서버는 보낸 글을 저장하지 않고 하루 횟수만 세요.</p>
    {few && <p className="aiw">이 회사는 부탁할 만한 자료가 모자라요.</p>}{err && <p className="aiw" role="alert">{err}</p>}
    <div><button type="submit" disabled={!!st || few}>{st === 2 ? '모자란 질문을 다시 받는 중' : st ? '질문을 쓰는 중' : '이대로 보내기'}</button><button type="button" onClick={() => { open(false); setErr(''); }}>보내지 않기</button><span aria-live="polite">{st ? '한 번에 1분쯤 걸려요.' : '보내지 않으면 지금 있는 질문을 그대로 써요.'}</span></div></form>;
}
