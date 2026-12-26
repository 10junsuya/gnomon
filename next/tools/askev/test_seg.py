"""부문 표 시험.  FILINGS=보고서 폴더 [ASKOUT=public/ask] python3 test_seg.py
① 꼴마다 손으로 만든 줄 ② 모든 회사: 부문 + 기타 + 조정 = 합계, 합계 = 회사 전체 매출, 같은 부문이 두 번 들지 않음, 원문 줄에 그 숫자가 있음 ③ 원문을 눈으로 읽어 둔 회사 ④ 질문의 증거 파일(public/ask)도 같은 값"""
import json,os,re,sys,collections
import graph as G, segtab as T
from kr import num,read
bad=[]
def ok(x,m):
    if not x: bad.append(m)
# ① 꼴
X=lambda *a:[float(z) if z is not None else None for z in a]
val=lambda H,w:(lambda r:r and [(z,v) for z,v,_ in r[0]])(T.read(H,w))
B=['부문','부문 합계']
ok(val([B,['가','나','다']],X(5,3,2,10))==[('가',5),('나',3),('다',2)],'하나씩')
ok(val([['영업부문','중요한 조정사항'],B*2,['가','나','가','나']],X(5000,3000,8000,-1000,-500,-1500,6500))==[('가',4000),('나',2500)],'두 묶음')
ok(val([['영업부문','중요한 조정사항'],B*2,['보고부문','기타부문']*2,['가','나','가','나']],X(5000,3000,1000,9000,-1000,-500,0,-1500,7500))==[('가',4000),('나',2500)],'두 묶음, 이름 없는 기타 칸 (한세예스24홀딩스)')
ok(val([B,['가','나'],['부문의 합계','부문의 합계 합계']*2,['영업부문','중요한 조정사항']*2],X(500,-20,480,300,0,300))==[('가',480),('나',300)],'부문마다 합계')
ok(T.read([B,['철강','인프라부문','이차전지'],['무역','건설']],X(100,60,40,30,230)) is None,'윗줄의 어느 칸이 갈라졌는지 모르는 표 (POSCO홀딩스)')
ok(T.read([B,['지주부문','사업부문'],['가','나','다','라']],X(4000,14000,15000,1200,900,35100)) is None,'앞에 이름 없는 칸 (풍산홀딩스)')
ok(T.read([B,['가','나','다']],X(5000,3000,2000,11000)) is None,'합계가 맞지 않는 줄')
ok(T.read([['가','나','다']],X(5,3)) is None,'칸이 모자란 줄')
ok(G.whole('016450')['t'] is None,'12월 결산')
# ② 모든 회사
E={};st=collections.Counter();off=[]
for c in G.PK['co']:
    try: L,h=G.load(c)
    except (FileNotFoundError,OSError): continue
    x=[]; A=G.whole(c); G.segs(L,lambda k,s,v,p,u,ln,raw,**kw:x.append((k,s,v,p,ln,raw,kw)),A)
    if not x: continue
    E[c]=x; st['회사']+=1; name=G.PK['co'][c][0]
    for k in {z[0] for z in x}:
        Z=[z for z in x if z[0]==k]; s,adj,tot=Z[0][6]['chk']
        nm=lambda s:re.sub(r'\s','',' '.join(y for y in s.split('|')[:2] if re.search('[가-힣]',y))); st['올해와 1년 전을 견준 표']+=1; ok(nm(Z[0][5])==nm(Z[0][6]['was'][1]),(c,name,k,'올해와 1년 전이 다른 줄에서 옴',nm(Z[0][5]),nm(Z[0][6]['was'][1])))   # 같은 자: 부문끼리 판 것이 든 줄과 뺀 줄을 견주지 않는다 (LG화학)
        j=0 if Z[0][6]['per']=='3분기' else 1; x_,y_=[A[q][j] if len(A[q])>j else None for q in 'cp']; a_,b_=sum(z[2] for z in Z),sum(z[3] for z in Z)
        if k=='seg_rev' and x_ and y_ and a_>0 and b_>0: st['두 해의 부문 합을 회사 매출과 견줌']+=1; ok(abs((b_/y_)/(a_/x_)-1)<(.06 if abs(a_/x_-1)<.02 else .35),(c,name,'부문 합 ÷ 회사 매출이 두 해에 크게 다름',round(a_/x_,3),round(b_/y_,3)))
        ok(len({z[4] for z in Z})==1,(c,name,k,'한 부문 표의 한 줄에서 온 값이 아님')); ok(len({z[1] for z in Z})==len(Z),(c,name,k,'같은 이름이 두 번'))
        ok(tot is None or abs(s+adj-tot)<=abs(tot)*1e-5+.02,(c,name,k,'부문 + 조정이 합계와 다름',s,adj,tot))
        ok(sum(z[2] for z in Z if z[2]>0)<=s+sum(-z[2] for z in Z if z[2]<0)+abs(s)*.01+.02 or k!='seg_rev',(c,name,'부문의 합이 표보다 큼'))
        if k=='seg_rev':
            t=s+adj if tot is None else tot; q=A['c'][0] if Z[0][6]['per']=='3분기' else (A['c'][1:] or [None])[0]
            if not q: st['견줄 매출이 없음']+=1
            elif any(x and abs(t/x-1)<=.01 for x in ([A['c'][0]] if Z[0][6]['per']=='3분기' else A['c'][1:])): st['합계 = 전체 매출']+=1
            else: off.append((c,name,round(t),round(q)))
            for z in Z: ok(z[2]>=0 or not q,(c,name,z[1],'부문 매출이 0보다 작음',z[2]))
