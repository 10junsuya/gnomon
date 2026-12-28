# 현대해상: 바닷가의 아이 있는 집. 집 벽과 부두 창고의 넓이 = 2026년 1~9월 이익, 차가 빠진 도랑 = 자동차보험 손실. 땅 밑은 묶인 준비금.
from parts import *
W,H=560,338; G=232; K=3.4  # 1억 원 = 3.4
V=dict(long=8248,gen=1675,car=-233)
hw=214; hh=V['long']*K/hw; ww=84; wh=V['gen']*K/ww; dw=45; dh=-V['car']*K/dw
assert abs(hw*hh/(ww*wh)-8248/1675)<1e-9 and abs(hw*hh/(dw*dh)-8248/233)<1e-9
# ---- 바다 뒤 하늘
cloud(300,40,.9); cloud(470,30,.7); 
for x,y in((352,62),(366,54),(384,66)): L(f'M{x} {y}q3 -4 6 0q3 -4 6 0','l')
# ---- 집
hx=22; top=G-hh
R(hx+hw-46,top-54,15,40,'k'); R(hx+hw-49,top-57,21,4,'k'); 
P([(hx-12,top),(hx+hw/2,top-60),(hx+hw+12,top)],'k',1); P([(hx+4,top-3.4),(hx+hw/2,top-55),(hx+hw-4,top-3.4)],'l',1); 
for i in range(1,7): f=i/7; y=top-3.4-f*51.6; a=hx+4+f*(hw/2-4); b=hx+hw-4-f*(hw/2-4); ln(a,y,b,y,'t')
C(hx+hw/2,top-22,9,'k'); ln(hx+hw/2-9,top-22,hx+hw/2+9,top-22,'t'); ln(hx+hw/2,top-31,hx+hw/2,top-13,'t')
R(hx,top,hw,hh,'k b')
# 다락 침대층: 팔 다친 아이와 엄마
FM=top+66; R(hx,FM,124,3.4,'f'); ln(hx+124,FM+3.4,hx+124,G,'l'); ln(hx+121,FM+3.4,hx+121,G,'l')
R(hx+10,top+9,30,26,'k'); ln(hx+25,top+9,hx+25,top+35,'t'); ln(hx+10,top+22,hx+40,top+22,'t')
bed(hx+8,FM,50); 
L(f'M{hx+44} {FM-13}l7 -12l4 2l-6 11z','k'); L(f'M{hx+46} {FM-17}l4.4 2.2M{hx+48} {FM-21}l4.4 2.2','t'); L(f'M{hx+53} {FM-24}V{FM-44}h-18V{top}','t'); C(hx+35,top+1.6,1.4,'k')  # 매단 깁스 다리
stand(hx+70,FM,29,-1,'fwd'); 
R(hx+82,FM-13,15,13,'k'); L(f'M{hx+82} {FM-6.5}h15','t'); R(hx+85,FM-19,4,6,'k'); L(f'M{hx+92} {FM-13}v-8','l'); L(f'M{hx+88} {FM-21}l1.6 -7h5l1.6 7z','k')
R(hx+72,top+8,34,18,'t'); L(f'M{hx+78} {top+22}l7 -8l5 5l4 -4l7 7','t')
for i in range(8): 
    if i<8: ln(hx+106+i*2.4,FM,hx+106+i*2.4,FM-9,'t')
