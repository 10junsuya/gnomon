# 비자: 물건을 실은 차가 지나갈 때마다 통행료를 받는 요금소. 차도 짐도 비자 것이 아님.
# 찻길의 폭 = 2026 회계연도 매출 (아래 길은 돌려준 돈). 둘째 길의 작은 차 하나 = 100억 건
from parts import *
W,H=560,372
V=[('sv',199.2),('dp',233.7),('ib',152.5),('ot',56.8),('back',183.2)]; NET=459; assert abs(sum(v for _,v in V[:4])-V[4][1]-NET)<1
Y0,G1=22,9; K=(H-14-Y0-G1)/sum(v for _,v in V); y=Y0; Yt={}
for n,v in V:
    if n=='back': y+=G1
    Yt[n]=(y,y+v*K); y+=v*K
assert abs(y-(H-14))<1e-6 and abs((Yt['dp'][1]-Yt['dp'][0])/(Yt['back'][1]-Yt['back'][0])-233.7/183.2)<1e-9
BX=262; BW=30  # 요금소 자리
# ---- 길
for n in('sv','ib','ot','back','dp'): a,b=Yt[n]; R(0,a,W,b-a,'k'+(' a' if n=='dp' else ''))
a,b=Yt['ot']; R(0,b,W,G1,'k'); [R(4+i*28,b+3,16,3,'t') for i in range(20)]
ln(0,Y0,W,Y0,'b'); ln(0,H-14,W,H-14,'b'); hatch(0,W,H-14)
# ---- 짐차. f=1 오른쪽
def flat(x,y,f=1,k=1,w=46): truck(x,y,k,f); return (x if f>0 else x+13*k),y-8.4*k
def bag(x,y,w=13,h=15): P([(x,y),(x+1,y-h),(x+w-1,y-h),(x+w,y)],'k',1); L(f'M{x+w*.3:.1f} {y-h}q0 -5.4 {w*.2:.1f} -5.4q{w*.2:.1f} 0 {w*.2:.1f} 5.4','l'); ln(x+3,y-h+5,x+w-3,y-h+5,'t')
def cup(x,y): P([(x+1.6,y),(x,y-14),(x+12,y-14),(x+10.4,y)],'k',1); R(x-1,y-17,14,3,'k'); P([(x+.8,y-10),(x+11.4,y-10),(x+10.9,y-4.4),(x+1.2,y-4.4)],'t',1); L(f'M{x+4} {y-19}q-2 -2.4 0 -4.6M{x+8} {y-19}q-2 -2.4 0 -4.6','t')
def tv(x,y): R(x,y-17,25,15,'k'); L(f'M{x+7} {y}h11M{x+12.5} {y-2}v2M{x+3} {y-6}l5 -5l4 4l4 -6l6 7','l')
def sofa(x,y): L(f'M{x+3} {y-7}v-7q0 -3 3 -3h17q3 0 3 3v7','k'); L(f'M{x} {y}v-8q0 -2.6 2.6 -2.6q2.6 0 2.6 2.6v3h19v-3q0 -2.6 2.6 -2.6q2.6 0 2.6 2.6v8z','k'); ln(x+14.5,y-17,x+14.5,y-5,'t')
def shoe(x,y): L(f'M{x} {y}v-9q3 1.6 6 -1.4l6 5.4q7 .6 7 5z','k'); ln(x,y-2,x+19,y-2,'t'); L(f'M{x+7} {y-8}l-2 2M{x+9.4} {y-6}l-2 2','t')
def case(x,y,h=17): R(x,y-h,13,h,'k',1.6); L(f'M{x+3.6} {y-h}v-4.4h5.8v4.4M{x+3.4} {y-h+4}v{h-7}M{x+6.5} {y-h+4}v{h-7}M{x+9.6} {y-h+4}v{h-7}','t')
def pot(x,y): plant(x+5,y,1.05)
def ring(x,y): R(x,y-9,14,9,'k',1); C(x+7,y-14,4.6,'l'); P([(x+4.4,y-18),(x+7,y-21.6),(x+9.6,y-18)],'k',1)
def bike(x,y): C(x+5,y-5,5,'k'); C(x+22,y-5,5,'k'); L(f'M{x+5} {y-5}l5 -9h9l3 9M{x+10} {y-14}l4 9l5 -9M{x+5} {y-5}h9M{x+10} {y-14}v-2.4h-3M{x+19} {y-14}l-1 -4h4','l')
# 1 결제 금액대로: 큰 짐
a,b=Yt['sv']; yb=b-5; m1=(b-a)/2
for r,row in enumerate((((8,sofa,3),(72,ring,10),(134,tv,4),(196,bike,3),(314,shoe,7),(374,pot,14),(434,sofa,3),(496,tv,4)),((22,shoe,7),(84,bike,3),(146,pot,14),(204,ring,10),(322,tv,4),(382,sofa,3),(442,bike,3),(502,shoe,7)))):
    for x,f_,d in row: u,v=flat(x,a+m1*(r+1)-4,1,1.05); f_(x+d,v)
