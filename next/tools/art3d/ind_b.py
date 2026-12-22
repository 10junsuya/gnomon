"""코그넥스 · 무그 · 아우스터 · 팀켄 (새 항목 그림. 나머지는 machine.py, parts.py 에 있어요)"""
from hlr import *
from famous import limb
from chips import L, rect, fr, sd
from machine import P
A = {}
def circ(x, y, z, r, ax='y', n=26, c='t'): return (c,[(x+r*cos(t),y,z+r*sin(t)) if ax=='y' else (x+r*cos(t),y+r*sin(t),z) for t in np.linspace(0,2*pi,n)])
def sph(r, cls='', n=22): return lathe([(0,-r)]+[(r*cos(radians(d)),r*sin(radians(d))) for d in range(-75,76,15)]+[(0,r)],n,cls,40)
# ===== 코그넥스
# 원비전: 가운데서 가르친 모델이 라인 세 곳의 카메라로 내려가요
one=[rbox(30,18,12,4).at(0,26,30)]; ol=[]
for i,x in enumerate((-38,0,38)):
    one+=[box(x-15,-16,0,30,16,2.4),box(x-4,-11,17,8,7,9),cyl(3,3).at(x,-7.5,14),box(x-5,-12,2.4,10,8,3.6)]
    ol+=[('a',[(x*.3,26,30),(x*.3,26,26.5) if x==0 else (x*.3,26,28),(x,-7.5,31 if x else 30),(x,-7.5,26)]),('t',[(x-1.4,-10,14),(x-4.4,-12,6)]),('t',[(x+1.4,-10,14),(x+4.4,-12,6)])]
ol+=[('a' if (i+j)%3==0 else 't',[(-11+i*7.4,16.95,33+j*4),(-6+i*7.4,16.95,33+j*4)]) for i in range(3) for j in range(3)]
A['ibcgone']=render(one,yaw=-26,pitch=24,lines=ol)
# 리얼센스: 납작한 깊이 카메라. 앞면에 렌즈 둘, 빛 쏘는 구멍, 색 카메라
rs=[ext(rrect(78,20,9.8,8),15).rot('x',90).at(0,7.5,14)]
for x,r,c in ((-29,5.4,'a'),(21,5.4,'a')): rs+=[tube(r,r*.62,2,c).rot('x',90).at(x,-7.5,14),cyl(r*.6,.6).rot('x',90).at(x,-7.5,14)]
rs+=[tube(3.6,2,1.4).rot('x',90).at(-9,-7.5,14),tube(2.6,1.4,1.4).rot('x',90).at(5,-7.5,14),cyl(3,7).at(0,0,-3),cyl(1.6,8).at(0,0,-10)]+[limb((0,0,-8),(17*cos(a),17*sin(a),-26),1.5,1.2) for a in (radians(-90),radians(30),radians(150))]
A['ibcgreal']=render(rs,yaw=26,pitch=16,lines=[('t',[(-24+i*4,-2,24),(-24+i*4,4,24)]) for i in range(13)])
# 로봇 팔 안내: 위의 3D 카메라가 비춘 부품을 집는 팔
ga=[cyl(8,4).at(-26,0,0),cyl(6,7).at(-26,0,4),cyl(4.6,10).rot('x',90).at(-26,5,14),limb((-26,0,14),(-14,0,42),4,3),cyl(3.8,9).rot('x',90).at(-14,4.5,43),limb((-14,0,43),(12,0,40),3,2.2),cyl(2.8,7).rot('x',90).at(13,3.5,39),limb((13,0,39),(13,0,27),1.8,1.8),box(9,-2,24,8,4,3),box(9,-1.4,18,1.4,2.8,6),box(15.6,-1.4,18,1.4,2.8,6)]
ga+=[box(-2,-16,-1,56,32,3),box(8.6,-4,2,9.6,8,7),box(24,-10,2,9.6,8,7),box(37,2,2,9.6,8,7).rot('z',28,(42,6,0)),box(27,11,52,18,7,7),tube(2.4,1.4,2,'a').rot('x',180).at(31.5,14.5,52),tube(2.4,1.4,2,'a').rot('x',180).at(40.5,14.5,52),box(47,12,2,3,3,57)]
A['ibcgarm']=render(ga,yaw=-24,pitch=20,lines=[('a',[(31.5,14.5,50),(24,-10,9)]),('a',[(40.5,14.5,50),(33.6,-10,9)]),rect(24,-10,9.6,8,9.05,'a')])
# ===== 무그
# 메테오라이트: 상자꼴 몸체, 양쪽 태양전지판, 아래 추력기와 분리 고리
sb=[box(-12,-12,0,24,24,26),tube(9,7.4,3).at(0,0,-3),lathe([(3.4,0),(1.4,3.4)],24,'a').at(0,0,-6.6),tube(5.4,4.2,9).at(2,0,26),box(-10,-9,26,5,5,4)]+[lathe([(1.6,0),(.7,2)],14,'a').at(x,y,-2) for x in (-10,10) for y in (-10,10)]
sl=[]
for s in (-1,1):
    sb+=[limb((s*12,0,14),(s*18,0,14),.8,.8)]
    for j in range(2):
        x0=18+j*21; a,b=sorted((s*x0,s*(x0+20))); sb.append(box(a,-.5,2,b-a,1,24)); sl+=[L('t',(a+(b-a)*i/4,-.55,2),(a+(b-a)*i/4,-.55,26)) for i in range(1,4)]+[L('t',(a,-.55,2+i*4.8),(b,-.55,2+i*4.8)) for i in range(1,5)]
