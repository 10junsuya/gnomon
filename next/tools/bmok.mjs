// 크게 움직인 줄(public/bm)에서 나온 문장을 다시 맞춘다. 화면 글만 보고 자료의 줄 이름, 금액, 자기자본의 %를 찾는다. test_ir, test_say 가 같이 쓴다
const NM = {'투자한 회사(관계기업, 공동기업)의 지분을 사는 데': /관계기업|공동기업|지분법/, '다른 곳에 빌려주는 데': /대여금/};
const near = (p, v) => Math.abs(+p - v) <= (v >= 10 ? .56 : .051);
export const outOk = (o, s, is) => { const m = /^올해 1월부터 9월까지 (.+)을 썼습니다\. 9월 말 자기자본의 (.+)입니다\.$/.exec(s); if (!m || !(o?.eq > 0)) return false; const P = m[2].split(', ').map(z => parseFloat(z)), G = Object.keys(NM).map(k => { const i = m[1].indexOf(k); return i < 0 ? null : [k, /^ ([^,가-힣]*(?:약 )?[\d,.조억천만 ]+원)/.exec(m[1].slice(i + k.length))?.[1]]; }).filter(Boolean); return G.length === P.length && G.every(([k, a], i) => o.m.some(z => z.r?.[0] === 'cf' && z.r[2] < 0 && z.b > z.a && NM[k].test(z.r[1]) && is(a.replace(/ 원$/, ''), -z.r[2]) && near(P[i], -z.r[2] / o.eq * 100))); };
export const borOk = (o, a, is) => !!o?.m.some(z => z.r?.[0] === 'cf' && z.r[2] > 0 && /차입|사채|발행/.test(z.r[1]) && is(a, z.r[2]));
export const ociOk = (o, a, p, is) => !!o?.m.some(z => z.z === 'oci' && /재평가/.test(z.k) && z.b > 0 && is(a, z.b) && near(p, z.p));
export const taxOk = (o, a, p, is) => !!o?.m.some(z => z.z === 'tax' && z.b > 0 && is(a, z.b) && near(p, z.p));
