// 비교 화면: 지금 노몬 앱의 엔비디아 · AMD 비교에 있는 내용 그대로
import vs from './vs.json';

const names = vs.head.slice(1).map(h => h.replace(/\s+[A-Z.]+$/, ''));
const codes = vs.head.slice(1).map(h => h.split(/\s+/).pop());
const row = k => vs.rows.find(r => r[0].startsWith(k));
const num = v => { const n = parseFloat(String(v).replace(/[,%+]/g, '')); return isNaN(n) ? null : n; };
const NUMS = [['매출', '매출'], ['영업이익', '영업이익'], ['순이익', '순이익'], ['최근 4개 분기', '최근 4개 분기 매출 합'], ['영업이익률', '영업이익률'], ['매출, 1년 전', '매출 성장 (1년 전 같은 분기 대비)']];
const calc = k => row(k)[0].includes('계산값');
const split = s => s.split(/[,·]/).map(x => x.trim()).filter(Boolean);
const both = k => { const [a, b] = row(k).slice(1).map(split); return a.filter(x => b.includes(x)); };

function Pair({k, label}) {
  const r = row(k), a = num(r[1]), b = num(r[2]), max = Math.max(a || 0, b || 0) || 1;
  return (
    <tr>
      <th scope="row">{label}{calc(k) && <span className="chip">계산값</span>}</th>
      <td className="num fig">{r[1]}</td>
      <td className="bars" aria-hidden="true"><i style={{inlineSize: `${(a || 0) / max * 100}%`}} /><i className="b" style={{inlineSize: `${(b || 0) / max * 100}%`}} /></td>
      <td className="num fig">{r[2]}</td>
    </tr>);
}

export default function Versus() {
  const shared = [['사 오는 곳', both('사 오는 곳')], ['파는 곳', both('파는 곳')]];
  return (
    <main className="page vs">
      <header className="chd">
        <div>
          <a className="crumb" href="?s=co">{names[0]}</a>
          <h1>{names[0]}<span className="vsx">와</span>{names[1]}</h1>
          <p className="lead">{vs.lead}</p>
        </div>
        <div className="acts"><button type="button" className="btn">좌우 바꾸기</button><button type="button" className="btn pri">다른 회사 고르기</button></div>
      </header>
      <div className="wide">
        <section className="band" aria-labelledby="vn">
          <h2 id="vn">숫자로 나란히</h2>
          <div className="tblwrap"><table className="tbl vst">
            <thead><tr><th>항목</th><th className="num">{names[0]}<small>{row('최근 분기')[1]}</small></th><th><span className="sr">크기 비교</span></th><th className="num">{names[1]}<small>{row('최근 분기')[2]}</small></th></tr></thead>
            <tbody>{NUMS.map(([k, l]) => <Pair key={k} k={k} label={l} />)}</tbody>
          </table></div>
          <p className="key"><span><b className="ka" />{names[0]}</span><span><b className="kb" />{names[1]}</span><span>막대는 두 회사 중 큰 쪽을 기준으로 한 길이예요. 두 회사의 최근 분기가 달라요</span></p>
        </section>
        <div className="vcols">
          {[0, 1].map(i => (
            <section key={i} aria-labelledby={'v' + i}>
              <h2 id={'v' + i}><a href="?s=co">{names[i]}</a> <span className="chip">{codes[i]}</span></h2>
              <dl className="dl">{['분야', '하는 일', '돈은 어디서 버나', '사 오는 곳', '파는 곳', '정리된 제품'].map(k => <div key={k}><dt>{k}</dt><dd>{row(k)[i + 1]}</dd></div>)}</dl>
            </section>))}
        </div>
        <section className="shared" aria-labelledby="sh">
          <h2 id="sh">두 회사가 겹치는 곳</h2>
          <dl className="dl">{shared.map(([k, v]) => <div key={k}><dt>{k}</dt><dd>{v.length ? v.join(', ') : '겹치는 곳이 없어요'}</dd></div>)}</dl>
        </section>
        <ul className="notes"><li>{vs.note}</li></ul>
      </div>
    </main>);
}