A['ibmgsat']=render(sb,yaw=-24,pitch=16,lines=sl+[fr(-9,3,18,20,-12.05),fr(-6,13,12,7,-12.08)])
# MV-75: 날개 끝 엔진은 그대로 두고 프로펠러만 서는 틸트로터 (뜰 때 모습)
def ov(w,b,t,n=16): return [(w*cos(a),(b+t)/2+(t-b)/2*sin(a)) for a in np.linspace(0,2*pi,n,endpoint=False)]
mv=[loft([(-34,ov(1.2,8.5,11)),(-31,ov(4,5.5,12.6)),(-24,ov(6,3.6,16.4)),(-10,ov(6.6,3,17.4)),(10,ov(6.4,3.4,17)),(24,ov(4,7,16)),(42,ov(1.6,11,14.6))],'',34)]
mv+=[ext([(-7,-40),(5,-40),(7,40),(-7,40)],2).at(0,0,16.6)]
for s in (-1,1):
    y=s*40; mv+=[loft([(-9,[(y+3*cos(a),17+3.4*sin(a)) for a in np.linspace(0,2*pi,14,endpoint=False)]),(12,[(y+2.6*cos(a),17+2.8*sin(a)) for a in np.linspace(0,2*pi,14,endpoint=False)])],'',40),cyl(1.7,10,'a').at(-5,y,20),lathe([(2.4,0),(2,2),(0,3.4)],18).at(-5,y,29.4)]
    for k in range(3): mv.append(box(1.6,-1.3,0,24,2.6,.6).rot('z',25+120*k+(0 if s<0 else 60)).at(-5,y,30))
    mv.append(ext([(34,8),(41,8),(47,24),(42,24)],1).rot('x',90).rot('x',s*-38,(0,0,8)).at(0,s*1.2,3))
A['ibmgmv']=render(mv,yaw=-42,pitch=24,lines=[('',[(-27.6,-4.9,13.4),(-20,-6,13.8),(-20,-5.4,15.4),(-25.6,-4.6,15.2),(-27.6,-4.9,13.4)]),('t',[(-14,-6.75,5.5),(-14,-6.75,14),(-4,-6.8,14),(-4,-6.8,5.5)])])
# 시뮬레이터: 여섯 다리 위의 조종실
B=[(26*cos(radians(a)),26*sin(radians(a)),2) for k in range(3) for a in (120*k-14-90,120*k+14-90)]; T=[(18*cos(radians(a)),18*sin(radians(a)),30) for k in range(3) for a in (120*k+60-12-90,120*k+60+12-90)]
o=(0,0,30); tilt=lambda m: m.rot('y',-7,o); tp=[tuple((np.array(q)-o)@R('y',-7).T+o) for q in T]
hx=[cyl(3.4,2).at(x,y,0) for x,y,_ in B]
for i,j in ((1,0),(2,1),(3,2),(4,3),(5,4),(0,5)):
    a,b=np.array(B[i],float),np.array(tp[j]); m=a+(b-a)*.52; hx+=[limb(tuple(a),tuple(m),1.9,1.9),limb(tuple(m),tuple(b),1,1,'a' if i in (0,1) else '')]
