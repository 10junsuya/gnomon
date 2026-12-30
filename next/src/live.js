// 공시에 적힌 일이 지금도 살아 있나. 표는 live.json (tools/live.py). 개요, 오늘, 공시, 질문, 대본이 이것만 읽는다
//   overOf(접수번호) → 끝났으면 {k, d 끝난 날, no 끝냈다는 공시, why, s '해요' 문장, say '습니다' 문장}, 살아 있으면 null.   k: trust 자기 주식 신탁 해지, con 공급계약 해지, quit 거둬들임, brk 최대주주 계약이 깨짐, pfr 담보가 풀림, cb 사채를 만기 전에 다 사들임, law 소송이 끝남, held 법원이 처분을 멈춰 둠, void 처분이 없어짐, rid 과징금을 취소하는 판결, clr 보증이 풀림, safe 중대재해가 아님, gone 신청을 거둬들임 (tools/evnow.py), cbq 9월 말 미상환 표에 없는 사채(갚았거나 주식으로 바뀜), trust? 해지 공시는 있는데 어느 신탁인지 모름(앞날로 말하지 않는다. 문장은 빈다)
//   alive(접수번호) → 앞날이나 지금 일로 말해도 되나   lawOf(접수번호) → 소송을 낸 공시의 뒤: {st: drop 거둬들임, fin 끝남, rule 판결은 났고 더 다툴 수 있음, again 다시 다툼, d, no} 또는 null
//   leftOf(접수번호) → 일부만 남은 사채면 9월 말에 남은 원, 아니면 null   freeOf(종목) → 관리종목에서 풀렸으면 {d 날(모르면 ''), q 원문, s, say}
//   courtOf(접수번호) → 영업정지, 입찰 제한 처분을 다투는 소송의 판결 {r: lose|win, n 심급, d, q 원문, s, say} 또는 null
// 시험: node tools/test_live.mjs
import L from './live.json' with {type: 'json'};
export const ASOF = L.asof; const md = d => `${d.slice(0, 4) === ASOF.slice(0, 4) ? '' : `${d.slice(0, 4)}년 `}${+d.slice(4, 6)}월 ${+d.slice(6)}일`;
const yo = t => t.replace(/했습니다/g, '했어요').replace(/냈습니다/g, '냈어요').replace(/였습니다/g, '였어요').replace(/([^\s]*[았었겠졌])습니다/g, '$1어요').replace(/습니다/g, '어요').replace(/입니다/g, '이에요');
export const lawOf = no => { const z = L.law[no]; return z ? {st: z[0], d: z[1], no: z[2]} : null; };
/* 줄 앞에 붙이는 짧은 말 */
const TAG = {held: '법원이 처분을 멈춰 둠', void: '처분이 없어짐', rid: '취소 판결이 남', clr: '보증이 풀림', safe: '중대재해가 아니었음', gone: '신청을 거둬들임', con: '해지됨', quit: '거둬들임', brk: '계약이 깨짐', pfr: '담보가 풀림', cb: '회사가 다 되사들임', law: '다툼이 끝남', trust: '신탁을 끝냄'};
export function overOf(no) {
  const z = L.over[no]; if (!z || z[0] === 'part') return null; const [k, d, by, why = '', amt = 0] = z, D = md(d), plan = d > ASOF, full = /완료|소진/.test(why);
  const say = k === 'trust' ? `${full ? '정한 만큼 다 사서 ' : /만료/.test(why) ? '기간이 끝나 ' : ''}${D}에 신탁을 끝${plan ? '내기로 했습니다' : '냈습니다'}.` : k === 'con' ? `이 계약은 ${D}에 해지됐다고 공시했습니다.` : k === 'brk' ? `이 계약은 ${D}에 깨졌다고 공시했습니다.` : k === 'pfr' ? `이 담보는 ${D}에 모두 풀렸다고 공시했습니다.` : k === 'quit' ? `이 결정은 ${D}에 거둬들였습니다.` : k === 'cb' ? `이 사채는 ${D}까지 회사가 만기 전에 다 사들였습니다.` : k === 'cbq' ? (why === 'away' ? '3분기보고서에서 이 사채를 찾지 못했습니다. 남아 있는지는 확인하지 못했습니다.' : why === 'paid' ? '이 사채는 9월 말까지 갚거나 주식으로 바뀌어 남아 있지 않습니다.' : '이 사채는 3분기보고서의 9월 말 남은 사채에 없습니다.') : k === 'held' ? `법원이 판결이 날 때까지 이 처분을 멈춰 두었다고 ${D}에 공시했습니다.` : k === 'void' ? `이 처분은 취소돼 없어졌다고 ${D}에 공시했습니다.` : k === 'rid' ? `이 과징금을 취소하는 판결을 받았다고 ${D}에 공시했습니다. 상대가 다시 다투거나 과징금을 다시 매길 수 있다고 적었습니다.` : k === 'clr' ? `이 보증이나 담보는 풀렸다고 ${D}에 공시했습니다.` : k === 'safe' ? `조사한 결과 중대재해가 아니었다고 ${D}에 공시했습니다.` : k === 'gone' ? `낸 쪽이 신청을 거둬들였다고 ${D}에 공시했습니다.` : k === 'law' ? (why === 'drop' ? `이 소송은 낸 쪽이 거둬들였다고 ${D}에 공시했습니다.` : `이 다툼은 법원의 결정이 났다고 ${D}에 공시했습니다.`) : '';
  return {k, d, no: by, why, amt, say, s: yo(say), tag: TAG[k] || ''};
}
export const alive = no => !overOf(no);
const UNK = new Set(L.unk || []); export const unkOf = no => UNK.has(no);   // 9월 말에 얼마가 남았는지 보고서에서 확인하지 못한 사채. 금액은 처음 낸 것이라고 말한다 (미코 제16회)
export const leftOf = no => L.left?.[no] || null, partOf = no => L.left?.[no] === 0;   // partOf: 일부는 갚았는데 남은 금액을 모름
export function freeOf(t) { const z = L.free?.[t]; if (!z) return null; const say = `${z[0] ? `${md(z[0])}에 ` : ''}관리종목에서 풀렸다고 보고서에 적었습니다.`; return {d: z[0], q: z[1], say, s: yo(say)}; }
export function courtOf(no) { const z = L.court?.[no]; if (!z) return null; const [r, n, d, q] = z, say = `처분을 거둬 달라고 낸 소송은 ${d ? `${md(d)} ` : ''}${n}심에서 ${r === 'lose' ? '졌' : '이겼'}습니다.`; return {r, n, d, q, say, s: yo(say)}; }
/* 9월 말 뒤에 주식으로 바꿔 달라는 청구가 있었던 사채. 얼마인지는 공시 제목에 없다 (비츠로시스 제13회) */
export const cvtOf = no => { const z = L.cvt?.[no]; return z ? {d: z[0], no: z[1], s: `${md(z[0])}에 주식으로 바꿔 달라는 청구가 있었다고 공시했어요. 얼마가 남았는지는 그 공시의 제목에 없어요.`} : null; };
export const leftDay = no => (L.lq?.[no] ? md(L.lq[no]) : '9월 말');   // 남은 금액을 읽은 날
/* 주식을 줄이거나 합치느라 지금 거래가 멈춰 있으면 멈춘 날 (비츠로시스 12월 16일). X 는 그 회사의 공시 줄 */
export function haltOf(X) { const i = (X || []).find(i => i.ty === 'mkt' && /거래 ?정지/.test(i.t) && /자본감소|감자|병합/.test(i.t) && !/해제/.test(i.t) && !i.nx && !i.off && /상장일 전일|변경상장/.test(rw(i, '풀리는 때')) && rw(i, '멈춘 때').slice(0, 10).replace(/-/g, '') <= ASOF && i.d >= `${ASOF.slice(0, 4)}0101`), d = i && rw(i, '멈춘 때').slice(0, 10).split('-'); return d ? `${+d[1]}월 ${+d[2]}일` : ''; }
const rw = (i, k) => (i?.raw || []).find(x => x[0] === k)?.[1] || '';
/* ── 고쳐 낸 공시의 처음 값 ── 표는 was.json (tools/was.py). 개요, 오늘, 공시, 질문, 대본이 이것만 읽는다 (한국정보공학 348억 → 258억, 화승코퍼레이션 370억 → 479억)
   wasOf(접수번호) → {a0 처음 억, a 지금 억, d 금액이 바뀐 날, up, k 1 이면 처음이 아니라 고치기 바로 앞 금액, e0 처음 끝나는 날, e 지금, de 그날이 바뀐 날} 또는 null. 금액은 3%, 날은 4주 넘게 바뀐 것만
   wasSay(접수번호, 갈래, 금액을 적는 법) → '습니다' 문장들 (금액, 끝나는 날), wasTag → 줄에 붙이는 짧은 말 */
