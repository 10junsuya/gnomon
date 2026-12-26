// 회사의 처지(회생, 의견거절 …) 시험.  node tools/test_state.mjs
import fs from 'fs'; const H = new URL('.', import.meta.url).pathname, J = JSON.parse(fs.readFileSync(H + '../src/prostate.json')), src = fs.readFileSync(H + '../src/prostate.js', 'utf8').replace(/import S from '[^']+';/, `const S = ${JSON.stringify(J)};`);
const {stateOf, grave} = await import('data:text/javascript;base64,' + Buffer.from(src).toString('base64')); let bad = 0, n = 0; const ok = (x, m) => { n++; if (!x) { bad++; console.log('떨어짐', m); } }, has = (t, k, live) => stateOf(t).some(x => x.k === k && (live == null || x.live === !!live));
// 회생, 부도 공시가 난 16곳. 끝난 곳은 '종결'이라고 말한다
for (const [t, live] of Object.entries({'011810': 0, '002210': 0, '001470': 0, '044180': 1, '002410': 1, '068240': 1, '000490': 1, '348370': 1, '340930': 1, '065570': 1, '263050': 1, '276040': 1, '412540': 1, '352770': 1, '036420': 1, '299030': 1})) { ok(has(t, 'reorg', live), t + ' 회생'); ok(grave(t).some(x => x.k === 'reorg' && /회생/.test(x.say) && (live || /종결/.test(x.say))), t + ' 대본 말'); }
ok(has('036420', 'audit') && /삼일회계법인.*의견거절/.test(stateOf('036420').find(x => x.k === 'audit').s), '콘텐트리중앙 의견거절');
// 남의 일, 해외 증권시장, 이전 상장, 가처분은 이 회사의 처지가 아니다
for (const t of ['005930', '005380', '012630', '066970', '034230', '003000', '079940', '377300', '049630', '104480']) ok(!stateOf(t).some(x => x.live && ['reorg', 'list', 'halt', 'dish', 'broke'].includes(x.k)), t + ' 없는 일을 말함 ' + stateOf(t).map(x => x.s));
ok(!stateOf('017040').some(x => x.k === 'reorg' && x.live), '광명전기: 거둬들인 신청'); ok(has('289010', 'halt', 1), '아이스크림에듀: 까닭 없이 이어진 정지');
for (const t of Object.keys(J.co)) for (const x of stateOf(t)) { ok(x.no && /^\d{14}$/.test(x.no) && /^20\d{6}$/.test(x.d) && x.q, `${t} ${x.k} 원문 없음`); ok(/요[.)]?$|요\([^)]+\)\.$|요\. \([^]*\)$/.test(x.s) && !/습니다|undefined|NaN/.test(x.s) && /습니다|입니다/.test(x.say) && !/undefined|NaN/.test(x.say), `${t} ${x.k} 말투: ${x.s}`); ok(!/전망|오를|내릴|사세요|파세요/.test(x.s), t + ' 권유'); }
// 보고서에 상장폐지 결정이 적힌 곳은 '심사 중', '될 수 있다'고 하지 않는다. 뒤에 다른 공시가 나와 처지가 바뀌면 이 줄을 고친다
for (const [t, d] of Object.entries({'009440': '20260520', '308100': '20261022', '015260': '20261023', '035620': '20261023', '044380': '20260928'})) { const x = stateOf(t).find(z => z.k === 'list'); ok(x && x.live && x.t === '상장폐지' && x.d >= d && !/심사를 받고|될 수 있다/.test(x.s), t + ' 상장폐지 결정: ' + x?.s); }
for (const t of ['009440', '009410', '119650']) ok(stateOf(t).some(x => x.k === 'bank' && x.d < '20241001'), t + ' 채권단 관리의 고친 공시를 새로 시작한 것으로 읽음');
// 코스피는 까닭 있는 거래정지가 공시 목록에 없어 3분기보고서에 회사가 적은 말에서 읽는다. 못 읽은 심사 중인 곳은 '아직 못 봐요'라고 한다. 남의 주식이 멈춘 것(KC그린홀딩스가 가진 KC코트렐)은 아니다
for (const [t, d] of Object.entries({'001470': '20250401', '011810': '20250703', '002410': '20250320', '008600': '20260324', '011000': '20260625', '145210': '20260323', '348950': '20260428', '000300': '20240223'})) ok(stateOf(t).some(x => x.k === 'halt' && x.live && x.d === d && x.rep), t + ' 코스피 거래정지 ' + JSON.stringify(stateOf(t).filter(x => x.k === 'halt')));
for (const t of ['119650', '143210', '044380']) ok(has(t, 'halt', 1), t + ' 코스피 거래정지(날짜 없음)'); for (const t of ['009440', '009190', '015260', '101530']) ok(!has(t, 'halt', 1) && has(t, 'blind', 1), t + ' 모르는 곳'); ok(!has('101140', 'halt', 1) && !has('101140', 'blind'), '인바이오젠은 2025년 1월에 풀림');
// 표의 칸 이름만 있고 값은 '해당사항 없음'인 곳(무림P&P 따위)을 계속기업이 불확실하다고 하지 않는다. 회사가 적은 곳은 말한다
for (const t of ['001810', '009200', '009580', '013720', '036580', '101000', '103840', '114090', '121800', '206640', '250930', '251630', '356860', '487400', '005930']) ok(!stateOf(t).some(x => x.k === 'gc'), t + ' 계속기업이 불확실하다고 잘못 말함');
for (const t of ['001470', '068940', '322780']) ok(stateOf(t).some(x => x.k === 'gc'), t + ' 계속기업 불확실성을 놓침');
// 회사가 스스로 낸 '상장폐지결정 효력정지 가처분' 공시: 거래소의 결정이 이미 났다는 뜻이다. '상장폐지 우려'라고 하지 않는다
for (const [t, w] of [['012340', /가처분을 신청/], ['011080', /가처분을 신청/], ['225430', /효력을 본안 판결 때까지 멈췄/], ['035290', /받아들여지지 않았거나 거둬들여/]]) ok(stateOf(t).some(x => x.k === 'list' && x.t === '상장폐지' && w.test(x.say)), t + ' 상장폐지 가처분');
ok(Object.keys(J.co).filter(t => grave(t).length).length > 100, '너무 적음'); console.log(`처지 ${Object.keys(J.co).length}곳, 시험 ${n}개, 떨어짐 ${bad}`); process.exit(bad ? 1 : 0);
