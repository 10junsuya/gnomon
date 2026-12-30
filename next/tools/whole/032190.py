# 다우데이타: 커다란 카드 단말기에서 나온 영수증 한 장. 칸의 높이 = 2026년 1~9월 본사에 들어온 돈,
# 오른쪽에 잘라 낸 종이의 높이 = 나간 돈. 모두 같은 자
from parts import *
W,H=560,392; G=H-14
IN=[('장사',94),('배당',365),('금융',68)]; OUT=[('이자',110),('세금',26)]
assert sum(v for _,v in IN)-sum(v for _,v in OUT)==391
Y0=62; K=.57; RX,RW=146,268
y=[Y0]
for _,v in IN: y.append(y[-1]+v*K)
# ---- 단말기
R(120,6,320,50,'k b',9); R(136,13,96,30,'k',3); curve(142,16,50,22,9,5,'l'); L('M200 20h24M200 26h24M200 32h14','t')
for j in range(3):
    for i in range(6): R(252+i*17,13+j*10.4,13,7.4,'k',1.5)
R(364,13,60,30,'k',3); L('M372 21h44M372 28h30M372 35h20','t'); R(RX-6,48,RW+12,8,'f',3)
# ---- 영수증
L(f'M{RX} 56V{y[-1]+6:.1f}'+''.join(f'l{RW/36:.2f} {-6 if i%2==0 else 6}' for i in range(36))+f'V56','k b')
for v in y[1:-1]: L(f'M{RX} {v:.1f}H{RX+RW}','l')
R(RX+3,y[1]+2.6,RW-6,y[2]-y[1]-5.2,'k a')
def amount(x,y_,n,c=''): [ln(x,y_+i*5,x+(22 if i%2 else 30),y_+i*5,'t'+c) for i in range(n)]
# 첫 칸: 직접 파는 것. 프로그램 상자, 노트북과 태블릿, 카드 단말기
f=y[1]
amount(RX+8,Y0+9,6)
def soft(x,b,k=1): P([(x,b),(x,b-25*k),(x+18*k,b-25*k),(x+18*k,b)],'k',1); P([(x+18*k,b),(x+23*k,b-3*k),(x+23*k,b-28*k),(x+18*k,b-25*k)],'k',1); P([(x,b-25*k),(x+5*k,b-28*k),(x+23*k,b-28*k)]); C(x+9*k,b-14*k,5*k,'l'); C(x+9*k,b-14*k,1.4*k,'t'); L(f'M{x+3*k:.1f} {b-4*k:.1f}h{12*k:.1f}','t')
def lap(x,b,k=1): R(x+2*k,b-17*k,24*k,15*k,'k',1); R(x+4*k,b-15*k,20*k,11*k,'t'); L(f'M{x-1*k:.1f} {b-2*k:.1f}h{30*k:.1f}l{-1.6*k:.1f} {2*k:.1f}h{-26.8*k:.1f}z','k')
def tab(x,b,k=1): R(x,b-22*k,16*k,22*k,'k',2); R(x+2*k,b-19.6*k,12*k,16.6*k,'t')
def pos(x,b,k=1): P([(x,b),(x+2*k,b-20*k),(x+15*k,b-20*k),(x+17*k,b)],'k',1); R(x+4*k,b-17.6*k,9*k,6*k,'l'); [R(x+(3.6+i*3.6)*k,b-(9.4-j*3.4)*k,2.4*k,2*k,'t') for i in range(3) for j in range(2)]; L(f'M{x+5*k:.1f} {b-20*k:.1f}v{-5*k:.1f}l{1.8*k:.1f} {1.4*k:.1f}l{1.8*k:.1f} {-1.4*k:.1f}l{1.8*k:.1f} {1.4*k:.1f}l{1.8*k:.1f} {-1.4*k:.1f}v{5*k:.1f}','k')
soft(190,f); soft(218,f); soft(246,f); lap(280,f); tab(316,f); lap(340,f); pos(378,f); 
# 가운데 칸: 다우기술에서 온 배당. 위는 증권사 자리, 그 아래 다우기술, 맨 아래 받은 사람
a=' a'; ya=y[1]+66; yb=y[1]+136; yc=y[2]-3
amount(RX+8,y[1]+12,9,a); amount(RX+8,ya+12,9,a); amount(RX+8,yb+12,9,a)
def sitA(x,b):  # 화면을 보는 사람 (파랑)
    n=len(o); sit(x,b,25,1); desk(x+7,b,24,11.5); mon(x+9,b-11.5,9,7,'l',1); mon(x+20,b-11.5,9,7,'l',1); blue(n)
