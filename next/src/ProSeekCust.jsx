// 회사 찾기의 '누구에게 파는 회사' 조건: 그렇게 말한 근거 줄을 그 자리에서 보여 준다 (find.js 의 cu, ck 와 같은 자료: public/fact/<종목>.js, custtab.json)
import {useFact, Quote, won} from './ProFact';
import CT from './custtab.json';
const nk = s => String(s || '').toLowerCase().replace(/\(주\)|㈜|주식회사|\(.*?\)|[\s.,]/g, '').replace(/^에스케이/, 'sk').replace(/^엘지/, 'lg'), dart = no => `https://dart.fss.or.kr/dsaf001/main.do?rcpNo=${no}`, ymd = d => (d?.length === 8 ? `${d.slice(0, 4)}년 ${+d.slice(4, 6)}월 ${+d.slice(6)}일` : '');
/* [{h 어디에, q 원문 줄, no 접수번호}] 셋까지. 끝난 계약은 근거로 쓰지 않는다 */
export function custRows(f, c, k, n) {
  const a = nk(n), hit = (name, code) => code === k || nk(name) === a || a.length > 2 && nk(name).includes(a), out = [], T = f.top || {}, live = new Set((f.deal || []).filter(d => d.k === 'con' && d.live).map(d => d.no));
  (T.r || []).forEach((r, i) => { const m = (T.nm || []).find(z => z[0] === i); if (m ? hit(m[1], m[2]) : hit(r[0], '')) out.push({h: '3분기보고서의 큰 고객 표', q: r[3], no: T.no}); });
  (f.tc?.r || []).filter(r => hit(r[0], r[1])).forEach(r => out.push({h: f.tc.s === 'q' ? '3분기보고서의 글' : '사업보고서의 글', q: r[7], no: f.tc.no || f.r}));
  (CT.r[c]?.r || []).filter(r => hit(r[0], r[1])).forEach(r => out.push({h: '3분기보고서의 매출처 표', q: r[5], no: CT.r[c].no}));
  (f.cust || []).filter(e => hit(e[0], e[1])).forEach(e => { e[2].slice(0, 2).forEach(r => out.push({h: `${f.y}년 사업보고서`, q: r[2], no: f.r})); e[3].filter(d => live.has(d[4])).sort((x, y) => (y[1] || 0) - (x[1] || 0)).slice(0, 2).forEach(d => out.push({h: '공급계약 공시', s: [d[0], d[1] ? `${won(d[1] / 1e8)} 원` : '금액은 공개하지 않음', d[3] ? `${ymd(d[3])}까지` : ''].filter(Boolean).join(', '), no: d[4]})); e[4].slice(0, 1).forEach(b => out.push({h: '상대 회사의 보고서', q: b[1]})); });
  const seen = new Set(); return out.filter(x => { const z = x.q || x.s; return z && !seen.has(z) && seen.add(z); }).slice(0, 3);
}
export function CustWhy({c, k, n}) {
  const f = useFact(c, 1); if (!f) return <p className="tno">근거 줄을 불러오는 중이에요.</p>; const R = custRows(f, c, k, n); if (!R.length) return <p className="tno">근거 문장은 공급망 탭에 있어요.</p>;
  return R.map((x, i) => <div key={i}><p className="tno">{x.h} {x.no && <a href={dart(x.no)} target="_blank" rel="noopener noreferrer">원문 보기</a>}</p>{x.q ? <Quote q={x.q} hit={n} /> : <p className="snum">{x.s}</p>}</div>);
}
