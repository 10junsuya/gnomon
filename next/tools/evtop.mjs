// 개요의 큰 공시 둘(topEv) 가운데 질문에도 대본에도 없는 것 → src/evtop.json. 공시(evx)나 질문을 다시 만들면 맨 끝에 돌려요: bash tools/audit/dump.sh 가 묶은 파일을 같이 써요
// node tools/evtop.mjs <온 회사 화면 글.gz (NOEVTOP=1 로 뽑은 것)>
const ASOF_ = JSON.parse((await import('fs')).readFileSync(new URL('../src/live.json', import.meta.url), 'utf8')).asof;
import fs from 'fs'; import zlib from 'zlib'; const L = zlib.gunzipSync(fs.readFileSync(process.argv[2])).toString().trim().split('\n').map(s => JSON.parse(s)), co = {}; let n = 0;
const W = {mkt: /상장|관리종목|거래소|매매/, reorg: /회생|파산|연체|갚지|부도/, own: /최대주주/, red: /감자|줄이/, merge: /합치|합병|나누|나뉘|넘겨|사 온|주식교환|분할/, fraud: /횡령|배임|회계/, stop: /멈|중단|정지/};
for (const o of L) { const J = JSON.stringify(o.q), T = J + JSON.stringify(o.s), out = [];
  const B2 = [...o.top].sort((a, b) => b[2] - a[2]), PICK = [...B2.slice(0, 2), ...B2.slice(2).filter(z => /불성실공시법인으로 지정/.test(z[3]))];   /* 불성실공시는 상장에 걸린 일이라 차례와 상관없이 (판타지오) */
  for (const [no, ty, w, s] of PICK) { if (/불성실공시법인으로 지정/.test(s)) { if (!/불성실/.test(T)) { out.push([no, ty, s]); n++; } continue; } if (w < 10 || ty === 'ceo' || !/^\d{14}$/.test(no || '')) continue; const d = /\d+월 \d+일/.exec(s)?.[0], a = /(?:[\d,]+조 ?)?[\d,.]+억 원/.exec(s)?.[0]; if (J.includes(no) || d && T.includes(d) || a && T.includes(a) || W[ty]?.test(T)) continue; out.push([no, ty, s]); n++; }
  if (out.length) co[o.t] = out; }
fs.writeFileSync(new URL('../src/evtop.json', import.meta.url), JSON.stringify({asof: ASOF_, co})); console.log('질문과 대본에 더할 큰 공시', n, '건', Object.keys(co).length, '곳');