# 2 건수대로: 작은 차 28대 (281.3 = 100억 건 단위)
a,b=Yt['dp']; NC=round(2813/100); assert NC==28
def van(x,y,i):  # 배달 오토바이와 작은 차
    k=.92
    if i%3==1:
        C(x+4,y-3.4,3.2,'k a'); C(x+21,y-3.4,3.2,'k a'); L(f'M{x+4} {y-3.4}l4 -4.4h7l3 4.4M{x+21} {y-3.4}l-3.4 -11.4h-2.6','a'); R(x-1,y-16.4,9.6,8.4,'k a'); C(x+12,y-19,2.5,'k a'); L(f'M{x+9} {y-8}v-5q0 -3 3 -3q2.4 0 2.6 2.4l.4 1.8l2.6 -1M{x+9} {y-8}h4.6l1 4.6','a')
    else:
        L(f'M{x} {y-3}v-11.6q0 -1.4 1.4 -1.4h13.6q1.2 0 2 1.2l3.4 5q4.6 .4 4.6 3.4v3.4z','k a'); L(f'M{x+14} {y-9.8}v-4.2h1.6l3 4.2zM{x+11.6} {y-16}v13','a'); C(x+5.4,y-3,2.8,'k a'); C(x+19.4,y-3,2.8,'k a')
        if i%3==2: L(f'M{x+3} {y-11}h5v4.4h-5z','a')
        else: L(f'M{x+3} {y-10}h6M{x+3} {y-7.4}h4','a')
rh=(b-a)/3; m=0
for r,(l,q) in enumerate(((5,5),(5,4),(4,5))):
    for i in range(l): van(6+r%2*14+i*(48 if l==5 else 58),a+(r+1)*rh-4,m); m+=1
    for i in range(q): van(312+r%2*14+i*(50 if q==5 else 60),a+(r+1)*rh-4,m); m+=1
assert m==NC
# 3 나라를 넘는 결제: 관광버스와 비행기 짐
a,b=Yt['ib']; yb=b-5
def bus(x,y):
    R(x,y-37,92,33,'k',4); ln(x,y-13,x+92,y-13,'t'); R(x+80,y-33,12,18,'k',2)
    for i in range(6): R(x+4+i*12.4,y-33,10.4,13,'k',1.4); C(x+9+i*12.4,y-24.4,2.5,'p'); L(f'M{x+5} {y-20}'.replace(str(x+5),f'{x+5.2+i*12.4:.1f}')+'q.4 -2.4 3.8 -2.4q3.4 0 3.8 2.4','l')
    for i in(16,72): C(x+i,y-4,4.6,'k'); C(x+i,y-4,1.8,'t')
    R(x+8,y-45,15,8,'k',1); R(x+25,y-42.6,18,5.6,'k',1); R(x+45,y-46,12,9,'k',1); ln(x+13,y-45,x+13,y-37,'t'); ln(x+51,y-46,x+51,y-37,'t'); ln(x+5,y-37,x+62,y-37)
bus(8,yb); bus(420,yb)
def pas(x,f=1): stand(x,yb,30,f); case(x+(7 if f>0 else -20),yb,17)
for x in(118,148,178,208): pas(x)
for x in(326,356,386,530): pas(x)
# 4 자문 같은 기타 (자료 그림과 돋보기를 단 작은 차)
a,b=Yt['ot']; yb=b-2.6
for i,x in enumerate((10,62,114,166,214,310,362,414,466,516)):
    L(f'M{x} {yb-2}v-15h24l7 7v8z','k'); L(f'M{x+22} {yb-9}v-5h2.4l4.6 5z','t'); [(C(x+c,yb-2.4,2.4,'k')) for c in(6,24)]
    if i%2: L(f'M{x+6} {yb-6}v-4M{x+9.4} {yb-6}v-6.4M{x+12.8} {yb-6}v-9M{x+4.6} {yb-6}h10','l')
    else: C(x+9.4,yb-11,3.2,'l'); ln(x+11.8,yb-8.6,x+14.6,yb-6)
# 5 돌려주는 길: 자루를 싣고 은행으로 돌아가는 차
a,b=Yt['back']; yb=b-5
def sack(x,y,k=1): L(f'M{x+4*k:.1f} {y-11*k:.1f}q-6 4 -5 {8*k:.1f}q.6 {3*k:.1f} {4*k:.1f} {3*k:.1f}h{6*k:.1f}q{3.6*k:.1f} 0 {4*k:.1f} {-3*k:.1f}q1 -4 {-5*k:.1f} {-8*k:.1f}zM{x+3*k:.1f} {y-14*k:.1f}l{1.4*k:.1f} {3*k:.1f}h{4*k:.1f}l{1.4*k:.1f} {-3*k:.1f}q{-3.4*k:.1f} 1.4 {-6.8*k:.1f} 0z','k')
def back(x,y):
    u,v=flat(x,y,-1,1.05); [sack(x+14+i*11,v,.86) for i in range(3)]; [sack(x+19.5+i*11,v-9,.86) for i in range(2)]
