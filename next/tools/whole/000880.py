# 한화: 강가의 공사장과 물 위에서 쏘는 불꽃. 불꽃의 넓이 = 2026년 1~9월 본사가 받은 배당, 땅의 길이 = 9월 말 남은 공사.
from parts import *
W,H=560,356; G=226; RV=256
S=[('iraq',81538),('seoul',15871),('jam',15184),('suseo',13537)]; T=223947; S.append(('etc',T-sum(v for _,v in S)))
X0,LL=4,552; K=LL/T; b=[X0]
for _,v in S: b.append(b[-1]+v*K)
assert abs(b[-1]-(X0+LL))<1e-6 and S[-1][1]==97817
# ---- 불꽃
A,B=1162,1324-1162; r1=66; r2=r1*math.sqrt(B/A); assert abs((r2/r1)**2-B/A)<1e-9
def burst(x,y,r,n,c,rings=(1,.62,.3)):
    C(x,y,r*.05+.8,'l'+c)
    for k,q in enumerate(rings):
        m=max(8,round(n*(.45+.55*q)))
        for i in range(m):
            a=2*math.pi*(i+.5*(k%2))/m; ca,sa=math.cos(a),math.sin(a); e=r*q-1.4; s=e-r*.2
            L(f'M{x+ca*s:.1f} {y+sa*s:.1f}Q{x+ca*(s+e)/2:.1f} {y+sa*(s+e)/2-1:.1f} {x+ca*(e-1.6):.1f} {y+sa*(e-1.6):.1f}','l'+c if k==0 else 't'+c); C(x+ca*e,y+sa*e,1.4 if k<2 else 1,'k'+c)
fx,fy=244,70; burst(fx,fy,r1,34,' a',(1,.76,.52,.28))
gx,gy=372,62; burst(gx,gy,r2,16,'',(1,.5))
# 달, 구름, 별
C(500,34,13,'l'); C(496,30,2.6,'t'); C(504,39,1.8,'t'); cloud(438,54,.8); cloud(40,44,1); cloud(96,92,.6)
for x,y in((30,22),(88,18),(128,56),(312,20),(396,24),(420,92),(546,74),(20,96),(530,14)): L(f'M{x-2} {y}h4M{x} {y-2}v4','t')
# ---- 땅
def crane(x,h,jib,f=1,load=1):
    y=G-h; L(f'M{x-2} {G}V{y}M{x+2} {G}V{y}','l'); yy=y
    while yy<G-6: L(f'M{x-2} {yy}l4 6M{x+2} {yy}l-4 6','t'); yy+=6
    P([(x-10*f,y),(x+jib*f,y),(x,y-9)],'l',1); R(x-13*f if f>0 else x+7,y,6,5,'k'); ln(x,y-9,x,y); R(x-2.4,y,4.8,5,'k')
    if load: ln(x+jib*.7*f,y,x+jib*.7*f,y+13,'t'); R(x+jib*.7*f-5,y+13,10,3,'k')
# 이라크: 스무 동 가운데 아홉 동(45%)을 다 지음
i0,i1=b[0],b[1]; st=(i1-i0-6)/10; done=0
def block(x,y,w,h,ok):
    if ok:
        R(x,y-h,w,h,'k'); ln(x,y-h+3,x+w,y-h+3,'t'); n=int((h-6)/6)
        for j in range(n):
            for k in range(3): R(x+1.8+k*(w-2.4)/3,y-h+5+j*6,(w-2.4)/3-1.4,3.4,'t')
    else:
        R(x,y-h,w,h,'k'); n=int(h/7)
        for j in range(1,n): ln(x,y-j*7,x+w,y-j*7,'l')
        for k in(1,2): ln(x+k*w/3,y-h-3,x+k*w/3,y,'t')
        L(f'M{x} {y-h}v-3M{x+w} {y-h}v-3','l')
order=[1,0,1,0,1,0,0,1,0,0]; front=[1,1,0,1,0,1,0,1,0,0]
crane(i0+66,98,42,1); crane(i0+186,84,40,-1)
for i in range(10):
    ok=order[i]; done+=ok; block(i0+i*st+6,G,14.6,[64,44,70,36,66,50,30,62,46,38][i],ok)
for i in range(10):
    ok=front[i]; done+=ok; block(i0+i*st+1.4,G,16.4,[38,42,24,40,20,42,26,38,18,14][i],ok)
