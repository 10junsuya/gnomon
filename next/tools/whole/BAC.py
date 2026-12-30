# 뱅크오브아메리카: 돈에 관한 물건을 다 파는 창고형 큰 가게. 진열대 너비 = 2026년 3분기 부문 수익.
# 진열대 꼭대기 상자 하나 = 맡은 예금 약 1,000억 달러. 계산대 손님 100명 가운데 앱 쪽 71명, 지점 쪽 29명
from parts import *
W,H=560,293; X0,LL=8,544
V=[('개인',115.7),('자산',71.2),('기업',62.1),('거래',58.7)]; T=sum(v for _,v in V); assert abs(T-307.7)<1e-6
b=[X0]
for _,v in V: b.append(b[-1]+v/T*LL)
assert abs(b[-1]-552)<1e-6 and abs((b[1]-b[0])/(b[2]-b[1])-115.7/71.2)<1e-9
G=H-14; TP=26; T0=60; ST=33; SB=T0+3*ST  # 상자 단 바닥, 그 밑 세 단
# ---- 지붕틀과 등
R(0,3,W,4,'f'); [L(f'M{x} 7l9 8l9 -8','t') for x in range(6,545,18)]; ln(0,15,W,15,'t')
# ---- 진열대 기둥과 선반
for i,x in enumerate(b): R(x-1.6,T0 if 0<i<4 else TP,3.2,SB+8-(T0 if 0<i<4 else TP),'f' if i in(0,4) else 'k')
for j in range(4): R(X0,T0+j*ST,LL,2.6,'k')
R(X0,SB+2.6,LL,6,'k')
# ---- 꼭대기: 예금 상자 20 (돼지 저금통)
def pig(x,y,k=1,c=''):
    o.append(f'<ellipse class="k{c}" cx="{x:.1f}" cy="{y-6.4*k:.1f}" rx="{6.6*k:.1f}" ry="{4.8*k:.1f}"/>'); L(f'M{x-3.6*k:.1f} {y-2.4*k:.1f}v{2.4*k:.1f}M{x+3.4*k:.1f} {y-2.4*k:.1f}v{2.4*k:.1f}','l'+c)
    R(x+5.6*k,y-7.8*k,2.6*k,3.4*k,'k'+c); L(f'M{x+2*k:.1f} {y-10.6*k:.1f}l{2.6*k:.1f} {-2*k:.1f}v{3*k:.1f}M{x-1.6*k:.1f} {y-9.4*k:.1f}h{3*k:.1f}M{x-6.4*k:.1f} {y-7*k:.1f}q{-2*k:.1f} {-1*k:.1f} {-1.6*k:.1f} {-2.6*k:.1f}','l'+c); C(x+3.6*k,y-7.4*k,.5*k,'l'+c)
ND=round(20.2); assert ND==20
for i in range(ND):
    x=X0+(i+.5)*LL/ND; R(x-11.4,T0-26,22.8,22.6,'k'); L(f'M{x-11.4:.1f} {T0-1.6}h22.8M{x-8:.1f} {T0-3.4}v2M{x+8:.1f} {T0-3.4}v2','l'); L(f'M{x-11.4:.1f} {T0-21.6}h22.8M{x-3:.1f} {T0-26}v4.4h6v-4.4','t'); pig(x-.6,T0-5.4,.92)
