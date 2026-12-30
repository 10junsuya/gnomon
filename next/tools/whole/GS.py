# 골드만삭스: 위에서 비스듬히 내려다본 큰 거래장. 자리 하나 = 2026년 3분기 매출 약 1억 달러 (모두 188자리)
from parts import *
import random
W,H=560,341; G=H-4
LEND,EQ=33.65,30.76; FI=22.64+12.07; IB=16.54+6.66+9.04; GBM,AWM,PL=134.58,50.51,1.70; ETC=GBM-LEND-EQ-FI-IB+PL
assert abs(GBM+AWM+PL-186.79)<1e-6 and abs(FI-34.71)<1e-6 and abs(IB-32.24)<1e-6 and abs(ETC-4.92)<1e-6
N=dict(lend=round(LEND),eq=round(EQ),fi=round(FI),ib=round(IB),awm=round(AWM),etc=round(ETC)); assert list(N.values())==[34,31,35,32,51,5]
P0=14.7; T0=74; RH=42; rnd=random.Random(5); cnt=0
yr=lambda i:T0+(i+1)*RH-3
xr=lambda i:30-28*(yr(i)-12-T0+4)/(G-T0+4)+5
# ---- 바닥과 벽: 시세판과 창
P([(30,T0-4),(W-4,T0-4),(W-26,G),(2,G)],'k b',1)
R(30,4,W-34,T0-8,'k b')
R(150,14,300,34,'k'); curve(156,16,288,30,64,8,'l'); [ln(150+i*30,48,150+i*30,51,'t') for i in range(11)]
[(R(158+i*36.4,54,30,7,'t'),ln(162+i*36.4,57.5,162+i*36.4+8+(i*5)%9,57.5,'l'),L(f'M{181+i*36.4} {59 if i%3 else 56}l2 {-3 if i%3 else 3}l2 {3 if i%3 else -3}z','l')) for i in range(8)]
for x in(42,94,462,510):
    w=42 if x<450 else 38; R(x,12,w,48,'k'); 
    for q,(u,h) in enumerate(((3,20),(12,31),(22,16),(29,26))):
        if u+7<w: R(x+u,60-h,7,h,'t'); 
    ln(x+w/2,12,x+w/2,60); ln(x,34,x+w,34)
# ---- 뒷모습으로 앉은 사람, 앞의 화면
def seat(x,y,kind,c='',arm=0):
    global cnt; cnt+=1
    R(x-6.4,y-37,12.8,9,'k'+c); m=y-32.4
    if kind=='lend': L(f'M{x-4:.1f} {m-1.4:.1f}h7l-1.6 -1.6M{x+4:.1f} {m+1.6:.1f}h-7l1.6 1.6','l'+c)
    elif kind=='eq': L(f'M{x-4.6:.1f} {m+2:.1f}l2.2 {-2-rnd.random()*2:.1f}l2 {1+rnd.random():.1f}l2.4 {-2.6-rnd.random():.1f}l2.4 {rnd.random()*2:.1f}','l')
    elif kind=='fi': [ln(x-3.9+i*2.6,m+2.8,x-3.9+i*2.6,m+2.8-1.4-rnd.random()*4) for i in range(4)]
    elif kind=='awm': C(x-1.6,m,2.6,'l'); L(f'M{x-1.6:.1f} {m-2.6:.1f}v2.6l2 1.6M{x+2.6:.1f} {m-1.6:.1f}h2.2M{x+2.6:.1f} {m+1.4:.1f}h2.2','t')
    else: L(f'M{x-3.6:.1f} {m-1.6:.1f}h7M{x-3.6:.1f} {m+.6:.1f}h5M{x-3.6:.1f} {m+2.6:.1f}h6','t')
def body(x,y,c='',arm=0):
    k=.8; q=lambda a,b:f'{x+a*k:.1f} {y+b*k:.1f}'
    ln(x,y-9*k,x,y-1); L(f'M{q(-4.4,-.4)}h{8.8*k:.1f}','l'+c); R(x-5.8*k,y-12*k,11.6*k,2.4*k,'k'+c,.8)
    if arm==1: L(f'M{q(4,-23)}L{q(8,-27)}L{q(7,-34)}M{q(-4,-23)}L{q(-7.4,-20)}L{q(-5.6,-26)}','l'+c)
    elif arm==2: L(f'M{q(4,-23)}L{q(8.4,-21)}L{q(4.4,-28)}M{q(-4,-23)}L{q(-7.4,-20)}L{q(-5.6,-26)}','l'+c)
    else: L(f'M{q(4,-23)}L{q(7.4,-20)}L{q(5.6,-26)}M{q(-4,-23)}L{q(-7.4,-20)}L{q(-5.6,-26)}','l'+c)
    L(f'M{q(-4.4,-12)}L{q(-4.8,-22)}Q{q(-4.4,-25.4)} {q(0,-25.4)}Q{q(4.4,-25.4)} {q(4.8,-22)}L{q(4.4,-12)}Z','p'+c); C(x,y-29*k,3.2*k,'p'+c)