assert done/20==.45
# 땅 사이 울타리 말뚝
for x in b[1:-1]: R(x-1.2,G-24,2.4,24,'k'); R(x-4,G-24,8,6,'k')
# 서울역 뒤: 뼈대와 기차
s0=b[1]; w=b[2]-b[1]; R(s0+7,G-54,24,54,'k'); [ln(s0+7,G-i*8,s0+31,G-i*8) for i in range(1,7)]; [ln(s0+7+i*8,G-58,s0+7+i*8,G,'t') for i in(1,2)]; L(f'M{s0+7} {G-54}v-4M{s0+31} {G-54}v-4','l')
P([(s0+3.4,G-3),(s0+3.4,G-15),(s0+27,G-15),(s0+34,G-9),(s0+35.6,G-3)],'k',1); [R(s0+6+i*7,G-12.4,5,4.4,'t') for i in range(3)]; P([(s0+28,G-9),(s0+28,G-12.6),(s0+31.6,G-9)],'t',1); [C(s0+a,G-2.4,2.2,'k') for a in(8,14,25,31)]
# 잠실, 수서: 매출 0, 땅 고르기
def digger(x,y,f=1):
    q=lambda a,c:(x+a*f,y+c)
    R(min(q(0,0)[0],q(17,0)[0]),y-5,17,5,'k',2.4); C(*q(3,-2.5),1.5,'t'); C(*q(14,-2.5),1.5,'t'); P([q(0,-6),q(0,-13),q(7,-13),q(7,-18),q(14,-18),q(15.6,-6)],'k',1); P([q(8.6,-11),q(8.6,-16.4),q(12.8,-16.4),q(13.6,-11)],'t',1)
    P([q(14,-10),q(21,-22),q(27,-17),q(25.6,-15),q(21,-19),q(16,-9)],'k',1); P([q(27.6,-17),q(29,-9),q(24,-7),q(24,-11)],'k',1)
j0=b[2]; jw=b[3]-b[2]; L(f'M{j0+22} {G}q3 -9 7 -7q3 -4 7 7z','k'); digger(j0+4,G)
u0=b[3]; uw=b[4]-b[3]; [R(u0+4+i*6.4,G-13,6,13,'k') for i in range(4)]; L(f'M{u0+3} {G-9}h26','t')
R(u0+13,G-32,4,19,'k'); P([(u0+15,G-32),(u0+15,G-50),(u0+17.6,G-50),(u0+17.6,G-32)],'k',1); L(f'M{u0+12} {G-32}h7M{u0+13.6} {G-50}h5','l'); L(f'M{u0+16.3} {G-50}v-5','l')
# 그 밖: 공연장, 데이터센터, 아파트
e0=b[4]; ax=e0+8; aw=92
L(f'M{ax} {G}V{G-26}Q{ax+aw/2} {G-66} {ax+aw} {G-26}V{G}Z','k'); L(f'M{ax} {G-26}H{ax+aw}','l'); L(f'M{ax+4} {G-22}H{ax+aw-4}','t')
L(f'M{ax} {G-26}Q{ax+aw/2} {G-58} {ax+aw} {G-26}','t')
for i in range(1,12):
    t=i/12; x=ax+aw*t; y1=G-26-80*t*(1-t); y2=G-26-64*t*(1-t); ln(x,y1,x-4 if i%2 else x+4,y2,'t')
for i in range(8): R(ax+5+i*10.6,G-20,7.4,20 if i in(3,4) else 13,'t')
crane(ax+aw+12,92,34,-1)
dx=ax+aw+24; R(dx,G-44,50,44,'k'); [R(dx+4,G-39+i*11,42,6,'t') for i in range(3)]; [[ln(dx+8+k*5,G-39+i*11,dx+8+k*5,G-33+i*11,'t') for k in range(8)] for i in range(3)]; [(R(dx+4+i*15,G-51,12,7,'k'),C(dx+10+i*15,G-47.5,2.4,'t')) for i in range(3)]; R(dx+20,G-9,10,9,'k')
px=dx+57
for i,h in enumerate((66,80)): 
    x=px+i*27; R(x,G-h,23,h,'k'); R(x+8,G-h-5,7,5,'k'); [[R(x+2.6+k*6.2,G-h+4+j*8,4.6,4.6,'t') for k in range(3)] for j in range(int((h-8)/8))]
# ---- 옹벽과 땅속 급행철도 굴
R(-2,G,564,RV-G,'k'); ln(0,G,W,G,'b')
tx=e0+18; tw=150; o.append(f'<path class="k b" d="M{tx} {RV-4}V{G+13}Q{tx} {G+6} {tx+7} {G+6}H{tx+tw}Q{tx+tw+7} {G+6} {tx+tw+7} {G+13}V{RV-4}Z"/>')
P([(tx+5,RV-7),(tx+5,G+11),(tx+72,G+11),(tx+80,G+17),(tx+82,RV-7)],'k',1); [R(tx+9+i*13,G+13.6,9,4.6,'t') for i in range(5)]; ln(tx+5,RV-10,tx+82,RV-10,'t'); [C(tx+a,RV-6.4,2,'k') for a in(12,20,42,50,68,75)]
R(tx+116,G+9,24,RV-G-16,'k',2); R(tx+140,G+7.4,5,RV-G-12.6,'k'); [ln(tx+145,G+10+i*4.4,tx+148,G+10+i*4.4,'l') for i in range(4)]; ln(tx+122,G+15,tx+136,G+15,'t'); stand(tx+104,RV-4,17,1,'fwd')
for j in range(2):
    for i in range(24):
        x=6+i*24+j*11
        if x+13<tx-3 or x>tx+tw+10:
            if x<552: L(f'M{x} {G+10+j*11}h13','t')
