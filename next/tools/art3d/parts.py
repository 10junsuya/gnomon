"""아우스터 · 팀켄 · RBC 베어링스 · 리걸 렉스노드 · 노반타 · 얼라이언트"""
from hlr import *
from famous import limb
from chips import L, rect, fr, sd, fan
from machine import P, motor
A = {}
def rol(r1, r2, h): return lathe([(0,0),(r1,0),(r2,h),(0,h)],16)
# ===== 아우스터
puck=lambda r,h,w0,w1: [lathe([(r-1,0),(r,1),(r,w0)],48),lathe([(r-.6,w0),(r-.6,w1)],48,'a'),lathe([(r,w1),(r,h-1),(r-1,h),(0,h)],48)]
A['ouos1']=render(puck(17,29,8,22)+[box(-21,-21,-4,42,42,4),cyl(2.2,8).rot('y',90).at(16.6,0,3)],yaw=-30,pitch=22,lines=[('t',[(17.02*cos(a),17.02*sin(a),23),(17.02*cos(a),17.02*sin(a),28)]) for a in np.arange(40)*pi/20]+[('a',[(16.6*cos(a),16.6*sin(a),z) for a in np.linspace(-pi,0,20)]) for z in (12,15,18)])
A['oudome']=render([lathe([(15,0),(16,1),(16,12),(14.4,13)],48),lathe([(14.4,13)]+[(14.4*cos(radians(d)),13+14.4*sin(radians(d))) for d in range(10,91,10)],48,'a',40),box(-20,-20,-4,40,40,4)],yaw=-30,pitch=18,lines=[('t',[(16.05*cos(a),16.05*sin(a),2),(16.05*cos(a),16.05*sin(a),11)]) for a in np.arange(36)*pi/18])
A['ouos2']=render(puck(22,38,7,31)+[cyl(18,3).at(0,0,-3)],yaw=-30,pitch=16,lines=[('a',[(21.5*cos(a),21.5*sin(a),z) for a in np.linspace(-pi,0,24)]) for z in (12,16,20,24,28)]+[('t',[(22.02*cos(a),22.02*sin(a),31.6),(22.02*cos(a),22.02*sin(a),36)]) for a in np.arange(48)*pi/24])
df=[ext(rrect(52,26,4),24),box(-23,-14,3,20,1.4,18,'a'),box(2,-14,3,20,1.4,18),box(-30,-4,8,4,12,8),box(26,-4,8,4,12,8)]
A['oudf']=render(df,yaw=30,pitch=20,lines=[fr(-22+i*3,4,2,16,-14.05) for i in range(6)]+[('t',[(12+7*cos(t),-14.05,12+7*sin(t)) for t in np.linspace(0,2*pi,30)])]+[L('t',(-22+i*4,-12,24.05),(-22+i*4,11,24.05)) for i in range(12)])
sc=[ext(rrect(80,16,5),18)]+sum([[tube(6.6,4.6,3).rot('x',90).at(x,-8,9),cyl(4.4,.6,'a').rot('x',90).at(x,-10,9)] for x in (-28,28)],[])+[box(-8,-8,-6,16,16,6),ext(rrect(30,24,4),2).at(0,0,-8)]
A['oucam']=render(sc,yaw=28,pitch=18,lines=[('t',[(1.6*cos(t)+x,-8.05,9+1.6*sin(t)) for t in np.linspace(0,2*pi,12)]) for x in (-4,4)])
ci=[box(0,0,-1,90,70,1),cyl(1.2,34).at(14,14,0),limb((14,14,33),(34,24,34),.9,.9),cyl(2.6,4,'a').at(34,24,29)]
bx=lambda x,y,w,d,h:[L('a',(x,y,h),(x+w,y,h),(x+w,y+d,h),(x,y+d,h),(x,y,h)),L('a',(x,y,0),(x,y,h)),L('a',(x+w,y,0),(x+w,y,h)),L('a',(x,y+d,0),(x,y+d,h))]
A['oucity']=render(ci+[box(44,40,0,14,7,4),box(47,41,4,8,5,3),box(70,22,0,12,6,4),limb((26,52,0),(26,52,6),1,1),limb((60,12,0),(60,12,6),1,1)],yaw=-28,pitch=34,lines=[L('',(0,24,.05),(90,24,.05)),L('',(0,50,.05),(90,50,.05)),L('',(28,0,.05),(28,70,.05)),L('',(62,0,.05),(62,70,.05))]+bx(42,38,18,11,9)+bx(68,20,16,10,7)+bx(23,49,6,6,8)+bx(57,9,6,6,8))
# ===== 팀켄
def cone_rollers(n,r,z0,h,tilt,ra,rb): return [rol(ra,rb,h).rot('y',tilt).at(r,0,z0).rot('z',360/n*k) for k in range(n)]
tb=[lathe([(9,0),(13,0),(14.6,2),(17.4,16),(17.4,18),(9,18),(9,0)],52)]+cone_rollers(18,16.6,2.4,13,12,1.9,2.6)
cup=[lathe([(23,-14),(27,-14),(27,0),(26,0),(22,-14.01),(23,-14)],56).at(0,0,0)]
A['tktaper']=render(tb+[lathe([(28,0),(32,0),(32,13),(25,13),(28,0)],56).at(0,0,-24)],yaw=20,pitch=28)
def ringrow(n,R0,z,r,h,cls=''): return [cyl(r,h,cls,14).at(R0,0,z).rot('z',360/n*k) for k in range(n)]
A['tksphr']=render([m.rot('x',56) for m in [tube(30,25.4,20,n=60),tube(17,11,20,n=52).rot('y',9,(0,0,10))]+[rol(3.2,3.6,7).at(21,0,12).rot('z',360/18*k) for k in range(18)]+[rol(3.6,3.2,7).at(21,0,1.4).rot('z',360/18*k) for k in range(18)]],yaw=0,pitch=12)
sph=lambda r,cls='':lathe([(0,-r)]+[(r*cos(radians(d)),r*sin(radians(d))) for d in range(-75,76,15)]+[(0,r)],18,cls,40)
A['tkball']=render([m.rot('x',58) for m in [tube(30,24.6,13,n=60),tube(17.4,12,13,n=52)]+[sph(3.7,'a' if k==9 else '').at(21,0,6.5).rot('z',360/12*k) for k in range(12)]],yaw=0,pitch=12)
A['tkplain']=render([tube(13,11,26,n=48),tube(19,11,2.4,n=48).at(0,0,26),tube(12,10.6,20,'a',n=44).at(38,0,2),lathe([(5,0),(9,0),(11,6),(9,12),(5,12),(5,0)],40).rot('x',60).at(18,-26,8)],yaw=-24,pitch=26)
lg=[box(0,-5,0,96,10,3),box(0,-3,3,96,6,5)]+[box(24,-13,5,24,26,9),box(58,-13,5,24,26,9,'a')]
A['tklin']=render(lg,yaw=-30,pitch=26,lines=[('t',[(6+i*12+2*cos(t),2*sin(t),8.05) for t in np.linspace(0,2*pi,12)]) for i in range(8)]+[('t',[(x0+dx+1.3*cos(t),dy+1.3*sin(t),14.05) for t in np.linspace(0,2*pi,10)]) for x0 in (24,58) for dx in (5,19) for dy in (-9,9)])
def gear(r,h,n,b=0,cls='',hub=True):
    pt=[]
    for k in range(n):
        a=2*pi*k/n; s=2*pi/n
        for d,q in ((-.27,r*.9),(-.15,r),(.15,r),(.27,r*.9)): pt.append((q*cos(a+d*s),q*sin(a+d*s)))
    p=[ext(pt,h,cls,20)]
    return p
