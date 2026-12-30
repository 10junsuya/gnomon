// Pro 공시 탭의 전문가용 표: 목록(머리줄로 정렬), 해마다(갈래 x 연도), 고친 것(정정 전과 후), 다가올 날짜, 보고서 글 변화
// 여섯 곳은 손으로 확인한 prohev.json, 나머지는 회사마다 public/evx/<코드>.js (tools/proevx.py). 글 변화는 public/txd (tools/prodiff.py)
import {useState, useEffect, Fragment} from 'react';
import {get as stored, set as store} from './store';
import {mgOf, plDays, stopEnd, marks, saidOf, payOf} from './mktday';
import {recOf, isGift, limOf, termOf, spanSay} from './evmore';
import {alive, overOf, leftOf, unkOf, partOf, cvtOf, leftDay, wasOf, wasTag, wasYo} from './live';
import H from './prohev.json';
import {evLine, rateOf, rawOf} from './evline';
import {hide} from './people'; import {eaOf} from './pledge';
import {whoOf, subCell} from './evwho';
import {verdict, stops} from './nowbig';
import {perfSay, manyOf} from './perfsay';
import {amtIn as amtOf} from './prodelta';
import {ASOF as ASOF_} from './live';
import './proev.css';

/* 회사 파일 하나를 부른다. 1 있음, 0 부르는 중, -1 없음 */
const asked = {}, bad = {};
export const missed = bad;   // 시험이 '파일 없음'을 알려 줄 때만 쓴다
export function useFile(dir, key, t, need = true) {
  const [, tick] = useState(0), id = `${dir}/${t}`, has = !need || !!window[key]?.[t];
  useEffect(() => { if (has || bad[id]) return; let on = true; asked[id] ||= new Promise(ok => { const s = document.createElement('script'); s.src = `./${id}.js`; s.onload = ok; s.onerror = () => { bad[id] = 1; ok(); }; document.head.append(s); }); asked[id].then(() => on && tick(n => n + 1)); return () => { on = false; }; }, [id, has]);
  return has ? 1 : bad[id] ? -1 : 0;
}
export const useEvx = t => useFile('evx', 'PROEVX', t, !H[t]);
/* 관심 기업처럼 여러 회사의 파일을 한 번에. 다 왔으면 1 */
export function useEvxs(L) {
  const [, tick] = useState(0), A = L.slice(0, 30), need = A.filter(t => !window.PROEVX?.[t] && !bad[`evx/${t}`]), k = need.join();
  useEffect(() => { if (!k) return; let on = true; Promise.all(k.split(',').map(t => { const id = `evx/${t}`; return asked[id] ||= new Promise(ok => { const s = document.createElement('script'); s.src = `./${id}.js`; s.onload = ok; s.onerror = () => { bad[id] = 1; ok(); }; document.head.append(s); }); })).then(() => on && tick(n => n + 1)); return () => { on = false; }; }, [k]);
  return k ? 0 : 1;
}

