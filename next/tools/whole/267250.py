# HD현대: 조선소 도크. 블록 넓이 = 2026년 1~9월 부문 이익 (같은 자).
# 배에 붙은 블록 = 본사에 배당을 보낸 회사, 크레인에 매달리거나 바닥에 놓인 블록 = 배당 0원
from parts import *
W,H=560,360; F=334; K=.6
V={'ship':57780,'oil':36979,'el':9756,'site':7517,'mar':2714}; A={k:v*K for k,v in V.items()}
def area(p): return abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,p[1:]+p[:1])))/2
KB=F-9  # 받침목 위
# ---- 하늘
cloud(50,70,.9); cloud(212,104,.8); cloud(300,60,.7)
for x,y in((108,96),(122,102),(330,104)): L(f'M{x-5} {y}q3 -4 5 0q2 -4 5 0','t')
# 먼 데: 다른 크레인과 바다
ln(0,232,W,232,'t'); 
# ---- 골리앗 크레인
def leg(x,f):
    P([(x-6,F-6),(x-3,34),(x+3,34),(x+6,F-6)],'k',1); y=44
    while y<F-14:
        w=3+3*(y-34)/(F-40); L(f'M{x-w:.1f} {y}L{x+w:.1f} {y+12}M{x+w:.1f} {y}L{x-w:.1f} {y+12}','t'); y+=12
    R(x-9,F-8,18,5,'k'); C(x-5,F-3,2.6,'k'); C(x+5,F-3,2.6,'k')
leg(12,1); leg(548,-1)
R(2,14,556,20,'k b'); ln(2,19,558,19,'t'); ln(2,29,558,29,'t'); [ln(8+i*18,19,17+i*18,29,'t') for i in range(31)]; [ln(17+i*18,29,26+i*18,19,'t') for i in range(30)]
ln(2,8,558,8,'t'); [ln(2+i*27.8,8,2+i*27.8,14,'t') for i in range(21)]
# 빈 갈고리와 운전실
R(128,32,66,9,'k'); [C(a,41,3,'k') for a in(138,184)]; L('M156 44V108M166 44V108','l'); R(151,108,20,11,'k'); C(161,113.5,2.6,'t'); L('M161 119v5q7 1 7 7q0 7 -7 7q-6 0 -6.6 -6','b')
R(214,34,30,26,'k'); R(217,38,24,13,'l'); C(229,44.6,2.8,'p'); L('M224.6 51q0 -3.6 4.4 -3.6q4.4 0 4.4 3.6','p'); ln(214,54,244,54,'t')
# ---- 배: 뒤에서부터 마린솔루션, 일렉트릭, 한국조선해양
sx=28; mh=58; mw=A['mar']/mh; assert abs(mw*mh/K-2714)<1e-6
eh=140; ew=A['el']/eh; assert abs(ew*eh/K-9756)<1e-6
# 받침목
for i in range(14): R(sx+8+i*22,KB,12,F-KB,'k'); ln(sx+8+i*22,KB+4.5,sx+20+i*22,KB+4.5,'t')
# 마린솔루션: 배 뒤쪽의 키와 프로펠러
mx=sx; my=KB-mh-16; R(mx,my,mw,mh,'k b'); cx,cy=mx+16.4,my+mh*.52
for i in range(4):
    a=math.pi/2*i+.35; L(f'M{cx:.1f} {cy:.1f}Q{cx+9.6*math.cos(a-.75):.1f} {cy+9.6*math.sin(a-.75):.1f} {cx+10.4*math.cos(a-.1):.1f} {cy+10.4*math.sin(a-.1):.1f}Q{cx+8*math.cos(a+.3):.1f} {cy+8*math.sin(a+.3):.1f} {cx:.1f} {cy:.1f}Z','k')
C(cx,cy,3.2,'k'); C(cx,cy,1.2,'t'); L(f'M{mx+mw} {my+8}H{mx+8}V{my+4}','t'); R(mx+1.6,my+14,3.4,34,'k'); R(mx+8,my+mh,8,16,'k')
# 일렉트릭: 송전탑과 변압기
ex=mx+mw; ey=KB-eh; R(ex,ey,ew,eh,'k b'); m=ex+ew/2; fl=KB-4; ln(ex,fl,ex+ew,fl,'t')
tb=KB-58; ln(ex,tb,ex+ew,tb); L(f'M{m-11} {tb}L{m-2.4} {ey+8}H{m+2.4}L{m+11} {tb}','l')
for i,(a,b) in enumerate(((0,.2),(.2,.42),(.42,.68),(.68,1))):
    w=lambda t:2.4+8.6*t; y=lambda t:ey+8+(tb-ey-8)*t; L(f'M{m-w(a):.1f} {y(a):.1f}L{m+w(b):.1f} {y(b):.1f}M{m+w(a):.1f} {y(a):.1f}L{m-w(b):.1f} {y(b):.1f}','t')