# 합계가 화면의 매출과 다른 곳은 원문을 읽어 두었다: 부문끼리 판 것을 빼지 않은 표(LG화학, 동국제약, 이지홀딩스, 골프존홀딩스), 그만둔 사업 때문에 1~9월 매출을 다시 적은 곳(동화기업, 태림포장, 서진시스템: 표의 합계 = 이번 보고서의 매출), 그만둔 사업이 든 표(크리스에프앤씨), 9월 결산(방림)
print(dict(st),'전체 매출과 다른 곳',len(off),off); ok(len(off)<=15,('전체 매출과 다른 회사가 늘었음',off)); ok(st['회사']>=350,('읽힌 회사가 줄었음',st['회사']))
ok(all(abs(t/q-1)<.4 for _,_,t,q in off),('전체 매출과 40% 넘게 다름',off))
# ③ 원문을 읽어 둔 값 (억 원)
FX={'016450':{('seg_rev','의류제조'):16167,('seg_rev','자동차부품제조'):3599,('seg_rev','의류판매'):1818,('seg_op','자동차부품제조'):121.7,('seg_op','의류판매'):2.3,('seg_op','출판인쇄'):-18.2},
 '051910':{('seg_rev','석유화학'):145559},'012330':{('seg_rev','A/S용 부품 사업부문'):103988},'139480':{('seg_rev','건설업'):6255,('seg_op','건설업'):-1172},'028670':{('seg_rev','LNG'):3136,('seg_op','곡물사업'):11.3},'074600':{('seg_rev','Ceramic'):247.8},'352820':{('seg_rev','플랫폼'):3034}}
for c,f in FX.items():
    y={z[:2]:z[2] for z in E.get(c,[])}; w_={z[:2]:z[3] for z in E.get(c,[])}
    if c=='051910': ok(abs(w_.get(('seg_rev','LG에너지솔루션'),0)-188519.9)<1,(c,'LG에너지솔루션 1년 전 매출',w_.get(('seg_rev','LG에너지솔루션'))))
    for k,v in f.items(): ok(k in y and abs(y[k]-v)<=max(.06,abs(v)*.0005+.5*(abs(v)>1000)),(c,k,v,y.get(k)))
ok(not E.get('005490'),'POSCO홀딩스: 조정만 적은 표를 읽음')
# ④ 증거 파일
O=os.environ.get('ASKOUT'); n=0
for c in E if O else []:
    p=f'{O}/{c}.js'
    if not os.path.exists(p): continue
    s=open(p,encoding='utf8').read(); o=json.loads(s[s.index(']=')+2:-1]); y={(z[0],z[4]):[] for z in E[c]}
    for z in E[c]: y[(z[0],z[4])].append((z[2],z[3]))
    for e in o.get('E',o.get('e',[])):
        if str(e[0]).startswith('seg_'):
            n+=1; ok(any(k==e[0] and any(abs(v-e[2])<=(.51 if abs(v)>=100 else .06) and (e[3] is None or abs(p-e[3])<=(.51 if abs(p)>=100 else .06)) for v,p in V) for (k,_),V in y.items()),(c,'증거 파일의 부문 값이 원문과 다름',e[:4]))
print('증거 파일의 부문 값',n,'개'); ok(not O or n>500,'증거 파일에 부문 값이 없음')
# ⑤ 상황 장부의 부문: 영업이익이라고 적은 줄이 원문에서도 이익 줄인가, 같은 줄을 여기서 읽은 값과 같은가
JB=os.environ.get('JBOUT') or os.path.dirname(os.path.abspath(__file__))+'/../../public/jb'; n=0
q_=lambda z:re.sub(r'[\s㈜().,]|\(주\)|주식회사','',z)
for f in sorted(os.listdir(JB)) if os.path.isdir(JB) else []:
    s=open(f'{JB}/{f}',encoding='utf8').read()
    if not f[0].isdigit() or '"부문"' not in s: continue
    c=f[:6]; d=json.loads(s[s.index(']=')+2:].rstrip().rstrip(';'))
    for x in d.get('where',[]):
        if x['k']!='부문' or x['of'] not in('rev','op') or not x.get('src'): continue
        l=x['src'][0]['q'].split('|')[0].strip(); ok(x['of']!='op' or not re.search('비용|원가|이자|수수료|매출액?$',l) or len({z['q'].split('|')[0] for z in x['src']})>1,(c,'영업이익이 아닌 줄을 영업이익이라고 적음',l))
        for e in E.get(c,[]):
            if e[0]!='seg_'+x['of'] or e[4]!=x['src'][0]['l'] or (e[6]['per']=='3분기')!=(x['per']=='석달'): continue
            y=[z for z in x['it'] if q_(z[0])==q_(e[1])]; cell=[v*u for v in (num(z) for z in read(c).split('\n')[e[4]-1].split('|')) if v for u in (1e-8,1e-5,1e-2)]
            if y: n+=1; ok(abs(y[0][1]-e[2])<=max(.06,abs(e[2])*2e-4) or e[6]['chk'][0]!=0 and any(abs(y[0][1]-v)<=max(.02,abs(v)*1e-5) and abs(e[2])<abs(v)*1.0001+.06 for v in cell) and x['of']=='rev',(c,x['of'],e[1],'상황 장부',y[0][1],'부문 표',e[2]))
print('상황 장부와 견준 부문 값',n,'개')
for b in bad[:40]: print('틀림',*b if isinstance(b,tuple) else (b,))
print('부문 표 시험','통과' if not bad else f'{len(bad)}가지 떨어짐'); sys.exit(bool(bad))
