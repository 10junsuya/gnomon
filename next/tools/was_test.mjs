// 시험이 같이 쓰는 것: 고쳐 낸 공시의 처음 금액과 끝나는 날을 공시 줄(public/evx)에서 다시 확인한다 (src/was.json 을 믿지 않는다). test_ir.mjs, test_say.mjs
import fs from 'fs'; const C = {}, U = new URL('../public/evx/', import.meta.url);
export const evOf9 = t => C[t] ||= (() => { try { const s = fs.readFileSync(new URL(`${t}.js`, U), 'utf8'); return JSON.parse(s.slice(s.indexOf(']=') + 2).trim().replace(/;$/, '')).i; } catch { return []; } })();
const md = (d, y, m, n) => +d.slice(4, 6) === +m && +d.slice(6) === +n && (!y || d.startsWith(y));
export const D3 = '(\\d{4})년 (\\d+)월 (\\d+)일';
/* 처음 금액으로 말한 것이 맞나: 이 회사의 고친 공시 가운데 처음 금액이 그 값인 것 */
export const first9 = (t, is, a, ym = '') => evOf9(t).some(i => i.a0 && i.fix && is(a, i.a0 / 1e8) && (!ym || [i.d, String(i.old || '')].some(d => d.startsWith(ym))));
export const wasForms = (A, is) => [
  [`^(?:(?:(\\d{4})년 )?(\\d+)월 (\\d+)일에 |그 뒤 )금액이 ${A}에서 ${A}(?:으로|로) (늘었다고|줄었다고) 고쳐 공시했습니다(?:\\([^)]*\\))?\\.$`, (x, y, m, n, a, b, w) => evOf9(x.t).some(i => i.fix && (i.a0 ? is(a, i.a0 / 1e8) : 1) && is(b, i.amt / 1e8) && (!i.a0 || (w[0] === '늘') === i.amt > i.a0) && (!m || i.fix.some(f => md(f[0], y, m, n))))],
  [`^(?:(?:(\\d{4})년 )?(\\d+)월 (\\d+)일에는 )?.{2,14} 날[도을] ${D3}에서 ${D3}로 (늦췄습니다|당겼습니다)\\.$`, (x, y, m, n, y0, m0, d0, y1, m1, d1, w) => { const p = (a, b, c) => a + b.padStart(2, '0') + c.padStart(2, '0'), s = p(y0, m0, d0), e = p(y1, m1, d1); return (w[0] === '늦') === e > s && evOf9(x.t).some(i => i.fix && i.e0 === s && i.end === e && (!m || i.fix.some(f => md(f[0], y, m, n)))); }],
  [`^순이익이 (늘어난|줄어든) 데는 (?:세금도 한몫했습니다|투자한 회사의 손익 가운데 이 회사 몫\\(지분법\\)도 (?:${A} (이익|손실)|0원)에서 (?:${A} (이익|손실)|0원)으로 바뀐 것이 한몫했습니다)\\.$`, (x, w, b, bs, a, as) => { const N = globalThis.PROJB?.[x.t]?.niw, T = N.p[0] - N.p[1], g = N.g.find(z => z[0] === (b || a ? '지분법과 관계기업' : '법인세')); return (w[0] === '늘') === T > 0 && !!g && (g[1] - g[2]) * T > 0 && (!b || is(b, Math.abs(g[2])) && (bs === '손실') === g[2] < 0) && (!a || is(a, Math.abs(g[1])) && (as === '손실') === g[1] < 0); }],
];
