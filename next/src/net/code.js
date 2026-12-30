// 그물 얼린12 의 code.mjs (731f18bce379). tools/netmake.py 가 옮겼다. 여기서 고치지 말 것
// 짧은 답 꼴 ↔ 앱의 조건. 답: [["원문 토막","코드"], …]. 코드 읽는 법은 답꼴.md
// 한 토막에 조건이 둘이면 " & ", 둘 중 하나면 " | ". 맨 앞 "-" 는 아님(빼기)
/* 자료는 앱이 정한 길(tools/seek_load.mjs)로만 읽는다. XF 는 앱과 똑같은 것, X 는 낱말 하나씩 읽을 때 쓰는 것(표가 없어 0곳 되묻기를 하지 않는다) */
import {X as XF} from './x.js';import * as S from '../proseek.js';import * as CO from '../proseekco.js';export {XF};const {P,F,W}=XF;
const NAMES9=CO.namesOf,CANON9=CO.canon,called0=CO.called,NAY9=CO.NAY||[];
/* 앱의 parse 가 멈추는 문장이 있어도 채점과 훈련이 멈추지 않게 */export const CRASH=[];export const parse=(t,x)=>{try{return S.parse(t,x);}catch(e){CRASH.push(t);return {c:[],lost:[t],note:[],none:[],show:[t],how:[],hint:[],kind:null,crash:1};}};
export const nayHit=q=>NAY9.find(z=>z[0].test(q));
export const called=(q,c,X)=>called0?called0(q,c,X):false;
export const {halts,askify,goSay,run,say,MET,MT,EVT,START,seeName}=S;export const X={P,F,W};export {P,F,W};
/* 지금 상태 자료(t:'s')를 붙인다. 앱의 seek_test 와 같은 길. 없으면 지난 판 앱으로 보고 넘어간다 */

