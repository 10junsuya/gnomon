// 제품 이름이 영어 줄임말뿐일 때 첫 줄에 붙이는 풀이. 두루 쓰는 말은 W, 그 회사 보고서에 적힌 풀이는 C (tools/gloss.py 가 찾은 후보를 원문과 맞춰 고른 것). 여기 없는 말은 풀이를 지어내지 않는다
import WH from './whatis.json' with {type: 'json'};   // 회사마다 뜻 모를 이름의 풀이와 하는 일 한 문장 (tools/whatis.py 가 보고서와 맞춰 봄)
const W = {PCB: '인쇄회로기판', FPCB: '휘어지는 인쇄회로기판', LED: '발광다이오드', OLED: '유기발광다이오드', LNG: '액화천연가스', LPG: '액화석유가스', MLCC: '전기를 잠깐 담는 부품', ICT: '정보통신', ESL: '전자 가격표시기', HPC: '고성능 컴퓨팅', MES: '공장 생산관리 시스템', SMPS: '전원 공급 장치', TPN: '영양 수액', HMR: '간편식', POS: '매장 계산 단말기', SI: '시스템 구축', SM: '시스템 유지 관리', 'SI/SM': '시스템 구축과 유지 관리', ITO: '전산 운영을 맡아 주는 일', MRO: '유지, 보수', PG: '전자 결제 대행', "O&M": '운영, 정비', 'PU FOAM': '스펀지 같은 폴리우레탄', VALVE: '밸브', FITTING: '관을 잇는 부품', INK: '잉크', 'PIPE SPOOL': '미리 이어 붙인 배관', 'AGV/AMR': '공장 안 무인 운반차와 로봇', 'NFC IC': '가까이 대면 통신하는 반도체', MCT: '금속을 깎는 공작기계', UTG: '아주 얇은 강화유리', FTTH: '집까지 가는 광통신망', EPC: '설계, 조달, 시공', MD: '기념품'};
const C = {
  '084850': {PMP: '배터리 보호회로 묶음'}, '318020': {EDA: '산업 현장에서 쓰는 휴대 단말기', PDA: '산업 현장에서 쓰는 휴대 단말기'}, '047310': {CM: '카메라 모듈', PCM: '배터리 보호회로'}, '056360': {PTN: '통신망 전송 장비'}, '105550': {SLS: '자동차 정지등 스위치', APS: '가속 페달 센서', BPS: '브레이크 페달 센서'}, '045340': {CATOS: '컨테이너 터미널 운영 프로그램'}, '062970': {AWG: '빛의 파장을 나누는 부품'}, '475460': {PB: '회사가 직접 기획한 상품'}, '148250': {MCP: '여러 층 세라믹 기판', MLC: '세라믹으로 만든 전자부품'}, '179880': {'THC-EUV': '반도체용 온도와 습도 조절 장비', XPS: '반도체용 공기 정제 장비'}, '411080': {MNX: '네트워크에서 악성코드를 찾는 보안 제품', CTX: '사이버 위협 정보 서비스'}, '439960': {'BAM-K': '아이용 재활 로봇', 'BAM-T': ''}, '148780': {AISURFER: '뉴스 데이터 분석 서비스'}, '444530': {NUBISON: '공장 데이터 분석 플랫폼'}, '251120': {GFX: '성장인자를 넣은 완제품'}, '386380': {'CART PLATFORM': '손가락에 끼는 혈압 측정기'}, '067370': {'P1PAL-20': '약에 쓰는 PEG 원료'}, '489500': {DIS: '반도체 절연막 소재'}, '425420': {COK: '반도체 검사 장비 부품'}, '420770': {AOI: '빛으로 불량을 찾는 검사기', AOR: '불량을 고치는 수리기'}, '453860': {CCS: '혈전을 막는 약의 원료'}, '486510': {LDI: 'LED를 켜는 반도체'}, '123410': {CANISTER: '연료 증발가스를 모으는 부품'}, '432720': {'MIPI IP': '화면과 카메라를 잇는 회로 설계'}, '0158S0': {AX: 'AI 도입을 돕는 일'}, '453450': {DR: '전기 수요를 조절하는 일'}, '358570': {'GI-301': '알레르기 치료제'}, '396270': {ISP: '영상을 다듬는 반도체'}, '041650': {PAD: '브레이크 패드'}, '382800': {SCRUBBER: '해로운 가스를 걸러 내는 장비'}, '156100': {'LUMBAR IMPLANT': '허리뼈에 넣는 의료기기', CERVICALIMPLANT: '목뼈에 넣는 의료기기'}, '036170': {'CHIP LED': '작은 발광다이오드'}, '290120': {'LPG BOMBE': 'LPG 통'}, '092230': {PPG: '폴리우레탄의 원료'}, '039420': {EDI: '전자문서 중계'}, '092040': {'PI/DCI': '피니톨과 카이로이노시톨', 'CP/CTP': '콜라겐 펩타이드'}, '035900': {MD: '기념품'}, '030200': {ICT: '정보통신'}, '024840': {}, '043360': {TEXTILEPRINTER: '천에 찍는 프린터'}, '094970': {FPBA: '부품을 붙인 휘는 회로기판'}, '032790': {}, '187660': {}};
