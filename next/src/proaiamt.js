// 미리 만들어 둔 질문(public/askai)에 박힌 회사 전체의 금액이 앱의 표와 같은가. 글은 만든 때의 숫자를 그대로 갖고 있어서, 표를 고치면 여기서 어긋난다.
// 읽을 때(proai.js 의 ready)와 묶기 전 시험(tools/test_askai.mjs)이 같이 쓴다. 부문이나 자회사, 계약의 금액은 여기서 보지 않는다(시험이 따로 본다)
const n = x => +String(x || 0).replace(/,/g, '');
const A = '(−?(?:[\\d,]+조 ?)?(?:[\\d,.]+(?:억|만)?)? ?원)', J = '(?:으로|로|이|가|은|는|을|를)?';
export const amt = v => { const m = /^(−?)(?:([\d,]+)조)? ?(?:([\d,.]+)(억|만)?)? ?원$/.exec(String(v).trim()); if (!m || !m[2] && !m[4]) return null; return (m[1] ? -1 : 1) * (n(m[2]) * 1e4 + n(m[3]) * (m[4] === '만' ? 1e-4 : 1)); };
const SG = {영업이익: ['op', 1], 영업손실: ['op', -1], 순이익: ['ni', 1], 순손실: ['ni', -1], 매출: ['rev', 1]};
/* [무엇, 언제(now 이번 석 달이나 분기 말, ago 1년 전, ye 지난해 말), 억 원, 글] */
export function said(q) {
  const out = [], P = q.split(/(?<=[.?]) /), put = (k, w, s, sg = 1, t) => { const v = amt(s); if (v != null) out.push([k, w, v * sg, t]); }; let last = null, q3 = false;
  P.forEach((p, i) => {
    let m; if (/^(올해 1~9월|지난해|올해)/.test(p)) q3 = false; if (/^3분기|^이번 분기/.test(p)) q3 = true;
    /* '3분기에 영업손실이 77억 원 났습니다.' '그런데 순손실이 …' */
    if (m = new RegExp(`^(?:3분기에 |그런데 )?(영업이익|영업손실|순이익|순손실)이 ${A} 났습니다\\.$`).exec(p)) { if (/^3분기에/.test(p) || last && last[2]) { put(SG[m[1]][0], 'now', m[2], SG[m[1]][1], p); last = [SG[m[1]][0], p, 1]; return; } }
    else if (last && (m = new RegExp(`^1년 전에는 (영업이익|영업손실|순이익|순손실)이 ${A}이었습니다\\.$`).exec(p))) { put(SG[m[1]][0], 'ago', m[2], SG[m[1]][1], p); return; }
    if (m = new RegExp(`^(?:올해 )?3분기 (매출|영업이익|순이익)은 (?:1년 전|1년 전 같은 때) ${A}에서 ${A}(?:으로|로) `).exec(p)) { put(SG[m[1]][0], 'ago', m[2], 1, p); put(SG[m[1]][0], 'now', m[3], 1, p); }
    if (m = new RegExp(`^3분기 (매출|영업이익|순이익)이 ${A}(?:입니다|으로)`).exec(p)) put(SG[m[1]][0], 'now', m[2], 1, p);
    if (m = new RegExp(`^1년 전 ${A}(?:이던|였던) 3분기 매출이 올해는 ${A}`).exec(p)) { put('rev', 'ago', m[1], 1, p); put('rev', 'now', m[2], 1, p); }
    if (m = new RegExp(`^3분기 영업이익은 ${A}이 났는데, 영업에서는 현금이 ${A} 빠져나갔습니다`).exec(p)) { put('op', 'now', m[1], 1, p); put('cfo', 'now', m[2], -1, p); if (m = new RegExp(`^1년 전에는 ${A} 들어왔습니다`).exec(P[i + 1] || '')) put('cfo', 'ago', m[1], 1, P[i + 1]); }
    if (m = new RegExp(`^3분기에 공장과 설비 같은 유형자산에 쓴 돈이 ${A}(?:으로|로), 1년 전 ${A}보다`).exec(p)) { put('capex', 'now', m[1], 1, p); put('capex', 'ago', m[2], 1, p); }
    if (m = new RegExp(`^9월 말 재고(?:자산)?가? ?1년 전 ${A}에서 ${A}(?:으로|로) `).exec(p)) { put('inv', 'ago', m[1], 1, p); put('inv', 'now', m[2], 1, p); }
    if (m = new RegExp(`^9월 말 재고(?:자산)?(?:은|는) ${A}(?:으로|로) 지난해 말 ${A}`).exec(p)) { put('inv', 'now', m[1], 1, p); put('inv', 'ye', m[2], 1, p); }
    if (m = new RegExp(`^9월 말 부채가 지난해 말 ${A}에서 ${A}(?:으로|로) `).exec(p)) { put('liab', 'ye', m[1], 1, p); put('liab', 'now', m[2], 1, p); }
    /* 1년 안에 갚을 빚 */
    const D = '1년 안에 (?:갚을|갚아야 할|갚는 날이 돌아오는) (?:차입금과 사채|빚)';
    if (m = new RegExp(`${D}(?:은|는|이|가) (?:9월 말 )?(?:지난해 말 ${A}에서 )?(?:9월 말 )?${A}(?:으로|로|이|입|인|,)`).exec(p)) { if (m[1]) put('due', 'ye', m[1], 1, p); put('due', 'now', m[2], 1, p); }
    else if (m = new RegExp(`${D}\\(${A}\\)`).exec(p)) put('due', 'now', m[1], 1, p);
    if (m = new RegExp(`차입금과 사채는 ${A}에서 ${A}(?:으로|로) `).exec(p)) { put('due', 'ye', m[1], 1, p); put('due', 'now', m[2], 1, p); }
    if (m = new RegExp(`(?:바로 쓸 수 있는 돈|현금과 단기 금융자산)(?:은|이) (?:지난해 말 )?${A}에서 ${A}(?:으로|로) `).exec(p)) put("ready", "now", m[2], 1, p); else
    if (m = new RegExp(`(?:바로 쓸 수 있는 (?:현금과 단기 금융자산|돈)|(?:가진 )?현금과 단기 금융자산)(?:은|이|가) ?\\(?${A}`).exec(p) || (m = new RegExp(`현금과 단기 금융자산\\(${A}\\)`).exec(p))) put('ready', 'now', m[1], 1, p);
    if (m = new RegExp(`(?:^|9월 말 |고 |가진 )현금은 ${A}(?:이|입|인)`).exec(p)) put('cash', 'now', m[1], 1, p);
    if (m = new RegExp(`(?:9월 말|같은 때) 현금은 (지난해 말 |)${A}에서 ${A}(?:으로|로) `).exec(p)) { if (m[1]) put('cash', 'ye', m[2], 1, p); put('cash', 'now', m[3], 1, p); }
  });
  return out;
}
/* T: {now, ago, ye} 마다 {rev, op, …, due, ready}. 표에 값이 없으면 견주지 않는다. 어긋난 것만 돌려준다 */
export const near = (a, b) => Math.abs(a - b) <= Math.max(Math.abs(b) < 10 ? .06 : 1.01, Math.abs(b) * .002);
export const off = (q, T) => said(q).filter(([k, w, v]) => T[w]?.[k] != null && !near(v, T[w][k])).map(([k, w, v, t]) => [k, w, v, T[w][k], t]);
