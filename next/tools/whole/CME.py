# CME그룹: 계단식 둥근 거래장에서 손을 들어 외치는 사람들. 조각의 넓이 = 2026년 3분기 선물과 옵션 수수료.
# 한 사람 = 약 1,000만 달러 (모두 128명). 가운데 = 산 쪽과 판 쪽 사이에 서는 청산소
from parts import *
W,H=560,352; CX,CY,RX,RY=284,198,196,116
V=[('금리',4.74),('주가지수',2.99),('에너지',1.96),('농산물',1.78),('금속',.79),('외환',.54)]; T=sum(v for _,v in V); assert abs(T-12.80)<1e-9
N=[round(v*10) for _,v in V]; assert N==[47,30,20,18,8,5] and sum(N)==128
E=lambda a,r,dy=0:(CX+RX*r*math.cos(a),CY+RY*r*math.sin(a)+dy)
RG=[(1,0),(.79,0),(.58,0),(.36,0)]  # 한가운데가 같은 타원 넷이라 조각의 넓이가 값과 맞음
def ell(r,dy,c='k',pad=0): o.append(f'<ellipse class="{c}" cx="{CX}" cy="{CY+dy}" rx="{RX*r+pad:.1f}" ry="{RY*r+pad:.1f}"/>')
# 바닥과 벽이 만나는 줄
ln(0,112,W,112,'l'); ln(0,H-4,W,H-4,'b')
ell(1,0,'k b',5)
for r,dy in RG: ell(r,dy,'k'); ell(r,0,'t',-3) if r<1 else None
# 조각 나누기 (타원을 가운데 각으로 나누면 넓이가 비례)
a0=math.pi-math.pi*V[0][1]/T; cut=[a0]
for _,v in V: cut.append(cut[-1]+2*math.pi*v/T)
assert abs(cut[-1]-a0-2*math.pi)<1e-9
def spoke(a,c='b'): P([E(a,1),E(a,.36)],c)
def edge(a1,a2,r,dy,c):
    n=40; P([E(a1+(a2-a1)*i/n,r,dy) for i in range(n+1)],c)
for a in cut[:-1]: spoke(a)
for r,dy in RG: edge(cut[0],cut[1],r,dy,'a')
spoke(cut[0],'b a'); spoke(cut[1],'b a')
# ---- 사람
ppl=[]
for s,((nm,v),n) in enumerate(zip(V,N)):
    a1,a2=cut[s],cut[s+1]; rad=[(.9,0),(.69,0),(.475,0)]; w=[r for r,_ in rad]; k=[round(n*q/sum(w)) for q in w]; k[0]+=n-sum(k); assert sum(k)==n
    for (r,dy),m in zip(rad,k):
        # 둘레 길이가 고르게 되도록 각을 나눔
        S=[0]; M=200
        for i in range(M): p,q=E(a1+(a2-a1)*i/M,r),E(a1+(a2-a1)*(i+1)/M,r); S.append(S[-1]+math.hypot(p[0]-q[0],1.75*(p[1]-q[1])))
        for j in range(m):
            t=(j+.5)/m*S[-1]; i=next(z for z in range(M) if S[z+1]>=t); x,y=E(a1+(a2-a1)*(i+.5)/M,r,dy); ppl.append((y,x,s))
assert len(ppl)==128
ppl.sort(); cx_done=False
def centre():
    y=CY+12; R(CX-34,y-9,68,17,'k',2); R(CX-37,y-12,74,4,'k',1); [ln(CX-20+i*20,y-7,CX-20+i*20,y+7,'t') for i in range(3)]
arms=('up','fwd','up','phone','up','down','up','fwd')
def clerk():
    for x,f,a in((CX-22,-1,'fwd'),(CX,1,'down'),(CX+22,1,'fwd')): stand(x,CY+9,26,f,a)
    centre(); R(CX-9,CY-6,17,6,'k'); L(f'M{CX-6} {CY-4}h10M{CX-6} {CY-2}h7','t')
