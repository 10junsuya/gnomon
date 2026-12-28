# 키움증권: 지점 없는 회사. 언덕 동네 창문 100개 = 개인 투자자 거래 100, 파란 25개가 키움. 전깃줄이 땅 밑 서버로. 서버 줄의 길이 = 1~9월 부문 영업이익.
import random
from parts import *
random.seed(3)
W,H=560,344; HT,HB=236,328  # 서버실 천장, 바닥
STEP=[(0,146,210),(146,300,196),(300,428,182),(428,560,168)]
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
L('M0 116q30 -34 62 -24q34 -44 84 -34q22 -22 58 -16','t'); cloud(28,44,.8); cloud(196,26,.6); cloud(500,34,.7)
# ---- 언덕
pts=[(0,210)]
for a,b,y in STEP: pts+=[(a,y),(b,y)]
P(pts+[(560,HT),(0,HT)],'k',1); P(pts,'b')
for a,b,y in STEP[1:]:  # 축대
    P([(a,y),(a,y+14)],'b')
    for i in range(4): R(a-20+i*5,y+14-3.5*(i+1),20-i*5,3.5,'k')  # 계단
for y in range(214,234,6):
    for x in range(6+(y//6%2)*9,556,18):
        if base(x)<y-4 and random.random()<.5: L(f'M{x} {y}h9v4','t')
# ---- 집들
y=210; w,h=flat(6,y,4,3,4); door(62,y,0.01,.01) if 0 else None; tank(14,y-h-2.6); aerial(52,y-h-2.6)
# 맞배집: 창 2
x=84; R(x,y-27,38,27,'k'); P([(x-4,y-27),(x+19,y-43),(x+42,y-27)],'k',1); L(f'M{x+3} {y-32}h32M{x+9} {y-36.4}h20','t'); wins+=[(x+4,y-21),(x+21.6,y-21)]; 
# 아파트 5칸 6층
y=196; w,h=flat(154,y,5,6,11); R(186,y-10,16,10,'k'); ln(194,y-10,194,y); L(f'M160 {y-7}h18M210 {y-7}h18M160 {y-3}h18M210 {y-3}h18','t'); R(170,y-h-11,20,8.4,'k'); aerial(222,y-h-2.6)
# 가게 딸린 집: 3칸 2층
w,h=flat(246,y,3,2,17); R(249,y-15,46,15,'t'); L(f'M245 {y-17}h54l-2 6h-50z','k'); [ln(251+i*6,y-17,251.6+i*5.8,y-11,'t') for i in range(8)]; door(280,y,9,10); R(253,y-9,20,7,'t'); 
# 오피스텔 3칸 7층
y=182; w,h=flat(310,y,3,7,8); door(330,y,11,7); R(318,y-h-10,14,7.4,'k'); C(325,y-h-6.3,2.4,'t'); aerial(350,y-h-2.6)
# 옥탑방: 3
x=374; R(x,y-22,44,22,'k'); R(x-1.6,y-24.6,47.2,2.6,'k'); wins+=[(x+4,y-17),(x+28,y-17)]; door(x+18,y,7.6,13); R(x+4,y-44.6,22,20,'k'); R(x+2.4,y-47,25.2,2.6,'k'); wins.append((x+9,y-40)); L(f'M{x+29} {y-24.6}v-9h14v9M{x+33} {y-33.6}v9M{x+38} {y-33.6}v9','t')
# 빌라 4칸 4층
y=168; w,h=flat(432,y,3,4,4) if 0 else (0,0)
w,h=flat(434,y,4,4,3); tank(478,y-h-2.6); tank(464,y-h-2.6)
# 낮은 집 3칸 + 2
w,h=flat(508,y,2,5,3) if 0 else (0,0)
x=508; R(x,y-39,50,39,'k'); P([(x-3,y-39),(x+8,y-52),(x+42,y-52),(x+53,y-39)],'k',1); [ln(x+6+i*7,y-40.4,x+11+i*5.6,y-50.6,'t') for i in range(6)]; wins+=[(x+3+i*15.6,y-33) for i in range(3)]+[(x+3,y-17)]; door(x+20,y,9,15); 
n0=len(wins)
