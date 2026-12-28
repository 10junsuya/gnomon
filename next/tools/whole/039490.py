# 키움증권: 지점 없는 회사. 언덕 동네 창문 100개 = 개인 투자자 거래 100, 파란 25개가 키움. 전깃줄이 땅 밑 서버로. 서버 줄의 길이 = 1~9월 부문 영업이익.
import random
from parts import *
random.seed(3)
W,H=560,344; HT,HB=236,328  # 서버실 천장, 바닥
STEP=[(0,146,210),(146,305,196),(305,428,182),(428,560,168)]
base=lambda x:next(y for a,b,y in STEP if a<=x<b)
wins=[]  # (x,y)
CW,CHH=15.6,15
def grid(x,y,c,r,mx=4,skip=()):  # 창 자리 모으기: y는 건물 바닥
    for j in range(r):
        for i in range(c):
            if (i,j) not in skip: wins.append((x+mx+i*CW+1.6,y-(j+1)*CHH-2))
def flat(x,y,c,r,g=0,mx=4):  # 집: 창 c칸 r층, g=1층 높이
    w=c*CW+2*mx-.6; h=r*CHH+g+5; R(x,y-h,w,h,'k'); R(x-1.6,y-h-2.6,w+3.2,2.6,'k'); grid(x,y-g,c,r,mx); return w,h
def door(x,y,w=8,h=12): R(x,y-h,w,h,'k'); C(x+w-1.8,y-h/2,.5)
def tank(x,y): R(x,y-9,11,8,'k',2); L(f'M{x+1.6} {y-1}v1M{x+9.4} {y-1}v1M{x} {y-5}h11','t')
def aerial(x,y): L(f'M{x} {y}v-13M{x-5} {y-11}h10M{x-3.6} {y-8}h7.2','t')
# ---- 뒤쪽 산과 구름
L('M0 116q30 -34 62 -24q34 -44 84 -34q22 -22 58 -16q40 6 66 36t60 30','t'); cloud(28,44,.8); cloud(196,26,.6); cloud(500,34,.7)
# ---- 언덕
pts=[(0,210)]
for a,b,y in STEP: pts+=[(a,y),(b,y)]
P(pts+[(560,HT),(0,HT)],'k',1); P(pts,'b')
for a,b,y in STEP[1:2]:  # 계단
    P([(a,y),(a,y+14)],'b')
    for i in range(4): R(a-20+i*5,y+14-3.5*(i+1),20-i*5,3.5,'k')  # 계단