const NOW = ASOF_, Y = ['2021', '2022', '2023', '2024', '2025', '2026'];
export const K = {con: '공급계약', end: '계약 해지', lic: '기술 계약', recv: '받은 기술료', inv: '시설과 부동산', ma: '지분 취득과 합병', sell: '지분 처분', merge: '합병과 분할', div: '배당', buy: '자기 주식 취득', unbuy: '자기 주식 신탁 해지', burn: '자기 주식 소각', give: '자기 주식 처분', own: '최대주주 변경', pledge: '최대주주 주식 담보', raise: '새 주식과 전환사채', paid: '유상증자', cb: '전환사채와 교환사채', refix: '전환가액 조정', cbback: '사채 만기 전 취득', free: '무상증자', red: '감자', coco: '조건부 자본증권', loan: '단기차입금 증가', guar: '보증, 담보, 대여', law: '소송과 과징금', halt: '사고와 생산 중단', stop: '영업정지와 생산 중단', reorg: '회생과 부도', fraud: '횡령과 배임', loss: '손실 발생', mkt: '거래소 조치', ceo: '대표이사 변경', plan: '회사가 밝힌 계획', etc: '그 밖의 경영사항', perf: '잠정 실적'};
const G = [['사업', ['con', 'end', 'lic', 'recv']], ['투자', ['inv', 'ma', 'sell', 'merge']], ['주주', ['own', 'div', 'buy', 'unbuy', 'burn', 'give', 'pledge', 'ceo']], ['돈', ['raise', 'paid', 'cb', 'refix', 'cbback', 'free', 'red', 'coco', 'loan', 'guar']], ['위험', ['law', 'halt', 'stop', 'reorg', 'fraud', 'loss', 'mkt']], ['그 밖', ['plan', 'etc', 'perf']]];
const DAY = {con: '계약 끝', inv: '투자 끝', ma: '거래 마치는 날', sell: '거래 마치는 날', burn: '소각', guar: '보증 끝', raise: '돈 들어오는 날', paid: '돈 들어오는 날', cb: '사채 만기', merge: '합병, 분할 기일', free: '새 주식 상장', red: '새 주식 상장', buy: '취득 끝', give: '처분 끝', div: '배당금 지급', cbback: '사채 값 받는 날'}; const dn = i => (i.ty === 'guar' && /^금전/.test(i.t) ? '돌려받는 날' : DAY[i.ty]);
/* 한 갈래만 볼 때 갈래와 상대 칸 자리에 나오는 그 갈래의 칸: [이름, 원문에서 읽은 칸들] */
const COL = {cb: [['전환, 교환가액', '전환가액', '교환가액', '행사가액'], ['자금 용도', '자금 용도']], paid: [['새 주식', '새 보통주', '새 기타주식'], ['자금 용도', '자금 용도']], free: [['한 주에', '배정 (한 주에)'], ['배정 기준일', '배정 기준일']], red: [['자본금', '자본금'], ['사유', '사유']], merge: [['비율', '합병 비율', '분할 비율', '비율'], ['목적', '목적', '새 회사가 할 일']], own: [['바뀌기 전', '바뀌기 전'], ['바뀐 뒤', '바뀐 뒤']], law: [['제기한 날', '제기한 날', '확인한 날'], ['청구, 판결 내용', '청구 내용', '판결 내용']], stop: [['정지한 날', '정지한 날', '중단한 날'], ['사유', '사유']], buy: [['주식 수', '살 보통주'], ['목적', '목적']], give: [['주식 수', '팔거나 줄 보통주'], ['목적', '목적']], burn: [['주식 수', '소각할 보통주'], ['취득 방법', '취득 방법']], div: [['한 주에', '한 주에 (보통주)'], ['배당 기준일', '배당 기준일']], unbuy: [['해지한 날', '해지한 날'], ['사유', '사유']], reorg: [['법원, 기관', '법원', '기관'], ['사유', '사유', '내용']], ceo: [['바뀌기 전', '바뀌기 전'], ['바뀐 뒤', '바뀐 뒤']], con: [['지역', '판매·공급지역']], end: [['해지 사유', '해지 사유']], inv: [['목적', '투자 목적', '목적', '취득 목적']], ma: [['거래 뒤 지분', '거래 뒤 지분율']], sell: [['거래 뒤 지분', '거래 뒤 지분율']], guar: [['관계', '회사와의 관계']]};
/* 여섯 곳은 합병을 지분 취득과 한 갈래로 모아 뒀다 */
const kn = (t, k) => (H[t] ? K[k] : {ma: '지분과 영업 취득', sell: '지분과 자산 처분'}[k] || K[k]);
const cell = (i, c) => (i.ty === 'ceo' ? '' : hide(i.no, (c && i.raw?.find(([a]) => c.slice(1).includes(a))?.[1]) || ''));
const P2 = n => String(n).padStart(2, '0'), dd = d => (d ? `${d.slice(2, 4)}.${d.slice(4, 6)}.${d.slice(6)}` : ''), dart = no => `https://dart.fss.or.kr/dsaf001/main.do?rcpNo=${no}`, ms = d => Date.UTC(+d.slice(0, 4), +d.slice(4, 6) - 1, +d.slice(6)), days = (a, b) => Math.round((ms(b) - ms(a)) / 864e5);
export const won = v => { if (v > 0 && v < 1e8) return `${Math.round(v / 1e4).toLocaleString('ko-KR')}만`; const e = Math.round(v / 1e8), j = Math.floor(e / 1e4), r = e % 1e4; return v ? `${j ? `${j.toLocaleString('ko-KR')}조` : ''}${j && r ? ' ' : ''}${r || !j ? `${r.toLocaleString('ko-KR')}억` : ''}` : ''; };
const own6 = t => H[t] || [], SEEN = new WeakMap(), all = t => { const a = H[t] || window.PROEVX?.[t]?.i; if (!a) return []; let m = SEEN.get(a); if (!m) SEEN.set(a, m = a.map(i => { const w = hide(i.no, i.who), z = i.ty === 'loan' && limOf(i.no) === 1 ? i.t.replace('단기차입금 증가', '단기 차입 한도 늘림') : hide(i.no, i.t); return w === i.who && z === i.t ? i : {...i, who: w, t: z}; })); return m; }, now0 = t => window.PROEVX?.[t]?.d || NOW, wonOf = i => i.won || (i.amt ? won(i.amt) : eaOf(i) ? `${eaOf(i)[3] ? '최대 ' : ''}${won(eaOf(i)[0] * 1e8)}` : ''), last = i => { const d = i.fix?.at(-1)?.[0]; return d && d > i.d ? d : i.d; }, S = {d: last, amt: i => i.amt || (eaOf(i)?.[0] || 0) * 1e8, pct: i => i.pct || 0, end: i => i.end || '', fix: i => i.fix?.length || 0};
const has = (i, w) => !w || `${i.t} ${i.who || ''} ${i.sub || ''} ${i.title || ''} ${K[i.ty]}`.toLowerCase().includes(w.toLowerCase());
export const evFind = (t, id) => all(t).find(i => i.no === id || i.no0 === id || i.fix?.some(f => f[1] === id));
/* 마지막으로 고친 것 한 줄: 금액이면 앞뒤 금액, 아니면 날짜 */
const ENDW = (i => { const w = (i.fix || []).map(x => x[3] || '').find(z => /철회|해지|해제|취소/.test(z) && !/유보|사유 ?해소|소송|금액 ?(?:변경|정정)|잔액 ?정정/.test(z)); return w ? `나중에 고친 공시: ${w.replace(/\s*(?:으로 ?인한|로 ?인한|에 ?따른)\s*정정(?:공시)?(?: ?제출)?$/, '').trim().slice(0, 40)}` : ''; });   // 정정 공시로 물리거나 끝낸 계약
const fixOf = i => { const e = ENDW(i); if (e) return e; const f = i.fix?.at(-1); if (!f || last(i) === i.d) return ''; const wt = i.off ? '' : wasTag(i.no, i.ty); if (wt) return wt; const R = f[2] || [], a = R.find(x => /금액|총액/.test(x[0]) && !/대비|매출|자본/.test(x[0]) && !(i.ty === 'guar' && /채무 ?\(차입\)|채무금액|^차입/.test(x[0])) && amtOf(x[1]) > 0 && amtOf(x[2]) > 0 && won(amtOf(x[1])) !== won(amtOf(x[2]))), d = a ? null : R.find(x => /^\d{4}-\d\d-\d\d$/.test(x[1]) && /^\d{4}-\d\d-\d\d$/.test(x[2])), y = z => z.slice(2).replace(/-/g, '.'); return a ? `이번에 ${won(amtOf(a[1]))}에서 ${won(amtOf(a[2]))}으로 고침` : d ? `이번에 ${d[0].replace(/^.*?(?=[가-힣]+ ?(?:종료|시작|예정|끝)일?)/, '').slice(0, 16)} ${y(d[1])}에서 ${y(d[2])}로 고침` : (q => (q ? `이번에 ${q[0].replace(/\([^)]*\)|^\d+\.\s*/g, '').trim().slice(0, 18)} ${q[1]}에서 ${q[2]}으로 고침` : ''))(R.find(x => /주식|주수|수량|비율/.test(x[0]) && /^[\d,]{3,}(?:\.\d+)?$/.test((x[1] || '').trim()) && /^[\d,]{3,}(?:\.\d+)?$/.test((x[2] || '').trim()) && x[1] !== x[2])); };
const hard = i => +(['reorg', 'fraud', 'mkt'].includes(i.ty) && !i.sub && !i.off);
/* 지금 조건에 맞는 줄. 다른 화면에서 한 건을 눌러 들어오면 그 건이 꼭 보이게 조건을 푼다 */
export const evRows = (t, s) => { const a = all(t).filter(i => (s.k === 'all' || i.ty === s.k) && (s.y === 'all' || i.d.startsWith(s.y) || last(i).startsWith(s.y)) && has(i, s.w)), f = S[s.by] || S.d, m = s.up ? 1 : -1; return [...a].sort((x, y) => { const p = f(x), q = f(y); if (s.by === 'end' && (!p || !q)) return p ? -1 : q ? 1 : 0; return (p < q ? -1 : p > q ? 1 : 0) * m || (last(x) === last(y) ? hard(y) - hard(x) || (x.no < y.no ? 1 : x.no > y.no ? -1 : 0) : last(x) < last(y) ? 1 : -1); }); };   // 같은 날이면 회생, 부도, 횡령, 거래소 조치가 먼저, 그다음은 나중에 낸 것부터
/* 고친 줄: 무엇이, 전, 후, 차이 */
const D8 = s => { const m = /^(\d{4})-(\d\d)-(\d\d)$/.exec(s.trim()); return m && m[1] + m[2] + m[3]; }, NUM = s => { const x = s.trim().replace(/,/g, ''); return /^\d+(\.\d+)?$/.test(x) ? +x : null; };
const kindOf = (f, a, b) => (D8(a) || D8(b) ? 'date' : /금액|총액|가액|배당금|자금|잔액|매출|이익|지분/.test(f) && !/%|비율|주식수/.test(f) && (NUM(a) || NUM(b)) ? 'amt' : 'etc');
const gap = (f, a, b) => { const p = D8(a), q = D8(b); if (p && q) { const n = days(p, q); return n > 0 ? `${n.toLocaleString('ko-KR')}일 늦춤` : `${-n}일 당김`; } const x = NUM(a), y = NUM(b); if (kindOf(f, a, b) === 'amt' && x && y) { const r = (y / x - 1) * 100; return Math.abs(r) < .05 ? '거의 같음' : `${r > 0 ? '+' : '−'}${Math.abs(r).toFixed(1)}%`; } return !p && q ? '날짜 정해짐' : p && !q ? '날짜 못 정함' : ''; };
const show = (f, v) => (!v ? '글이 바뀜' : D8(v) ? dd(D8(v)) : kindOf(f, v, v) === 'amt' && NUM(v) >= 1e8 ? `${won(NUM(v))} 원` : v);
const fixes = (t, of = all) => of(t).flatMap(i => (i.fix || []).flatMap(([d, no, rs = []]) => rs.filter(z => !/시가 ?배당/.test(z[0])).map(([f, a, b], n) => ({i, d, no, f: f.replace(/\(원\)/g, '').replace(/^.*?내역\s*-?\s*(?=\S)/, '').trim() || f, a, b, n, kd: kindOf(f, a, b), gp: gap(f, a, b)})))).filter(x => !/자기자본대비|매출액대비|발행주식총수|자본금/.test(x.f.replace(/\s/g, ''))).sort((a, b) => (a.d < b.d ? 1 : -1));
/* 거래소 안내 본문에서 읽은 날(정리매매, 심사, 개선기간)도 한 줄씩 */
const nextM = t => marks(t).flatMap(x => { const i = evFind(t, x.no) || {no: x.no, ty: 'mkt', t: '거래소 안내'}; return x.k === 'liq' ? [{...i, end: x.d, day: '정리매매 시작'}, {...i, end: x.z, day: '정리매매 끝'}] : [{...i, end: x.d, day: {dec: '거래소가 정할 날', sub: '회사가 낼 날', imp: '개선기간 끝', stop: '매매 멈춤'}[x.k], who: x.w}]; }).filter(i => i.end >= now0(t));
const MGD = [[/주주를 정하는 날/, '받을 주주 정하는 날'], [/신청하는 마지막/, '청약 끝'], [/반대한다고/, '반대 알림 끝'], [/사 달라고/, '매수 청구 끝'], [/멈추는/, '매매 멈춤'], [/폐지/, '상장폐지'], [/상장되는/, '새 주식 상장'], [/./, '주주총회']];
const next = t => [...all(t).filter(i => i.end && i.end >= now0(t) && DAY[i.ty] && !i.off && alive(i.no)).map(i => (partOf(i.no) ? {...i, amt: 0, day: `${dn(i)}, ${cvtOf(i.no) ? '주식으로 바뀐 몫이 있음' : '일부는 갚음'}`} : leftOf(i.no) != null ? {...i, amt: leftOf(i.no), day: `${dn(i)}, ${leftDay(i.no)} 남은 금액`} : unkOf(i.no) ? {...i, day: `${dn(i)}, 처음 낸 금액`} : i)), ...all(t).filter(payOf).map(i => ({...i, end: payOf(i), day: '돈 들어옴'})), ...all(t).filter(i => recOf(i) >= now0(t)).map(i => ({...i, end: recOf(i), day: '배당 기준일'})), ...plDays(t).map(x => ({...(evFind(t, x.no) || {no: x.no, ty: 'pledge', t: '최대주주 주식 담보'}), amt: 0, end: x.d, day: '담보 기간 끝'})), ...stopEnd(t).map(x => ({...(evFind(t, x.no) || {no: x.no, ty: 'stop', t: '생산중단 공시'}), amt: 0, end: x.d, day: /입찰/.test(x.w) ? '입찰 제한 끝' : /생산/.test(x.w) ? '생산 재개(예정)' : '정지 끝'})), ...nextM(t), ...mgOf(t, all(t)).map(x => ({...(evFind(t, x.no) || {no: x.no, ty: 'merge', t: '합병, 주식교환 공시'}), amt: 0, end: x.d, day: MGD.find(([r]) => r.test(x.w))[1], who: x.w}))].sort((a, b) => (a.end < b.end ? -1 : 1));