gb=[P([(0,0),(0,26),(8,34),(44,34),(52,26),(52,0)],34,-17),box(-6,-20,0,64,40,3),cyl(6,8).rot('x',90).at(16,-17,17),cyl(2.6,16,'a').rot('x',90).at(16,-24,17),cyl(8,8).rot('x',90).at(38,-17,17),cyl(4.4,16,'a').rot('x',90).at(38,-24,17)]
A['tkgear']=render(gb,yaw=-34,pitch=20,lines=[L('',(0,-17.05,17),(52,-17.05,17)),L('t',(-.05,-17,17),(-.05,17,17))]+[('t',[(x+1*cos(t),-17.06,z+1*sin(t)) for t in np.linspace(0,2*pi,9)]) for x in (4,27,48) for z in (13,21)])
cy=[lathe([(30,0),(30,16),(24,16),(24,2)],56)]+gear(23,5,30,0,'a')+[tube(9,5,8,n=40).at(4,0,4)]+[cyl(2.6,10,n=20).at(15*cos(a),15*sin(a),2) for a in np.arange(6)*pi/3]
A['tkcyclo']=render([m.at(0,0,8) if i==1 else m for i,m in enumerate(cy)],yaw=20,pitch=46,lines=[('t',[(27*cos(a)+1.2*cos(t),27*sin(a)+1.2*sin(t),16.05) for t in np.linspace(0,2*pi,9)]) for a in np.arange(12)*pi/6])
lu=[lathe([(11,0),(11,28),(9,31),(0,32)],44).at(0,0,18),box(-13,-11,0,26,22,18),cyl(3,6).rot('x',90).at(-6,-11,9)]+[box(26+i*7,-4,2,5,8,14,'a' if i==1 else '') for i in range(4)]
A['tklube']=render(lu,yaw=-24,pitch=18,lines=[('',[(-6,-17,9),(0,-22,6),(20,-16,9),(28.5,-4,9)])]+[('t',[(28.5+i*7,0,16),(28.5+i*7,0,24),(34+i*9,4,34)]) for i in range(4)]+[('t',ringz(z,11.05)) for z in (24,40)])
def belt(x1,r1,x2,r2,w):
    b=np.arcsin((r1-r2)/(x2-x1)); a=pi/2-b
    q=[(x1+r1*cos(t),r1*sin(t)) for t in np.linspace(a,2*pi-a,28)]+[(x2+r2*cos(t),r2*sin(t)) for t in np.linspace(-a,a,20)]; return q
