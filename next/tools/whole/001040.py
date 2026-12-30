# CJ: 큰 택배 상자를 연 모습. 안의 칸 넓이 = 2026년 1~9월 본사가 받은 배당, 뚜껑의 송장 넓이 = 이름값 (같은 자).
# 배당이 없는 방송과 영화관은 상자 밖. 앞의 작은 상자 하나 = 대한통운이 나른 1억 개
from parts import *
W,H=560,352; IX,IH=25,122; TW=292; V={'oy':661,'cj':302,'fw':28,'fd':18}; S=sum(V.values()); K=TW*IH/S
BY=292; IY=BY-6-IH  # 상자 안 바닥은 BY-6
w1,w2=V['oy']*K/IH,V['cj']*K/IH; w3=TW-w1-w2; h3=V['fw']*K/w3
assert abs(w3*(IH-h3)/K-18)<1e-6 and S==1009
# ---- 뚜껑과 송장
LW=283; LH=954*K/LW; LY=IY-8-LH-4
o.append(f'<path class="k b" d="M{IX-5} {IY-4}L{IX+2} {LY-6:.1f}H{IX+TW-2}L{IX+TW+5} {IY-4}Z"/>')
lx=IX+(TW-LW)/2; R(lx,LY,LW,LH,'k'); assert abs(LW*LH/K-954)<1e-6
def bars(x,y,w,h,c='f'):
    a=x; i=0; pat=[2.2,1,1.4,2.8,1,1.8,1.2,3,1,1.6]
    while a<x+w-3: R(a,y,pat[i%10],h,c); a+=pat[i%10]+[1.6,2.4,1.2,2][i%4]; i+=1
bars(lx+10,LY+9,112,30); [R(lx+10+i*13,LY+42,9,3,'t') for i in range(8)]
ln(lx,LY+52,lx+LW,LY+52); ln(lx+134,LY,lx+134,LY+LH)
# 보내는 곳, 받는 곳: 가게와 집
def shop(x,y): R(x,y-17,26,17,'k'); L(f'M{x-2} {y-17}l3 -7h24l3 7z','k'); [L(f'M{x+4+i*6} {y-24}l-1 7','t') for i in range(4)]; R(x+4,y-12,8,7,'t'); R(x+15,y-12,7,12,'t')
def home(x,y): R(x,y-15,24,15,'k'); L(f'M{x-3} {y-14}l15 -12l15 12','l'); R(x+9,y-10,6,10,'t')
for i,f in enumerate((shop,home)):
    y=LY+52+(LH-52)*(i+.5)/2; f(lx+12,y+11); [ln(lx+50,y-7+j*7,lx+(122,112,88)[j],y-7+j*7,'l' if j==0 else 't') for j in range(3)]
ln(lx,LY+52+(LH-52)/2,lx+134,LY+52+(LH-52)/2,'t')
# 이름표: 오른쪽 큰 칸에 상표 자리 (글자 없이)
nx=lx+146; R(nx,LY+9,LW-158,34,'l',17); C(nx+17,LY+26,8,'l'); C(nx+17,LY+26,3,'l'); [ln(nx+34,LY+20+i*6,nx+(112,96,104)[i],LY+20+i*6,'l' if i==0 else 't') for i in range(3)]
# 네모 무늬 부호
qx,qy=nx+2,LY+60; q=4; import random; r_=random.Random(3)
for j in range(12):
    for i in range(12):
        f=lambda a,b_: (a<4 and b_<4) or (a>7 and b_<4) or (a<4 and b_>7)
        if not f(i,j) and r_.random()<.5: R(qx+i*q,qy+j*q,q,q,'f')