ln(hx+105,FM-9,hx+124,FM-9)
# 사다리
L(f'M{hx+129} {FM-10}V{G}M{hx+140} {FM-10}V{G}'); [ln(hx+129,FM-2+i*8.4,hx+140,FM-2+i*8.4) for i in range(8)]
# 아래층: 아기 침대, 블록 쌓는 아이, 아빠
x=hx+10; L(f'M{x} {G}V{G-24}M{x+34} {G}V{G-24}'); R(x,G-21,34,14,'k'); [ln(x+4.2+i*4.2,G-21,x+4.2+i*4.2,G-7,'t') for i in range(7)]; L(f'M{x+17} {FM+3.4}v9M{x+7} {FM+12.4}h20M{x+7} {FM+12.4}v4M{x+17} {FM+12.4}v6M{x+27} {FM+12.4}v4','t'); C(x+7,FM+18.4,2,'k'); C(x+17,FM+20.4,2,'k'); R(x+25,FM+16.4,4,4,'k')
stand(hx+57,G,30,-1,'fwd')
x=hx+72; kid(x+4,G,20,1,'fwd'); R(x+14,G-6,6,6,'k'); R(x+21,G-6,6,6,'k'); R(x+17,G-12,6,6,'k'); L(f'M{x+17} {G-12}l3 -5l3 5z','k')
kid(hx+110,G,22,-1,'up'); 
# 식탁: 보험금 청구서를 쓰는 할머니와 상담 전화
x=hx+150; sit(x,G,30,1); desk(x+10,G,34,13.5); mon(x+27,G-13.5,12,8); P([(x+13,G-13.5),(x+15,G-15.6),(x+25,G-15.6),(x+23,G-13.5)],'k',1); 
L(f'M{x+26} {top}V{top+18}','t'); L(f'M{x+15} {top+27}q1 -9 11 -9q10 0 11 9z','k')
R(x+2,top+42,46,30,'k'); ln(x+25,top+42,x+25,top+72,'t'); ln(x+2,top+56,x+48,top+56,'t'); L(f'M{x-1} {top+72}h52','l')
# ---- 길: 도랑에 빠진 차
dx=266
ln(0,G,dx,G,'b'); L(f'M{dx} {G}v{dh:.1f}h{dw}v{-dh:.1f}','b'); 
o.append(f'<g transform="rotate(9 {dx+22} {G+dh:.1f})">'); car(dx+4,G+dh-1.6,.98,1); gc()
# 운전자와 출동 기사, 견인차
stand(dx-14,G,28,1,'phone')
tx=dx+58; truck(tx,G,.92,1); L(f'M{tx+2} {G-7.8}V{G-20}h10V{G-7.8}M{tx+7} {G-20}L{tx-6} {G-33}L{tx-4} {G-34.6}L{tx+18} {G-7.8}','l'); L(f'M{tx-6} {G-33}V{G-20}','l'); L(f'M{tx-6} {G-20}q-3 1 -1.4 3q2 1 2.6 -1','l'); R(tx+32,G-21.6,6,3.2,'k')
# ---- 부두 창고
wx=372; wt=G-wh; ln(dx+dw,G,466,G,'b')
R(wx,wt,ww,wh,'k b'); P([(wx-4,wt),(wx+ww/2,wt-17),(wx+ww+4,wt)],'k',1); R(wx+ww/2-9,wt-10,18,6,'t')
R(wx+22,G-46,ww-30,46,'l'); [ln(wx+22,G-46+i*3,wx+ww-8,G-46+i*3,'t') for i in range(5)]
R(wx+5,wt+8,11,9,'t'); R(wx+5,wt+24,11,9,'t')
for x,y in((26,0),(42,0),(58,0),(34,13),(50,13)): R(wx+x,G-13-y,15,13,'k'); L(f'M{wx+x} {G-8.6-y}h15M{wx+x} {G-4.4-y}h15','t')
stand(wx+12,G,28,1,'fwd')
# 안벽과 바다
QX=466; SL=G+20; P([(QX,G),(QX,H)],'b'); [ln(QX-10,G+7+i*9,QX,G+7+i*9,'t') for i in range(10)]
R(QX-7,G-5,5,5,'k')
# 등대
lx=542; R(lx-15,SL-10,30,10,'k'); P([(lx-7,SL-10),(lx-4.4,SL-92),(lx+4.4,SL-92),(lx+7,SL-10)],'k',1); L(f'M{lx-6.4} {SL-30}h12.8M{lx-5.7} {SL-51}h11.4M{lx-5} {SL-72}h10','l'); R(lx-7.4,SL-95,14.8,3,'k'); R(lx-4,SL-105,8,10,'k'); L(f'M{lx-6} {SL-105}q6 -8 12 0z','k'); C(lx,SL-100,2,'l'); L(f'M{lx-10} {SL-101}L{lx-34} {SL-108}M{lx-10} {SL-99}L{lx-34} {SL-94}','t')
# 배
L(f'M{QX+4} {SL-14}l5 19h44l8 -23h-8l-3 4z','k'); L(f'M{QX+6} {SL-8}h51','t'); R(QX+9,SL-31,17,17,'k'); [R(QX+11.6+i*5.4,SL-28,3.4,4,'t') for i in(0,1,2)]; R(QX+13,SL-39,6,8,'k'); L(f'M{QX+37} {SL-14}V{SL-46}M{QX+37} {SL-43}L{QX+52} {SL-24}M{QX+52} {SL-24}v5','l'); R(QX+30,SL-21,7,7,'k'); R(QX+38,SL-21,7,7,'k'); L(f'M{QX-4.5} {G-5}Q{QX+2} {SL-8} {QX+6} {SL-12}','t')
L(f'M{QX} {SL}h10M{QX+52} {SL}H{W}','l')
for x,y,w in((474,266,30),(520,272,32),(484,286,44),(530,298,26),(472,306,36),(500,322,48)): wave(x,y,w)
# ---- 땅 밑: 사슬로 묶인 자루 60개
N=round(60120/1000); cols=20; gx,gy=20,262
def sack(x,y): L(f'M{x-3} {y-15}q-7 4 -6.4 11q.6 4 4 4h10.8q3.4 0 4 -4q.6 -7 -6.4 -11z','k'); L(f'M{x-3.4} {y-15}h6.8l1.8 -3.6l-2.4 1l-2.8 -1l-2.8 1l-2.4 -1z','k'); L(f'M{x-2} {y-7}h4','t')
P([(6,G+18),(6,H-6),(452,H-6),(452,G+18)],'b'); L(f'M6 {G+18}H{dx-6}V{G+dh+8}H{dx+dw+6}V{G+18}H452','b')
c=0
for j in range(3):
    for i in range(cols): sack(24+i*21.6,H-8-j*20.4); c+=1