m5=(b-a)/2
P([(8,yb-46),(47,yb-61),(86,yb-46)],'k',1); C(47,yb-51.4,3,'l'); R(8,yb-46,78,4,'k'); [R(13+i*15.4,yb-42,6.4,35,'k') for i in range(5)]; R(36,yb-30,22,23,'t') if 0 else None; R(6,yb-7,82,4,'k'); R(2,yb-3,90,4,'k')
stand(103,yb,28,-1,'fwd')
for x in(200,): back(x,a+m5-3)
for x in(128,190): back(x,a+m5*2-5)
for x in(330,404,478): back(x,a+m5-3)
for x in(308,382,456): back(x+22,a+m5*2-5)
back(134,a+m5-3)
# ---- 요금소: 길마다 하나. 안에서 세고 기록함
def booth(yb,h,hot='',sign=0):
    x=BX; R(x,yb-h,BW,h,'k'+hot); R(x+4,yb-h+4,BW-8,h*.42,'k'+hot); cy=yb-h+4+h*.42
    C(x+BW/2,cy-9.5*h/40,2.9*h/40,'p'+hot); L(f'M{x+BW/2-5*h/40:.1f} {cy:.1f}v{-3*h/40:.1f}q0 {-3*h/40:.1f} {5*h/40:.1f} {-3*h/40:.1f}q{5*h/40:.1f} 0 {5*h/40:.1f} {3*h/40:.1f}v{3*h/40:.1f}','p'+hot)
    ln(x,cy+4,x+BW,cy+4,'l'+hot); R(x-5,yb-h-3,BW+10,3.4,'f' if not hot else 'k a')
    X=x+BW+3; R(X,yb-15,5,15,'k'+hot); go(X+2.5,yb-13,-62); R(0,-1.4,h*.62,2.8,'k'+hot); [ln(h*.62*j/5,-1.4,h*.62*j/5,1.4,'l'+hot) for j in range(1,5)]; gc()
a,b=Yt['sv']; booth(b-3,46); C(BX+15,a+12,9,'k'); [ln(BX+15+7*math.sin(q),a+12-7*math.cos(q),BX+15+8.6*math.sin(q),a+12-8.6*math.cos(q),'t') for q in(-2,-1.3,-.65,0,.65,1.3,2)]; ln(BX+15,a+12,BX+19,a+6); ln(BX+15,a+21,BX+15,b-52)
a,b=Yt['dp']; booth(b-3,44,' a'); ln(BX+15,a+22,BX+15,b-50,'a'); R(BX-7,a+5,44,17,'k a',1.6); [(R(BX-4+j*9.8,a+8,8.4,11,'k a'),) for j in range(4)]; [L(d.format(*((BX-4+j*9.8+4.2),a+9.6)),'a') for j,d in enumerate(('M{0:.1f} {1:.1f}m-2 0h4v4h-4v4h4','M{0:.1f} {1:.1f}m-2 0h4v8h-4v-8m0 4h4','M{0:.1f} {1:.1f}v8','M{0:.1f} {1:.1f}m-2 0h4v8h-4M{0:.1f} {1:.1f}m-2 4h4'))]
a,b=Yt['ib']; booth(b-3,42); L(f'M{BX+15} {b-48}v-11','l'); L(f'M{BX+15} {b-59}h15l-3 3.6l3 3.6h-15z','k')
a,b=Yt['ot']; R(BX-8,a+1.6,BW+18,b-a-3.2,'k'); sit(BX,b-2,17,1); desk(BX+6,b-2,20,7.6); mon(BX+10,b-9.6,9,5.6)
a,b=Yt['back']; booth(b-3,44)
save('V',(W,H),'비자. 물건을 실은 차들이 요금소를 지나가요. 아래 길에서는 자루를 실은 차가 은행으로 돌아가요.',
 [((Yt['sv'][0]+Yt['sv'][1])/2,[['결제 금액대로 받는 돈','199억 달러',0]]),((Yt['dp'][0]+Yt['dp'][1])/2,[['건수대로 받는 돈','234억 달러',1]]),((Yt['dp'][0]+Yt['dp'][1])/2+27,[['처리한 결제','2,813억 건',0]]),((Yt['ib'][0]+Yt['ib'][1])/2-4,[['나라를 넘는 결제','153억 달러',0]]),((Yt['ot'][0]+Yt['ot'][1])/2+4,[['자문 같은 기타 수익','57억 달러',0]]),((Yt['back'][0]+Yt['back'][1])/2,[['은행과 가게에 돌려준 돈','−183억 달러',0]]),((Yt['back'][0]+Yt['back'][1])/2+27,[['남은 순매출','459억 달러',0]])],
 '길의 폭이 2025년 10월부터 2026년 9월까지 한 해 동안 받은 돈이고, 맨 아래 길은 돌려준 돈이에요. 파란 길의 작은 차 하나가 결제 100억 건이에요. 비자는 물건도 돈도 대지 않고 지나가는 값만 받아요.',
 ['2026 회계연도 연간 보고서','https://www.sec.gov/Archives/edgar/data/0001403161/000140316126000134/v-20260930.htm'])