for a,b_ in((0,0),(9,0),(0,9)): R(qx+a*q,qy+b_*q,3*q,3*q,'l'); R(qx+a*q+4,qy+b_*q+4,4,4,'f')
C(nx+92,LY+86,19,'l'); C(nx+92,LY+86,15.6,'t'); truck(nx+77,LY+94,.62); R(nx+78,LY+81,18,8.4,'k')
R(IX+TW/2-9,LY-6.6,18,10,'k') ; ln(IX+TW/2-9,LY-1.6,IX+TW/2+9,LY-1.6,'t')
# ---- 상자: 양옆으로 접힌 날개
for f,x in((-1,IX-5),(1,IX+TW+5)): P([(x,IY-4),(x+15*f,IY+12),(x+15*f,IY+74),(x,IY+62)],'k',1); P([(x+3*f,IY+2),(x+12*f,IY+12),(x+12*f,IY+68),(x+3*f,IY+60)],'t',1)
o.append(f'<path class="k b" d="M{IX-5} {IY-4}V{BY}H{IX+TW+5}V{IY-4}H{IX+TW}V{BY-6}H{IX}V{IY-4}Z"/>')
R(IX,IY,TW,IH,'k')
x1=IX+w1; x2=x1+w2; ln(x1,IY,x1,IY+IH,'b'); ln(x2,IY,x2,IY+IH,'b'); ln(x2,IY+h3,IX+TW,IY+h3,'b')
# 1 올리브영: 화장품 진열대 (파랑)
def bot(x,y,k,h):  # 화장품 모양 여섯
    if k==0: R(x,y-h*.68,6.4,h*.68,'k a',1); R(x+1.8,y-h,2.8,h*.32,'k a')
    elif k==1: R(x,y-h*.5,8,h*.5,'k a',1.4); R(x-.4,y-h*.72,8.8,h*.22,'k a')
    elif k==2: R(x+1,y-h*.55,4.6,h*.55,'k a'); L(f'M{x+1.8:.1f} {y-h*.55:.1f}V{y-h*.86:.1f}l3 -{h*.12:.1f}V{y-h*.55:.1f}','k a')
    elif k==3: C(x+4.4,y-4.6,4.6,'k a'); C(x+4.4,y-4.6,2.8,'t a')
    elif k==4: L(f'M{x:.1f} {y-h*.9:.1f}h6.6l-1 {h*.7:.1f}h-4.6zM{x+1.2:.1f} {y:.1f}v-{h*.2:.1f}h4.2v{h*.2:.1f}','k a')
    else: R(x,y-h*.6,6,h*.6,'k a'); L(f'M{x+3:.1f} {y-h*.6:.1f}v-{h*.24:.1f}M{x:.1f} {y-h*.84:.1f}h5','l a'); ln(x+1.4,y-h*.3,x+4.6,y-h*.3,'t a')