ln(0,RV,W,RV,'b')
# ---- 강: 뗏목 넷, 발사통
for x,y,w in((110,266,34),(262,268,30),(400,266,30),(60,315,40),(220,317,44),(345,314,40),(470,317,50),(4,322,30)): wave(x,y,w)
def raft(x,w): P([(x-4,RV+44),(x+w+4,RV+44),(x+w,RV+51),(x,RV+51)],'k',1); ln(x-8,RV+51,x+w+8,RV+51,'t')
Y=RV+44
def tubes(x,n,fired,h=17):
    R(x-2,Y-5,n*6+3,5,'k')
    for i in range(n): R(x+i*6,Y-h-(i%2)*3,4.6,h+(i%2)*3-1,'k'); 
raft(16,104); raft(156,104); raft(296,104); raft(436,104)
# 1 에어로스페이스: 비행기 엔진
tubes(24,5,1); C(82,Y-14,13,'k'); C(82,Y-14,10.4,'t'); C(82,Y-14,3,'k'); [L(f'M{82+3*math.cos(a):.1f} {Y-14+3*math.sin(a):.1f}Q{82+7*math.cos(a+.1):.1f} {Y-14+7*math.sin(a+.1):.1f} {82+10.4*math.cos(a+.36):.1f} {Y-14+10.4*math.sin(a+.36):.1f}','t') for a in [math.pi*i/8 for i in range(16)]]; L(f'M73 {Y}l3 -4M91 {Y}l-3 -4','l'); stand(108,Y,25,-1,'up')
[L(f'M{x} {y}q-3 -4 0 -7q3 -3 0 -7','t') for x,y in((30,Y-21),(42,Y-21),(173,Y-17))]
# 2 그 밖: 상자
tubes(168,2,1,13); R(188,Y-13,20,13,'k'); ln(188,Y-9,208,Y-9,'t'); R(195,Y-10.4,6,3,'k'); R(210,Y-10,17,10,'k'); ln(210,Y-6.6,227,Y-6.6,'t'); stand(244,Y,25,-1,'up')
# 3 솔루션: 태양광판 (아직 안 쏨)
tubes(304,5,0)
for i in range(2): x=340+i*21; P([(x,Y-5),(x+9,Y-23),(x+25,Y-23),(x+16,Y-5)],'k',1); L(f'M{x+3} {Y-11}h16M{x+6} {Y-17}h16M{x+5.4} {Y-5}l9 -18M{x+10.8} {Y-5}l9 -18','t'); ln(x+12,Y-5,x+12,Y)
# 4 생명: 우산 든 가족 (아직 안 쏨)
tubes(444,5,0); stand(492,Y,25,1); kid(505,Y,17); stand(518,Y,25,-1); L(f'M505 {Y-18}V{Y-40}','l'); L(f'M482 {Y-28}Q484 {Y-41} 505 {Y-41}Q526 {Y-41} 528 {Y-28}q-5 -4 -11.5 0q-6 -4 -11.5 0q-6 -4 -11.5 0q-6 -4 -11.5 0z','k'); L(f'M505 {Y-41}Q496 {Y-37} 493.5 {Y-28}M505 {Y-41}Q514 {Y-37} 516.5 {Y-28}M505 {Y-41}v-2.4','t')
# ---- 앞 강가: 구경하는 사람들
gy2=H-8; ln(0,gy2,W,gy2,'b'); hatch(0,560,gy2)
for x,k,a in((40,0,'down'),(56,0,'up'),(68,1,'up'),(136,0,'phone'),(198,0,'down'),(212,0,'down'),(286,0,'up'),(299,1,'down'),(356,0,'phone'),(424,0,'down'),(438,1,'up'),(452,0,'down'),(536,0,'phone')): (kid if k else stand)(x,gy2,17 if k else 25,1,a)
save('000880',(W,H),'한화. 강가에 이라크 신도시와 서울의 공사장이 있고, 물 위에서 불꽃을 쏘아 올려요.',
 [(60,[['에어로스페이스 배당','1,162억',1]]),(87,[['그 밖의 배당','162억',0]]),(166,[['이라크 신도시','8조 1,538억',0]]),(193,[['서울역 뒤','1조 5,871억',0]]),(220,[['잠실과 수서','2조 8,721억',0]]),(247,[['그 밖의 공사','9조 7,817억',0]]),(300,[['솔루션과 생명 배당','0원',0]])],
 '불꽃의 넓이가 2026년 1~9월에 본사가 받은 배당이에요. 강가 땅의 길이는 왼쪽부터 9월 말에 남은 공사 금액이고, 이라크의 스무 동 가운데 다 지은 아홉 동은 집 공사가 45% 된 것이에요. 묶은 값은 노몬이 더한 거예요.',
 ['2026년 3분기 분기보고서','https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261130001517'])
