# LG: 야구장. 담장 광고판의 길이 = 2026년 1~9월에 그 회사가 본사에 낸 돈 (배당, 이름값, 임대료). 관중 한 명 = 100억 원.
# 전광판 막대 = 자회사 이익 가운데 장부에 옮겨 적는 몫
from parts import *
W,H=560,352; X0,LL=4,552; FT,FB=164,212
F=[('el',2479),('up',1434),('ch',1396),('cns',969),('disp',390),('hh',256)]; T=7877; F.append(('etc',T-sum(v for _,v in F))); assert F[-1][1]==953 and 4170+2789+918==T
K=LL/T; b=[X0]
for _,v in F: b.append(b[-1]+v*K)
assert abs(b[-1]-556)<1e-6
# ---- 하늘과 조명탑
cloud(108,76,.9); cloud(420,60,.8); cloud(4,60,.6)
def tower(x):
    L(f'M{x-3} 160V58M{x+3} 160V58','l'); y=58
    while y<154: L(f'M{x-3} {y}l6 8M{x+3} {y}l-6 8','t'); y+=8
    R(x-24,26,48,32,'k'); [[C(x-18+i*9,33+j*9,3,'k') for i in range(5)] for j in range(3)]
tower(70); tower(490)
# ---- 전광판
sx,sw,sy,sh=168,224,8,86; L(f'M{sx+26} {sy+sh}V160M{sx+32} {sy+sh}V160M{sx+sw-26} {sy+sh}V160M{sx+sw-32} {sy+sh}V160','l'); R(sx,sy,sw,sh,'k b'); R(sx+5,sy+5,sw-10,sh-10,'t')
EQ=[6584,2324,528,362,-2726]; z=sy+56; hk=46/6584; ln(sx+14,z,sx+sw-14,z)
def ico(k,x,y):  # 막대 아래 작은 표시: 세탁기, 전화기, 병, 점, 플라스크
    if k==0: R(x-5,y-10,10,10,'k'); C(x,y-4.4,3,'t')
    elif k==1: R(x-3,y-11,6,11,'k',1); ln(x-1,y-1.6,x+1,y-1.6,'t')
    elif k==2: R(x-3,y-7.4,6,7.4,'k',1); R(x-1.2,y-10.6,2.4,3.2,'k')
    elif k==3: [C(x+a,y-4,1.2,'f') for a in(-4,0,4)]
    else: L(f'M{x-2} {y+6}v4l-4 7h12l-4 -7v-4z','k')
