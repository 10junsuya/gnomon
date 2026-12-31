// 발표 일정: data/official.json 의 cal (기관 일정표). 시각은 한국 시각으로 바꾼다
import O from '../../data/official.json';

export const NOW = new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 10);   // 한국의 오늘
/** 발표 시각을 한국 시각으로. 미국 동부 시각은 그날의 서머타임 여부를 따져 바꾼다. */
function kst([d, t, z]) {
  if (z === 'KST') return {d, t};
  const guess = new Date(`${d}T${t}:00-05:00`);
  const ny = new Intl.DateTimeFormat('en-GB', {timeZone: 'America/New_York', hour: '2-digit', minute: '2-digit', hour12: false}).format(guess);
  const utc = ny === t ? guess : new Date(guess.getTime() - 3600e3);
  const k = new Date(utc.getTime() + 9 * 3600e3).toISOString();
  return {d: k.slice(0, 10), t: k.slice(11, 16)};
}
export const WHAT = {cpi: ['미국 소비자물가', '소비자가 사는 물건과 서비스 값이 1년 전보다 얼마나 올랐는지예요.'], ppi: ['미국 생산자물가', '기업이 파는 물건과 서비스 값이 1년 전보다 얼마나 올랐는지예요.'], pce: ['미국 개인소비 물가', '연준이 물가 목표로 삼는 지표예요. 소득과 소비도 같이 나와요.'],
  nfp: ['미국 고용', '한 달 동안 늘거나 줄어든 일자리와 실업률이 나와요.'], fomc: ['미국 기준금리 결정', '연준 회의 둘째 날에 결과가 나와요. 날짜는 바로 앞 회의에서 확정해요.'], bok: ['한국 기준금리 결정', '한국은행 금융통화위원회가 기준금리를 정해요.'], kcpi: ['한국 소비자물가', '한국 소비자가 사는 물건과 서비스 값이 얼마나 올랐는지예요.']};
/* 어느 달 값인지: 고용과 물가는 앞 달. 한국 12월 물가만 그달 마지막 날에 나온다 */
const ref = (k, d) => (['fomc', 'bok'].includes(k) ? '' : k === 'kcpi' && d.endsWith('12-31') ? '12월' : `${(+d.slice(5, 7) + 10) % 12 + 1}월`);
export const DATES = Object.entries(O.cal || {}).filter(([k]) => WHAT[k]).flatMap(([k, c]) => c.d.map(x => { const n = kst([x, c.time, c.tz]); return {d: n.d, t: n.t, k, ref: ref(k, x), src: c.src, url: c.url}; }));
export const next = k => DATES.filter(x => x.k === ({core: 'cpi', unrate: 'nfp', us2y: '', us10y: ''}[k] ?? k) && x.d >= NOW).sort((a, b) => (a.d < b.d ? -1 : 1))[0];