hx+=[tilt(m) for m in [ext(rrect(44,34,10),2.6).at(0,0,30.4),P([(-19,0),(-22,12),(-20,24),(-12,29),(12,29),(20,24),(20,0)],28,-14,'',20).at(0,0,33)]]
rt=lambda q: tuple(R('y',-7)@(np.array(q,float)-o)+o)
A['ibmgsim']=render(hx,yaw=-14,pitch=12,lines=[('',[rt(q) for q in ((4,-14.05,33.5),(4,-14.05,53),(13,-14.05,53),(13,-14.05,33.5))]),('t',[rt((-20,-14.05,45)),rt((3,-14.05,45))])])
# ===== 아우스터
# OS1 맥스: 네모난 받침 홈이 있는 낮은 통, 넓은 창에 촘촘한 줄. 옆에 색 띠
mx=[lathe([(20,0),(21,1),(21,6),(20.2,6.6),(20.2,25),(21,25.6),(21,31),(19.6,32.4),(0,32.4)],56),box(-25,-25,-3.4,50,50,3.4),cyl(2.6,9).rot('y',90).at(19,0,3)]
ml=[('a' if i%4==0 else 't',[(20.3*cos(a),20.3*sin(a),7.6+i*1.02) for a in np.linspace(-pi*1.02,pi*.2,34)]) for i in range(17)]+[('t',[(r*cos(a),r*sin(a),32.45) for r in (7,18)]) for a in np.arange(20)*pi/10]
A['iboumax']=render(mx,yaw=-30,pitch=26,lines=ml+[circ(x,y,.05,1.4,'z',12) for x in (-21,21) for y in (-21,21)])
# L4: 받침 위 칩. 길쭉한 감지기 줄 두 개와 계산 회로
l4=[box(0,0,0,64,44,2),box(8,6,2,48,32,2.2),box(13,10,4.2,8,24,.7,'a')]
A['iboul4']=render(l4,yaw=-34,pitch=40,lines=[L('a',(13,10+i*2,4.95),(21,10+i*2,4.95)) for i in range(1,12)]+[L('a',(17,10,4.95),(17,34,4.95))]+[rect(25,10,12,11,4.25),rect(25,23,12,11,4.25),rect(40,10,12,24,4.25)]+[L('t',(40,10+i*4,4.25),(52,10+i*4,4.25)) for i in range(1,6)]+[L('t',(21,14+i*4,4.25),(25,14+i*4,4.25)) for i in range(5)]+[circ(3+i*5.8,y,2.05,.9,'z',9) for i in range(11) for y in (2.8,41.2)])
# 제미나이: 라이다 기둥 넷이 겹쳐 보는 화물 마당. 사람을 따라간 자취
gm=[box(0,0,-1,96,70,1),box(56,38,0,34,11,12),box(56,52,0,34,11,12),box(10,46,0,16,12,8)]; gl=[]
for x,y in ((4,4),(92,4),(4,66),(92,66)): gm+=[cyl(.9,24).at(x,y,0),cyl(2.6,4,'a').at(x,y,24)]
for x,y,a0 in ((4,4,0),(92,4,90)):
    gl+=[('t',[(x+r*cos(a),y+r*sin(a),.05) for a in np.linspace(radians(a0),radians(a0+90),22)]) for r in (18,32,46)]
gm+=[lathe([(1.8,0),(2.2,3),(1.6,6),(.6,7)],16).at(48,24,0),sph(1.7,'',14).at(48,24,9),lathe([(1.8,0),(2.2,3),(1.6,6),(.6,7)],16).at(38,50,0),sph(1.7,'',14).at(38,50,9)]
bx=lambda x,y,w,d,h:[L('a',(x,y,h),(x+w,y,h),(x+w,y+d,h),(x,y+d,h),(x,y,h)),L('a',(x,y,0),(x,y,h)),L('a',(x+w,y,0),(x+w,y,h)),L('a',(x+w,y+d,0),(x+w,y+d,h))]
A['ibougem']=render(gm,yaw=-28,pitch=36,lines=gl+bx(44.4,20.4,7.2,7.2,12.4)+bx(34.4,46.4,7.2,7.2,12.4)+[('a',[(48,20,.08),(52,14,.08),(62,12,.08),(72,16,.08)])]+[L('t',(56+i*5.6,37.95,0),(56+i*5.6,37.95,12)) for i in range(1,6)])
# ===== 팀켄
# 네 구멍 플랜지 하우징: 비스듬히 본 네모판, 가운데 베어링과 축
fl=[ext(rrect(48,48,7),6),lathe([(19,6),(18,15),(16,17),(12.4,17),(12.4,6)],52),tube(12.2,8.4,13,'a',44).at(0,0,5),cyl(6.6,46).at(0,0,-12),cyl(1.5,3).rot('y',45).at(15,0,14)]+[tube(4,2.2,1.4).at(x,y,6) for x in (-17.5,17.5) for y in (-17.5,17.5)]
A['ibtkhouse']=render([m.rot('x',62) for m in fl],yaw=34,pitch=16)
# 콘 드라이브: 가운데가 잘록한 나사가 톱니바퀴 위를 감싸요
def gearpts(r,n): return [(q*cos(a+d*2*pi/n),q*sin(a+d*2*pi/n)) for k in range(n) for a in [2*pi*k/n] for d,q in ((-.27,r*.9),(-.14,r),(.14,r),(.27,r*.9))]
RW=24; wr=lambda x: 38-(RW**2-x*x)**.5   # 톱니바퀴 둘레를 따라 잘록해져요
prof=[(3.2,-34),(3.2,-15.4)]+[(wr(x)-6.6,x) for x in np.linspace(-15.4,15.4,15)]+[(3.2,15.4),(3.2,34)]
wm=[ext(gearpts(RW,34),9,'',24).rot('x',90).at(0,4.5,0),tube(8,4,13).rot('x',90).at(0,6.5,0),lathe(prof,36,'',50,'x').at(0,0,38)]
hel=[('a',[(x,(wr(x)-6.3)*cos(2*pi*x/4.4),38+(wr(x)-6.3)*sin(2*pi*x/4.4)) for x in np.linspace(-15,15,260)])]
A['ibtkcone']=render(wm,yaw=-30,pitch=18,lines=hel+[circ(13.6*cos(a),-4.55,13.6*sin(a),3,'y',16) for a in np.arange(6)*pi/3])
# 체인과 턱 커플링
ch=[]
for i in range(6):
    x=i*11
    ch+=[cyl(3.3,7).rot('x',90).at(x,3.5,0)]
    w=4.6 if i%2 else 6.2
    if i<5:
        q=[(x+3.6*cos(t),3.6*sin(t)) for t in np.linspace(pi/2,3*pi/2,9)]+[(x+11+3.6*cos(t),3.6*sin(t)) for t in np.linspace(-pi/2,pi/2,9)]
        for s in (-1,1): ch.append(ext(q,1.2).rot('x',90).at(0,s*w+.6))