for i,v in enumerate(EQ):
    x=sx+34+i*39; h=abs(v)*hk; R(x-10,z-h if v>0 else z,20,h,'k'); 
    n=int(h//5); [ln(x-10,(z-h+j*5) if v>0 else z+j*5,x+10,(z-h+j*5) if v>0 else z+j*5,'t') for j in range(1,n+1) if j*5<h-1]
    ico(i,x+(0 if v>0 else 0),z+13 if v>0 else z-17)
assert abs(46/6584*2726-h)<1e-9
# ---- 관중석: 배당 42명, 이름값 28명, 임대료 9명 = 79명
N=[round(v/100) for v in(4170,2789,918)]; assert N==[42,28,9] and sum(N)==79==round(T/100)
cols=27; st=552/cols
for j in range(3): R(-2,108+j*18+3,564,18,'k t')
cnt=0
for j in range(3):  # 뒷줄부터
    for i in range(cols):
        k=i*3+j
        if k>=79: continue
        x=X0+st*(i+.5)+(j%2)*3-1.5; y=126+j*18-4; cnt+=1
        kind=0 if k<42 else 1 if k<70 else 2
        if kind==0: L(f'M{x+3} {y-6}l4 -6M{x-3} {y-6}l-4 -6','l'); [R(x+a-1.2,y-17,2.4,6,'k',1) for a in(-7.4,7.4)]
        elif kind==1: L(f'M{x+3} {y-6}l3 -4V{y-20}','l'); P([(x+6,y-20),(x+13,y-17),(x+6,y-14)],'k',1)
        else: x+=2; R(x-5.4,y-24,10.8,9,'k'); [L(f'M{x-5.4+q*3.6} {y-24}v9','t') for q in(1,2)]; ln(x-5.4,y-19.5,x+5.4,y-19.5,'t'); L(f'M{x-3} {y-6}l-1.4 -9M{x+3} {y-6}l1.4 -9','l')
        C(x,y-9,3,'p'); L(f'M{x-4.4} {y+2}v-3.6q0 -3.4 4.4 -3.4q4.4 0 4.4 3.4v3.6','p')
assert cnt==79
# ---- 담장 광고판
def panel(k,x,w):
    c=' a' if k=='el' else ''; y=FB-5; R(x+1,FT+1,w-2,FB-FT-2,'k'+c); 
    if k=='el':
        R(x+10,y-34,23,34,'k a',1.5); ln(x+10,y-28,x+33,y-28,'t a'); C(x+21.5,y-13,8.4,'k a'); C(x+21.5,y-13,6,'t a'); C(x+28,y-31,1.2,'l a'); L(f'M{x+16.6} {y-12}q2.4 -2 5 0t5 0','t a')
        R(x+42,y-38,26,38,'k a',1); L(f'M{x+55} {y-38}v38M{x+42} {y-14}h26M{x+52.6} {y-28}v8M{x+57.4} {y-28}v8','l a')
        R(x+77,y-36,56,31,'k a'); R(x+79.4,y-33.6,51.2,26,'t a'); L(f'M{x+83} {y-9}l12 -13l8 8l9 -12l14 17','t a'); C(x+120,y-27,3,'t a'); L(f'M{x+92} {y-5}l-2 5M{x+118} {y-5}l2 5','l a')
        R(x+142,y-30,20,30,'k a',3); [ln(x+145.4,y-14+j*3,x+158.6,y-14+j*3,'t a') for j in range(4)]; C(x+152,y-22,4.6,'l a'); C(x+152,y-22,2,'t a')
    elif k=='up':
        R(x+10,y-34,18,34,'k',2.4); R(x+12.4,y-30,13.2,24,'t'); C(x+19,y-19,4,'t'); C(x+19,y-3,1,'t')
        tx=x+47; L(f'M{tx-7} {y}L{tx} {y-32}L{tx+7} {y}M{tx-5.4} {y-7}h10.8M{tx-3.6} {y-15}h7.2M{tx-1.8} {y-23}h3.6','l'); [L(f'M{tx+4+q*3} {y-37}q{2.4+q} 5 0 10M{tx-4-q*3} {y-37}q{-2.4-q} 5 0 10','t') for q in range(3)]; C(tx,y-32,1.6,'k')
        for i in range(2): R(x+64+i*15,y-34,13,34,'k'); [ln(x+66+i*15,y-30+j*4,x+72+i*15,y-30+j*4,'t') for j in range(8)]; [C(x+74.6+i*15,y-30+j*8,.8,'t') for j in range(4)]
    elif k=='ch':
        L(f'M{x+17} {y-34}v12l-10 18q-1 4 3 4h22q4 0 3 -4l-10 -18v-12','k'); L(f'M{x+15} {y-34}h12M{x+11} {y-11}h20','l'); C(x+18,y-6,1.6,'t'); C(x+24,y-7.4,1.2,'t')
        for i in range(4): R(x+44+i*7.4,y-27,6.4,27,'k'); R(x+45.8+i*7.4,y-30,2.8,3,'k'); ln(x+44+i*7.4,y-21,x+50.4+i*7.4,y-21,'t')
        L(f'M{x+80} {y}v-13h11v13zM{x+78} {y-13}h15M{x+82.6} {y-13}v-5h5.8v5','k'); [C(x+a,y-b_,1.5,'t') for a,b_ in((83,3),(87,4),(85,8),(89,8.6))]
    elif k=='cns':
        cloud(x+12,y-22,.86,'k'); L(f'M{x+22} {y-20}v8M{x+30} {y-20}v8M{x+38} {y-20}v8','l'); [R(x+14+i*13,y-12,11,12,'k') for i in range(3)]; [[ln(x+16+i*13,y-9+j*3,x+23+i*13,y-9+j*3,'t') for j in range(3)] for i in range(3)]
    elif k=='disp': R(x+4.6,y-32,w-9.2,25,'k'); R(x+6.6,y-30,w-13.2,21,'t'); L(f'M{x+w/2:.1f} {y-7}v7M{x+w/2-5:.1f} {y}h10','l')
    elif k=='hh': R(x+5,y-17,w-10,17,'k',1.4); R(x+w/2-1.6,y-22,3.2,5,'k'); L(f'M{x+w/2:.1f} {y-22}v-4h-4','l'); ln(x+6.6,y-9,x+w-6.6,y-9,'t')
    else:
        R(x+9,y-36,20,36,'k'); [[R(x+12+i*5.2,y-32+j*6.6,3.4,4,'t') for i in range(3)] for j in range(5)]; P([(x+38,y),(x+38,y-16),(x+48,y-24),(x+58,y-16),(x+58,y)],'k',1); R(x+45,y-9,6,9,'t'); L(f'M{x+35.4} {y-14}l12.6 -10l12.6 10','l')
for (k,v),x,x2 in zip(F,b,b[1:]): panel(k,x,x2-x)
ln(0,FT,W,FT,'b'); ln(0,FB,W,FB,'b')
# ---- 운동장
hx,hy=280,320
L(f'M0 {FB+7}H560','t')
L(f'M{hx} {hy}L{hx-250} {FB}M{hx} {hy}L{hx+250} {FB}','l')
o.append(f'<path class="l" d="M{hx-172} {hy-76}Q{hx-150} {hy-104} {hx} {hy-104}Q{hx+150} {hy-104} {hx+172} {hy-76}"/>')
dx,dy=112,51.5; P([(hx,hy-8),(hx-dx+16,hy-dy),(hx,hy-dy*2+14),(hx+dx-16,hy-dy)],'t',1)
def base(x,y): P([(x-5,y),(x,y-2.6),(x+5,y),(x,y+2.6)],'k',1)
base(hx-dx+2,hy-dy); base(hx+dx-2,hy-dy); base(hx,hy-dy*2+8)
o.append(f'<ellipse class="k" cx="{hx}" cy="{hy-49}" rx="19" ry="4.6"/>'); ln(hx-3,hy-49.6,hx+3,hy-49.6)
# 잔디 줄
for x,y in((40,250),(96,236),(150,222),(420,224),(478,240),(520,258),(230,232),(334,230),(36,286),(520,292)): L(f'M{x} {y}l-1.4 -4M{x+3} {y}v-5M{x+6} {y}l1.4 -4','t')
def cap(x,y,h,f=1): k=h/26; L(f'M{x-3*k:.1f} {y-24*k:.1f}q0 -{3*k:.1f} {3*k:.1f} -{3*k:.1f}q{3*k:.1f} 0 {3*k:.1f} {3*k:.1f}z','f'); ln(x,y-24*k,x+5*k*f,y-24*k)
def pl(x,y,h,f=1,arm='down'): stand(x,y,h,f,arm); cap(x,y,h,f)
pl(108,229,19,1); pl(312,225,18,-1); pl(452,229,19,-1); pl(236,238,21,1,'fwd'); pl(342,240,21,-1,'fwd'); pl(176,262,23,1,'fwd'); pl(384,262,23,-1,'fwd'); pl(398,276,23,-1)
pl(118,292,24,1); pl(442,292,24,-1)
# 던지는 투수
pl(hx,hy-48,25,-1,'up'); C(hx-9.4,hy-75,1.8,'k')
# 홈: 타자, 포수, 심판
P([(hx-6,hy),(hx+6,hy),(hx+6,hy+3),(hx,hy+6),(hx-6,hy+3)],'k',1); R(hx-36,hy-8,22,20,'t'); R(hx+14,hy-8,22,20,'t')
bx,by=hx-25,hy+8; stand(bx,by,37,1,'fwd'); cap(bx,by,37,1); go(bx+9,by-22,-38); L('M0 0L22 -2.4Q26 -2.4 26 0Q26 2.4 22 2.4Z','k'); gc()
cx,cy=hx+1,hy+18
L(f'M{cx-8} {cy}l-3 -9l7 -4h8l7 4l-3 9M{cx-8} {cy}h5M{cx+3} {cy}h5M{cx-4} {cy}l1 -8M{cx+4} {cy}l-1 -8','p'); L(f'M{cx-6} {cy-10}q-1 -11 6 -11q7 0 6 11z','p'); C(cx,cy-24.4,4.2,'p'); ln(cx-4,cy-25.6,cx+4,cy-25.6,'t'); L(f'M{cx-5} {cy-18}l-8 -3','l'); C(cx-14.6,cy-21.6,3.4,'k')
# 양옆 벤치
def bench(x,f):
    q=lambda a:x+(a if f>0 else 118-a)
    R(x,H-54,118,4,'k'); [ln(q(a),H-50,q(a),H-8) for a in(3,115)]; R(x+6,H-20,106,3,'k'); [ln(q(a),H-17,q(a),H-8) for a in(14,60,104)]
    for a in(22,40,58,92): sit(q(a),H-8,26,f,0,a!=40,a==40)
    ln(x,H-38,x+118,H-38,'t')
bench(8,1); bench(434,-1)
stand(150,H-8,27,1,'phone'); cap(150,H-8,27); stand(416,H-8,27,-1); cap(416,H-8,27,-1); L(f'M{410.6} {H-19}L{402} {H-40}','b')
ln(0,H-8,W,H-8,'b'); hatch(0,560,H-9)
save('003550',(W,H),'LG. 야구장 담장에 자회사 광고판이 늘어서 있고, 관중석과 전광판이 뒤에 있어요.',
 [(36,[['전자 이익의 몫','6,584억',0]]),(63,[['화학 이익의 몫','−2,726억',0]]),(130,[['배당','4,170억',0],['이름값','2,789억',0],['임대료 등','918억',0]]),(224,[['LG전자','2,479억',1],['유플러스','1,434억',0],['LG화학','1,396억',0],['LG CNS','969억',0],['디스플레이','390억',0],['생활건강','256억',0],['그 밖','953억',0]])],
 '담장 광고판의 길이가 2026년 1~9월에 그 회사가 본사에 낸 돈이에요. LG화학은 자회사 것까지예요. 관중 한 명은 100억 원이고 왼쪽부터 배당, 이름값, 임대료예요. 전광판 막대는 자회사 이익을 장부에 옮겨 적은 몫이에요. 묶은 값은 노몬이 더한 거예요.',
 ['2026년 3분기 분기보고서','https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261116001243'])