assert c==N==60
def link(x,y,v): R(x-(2 if v else 4),y-(4 if v else 2),4 if v else 8,8 if v else 4,'a',2)
ya,yb=H-58,H-26
for y in(H-49,H-28.6):
    for i in range(57): link(13.6+i*7.66,y,0) if i%2==0 else ln(10.8+i*7.66,y,16.4+i*7.66,y,'a')
px=228; R(px-13,H-48,26,22,'k a',3); L(f'M{px-8} {H-48}v-6q0 -8 8 -8q8 0 8 8v6M{px-4.6} {H-48}v-6q0 -4.6 4.6 -4.6q4.6 0 4.6 4.6v6','a'); C(px,H-39,2.6,'a'); L(f'M{px-1} {H-36.6}l-1.4 6h4.8l-1.4 -6','a')
save('001450',(W,H),'현대해상. 바닷가의 아이 있는 집과 부두 창고, 도랑에 빠진 차가 있고 땅 밑 자루가 사슬에 묶여 있어요.',
 [(96,[['장기보험','8,248억',0]]),(176,[['해상과 기업 보험','1,675억',0]]),(236,[['자동차보험','−233억',0]]),(292,[['배당에 못 쓰는 준비금','6조 120억',1]]),(316,[['자본','5조 9,819억',0]])],
 '집 벽과 부두 창고의 넓이가 2026년 1~9월 이익이고, 차가 빠진 도랑의 넓이는 손실이에요. 땅 밑 자루 하나가 9월 말 준비금 약 1,000억 원이에요. 자본보다 많아서 배당할 몫이 없어요. 모두 현대해상만의 숫자예요.',
 ['2026년 3분기 분기보고서','https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261130001541'])