/* 매출 품목 */
export const money=k=>['won','end'].includes(MT[k]?.u);
/* 앱이 '큰, 낮은'처럼 수 없는 말에 두는 기준. proseek.js 의 close1 과 같은 값 */
const HI=k=>['op','ni','cfo','fcf','capex'].includes(k)?1000:START(k,'ge').v,LO=k=>({cur:100,cash:50,debt:100,opm:3,gpm:10,roe:3,npm:3,rate:50,invd:30,ard:30,cust:10,sgam:10,inv:100,assets:1000,ppe:100,liab:500,eq:500,ca:500,cl:300}[k]??(['op','ni','cfo','fcf','capex'].includes(k)?10:START(k,'ge').v));
/* '거의 없는, 0에 가까운'의 기준: 돈은 10억, 비율은 10%, 날수는 10일 */export const NIL=k=>10;
const BIG=k=>money(k)?30:MT[k].u==='일'?20:5;
const names=new Map();   // 업종, 테마, 묶음 이름은 앱의 사전으로 되읽는다. 하나로 읽히지 않으면 없는 이름
const INDS=new Set(Object.values(P.co).map(c=>c[2]));/* 업종의 정식 이름은 그 업종. 앱이 이름의 한 조각('전해액'의 전해)만 못 읽었다고 하는 것은 읽은 것으로 */export const inOf=n=>{if(!names.has(n)){let c=null;for(const q of [n,n+' 업종']){const r=parse(q,X),z=r.c[0];if(r.c.length===1&&r.lost.every(w=>n.includes(w)&&w!==n)&&(['i','w','g'].includes(z.t)||z.t==='p')&&!z.no){c=z;break;}}if((!c||c.t==='p')&&INDS.has(n))c={t:'i',k:[n]};names.set(n,c);}return names.get(n);};
const NM=new Map(Object.entries(P.co).map(([c,v])=>[v[0].replace(/^\(주\)|\s/g,''),c]));[['현대차','005380'],['현대자동차','005380'],['한국전력','015760'],['기아차','000270'],['LG엔솔','373220'],['포스코','005490'],['네이버','035420']].forEach(([n,c])=>{if(!NM.has(n)&&P.co[c])NM.set(n,c);});
export const coOf=n=>{const c=NM.get(String(n).replace(/\s/g,''));if(c)return [c,P.co[c][0]];const z=NAMES9?.(X).m.get(CANON9(n));return z?.length===1?[z[0],P.co[z[0]][0]]:null;};
/* 줄임말과 옛 이름까지 */const coN=n=>coOf(n);export {coN};
const per=(w,c)=>{if(w==null)return c;if(w==='@2025')return {...c,ly:1};if(w==='@2026')return {...c,yt:1};if(w==='@3q')return {...c,q:1};if(w==='@l4')return c.t==='top'&&c.g||['yup','ydn','tb','tl'].includes(c.op)?{...c,l4:1}:null;const m=/^@(202[1-4])$/.exec(w);return m?{...c,fy:+m[1]}:null;};
const num=s=>s!=null&&/^-?\d+(\.\d+)?$/.test(s)?+s:null;
/* 앱에 새로 생긴 꼴: st 지금 상태, from 매입처, pd 매출 품목, ev … soon 앞둔 일, ev … 7d 날수, 견주기의 x배 +포인트, 여러 해, 증가율끼리 */
export const ST=['halt','exam','delist','risk','mgmt','warn','reorg','bank','opin','refuse','limit','gc','miss','dish','open'];const sq=s=>String(s).replace(/\s/g,'');
const nmOf_=(n,T)=>{const c=coOf(n);if(c&&T?.[c[0]])return c;const k=sq(n);return T?.[k]?[k,k]:c;};
const gm=new Map();export const goods=n=>{n=n.trim();if(!gm.has(n)){const p=parse(n+' 만드는 회사',XF),c=p.c[0];gm.set(n,p.c.length===1&&!p.lost.length&&['p','w'].includes(c.t)&&!c.no?c:null);}return gm.get(n);};
let NMF=null;export const setNm=f=>{NMF=f;};
function one(s){let no=0;s=s.trim();if(s[0]==='-'){no=1;s=s.slice(1).trim();}const N=c=>c&&(no?{...c,no:1}:c);let m;
  /* 앱의 findName 이 푼 이름. #번호 는 여럿 가운데 하나 */if((m=/^nm (.+?)(?:#(\d+))?$/.exec(s))){const c=NMF?.(m[1]);return !c?null:m[2]!=null?N(c.t==='or'?c.a[+m[2]]:c):no&&c.t==='or'?null:N({...c});}
  if((m=/^in (.+)$/.exec(s)))return N(inOf(m[1]));if((m=/^mk (코스피|코스닥|코넥스|kospi|kosdaq)$/i.exec(s))){m[1]=({kospi:'코스피',kosdaq:'코스닥'})[m[1].toLowerCase()]||m[1];}if(m)return N({t:'k',k:m[1]});
  /* 회사 여럿 가운데, 이름이 같은 묶음, 사 오는 재료 */if((m=/^grp (.+)$/.exec(s))){const L=m[1].split('+').map(z=>coN(z));return L.length>1&&L.every(Boolean)?N({t:'g',n:L.map(z=>z[1]).join(', '),k:L.map(z=>z[0])}):null;}if((m=/^kin (.+)$/.exec(s))){const c=parse(m[1]+' 계열사',X).c;return c.length===1&&c[0].t==='g'?N({...c[0],no:undefined}):null;}if((m=/^raw (.+)$/.exec(s))){const c=parse(m[1]+'을 사 오는 회사',X).c;return c.length===1&&c[0].rm?N({...c[0]}):null;}
  /* 거르지 말라는 말, 고쳐 말하며 버린 말: 조건이 아니다 */if(s==='skip')return no?null:{t:'skip'};/* 두 분기 견주기 */if((m=/^(\w+) (2[56]q[1-4]) > (2[56]q[1-4])$/.exec(s)))return MT[m[1]]&&m[2]!==m[3]?N({t:'qq',k:m[1],a:Q9(m[2]),b:Q9(m[3]),d:1}):null;if((m=/^see (\w+)\/(\w+)$/.exec(s)))return MT[m[1]]&&MT[m[2]]&&!no?{t:'see',k:m[1],b:m[2],at:''}:null;
  /* 보기만: 조건이 아니라 표에 그 항목을 보이기 */if((m=/^see (\w+)(?: @(2025|2026|3q|2[56]q[1-4]))?$/.exec(s)))return MT[m[1]]&&!no?{t:'see',k:m[1],at:({2025:'2025',2026:'yt','3q':'q'})[m[2]]||(m[2]?Q9(m[2]):'')}:null;/* 상위 몇 곳 빼기 */if((m=/^cut (\w+) (\d+)(?: (bot))?$/.exec(s)))return MT[m[1]]?{t:'cut',k:m[1],n:+m[2],d:m[3]?-1:1,no:1}:null;/* 미만 */if((m=/^(\w+) < (\d+(?:\.\d+)?)$/.exec(s)))return MT[m[1]]?N({t:'m',k:m[1],op:'le',v:+m[2],lt:1}):null;/* 부분 자본잠식: 앱의 꼴 그대로. 둘로 나뉜다 */if(/^capr (?:part|all)$/.test(s))return MT.capr?N({t:'m',k:'capr',op:'le',v:100,lt:1}):null;/* 빚이 거의 없는: 앱의 기준 30% */if(s==='debt <= scant')return N({t:'m',k:'debt',op:'le',v:30});/* 0에 가까운 */if((m=/^(\w+) <= nil$/.exec(s)))return MT[m[1]]?N({t:'m',k:m[1],op:'le',v:NIL(m[1]),lv:1}):null;
  if((m=/^st (\w+)$/.exec(s)))return ST.includes(m[1])?N({t:'s',k:m[1]}):null;if((m=/^from (.+)$/.exec(s))){const c=nmOf_(m[1],F.su);return c&&F.su?.[c[0]]?N({t:'b',k:c[0],n:c[1]}):null;}if((m=/^pd (.+)$/.exec(s)))return N(goods(m[1]));
  if((m=/^ev (\w+) soon$/.exec(s)))return EVT[m[1]]?N({t:'e',k:[m[1]],m:12,up:1}):null;
  if((m=/^co (.+)$/.exec(s))){const c=coOf(m[1]);return c&&no?{t:'g',k:[c[0]],n:c[1],no:1}:null;}if((m=/^to (.+)$/.exec(s))){const c=nmOf_(m[1],F.cu);return c?N({t:'c',k:c[0],n:c[1]}):null;}
  if((m=/^none (.+)$/.exec(s)))return {t:'none',k:m[1]};if(s==='ask')return {t:'none',k:'물어보기'};
  if((m=/^ev (\w+) then (\w+)(?: (\d+)m)?$/.exec(s)))return EVT[m[1]]&&EVT[m[2]]?{t:'af',k:[m[1],m[2]],m:+(m[3]||12)}:null;
  if((m=/^ev ([\w+]+)(?: (\d+)m| @(20\d\d)| (\d+)d)?(?: x(\d+))?(?: (>=|<=)(\d+(?:\.\d+)?)(억|%))?$/.exec(s))){const D=m[4];m.splice(4,1);const k=m[1].split('+');if(!k.every(z=>EVT[z]))return null;return N({t:'e',k,...(D?{d:+D}:m[3]?{y:+m[3]}:{m:+(m[2]||12)}),...(m[4]?{n:+m[4]}:{}),...(m[5]?{[m[7]==='억'?'a':'p']:+m[6],ao:m[5]==='>='?'ge':'le'}:{})});}
  if((m=/^(top|bot|topg|botg) (\w+) (\d+|\?)(?: (@\w+))?(?: (first))?$/.exec(s)))return MT[m[2]]?per(m[4],{t:'top',k:m[2],n:m[3]==='?'?20:+m[3],...(m[3]==='?'?{dn:1}:{}),d:m[1][0]==='b'?-1:1,...(m[1].length===4?{g:1}:{}),...(m[5]?{f:1}:{})}):null;
  if((m=/^(\w+) (<{1,2}|>{1,2}) co (.+?)(?: x(\d+(?:\.\d+)?)| \+(\d+(?:\.\d+)?))?$/.exec(s))){const c=coOf(m[3]);/* 빼기는 앱처럼 no 로 */return MT[m[1]]&&c&&m[4]!=='0'?{t:'co',k:m[1],b:c[0],n:c[1],d:m[2][0]==='<'?-1:1,...(no?{no:1}:{}),...(m[2].length===2?{g:1}:{}),...(m[4]?{x:+m[4]}:{}),...(m[5]?{v:+m[5]}:{})}:null;}
  if((m=/^(\w+) (<{1,2}|>{1,2})avg(?: x(\d+(?:\.\d+)?)| \+(\d+(?:\.\d+)?))$/.exec(s)||/^(\w+) (<<|>>)avg$/.exec(s))&&MT[m[1]])return N({t:'m',k:m[1],op:m[2][0]==='>'?'ih':'il',v:m[4]?+m[4]:null,...(m[3]?{x:+m[3]}:{}),...(m[2].length===2?{g:1}:{})});
  if((m=/^(\w+) > (\w+) (?:(\d)y|@3q)$/.exec(s))&&MT[m[1]]&&MT[m[2]])return N({t:'vs',k:m[1],b:m[2],...(m[3]?{n:+m[3]}:{q:1})});if((m=/^(\w+) >> (\w+) x(\d+(?:\.\d+)?)$/.exec(s))&&MT[m[1]]&&MT[m[2]])return N({t:'vg',k:m[1],b:m[2],x:+m[3]});if((m=/^(\w+) (max|min) @2025$/.exec(s))&&MT[m[1]])return N({t:'m',k:m[1],op:m[2]==='max'?'hi':'lo',v:null,ly:1});
  if((m=/^(\w+)\/(\w+) (>=|<=) (\d+(?:\.\d+)?)$/.exec(s)))return MT[m[1]]&&MT[m[2]]?{t:'rt',k:m[1],b:m[2],op:m[3]==='>='?'ge':'le',v:+m[4],...(no?{no:1}:{})}:null;
  if((m=/^(\w+) (>|>>) (\w+)$/.exec(s))&&MT[m[1]]&&MT[m[3]])return {t:m[2]==='>'?'vs':'vg',k:m[1],b:m[3],...(no?{no:1}:{})};
  if(!(m=/^(\w+) (\S+)(?: ([^@\s]+))?(?: (@\w+))?$/.exec(s))||!MT[m[1]])return null;const [,k,o,v,w]=m,M=(op,x,more)=>N({t:'m',k,op,v:x,...more}),n=num(v);let z;
  if(o==='>='||o==='<='){const op=o==='>='?'ge':'le';if(v==='?')return per(w,M(op,op==='ge'?HI(k):LO(k),{lv:1}));if(v==='big')return M('ge',10000,{lv:1});if(v==='small')return M('le',500,{lv:1});return n==null?null:per(w,M(op,n));}
  if(o==='yoy+'||o==='yoy-'){const op=o==='yoy+'?'yup':'ydn';if(v==='big')return per(w,M(op,BIG(k)));if((z=/^(\d+(?:\.\d+)?)억$/.exec(v||'')))return per(w,M(op,+z[1],{w:1}));return n==null?null:per(w,M(op,n));}
  if(o==='pos'||o==='neg')return v==null?per(w,M(o==='pos'?'ge':'le',0)):null;
  if(o==='qoq+'||o==='qoq-')return n==null?null:M(o==='qoq+'?'qup':'qdn',n);
  if((z=/^(up|dn)(\d+)([qy])$/.exec(o)))return M(z[3]==='q'?z[1]:z[1]==='up'?'yu':'yd',z[3]==='y'?Math.min(4,+z[2]):+z[2],n!=null&&z[3]==='y'?{g:n}:{});
  if((z=/^(pos|neg)(\d+)([qy])$/.exec(o)))return z[3]==='q'?M(z[1]==='pos'?'rge':'rle',0,{n:+z[2]}):M(z[1]==='pos'?'yp':'yn',Math.min(5,+z[2]));/* 자료가 2021년부터 */
  if((z=/^(>=|<=)(\d+)([qy])$/.exec(o))&&n!=null)return M((z[3]==='q'?'r':'y')+(z[1]==='>='?'ge':'le'),n,{n:+z[2]});
  if(o==='turn+'||o==='turn-')return per(w,M(o==='turn+'?'tb':'tl',null));if(o==='loss-')return M('nar',null);if(o==='loss+')return M('wid',null);if((z=/^loss-(\d+)q$/.exec(o)))return M('nq',+z[1]);
  if(o==='>avg'||o==='<avg')return M(o==='>avg'?'ih':'il',null);if(o==='max'||o==='min')return M(o==='max'?'hi':'lo',null);if(o==='flat')return M('flat',5);
  if((z=/^cagr(\d)$/.exec(o))&&n!=null)return M('cg',n,{n:+z[1]});if(o==='mul'&&n!=null)return M('mul',n);if((z=/^since(\d{4})([+-])$/.exec(o)))return M(z[2]==='+'?'yup':'ydn',0,{by:+z[1]});return null;}
/* 회사 보기: go 이름+이름 화면 항목,항목 때. 앱의 규칙이 만드는 꼴 그대로 돌려주려고, 뜻이 같은 반듯한 문장으로 바꿔 앱에 읽힌다 */
export const GOM={rev:'매출',op:'영업이익',opm:'영업이익률',ni:'순이익',npm:'순이익률',gpm:'매출총이익률',gp:'매출총이익',debt:'부채비율',cur:'유동비율',inv:'재고자산',invd:'재고일수',ar:'매출채권',ard:'매출채권일수',cfo:'영업현금흐름',fcf:'잉여현금흐름',capex:'설비투자',cash:'현금',liab:'부채',assets:'자산',eq:'자본총계',sga:'판관비',sgam:'판관비율',roe:'ROE',roa:'ROA'},GOVW={num:'추이',ev:'최근 공시',prod:'제품',chain:'공급망',ask:'예상 질문',script:'발표 대본',sum:'개요',vs:'비교'};
const Q9=s=>'20'+s.slice(0,2)+'Q'+s[3];
export const readGo=s=>{const m=/^go (.+?) (num|ev|prod|chain|ask|script|sum|vs|like)(?: ([a-z]+(?:,[a-z]+)*))?(?: (@20(?:25|26)|@3q|@2[56]q[1-4]|\d+y))?$/.exec(s);return m?{names:m[1].split('+').map(z=>z.trim()).filter(Boolean),v:m[2],ks:m[3]?m[3].split(','):[],at:m[4]||''}:null;};
const goM=new Map();export function goOf(s){if(goM.has(s))return goM.get(s);const g=readGo(s);let r=null;if(g&&g.names.length&&g.ks.every(k=>GOM[k])){const at={'@2025':'작년 ','@2026':'올해 ','@3q':'이번 분기 ','@26q1':'1분기 ','@26q2':'2분기 ','@25q1':'작년 1분기 ','@25q2':'작년 2분기 ','@25q3':'작년 3분기 ','@25q4':'작년 4분기 '}[g.at]||(g.at?g.at.replace('y','년치 '):''),q=g.v==='like'?`${g.names[0]} 비슷한 회사`:`${g.names.join(', ')} ${at}${g.ks.map(k=>GOM[k]).join(', ')} ${GOVW[g.v]}`.replace(/ +/g,' ');const p=parse(q,X);if(p.go?.length||p.asks?.length&&!p.c.length||p.nay?.length&&!p.c.length)r={c:p.c,see:(p.see||[]).map(z=>({t:'see',...z})),go:p.go||[],asks:p.asks||[],nay:p.nay||[],how:p.how||[]};}goM.set(s,r);return r;}
/** 코드 한 토막 → {c:[앱 조건], none:[없는 자료]} 또는 null(못 읽는 코드) */
export function dec(code){const s=String(code||'').trim();if(!s)return null;if(/^go /.test(s)){const g=goOf(s);return g?{c:[],none:[],go:g}:null;}/* 묶어 빼기: not A & B */if(/^not /.test(s)){const d=dec(s.slice(4));return d&&d.c.length>1&&!d.none.length&&d.c.every(z=>z.t!=='top'&&z.t!=='or'&&z.t!=='cut')?{c:[{t:'not',a:d.c}],none:[]}:null;}const c=[],none=[],see=[];let skip=0;for(const a of s.replace(/^capr part$/,'capr >= 0 & capr part').split(' & ')){const o=a.split(' | ').map(one);if(o.some(z=>!z))return null;if(o.length>1){if(o.some(z=>z.t==='none'||z.t==='top'||z.t==='see'))return null;c.push({t:'or',a:o});}else if(o[0].t==='skip')skip=1;else if(o[0].t==='see')see.push(o[0]);else if(o[0].t==='none')none.push(o[0].k);else c.push(o[0]);}return {c,none,...(see.length?{see}:{}),...(skip&&!c.length&&!none.length&&!see.length?{skip:1}:{})};}
/** 모델 글 → [[토막, 코드]] 또는 null */
export function read(t){const s=String(t||'').replace(/```(?:json)?/g,'').trim(),i=s.indexOf('['),j=s.lastIndexOf(']');if(i<0||j<=i)return null;let a;try{a=JSON.parse(s.slice(i,j+1));}catch{/* 답 뒤에 설명을 덧붙인 것: 첫 배열이 닫히는 데까지만 */let d=0,qt=0,e=-1;for(let k=i;k<s.length;k++){const h=s[k];if(qt){if(h==='\\')k++;else if(h==='"')qt=0;}else if(h==='"')qt=1;else if(h==='[')d++;else if(h===']'&&--d===0){e=k;break;}}if(e<0)return null;try{a=JSON.parse(s.slice(i,e+1));}catch{return null;}}return Array.isArray(a)&&a.every(z=>Array.isArray(z)&&z.length===2&&z.every(y=>typeof y==='string'))?a:null;}
