// 개요의 '시장 점유율'에서 못 쓸 줄을 빼고, 무엇의 점유율인지 이름을 단다. 이름은 회사가 적은 글을 읽고 붙인 것만 쓰고, 없으면 '어느 시장인지 적지 않음'이라고 한다. 시험: node tools/test_share.mjs
import NAMES from './sharenames.json' with {type: 'json'};
const JUNK = /판매량|생산량|출하량|수량|매출액|판매액|금액|실적$|가입자 ?수|회선/, DEAL = /창업투자|벤처투자|투자 ?실적|운용 ?규모/, FIN = /은행|증권|보험|금융|^투자/;
/* 시장 이름: 회사가 적은 문장과 표를 하나씩 읽고 붙인 것 (sharenames.json, 2026-12-27). [글에 든 말, 이름]. 새 글이라 맞는 것이 없으면 모른다고 한다 */
export function market(code, z) { const t = `${z.q || ''} ${z.t || ''} ${z.src || ''}`; const a = (NAMES[code] || []).find(([k]) => !k || t.includes(k))?.[1] || ''; return z.mk && !z.auto ? z.mk : a || z.mk || ''; }   // z.mk: 자료를 만들 때 붙인 이름(proshare.py). 규칙으로 붙인 것(auto)보다 손으로 읽은 것이 먼저
/* 표 하나를 쓸 만하게: 못 쓸 줄을 빼고 남는 것이 없으면 null */
export function shareOf(z, ind = '') {
  const t = `${z.t || ''} ${z.src || ''}`; if (z.k === 'share' && DEAL.test(z.t || '') && !FIN.test(ind)) return null;       // 투자 회사의 순위표 (아세아)
  if (z.k === 'own' && /MVNO|알뜰폰/.test(t) && !/당사|이 회사/.test(z.r.map(r => r[1]).join())) return null;                 // 업계 전체의 몫 (LG헬로비전)
  if (!z.r) return z; const r = z.r.filter(x => !(x[0] === 'me' && JUNK.test((x[1] || '').replace(/\s/g, '')))); return r.some(x => x[0] === 'me') || r.length === z.r.length && r.length ? {...z, r, j: r.map(x => z.r.indexOf(x))} : null;
}
const PLAIN = /^(?:당사|이 회사|자사|점유[율률]|시장점유[율률]|비율|합계|계|전체|국내|내수|수출|구분)?$/;
export const NOMK = '이 회사 (어느 시장인지 적지 않음)';
/* 우리 회사 줄의 이름. 이미 제품 이름이 있으면 그대로 */
export const nameOf = (r, z, code) => { const n = [r[1], r[2]].filter(Boolean); if (n.some(x => !PLAIN.test(x.replace(/\s/g, '')))) return n.join(', '); const m = market(code, z); return m || NOMK; };