drawn=0
for i,(y,x,s) in enumerate(ppl):
    if not drawn and y>CY+20: clerk(); drawn=1
    stand(x,y+8,22,1 if x<CX else -1,arms[(i*5+s)%8],0,'a' if s==0 else '')
# ---- 위: 시세판 (시장 데이터)
bx,bw=196,176; R(bx,4,bw,56,'k b'); L(f'M{bx+14} 60V80M{bx+bw-14} 60V80','l'); ln(bx,15,bx+bw,15); [ln(bx+bw*i/6,4,bx+bw*i/6,60,'t') for i in range(1,6)]
for i in range(6):
    x=bx+bw*(i+.5)/6
    if i==0: L(f'M{x-6} 7h12M{x-6} 12h12M{x-4} 7v5M{x} 7v5M{x+4} 7v5','t')
    elif i==1: L(f'M{x-6} 12l4 -3l3 1l5 -4','l')
    elif i==2: L(f'M{x} 6q-3.6 4 0 6.4q3.6 -2.4 0 -6.4','l')
    elif i==3: L(f'M{x} 13v-7M{x} 9l-3 -2M{x} 9l3 -2M{x} 12l-3 -2M{x} 12l3 -2','l')
    elif i==4: P([(x-5,12.4),(x-3.4,8),(x+3.4,8),(x+5,12.4)],'l',1)
    else: C(x-2.4,9.6,3,'l'); C(x+2.4,9.6,3,'l')
    for j in range(5): ln(x-9,21+j*8,x-9+6+(i*3+j*5)%8,21+j*8,'l'); L(f'M{x+6:.1f} {22+j*8 if (i+j)%3 else 20+j*8}l2 {-3 if (i+j)%3 else 3}l2 {3 if (i+j)%3 else -3}z','t')
# ---- 둘레에 놓인 물건
def cert(x,y,c='k a'):  # 나라 채권 증서
    R(x,y,40,28,c); R(x+3,y+3,34,22,'a'); L(f'M{x+12} {y+14}h16M{x+13} {y+13}l7 -5l7 5zM{x+14.6} {y+14}v5M{x+18.4} {y+14}v5M{x+22} {y+14}v5M{x+25.6} {y+14}v5M{x+12} {y+19.6}h16','a')
for x,y in((14,14),(62,14),(110,14),(14,55),(62,55),(110,55)): L(f'M{x+20} {y-5}l-9 5M{x+20} {y-5}l9 5','a'); C(x+20,y-5.6,.9,'a'); cert(x,y)
def bundle(x,y,n):  # 끈으로 묶은 채권 다발
    for q in range(n): R(x,y-9-q*9,34,9,'k a'); [ln(x+1.5,y-6.6-q*9+u*2,x+32.5,y-6.6-q*9+u*2,'t a') for u in range(3)]; R(x+13,y-9-q*9,7,9,'k a')
R(6,214,72,4,'k a'); [C(x,221,3,'k a') for x in(16,68)]; bundle(8,214,5); bundle(43,214,3)
# 주가지수: 여러 회사 건물이 한 바구니에
x,y=444,86
for i,(w,h) in enumerate(((13,30),(15,46),(12,24),(16,54),(13,36),(14,28))): R(x+6+i*15.6,y-16-h,w,h+10,'k'); [ln(x+9+i*15.6,y-12-h+q*6,x+3+w+i*15.6,y-12-h+q*6,'t') for q in range(int(h/6))]
L(f'M{x+22} {y+4}V{y+34}M{x+82} {y+4}V{y+34}M{x+14} {y+34}h16M{x+74} {y+34}h16','l'); P([(x,y-20),(x+104,y-20),(x+94,y+4),(x+10,y+4)],'k',1); [ln(x+3+q*2.6,y-14+q*6,x+101-q*2.6,y-14+q*6,'t') for q in range(3)]; [ln(x+12+i*13.6,y-20,x+16+i*12.4,y+4,'t') for i in range(7)]
# 에너지: 원유 통과 가스통
def drum(x,y): R(x,y-27,19,27,'k'); L(f'M{x} {y-18.6}h19M{x} {y-8.6}h19','t'); L(f'M{x+9.5} {y-17.4}q-3.6 4.4 0 6.4q3.6 -2 0 -6.4','l')
drum(500,198); drum(521,198); drum(510.5,170.4); R(542,164,14,34,'k',6); R(546,158,6,6,'k'); L('M544 158h10','l')
# 농산물: 옥수수, 밀 자루, 소
def cob(x,y,rot):
    go(x,y,rot); L('M0 0q-7 -10 -4 -24q4 -8 8 0q3 14 -4 24z','k'); [L(f'M{-4.4+j*.2:.1f} {-6-j*4.4:.1f}q4.4 2 8.8 0','t') for j in range(5)]; L('M-1.4 -24V-1M2.4 -24V-2','t'); L('M0 2q-10 -5 -9 -18q7 6 9 18zM0 2q10 -5 9 -18q-7 6 -9 18z','k'); gc()