def blue(n):
    for i in range(n,len(o)): o[i]=re.sub(r'class="([^"]*)"',lambda m:f'class="{m[1]} a"' if ' a' not in m[1] else m[0],o[i])
import re
ln(RX+40,ya,RX+RW-10,ya,'b a'); ln(RX+40,yb,RX+RW-10,yb,'b a')
n=len(o); R(RX+48,y[1]+9,206,18,'k'); curve(RX+52,y[1]+11,120,13,24,8,'l'); [R(RX+180+i*8,y[1]+22-h,5,h,'t') for i,h in enumerate((5,8,6,10,7,11,9,12))]; blue(n)
for i in range(5): sitA(RX+54+i*41,ya)
# 다우기술: 책상과 서버, 아래로 내려 주는 구멍
n=len(o)
for i in range(3): R(RX+50+i*19,yb-46,16,46,'k'); [(ln(RX+50+i*19,yb-46+q*7.6,RX+66+i*19,yb-46+q*7.6,'t'),C(RX+54+i*19,yb-42+q*7.6,.9,'t')) for q in range(1,6)]; 
stand(RX+118,yb,25,-1,'fwd'); sit(RX+146,yb,25,1); desk(RX+153,yb,24,11.5); mon(RX+158,yb-11.5,11,8)
def purse(x,b,k=1): L(f'M{x-3*k:.1f} {b-12*k:.1f}q{-7*k:.1f} {4*k:.1f} {-6*k:.1f} {9*k:.1f}q0 {3*k:.1f} {4*k:.1f} {3*k:.1f}h{10*k:.1f}q{4*k:.1f} 0 {4*k:.1f} {-3*k:.1f}q{1*k:.1f} {-5*k:.1f} {-6*k:.1f} {-9*k:.1f}l{2*k:.1f} {-3*k:.1f}h{-10*k:.1f}z','k'); C(x,b-5*k,2.4*k,'l')
def drop(x,y0,y1):  # 도르래로 내려오는 돈주머니
    R(x-13,y0-1.4,26,2.8,'k'); L(f'M{x} {y0}V{y1-22}M{x-10} {y1}h20M{x-10} {y1}L{x} {y1-22}L{x+10} {y1}','l'); purse(x,y1,.9)
stand(RX+232,yb,25,-1,'fwd'); drop(RX+208,ya,yb-18); drop(RX+208,yb,yc-20); 
stand(RX+232,yc,25,-1,'up'); stand(RX+184,yc,25,1,'up')
for i,m in enumerate((4,3,2,1)): [purse(RX+58+i*8+j*17,yc-i*11,.86) for j in range(m)]
stand(RX+140,yc,25,-1,'fwd'); blue(n)
# 끝 칸: 이자와 투자에서 온 돈
f=y[3]-1; amount(RX+8,y[2]+8,5)
for i,h in enumerate((3,5,4,6,5,7)): [o.append(f'<ellipse class="k" cx="{RX+62+i*18}" cy="{f-3-q*3.4:.1f}" rx="7.6" ry="2.4"/>') for q in range(h)]
R(RX+182,f-29,40,24,'k',1); L(f'M{RX+188} {f-23}h28M{RX+188} {f-19}h20','t'); C(RX+212,f-12,4,'l'); R(RX+226,f-24,26,17,'k'); C(RX+239,f-15.5,4,'l')
# ---- 왼쪽: 들여온 물건을 쌓은 창고
sx,sw=6,112; lv=(G,G-64,G-126,G-188,G-244)
for x in(sx,sx+sw-3): R(x,lv[4]-32,3,G-lv[4]+32,'k')
for v in lv[1:]: R(sx,v,sw,3.4,'k')
for i in range(4): soft(sx+7+i*25.4,lv[4]) 
for i in range(3): soft(sx+8+i*33,lv[3],1.25)
for i in range(3): lap(sx+8+i*34,lv[2],1); lap(sx+8+i*34,lv[2]-20,1) if i<2 else tab(sx+82,lv[2]-20,.9)
for i in range(4): pos(sx+8+i*25,lv[1],1.2)
stand(sx+92,G,27,-1,'fwd'); 
for i in range(2):
    for j in range(2-(i==1)): R(sx+10+i*28,G-22-j*22,26,20,'k'); L(f'M{sx+20+i*28} {G-22-j*22}v7h6v-7M{sx+14+i*28} {G-7-j*22}h8','t')