jaw=lambda x0,s,off: [tube(11,4,12,ax='x').at(x0 if s>0 else x0-12)]+[ext([(r*cos(a),r*sin(a)) for r,rg in ((11,np.linspace(-.42,.42,7)),(5.4,np.linspace(.42,-.42,5))) for a in rg],8).rot('z',120*k+off).rot('y',90).at(x0 if s<0 else x0-8) for k in range(3)]
cp=jaw(-14,-1,0)+jaw(8,1,60)+[ext(gearpts(10.6,6),6,'a',60).rot('y',90).at(-6)]
A['ibtkchain']=render([m.at(28,0,30) for m in cp]+[m.at(0,-6,0) for m in ch],yaw=-32,pitch=22,lines=[circ(i*11,-12.85,0,1.4,'y',12) for i in range(6)])
# 구면 롤러: 배가 부른 통 모양 굴림대가 두 줄, 안쪽 고리가 기울어 있어요
def barrel(c): return lathe([(0,-5),(2.5,-5),(3.3,-2.4),(3.5,0),(3.3,2.4),(2.5,5),(0,5)],18,c,50)
oro=lathe([(29,-10),(33,-10),(33,10),(29,10),(30.6,0),(29,-10)],64)
inn=[lathe([(12,-13),(18.6,-13),(18.6,-11.6),(17,-11),(18.6,-5.5),(19.4,0),(18.6,5.5),(17,11),(18.6,11.6),(18.6,13),(12,13),(12,-13)],56)]
for s_ in (-1,1): inn+=[barrel('a' if s_>0 and k==11 else '').rot('y',-s_*11).at(23.2,0,s_*5.8).rot('z',360*k/15+(12 if s_<0 else 0)) for k in range(15)]
A['ibtkroll']=render([oro]+[m.rot('y',14).at(0,0,33) for m in inn],yaw=16,pitch=24)
# 사이클로이드: 물결 모양 원판이 핀 고리 안에서 비켜 돌아요, 판 구멍에는 나가는 축의 핀
cyc=[]; NP=16
for t in np.linspace(0,2*pi,400,endpoint=False):
    Rr,rr_,ec_=25,2.1,1.15; ps=np.arctan2(sin((1-NP)*t),Rr/(ec_*NP)-cos((1-NP)*t))
    cyc.append((Rr*cos(t)-rr_*cos(t+ps)-ec_*cos(NP*t),-Rr*sin(t)+rr_*sin(t+ps)+ec_*sin(NP*t)))
cy=[tube(33,26.4,10,n=64)]+[cyl(2,10.6,n=16).at(25.4*cos(a),25.4*sin(a),0) for a in np.arange(NP)*2*pi/NP]+[ext(cyc,4,'a',40).at(1.15,0,6)]+[cyl(2.3,7,n=18).at(13*cos(a),13*sin(a),6) for a in np.arange(6)*pi/3]+[tube(5.4,3,7,n=30).at(0,0,6)]
A['ibtkcyc']=render(cy,yaw=20,pitch=48,lines=[circ(1.15+13*cos(a),13*sin(a),10.05,3.6,'z',20) for a in np.arange(6)*pi/3]+[circ(29.8*cos(a),29.8*sin(a),10.05,1.2,'z',12) for a in np.arange(12)*pi/6+pi/16])
MAP={}
