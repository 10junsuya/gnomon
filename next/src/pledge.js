// 최대주주가 이 회사 주식을 담보로 맡긴 것과 끝나는 날(pledge.json, tools/pledge.py), 본문에 이름을 붙여 적은 금액(evamt.json, tools/evamt.py)
import PL from './pledge.json' with {type: 'json'}; import EA from './evamt.json' with {type: 'json'}; import {hide} from './people.js';
/* {no, d, l, w 맡긴 이, n 주식, h 지금 지분율, z 담보를 다 잃으면, b 빌린 돈(억), up [[앞으로 올 끝나는 날, 주식]]} */
export const plOf = t => { const r = PL.co[t]; return r ? {...r, w: hide(r.no, r.w), up: (r.e || []).filter(e => e[0] >= PL.asof), k: r.e?.length || 0} : null; };
/* 지금 지분 가운데 담보에 걸린 몫 0~1 */
export const plCut = r => (r.h > 0 ? (r.h - r.z) / r.h : 0);
/* [억 원, 원문의 이름, 갈래, 최대인가, 계약금(억), 원문 조각] */
export const eaOf = i => (i && !i.amt && ['etc', 'lic'].includes(i.ty) ? EA.no[i.no] || null : null);