# ---- 물건들 (바닥 y, 가운데 x)
def card(x,y): [R(x-8+i*1.8,y-13+i*0-i*1.6,13,9.4,'k',1.2) for i in(2,1,0)]; ln(x-8,y-10,x+5,y-10); L(f'M{x-6:.1f} {y-6.2}h5','t'); L(f'M{x-6:.1f} {y-3.6}l-1.4 3.6M{x+3:.1f} {y-3.6}l1.4 3.6','t')
def home(x,y): R(x-7.6,y-11,15.2,11,'k'); L(f'M{x-10:.1f} {y-10.4}l10 -9l10 9','k'); R(x-2,y-7,4.4,7,'t'); R(x+3.6,y-8.6,2.8,3,'t')
def fone(x,y): R(x-4.6,y-19,9.2,18,'k',1.6); R(x-3,y-16.4,6,11,'t'); L(f'M{x-7:.1f} {y}h14M{x-2:.1f} {y-1}v1M{x+2:.1f} {y-1}v1','l')
def car2(x,y): car(x-11.4,y,.58)
def frame(x,y): R(x-9,y-19,18,16,'k'); curve(x-6.6,y-17,13,11,7,int(x)); L(f'M{x-5:.1f} {y-3}l-2 3M{x+5:.1f} {y-3}l2 3','l')
def book(x,y): [ (R(x-9+i*4.6,y-17+(i%2)*1.6,4.6,17-(i%2)*1.6,'k'),ln(x-8+i*4.6,y-12,x-5.6+i*4.6,y-12,'t')) for i in range(4)]
def vase(x,y): L(f'M{x-2.4:.1f} {y-12}q-5.6 5 -1.6 12h8q4 -7 -1.6 -12z','k'); [L(f'M{x:.1f} {y-12}q{d} -4 {d*1.6} -8','t') for d in(-3,0,3)]; [C(x+d*1.6,y-20.4,1.6,'k') for d in(-3,0,3)]
def basket(x,y): L(f'M{x-9:.1f} {y-8}h18l-2 8h-14z','k'); L(f'M{x-8:.1f} {y-8}q8 -17 16 0','l'); [C(x-4.4+i*4.4,y-9,2.8,'k') for i in range(3)]; ln(x-8,y-4,x+8,y-4,'t')
def fact(x,y): R(x-11,y-9,22,9,'k'); L(f'M{x-11:.1f} {y-9}v-5l6 5v-5l6 5v-5l6 5','k'); R(x+6.4,y-19,3.4,10,'k'); [R(x-8.6+i*5,y-6,3,3,'t') for i in range(3)]
def roll(x,y): [C(x-6+i*6,y-3,3,'k') for i in range(3)]; [C(x-3+i*6,y-8.2,3,'k') for i in range(2)]; C(x,y-13.4,3,'k'); [C(x-6+i*6,y-3,1,'t') for i in range(3)]; [C(x-3+i*6,y-8.2,1,'t') for i in range(2)]; C(x,y-13.4,1,'t')
def case(x,y): R(x-9,y-12,18,12,'k',1.4); L(f'M{x-3.6:.1f} {y-12}v-3.4h7.2v3.4M{x-9:.1f} {y-7}h18','l'); R(x-1.6,y-8.4,3.2,3,'k')
def ship(x,y): L(f'M{x-12:.1f} {y-7}h24l-3.4 7h-17z','k'); R(x-9,y-15,5,8,'k'); [R(x-2+i*4.4,y-11,4.4,4,'k') for i in range(3)]; [R(x-2+i*4.4,y-15,4.4,4,'k') for i in range(2)]
def drum(x,y): R(x-5.6,y-17,11.2,17,'k'); L(f'M{x-5.6:.1f} {y-12}h11.2M{x-5.6:.1f} {y-5}h11.2','t'); L(f'M{x:.1f} {y-11}q-3 3.6 0 4.8q3 -1.2 0 -4.8','l')
def gold(x,y): [P([(x-9+i*9,y),(x-7.4+i*9,y-5),(x-1.6+i*9,y-5),(x+i*9,y)],'k',1) for i in range(2)]; P([(x-4.6,y-5),(x-3,y-10),(x+2.8,y-10),(x+4.4,y-5)],'k',1)
def cur(x,y):
    for i,h in enumerate((4,3,5)): [o.append(f'<ellipse class="k" cx="{x-8+i*8:.1f}" cy="{y-1.4-j*2.6:.1f}" rx="3.8" ry="1.5"/>') for j in range(h)]
def scr(x,y): mon(x-8.5,y,17,12.6,'l',1)
SET=[[(pig,),(card,),(fone,),(home,),(car2,)],[(frame,),(book,),(vase,),(basket,)],[(fact,),(roll,),(case,),(ship,)],[(scr,),(drum,),(gold,),(cur,)]]
CNT=[7,4,4,3]
for a,(x0,x1) in enumerate(zip(b,b[1:])):
    n=CNT[a]; g=(x1-x0-8)/n; s=SET[a]
    for j in range(3):
        for i in range(n):
            f=s[(i+j*2+(j if a else 0))%len(s)][0]; x=x0+4+(i+.5)*g; y=T0+(j+1)*ST
            if f is pig: [pig(x-2.2,y,1.2) for q in(1,)]
            else: f(x,y)
