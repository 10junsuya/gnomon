// 관심 회사 화면
import {CoA} from './find';
import all from './vsall.json';
import {useWatch} from './watch';
import {KR} from './store';
const L = all.labels, ix = k => L.findIndex(l => l.startsWith(k));
export default function Watch() {
  const [list, toggle] = useWatch();
  const rows = list.filter(t => all.co[t]), desk = list.filter(t => !all.co[t] && KR.test(t)), etc = list.length - rows.length - desk.length;
  return (
    <main className="page watch">
      <header className="mhd"><h1>관심 회사</h1>
        <p className="lead">{list.length ? `관심 회사 ${list.length}곳을 모아 두었어요. 이 브라우저에만 저장돼요.` : "회사 페이지의 '관심 회사에 추가'를 누르면 여기에 모여요."}</p></header>
      <div className="wide">
        {rows.length ? <div className="tblwrap"><table className="tbl">
          <thead><tr><th>회사</th><th>분야</th><th>최근 분기</th><th className="num">매출</th><th className="num">영업이익률</th><th className="num">매출 성장</th><th><span className="sr">빼기</span></th></tr></thead>
          <tbody>{rows.map(t => { const c = all.co[t], v = k => c.r[ix(k)]; return (
            <tr key={t}><th scope="row"><CoA t={t} n={c.n} /><span className="chip">{t}</span></th><td className="wrap">{v('분야')}</td><td>{v('최근 분기')}</td>
              <td className="num fig">{v('매출')}</td><td className="num fig">{v('영업이익률')}</td><td className="num fig">{v('매출, 1년 전')}</td>
              <td className="num"><button type="button" className="btn sm" onClick={() => toggle(t)} aria-label={c.n + ' 빼기'}>빼기</button></td></tr>); })}</tbody>
        </table></div>
        : !list.length && <div className="empty"><p>아직 추가한 회사가 없어요.</p><a className="btn sm" href="?s=home">회사 찾아보기</a></div>}
        {desk.length > 0 && <p className="note">데스크에서 더한 {desk.length}곳은 아직 회사 페이지가 없어 표에 넣지 못했어요. <a className="lk" href="?s=pro&p=co#v=day">데스크의 오늘</a>에서 볼 수 있어요.</p>}
        {etc > 0 && <p className="note">{etc}곳은 지금 노몬에 회사 페이지가 없어요.</p>}
        {rows.length >= 2 && <p className="note">두 회사를 나란히 보려면 <a className="lk" href={`?s=vs&a=${rows[0]}&b=${rows[1]}`}>회사 비교</a>로 가세요.</p>}
      </div>
    </main>);
}
