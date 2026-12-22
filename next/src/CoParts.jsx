// 회사 페이지의 여러 자리에서 같이 쓰는 부품: 그림, 이름표, 세대 흐름, 동전 100개
import {coHref} from './find';

export const Art = ({c, k}) => (k && k !== 'none' && c.art[k] ? <svg className="art" viewBox="0 0 120 80" aria-hidden="true" dangerouslySetInnerHTML={{__html: c.art[k]}} /> : null);
export const Plate = ([n, t, d, kr]) => (
  <li key={n + d} className={kr ? 'kr' : ''}>{t ? <a href={coHref(t)}><b>{n}</b><span>{d}</span></a> : <><b>{n}</b><span>{d}</span></>}</li>);

export function Gens({g}) {
  const steps = g?.steps || []; if (!steps.length) return null;
  return (
    <section className="band"><h2>{g.title || '세대 흐름'}</h2>
      <ol className="gens steps" style={{gridTemplateColumns: `repeat(${steps.length}, minmax(0, 1fr))`}}>{steps.map(s => (
        <li key={s[0]} className={s[2] === 'now' ? 'now' : s[2] === 'plan' ? 'plan' : ''}><b>{s[0]}</b><span>{s[1]}</span></li>))}</ol>
      {g.note && <p className="note">{g.note}</p>}</section>);
}

/* 동전 100개: 번 돈을 동전 100개로 놓고 누가 냈고 어디에 썼고 몇 개가 남는지. 입체 선 그림, 한 더미는 열 개 */
const share = (a, sum, n) => {   // 합이 꼭 n 이 되게 나눈다
  const r = a.map(v => (v / sum) * n), f = r.map(Math.floor); let left = n - f.reduce((x, y) => x + y, 0);
  r.map((v, i) => [v - f[i], i]).sort((x, y) => y[0] - x[0]).forEach(([, i]) => { if (left-- > 0) f[i]++; }); return f;
};
function Coins({n, k, over = 0}) {   // over: 끝에서부터 모자란 돈으로 칠할 개수
  const RX = 17, RY = 7, T = 5.4, W = 40, H = 72, cols = Math.max(1, Math.ceil(n / 10)), out = [];
  for (let i = 0; i < n; i++) {
    const x = (Math.floor(i / 10) + 0.5) * W, y = H - RY - 2 - (i % 10) * T, c = i >= n - over ? 'lack' : k;
    out.push(<g key={i} className={c}><path d={`M${x - RX},${y - T} V${y} A${RX},${RY} 0 0 0 ${x + RX},${y} V${y - T}`} /><ellipse cx={x} cy={y - T} rx={RX} ry={RY} /></g>);
    if (i === n - 1 || i % 10 === 9) out.push(<ellipse key={'r' + i} className="rim" cx={x} cy={y - T} rx={RX - 4.5} ry={RY - 2.2} />);
  }
  return <svg className="coins" viewBox={`0 0 ${cols * W} ${H}`} style={{inlineSize: `calc(${cols} * var(--coin))`, aspectRatio: `${cols * W} / ${H}`}} aria-hidden="true">{out}</svg>;
}
export function Hundred({s, won}) {
  const tot = a => a.reduce((x, m) => x + m[1], 0), keep = s.out.find(o => o[0] === '본업 이익'), rev = keep ? tot(s.out) : tot(s.mix);
  const spend = Math.round((tot(s.out) / rev) * 100), U = won ? '원' : /유로/.test(s.mix[0][2]) ? '유로' : '달러', O = won ? '원을' : U + '를', I = won ? '원이' : U + '가', Y = won ? '원이에요' : U + '예요';
  const flip = spend > 200, got = Math.max(1, Math.round(10000 / spend));   // 번 돈의 두 배 넘게 쓰는 회사는 쓰는 돈을 동전 100개로 놓아요
  const inn = share(s.mix.map(m => m[1]), tot(s.mix), flip ? got : 100), out = share(s.out.map(o => o[1]), tot(s.out), flip ? 100 : Math.max(100, spend));
  const lack = flip ? 100 - got : Math.max(0, spend - 100); let rest = lack; const over = out.map(() => 0);
  for (let i = out.length - 1; i >= 0 && rest > 0; i--) { over[i] = Math.min(out[i], rest); rest -= over[i]; }
  const kept = keep ? out[s.out.indexOf(keep)] : 0;
  const Group = ({name, n, t, who, k, ov}) => <li className={n ? k : k + ' tiny'}><Coins n={n || 1} k={k} over={ov} /><div><b>{name}</b><strong>{n || '1 미만'}{n ? U : ''}</strong>{!t.includes('%') && <span>{t}</span>}{who && <small>{who}</small>}</div></li>;
  return (
    <figure className="hund">
      <h3 className="big">{flip ? <>100{O} 쓸 때 {got}{O} 벌어요</> : lack ? <>100{O} 버는 동안 {spend}{O} 써요</> : <>100{O} 벌면 {kept}{I} 남아요</>}</h3>
      <h4>{flip ? `${got}${O} 내는 곳` : `100${O} 내는 곳`}</h4>
      <ul>{s.mix.map((m, i) => <Group key={m[0]} name={m[0]} n={inn[i]} t={m[2]} k="in" />)}</ul>
      <h4>{lack ? `쓰는 곳, 노란 동전 ${lack}개는 번 돈을 넘겨 쓴 돈` : '쓰는 곳과 남는 돈'}</h4>
      <ul>{s.out.map((o, i) => <Group key={o[0]} name={o[0] === '본업 이익' ? '남는 돈 (본업 이익)' : o[0]} n={out[i]} t={o[2]} who={o[3]} k={o[0] === '본업 이익' ? 'keep' : 'out'} ov={over[i]} />)}</ul>
      <figcaption className="note">동전 하나가 1{U}, 한 더미가 10{Y}. {s.note.replace(/[.]?$/, '.')}</figcaption>
    </figure>);
}