FL=SB+8.6
# ---- 계산대 앞: 100명
APP,BR=71,29; assert APP+BR==100
xs=X0+LL*.71; ln(xs+1,FL+5,xs+1,G,'t')
yk=FL+37  # 앱 쪽 계산기
for i in range(12):
    x=X0+12+i*32; R(x-6,yk-30,12,17,'k a',1.6); R(x-4,yk-27.6,8,9,'a'); L(f'M{x-2:.1f} {yk-13}V{yk-1}M{x+2:.1f} {yk-13}V{yk-1}M{x-6:.1f} {yk-.4}h12','a'); C(x,yk-15.6,.8,'a')
    if i%3==1: C(x,yk-23.4,1.9,'a'); 
    else: L(f'M{x-2.6:.1f} {yk-25}h5.2M{x-2.6:.1f} {yk-22.4}h3.4','a')
rows=(24,24,23); k=0
for r,n in enumerate(rows):
    for i in range(n):
        x=X0+5+i*15.9+(r%2)*4; y=yk+(0,38,G-yk)[r]
        if r==0: x=X0+12+(i//2)*32+(-11 if i%2==0 else 10)+(0); stand(x,yk+6,25,1 if i%2==0 else -1,'fwd',0,'a')
        else: stand(x,y,25+(i*7+r)%3,1 if (i+r)%5 else -1,('phone','down','phone','phone','down')[(i*2+r)%5],0,'a')
        k+=1
assert k==APP
# 지점 쪽: 직원이 앉은 창구 넷
for i in range(4):
    x=xs+9+i*37.4; R(x,yk-14,33,14,'k'); R(x-1.4,yk-16,35.8,2.2,'k'); C(x+11,yk-28.6,2.9,'p'); L(f'M{x+6.6:.1f} {yk-16}v-5.6q0 -3.4 4.4 -3.4q4.4 0 4.4 3.4v5.6','p'); mon(x+19,yk-16,10,7); L(f'M{x+5:.1f} {yk-11}v8M{x+16.5:.1f} {yk-11}v8M{x+28:.1f} {yk-11}v8','t')
k=0
for r,n in enumerate((10,10,9)):
    for i in range(n):
        stand(xs+12+i*15.1+(r%2)*3-(3 if r==0 else 0),yk+(13,41.5,G-yk)[r],25.4,-1 if (i+r)%4==1 else 1,('down','down','down','phone')[(i+r)%4] if r else 'down',0); k+=1
assert k==BR
ln(0,G,W,G,'b'); hatch(0,W,G)
assert abs(yk+70-G)<8,(yk+70,G)
save('BAC',(W,H),'뱅크오브아메리카. 큰 진열대에 저금통과 카드, 집, 그림 액자, 공장 모형, 화면이 놓여 있고, 아래에서 손님들이 앱 계산대와 직원 계산대에 줄을 서요.',
 [(48,[['평균 예금','2조 200억 달러',0]]),(88,[['개인 금융','116억 달러',0]]),(112,[['자산관리','71억 달러',0]]),(136,[['기업 금융','62억 달러',0]]),(160,[['채권과 주식 거래','59억 달러',0]]),(222,[['앱과 온라인에서 판 몫','71%',1]]),(250,[['지점','3,531곳',0]])],
 '진열대의 너비가 2026년 3분기 부문 수익(비용을 빼기 전)이고, 네 부문을 더하면 회사 전체보다 조금 커요. 꼭대기 상자 하나는 예금 약 1,000억 달러예요. 아래 손님 100명 가운데 파란 71명이 앱과 온라인에서 판 몫이에요.',
 ['2026년 3분기 부문별 자료','https://www.sec.gov/Archives/edgar/data/0000070858/000007085826000481/bac-09302026ex993.htm'])
