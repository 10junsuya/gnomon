// 질문, 대본, 지난 질문 다시 묻기의 시험.  node tools/askev/test.mjs 묶은파일(table, ask, sc, prev, vs, asAgo 를 내보내는 것)
import fs from 'fs';import assert from 'assert';import path from 'path';import {fileURLToPath} from 'url';
globalThis.window=globalThis;globalThis.localStorage={getItem(){return null},setItem(){}};globalThis.sessionStorage=globalThis.localStorage;globalThis.location={search:'',hash:'',href:'http://x/'};globalThis.document={head:{append(){}},createElement(){return{getContext(){return new Proxy({},{get:()=>()=>({width:0,data:[]})})},style:{}}},querySelector(){return null},addEventListener(){},documentElement:{dataset:{},classList:{add(){}}}};globalThis.addEventListener=()=>{};
const PB=path.join(path.dirname(fileURLToPath(import.meta.url)),'../../public/');(0,eval)(fs.readFileSync(PB+'prokr.js','utf8'));for(const z of ['below.js','askfit.js','bigev.js','whyq.js'])(0,eval)(fs.readFileSync(PB+z,'utf8'));const P=globalThis.PROKR,L=await import(path.resolve(process.argv[2]));
const ld=(d,g,c)=>{const f=PB+d+'/'+c+'.js';if(!fs.existsSync(f))return null;(0,eval)(fs.readFileSync(f,'utf8'));return globalThis[g][c]},all=Object.keys(P.co).filter(c=>P.co[c][7]);let n=0;const ok=(x,m)=>{n++;assert(x,JSON.stringify(m))},J=JSON.stringify,A5=x=>x.map(z=>z.q).join('|');
const BAD=/undefined|NaN|null|\[object|Infinity(?! [A-Z])|  |−−/;
for(const c of all){const D=L.asAgo(L.table(P,c),'2026Q3'),f=ld('fact','PROFACT',c)||{},A=ld('ask','PROASK',c),jb=ld('jb','PROJB',c),a=L.ask.asks({P,t:c,D,f,A,J:jb}),b=L.ask.asks({P,t:c,D,f,A,J:jb});
 ok(J(a)===J(b),['되풀이',c]);ok(a.every((x,i)=>x.sec!=='state'||a.slice(0,i).every(z=>z.sec==='state')),['회사 상황이 맨 위가 아님',c]);ok(a.every((x,i)=>x.sec!=='big'||a.slice(0,i).every(z=>['state','big'].includes(z.sec))),['큰 일이 위가 아님',c]);ok(new Set(a.map(x=>x.id)).size===a.length,['같은 이름표',c]);
 for(const x of a){ok(!BAD.test(x.q+J(x.ev||[])),[c,x.q]);ok(['floor','gap','state','big'].includes(x.sec),[c,x.id]);ok(x.sec!=='gap'||x.src?.length,['어긋난 곳에 원문이 없음',c,x.id]);ok(/\?$/.test(x.q),[c,x.q]);ok(!/(?<!판)매수(?!차익|권)|(?<!판)매도(?!가능|청구)|목표가|저평가/.test(x.q),[c,x.q])}
 if(A?.r?.length)ok(!a.some(x=>x.k==='rate'),['묵은 가동률',c]);
 const s=L.sc.script({P,t:c,D,f,J:jb});for(const x of s)for(const r of x.n)ok(!BAD.test(r.slice(0,4).join('|').replace(/null/g,'')),[c,x.h,r]);for(const x of s)ok(!BAD.test(x.s.join(' ')),[c,x.h,x.s.join(' ')])}
// 자료 없는 회사, 깨진 자료
const c0='009150',D0=L.asAgo(L.table(P,c0),'2026Q3');for(const [D,f,A] of [[{},{},null],[D0,{},null],[D0,null,null],[{'2026Q3':{rev:null,op:3}},{},{q:[],r:[],s:[],e:[],d:[]}],[Object.fromEntries(Object.entries(D0).map(([k,v])=>[k,{...v,rev:0}])),{deal:[]},null]]){ok(Array.isArray(L.ask.asks({P,t:c0,D,f,A})),'깨진 자료');L.prev.again({text:'가동률은 언제 오릅니까?\n재고는?\n이익률 전망',P,t:c0,D,f,A})}
// 지난 질문
const T=L.prev,A=ld('ask','PROASK',c0),X=ld('asktxt','PROASKT',c0),F=ld('fact','PROFACT',c0),R=t=>T.again({text:t,P,t:c0,D:D0,f:F,A,X});
ok(T.split('1. 가동률은 언제 회복됩니까? 재고는 언제 줄어듭니까?\n\n- 배당 계획은 어떻습니까\nA: 잘 모르겠습니다\n짧음').length===3,T.split('1. 가동률은 언제 회복됩니까? 재고는 언제 줄어듭니까?\n\n- 배당 계획은 어떻습니까\nA: 잘 모르겠습니다\n짧음'));
ok(T.split('가'.repeat(50000)).length<=1&&T.split('').length===0&&T.split(null).length===0,'긴 글, 빈 글');ok(T.split(Array(100).fill(0).map((_,i)=>`질문 내용이 ${i} 번입니다`).join('\n')).length===40,'많은 줄');
let r=R('패키지솔루션 이익률 개선은 이어집니까?')[0];ok(/패키지솔루션 영업이익률은 15\.\d%로, 1년 전 5\.\d%보다 높아졌습니다/.test(r.q)&&r.q.endsWith(r.old),r.q);r=R('MLCC 가격 인상은 계속됩니까?')[0];ok(/MLCC 평균 판매가격이 .*21\.4% 올랐다고/.test(r.q),r.q);
r=R('유리기판 양산 일정에 바뀐 것이 있습니까?')[0];ok(r.kept&&r.q===r.old,r);r=R('전고체 로봇 우주선은 언제 나옵니까?')[0];ok(r.kept,r.q);r=R('<script>alert(1)</script> 이익률은 (어떻습니까?')[0];ok(r,'이상한 글자');R('가동률 [ ( * + ? \\ 은 언제 오릅니까');n++;
for(const c of all.filter((_,i)=>i%9===0)){const f=ld('fact','PROFACT',c)||{},Z=T.again({text:'가동률은 언제 회복됩니까?\n재고는 언제 줄어듭니까?\n이익률은 이어집니까?\n수주 상황은 어떻습니까?\n판매가격 인상은 계속됩니까?\n증설 일정은 그대로입니까?\n현금은 충분합니까?\n고객이 늘었습니까?',P,t:c,D:L.asAgo(L.table(P,c),'2026Q3'),f,A:ld('ask','PROASK',c),X:null});for(const x of Z)ok(!BAD.test(x.q+J(x.ev||[])),[c,x.q])}
console.log('통과',n,'가지,',all.length,'곳');
