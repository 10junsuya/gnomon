// 회사 하나에 대해 이미 가진 것을 모두 뽑아요: node next/tools/facts.mjs MU  (쓰기 전에 읽을 자료. 먼저 export_co.mjs 가 돌아 있어야 해요)
import fs from 'node:fs'; import path from 'node:path'; import {fileURLToPath} from 'node:url';
import {METRIC, now, series, scale, show} from '../src/metrics.js';
const here = path.dirname(fileURLToPath(import.meta.url)), t = process.argv[2], w = {NOMON: {}};
new Function('window', fs.readFileSync(path.join(here, '..', 'public', 'co', t + '.js'), 'utf8'))(w); const c = w.NOMON[t], P = (...a) => console.log(...a);
P(`# ${c.n} (${t}) ${c.cat} · ${c.tag}\n${c.one}\n${c.intro?.sum || ''}`);
P('\n## 프로그램이 셈한 숫자: 이름 = 지금 (분기) / 1년 전 | 지난 분기들'); const rows = c.f || (c.q?.q || []).map(r => r.slice(0, 4));
for (const k of Object.keys(METRIC)) { const v = rows.length ? now(rows, k) : null; if (!v) { P(`${k} ${METRIC[k].t} = 없음`); continue; } const s = series(rows, k, 12), sc = scale(k, s, c.q.cur); P(`${k} ${METRIC[k].t} = ${show(k, v.v, c.q.cur)} (${v.q}) / ${v.was == null ? '없음' : show(k, v.was, c.q.cur)} | ${sc.unit}: ${s.map(x => `${x[0]} ${(x[1] / sc.d).toFixed(1)}`).join(', ')}`); }
P('\n## 겨루는 회사 값'); for (const k of ['revg', 'opm', 'gm', 'inv', 'capp']) if (c.vs[k]) P(k, c.vs[k].map(x => `${x[0]} ${x[2]} (1년 전 ${x[3] || '없음'}, ${x[4]}) ${x[5]}`).join(' / '));
if (c.intro) { P('\n## 소개 글 (제목 그대로 @개요:제목조각 으로 가져다 쓸 수 있음)'); for (const s of c.intro.sec) { P('?', s.h); for (const r of s.rows) P('  -', r.join(' | ')); for (const r of s.riv) P('  겨룸', r.slice(0, 3).join(' | ')); for (const r of s.time) P('  연혁', r.join(' | ')); if (s.mix.length) P('  동전 있음:', s.mix.map(m => m[0] + ' ' + m[2]).join(', '), '→', s.out.map(m => m[0] + ' ' + m[2]).join(', '), '|', s.note); } }
P('\n## 제품 쪽'); for (const x of c.cats) { P(`[${x.k}]`); for (const i of x.items) { P(' *', i.name, '-', i.one); for (const s of i.specs || []) P('    ', s.join(' | ')); if (i.body) P('    >', i.body); } }
P('\n## 거래 상대'); P(c.lab[0], c.up.map(r => r.slice(0, 3).join('|')).join(' ; ')); P(c.lab[1], c.down.map(r => r.slice(0, 3).join('|')).join(' ; '));
P('\n## 최근 소식'); for (const n of c.news) P(n.d, n.kind, n.t, n.src?.[0]?.[1] || ''); P('\n## 출처'); for (const s of c.src) P(s.join(' '));