import W9 from './was.json' with {type: 'json'};
const dn9 = (a, b) => Math.round((Date.UTC(+b.slice(0, 4), +b.slice(4, 6) - 1, +b.slice(6)) - Date.UTC(+a.slice(0, 4), +a.slice(4, 6) - 1, +a.slice(6))) / 864e5), won9 = v => { const a = Math.round(v); return (a >= 1e4 ? `${Math.floor(a / 1e4)}조${a % 1e4 ? ` ${(a % 1e4).toLocaleString('ko-KR')}억` : ''}` : v >= 10 ? `${a.toLocaleString('ko-KR')}억` : `${v.toFixed(1)}억`) + ' 원'; };
export function wasOf(no) {
  const z = W9.c[no] || W9.c[W9.k[no]]; if (!z) return null; const [a0, a, d, e0, e, de, k, nm = '', fin = 0] = z, am = a0 && a && Math.abs(a / a0 - 1) >= .03, en = fin || e0 && e && Math.abs(dn9(e0, e)) >= 28;
  return am || en ? {no: W9.k[no] || no, ...(am ? {a0, a, d, up: a > a0} : {}), ...(en ? {e0, e, de, late: e > e0, nm, fin} : {}), k} : null;
}
const EN9 = {con: '계약이 끝나는 날', lic: '계약이 끝나는 날', inv: '투자가 끝나는 날', paid: '돈이 들어오는 날', ma: '넘겨받는 날', sell: '넘기는 날', buy: '사기를 끝내는 날', give: '넘기기를 끝내는 날', burn: '없애는 날', guar: '보증이 끝나는 날', loan: '빌린 돈을 갚는 날'}, full9 = d => `${d.slice(0, 4)}년 ${+d.slice(4, 6)}월 ${+d.slice(6)}일`;
const eul9 = s => s + (s.endsWith(')') ? '를' : '을');
const ro9 = s => s + (/억 원$|원$/.test(s) ? '으로' : '로');
/* 앞 문장이 처음 금액으로 말하고 나서 이어 붙이는 말 */
export function wasSay(no, ty, m = won9) {
  const w = wasOf(no), S = []; if (!w) return S; if (w.a0) S.push(`${w.d ? `${md(w.d)}에 ` : '그 뒤 '}금액이 ${m(w.a0)}에서 ${ro9(m(w.a))} ${w.up ? '늘었다고' : '줄었다고'} 고쳐 공시했습니다.`);
  const D9 = w.nm || EN9[ty]; if (w.fin) S.push(`${w.de ? `${md(w.de)}에 ` : ''}거래를 마쳤다고 고쳐 공시했습니다.`.replace('거래를', ty === 'inv' && !/넘겨받|잔금|등기/.test(w.nm) ? '투자를' : '거래를'));
  else if (w.e0 && D9 && w.de && w.e <= w.de) S.push(`${md(w.de)}에는 ${eul9(D9)} ${full9(w.e0)}에서 ${full9(w.e)}로 고쳐 적었습니다.`);
  else if (w.e0 && D9) S.push(`${w.de && w.de !== w.d ? `${md(w.de)}에는 ` : ''}${D9.endsWith('날') && w.a0 ? `${D9}도` : eul9(D9)} ${full9(w.e0)}에서 ${full9(w.e)}로 ${w.late ? '늦췄습니다' : '당겼습니다'}.`); return S;
}
export const wasYo = (no, ty, m) => wasSay(no, ty, m).map(yo);
export function wasTag(no, ty) { const w = wasOf(no), z = d => `${d.slice(2, 4)}.${d.slice(4, 6)}.${d.slice(6)}`; if (!w) return ''; return [w.a0 && `${w.k ? '고치기 전' : '처음'} ${won9(w.a0).replace(/ 원$/, '')}에서 ${w.up ? '늘어남' : '줄어듦'}${w.d ? ` (${z(w.d)})` : ''}`, w.fin && `${w.de ? `${z(w.de)} ` : ''}마쳤다고 고침`, w.e0 && !w.fin && (w.nm || EN9[ty]) && `${w.nm || EN9[ty]} ${z(w.e0)}에서 ${z(w.e)}${/[1245789]$/.test(w.e) ? '로' : '으로'} 바뀜`].filter(Boolean).join(', '); }
/* ── 불성실공시법인 ── 표는 evlate.json (tools/evlate.py), 갈래와 뒤에 난 일은 공시 줄. lateOf(X) → 지금 말할 것 하나 {i, st: pre 예고 | set 지정, s, say, dec 정하는 마지막 날} 또는 null. 지정하지 않기로 한 것은 말하지 않는다 */
import LT9 from './evlate.json' with {type: 'json'};
export const isLate = i => i?.ty === 'mkt' && /^불성실공시법인 ?지정(?! ?안 ?함)/.test(i.t || '');
/* 다가올 날 [날, 접수번호, 알린 날, 무슨 날] */
export const lateUp = t => [...(LT9.up[t] || []).map(z => [...z.slice(0, 3), '불성실공시법인으로 지정할지 정하는 마지막 날']), ...(LT9.d90[t] ? [[...LT9.d90[t].slice(0, 3), '관리종목이 된 뒤 90거래일째(거래일로 센 날)']] : [])].filter(z => z[0] >= ASOF);
/* 주가가 1,000원에 못 미쳐 관리종목이 된 곳이 언제까지 무엇을 채워야 하는지 (랩지노믹스) */
export const by90 = t => { const z = LT9.d90[t]; return z && z[0] >= ASOF ? `${z[5] ? `${md(z[5])}에 관리종목이 된 뒤 ` : '관리종목이 된 뒤 '}90거래일 안에 종가가 ${z[3]}거래일 이어서 1,000원을 넘어야 상장폐지 사유를 피합니다. 거래일로 세면 90거래일째는 ${md(z[0])}입니다. ${md(z[2])} 안내에는 이어서 넘긴 날이 ${z[4]}거래일이라고 적혀 있습니다.` : ''; };
const yo2 = t => yo(t.replace(/([가-힣])([’”)]*)입니다/g, (_, c, q) => `${c}${q}${(c.charCodeAt(0) - 0xac00) % 28 ? '이에요' : '예요'}`).replace(/정합니다/g, '정해요'));
const kind9 = s => ({공시번복: '앞서 낸 공시를 뒤집은 것', 공시불이행: '알려야 할 일을 제때 알리지 않은 것', 공시변경: '앞서 낸 공시의 내용을 크게 바꾼 것'}[s] || '');
export function lateSay(i) {
  if (!isLate(i)) return ''; const z = LT9.no[i.no], pre = /예고/.test(i.t), k = kind9((z?.[1] || (i.raw || []).find(x => x[0] === '어긴 것')?.[1] || /\((공시번복|공시불이행|공시변경)[^)]*\)/.exec(i.t)?.[1] || '').trim()), w = (z?.[2] || (i.raw || []).find(x => x[0] === '내용')?.[1] || '').replace(/[‘’…]/g, '').trim();
  const c = [w && w.length <= 90 && `어긴 것은 ‘${w}’입니다${k ? `(${k})` : ''}`, !(w && w.length <= 90) && k && `까닭은 ${k}입니다`, '무엇을 어겼는지는 공시 본문을 받아 두지 않아 확인하지 못했습니다'].filter(Boolean)[0];
  if (pre) return `거래소가 이 회사를 불성실공시법인으로 지정하겠다고 예고했습니다.${c ? ` ${c}.` : ''}${z?.[3] ? z[3] >= ASOF ? ` 지정할지는 ${md(z[3])}까지 정합니다.` : ` 지정할지를 ${md(z[3])}까지 정한다고 적었는데, 어떻게 정했는지는 공시에서 찾지 못했습니다.` : ''}`;
  const n = v => `${+v.toFixed(1)}점`; return `거래소가 이 회사를 불성실공시법인으로 지정했습니다.${c ? ` ${c}.` : ''}${z && z[4] != null ? ` 벌점은 ${z[4] ? n(z[4]) : '없'}${z[4] ? (z[5] > z[4] ? `, 최근 1년을 더하면 ${n(z[5])}` : '') : ''}${z[6] ? `${z[4] ? '이고' : '고'} 제재금은 ${z[6] >= 1e8 ? won9(z[6] / 1e8) : `${Math.round(z[6] / 1e4).toLocaleString('ko-KR')}만 원`}입니다.` : z[4] ? '입니다.' : '습니다.'}` : ''}`;
}
export const lateYo = i => yo2(lateSay(i));
/* 개요 줄의 작은 글: 까닭, 벌점, 정하는 날 */
export const lateWhy = i => { const z = LT9.no[i.no], d8 = d => `${d.slice(2, 4)}.${d.slice(4, 6)}.${d.slice(6)}`, w = (z?.[2] || (i.raw || []).find(x => x[0] === '내용')?.[1] || '').replace(/[…‘’]/g, '').trim(), k = kind9((z?.[1] || /\((공시번복|공시불이행|공시변경)[^)]*\)/.exec(i.t)?.[1] || '').trim()); return [w && w.length <= 60 ? w : k, z?.[4] ? `벌점 ${+z[4].toFixed(1)}점` : '', z?.[3] >= ASOF ? `${d8(z[3])}까지 정함` : ''].filter(Boolean).join(', '); };
export function lateOf(X) {
  const L = (X || []).filter(i => isLate(i) && !i.off && !i.sub && i.d >= `${+ASOF.slice(0, 4) - 1}${ASOF.slice(4)}`).sort((a, b) => (a.d + a.no < b.d + b.no ? 1 : -1)), i = L.find(i => !/예고/.test(i.t) || !i.nx); if (!i) return null; const say = lateSay(i);
  return {i, st: /예고/.test(i.t) ? 'pre' : 'set', say, s: yo2(say), dec: LT9.no[i.no]?.[3] || '', p: LT9.no[i.no]?.[5] || LT9.no[i.no]?.[4] || 0};
}
