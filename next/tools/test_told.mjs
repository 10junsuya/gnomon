// 공시와 보고서에 이미 적힌 답을 묻지 않나, 옮긴 말이 원문에 글자 그대로 있나, 한 해 몫의 셈이 맞나.
// node tools/test_told.mjs <묶음 파일> [events-doc-kr 폴더] [3분기보고서 폴더]    폴더를 주면 원문과도 맞춘다
const ASOF_ = JSON.parse((await import('fs')).readFileSync(new URL('../src/live.json', import.meta.url), 'utf8')).asof;
import fs from 'fs'; import zlib from 'zlib';
const [, , file, DOC, REP] = process.argv; process.argv = [process.argv[0], process.argv[1], file, '000000']; const {ctxOf, L, P, ld} = await import('./test_ir.mjs'); process.exitCode = 0;
const T = JSON.parse(fs.readFileSync(new URL('../src/asktold.json', import.meta.url), 'utf8')), RC = JSON.parse(fs.readFileSync(new URL('../src/ratecap.json', import.meta.url), 'utf8')), {LAWK, FRAUDK, LENDK} = L.told, flat = s => String(s).replace(/\s+/g, ' ');
const gz = f => (fs.existsSync(f) ? zlib.gunzipSync(fs.readFileSync(f)).toString('utf8') : ''), docs = t => { const s = DOC && gz(`${DOC}/${t}.json.gz`); return s ? JSON.parse(s) : null; }, num = s => +s.replace(/,/g, ''), won = s => { const m = /(?:([\d,]+)조 ?)?(?:([\d,.]+)억)? 원/.exec(s); return m ? (m[1] ? num(m[1]) * 1e4 : 0) + (m[2] ? num(m[2]) : 0) : NaN; };
let n = 0, nq = 0, ns = 0, ny = 0; const bad = [];
if (REP) for (const [t, k] of [...Object.entries(LAWK).map(([t, k]) => [t, k[3]]), ...Object.entries(FRAUDK).map(([t, k]) => [t, k[2]])]) { const s = gz(`${REP}/${t}.txt.gz`), d = docs(t), all = s + (d ? Object.values(d).map(z => z[2]).join(' ') : ''); for (const g of k) { n++; if (!all.includes(g)) bad.push([t, '원문에 없는 글', g]); } }
/* 손으로 적은 소송 글 속 금액이 근거 글자나 그 공시에 있는 수와 맞나 */
if (REP) for (const [t, k] of Object.entries(LAWK)) { const D = docs(t) || {}, src = [...k[3], (D[k[0]] || ['', '', ''])[2], (D[k[5]] || ['', '', ''])[2]].join(' '), N = [...src.matchAll(/\d[\d,]*(?:\.\d+)?/g)].map(m => num(m[0])).filter(v => v); for (const m of `${k[4] || ''} ${k[1]}`.matchAll(/(?:([\d,]+)조 ?)?(?:([\d,.]+)억)? (?:원|달러)/g)) { const v = (m[1] ? num(m[1]) * 1e4 : 0) + (m[2] ? num(m[2]) : 0); if (!v) continue; n++; if (![1, 1e3, 1e6, 1e8].some(u => N.some(x => Math.abs(x * u / 1e8 - v) <= (v < 10 ? .06 : .51)))) bad.push([t, '근거에 없는 금액', m[0]]); } if (!D[k[0]] || k[5] && !D[k[5]]) bad.push([t, '없는 공시', k[0]]); }
if (REP) for (const [no, k] of Object.entries(LENDK)) if (k) { const b = flat((docs(k[3]) || {})[no]?.[2] || ''); for (const g of k[4]) { n++; if (!b.includes(g)) bad.push([k[3], no, '공시에 없는 글', g]); } }
/* 하나씩 읽고 적은 사실(src/etcask.json)의 근거 글자가 그 공시에 그대로 있나 */
const NEED = JSON.parse(fs.readFileSync(new URL('./etcask_need.json', import.meta.url), 'utf8')), EK = JSON.parse(fs.readFileSync(new URL('../src/etcask.json', import.meta.url), 'utf8')); let ne = 0;
const CK = JSON.parse(fs.readFileSync(new URL('../src/cashk.json', import.meta.url), 'utf8'));
for (const no of [...Object.keys(EK), ...Object.keys(CK)]) { const [t, ...k] = NEED[no] || []; if (!t) { bad.push([no, '근거 글자가 없음']); continue; } const D = docs(t); if (D) for (const w of k) { ne++; if (!flat((D[no] || []).join(' ')).includes(w)) bad.push([t, no, '공시에 없는 글자', w]); } }
for (const t of Object.keys(P.co).filter(c => P.co[c][7])) {
  const x = ctxOf(t); for (const [d, g] of [['ask', 'PROASK'], ['jb', 'PROJB'], ['whyai', 'WHYAI9'], ['askai', 'PROASKAI']]) try { ld(d, g, t); } catch {}
  const Q = L.askList({P, t, D: x.D, f: x.f || {}, C: null, LQ: '2026Q3'}), D = docs(t); if (Q.filter(z => /^(b:law|b:verd|a:law)/.test(z.id)).length > 1) bad.push([t, '소송 질문이 둘']);
  for (const z of Q) {
    if (/^am:|^p\d|^s\d|^u\d/.test(z.id)) continue; nq++; const no = z.docs?.[0]?.[1] || '', told = T.no[no] || {}, ask = z.q.split(/(?<=[.?]) /).filter(s => s.endsWith('?')).join(' ');
    if (/undefined|null|NaN/.test(z.q) || !/\?$/.test(z.q)) bad.push([t, z.id, z.q]);
    if (CK[no]?.[0] === 1 && /^[ab]:/.test(z.id) && /받기로 했습니다|모으기로|들어왔습니다/.test(z.q)) bad.push([t, z.id, '현금이 없는데 받는다고 함', z.q]);
    /* 답이 공시에 있는데 묻나 */
    if (/^[ab]:(ma|inv|buy)/.test(z.id) && (told.w || told.W) && /(사는|산) 까닭은/.test(ask)) bad.push([t, z.id, '목적이 있는데 까닭을 물음', z.q]);
    if (/^[ab]:(paid|cb|fund)/.test(z.id) && told.u && /어디에 쓰고/.test(ask)) bad.push([t, z.id, '쓸 곳이 있는데 물음', z.q]);
    if (/^b:sale/.test(z.id) && told.d > ASOF_ && /언제 마무리/.test(ask)) bad.push([t, z.id, '날이 있는데 물음', z.q]);
    if (/^a:(ma|inv)/.test(z.id) && told.d && told.d < '20260101') bad.push([t, z.id, '몇 해 전에 끝난 취득', z.q]);
    /* 옮긴 말이 그 공시에 글자 그대로 있나 */
    if (D && /공시에는 (목적|까닭|바뀐 까닭|고친 까닭)을 ‘|돈을 마련하는 법은 ‘|해지한 까닭은 ‘/.test(z.q)) { const k = /^v:(?:late|amt|slow)(\d+)/.exec(z.id)?.[1], src = flat(k ? Object.entries(D).filter(([a]) => a.endsWith(k)).map(([, d]) => d[2]).join(' ') : D[no]?.[2] || ''); for (const m of z.q.matchAll(/(?:까닭을|목적을|법은|까닭은) ‘([^’]+)’/g)) { ns++; if (src && !src.includes(m[1])) bad.push([t, z.id, '공시에 없는 말', m[1]]); } }
    if (/^e:/.test(z.id)) { const m = /‘(.+)’(?:[을를]| 계약을 해지했다고) 공시했습니다/.exec(z.q)?.[1], c = v => String(v).replace(/[\s·ㆍ\u00ad-]|\([^)]*\)/g, ''); ns++; if (!m || D && !c((D[no] || []).join(' ')).includes(c(m).replace(/등$/, '')) || /등’/.test(z.q) && /해지|종료|상실|중단/.test(T.etc[t].find(e => e[1] === no)[3])) bad.push([t, z.id, '제목이 다름', z.q]); }
    /* 한 해 몫 × 기간 = 계약 금액 */
    const y = /고르게 나누면 한 해 ([\d,조 .]*억? 원)/.exec(z.q); if (y && /^[ab]:con/.test(z.id)) { ny++; const a = won(/에서 ([\d,조 .]*억 원)으로 (?:늘었다고|줄었다고) 고쳐 공시했습니다/.exec(z.q)?.[1] /* 고쳐서 바뀐 계약은 지금 금액으로 나눈다 */ || z.q.replace(/7월 뒤에 맺은 계약[^.]*\. /, '').split('고르게')[0].match(/[\d,조 .]*억 원/g)?.[0] || ''), v = won(y[1]); if (!(a / v > 1.9 && a / v < 45)) bad.push([t, z.id, '한 해 몫', a, v]); const m = /계약 기간은 (?:[^.]*?뒤 )?(?:(\d+)년)?(?: ?(\d+)개월)?입니다/.exec(z.q); if (m && (m[1] || m[2]) && Math.abs(a / v - (+(m[1] || 0) + (m[2] || 0) / 12)) > .1 * a / v) bad.push([t, z.id, '한 해 몫과 기간', z.q]); }
    /* 아홉 달을 한 해 치로 나눈 가동률을 내렸다고 하나 */
    const r = /지난해 ([\d.]+)%에서 올해 1~9월 ([\d.]+)%로 내렸/.exec(z.q); if (r && /^(v:rate|rate)/.test(z.id) && (RC[t] || []).some(c => Math.abs(c[0] - r[2]) < .06)) bad.push([t, z.id, '한 해 치 생산능력으로 나눈 가동률', z.q]);
  }
}
console.log(`질문 ${nq}개, 사람이 옮긴 글 ${n}개, 공시와 글자로 맞춘 말 ${ns}개, 한 해 몫 ${ny}개, 하나씩 읽은 공시의 근거 ${ne}개, 틀림 ${bad.length}`); bad.slice(0, +process.env.N || 20).forEach(b => console.log('  틀림', b.join(' | ').slice(0, 300))); if (bad.length) process.exitCode = 1;
