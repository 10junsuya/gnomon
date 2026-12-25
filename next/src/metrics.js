// 회사 숫자 셈: 화면(Company.jsx)과 자료 만들기(tools/export_co.mjs)가 같은 식을 써요
// 한 줄 = [분기, 매출, 영업이익, 순이익, ...COLS]
export const COLS = ['cogs', 'rnd', 'cfo', 'capex', 'cash', 'ar', 'inv', 'liab', 'eq', 'ltd'];
const at = Object.fromEntries(['k', 'rev', 'op', 'ni', ...COLS].map((c, i) => [c, i]));
const g = (r, c) => r?.[at[c]] ?? null;
const div = (a, b) => (a == null || !(b > 0) ? null : a / b);
const minus = (a, b) => (a == null || b == null ? null : a - b);
const x100 = v => (v == null ? null : v * 100);
export const prevYear = k => `${+k.slice(0, 4) - 1}${k.slice(4)}`;
/* 최근 네 분기 합. 넷이 이어져 있을 때만 */
const four = (rows, i, f) => { if (i < 3) return null; const s = rows.slice(i - 3, i + 1); if (prevYear(s[3][0]) !== (s[0][0].endsWith('Q1') ? `${+s[0][0].slice(0, 4) - 1}Q4` : `${s[0][0].slice(0, 5)}${+s[0][0][5] - 1}`)) return null; const v = s.map(f); return v.some(x => x == null) ? null : v.reduce((a, b) => a + b, 0); };
const year = (rows, i) => rows.find(r => r[0] === prevYear(rows[i][0]));
const m = (t, u, f, d, calc) => ({t, u, f, d, calc});
/* u: won 돈 / pct 백분율 / day 일 / mon 달 / x 배 */
export const METRIC = {
  rev: m('매출', 'won', (r) => g(r, 'rev'), '석 달 동안 판 돈이에요.', '공시에 적힌 매출 그대로예요.'),
  revg: m('매출 증가', 'pct', (r, rows, i) => { const y = g(year(rows, i), 'rev'); return x100(div(minus(g(r, 'rev'), y), y)); }, '1년 전 같은 분기와 견준 매출의 변화예요. 계절을 타는 장사도 이렇게 보면 고르게 보여요.', '(이번 분기 매출 − 1년 전 매출) ÷ 1년 전 매출'),
  op: m('본업 이익', 'won', (r) => g(r, 'op'), '판 돈에서 만드는 값과 연구, 판매, 관리 비용을 뺀 이익이에요. 이자와 세금은 아직 빼지 않았어요.', '공시에 적힌 영업이익이에요. 이 줄을 따로 적지 않는 회사는 매출에서 만드는 값과 판매, 관리, 연구 비용을 뺀 값이에요.'),
  opm: m('본업 이익률', 'pct', (r) => x100(div(g(r, 'op'), g(r, 'rev'))), '매출 100에서 만드는 값과 연구, 판매 비용까지 빼고 남은 몫이에요.', '영업이익 ÷ 매출'),
  ni: m('순이익', 'won', (r) => g(r, 'ni'), '이자와 세금까지 모두 낸 뒤 남은 이익이에요. 투자한 회사의 값이 바뀌거나 한 번뿐인 일이 섞이면 본업과 다르게 움직여요.', '공시에 적힌 순이익 그대로예요.'),
  gm: m('만드는 값을 뺀 몫', 'pct', (r) => x100(div(minus(g(r, 'rev'), g(r, 'cogs')), g(r, 'rev'))), '물건을 만들거나 서비스를 돌리는 데 든 돈만 뺀 비율이에요.', '(매출 − 매출원가) ÷ 매출'),
  rndp: m('매출에서 연구에 쓴 몫', 'pct', (r) => x100(div(g(r, 'rnd'), g(r, 'rev'))), '판 돈 가운데 연구와 개발에 쓴 비율이에요.', '연구개발비 ÷ 매출'),
  cfo: m('영업으로 들어온 현금', 'won', (r) => g(r, 'cfo'), '장부 이익이 아니라 석 달 동안 본업에서 실제로 들어온 돈이에요.', '현금흐름표의 영업활동 현금흐름'),
  capex: m('시설과 장비에 쓴 돈', 'won', (r) => g(r, 'capex'), '새 시설과 장비를 사는 데 나간 현금이에요.', '현금흐름표의 유형자산 취득'),
  fcf: m('쓰고 남은 현금', 'won', (r) => minus(g(r, 'cfo'), g(r, 'capex')), '들어온 현금에서 시설과 장비에 쓴 돈을 뺀 값이에요. 빚을 갚거나 주주에게 돌려줄 수 있는 돈이에요.', '영업활동 현금흐름 − 유형자산 취득. 회사가 따로 발표하는 숫자와는 조금 다를 수 있어요.'),
  fcf4: m('쓰고 남은 현금 (1년)', 'won', (r, rows, i) => four(rows, i, x => minus(g(x, 'cfo'), g(x, 'capex'))), '최근 네 분기에 들어온 현금에서 시설과 장비에 쓴 돈을 뺀 값이에요. 돈 받는 때가 분기마다 들쭉날쭉한 회사는 1년으로 봐야 해요.', '최근 네 분기의 (영업활동 현금흐름 − 유형자산 취득)을 더했어요.'),
  capp: m('매출에서 시설에 쓴 몫', 'pct', (r) => x100(div(g(r, 'capex'), g(r, 'rev'))), '판 돈 가운데 시설과 장비에 다시 넣은 비율이에요.', '유형자산 취득 ÷ 매출'),
  cash: m('가진 현금', 'won', (r) => g(r, 'cash'), '분기 마지막 날 바로 쓸 수 있는 돈이에요. 예금이나 채권에 넣어 둔 돈은 빠져 있을 수 있어요.', '재무상태표의 현금과 현금성 자산'),
  ltd: m('장기 빚', 'won', (r) => g(r, 'ltd'), '1년 뒤부터 갚으면 되는 빚이에요.', '재무상태표의 장기차입금. 1년 안에 갚을 몫은 빠져 있을 수 있어요.'),
  debt: m('자본에 견준 부채', 'pct', (r) => x100(div(g(r, 'liab'), g(r, 'eq'))), '주주 몫 100에 갚을 돈이 얼마나 있는지예요. 고객에게 미리 받은 돈도 부채에 들어가요.', '부채총계 ÷ 자본총계'),
  inv: m('재고 일수', 'day', (r) => { const v = div(g(r, 'inv'), g(r, 'cogs')); return v == null ? null : v * 91; }, '쌓아 둔 물건과 재료가 며칠 치인지예요. 늘어나면 덜 팔린다는 뜻일 수도, 앞으로 팔 물건을 미리 쌓았다는 뜻일 수도 있어요.', '재고 ÷ 매출원가 × 91일'),
  invw: m('쌓아 둔 재고', 'won', (r) => g(r, 'inv'), '아직 안 팔린 물건과 만드는 중인 것, 재료를 더한 값이에요.', '재무상태표의 재고자산'),
  ard: m('돈 받는 데 걸린 날', 'day', (r) => { const v = div(g(r, 'ar'), g(r, 'rev')); return v == null ? null : v * 91; }, '팔고 나서 돈을 받기까지 며칠쯤 걸리는지예요.', '매출채권 ÷ 매출 × 91일'),
  run: m('현금이 버티는 기간', 'mon', (r, rows, i) => { const b = four(rows, i, x => minus(g(x, 'cfo'), g(x, 'capex'))); return b == null || b >= 0 || g(r, 'cash') == null ? null : g(r, 'cash') / (-b / 12); }, '최근 1년과 같은 빠르기로 쓰면 가진 현금이 몇 달을 버티는지예요. 예금이나 채권에 넣어 둔 돈은 빠져 있어서 실제로는 더 길 수 있어요.', '가진 현금 ÷ 최근 1년 동안 한 달에 줄어든 현금'),
};
export const value = (rows, i, k) => { const r = rows[i]; if (!r) return null; const v = METRIC[k].f(r, rows, i); return v == null || !isFinite(v) ? null : v; };
/* 숫자가 있는 마지막 분기와 1년 전 */
export function now(rows, k) {
  for (let i = rows.length - 1; i >= Math.max(0, rows.length - 3); i--) { const v = value(rows, i, k); if (v != null) { const j = rows.findIndex(r => r[0] === prevYear(rows[i][0])); return {q: rows[i][0], v, was: j < 0 ? null : value(rows, j, k)}; } }
  return null;
}
export const series = (rows, k, n = 20) => rows.map((r, i) => [r[0], value(rows, i, k)]).filter(x => x[1] != null).slice(-n);
const CUR = {USD: '달러', CAD: '캐나다달러', EUR: '유로', JPY: '엔', TWD: '대만달러', CNY: '위안', KRW: '원', GBP: '파운드', NOK: '크로네', SEK: '크로나', DKK: '크로네', CHF: '프랑'};
const num = (a, d) => a.toLocaleString('ko-KR', {minimumFractionDigits: d, maximumFractionDigits: d});
export function money(v, cur) {   // 조 · 억 · 만으로, 앞자리 셋쯤만
  const a = Math.abs(v), s = v < 0 ? '−' : '', u = CUR[cur] || cur;
  if (a >= 1e12) return `${s}${num(a / 1e12, a >= 1e13 ? 0 : 1)}조 ${u}`;
  if (a >= 1e8) return `${s}${num(a / 1e8, a >= 1e10 ? 0 : 1)}억 ${u}`;
  return a ? `${s}${num(Math.round(a / 1e4), 0)}만 ${u}` : `0 ${u}`;
}
export function show(k, v, cur) {
  if (v == null) return '아직 못 모음';
  const u = METRIC[k].u, a = Math.abs(v), s = v < 0 && a >= 0.05 ? '−' : '';
  return u === 'won' ? money(v, cur) : u === 'pct' ? `${s}${num(a, a >= 100 ? 0 : 1)}%` : u === 'day' ? `${num(Math.round(v), 0)}일` : u === 'mon' ? (v >= 36 ? '3년 넘게' : `${num(Math.round(v), 0)}달`) : `${num(v, 1)}배`;
}
/* 차트에 쓸 한 단위: 가장 큰 값에 맞춰요 */
export function scale(k, ser, cur) {
  const u = METRIC[k].u; if (u !== 'won') return {d: 1, unit: {pct: '%', day: '일', mon: '달', x: '배'}[u]};
  const hi = Math.max(...ser.map(s => Math.abs(s[1]))); return hi >= 1e13 ? {d: 1e12, unit: `조 ${CUR[cur] || cur}`} : {d: 1e8, unit: `억 ${CUR[cur] || cur}`};
}
export const quarter = k => `${k.slice(0, 4)}년 ${k.slice(5)}분기`;