for y in range(178,234,6):
    for x in range(6+(y//6%2)*9,556,18):
        if base(x)<y-4 and random.random()<.5: L(f'M{x} {y}h9v4','t')
# ---- 집들
y=210; w,h=flat(6,y,4,3,4); tank(14,y-h-2.6); aerial(52,y-h-2.6)
# 맞배집: 창 2
x=86; R(x,y-39,42,39,'k'); P([(x-4,y-39),(x+21,y-56),(x+46,y-39)],'k',1); L(f'M{x+4} {y-43.6}h34M{x+11} {y-48.4}h20','t'); wins+=[(x+5,y-34),(x+24,y-34),(x+5,y-17),(x+27,y-17)]; door(x+19.4,y,6.6,13)
# 아파트 5칸 6층
y=196; w,h=flat(154,y,5,6,11); R(186,y-10,16,10,'k'); ln(194,y-10,194,y); L(f'M160 {y-7}h18M210 {y-7}h18M160 {y-3}h18M210 {y-3}h18','t'); R(170,y-h-11,20,8.4,'k'); aerial(222,y-h-2.6)
# 가게 딸린 집: 3칸 2층
w,h=flat(250,y,3,3,17); R(253,y-15,46,15,'t'); L(f'M249 {y-17}h54l-2 6h-50z','k'); [ln(255+i*6,y-17,255.6+i*5.8,y-11,'t') for i in range(8)]; door(284,y,9,10); R(257,y-9,20,7,'t'); 
# 오피스텔 3칸 7층
y=182; w,h=flat(315,y,3,7,8); door(335,y,11,7); R(323,y-h-10,14,7.4,'k'); C(330,y-h-6.3,2.4,'t'); aerial(355,y-h-2.6)
# 옥탑방: 3
x=377; R(x,y-22,44,22,'k'); R(x-1.6,y-24.6,47.2,2.6,'k'); wins+=[(x+4,y-17),(x+28,y-17)]; door(x+18,y,7.6,13); R(x+4,y-44.6,22,20,'k'); R(x+2.4,y-47,25.2,2.6,'k'); wins.append((x+9,y-40)); L(f'M{x+29} {y-24.6}v-9h14v9M{x+33} {y-33.6}v9M{x+38} {y-33.6}v9','t')
# 빌라 4칸 4층
y=168; w,h=flat(434,y,4,4,3); tank(478,y-h-2.6); tank(464,y-h-2.6)
# 낮은 집 3칸 + 2
x=508; R(x,y-39,50,39,'k'); P([(x-3,y-39),(x+8,y-52),(x+42,y-52),(x+53,y-39)],'k',1); [ln(x+6+i*7,y-40.4,x+11+i*5.6,y-50.6,'t') for i in range(6)]; wins+=[(x+3+i*15.6,y-33) for i in range(3)]+[(x+3,y-17),(x+34.2,y-17)]; door(x+20,y,9,15); 
assert len(wins)==100,len(wins)
# ---- 창 100개, 켜진 25개
on=[]; order=sorted(range(100),key=lambda i:(wins[i][0],wins[i][1])); 
for k in range(25): on.append(order[4*k+random.randrange(4)])
assert len(set(on))==25==round(25.2)
for i,(x,y) in enumerate(wins):
    if i in on:
        R(x,y,12.4,10.4,'k a'); C(x+3.8,y+4,1.6,'a'); L(f'M{x+1.2:.1f} {y+10.4:.1f}v-1.8q0 -2.6 2.6 -2.6q2.6 0 2.6 2.6v1.8M{x+7} {y+3.4:.1f}h4.2v3.4h-4.2zM{x+9.1:.1f} {y+6.8:.1f}v3.4','a')
    else:
        R(x,y,12.4,10.4,'k t'); m=random.randrange(5)
        if m==0: ln(x+6.2,y,x+6.2,y+10.4,'t'); ln(x,y+5,x+12.4,y+5,'t')
        elif m==1: L(f'M{x+1.6:.1f} {y}q3 5 0 10M{x+3.8:.1f} {y}q2 5 0 10M{x+10.8:.1f} {y}q-3 5 0 10M{x+8.6:.1f} {y}q-2 5 0 10','t')
        elif m==2: [ln(x,y+2+j*2.1,x+12.4,y+2+j*2.1,'t') for j in range(3)]
        elif m==3: L(f'M{x+3} {y+10.2:.1f}l.6 -3h3l.6 3M{x+5:.1f} {y+7}q-3 -2 -2 -4M{x+5:.1f} {y+7}q3 -1 3 -4M{x+5:.1f} {y+7}v-4','t')
        else: ln(x+6.2,y,x+6.2,y+10.4,'t')
# ---- 전봇대와 전깃줄, 땅 밑으로 내려가는 관
PX=[(80,210,112),(243.5,196,124),(309.4,182,134),(426,182,104),(505,168,94)]
def pole(x,y,h):
    R(x-1.4,y-h,2.8,h,'k'); R(x-11,y-h+5,22,1.8,'k'); R(x-8,y-h+13,16,1.8,'k')
    for a in(-9.6,-5,5,9.6): R(x+a-.8,y-h+2.4,1.6,2.6,'k')
    R(x+2,y-h+17,6.4,10,'k',1.4); L(f'M{x+3.6} {y-h+17}v-2.2M{x+6.8} {y-h+17}v-2.2M{x+2} {y-h+20}h6.4','t')
    P([(x-4.4,y-h+15),(x-4.4,HT)],'l'); R(x-6,y-6,3.2,6,'k'); C(x-4.4,y-h+15,1)
def wire(x1,y1,x2,y2,s,c='l'): L(f'M{x1:.1f} {y1:.1f}Q{(x1+x2)/2:.1f} {(y1+y2)/2+s:.1f} {x2:.1f} {y2:.1f}',c)
tops=[(x,y-h) for x,y,h in PX]
for (a,b),(c,d) in zip([(-14,120)]+tops,tops+[(572,78)]):
    for k,(da,s) in enumerate(((-9.6,9),(9.6,12))): wire(a+da,b+2.4,c+da,d+2.4,s)
for p_ in PX: pole(*p_)
# ---- 길 위의 것
for x,y,f in((132,210,1),(139,210,-1)): stand(x,y,20,f,'phone')
# ---- 땅 밑 서버실
SEG=[('cu',11340),('st',2360),('ib',1831),('pi',1264),('sub',1462)]; tot=sum(v for _,v in SEG); GAP=5; LL=528-GAP*4; K=LL/tot
R(6,HT,548,HB-HT,'k b'); R(6,HT-2,548,4,'f')
for x,y,h in PX: R(x-6.4,HT-1,4,8,'k'); L(f'M{x-4.4} {HT+7}V{HT+13}','l')
R(12,HT+13,536,4,'k'); [ln(16+i*10,HT+13,16+i*10,HT+17,'t') for i in range(54)]
x=16; RT=HT+33; tl=0
def led(x,y): C(x,y,.7,'t')
for k,v in SEG:
    w=v*K; tl+=w; n=max(1,round(w/21.5)); u=w/n
    for i in range(n):
        a=x+i*u; ln(a+u/2,HT+17,a+u/2,RT,'l'); R(a,RT,u,HB-RT,'k')
        if k=='cu':
            for j in range(10): y=RT+3+j*5.6; R(a+2.4,y,u-4.8,4,'t'); led(a+5,y+2); led(a+7.4,y+2); ln(a+10,y+2,a+u-4.4-(i*j%4),y+2,'t')
        elif k=='st':
            for j in range(3): R(a+2.4,RT+3+j*9,u-4.8,7,'l'); curve(a+4,RT+4+j*9,u-8,5,6,i*3+j)
            for j in range(5): R(a+2.4,RT+31+j*5.6,u-4.8,4,'t'); led(a+5,RT+33+j*5.6)
        elif k=='ib':
            for j in range(4): R(a+2.4,RT+3+j*14,u-4.8,11.6,'l'); R(a+u/2-4,RT+6+j*14,8,3,'t'); ln(a+u/2-2,RT+11+j*14,a+u/2+2,RT+11+j*14)
        elif k=='pi':
            R(a+2.4,RT+3,u-4.8,53,'l'); C(a+u/2,RT+20,4.6,'k'); C(a+u/2,RT+20,1.4,'t'); [ln(a+u/2+4.6*math.cos(t),RT+20+4.6*math.sin(t),a+u/2+2*math.cos(t),RT+20+2*math.sin(t),'t') for t in(0.8,2.4,3.9,5.5)]; ln(a+u/2,RT+30,a+u/2,RT+36); [ln(a+5,RT+42+j*4,a+u-5,RT+42+j*4,'t') for j in range(3)]
        else:
            for j in range(2): R(a+2.4,RT+3+j*28,u-4.8,25,'l'); R(a+4.6,RT+6+j*28,u-9.2,7,'t'); [led(a+6+q*3.4,RT+17+j*28+r_*3.4) for q in range(3) for r_ in(0,1)]
    x+=w+GAP
assert abs(tl-LL)<1e-6
for px,f,m in((104,1,'fwd'),(196,-1,'fwd'),(262,1,'phone')): stand(px,HB,31,f,m)
R(112,HB-19,15,9,'k'); L(f'M119 {HB-10}v10M114 {HB}h10')
ln(0,HB,W,HB,'b'); hatch(0,W,HB)
save('039490',(W,H),'키움증권. 언덕 동네 창문 100개 가운데 25개가 전깃줄로 땅 밑 서버에 이어져요.',
 [(60,[['개인 거래에서 키움의 몫','25.2%',1]]),(128,[['지점','없음',0]]),(290,[['개인 손님','1조 1,340억',0],['운용','2,360억',0],['기업금융','1,831억',0],['투자','1,264억',0],['자회사 등','1,462억',0]])],
 '창문 100개가 개인 투자자의 국내 주식 거래예요. 켜진 파란 창 25개가 2026년 1~9월에 키움을 거친 몫이에요. 땅 밑 서버 줄의 길이는 왼쪽부터 1~9월 부문 영업이익이에요.',
 ['2026년 3분기 분기보고서','https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261113001559'])
