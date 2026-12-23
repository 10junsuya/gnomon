// Pro 거래 상대: 왼쪽 열은 사 오는 곳, 오른쪽 열은 파는 곳. 누르면 두 회사 보고서의 문장을 나란히 (시안, 삼성전기)
import DATA from './prochain.json';

export const chainAll = () => ['buy', 'sell'].flatMap((q, n) => ALL(q).map(r => ({...r, side: n})));
export const chainId = id => { const [n, q] = id.split('|'); return `${q === 'buy' ? 0 : 1}|${n}`; };
export const firstChain = {id: '삼성E&A|buy', seg: 'all', who: 'all'};
const SEG = [['all', '전체'], [0, '콘덴서'], [1, '반도체 기판'], [2, '카메라 모듈'], [3, '공장과 전산']], WHO = [['all', '전체'], ['both', '두 회사가 다 적음'], ['me', '삼성전기만 적음'], ['them', '상대만 적음']];
Object.values(DATA).flat().forEach(([, a]) => a.forEach(r => { r.both2 = r.amt && /합친 금액/.test(r.note); }));
const ALL = side => DATA[side].flatMap(([, a]) => a), id = (r, side) => `${r.n}|${side}`;
/* 어느 사업인지 보고서에 없는 줄은 사업을 골라도 빼지 않고 흐리게 남기지 않는다: 전체에서만 보인다 */
const ok = (r, s) => (s.seg === 'all' || r.seg === s.seg) && (s.who === 'all' || r.who === s.who);

export const chainFirst = seg => { const f = s => ALL(s).find(r => r.seg === seg); return f('buy') ? id(f('buy'), 'buy') : id(f('sell'), 'sell'); };

export function ChainLeft({sel, setSel}) {
  const rows = [...ALL('buy'), ...ALL('sell')], n = p => rows.filter(r => ok(r, {...sel, ...p})).length;
  const list = (h, a, k) => <section className="pl"><h3>{h}</h3><ul>{a.map(([v, t]) => <li key={v}><button type="button" aria-pressed={sel[k] === v} disabled={!n({[k]: v})} onClick={() => setSel(s => ({...s, [k]: v}))}>{t}<small>{n({[k]: v})}</small></button></li>)}</ul></section>;
  return <><h2>거래 상대 {new Set(rows.map(r => r.n)).size}곳</h2>{list('어느 사업', SEG, 'seg')}{list('누가 적었나', WHO, 'who')}{sel.seg !== 'all' && <p className="tnx">어느 사업인지 보고서에 없는 곳은 전체에서 보여요.</p>}</>;
}

function Side({side, t, sum, sel, setSel, foot, isNew}) {
  const g = DATA[side].map(([h, a]) => [h, a.filter(r => ok(r, sel))]).filter(([, a]) => a.length);
  return <section><h2>{t}<small>{sum}</small></h2>{foot}{g.length ? g.map(([h, a]) => <div key={h}><h3>{h}</h3><ul>{a.map(r => <li key={r.n + r.what}><button type="button" aria-pressed={sel.id === id(r, side)} onClick={() => setSel(s => ({...s, id: id(r, side)}))}>
    <b>{r.n}{r.who === 'both' && <em>서로 적음</em>}{isNew(`${side === 'buy' ? 0 : 1}|${r.n}`) && <em>새로 적힘</em>}</b><span className={'amt' + (r.both2 ? ' sum' : '')}>{r.both2 && <small>둘 합쳐 </small>}{r.amt}</span><span className="wh">{r.what}</span></button></li>)}</ul></div>) : <p className="tnone">고른 조건에 맞는 곳이 없어요.</p>}</section>;
}

export function ChainMid({foot, ...p}) {
  return <div className="ch"><Side side="buy" t="사 오는 곳" sum="금액은 2026년 1~9월, 원" {...p} /><Side side="sell" t="파는 곳" sum="금액은 2026년 1~9월, 원" foot={foot} {...p} /></div>;
}

const Say = ({who, x}) => <section className="say2"><h3>{who}</h3>{x ? <>{x.cells ? x.cells.map(([a, b, v]) => <div key={a + b} className="oline"><p>특수관계자 거래, 천 원</p><div><b>{a}</b><span>{b}</span><mark>{v}</mark></div></div>) : x.q.map(q => <blockquote key={q}>{q}</blockquote>)}<a href={x.url} target="_blank" rel="noopener noreferrer">{x.src}</a></> : <p>적은 것을 찾지 못했어요.</p>}</section>;

export function ChainSide({sel, go, more}) {
  const [n, side] = sel.id.split('|'), r = ALL(side).find(x => x.n === n);
  return <div className="tsrc"><h2>{r.n}{side === 'buy' ? '에서 사 오는 것' : '에 파는 것'}</h2><p className={r.amt ? 'big' : 'big nm'}>{r.amt ? <>{r.both2 && <small>둘 합쳐</small>}{r.amt}<small>원</small></> : r.what}</p>{r.amt && <p className="chw">{r.what}</p>}<p className="pone">{r.note}</p>{more}
    <Say who="삼성전기가 적은 것" x={r.me} /><Say who={`${r.n} 쪽이 적은 것`} x={r.them} />
    {r.t && window.PROKR?.co[r.t] && <button type="button" className="open" onClick={() => go(r.t)}>{r.n} 분기 숫자 보기</button>}</div>;
}