delete C['439960']['BAM-T'];
const esc = s => s.replace(/[.*+?^${}()|[\]\\/]/g, '\\$&');
const kn = s => s.replace(/[\s·,]/g, ''), KN = {}, whOf = t => (KN[t] ??= Object.fromEntries(Object.entries(WH.n[t] || {}).flatMap(([k, v]) => [[kn(k.replace(/\([^()]*\)$/, '')), v], [kn(k), v]])));
export const glossOf = (t, n) => C[t]?.[n] || (whOf(t)[kn(n || '')] || whOf(t)[kn(String(n || '').replace(/ ?\([A-Za-z0-9 .,&/\-]*\)$/, ''))])?.[0] || W[n] || '';
/* 제품 표의 이름 칸: 풀이가 있으면 이름(풀이) */
export const named = (t, n) => { const g = glossOf(t, String(n || '').trim()); return g && !String(n).includes(g) ? `${n} (${g})` : n; };
export const doing = t => WH.s[t] || '';
/* 첫 줄에 그대로 나온 이름을 '짧은 이름(풀이)'로 */
export function addWhat(t, s) { for (const [k, [g, n]] of Object.entries(WH.n[t] || {}).sort((a, b) => b[0].length - a[0].length)) s = s.replace(new RegExp(`(^|[\\s,])${esc(k)}(?= [\\d.]+%|에서 나왔|이에요|예요|, )`), (m, a) => `${a}${n || k}${n && /등|외|外/.test(k) && !/등$/.test(n) ? ' 등' : ''}(${g})`); return s; }
/* 무엇을 파는지 없는 첫 줄에 한 문장을 '업종이에요.' 바로 뒤에 */
export function addDo(t, s) { const d = WH.s[t]; if (!d) return s; s = s.replace(/ ?제품별 매출 비중은 사업보고서에서 확실하게 읽지 못해 적지 않았어요\./, ''); return /업종이에요\./.test(s) ? s.replace(/업종이에요\./, m => `${m} ${d}`) : `${d} ${s}`; }
/* 첫 줄의 '이름 12.3%', '이름에서 나왔어요'의 이름 뒤에 한 번만 붙인다 */
export function addGloss(t, s) {
  const all = {...W, ...(C[t] || {})}; for (const n of Object.keys(all).sort((a, b) => b.length - a.length)) { const g = all[n]; if (!g || !s.includes(n)) continue; s = s.replace(new RegExp(`(^|[\\s·,])(${esc(n)})(?=(?: [\\d.]+%|에서|이에요|예요|, ))`), (m, a, b) => `${a}${b}(${g})`); }
  return s;
}
/* 여러 가지를 묶은 줄('식물성&음료 제품군, 테마파크, 식자재 유통')을 첫 이름 하나로만 부르지 않게 '등'을 붙인다 */
export function addEtc(z, s) {
  for (const r of z?.r || []) { const P = String(r[1] || r[0] || '').split(/,(?![^(]*\))/).map(x => x.trim()); if (P.length < 2 || P[0].length < 4) continue; s = s.replace(new RegExp(`(${esc(P[0])}(?:\\([^)]*\\))?)(?= [\\d.]+%)`), (m, a) => (/등$/.test(a) ? a : `${a} 등`)); }
  return s;
}