a0=IX+3; a1=x1-3; 
R(a0,IY+4,a1-a0,8,'k a'); [C(a0+8+i*12.4,IY+8,1.6,'t a') for i in range(15)]
sh=[IY+34,IY+58,IY+82]
for j,y in enumerate(sh):
    ln(a0,y,a1,y,'l a'); ln(a0,y+2.6,a1,y+2.6,'t a')
    c3=(a1-a0)/3
    for c in range(3):
        for m in range(6): bot(a0+c*c3+3+m*10,y,(j*2+c*2+m//3)%6,17 if j else 18)
for g in(a0,a0+c3,a0+2*c3,a1): ln(g,IY+12,g,sh[2] if a0<g<a1 else IY+IH,'l a')
fy=IY+IH
# 앞의 손님과 거울, 계산대
for x,f,a in((a0+16,1,'fwd'),(a0+44,1,'down'),(a0+82,-1,'fwd'),(a0+104,1,'phone')): stand(x,fy,29,f,a,1 if a=='down' else 0,'a')
R(a0+56,fy-13,14,13,'k a'); C(a0+63,fy-20,6,'k a'); C(a0+63,fy-20,4,'t a')
R(a0+136,fy-15,42,15,'k a'); R(a0+134,fy-17,46,2.4,'k a'); mon(a0+162,fy-17,9,6,'a'); stand(a0+124,fy,29,1,'fwd',0,'a'); C(a0+152,fy-31,3,'p a'); L(f'M{a0+147} {fy-17}v-7q0 -3.6 5 -3.6q5 0 5 3.6v7','p a')
# 2 제일제당: 즉석밥, 만두 찜통
m0=x1+3; m1=x2-3; mw=m1-m0
for j in range(2):
    y=IY+25+j*17
    for i in range(4):
        x=m0+2+i*(mw-3)/4; b_=(mw-3)/4-3; L(f'M{x:.1f} {y-11}h{b_:.1f}l-2.4 9h-{b_-4.8:.1f}z','k'); R(x-1,y-13,b_+2,2.2,'k'); L(f'M{x+4:.1f} {y-7}q{b_/2-4:.1f} -3 {b_-8:.1f} 0','t')
    ln(m0,y-1.6,m1,y-1.6)
def mandu(x,y): L(f'M{x-6.6:.1f} {y}Q{x-6:.1f} {y-8} {x:.1f} {y-8}Q{x+6:.1f} {y-8} {x+6.6:.1f} {y}Z','k'); L(f'M{x-4.8:.1f} {y-3}Q{x-3.6:.1f} {y-5.6} {x:.1f} {y-5.6}Q{x+3.6:.1f} {y-5.6} {x+4.8:.1f} {y-3}','t'); [ln(x+a,y-8+abs(a)*.4,x+a*.8,y-5.6+abs(a)*.3,'t') for a in(-3,-1,1,3)]
for j in range(2):
    y=IY+68+j*21; [mandu(m0+13+i*13.4,y-7) for i in range(5)]
    R(m0+3,y-7,mw-6,10,'k'); [ln(m0+8+i*6.6,y-7,m0+8+i*6.6,y+3,'t') for i in range(11)]; ln(m0+3,y-2,m1-3,y-2,'t')
L(f'M{m0+24} {IY+51}q-2 -2.4 0 -4.6M{m0+42} {IY+51}q-2 -2.4 0 -4.6M{m0+60} {IY+51}q-2 -2.4 0 -4.6','t')
stand(m0+10,fy,25,1,'fwd'); R(m0+22,fy-15,32,15,'k'); R(m0+20,fy-17,36,2.4,'k'); L(f'M{m0+26} {fy-17}v-6h14v6M{m0+24} {fy-23}h18','k'); stand(m1-14,fy,25,-1,'fwd'); L(f'M{m1-18.4} {fy-23.4}v-4q4.4 -3.6 8.8 0v4','k')
# 3 프레시웨이 국자, 푸드빌 빵
cx=(x2+IX+TW)/2; ln(cx,IY+8,cx,IY+h3-20,'b'); L(f'M{cx} {IY+8}q3 -3 3.4 1','l'); L(f'M{cx-5} {IY+h3-20}h10q0 9 -5 9q-5 0 -5 -9z','k')
bh_=IH-h3-8; R(cx-4.6,IY+h3+4,9.2,bh_,'k',4.6); [L(f'M{cx-2.6:.1f} {IY+h3+13+i*9:.1f}q3.6 -.4 5 -4','l') for i in range(4)]
# ---- 상자 밖: 영화관과 거실
sx=346; R(sx,30,212,104,'k b'); R(sx+5,35,202,94,'t'); 
# 화면 속: 우산 든 두 사람, 밤거리
R(sx+20,62,30,62,'t'); [R(sx+24+i*8,68+j*10,5,5,'t') for i in range(3) for j in range(5)]; R(sx+56,78,26,46,'t'); [ln(sx+59,84+j*7,sx+79,84+j*7,'t') for j in range(5)]; R(sx+160,56,32,68,'t'); [R(sx+164+i*9,62+j*10,6,5,'t') for i in range(3) for j in range(5)]
ln(sx+5,124,sx+207,124); C(sx+134,52,8,'t'); stand(sx+101,124,38,1); stand(sx+117,124,36,-1); L(f'M{sx+109} 104V78M{sx+86} 88Q{sx+88} 70 {sx+109} 69Q{sx+130} 70 {sx+132} 88q-6 -4 -11.5 0q-5.5 -4 -11.5 0q-6 -4 -11.5 0q-5.5 -4 -11.5 0z','k')
[ln(sx+62+i*16,40+(i*13)%22,sx+59+i*16,46+(i*13)%22,'t') for i in range(8) if i not in(4,5)]
for x in(sx+14,sx+198): L(f'M{x-2} 134V{BY}M{x+2} 134V{BY}','l')
# 뒤에서 본 객석 두 줄
def seat(x,y,h=1):
    if h: C(x,y-26,3.6,'p'); L(f'M{x-6} {y-18}q0 -4 6 -4q6 0 6 4','p')
    R(x-8,y-19,16,15,'k',3); L(f'M{x-10} {y-9}v9M{x+10} {y-9}v9','l'); ln(x-5,y-4,x-5,y,'t'); ln(x+5,y-4,x+5,y,'t')
L(f'M{sx+34} 181V221M{sx+178} 181V221M{sx+34} 226V{BY}M{sx+178} 226V{BY}','l'); L(f'M{sx+34} 236L{sx+44} 226M{sx+178} 236L{sx+168} 226','t')
for y,hs in((176,(0,1,3,4,6)),(221,(0,2,3,5))):
    R(sx+24,y,164,5,'k'); [seat(sx+38+i*22.6,y,i in hs) for i in range(7)]
# 거실: 소파와 텔레비전
R(sx+128,BY-15,44,15,'k'); ln(sx+128,BY-8,sx+172,BY-8,'t'); C(sx+150,BY-4,.8,'t'); R(sx+126,BY-51,48,32,'k'); R(sx+129,BY-48,42,26,'l'); L(f'M{sx+143} {BY-19}l-2 4h18l-2 -4','l')
C(sx+142,BY-38,3.2,'t'); L(f'M{sx+137} {BY-22}v-7q0 -4 5 -4q5 0 5 4v7M{sx+153} {BY-22}v-8q0 -4 5 -4q5 0 5 4v8','t'); C(sx+158,BY-39,3.2,'t')
fx=sx+38; L(f'M{fx} {BY}v-22q0 -5 5 -5h2q5 0 5 5v10h34v-6q0 -3 4 -3q4 0 4 3v18z','k'); ln(fx+12,BY-8,fx+46,BY-8,'t'); sit(fx+20,BY-1,27,1,0,1); sit(fx+34,BY-1,27,1,0,0,1)
R(sx+98,BY-9,18,2,'k'); L(f'M{sx+101} {BY-7}v7M{sx+113} {BY-7}v7','l'); L(f'M{sx+104} {BY-9}l-1 -7h7l-1 7z','k'); L(f'M{sx+103} {BY-16}q0 -3 2.4 -2.6q1 -2.4 2.8 0q2.6 -.4 1.8 2.6','k')
# ---- 바닥과 앞의 분류 벨트
ln(0,BY,W,BY,'b')
by=H-20; R(-2,by,564,5,'k'); [C(10+i*18,by+9,3,'k') for i in range(31)]; ln(0,by+14,W,by+14)
n=0
for i in range(13):
    x=10+i*42.4; bw=[24,18,28,20][i%4]; bh=[17,21,14,19][(i*3)%4]; n+=1
    if i==5: continue
    R(x,by-bh,bw,bh,'k'); R(x+bw/2-2,by-bh,4,bh*.5,'t'); R(x+3,by-6.4,6,3.6,'t')
x=10+5*42.4; R(x-9,by-33,42,33,'l'); R(x-13,by-36,50,6,'k'); [ln(x+5+i*7,by-30,x+3+i*9,by-20,'t') for i in range(3)]; R(x+2,by-17,22,17,'k'); R(x+11,by-17,4,8,'t')
assert n==13==round(12.97)
save('001040',(W,H),'CJ. 큰 택배 상자 안에 화장품 진열대와 즉석밥, 만두가 있고 밖에 영화관과 텔레비전이 있어요.',
 [(60,[["'CJ' 이름값",'954억',0]]),(204,[['올리브영 배당','661억',1]]),(231,[['제일제당 배당','302억',0]]),(258,[['프레시웨이와 푸드빌','46억',0]]),(100,[['방송과 영화관 배당','0원',0]]),(330,[['대한통운이 나른 상자','12억 9,700만',0]])],
 '상자 안 칸의 넓이가 2026년 1~9월 본사가 받은 배당이고, 뚜껑에 붙은 송장의 넓이가 이름값이에요. 앞의 작은 상자 하나는 대한통운이 아홉 달 동안 나른 1억 개예요. 대한통운은 제일제당의 자회사예요. 묶은 값은 노몬이 더한 거예요.',
 ['2026년 3분기 분기보고서','https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261116001265'])