/* 개요에서 한 갈래를 눌러 들어오면 그 갈래의 끝나지 않은 계약만 */
const nextOf = (t, s) => { const g = s.g && evLive(t).find(x => x.k === s.g); return g ? [...g.a].sort((a, b) => (a.end < b.end ? -1 : 1)) : next(t); };

export function EvhLeft({t, sel, setSel, noise}) {
  const a = all(t), inY = a.filter(i => (sel.y === 'all' || i.d.startsWith(sel.y)) && has(i, sel.w)), n = k => inY.filter(i => i.ty === k).length, set = o => setSel(s => ({...s, v: 'list', noise: false, ...o}));
  return <><label className="ehf"><span>공시 안에서 찾기</span><input type="search" value={sel.w} onChange={e => set({w: e.target.value})} placeholder="상대, 계약 이름" /></label>
    <section className="pl"><h3>기간</h3><ul className="ehy">{[['all', '전체'], ...[...Y].reverse().map(y => [y, y])].map(([y, x]) => <li key={y}><button type="button" aria-pressed={sel.y === y} onClick={() => set({y})}>{x}</button></li>)}</ul></section>
    <section className="pl"><h3>갈래</h3><ul><li><button type="button" aria-pressed={sel.k === 'all' && !sel.noise} onClick={() => set({k: 'all'})}>전체<small>{inY.length}</small></button></li>{G.flatMap(([, ks]) => ks).filter(k => n(k) || sel.k === k && a.some(i => i.ty === k)).map(k => <li key={k}><button type="button" aria-pressed={sel.k === k && !sel.noise} onClick={() => set({k})}>{kn(t, k)}<small>{n(k)}</small></button></li>)}
      {noise != null && <li><button type="button" aria-pressed={sel.noise} onClick={() => set({noise: !sel.noise})}>올해 단순 알림<small>{noise}</small></button></li>}</ul>{!H[t] && window.PROEVX?.[t]?.n > 0 && <p className="tnx">설명회, 주주총회 같은 알림 {window.PROEVX[t].n.toLocaleString('ko-KR')}건은 뺐어요.</p>}</section></>;
}