for y,w in((ey+16,12),(ey+30,16),(ey+44,13)): L(f'M{m-w} {y}H{m+w}L{m} {y-5}Z','k'); [L(f'M{m+f*w} {y}v5','l') for f in(1,-1)]; [C(m+f*w,y+6,1.2,'k') for f in(1,-1)]
R(ex+5,fl-30,ew-10,30,'k'); [ln(ex+9+i*4.2,fl-26,ex+9+i*4.2,fl-4,'t') for i in range(int((ew-16)/4.2)+1)]; [(R(m-11+i*11-1.8,fl-40,3.6,10,'k'),ln(m-11+i*11-1.8,fl-36.6,m-11+i*11+1.8,fl-36.6,'t'),ln(m-11+i*11-1.8,fl-33.4,m-11+i*11+1.8,fl-33.4,'t'),C(m-11+i*11,fl-42,1.4,'k')) for i in range(3)]
# 한국조선해양: 뱃몸과 둥근 가스 탱크 셋
hx=ex+ew; r=31; dome=3*math.pi*r*r/2; hA=A['ship']-dome; hh=122
def hull(w): return [(hx,KB-hh),(hx+w+26,KB-hh-0),(hx+w+18,KB-hh*.45),(hx+w+6,KB-20),(hx+w-10,KB),(hx,KB)]
lo,hi=100,400
for _ in range(60):
    w=(lo+hi)/2
    if area(hull(w))<hA: lo=w
    else: hi=w
hp=hull(w); assert abs((area(hp)+dome)/K-57780)<.01; dk=KB-hh; bow=hp[1][0]
for i in range(3):
    c=hx+38+i*70; L(f'M{c-r} {dk}A{r} {r} 0 0 1 {c+r} {dk}Z','k b'); L(f'M{c-r*.5:.1f} {dk}Q{c-r*.42:.1f} {dk-r*.7:.1f} {c} {dk-r}M{c+r*.5:.1f} {dk}Q{c+r*.42:.1f} {dk-r*.7:.1f} {c} {dk-r}M{c-r*.87:.1f} {dk-r*.5:.1f}H{c+r*.87:.1f}','t')
    R(c-3,dk-r-4,6,4,'k')
L(f'M{hx+38} {dk-r-4}v-4h140v4','l')
P(hp,'k b',1)
# 철판 이음새
def xr(y):  # 앞머리 쪽 끝
    q=[(p[0],p[1]) for p in hp[1:5]]
    for (a,b),(c,d) in zip(q,q[1:]):
        if b<=y<=d: return a+(c-a)*(y-b)/(d-b)
for y in(dk+12,dk+40,dk+68,dk+96): ln(hx,y,xr(y),y,'t')
for i in range(1,7):
    x=hx+i*34
    for j,(a,b) in enumerate(((dk+12,dk+40),(dk+40,dk+68),(dk+68,dk+96),(dk+96,KB))):
        q=x+(j%2)*17
        if q<xr(b)-3: ln(q,a,q,b,'t')
L(f'M{bow-26} {dk+20}v9M{bow-30} {dk+25}q4 6 8 0M{bow-28} {dk+20}h4','l'); C(bow-26,dk+18,2,'l')
# 매단 작업대에서 용접하는 사람
def gond(x,y,n=2):
    ln(x,dk,x,y,'t'); ln(x+44,dk,x+44,y,'t'); stand(x+12,y,24,1,'fwd'); 
    if n>1: stand(x+33,y,24,-1,'fwd')
    R(x-2,y,48,3,'k'); L(f'M{x-2} {y-9}h48','t')
def spark(x,y): [L(f'M{x+3*math.cos(t):.1f} {y+3*math.sin(t):.1f}L{x+6.4*math.cos(t):.1f} {y+6.4*math.sin(t):.1f}','l') for t in [i*math.pi/4+.2 for i in range(8)]]
gond(hx+24,dk+62); spark(hx+47,dk+44); gond(hx+118,dk+94); spark(hx+141,dk+76)
# 갑판
stand(hx+224,dk,24,1,'phone')
L(f'M{hx+206} {dk-9}H{bow}M{hx+206} {dk}v-9M{hx+216} {dk}v-9M{hx+226} {dk}v-9','t')
# ---- 오일뱅크: 크레인에 매달린 블록 (파랑)
ow=168; oh=A['oil']/ow; ox=364; oy=78; assert abs(ow*oh/K-36979)<1e-6 and ox+ow<540
R(ox+34,32,100,9,'k'); [C(ox+a,41,3,'k') for a in(44,84,124)]
for a,b in((52,18),(116,150)): L(f'M{ox+a} 44V56','b'); R(ox+a-4,55,8,6,'k'); L(f'M{ox+a} 61L{ox+b-14} {oy}M{ox+a} 61L{ox+b+14} {oy}','l')
R(ox,oy,ow,oh,'k b a'); fl=oy+oh-7; ln(ox,fl,ox+ow,fl,'l a'); [ln(ox+6+i*12,fl,ox+2+i*12,fl+7,'t a') for i in range(14)]
# 증류탑 둘, 둥근 탱크, 파이프, 굴뚝
def col(x,h,w):
    R(x,fl-h,w,h,'k a',w/2.2); y=fl-h+12
    while y<fl-6: ln(x,y,x+w,y,'t a'); y+=11
    L(f'M{x-3} {fl-h*.45:.1f}h{w+6}M{x-3} {fl-h*.75:.1f}h{w+6}','l a')