def row(i,n,kind,c='',x0=None,arms=(0,0,1,0,2,0,0,1,0,0,2)):
    y=yr(i); x0=xr(i)+8 if x0 is None else x0; xs=[x0+j*P0 for j in range(n)]
    for x in xs: seat(x,y,kind,c)
    R(xs[0]-8,y-27.6,(n-1)*P0+16,3.4,'k'+c); 
    for x in(xs[0]-6,xs[-1]+6): ln(x,y-24.2,x,y-12,'l'+c)
    for j,x in enumerate(xs): body(x,y,c,arms[(j*3+i)%len(arms)])
row(0,N['lend'],'lend',' a'); row(1,N['eq'],'eq'); row(2,N['fi'],'fi')
# 주식 줄 끝 빈자리: 주문 종이가 쌓인 책상
# ---- 회사 사고팔기: 네 사람이 앉은 탁자 여덟, 위에는 건물과 공장 모형
y=yr(3); g=(H and (35*P0))/8; assert N['ib']==8*4
def model(x,yy,i):
    if i%4==0: R(x-8,yy-12,6,12,'k'); R(x+1,yy-17,7,17,'k'); [ln(x+2.6,yy-14+q*4,x+6.4,yy-14+q*4,'t') for q in range(3)]; [ln(x-6.8,yy-9+q*3.6,x-3.2,yy-9+q*3.6,'t') for q in range(2)]
    elif i%4==1: R(x-9,yy-6,18,6,'k'); L(f'M{x-9:.1f} {yy-6}v-4l6 4v-4l6 4v-4l6 4','k'); R(x+4,yy-15,3,9,'k')
    elif i%4==2: R(x-7,yy-10,14,10,'k'); L(f'M{x-4.6:.1f} {yy-7.4}h9M{x-4.6:.1f} {yy-5}h7','t'); C(x+3.6,yy-3,1.7,'l')
    else: L(f'M{x-3:.1f} {yy}l-2 -3.4q2 -9 5 -12.6q3 3.6 5 12.6l-2 3.4z','k'); C(x,yy-8,1.4,'t')
for i in range(8):
    x=xr(3)+i*g
    for u,f in((6,1),(17,1),(g-19,-1),(g-8,-1)): sit(x+u,y,24,f); cnt+=1
    R(x+22,y-11,g-46,2,'k'); L(f'M{x+25:.1f} {y-9}V{y}M{x+g-27:.1f} {y-9}V{y}','l'); model(x+g/2-1,y-11,i)
# ---- 맡은 돈 굴리기 두 줄, 끝의 다섯은 그 밖
a=26; row(4,a,'awm'); row(5,N['awm']-a,'awm'); row(5,N['etc'],'etc','',xr(5)+8+P0*28)
def shelf(x,y,n):  # 낮은 책장
    for q in range(n): R(x+q*19,y-20,19,20,'k'); ln(x+q*19,y-10,x+19+q*19,y-10); [ln(x+3+q*19+u*3,y-2-v,x+3+q*19+u*3,y-7.6-v,'t') for u in range(5) for v in(0,10)]
e=xr(4)+8+P0*26+4; shelf(e,yr(4)-3,5); plant(e+10,yr(4)-23,.9); plant(e+84,yr(4)-23,.9); R(e+36,yr(4)-32,8,9,'k'); ln(e+36,yr(4)-28,e+44,yr(4)-28,'t'); R(e+48,yr(4)-29,12,6,'k')
e=xr(1)+8+P0*31+2; shelf(e,yr(1)-3,2); plant(e+28,yr(1)-23,.9)
plant(xr(5)+8+P0*26,yr(5),1.3); plant(xr(5)+8+P0*33.6,yr(5),1.2)
assert cnt==188,cnt
save('GS',(W,H),'골드만삭스. 넓은 거래장에 사람들이 줄지어 앉아 화면을 보고, 가운데 줄에서는 건물과 공장 모형을 놓고 마주 앉아 있어요.',
 [(yr(0)-18,[['돈과 주식 빌려주기','34억 달러',1]]),(yr(1)-18,[['주식과 옵션 사고팔기','31억 달러',0]]),(yr(2)-18,[['채권, 외환, 원자재','35억 달러',0]]),(yr(3)-14,[['인수합병 자문과 발행','32억 달러',0]]),(yr(4)-4,[['맡은 돈 굴리기','51억 달러',0]]),(yr(5)-7,[['그 밖','5억 달러',0]])],
 '자리 하나가 2026년 3분기 매출 약 1억 달러예요. 파란 줄은 헤지펀드 같은 큰손에게 돈과 주식을 빌려주고 번 돈이고, 1년 전에는 17억 달러였어요. 채권, 인수합병, 그 밖은 노몬 셈으로 묶은 값이에요.',
 ['2026년 3분기 분기보고서','https://www.sec.gov/Archives/edgar/data/886982/000088698226000532/'])
