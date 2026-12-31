// 관심 회사 화면. 숫자는 회사 페이지와 같은 파일에서 온다
import {useEffect, useState} from 'react';
import LIST from './coindex.json';
import {CoA} from './find';
import {load, quarters, say, vals} from './colive';
import {quarter} from './metrics';
import {useWatch} from './watch';
import {KR} from './store';
const ONE = new Map(LIST.map(c => [c[0], c])), FIRST = ['005930', 'SKHY', '005380', 'NVDA', 'TSM', 'AAPL'].filter(t => ONE.has(t));
export default function Watch() {
  const [list, toggle] = useWatch(), [C, setC] = useState({});
  const rows = list.filter(t => ONE.has(t)), desk = list.filter(t => !ONE.has(t) && KR.test(t)), etc = list.length - rows.length - desk.length;
  useEffect(() => { rows.forEach(t => C[t] || load(t).then(c => setC(o => ({...o, [t]: c})), () => {})); }, [list.join()]);
  return (
    <main className="page watch">
      <header className="mhd"><h1>관심 회사</h1>
        <p className="lead">{list.length ? `${list.length}곳을 모아 두었어요. 이 브라우저에만 저장돼요.` : '담아 둔 회사의 최근 분기 숫자를 한 표에서 볼 수 있어요.'}</p></header>
      <div className="wide">
        {rows.length ? <div className="tblwrap"><table className="tbl ptbl">
          <thead><tr><th>회사</th><th>분야</th><th>분기</th><th className="num">매출</th><th className="num">영업이익률</th><th className="num">매출 성장</th><th><span className="sr">빼기</span></th></tr></thead>
          <tbody>{rows.map(t => { const c = C[t], q = quarters(c).at(-1), v = vals(c, q); return (
            <tr key={t}><th scope="row"><CoA t={t} n={ONE.get(t)[1]} /></th><td className="meta">{ONE.get(t)[2]}</td><td className="meta">{q ? quarter(q) : c ? (c.priv ? '비상장' : '아직 못 모았어요') : ''}</td>
              <td className="num fig" data-h="매출">{say('rev', v.rev, c?.q?.cur)}</td><td className="num fig" data-h="영업이익률">{say('opm', v.opm)}</td><td className="num fig" data-h="매출 성장">{say('g', v.g)}</td>
              <td className="num out"><button type="button" className="btn sm" onClick={() => toggle(t)} aria-label={ONE.get(t)[1] + ' 빼기'}>빼기</button></td></tr>); })}</tbody>
        </table></div>
        : !list.length && <section className="first"><h2>아직 담은 회사가 없어요</h2><ul>{FIRST.map(t => <li key={t}><p><CoA t={t} n={ONE.get(t)[1]} /><span>{ONE.get(t)[2]}</span></p><button type="button" className="btn sm" onClick={() => toggle(t)} aria-label={ONE.get(t)[1] + ' 담기'}>담기</button></li>)}</ul><p className="note"><a className="lk" href="?s=home">다른 회사 찾기</a></p></section>}
        {desk.length > 0 && <p className="note">데스크에서 더한 {desk.length}곳은 아직 회사 페이지가 없어 표에 넣지 못했어요. <a className="lk" href="?s=pro&p=co&v=day">데스크의 오늘</a>에서 볼 수 있어요.</p>}
        {etc > 0 && <p className="note">{etc}곳은 지금 노몬에 회사 페이지가 없어요.</p>}
        {rows.length >= 2 && <p className="note"><a className="lk" href={`?s=vs&a=${rows[0]}&b=${rows[1]}`}>{ONE.get(rows[0])[1]}, {ONE.get(rows[1])[1]} 나란히 보기</a></p>}
      </div>
    </main>);
}
