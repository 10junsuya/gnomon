// 공시로 찾기: 갈래마다 금액, 매출이나 자기자본에 견준 비율, 언제 이후, 계약 기간, 상대까지. 자료는 public/finde.js (tools/profinde.py)
// proseek.js 의 'e' 조건이 여기 있는 갈래(EXK)를 물으면 이쪽으로 센다. 없는 갈래(임상, 중대재해, 영업정지 따위)는 앞처럼 find.js 의 ev
// 조건의 칸: k 갈래들 / 때 m 달, d 날, y 해(h 반기), fr~to 날짜와 fs 그 말 / a 억 원, p %(pb 바탕: r 매출, e 자기자본, a 자산, s 주식 수), ao le면 이하 / who 상대 / way 유상증자나 사채를 파는 법(제3자배정, 주주배정, 일반공모, 사모, 공모) / e1 끝나는 날이 이날 뒤, e2 이날까지, mo 기간이 몇 달 이상 / live 지금도 살아 있는 것만 / sub 자회사 일도 / n 몇 건 / no 뒤집기
// 지금 상태(해지, 거둬들임, 다 갚음)는 live.js 를 읽기만 한다
import {overOf} from './live.js';
const SUBS = {capx: 'fac', land: 'fac', plant: 'fac', spin: 'split', swap: 'split', spinp: 'split', spini: 'split', mgmtw: 'mgmt', delst: 'mgmt', ctrl: 'law', lawpat: 'law', suer: 'law', sued: 'law', both: 'paid'};
export const EXK = new Set(['con', 'end', 'fac', 'paid', 'cb', 'bw', 'eb', 'buy', 'burn', 'sell', 'own', 'ownc', 'ownx', 'law', 'fine', 'halt', 'mgmt', 'ceo', 'merge', 'split', 'acq', 'disp', 'ppes', 'guar', 'lend', 'coll', 'loan', 'red', 'free', 'cbuy', ...Object.keys(SUBS)]);
export const PB = {r: '매출', e: '자기자본', a: '자산', s: '주식 수'};
export const evRows = (E, code, k) => { const o = E.co[code], a = o?.[k] || []; return SUBS[k] ? a.map(i => o[SUBS[k]][i]) : a; };
/* 상대 이름: (주)와 빈칸을 뺀 이름이 낱말로 서 있어야 한다. 삼성전자를 찾을 때 삼성전자서비스는 아니다 */
const EN = {삼성전자: 'Samsung Electronics', 삼성디스플레이: 'Samsung Display', 삼성중공업: 'Samsung Heavy', 'SK하이닉스': 'SK hynix', 'LG에너지솔루션': 'LG Energy Solution', 'LG디스플레이': 'LG Display', 'SK온': 'SK On', 현대자동차: 'Hyundai Motor', 현대모비스: 'Mobis', 기아: 'Kia', 테슬라: 'Tesla', 애플: 'Apple', 마이크론: 'Micron', 인텔: 'Intel', 화이자: 'Pfizer', 길리어드: 'Gilead', 지멘스: 'Siemens', 보잉: 'Boeing', 에어버스: 'Airbus', 아마존: 'Amazon', 구글: 'Google', 머스크: 'Maersk', 폭스바겐: 'Volkswagen', 비엠더블유: 'BMW', 포드: 'Ford', 스텔란티스: 'Stellantis', 노바티스: 'Novartis', 로슈: 'Roche', 존슨앤드존슨: 'Johnson & Johnson'}, NICK9 = {현대차: '현대자동차', 하이닉스: 'SK하이닉스', 에스케이하이닉스: 'SK하이닉스', 엘지에너지솔루션: 'LG에너지솔루션', 엘지엔솔: 'LG에너지솔루션', 'LG엔솔': 'LG에너지솔루션', 한전: '한국전력공사', 한국전력: '한국전력공사', 엘지전자: 'LG전자', 엘지디스플레이: 'LG디스플레이', 코레일: '한국철도공사', LH: '한국토지주택공사', 토지주택공사: '한국토지주택공사', 한수원: '한국수력원자력', 방사청: '방위사업청', 한국항공우주: '한국항공우주산업'};
const LTR = {에스케이: 'SK', 엘지: 'LG', 케이티: 'KT', 에이치디: 'HD', 지에스: 'GS', 씨제이: 'CJ', 엘에스: 'LS'}, esc = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), plain = s => { let t = String(s || '').replace(/\(\s*주\s*\)|㈜|주식회사|\(유\)/g, ' '); Object.entries(LTR).forEach(([a, b]) => { t = t.replaceAll(a, b); }); return t; };
const whoMemo = new Map(); const reOf = w => { if (!whoMemo.has(w)) { const k = NICK9[w.replace(/\s/g, '')] || plain(w).trim(), a = [k, k.replace(/ /g, ''), ...(EN[k] ? [EN[k]] : [])].map(x => (/^[\x00-\x7f]+$/.test(x) && x !== k || /^[A-Za-z]/.test(x) && !/[가-힣]/.test(x) ? `(?<![A-Za-z])${esc(x)}(?![A-Za-z])` : `(?<![가-힣A-Za-z0-9])${esc(x)}(?=$|[^가-힣A-Za-z0-9]|외 ?\\d|[와과및])`)); whoMemo.set(w, new RegExp(a.join('|'), 'i')); } return whoMemo.get(w); };
export const isWho = (s, w) => { const t = plain(s); return reOf(w).test(t) || reOf(w).test(t.replace(/ /g, '')); };
/* 비율: 공시에 적힌 바탕이면 그대로, 다르면 공시 앞 해의 매출이나 연말 자본에 견줘 셈한다 */
export const pctOf = (r, pb, den) => { if (r[5] === pb && r[4] != null) return [r[4], 0]; if (pb === 's' || r[3] == null) return [null, 0]; const d = den(pb, +r[0].slice(0, 4) - 1); return [d > 0 ? r[3] / d * 100 : null, 1]; };
const mon = (a, b) => (+b.slice(0, 4) - +a.slice(0, 4)) * 12 + (+b.slice(4, 6) - +a.slice(4, 6)) + (+b.slice(6) - +a.slice(6) + 1) / 30.4;
const TAG = {con: '해지됨', quit: '거둬들임', cb: '회사가 다 되사들임', law: '다툼이 끝남', trust: '신탁을 끝냄', held: '법원이 멈춰 둠', void: '처분이 없어짐', rid: '취소 판결이 남', clr: '보증이 풀림', gone: '신청을 거둬들임', cbq: '9월 말 남은 사채에 없음'};
export const stateNow = r => (r[9] ? '거둬들임' : (z => (z && z.say ? TAG[z.k] || z.tag || '' : ''))(overOf(r[1])));
const gone = r => !!r[9] || ['quit', 'brk'].includes(overOf(r[1])?.k);
/* 공시 한 줄이 조건에 맞나: true, false, null(내용을 못 읽어 모름) */
export function fits(r, c, den, asof) {
  /* 거둬들인 결정은 한 일로 세지 않는다. 해지된 계약, 다 갚은 사채는 한 일이라 세고 지금 상태를 적는다 */ if (gone(r)) return false; let un = false; const T = v => { if (v == null) un = true; return v !== false; }, le = c.ao === 'le';
  if (c.a != null && !T(r[3] == null ? null : le ? r[3] <= c.a : r[3] >= c.a)) return false;
  if (c.p != null) { const v = pctOf(r, c.pb || 'r', den)[0]; if (!T(v == null ? null : le ? v <= c.p : v >= c.p)) return false; }
  if (c.who && !T(r[8] ? isWho(r[8], c.who) : null)) return false;
  if (c.way && !T(r[8] ? r[8].replace(/ /g, '').startsWith(c.way) : null)) return false;
  if (c.up && !(r[7] > asof)) return false;
  if (c.e1 && !T(r[7] ? r[7] >= c.e1 : null)) return false; if (c.e2 && !T(r[7] ? r[7] <= c.e2 : null)) return false;
  if (c.mo && !T(r[6] && r[7] ? (c.mle ? mon(r[6], r[7]) <= c.mo + .1 : mon(r[6], r[7]) >= c.mo - .2) : null)) return false;
  if ((c.live || c.up) && stateNow(r)) return false; return un ? null : true;
}
/* 한 회사의 답. {L 맞는 줄, U 모르는 줄} */
export function evOf(c, code, E, from, to, den) {
  const S = new Set(), a = c.k.flatMap(k => evRows(E, code, k).map(r => [r, k])).filter(([r]) => r[0] >= from && r[0] <= to && (c.sub || !r[2]) && !S.has(r[1]) && S.add(r[1])).sort((x, y) => (x[0][0] < y[0][0] ? 1 : -1)), L = [], U = [];
  a.forEach(z => { const v = fits(z[0], c, den, E.asof); if (v) L.push(z); else if (v == null) U.push(z); }); /* 내용을 못 읽은 시설투자가 있으면 공장이라고도 아니라고도 하지 않는다 */ if (c.k.includes('plant')) evRows(E, code, 'fac').forEach(r => { if (r[3] == null && r[0] >= from && r[0] <= to && (c.sub || !r[2]) && !S.has(r[1])) U.push([r, 'fac']); }); return {L, U};
}
/* 조건을 말로: 앞에 붙는 꾸밈 */
const D8 = d => `${d.slice(0, 4)}년${d.slice(4) === '1231' || d.slice(4) === '0101' ? '' : ` ${+d.slice(4, 6)}월`}`, MO = n => (n % 12 ? `${n}개월` : `${n / 12}년`);
/* won 을 주면 금액과 비율까지. '무엇이고 무엇인' 으로 잇고, 그대로 꾸미는 말은 앞에 둔다 */
export const evSay = (c, won) => {
  const V = [c.way && `${c.way} 방식의`, c.live && '지금도 살아 있는', c.up && c.k.every(k => ['con', 'capx', 'fac', 'plant'].includes(k)) && '아직 끝나지 않은', c.e1 && !c.e2 && `${D8(c.e1)}${/0101$/.test(c.e1) ? '에도' : ' 뒤에도'} 이어지는`, c.e2 && (c.e1 && c.e1.slice(4) === '0101' && c.e1.slice(0, 4) === c.e2.slice(0, 4) ? `${c.e1.slice(0, 4)}년에 끝나는` : c.e1 && c.e1.slice(0, 6) === c.e2.slice(0, 6) ? `${D8(c.e2)}에 끝나는` : `${D8(c.e2)}까지 끝나는`)].filter(Boolean), le = c.ao === 'le' ? '이하' : '이상';
  const N = [c.who && `상대가 ‘${c.who}’`, c.mo && `기간이 ${MO(c.mo)} ${c.mle ? '이하' : '이상'}`, won && c.p != null && `${PB[c.pb || 'r']}의 ${+(+c.p).toFixed(2)}% ${le}`, won && c.a != null && `${won(c.a)} ${le}`].filter(Boolean);
  return [...V, ...N.map((z, i) => z + (i < N.length - 1 ? '이고' : '인'))].join(' ');
};
export const pbSay = c => PB[c.pb || 'r'];