bl=[ext(belt(0,17,56,9,8),8,'',20).rot('x',90).at(0,4,0)]
A['tkbelt']=render([ext(belt(0,17.4,56,9.4,8),9,'a',20).rot('x',90).at(0,4.5,0),tube(16,4,13).rot('x',90).at(0,6.5,0),tube(8,3,13).rot('x',90).at(56,6.5,0)]+[P([(6+i*8,-32),(6+i*8,-27),(12.6+i*8,-27),(12.6+i*8,-32)],7,-3) for i in range(6)]+[cyl(1.8,11).rot('x',90).at(5.3+i*8,6,-29.5) for i in range(7)],yaw=-28,pitch=18)
# ===== RBC
re_=[tube(13,8.6,8,n=44).rot('x',90).at(0,4,0),lathe([(4,-5.4),(6.6,-5.4),(8.4,-2.6),(8.8,0),(8.4,2.6),(6.6,5.4),(4,5.4),(4,-5.4)],40,'a').rot('x',80),lathe([(5.4,0),(5,6),(5,34)],30).rot('y',90).at(11.6,0,0)]
A['rbrod']=render(re_,yaw=-24,pitch=22,lines=[('t',ringx(20+i*2,5.05)) for i in range(13)])
A['rbsph']=render([m.rot('x',50) for m in [lathe([(20.6,-7),(26,-7),(26,7),(20.6,7),(20.6,-7)],56),lathe([(12,-11),(16.4,-11),(20,-6),(21,0),(20,6),(16.4,11),(12,11),(12,-11)],52,'a').rot('x',-16)]],yaw=-18,pitch=14)
ndl=[lathe([(20,0),(24,1),(24,19),(20,20),(18,20),(18,0),(20,0)],56),tube(14,9,24,n=44).at(0,0,-2)]+[cyl(1.7,17,'a' if k%6==0 else '',12).at(16,0,1.6).rot('z',360/26*k) for k in range(26)]
A['rbneed']=render([m.rot('y',50) for m in ndl]+[lathe([(6,0),(6,30)],30).rot('y',50).at(-24,0,-20)],yaw=-26,pitch=16)
A['rbthin']=render([tube(38,36.4,5,n=72),tube(33,31.4,5,n=70)]+[sph(1.8,'a' if k%7==0 else '').at(34.7,0,2.5).rot('z',360/28*k) for k in range(28)],yaw=0,pitch=34)
mb=[P([(-30,0),(-30,6),(-18,8),(-15,18)]+[(17*cos(a),19+17*sin(a)) for a in np.linspace(pi*.95,pi*.05,14)]+[(15,18),(18,8),(30,6),(30,0)],16,-8),tube(12,7.4,20).rot('x',90).at(0,10,19),cyl(7,38,'a').rot('x',90).at(0,24,19),cyl(1.6,4).at(0,0,36)]
A['rbmount']=render(mb,yaw=-32,pitch=20,lines=[('t',[(sx*24+2.4*cos(t),1.8*sin(t),6.9) for t in np.linspace(0,2*pi,12)]) for sx in (-1,1)])
ta=[P([(-16,0),(-19,14),(-15,28),(0,34),(34,30),(38,20),(34,8),(0,-3)],20,-10,'',24),tube(10,6.4,24).rot('x',90).at(0,12,15),cyl(3.2,16,'a').rot('x',90).at(28,-10,19),limb((-10,0,0),(-14,0,-26),1.6,1.6),tube(11,3,7).rot('x',90).at(28,-18,19)]
A['rbtorque']=render(ta,yaw=-32,pitch=18,lines=[('t',[(x+1.2*cos(t),-10.05,z+1.2*sin(t)) for t in np.linspace(0,2*pi,9)]) for x,z in ((-14,8),(-14,22),(10,29),(10,1),(34,14))])
# ===== 리걸 렉스노드
cb=[box(0,-14,12,96,28,2.4),box(0,-15,8,96,1.6,8),box(0,13.4,8,96,1.6,8)]+[cyl(2.4,28).rot('x',-90).at(x,-14,10) for x in (0,96)]+[box(x,y,-12,2.4,2.4,20) for x in (10,84) for y in (-14,11.6)]+[box(12+i*24,-7,14.4,14,14,10,'a' if i==1 else '') for i in range(4)]+[m.sc(.5,.5,.5).rot('z',90).at(88,-34,6) for m in motor(34,10,11,8,box_=False)]
A['rrconv']=render(cb,yaw=-30,pitch=24,lines=[L('t',(i*4,-14,14.45),(i*4,14,14.45)) for i in range(1,24)])
sj=motor(26,9,11,8)+[box(-46,-12,-14,14,26,34),box(-47,-9,-2,1,20,8,'a')]
A['rrservo']=render(sj,yaw=-38,pitch=20,lines=[('',[(-32,2,-10),(-26,0,-16),(8,-2,-14),(12,0,14)])]+[sd(-10+i*4,8,2.6,8,-46.05) for i in range(6)])
ep=[box(0,0,0,92,24,28),box(4,2,28,20,20,5),box(28,2,28,20,20,5),box(66,4,28,18,16,8)]
f1,l1=fan(14,12,33,8,8); f2,l2=fan(38,12,33,8,8)
A['rrepod']=render(ep+f1+f2,yaw=-30,pitch=26,lines=l1+l2+[fr(3+i*14.6,2,13,24,-.05,'a' if i==2 else 't') for i in range(6)]+[('t',[(14+i*14.6,-.06,12),(14+i*14.6,-.06,16)]) for i in range(6)]+[sd(4,4,16,20,-.05)]+[L('t',(-.06,4,6+i*3),(-.06,20,6+i*3)) for i in range(6)])
cu=[lathe([(4,0),(13,0),(13,6),(8,8),(8,18),(4,18)],44,ax='x').rot('y',180).at(-4),lathe([(4,0),(13,0),(13,6),(8,8),(8,18),(4,18)],44,ax='x').at(4),lathe([(6,-4),(12.4,-4),(12.4,4),(6,4)],44,'a',ax='x'),cyl(4,18,ax='x').at(22),cyl(4,18,ax='x').at(-40)]
A['rrcoup']=render(cu,yaw=-32,pitch=20,lines=[('t',[(10.05,10.4*cos(a)+1.3*cos(t),10.4*sin(a)+1.3*sin(t)) for t in np.linspace(0,2*pi,9)]) for a in np.arange(8)*pi/4])
gm=[P([(0,0),(0,24),(6,30),(26,30),(30,24),(30,0)],22,-11),box(-3,-14,-2,36,28,2),cyl(4.4,16,'a').rot('x',90).at(14,-10,13),tube(9,4.6,3).rot('x',90).at(14,-10,13)]+[cyl(10.4,30,ax='x').at(33,0,16),lathe([(10.4,0),(10.4,5),(8,7)],40,ax='x').at(63,0,16),lathe([(6,0),(10.4,3)],40,ax='x').at(30,0,16),box(42,-5,26,14,10,6)]
A['rrgear']=render(gm,yaw=-32,pitch=20,lines=[('t',[(34+0*t,10.45*cos(a),16+10.45*sin(a)) if j==0 else (62,10.45*cos(a),16+10.45*sin(a)) for j,t in enumerate((0,1))]) for a in np.arange(30)*2*pi/30])
bw=[lathe([(16,0),(16,2)],48).rot('x',90).at(0,-10,18)]
vol=[(r*cos(a),18+r*sin(a)) for a,r in [(t,14+5*(t/(2*pi))) for t in np.linspace(0,2*pi*.98,40)]]
A['rrblow']=render([P(vol+[(30,18.0),(30,4)][:0]+[],22,-11,'',20),box(12,-11,20,18,22,17),tube(11,9.6,2).rot('x',90).at(0,-11,18),cyl(4,3,'a').rot('x',90).at(0,-11,18),box(-14,-11,-2,28,22,3)],yaw=-30,pitch=18,lines=[('t',[(9.4*q*cos(a+q*.6),-11.6,18+9.4*q*sin(a+q*.6)) for q in (.45,.7,.98)]) for a in np.arange(16)*2*pi/16])
hv=[lathe([(9,0),(13,2),(13,24),(9,26)],44),cyl(5,4).at(0,0,26),cyl(1.8,18,'a').at(0,0,30),box(10,-5,6,6,10,14)]+[P([(-1,-8),(1,-8),(1,0),(-1,0)],2,12).rot('z',90*k+45).at(0,0,24) for k in range(0)]
A['rrhvac']=render(hv+[tube(16,13,1.2).at(0,0,20)]+[ext([(3,-3),(26,-9),(28,3),(3,3)],.8).rot('x',18).at(0,0,46).rot('z',120*k) for k in range(3)]+[cyl(3.4,5).at(0,0,43)],yaw=20,pitch=24,lines=[('t',[(13.05*cos(a),13.05*sin(a),4),(13.05*cos(a),13.05*sin(a),19)]) for a in np.arange(30)*pi/15])
# ===== 노반타
sh=[box(0,-14,0,40,28,34),cyl(4,6,ax='x').at(-6,0,17),tube(11,8,5).at(20,0,-5),cyl(7.8,.6,'a').at(20,0,-3.4)]
A['nvtscan']=render(sh+[box(-14,-26,-46,68,52,3)],yaw=-34,pitch=18,lines=[('a',[(-34,0,17),(-6,0,17)])]+[('a',[(20,0,-5),(x,y,-42.95)]) for x,y in ((6,-12),(34,12))]+[('a',[(6+28*u,-12+24*u+6*sin(u*18),-42.9) for u in np.linspace(0,1,40)])]+[L('t',(4+i*4,-14.05,4),(4+i*4,-14.05,30)) for i in range(9)])
ls=[box(0,-12,0,74,24,16),tube(4,2.4,5,ax='x').at(74,0,9),box(-8,-9,3,8,18,10)]
A['nvtlaser']=render(ls,yaw=30,pitch=22,lines=[('a',[(79,0,9),(110,0,9)])]+[L('t',(4+i*3.4,-12.05,2),(4+i*3.4,-12.05,14)) for i in range(20)]+[L('t',(6,-8+i*4,16.05),(68,-8+i*4,16.05)) for i in range(5)])
fm=[tube(24,15,12,n=60),tube(14,9,14,'a',n=48).at(0,0,-1),tube(20,8,1.4,n=56).at(0,0,30),tube(18,10,.8,'',n=56).at(0,0,34)]
A['nvtmotor']=render(fm,yaw=0,pitch=34,lines=[('t',[(15.2*cos(a),15.2*sin(a),12.05),(20.6*cos(a),20.6*sin(a),12.05)]) for a in np.arange(24)*pi/12]+[('t',[(15*cos(a),15*sin(a),34.85),(17.6*cos(a),17.6*sin(a),34.85)]) for a in np.arange(72)*pi/36])
tc=[cyl(15,8).at(0,0,26),cyl(11,10).at(0,0,34),cyl(15,8,'a').at(0,0,10),box(-20,-5,11,6,10,6),box(-20,-5,27,6,10,6),cyl(9,4).at(0,0,6),box(-14,-6,0,28,12,6),box(-13,-4,-14,5,8,14),box(8,-4,-14,5,8,14)]
A['nvttool']=render(tc,yaw=-28,pitch=16,lines=[('t',[(x,y,18),(x,y,26)]) for x,y in ((-14.8,0),(14.8,0),(0,-14.8))]+[('t',[(15.05*cos(a),15.05*sin(a),13),(15.05*cos(a),15.05*sin(a),15)]) for a in np.arange(20)*pi/10])
sn=[lathe([(9,0),(9,34),(13,34),(13,38),(9,38),(9,52),(7,56),(3,58)],48),cyl(1.4,14,'a').at(0,0,-14),lathe([(1.4,0),(4,3),(4,6)],24).at(0,0,-6),cyl(2,6).rot('x',90).at(0,-9,46)]
A['nvtspin']=render([m.rot('y',180).at(0,0,58) for m in sn]+[box(-24,-18,-6,48,36,3)],yaw=-24,pitch=16,lines=[('t',[(-20+i*5+.9*cos(t),-14+j*5+.9*sin(t),-2.95) for t in np.linspace(0,2*pi,8)]) for i in range(9) for j in range(6) if abs(-20+i*5)>5 or j<2])
ins=[rbox(54,34,26,3),cyl(3.4,3,'a').rot('x',90).at(17,-17,8),cyl(2.4,4).rot('x',90).at(6,-17,8)]
A['nvtins']=render(ins,yaw=28,pitch=20,lines=[fr(-23,11,24,11,-17.05),fr(4,14,18,8,-17.05),L('t',(-20,-17.06,17),(-6,-17.06,17)),('a',[(-20,-17.06,13.6),(-16,-17.06,15),(-12,-17.06,13.6),(-8,-17.06,15),(-3,-17.06,13.6)]),('',[(6,-21,8),(6,-27,2),(16,-33,-2),(34,-34,0),(42,-30,8)])]+[('t',[(-22+i*4,-17.06,4),(-20+i*4,-17.06,4)]) for i in range(4)])
rf=[rbox(30,22,10,3),box(-7,-12.4,2.6,14,1.4,5,'a'),ext(rrect(44,34,3),2).at(46,0,0),box(38,-6,2,16,12,1)]
A['nvtrfid']=render(rf,yaw=-28,pitch=30,lines=[('t',[(46+x*q,y*q,2.05) for x,y in rrect(38,28,2)+[rrect(38,28,2)[0]]]) for q in (1,.84,.68)]+[('',[(15,0,4),(20,0,2),(24.4,0,1)])])
# ===== 얼라이언트
fr_=[tube(26,17,14,n=64),tube(15.6,9,16,'a',n=52).at(0,0,20)]
A['alframe']=render(fr_,yaw=0,pitch=32,lines=[('t',[(17*cos(a),17*sin(a),14.05),(22*cos(a),22*sin(a),14.05)]) for a in np.arange(18)*pi/9]+[('t',[(15.65*cos(a),15.65*sin(a),20),(15.65*cos(a),15.65*sin(a),36)]) for a in np.arange(20)*pi/10])
cl=[cyl(8,30,ax='x'),lathe([(8,0),(7,2),(3,2)],36,ax='x').at(30),cyl(1.2,12,'a',ax='x').at(32),cyl(10.6,14,ax='x').at(-14),box(-18,-6,-6,4,12,12)]
A['alcore']=render(cl,yaw=-34,pitch=22,lines=[('t',ringx(x,8.05)) for x in (3,27)]+[('',[(-18,-3,2),(-26,-4,0),(-34,-2,-6)]),('',[(-18,2,2),(-27,2,1),(-36,4,-4)])])
sd_=[box(0,0,0,20,44,52),box(3,-2,30,14,2,16)]+[box(3,-3,3+i*6,14,3,4.4,'a' if i==0 else '') for i in range(4)]
A['aldrive']=render(sd_,yaw=34,pitch=18,lines=[sd(4,4+i*4,36,1.6,20.05) for i in range(12)]+[fr(5,36,10,7,-2.05)])
en=[lathe([(4,0),(15,0),(15,14),(13,16),(4,16)],48),cyl(3.6,14,'a').at(0,0,-14),box(13,-4,3,6,8,8),tube(17,4.4,.8,n=64).at(0,0,30)]
A['alenc']=render(en,yaw=-24,pitch=26,lines=[('t',[(13.4*cos(a),13.4*sin(a),30.85),(16.4*cos(a),16.4*sin(a),30.85)]) for a in np.arange(60)*pi/30]+[('t',[(9.6*cos(a),9.6*sin(a),30.85),(12.2*cos(a),12.2*sin(a),30.85)]) for a in np.arange(15)*2*pi/15])
hf=[box(0,0,0,44,26,66)]+[box(56,2,0,30,22,3)]+[ext(rrect(8,16,3),26).at(61+i*10,13,5) for i in range(3)]+[box(56,4,3,30,18,2.4),box(56,4,31,30,18,2.4)]
A['alfilt']=render(hf,yaw=-28,pitch=16,lines=[fr(3,3,38,60,-.05),fr(8,46,14,9,-.06,'a')]+[L('t',(8+i*0,-.06,8+i*3),(36,-.06,8+i*3)) for i in range(7)]+[('t',[(57+i*10,4.95,8+j*3),(65+i*10,4.95,8+j*3)]) for i in range(3) for j in range(8)])
stg=[cyl(11,28,ax='x'),box(6,-9,9,16,18,9),box(28,-13,-13,18,26,26),cyl(4,40,'a').rot('x',90).at(37,24,0),cyl(2,16).rot('x',90).at(37,-13,0)]
A['alsteer']=render(stg,yaw=-34,pitch=20,lines=[('t',ringx(x,11.05)) for x in (3,25)]+[('t',[(37+9*cos(t),-13.05,9*sin(t)) for t in np.linspace(0,2*pi,30)])])
MAP={}