# ---- 오른쪽 위: 카드를 받는 가게
S=150; x0=432
R(x0,S,122,3.4,'k'); L(f'M{x0+110} {S+3.4}v12l-14 -12','l'); L(f'M{x0+12} {S+3.4}v12l14 -12','l')
R(x0+2,S-78,118,9,'f'); [L(f'M{x0+2+i*14.75:.1f} {S-69}v6q7.4 6 14.75 0v-6','k') for i in range(8)]; ln(x0+4,S-62,x0+4,S); ln(x0+118,S-62,x0+118,S)
R(x0+64,S-16,50,16,'k'); R(x0+62,S-18,54,2.6,'k'); pos(x0+68,S-18,.6);
C(x0+98,S-32,3.2,'p'); L(f'M{x0+92.6} {S-18}v-6.4q0 -4 5.4 -4q5.4 0 5.4 4v6.4','p')
L(f'M{x0+72} {S-50}h38','l'); [L(f'M{x0+76+i*10} {S-50}v-5q0 -2 2 -2h2q2 0 2 2v5','k') for i in range(4)]
stand(x0+50,S,26,1,'fwd'); R(x0+58,S-17.6,6,3.8,'k'); stand(x0+32,S,26,1,'phone'); kid(x0+18,S,17)
# ---- 오른쪽 아래: 잘라 낸 종이와 은행
hx,hw=452,40; hy=G-52-sum(v for _,v in OUT)*K; ln(hx-8,hy,hx+hw+8,hy,'b'); L(f'M{hx+4} {hy}V{S+4}M{hx+hw-4} {hy}V{S+4}','t')
b1=hy+110*K; b2=b1+26*K
L(f'M{hx} {hy}V{b2:.1f}'+''.join(f'l5 {-3 if i%2==0 else 3}' for i in range(8))+f'V{hy}Z','k'); ln(hx,b1,hx+hw,b1); [ln(hx+6,hy+8+i*6,hx+(20 if i%3 else 32),hy+8+i*6,'t') for i in range(9)]; ln(hx+6,b1+6,hx+26,b1+6,'t')
assert abs((b2-hy)/(y[-1]-Y0)-136/527)<1e-9
# 가위를 든 사람과 은행
stand(440,G,27,1,'up'); 
L(f'M449 {G-28}L464 {G-47}M455 {G-28}L452 {G-50}','b'); C(447.4,G-25.6,3,'k'); C(456,G-25,3,'k')
bx=498; P([(bx-3,G-40),(bx+27,G-56),(bx+57,G-40)],'k',1); [R(bx+2+i*15,G-36,6,32,'k') for i in range(4)]; R(bx-1,G-40,56,4,'k'); R(bx-3,G-4,60,4,'k'); C(bx+27,G-46,3,'l')
stand(484,G,27,1,'fwd'); R(492.6,G-22,8,9,'k') 
ln(0,G,W,G,'b'); hatch(0,W,G)
print([round(v) for v in y],G)
save('032190',(W,H),'다우데이타. 커다란 카드 단말기에서 나온 영수증에 프로그램 상자와 노트북, 다우기술에서 내려온 돈주머니, 동전이 칸칸이 그려져 있고, 옆에서 사람이 종이를 잘라 은행에 내요.',
 [(84,[['본사가 장사해 남긴 돈','94억',0]]),(140,[['카드 결제 매출','692억',0]]),(166,[['소프트웨어와 기기 매출','1,970억',0]]),(222,[['다우기술 배당','365억',1]]),(318,[['이자와 세금 등','−136억',0]]),(344,[['그 밖의 금융수익','68억',0]]),(370,[['남은 순이익','391억',0]])],
 '영수증 칸의 높이가 2026년 1~9월 다우데이타 본사만의 돈이고, 자회사 이익은 더하지 않았어요. 오른쪽에 잘라 낸 종이가 같은 자로 잰 나간 돈이고, 이자 등 110억과 그 밖과 세금 26억 원을 노몬이 더했어요. 물건 수는 값과 상관없어요.',
 ['2026년 3분기 분기보고서','https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261116001883'])