for x,r in((463,-16),(478,4),(493,20)): cob(x,320,r)
go(0,18)
R(452,300,54,30,'k',3); L('M452 306h54M460 306v-3M470 306v-3M480 306v-3M490 306v-3M500 306v-3','t'); L('M479 312v13M479 317l-4 -3M479 317l4 -3M479 322l-4 -3M479 322l4 -3','l')
L('M516 330v-13q-1 -11 6 -11h20l3 -5l4 3l5 1l-1 5l-5 2q-1 6 -3 8v10h-4v-9h-17v9h-4v-8','k'); L('M516 309q-4 3 -3 12M524 306q4 6 9 1','l'); C(549,305.6,.6,'l'); gc()
# 금속: 금괴 / 외환: 여러 나라 동전
def bar(x,y): P([(x,y),(x+3,y-7),(x+17,y-7),(x+20,y)],'k',1); ln(x+6,y-3.4,x+14,y-3.4,'t')
gx=236
for j,n in enumerate((5,4)): [bar(gx+j*10.4+i*20.8,347.4-j*7.4) for i in range(n)]
for i,h in enumerate((5,8,4,6)): [o.append(f'<ellipse class="k" cx="{142+i*17}" cy="{345-j*3.4:.1f}" rx="7.6" ry="2.8"/>') for j in range(h)]
for i,(x,y) in enumerate(((112,330),(92,336.6))): C(x,y,11,'k'); C(x,y,8.4,'t'); L(('M{0} {1}l4 5l4 -5M{2} {3}v5M{4} {3}h6'.format(x-4,y-5,x,y,x-3)) if i==0 else f'M{x+3} {y-3.4}q-6 -3.4 -6 3.4q0 6.8 6 3.4M{x-5} {y-1}h6M{x-5} {y+1.4}h6','l')
save('CME',(W,H),'CME그룹. 둥근 계단에 선 사람들이 손을 들고, 둘레에 채권 증서와 건물, 기름통, 옥수수와 소, 금괴, 동전이 놓여 있어요. 가운데 탁자에는 청산소 직원이 있어요.',
 [(20,[['시장 데이터 매출','2.4억 달러',0]]),(72,[['주가지수','3.0억 달러',0]]),(150,[['금리','4.7억 달러',1]]),(178,[['에너지','2.0억 달러',0]]),(206,[['청산소에 맡은 돈','1,552억 달러',0]]),(290,[['농산물','1.8억 달러',0]]),(332,[['금속','0.8억 달러',0],['외환','0.5억 달러',0]])],
 '둥근 거래장 조각의 넓이가 2026년 3분기 선물과 옵션 수수료이고, 한 사람이 약 1,000만 달러예요. 가운데 청산소는 산 사람과 판 사람 사이에 서서 못 갚는 쪽을 대신해요. 맡은 돈은 9월 말 값이고 회사 돈이 아니에요.',
 ['2026년 3분기 분기보고서','https://www.sec.gov/Archives/edgar/data/1156375/000115637526000068/cme-20260930.htm'])