col(ox+12,104,14); col(ox+36,82,11)
L(f'M{ox+19} {fl-104}v-6H{ox+58}V{fl-30}M{ox+47} {fl-60}H{ox+66}V{fl-30}M{ox+58} {fl-88}H{ox+100}V{fl-46}','l a')
R(ox+54,fl-30,22,30,'k a'); [ln(ox+54,fl-30+i*7.5,ox+76,fl-30+i*7.5,'t a') for i in(1,2,3)]
P([(ox+84,fl),(ox+86,fl-98),(ox+91,fl-98),(ox+93,fl)],'k a',1); L(f'M{ox+88.5} {fl-98}q-6 -5 0 -11q3 -4 1 -5q7 5 4 12q-1 4 -5 4z','k a')
C(ox+114,fl-24,17,'k a'); L(f'M{ox+97.4} {fl-24}h33.2M{ox+100} {fl-14}L{ox+100} {fl}M{ox+128} {fl-14}V{fl}M{ox+114} {fl-7}V{fl}','l a')
R(ox+136,fl-40,26,40,'k a'); L(f'M{ox+136} {fl-40}q13 -9 26 0','k a'); [ln(ox+136,fl-40+i*10,ox+162,fl-40+i*10,'t a') for i in(1,2,3)]; L(f'M{ox+154} {fl-40}V{fl}M{ox+158} {fl-40}V{fl}','t a')
L(f'M{ox+100} {fl-46}H{ox+149}V{fl-45}','l a')
stand(ox+80,fl,23,1,'phone',0,'a')
# 줄잡이
L(f'M{ox+6} {oy+oh}Q{ox+10} {F-60} {ox+20.6} {F-28}','l'); 
# ---- 사이트솔루션: 바닥 운반차 위의 블록
sw=68; sh=A['site']/sw; tx=446; ty=F-13; assert abs(sw*sh/K-7517)<1e-6
R(tx,ty-sh,sw,sh,'k b'); fl2=ty-4; ln(tx,fl2,tx+sw,fl2,'t')
R(tx+8,fl2-9,30,9,'k',4.4); [C(tx+13+i*6.6,fl2-4.5,2.6,'t') for i in range(4)]; R(tx+7,fl2-22,27,12,'k'); P([(tx+21,fl2-22),(tx+21,fl2-37),(tx+30,fl2-37),(tx+34,fl2-22)],'k',1); P([(tx+23,fl2-25),(tx+23,fl2-34.6),(tx+28.6,fl2-34.6),(tx+31,fl2-25)],'t',1)
P([(tx+33,fl2-16),(tx+44,fl2-47),(tx+49,fl2-47),(tx+38,fl2-14)],'k',1); P([(tx+43,fl2-48),(tx+48,fl2-50),(tx+61,fl2-24),(tx+57,fl2-21)],'k',1); L(f'M{tx+61} {fl2-25}q4 10 -3 15l-10 -4q1 -7 8 -8z','k'); C(tx+46.4,fl2-47.6,1.6,'k')
R(tx-10,ty,sw+20,5,'k'); [(C(tx-3+i*9.4,ty+8.6,4,'k'),C(tx-3+i*9.4,ty+8.6,1.5,'t')) for i in range(9)]
# ---- 도크 바닥
ln(0,F,W,F,'b'); hatch(0,560,F)
stand(376,F,28,1,'up'); stand(394,F,28,1,'phone'); stand(426,F,28,1,'fwd'); 
save('267250',(W,H),'HD현대. 조선소 도크에서 배를 블록으로 잇고, 크레인에 정유 공장 블록이 매달려 있어요.',
 [(96,[['오일뱅크 (정유)','3조 6,979억',1]]),(123,[['오일뱅크 배당','0원',0]]),(196,[['한국조선해양','5조 7,780억',0]]),(223,[['일렉트릭','9,756억',0]]),(250,[['마린솔루션','2,714억',0]]),(277,[['이 세 곳의 배당','5,774억',0]]),(312,[['사이트솔루션','7,517억',0]])],
 '블록의 넓이가 2026년 1~9월 그 회사의 이익이에요. 이자와 세금, 다른 주주 몫을 빼기 전 값이에요. 배에 붙은 블록 셋은 본사에 배당을 보낸 회사이고, 크레인과 운반차에 있는 블록은 배당이 0원이었어요.',
 ['2026년 3분기 분기보고서','https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261116001460'])