export function EvhTabs({t, sel, setSel}) {
  const n = {list: all(t).length, year: null, fix: new Set(fixes(t).map(x => x.no)).size, next: next(t).length, txt: undefined};
  return <div className="cxv" role="tablist" aria-label="보기">{[['list', '목록'], ['year', '연간'], ['fix', '고친 것'], ['next', '다가올 날짜'], ['txt', '보고서 글 변화']].filter(([k]) => n[k] !== 0 || k === 'next').map(([k, x]) => <button key={k} type="button" role="tab" aria-selected={sel.v === k} onClick={() => setSel(s => ({...s, v: k, noise: false, g: ''}))}>{x}{n[k] != null && <small>{n[k]}</small>}</button>)}</div>;
}

const Head = ({c, x, sel, setSel, r, p}) => <th scope="col" className={(r ? 'r' : '') + (p ? ' hp' : '')} aria-sort={sel.by === c ? (sel.up ? 'ascending' : 'descending') : undefined}><button type="button" onClick={() => setSel(s => ({...s, by: c, up: s.by === c ? !s.up : c === 'end'}))}>{x}</button></th>;
const Cut = ({v}) => <td className="w" title={v}>{v}</td>;
/* 원문을 못 받은 실적 공시: 뒤에 나온 보고서의 숫자 */
/* 자회사를 더한 재무 탭의 매출과 1% 넘게 다른 잠정 실적은 자회사를 뺀 숫자라고 밝힌다 (JW생명과학 567억과 627억). 같거나 모르면 말하지 않는다 */
const aloneOf = (t, i) => { const m = i.ty === 'perf' && !i.sub && /^잠정 실적, (\d{4})년 (\d)분기/.exec(i.t), P = window.PROKR, c = P?.co?.[t]; if (!m || c?.[3] !== '연결') return ''; const r = c[7]?.[P.Q.indexOf(`${m[1]}Q${m[2]}`) - c[6]]?.[0], z = /→ (−?)([\d,.]+)(조|억)/.exec((i.raw || []).find(x => x[0] === '매출')?.[1] || ''), v = z ? +z[2].replace(/,/g, '') * (z[3] === '조' ? 1e4 : 1) : null; return v && r > 0 && !z[1] && Math.abs(v / r - 1) > .01 ? `자회사를 뺀 숫자예요. 자회사를 더한 매출은 ${won(r * 1e8)} 원이에요. ` : ''; };
const lineOf = (t, i) => aloneOf(t, i) + ((i.ty === 'stop' && stops(t).find(x => x.no === i.no)?.s) || (i.ty === 'law' && verdict(i.no, 1) ? `${verdict(i.no, 1)}. ` : '') + evLine(i) || (i.u && i.ty === 'perf' ? perfSay(window.PROKR, t, i.d, i.t, {sub: i.sub, many: manyOf(all(t), i.d)}) : ''));
/* 금액 없는 같은 제목이 셋 넘으면 가장 새것 자리에 한 줄로 묶는다. 실적 공시는 모두 한 줄. 고른 줄이 든 묶음은 펴 둔다. seen 보다 뒤에 나온 것 위에 '지난번 본 뒤 몇 건' */
const nameG = i => (i.ty === 'perf' ? '실적 공시' : (i.ty === 'mkt' ? i.t : i.t.replace(/\s*\(.*$/, '').replace(/(해명), .*$/, '$1')).replace(/\.$/, '').trim()), keyG = i => (i.off || i.ty !== 'perf' && (i.amt || saidOf(i.no)) ? '' : `${i.ty}|${nameG(i)}|${i.sub || ''}`);
export function fold(t, a, op = {}, now = '', seen = '') {
  const G = {}; a.forEach(i => { const k = keyG(i); if (k) (G[k] ||= []).push(i); }); const out = [], did = new Set(), fresh = seen ? a.filter(i => last(i) > seen).length : 0; let bar = 0;
  for (const i of a) { if (fresh && !bar) { out.push({bar: `지난번 본 뒤 ${fresh}건`}); bar = 1; } if (bar === 1 && last(i) <= seen) { out.push({bar: '지난번까지 본 것'}); bar = 2; } const k = keyG(i), L = k && G[k]; if (L?.length > 2) { const on = op[k] ?? (k.startsWith('perf') ? false : L.some(x => x.no === now) && L[0].no !== now); if (!did.has(k)) { did.add(k); out.push({g: k, n: `${i.sub ? `자회사${i.sub === '자회사' ? '의' : ` ${i.sub}의`} ` : ''}${nameG(i)}`, L, on}); if (on) L.forEach(x => out.push({i: x})); } continue; } out.push({i}); }
  return out;
}
function List({t, sel, setSel, now}) {
  const [m, more] = useState(200), a = evRows(t, sel), L = a.filter(i => !i.x && !i.off), sum = L.reduce((s, i) => s + (i.amt || 0), 0), old = a.filter(i => i.old).length, none = L.filter(i => i.u).length, one = sel.k !== 'all' && !['perf', 'etc', 'halt', 'plan', 'mkt', 'ceo'].includes(sel.k), C0 = (sel.k !== 'all' && COL[sel.k]) || [], fill = c => c && a.some(i => cell(i, c)), C = fill(C0[0]) || fill(C0[1]) ? (fill(C0[0]) ? [C0[0], fill(C0[1]) ? C0[1] : null] : [C0[1]]) : null, N = now0(t), wide = i => !C || !(C[1] ? cell(i, C[1]) : i.who || i.sub), [op, setOp] = useState({}), [seen] = useState(() => (stored('evseen') || {})[t] || ''), newest = all(t).reduce((x, i) => (last(i) > x ? last(i) : x), ''), plain = sel.k === 'all' && !sel.w && sel.by === 'd', lines = plain ? fold(t, a, op, now?.no, sel.up ? '' : seen) : a.map(i => ({i})), at = Math.max(m, lines.findIndex(z => z.i && z.i.no === now?.no) + 1);
  useEffect(() => { if (newest) store('evseen', o => ({...o, [t]: newest})); }, [t, newest]);
  if (!a.length) return <p className="tnone">조건에 맞는 공시가 없어요. 기간이나 찾는 말을 바꿔 보세요.</p>;
  return <div className="eh"><table><colgroup><col className="c1" /><col className={C ? 'c2 k' : 'c2'} /><col /><col className={C?.[1] ? 'c4 k' : 'c4'} /><col className="c5" /><col className="c6" /><col className="c7" /><col className="c8" /></colgroup>
    <thead><tr><Head c="d" x={'낸 날'} sel={sel} setSel={setSel} /><th scope="col">{C ? C[0][0] : '갈래'}</th><th scope="col" colSpan={C ? 1 : 2}>내용</th>{C && <th scope="col">{C[1] ? C[1][0] : '상대'}</th>}<Head c="amt" x="금액(원)" sel={sel} setSel={setSel} r /><Head c="pct" x="크기" sel={sel} setSel={setSel} r p /><Head c="end" x={DAY[sel.k] || '끝나는 날'} sel={sel} setSel={setSel} r /><Head c="fix" x="고침" sel={sel} setSel={setSel} r /></tr></thead>
    <tbody>{lines.slice(0, at).map(z => { if (z.bar) return <tr key={z.bar} className="g"><th colSpan="8" scope="rowgroup">{z.bar}</th></tr>; if (z.g) return <tr key={`g${z.g}`} className="gp" onClick={() => setOp(o => ({...o, [z.g]: !z.on}))}><td>{dd(last(z.L[0]))}</td><td className="m">{kn(t, z.L[0].ty)}</td><th scope="row" colSpan="6"><button type="button" aria-expanded={z.on}>{z.n}, {z.L.length}번</button><small className="evl">처음 {dd(z.L.at(-1).d)}, 마지막 {dd(last(z.L[0]))}. 누르면 {z.on ? '접어요' : '모두 펼쳐요'}</small></th></tr>; const i = z.i, ln = lineOf(t, i) || (i.sub ? `${i.sub === '자회사' ? '자회사' : `자회사 ${i.sub}`}의 일` : i.u ? '제목만 받았어요' : ''); return <tr key={i.no} data-no={i.no} className={`${now?.no === i.no ? 'on' : ''}${i.off ? ' off' : ''}`} onClick={() => setSel(s => ({...s, id: i.no}))}><td title={last(i) > i.d ? `${dd(last(i))}에 고쳐 냄` : undefined}>{dd(last(i))}{last(i) > i.d && <small className="evl">처음 {dd(i.d)}</small>}</td>{C ? <Cut v={cell(i, C[0])} /> : <td className="m">{kn(t, i.ty)}</td>}<th scope="row" colSpan={wide(i) ? 2 : 1}><button type="button" title={i.t}>{i.off ? `${i.off}, ` : ''}{i.t}</button>{ln && <small className="evl" title={ln}>{ln}</small>}{fixOf(i) && <small className="evl">{fixOf(i)}</small>}{overOf(i.no)?.s && <small className="evl">{overOf(i.no).s}</small>}</th>{!wide(i) && (C?.[1] ? <Cut v={cell(i, C[1])} /> : <Cut v={i.who || i.sub || ''} />)}{i.u ? <td className="r"><a href={dart(i.no)} target="_blank" rel="noopener noreferrer" onClick={e => e.stopPropagation()}>원문 보기</a></td> : <td className="r n">{i.most ? '최대 ' : ''}{wonOf(i)}{rateCell(i) && <small className="rp">{rateCell(i)}</small>}</td>}<td className="r m hp" title={rateOf(i)}>{rateCell(i)}</td><td className={`r dt${i.end && i.end >= N && alive(i.no) ? '' : ' m'}`}>{overOf(i.no) ? (['held', 'rid', 'safe', 'void'].includes(overOf(i.no).k) ? '' : '끝남') : dd(i.end) || (i.ty === 'con' && termOf(i) ? spanSay(termOf(i).m) : '')}</td><td className="r m">{i.fix?.length || ''}</td></tr>; })}</tbody>
    {one && sum > 0 && <tfoot><tr><td colSpan="4">{L.length}건 합계{old > 0 && (H[t] ? `. 2021년 전에 처음 낸 ${old}건은 뺌` : '')}{none > 0 && `. 금액을 읽지 못한 ${none}건은 빠져 있어요`}</td><td className="r n">{won(sum)}</td><td colSpan="3" /></tr></tfoot>}</table>
    {lines.length > at && <button type="button" className="fmore" onClick={() => more(at + 300)}>나머지 {(lines.length - at).toLocaleString('ko-KR')}건 보기</button>}</div>;
}

function Year({t, sel, setSel}) {
  const a0 = all(t).filter(i => !i.x && !i.off), took = new Set(), mate = new Set(); if (!H[t]) a0.filter(i => i.old && i.amt).forEach(i => { const z = a0.find(z => z.u && !z.old && !took.has(z.no) && z.ty === i.ty && !z.sub === !i.sub && z.d <= i.d && z.d.slice(0, 4) === i.d.slice(0, 4) && i.t.replace(/\s/g, '').startsWith(z.t.replace(/ ?결정$|\s/g, '').slice(0, 5))); if (z) { took.add(z.no); mate.add(i.no); } });   // 제목만 받은 첫 공시와 금액을 읽은 고친 공시는 한 일이다(케이뱅크 유상증자)
  const a = a0.filter(i => !took.has(i.no) && (!i.old || H[t] || mate.has(i.no))), cell = (k, y) => { const b = a.filter(i => i.ty === k && i.d.startsWith(y)); return [b.length, b.reduce((s, i) => s + (i.amt || 0), 0), b.filter(i => i.amt).length]; }, go = (k, y) => setSel(s => ({...s, v: 'list', k, y, w: '', by: 'd', up: false, id: null}));
  return <div className="ey"><table><thead><tr><th scope="col">갈래</th>{Y.map(y => <th key={y} scope="col">{y}{y === '2026' && <small>{+now0(t).slice(4, 6)}월 {+now0(t).slice(6)}일까지</small>}</th>)}</tr></thead>
    {G.map(([g, ks]) => { const on = ks.filter(k => k !== 'perf' && a.some(i => i.ty === k)); return on.length > 0 && <tbody key={g}>{on.map((k, n) => { const c = Y.map(y => cell(k, y)), hi = c.every(x => x[2] === x[0]) || H[t] ? Math.max(...c.map(x => x[1])) : 0, hn = Math.max(...c.map(x => x[0])); return <tr key={k}><th scope="row">{kn(t, k)}{k === 'lic' && <small>가장 많이 받을 때</small>}{n < 0 && g}</th>{c.map(([m, v, r], j) => <td key={j}>{m > 0 && <button type="button" onClick={() => go(k, Y[j])}><i style={{height: `${Math.max(2, (hi ? v / hi : m / hn) * 26)}px`}} className={Y[j] === '2026' ? 'on' : ''} /><b>{v ? won(v) : `${m}건`}</b><small>{v ? (H[t] || r === m ? `${m}건` : `${m}건 중 ${r}건 읽음`) : ''}</small></button>}</td>)}</tr>; })}</tbody>; })}</table>
    <p className="tno">처음 공시한 해에 넣었고, 금액은 나중에 고친 것까지 반영한 지금 값이에요. {H[t] ? '2021년 전에 처음 낸 공시와, 자회사끼리 지분을 사고판 공시는 뺐어요.' : '처음 공시를 찾지 못한 고친 공시는 뺐어요. 금액은 원문을 읽은 공시만 더해서, 건수에 견줘 작을 수 있어요.'}{t === '000150' && ' 두산의 공급계약은 자회사 두산에너빌리티가 맺은 것이에요.'}{t === '009150' && ' 2023년 9월에는 미국 자동차 회사와 카메라 모듈 공급계약을 맺었다고 알렸지만, 금액은 정해지지 않았다고 적었어요. 그 밖의 경영사항에 있어요.'}</p></div>;
}

function Fix({t, sel, setSel, now}) {
  const f = fixes(t), none = all(t).filter(i => i.fix?.length && !i.fix.some(x => x[2]?.length)).length, a = f.filter(x => sel.fk === 'all' || x.kd === sel.fk), c = k => f.filter(x => x.kd === k).length;
  return <div className="eh"><div className="ehk" role="group" aria-label="무엇을 고쳤나">{[['all', '전체', f.length], ['date', '날짜', c('date')], ['amt', '금액', c('amt')], ['etc', '그 밖', c('etc')]].map(([k, x, n]) => <button key={k} type="button" disabled={!n} aria-pressed={sel.fk === k} onClick={() => setSel(s => ({...s, fk: k}))}>{x}<small>{n}</small></button>)}</div>
    <table className="fx"><colgroup><col className="c1" /><col /><col className="f3" /><col className="f4" /><col className="f4" /><col className="f6" /></colgroup><thead><tr><th scope="col">고친 날</th><th scope="col">공시, 처음 낸 날</th><th scope="col">고친 항목</th><th scope="col" className="r">고치기 전</th><th scope="col" className="r">고친 뒤</th><th scope="col" className="r">차이</th></tr></thead>
      <tbody>{a.map((x, j) => { const same = a[j - 1]?.no === x.no && a[j - 1].i === x.i; return <tr key={x.no + x.f + x.n} className={(now?.no === x.i.no ? 'on' : '') + (same ? ' in' : '')} onClick={() => setSel(s => ({...s, id: x.i.no}))}><td>{!same && dd(x.d)}</td><th scope="row">{!same && <button type="button" title={`${x.i.t}, ${dd(x.i.d)}에 처음 냄`}>{x.i.t}<small>{dd(x.i.d)}</small></button>}</th><td className="w" title={x.f}>{x.f}</td><td className="r w m" title={x.a}>{show(x.f, x.a)}</td><td className="r w" title={x.b}>{show(x.f, x.b)}</td><td className="r n">{x.gp}</td></tr>; })}</tbody></table>{none > 0 && <p className="tno">이 밖에 고친 공시가 있는 {none}건은 무엇을 고쳤는지 아직 읽지 못했어요. 목록에서 원문을 열어 보세요.</p>}</div>;
}

function Next({t, sel, setSel, now}) {
  const a = nextOf(t, sel), N = now0(t); let y = ''; if (!a.length) return <p className="tnone">받아 둔 공시에 적힌 다가올 날이 없어요.</p>;
  return <div className="eh">{sel.g && <p className="lead">{sel.g} {a.length}건, {won(a.reduce((x, i) => x + (i.amt || 0), 0))} 원만 보고 있어요. <button type="button" className="open" onClick={() => setSel(s => ({...s, g: '', id: null}))}>모두 보기</button></p>}<table className="nx"><colgroup><col className="c1" /><col className="n2" /><col className="n3" /><col /><col className="c4" /><col className="c5" /></colgroup><thead><tr><th scope="col">날짜</th><th scope="col" className="r">남은 날</th><th scope="col">무슨 날</th><th scope="col">공시</th><th scope="col">상대</th><th scope="col" className="r">금액(원)</th></tr></thead>
    <tbody>{a.map(i => { const h = i.end.slice(0, 4) !== y; y = i.end.slice(0, 4); return [h && <tr key={y} className="g"><th colSpan="6" scope="rowgroup">{y}년<small>{a.filter(x => x.end.startsWith(y)).length}건</small></th></tr>, <tr key={i.no + i.end + (i.day || '')} className={now?.no === i.no ? 'on' : ''} onClick={() => setSel(s => ({...s, id: i.no}))}><td>{dd(i.end)}</td><td className="r m">{i.end === N ? '오늘' : `${days(N, i.end).toLocaleString('ko-KR')}일`}</td><td className="m">{i.day || dn(i)}</td><th scope="row"><button type="button" title={i.t}>{i.t}</button></th><td className="w" title={i.who}>{i.who || i.sub || ''}</td><td className="r n">{wonOf(i)}</td></tr>]; })}</tbody></table><p className="tno">공시에 적힌 예정일이에요. 실제로는 앞당겨지거나 늦춰질 수 있고, 그때는 고친 공시가 나와요.</p></div>;
}
/* 지금 고른 건: 목록 밖의 것이면 맨 위 줄 */
export const evNow = (t, s) => { const f = s.id && evFind(t, s.id); if (s.v === 'fix') return f || fixes(t)[0]?.i; if (s.v === 'next') return f || nextOf(t, s)[0]; const a = evRows(t, s); return (f && a.find(i => i.no === f.no)) || a[0]; };
export function EvhMid({t, sel, setSel}) {
  const now = evNow(t, sel), V = {list: List, year: Year, fix: Fix, next: Next, txt: Txt}[sel.v] || List; return <V t={t} sel={sel} setSel={setSel} now={now} />;
}
/* 보고서 글 변화: 사업보고서 '이사의 경영진단'의 지난해와 올해 문장. 자리만 옮긴 문장과 숫자만 바뀐 문장은 세기만 한다 */
const TK = {add: '새로 생긴 문장', cut: '사라진 문장', chg: '바뀐 문장'};
const Mk = ({s, w, k}) => { const a = w.filter(x => x[0] === k).map(x => x.slice(1)).filter(Boolean); if (!a.length) return s; const r = new RegExp(`(${a.map(x => x.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|')})`, 'g'); return s.split(r).map((x, i) => (i % 2 ? <mark key={i}>{x}</mark> : x)); };
function Txt({t, sel, setSel}) {
  const on = useFile('txd', 'PROTXD', t), d = window.PROTXD?.[t], [m, more] = useState(15), tk = sel.tk || 'all';
  if (!on) return <p className="tnone">불러오는 중이에요.</p>;
  if (!d) return <p className="tnone">이 회사는 견줄 두 해의 글이 없거나 너무 짧아요.</p>;
  const n = k => d.L.filter(x => x[0] === k).length, L = d.L.filter(x => tk === 'all' || x[0] === tk);
  return <div className="etx"><div className="ehk" role="group" aria-label="문장 갈래">{[['all', '전체', d.L.length], ...Object.entries(TK).map(([k, x]) => [k, x, n(k)])].map(([k, x, c]) => <button key={k} type="button" disabled={!c} aria-pressed={tk === k} onClick={() => { setSel(s => ({...s, tk: k})); more(15); }}>{x}<small>{c}</small></button>)}</div>
    {!L.length ? <p className="tnone">뜻이 달라진 문장을 찾지 못했어요.</p> : <ol>{L.slice(0, m).map(([k, a, b, w, tp], i) => <li key={k + i}><h3>{TK[k]}{tp && <small>{tp}</small>}</h3>{a && <p className="old"><Mk s={a} w={w} k="-" /></p>}{b && <p><Mk s={b} w={w} k="+" /></p>}</li>)}</ol>}
    {L.length > m && <button type="button" className="fmore" onClick={() => more(m + 15)}>나머지 {L.length - m}개 보기</button>}</div>;
}
export function TxtSide({t}) {
  const on = useFile('txd', 'PROTXD', t), d = window.PROTXD?.[t]; if (!on || !d) return null; const y = d.d.map(x => `${x.slice(0, 4)}년 ${+x.slice(4, 6)}월`);
  return <div className="tsrc"><h2>사업보고서의 이사의 경영진단</h2><p className="chw">{y[0]}에 낸 글과 {y[1]}에 낸 글</p><div className="oline erw txs">{[['달라진 문장', d.m], ['그대로인 문장', d.same], ['숫자만 바뀐 문장', d.num]].map(([a, b]) => <div key={a}><span>{a}</span><b>{b.toLocaleString('ko-KR')}개</b></div>)}</div>
    <p className="tno">제품, 거래처, 소송, 투자처럼 새 낱말이 든 문장을 위에 뒀어요. 자리만 옮긴 문장, 숫자만 바뀐 문장, 회계 정형 문구는 뺐어요.{d.m > d.L.length && ` 달라진 문장 가운데 ${d.L.length}개를 보여요.`} 같은 문장이 보고서의 다른 곳으로 옮겨 갔을 수 있으니 중요한 것은 원문에서 확인하세요.</p>
    {[1, 0].map(n => <a key={n} className="open" href={dart(d.r[n])} target="_blank" rel="noopener noreferrer">{y[n]} 사업보고서 열기</a>)}</div>;
}
/* 위아래 화살표로 줄 옮기기 */
export const evStep = (t, s, n) => { const a = s.v === 'fix' ? fixes(t).filter(x => s.fk === 'all' || x.kd === s.fk).map(x => x.i).filter((x, i, l) => l.indexOf(x) === i) : s.v === 'next' ? nextOf(t, s) : evRows(t, s), now = evNow(t, s), i = a.findIndex(x => x.no === now?.no); return a[Math.min(Math.max(i + n, 0), a.length - 1)]?.no || null; };
/* 엑셀로 받을 표 */
/* 표의 크기 칸. 자회사 일은 이 회사 연결 기준만 */
const rateCell = i => subCell(i) ?? (rateOf(i) ? rateOf(i).replace('공시에 적힌 ', '').replace('최근 ', '').replace('증자 전 주식', '증자 전').replace('의 ', ' ') : '');
export const evSheet = (t, s) => [['처음 낸 날', '갈래', '내용', '상대', '금액(원)', '크기(%)', '무엇에 견준', '이 회사 연결 기준(%)', '끝나는 날', '고친 횟수', '마지막으로 고친 날', '원문'], ...evRows(t, s).map(i => [i.d, K[i.ty], i.t, i.who || i.sub || '', i.amt || '', i.pct || '', i.of ? `${i.sub && whoOf(i.no) ? `${whoOf(i.no).n} ` : ''}${i.of}` : '', whoOf(i.no)?.p ?? '', i.end || '', i.fix?.length || 0, last(i) > i.d ? last(i) : '', dart(i.no)])];

/* 오른쪽: 이 공시의 처음부터 지금까지, 고친 것, 원문 줄 */
const RY = {con: '계약', inv: '투자', ma: '거래', sell: '거래', guar: '기간'};
export function EvhSide({t, i, more, go}) {
  if (!i) return null; const L = [[i.d, i.old ? '고친 공시부터 모음' : '처음 공시', i.no0 || i.no, []], ...(i.fix || []).filter(f => f[1] !== (i.no0 || i.no)).map(([d, no, rs = [], why]) => [d, '고친 공시', no, rs, why])]; const N = i.d > NOW ? i.d : NOW;
  return <div className="tsrc"><h2>{i.t}</h2>{lineOf(t, i) && <p className="pone">{lineOf(t, i)}</p>}{overOf(i.no)?.s && <p className="pone">{overOf(i.no).s} <a className="open" href={dart(overOf(i.no).no)} target="_blank" rel="noopener noreferrer">{overOf(i.no).k === 'cbq' ? '3분기보고서' : ['held', 'void', 'rid', 'clr', 'safe', 'gone'].includes(overOf(i.no).k) ? '그 공시' : '끝냈다는 공시'}</a></p>}{cvtOf(i.no) && <p className="pone">{cvtOf(i.no).s} 아래 금액은 처음 낸 금액이에요.</p>}{partOf(i.no) && !cvtOf(i.no) && <p className="pone">3분기보고서에 일부는 갚거나 바뀌었다고 적혀 있어요. 남은 금액은 찾지 못했어요. 아래 금액은 처음 낸 금액이에요.</p>}{unkOf(i.no) && <p className="pone">9월 말에 얼마가 남아 있는지는 보고서에서 확인하지 못했어요. 아래 금액은 처음 낸 금액이에요.</p>}{leftOf(i.no) != null && <p className="pone">처음 낸 금액 가운데 {leftDay(i.no)}에 남은 것은 {won(leftOf(i.no))}이에요.</p>}{!i.off && wasOf(i.no) && wasYo(i.no, i.ty, v => `${won(v * 1e8)} 원`).length > 0 && <p className="pone">{wasYo(i.no, i.ty, v => `${won(v * 1e8)} 원`).join(' ')}</p>}{i.off && <p className="chw">{i.off === '철회' ? '거둬들인 공시예요 (철회)' : i.off === '부결' ? '주주총회에서 통과되지 못해 없던 일이 됐어요 (부결)' : '맺은 계약이 끊긴 공시예요 (계약 해지나 취소)'}</p>}{wonOf(i) && <p className="big">{i.most ? '최대 ' : ''}{wonOf(i)}<small>원</small></p>}<p className="chw">{[rateOf(i), i.sub && `${i.sub}가 낸 것`.replace(/([가-힣])가 낸/, (m, c) => `${c}${(c.charCodeAt(0) - 44032) % 28 ? '이' : '가'} 낸`), i.old && (i.old === 1 ? '전에 낸 공시를 고친 것' : `${String(i.old).slice(0, 4)}년에 처음 낸 공시`)].filter(Boolean).join(', ')}</p>
    <ol className="thr">{L.map(([d, a, no, rs, why]) => <li key={no}><time>{d.slice(0, 4)}년 {+d.slice(4, 6)}월 {+d.slice(6)}일</time><b><a href={dart(no)} target="_blank" rel="noopener noreferrer">{a}</a></b>{why && <p>{why}</p>}{!rs.length && a === '고친 공시' && <p>무엇을 고쳤는지는 원문에서 보세요.</p>}{rs.filter(z => !/시가 ?배당/.test(z[0])).length > 0 && <dl className="chg">{rs.filter(z => !/시가 ?배당/.test(z[0])).map(([f, x, y], n) => <div key={n}><dt>{f.replace(/\(원\)/g, '')}</dt><dd>{(x || y) && <s>{show(f, x)}</s>} {show(f, y)}{gap(f, x, y) && <em>{gap(f, x, y)}</em>}</dd></div>)}</dl>}</li>)}
      {i.end && i.end > L.at(-1)[0] && alive(i.no) && <li className={i.end > N ? 'fut' : ''}><time>{i.end.slice(0, 4)}년 {+i.end.slice(4, 6)}월 {+i.end.slice(6)}일</time><b>{dn(i) || '끝날 예정'}</b>{i.e0 && i.e0 !== i.end && <p>처음에는 {dd(i.e0)}이었어요. {gap('', `${i.e0.slice(0, 4)}-${i.e0.slice(4, 6)}-${i.e0.slice(6)}`, `${i.end.slice(0, 4)}-${i.end.slice(4, 6)}-${i.end.slice(6)}`)}</p>}</li>}</ol>
    {i.u && <p className="tno">{kn('', i.ty)} 공시예요. 아직 원문을 표로 읽어 오지 못해서 금액과 상대를 적지 않았어요. 아래에서 원문을 열어 보세요.</p>}{i.late === 1 && <p className="tno">마지막으로 고친 공시는 읽지 못해서, 그 앞 공시의 값을 보여 줘요.</p>}{more}{rawOf(i).length > 0 && <><h3>원문</h3><div className="oline erw">{rawOf(i).map(([a, b]) => <div key={a} className={String(b).length > 60 ? 'long' : ''}><span>{a}</span><b>{b}</b></div>)}</div></>}
    <a className="open" href={dart(i.no)} target="_blank" rel="noopener noreferrer">{i.fix ? '마지막으로 고친 공시 열기' : '공시 원문 열기'}</a>{go}</div>;
}

/* 개요가 쓰는 것: 분기가 끝난 뒤의 큰 공시, 숫자를 고친 공시, 아직 끝나지 않은 계약과 투자 */
export const evAfter = (t, d) => own6(t).filter(i => i.d > d && i.amt && !['div', 'give'].includes(i.ty)).sort((a, b) => b.amt - a.amt);
export const evFixed = (t, d) => { const o = {}; fixes(t, own6).filter(x => x.d > d && x.kd === 'amt' && NUM(x.a) && NUM(x.b) && Math.abs(NUM(x.b) / NUM(x.a) - 1) >= .01).forEach(x => { const g = Math.abs(NUM(x.b) / NUM(x.a) - 1); if (!o[x.no] || g > o[x.no].g) o[x.no] = {...x, g}; }); return Object.values(o); };
export const evLive = t => { const g = {}; own6(t).filter(i => ['con', 'inv', 'ma'].includes(i.ty) && i.end > NOW && alive(i.no) && (i.amt || i.ty === 'ma') && !(i.ty === 'ma' && i.sub)).forEach(i => { const k = i.ty === 'con' ? i.t.replace(/ ?\d+(척|기)$/, '').replace(/^초대형 원유운반선$/, '초대형 유조선').replace(/^초대형 LPG.*/, 'LPG 운반선') : i.no; (g[k] ??= {k, ty: i.ty, a: []}).a.push(i); }); return Object.values(g).map(x => ({...x, amt: x.a.reduce((s, i) => s + (i.amt || 0), 0), s: x.a.map(i => i.s || i.d).sort()[0], e: x.a.map(i => i.end).sort().at(-1), next: x.a.map(i => i.end).sort()[0]})).sort((a, b) => b.amt - a.amt); };

export const evAll = own6, evEvery = all;
/* 손으로 모은 여섯 곳은 갈래 이름이 달라서, 받아 둔 공시 줄을 바탕으로 하고 거기 없는 것만 더한다. '지난 2년에 같은 일이 있었나'를 셀 때 쓴다 (한화오션 생산중단 2025년 9월, 10월) */
export const evBoth = t => { const a = all(t), b = H[t] ? window.PROEVX?.[t]?.i || [] : []; if (!b.length) return a; const N = i => [i.no, i.no0, ...(i.fix || []).map(f => f[1])].filter(Boolean), S = new Set(b.flatMap(N)); return [...b, ...a.filter(i => !N(i).some(n => S.has(n)))]; };
export const lastOf = last;
