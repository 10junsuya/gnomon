"""테슬라 · TSMC (모자란 것) · 마이크론 · 브로드컴"""
from hlr import *
from famous import car, pane, limb
from chips import L, rect, fr, sd, hbm, wafer, fab, ground, rack
A = {}
circ = lambda x,y,z,r,ax='z',n=24,c='t': (c,[(x+r*cos(t),y+r*sin(t),z) if ax=='z' else (x+r*cos(t),y,z+r*sin(t)) if ax=='y' else (x,y+r*cos(t),z+r*sin(t)) for t in np.linspace(0,2*pi,n)])
def curve(c, f, n=30, a=0, b=1): return (c,[f(u) for u in np.linspace(a,b,n)])
def grid(x,y,w,d,nx,ny,z,c='t'): return [L(c,(x+w*i/nx,y,z),(x+w*i/nx,y+d,z)) for i in range(nx+1)]+[L(c,(x,y+d*j/ny,z),(x+w,y+d*j/ny,z)) for j in range(ny+1)]
# ===== 테슬라
st=[(0,6.4,3.2,6.4,7,4.4),(2,9.2,2.4,8.6,9.2,6.6),(12,10,2,10.6,11.4,7),(22,9.8,2,10.8,12,6.6),(32,9.4,2,11,17.6,5.2),(38,9.6,2,11.6,17.8,5),(50,10.2,2.2,12.6,14.6,5.4),(57,9.4,3,12.8,13.6,6.6),(59,8.6,4.6,12,12.8,6.4)]
p,S=car(st,(11.5,47),5.3,9.6)
A['bbroadster']=render(p,yaw=-34,pitch=17,lines=[('a',[(.2,-6.2,5.6),(.2,6.2,5.6)]),pane(S,3,4,.2,.9),pane(S,4,5),pane(S,5,6,.15,.75),('',flat([(22.5,-6,12.2),(31.6,-4.8,17.6),(31.6,4.8,17.6),(22.5,6,12.2)],(-.3,0,.2))),('t',[(23,-10.1,10.8),(24,-10.1,3),(37,-10.1,3),(39,-10.1,11.4)]),('a',[(1.4,-8.6,8),(6,-9.6,9.4)]),L('t',(40,-10.2,7),(45,-10.4,9.6)),L('t',(40,-10.2,5.4),(44,-10.4,7.4))])
ph=[ext(rrect(38,76,5),2.4).rot('x',90).at(0,0,38)]
A['bbrobotaxi']=render(ph+[box(-7,-3.2,22,14,1,6,''),box(-4,-3.2,28,8,1,3.4)]+[cyl(1.8,1.2,n=20).rot('x',90).at(x,-3.2,22) for x in (-4,4)],yaw=-24,pitch=12,lines=[(c,[(x,-2.45,z+38) for x,z in rrect(34,70,3.6)+[rrect(34,70,3.6)[0]]]) for c in('',)]+[L('t',(-17,-2.5,z),(17,-2.5,z+d)) for z,d in ((56,5),(44,3),(34,4))]+[L('t',(x,-2.5,10),(x+d,-2.5,73)) for x,d in ((-9,2),(8,-3))]+[('a',[(-12,-2.6,66),(-8.0,-2.6,67),(-8.6,-2.6,45.4),(6.4,-2.6,47),(6.9,-2.6,36.4),(3,-2.6,35.8),(2,-2.6,32)]),circ(-12,-2.7,66,2,'y',16,'a'),fr(-13,6,26,8,-2.5,'')])
st=[(0,7,4,9,9.6,5),(2,9.2,3,11,11.6,7),(16,10,2.6,12.6,13.6,7.4),(28,10,2.6,13.2,21.4,6.6),(40,10,2.6,13.8,21.8,6.4),(56,9.6,3,14.6,16,6.4),(60,8.4,5,12.6,13.6,6)]
p,S=car(st,(12,48))
def cone(x,y,z,a,h,r,c='t'): a=radians(a);h=radians(h); return (c,[(x,y,z)]+[(x+r*cos(a+t),y+r*sin(a+t),z*0+.1) for t in np.linspace(-h,h,14)]+[(x,y,z)])
A['bbfsd']=render(p,yaw=-32,pitch=38,lines=[pane(S,2,3,.2),pane(S,3,4),pane(S,4,5,.1,.8),('',flat([(16.6,-6.6,14),(27.6,-6,21.4),(27.6,6,21.4),(16.6,6.6,14)],(-.3,0,.2))),cone(27,0,21.6,180,14,78,'a'),cone(27,0,21.6,180,34,48),cone(34,-10,13,215,24,40),cone(34,10,13,145,24,40),cone(8,-9.6,10,325,20,44),cone(8,9.6,10,35,20,44),cone(60,0,13,0,34,34)])
bd=[box(0,0,0,84,54,1.6),box(14,18,1.6,20,20,2.2,'a'),box(48,18,1.6,20,20,2.2,'a')]+[box(x+dx,y,1.6,7,9,1.4) for x in(14,48) for dx in(1,12) for y in(6,41)]+[box(4+i*16,-3,1,12,6,6) for i in range(5)]+[box(72,20+j*8,1.6,8,5,3) for j in range(3)]+[cyl(1.8,3.4,n=18).at(5,14+j*7,1.6) for j in range(4)]
A['bbai5']=render(bd,yaw=-30,pitch=40,lines=[rect(18,22,12,12,3.85),rect(52,22,12,12,3.85)]+[L('t',(35,20+i*3.2,1.65),(47,20+i*3.2,1.65)) for i in range(6)]+[circ(3,51,1.65,1.4),circ(81,51,1.65,1.4)])
pw=[box(-10,10,-4,96,2,74),ext(rrect(30,44,2.4),7.6).rot('x',90).at(24,10,34),ext(rrect(30,44,2.4),7.6).rot('x',90).at(58,10,34),box(2.5,3,24,0.1,.1,.1)]
A['bbpowerwall']=render(pw+[box(-6,6,30,11,4,18,'')],yaw=-28,pitch=16,lines=[L('a',(24,2.3,16),(24,2.3,52)),L('a',(58,2.3,16),(58,2.3,52)),('',[(-.5,8,30),(-.5,8,4),(24,8,4),(24,8,12)]),('',[(24,8,4),(58,8,4),(58,8,12)]),('',[(-.5,8,48),(-.5,8,69)]),fr(-4,33,7,9,5.9)]+[L('t',(-10,9.95,z),(86,9.95,z)) for z in (8,22,36,50,64)])
def post(x): return [box(x-7,-4,0,14,9,2),box(x-6,-2,2,3,5,56),box(x+3,-2,2,3,5,56),box(x-6,-2,58,12,5,3),box(x-3,-1,26,6,3,9)]
ch=post(0)+post(40)+[limb((x+1,-3.4,29),(x-1.4,-8.4,31.6),1.5,1.1,'a') for x in(0,40)]+[box(72,2,0,22,18,44)]
A['bbcharger']=render(ch,yaw=-28,pitch=16,lines=[('',[(x+4.6,-2.2,57),(x+7.4,-3.4,57),(x+10.4,-4,52),(x+12,-4.6,42),(x+12.2,-5.4,28),(x+10.6,-6.4,15),(x+7,-7.2,9),(x+3,-7.6,10),(x,-8,17),(x-1.4,-8.4,27),(x-1.4,-8.4,31)]) for x in(0,40)]+[rect(-18,-36,40,46,0),rect(22,-36,40,46,0)]+[fr(74,5+i*4.4,18,2.8,1.95) for i in range(8)])
o=R('x',28); T=lambda q:[tuple(o@np.array(v,float)) for v in q]
rf=[box(0,0,0,100,62,2).rot('x',28)]+[box(6+i*22.4,5+j*27,2,21,25.6,1.4,'a' if (i,j)==(1,1) else '').rot('x',28) for i in range(4) for j in range(2)]+[box(4,6,-30,92,48,30)]
A['bbsolar']=render(rf,yaw=-32,pitch=30,lines=[('t',T([(6+i*22.4+21*k/4,5+j*27,3.45),(6+i*22.4+21*k/4,30.6+j*27,3.45)])) for i in range(4) for j in range(2) for k in (1,2,3)]+[('t',T([(6+i*22.4,5+j*27+25.6*k/5,3.45),(27+i*22.4,5+j*27+25.6*k/5,3.45)])) for i in range(4) for j in range(2) for k in range(1,5)]+[fr(14,-24,14,15,5.95),fr(66,-30,12,22,5.95)])
cl=[cyl(12,41,n=44).at(x,y,0) for x,y in((0,0),(26,0),(13,23),(39,23))]+[cyl(4.4,1.6).at(x,y,41) for x,y in((26,0),(13,23),(39,23))]+[tube(12,11.2,41,n=44).at(-30,-4,0),cyl(10.6,46,n=40).at(-30,-4,2)]
A['bbcell']=render(cl[1:],yaw=-20,pitch=30,lines=[curve('a',lambda u:(-30+(2+8.4*u)*cos(u*11*pi),-4+(2+8.4*u)*sin(u*11*pi),48.05),150)]+[circ(x,y,41.05,9.6) for x,y in((26,0),(13,23),(39,23))])
gf=[box(0,0,0,130,44,13),box(16,6,13,30,30,3),box(60,6,13,58,30,3,'a'),box(-22,8,0,22,28,9),box(118,-14,0,20,14,9)]
A['bbgiga']=render(gf,yaw=-28,pitch=28,lines=[L('t',(i*10,-.05,0),(i*10,-.05,13)) for i in range(1,13)]+[fr(6+i*9,0,5,4.6,-.06) for i in range(12)]+[rect(18+i*7,9,4.6,24,16.05) for i in range(4)]+[rect(62+i*7,9,4.6,24,16.05) for i in range(8)]+ground(-34,-34,186,92)+[rect(4+i*7,-28,5,9,.05) for i in range(14)])
# ===== TSMC
fn=[box(-8,-26,-6,62,64,6)]+[box(4+i*14,-22,0,3.4,56,15) for i in range(3)]+[box(-2,-2,0,50,13,21,'a')]
A['bbfinfet']=render(fn+[box(1+i*14,-24,0,9.4,10,17) for i in range(3)],yaw=-36,pitch=26,lines=[L('t',(-8,-26.05,-2),(54,-26.05,-2))])
w=cyl(40,2.2,n=72); dies=[]; q=[]
for i in range(-2,2):
    for j in range(-2,2): dies.append(box(i*11+.8,j*13+1,2.2,9.4,11,1.4,'a' if (i,j)==(0,0) else ''))
for j in range(-3,3): dies+=hbm(-31.5,j*8.4+1,2.2,7,6.6,2,1.7)+hbm(24.5,j*8.4+1,2.2,7,6.6,2,1.7)
A['bbsow']=render([w]+dies,yaw=-28,pitch=38,lines=[L('t',(i*11-.6,-34,2.25),(i*11-.6,34,2.25)) for i in(-2,-1,0,1,2)])
cp=[box(0,0,0,86,56,2.4),box(10,10,2.4,40,36,3),box(16,15,5.4,26,26,3,'a'),box(50,14,2.4,16,28,5)]
A['bbcoupe']=render(cp,yaw=-34,pitch=32,lines=[curve('',lambda u,k=k:(66+34*u,17+k*3.2+0*u,5.6-7*u*u),14) for k in range(8)]+[curve('t',lambda u,k=k:(43+7*u,18+k*4,5.45),3) for k in range(6)]+[circ(20+i*4.6,20+j*5,8.45,1) for i in range(5) for j in range(4)]+[circ(4+i*6,-.05,-1,1,'y',9) for i in range(14)])
ss=[box(0,0,0,70,54,5),box(0,0,6,70,54,2.4),box(6,6,8.4,48,42,.8,'a')]+[lathe([(0,2.6),(2.4,1.7),(3.3,0)],12).at(10.4+i*7.2,10.4+j*8.2,9.2) for i in range(7) for j in range(5)]
A['bbspecial']=render(ss,yaw=-32,pitch=34,lines=[L('t',(2+i*3,-.05,5),(2+i*3,-.05,6)) for i in range(23)]+[rect(58,8+j*5,8,2.6,8.45) for j in range(8)])
fo=[box(0,0,0,40,2,34),box(0,34,0,40,2,34),box(0,0,34,40,36,2),box(0,0,-2,40,36,2),box(13,11,36,14,14,4,'a')]
A['bbfoup']=render(fo+[cyl(15,.5,n=40).at(17,18,2+i*2.6) for i in range(12)],yaw=62,pitch=16,lines=[('t',[(0,2,z),(0,3.4,z)]) for z in range(3,33,3)]+[('t',[(8,-.05,8),(32,-.05,8),(32,-.05,26),(8,-.05,26),(8,-.05,8)])])
tw=[box(-6,-2,54,132,2,2),box(-6,8,54,132,2,2)]
for i in range(4): tw+=[box(i*31,-6,0,26,24,30),box(i*31+4,-14,0,8,8,11),box(i*31+15,-14,0,8,8,11)]
for x in(18,80): tw+=[box(x,-3,45,14,13,8),box(x+1.5,-1.5,32 if x==80 else 36,11,10,9,'a')]
A['bbtaiwan']=render(tw,yaw=-26,pitch=18,lines=[fr(i*31+3,14,20,12,-6.05) for i in range(4)]+[L('',(x+d,3,45),(x+d,3,41 if x==80 else 45)) for x in(18,80) for d in(3,11)]+[L('t',(i*31+13,-6.05,2),(i*31+13,-6.05,12)) for i in range(4)])
# ===== 마이크론
hb=[box(-12,-10,-5,78,62,2.4),box(-6,-5,-2.6,66,52,1.2),box(0,0,0,50,42,2.4,'a')]+[box(2,1.6,3+i*2.3,46,38.8,1.7) for i in range(12)]
A['bbhbm']=render(hb,yaw=-32,pitch=22,lines=[L('t',(5+i*5,1.55,3),(5+i*5,1.55,30.2)) for i in range(9)]+[L('t',(2,3+i*4.4,30.15) ,(48,3+i*4.4,30.15)) for i in range(9)][:0]+[rect(6+i*10.4,5+j*8.4,8,6,30.1) for i in range(4) for j in range(4)]+[circ(1.8+i*3.6,-.05,-.7,.8,'y',8) for i in range(14)])
ex=[box(0,0,0,54,44,3,'a')]+[box(3,3,16+i*2.4,48,38,1.8) for i in range(4)]+[box(3,3,33+i*2.4,48,38,1.8) for i in range(4)]
A['bbhbm4e']=render(ex,yaw=-34,pitch=22,lines=[rect(5+i*11.4,5+j*11.6,9.4,9.4,3.05) for i in range(4) for j in range(3)]+[L('t',(x,y,3),(x,y,16)) for x in(3,51) for y in(3,)]+[L('t',(x,3,25),(x,3,33)) for x in(3,51)]+[circ(8+i*4.8,8+j*5.4,42.05,.7,'z',8) for i in range(9) for j in range(6)])
so=[box(0,0,0,90,15,1.4)]+[box(6+i*20.6,1.8,1.4,16,11.4,1.4,'a' if i==1 else '') for i in range(4)]+[tube(2.2,1.3,.6,n=20).at(x,7.5,1.4) for x in(3,87)]+[box(8,2,-8,74,11,2.4)]
A['bbsocamm']=render(so,yaw=-32,pitch=34,lines=[circ(10+i*2.4,4+j*2.4,-5.55,.6,'z',7) for i in range(30) for j in range(4)]+[rect(9+i*20.6,4,10,7,2.85) for i in range(4)]+[L('t',(3,7.5,-7),(3,7.5,0)),L('t',(87,7.5,-7),(87,7.5,0))]+[rect(23.4+i*20.6,3+j*3,1.6,1.4,1.45) for i in range(3) for j in range(3)])
rd=[box(0,0,3,133,1.4,29)]+[box(3.4+i*11.6+(11 if i>4 else 0),-1.6,15,9.4,1.6,13) for i in range(10)]+[box(3.4+i*11.6+(11 if i>4 else 0),1.4,15,9.4,1.6,13) for i in range(10)]+[box(61,-1.5,17,9.4,1.5,8,'a'),box(63,-1.2,7,5,1.2,5)]+[box(0,0,0,64,1.4,3),box(67,0,0,66,1.4,3)]
A['bbrdimm']=render(rd,yaw=-24,pitch=20,lines=[L('t',(2+i*2,-.05,.2),(2+i*2,-.05,3)) for i in range(31)]+[L('t',(69+i*2,-.05,.2),(69+i*2,-.05,3)) for i in range(31)]+[fr(5+i*9,8,3,2,-.05) for i in range(6)]+[fr(76+i*9,8,3,2,-.05) for i in range(6)])
lp=[ext([(0,0),(76,0),(76,26),(34,26),(34,54),(0,54)],1.4),box(6,6,1.4,20,18,2),box(6,6,14,20,18,1.8,'a'),box(40,6,1.4,12,14,1.6),box(57,6,1.4,14,14,1.6),box(6,32,1.4,22,16,2.2)]
A['bblpddr']=render(lp,yaw=-34,pitch=32,lines=[L('t',(x,y,3.4),(x,y,14)) for x,y in((6,6),(26,6),(26,24))]+[circ(8.6+i*3,8+j*2.9,3.45,.8,'z',8) for i in range(6) for j in range(6)]+[rect(9,9,14,12,15.85)]+[circ(x,y,1.45,1.6) for x,y in((31,50),(73,23))])
gd=[box(0,0,0,92,70,1.6),box(30,20,1.6,32,32,1.6),box(36,26,3.2,20,20,1.2)]+[box(x,y,1.6,w_,d_,1.4,'a') for x,y,w_,d_ in [(16,20+k*11.4,9,10) for k in range(3)]+[(67,20+k*11.4,9,10) for k in range(3)]+[(31+k*11,6,10,9) for k in range(3)]+[(31+k*11,57,10,9) for k in range(3)]]+[box(4,6+i*8,1.6,6,6,4) for i in range(7)]+[box(82,6+i*8,1.6,6,6,4) for i in range(7)]
A['bbgddr']=render(gd,yaw=-32,pitch=42,lines=[L('t',(25.4,22+i*3,1.65),(30,22+i*3,1.65)) for i in range(10)]+[L('t',(62,22+i*3,1.65),(67,22+i*3,1.65)) for i in range(10)]+[L('t',(33+i*3,15.4,1.65),(33+i*3,20,1.65)) for i in range(10)]+[L('t',(33+i*3,52,1.65),(33+i*3,57,1.65)) for i in range(10)])
e1=[box(0,0,0,112,32,7)]+[box(5,2+i*3,7,94,1,7) for i in range(10)]+[box(112,6,2,7,20,1.2),box(-3,-1,-1,3,34,16),box(-9,11,3,6,10,8,'a')]
A['bbgen6']=render(e1,yaw=-30,pitch=30,lines=[L('t',(113,7+i*1.5,3.25),(118.6,7+i*1.5,3.25)) for i in range(13)]+[sd(3+i*4,1,2.2,10,-3.05) for i in range(2)]+[sd(24+i*4,1,2.2,10,-3.05) for i in range(2)]+[fr(8,1.6,60,3.6,-.05)])
io=[box(0,0,0,100,2,11),box(0,68,0,100,2,11),box(0,2,0,2,66,11),box(98,2,0,2,66,11),box(2,2,0,96,66,2)]+[box(8+i*14.4,7+j*14.6,2,12.4,12.4,2.6,'' ) for i in range(6) for j in range(4) if not(i==5 and j in(1,2))]+[box(80,24,2,13,20,2.4,'a')]+[box(0,0,30,100,70,2.4)]
A['bbion']=render(io,yaw=-32,pitch=34,lines=[L('t',(x,y,11),(x,y,30)) for x,y in((0,0),(100,0),(100,70))]+[rect(8,8,60,34,32.45)]+[fr(74,3,22,5,-.05)])
nd=[]; N=14
for i in range(N): nd.append(box(0,0,i*2.7,78-i*3,44,1.9,'a' if i==N-1 else ''))
A['bbnand']=render(nd+[cyl(.9,13+0*i,n=10).at(43+i*0+k*0,0,0) for i in range(0) for k in range(0)]+[cyl(.8,12+(12-i)*2.6,n=10).at(76.6-i*3,8,i*2.7+1.9) for i in range(1,N-1)],yaw=-30,pitch=30,lines=[circ(4+i*4.4,5+j*5.6,(N-1)*2.7+1.95,1.3,'z',12) for i in range(8) for j in range(7)]+[L('t',(3+i*4.4,-.05,0),(3+i*4.4,-.05,(N-1)*2.7)) for i in range(8)])
ec=[box(0,0,0,84,58,3),box(0,0,3,84,2,7),box(0,56,3,84,2,7),box(0,2,3,2,54,7),box(82,2,3,2,54,7),box(8,8,3,66,42,1.2),box(32,18,4.2,18,18,2.4),box(56,16,4.2,11,9,1.6,'a'),box(56,29,4.2,11,9,1.6,'a'),box(14,14,4.2,11,10,1.6),box(14,29,4.2,11,10,1.6)]+[box(8+i*24,-8,3,18,8,6) for i in range(3)]
A['bbauto']=render(ec,yaw=-30,pitch=40,lines=[circ(11+i*24+k*3,-8.05,6+0*k,.9,'y',10) for i in range(3) for k in range(5)]+[rect(35,21,12,12,6.65)]+[circ(x,y,10.05,1.6) for x in(3,81) for y in(3,55)][:0]+[L('t',(50,20+i*3,4.25),(56,20+i*3,4.25)) for i in range(6)])
p,q=fab(74,46,17,0,0,10,4,'a',4)
cr=[box(98,20,0,3,3,62),box(60,20,62,58,3,2.6),box(97,19.4,62,5,4.4,7),box(112,19,57,6,5,6)]
A['bbmufab']=render(p+cr+[box(-26,4,0,20,34,9),box(100,-8,0,26,18,7)],yaw=-28,pitch=22,lines=q+ground(-32,-20,166,82)+[L('',(68,21.5,62),(68,21.5,40)),L('t',(99.5,21.5,71),(64,21.5,64.8)),L('t',(99.5,21.5,71),(115,21.5,64.8))]+[(k,[(98 if i%2 else 101,19.95,i*6),(101 if i%2 else 98,19.95,i*6+6)]) for i,k in enumerate(['t']*10)])
# ===== 브로드컴
xp=[box(0,0,0,92,72,2.4),box(6,5,2.4,80,62,1.2),box(26,9,3.6,40,26,1.6),box(26,37,3.6,40,26,1.6),box(28,11,5.6,17,22,1.8,'a'),box(47,11,5.6,17,22,1.8,'a'),box(28,39,5.6,17,22,1.8,'a'),box(47,39,5.6,17,22,1.8,'a')]+[m for x in(10,69) for j in range(6) for m in hbm(x,8.6+j*9.4,3.6,13,8,2,2.4)]
A['bbxpu']=render(xp,yaw=-32,pitch=38,lines=[rect(3+i*6,1.2,3.4,2.4,2.45) for i in range(15)])
tp=[box(0,0,0,110,74,2)]
for x,y in((14,8),(62,8),(14,42),(62,42)): tp+=[box(x,y,2,28,24,5,'a' if (x,y)==(14,8) else ''),tube(2.4,1.4,3,n=18).at(x+7,y+12,7),tube(2.4,1.4,3,n=18).at(x+21,y+12,7)]
tp+=[box(98,6+i*11,2,14,8,5) for i in range(6)]
A['bbtpu']=render(tp,yaw=-30,pitch=36,lines=[curve('',lambda u,x=x,y=y,a=a,b=b:(x+(b-x)*u,y+(a-y)*u,10+9*sin(u*pi)),24) for x,y,b,a in((35,20,69,20),(35,54,69,54))]+[curve('',lambda u,x=x,y=y,s=s:(x-24*u,y,10+7*sin(u*pi*.8)-4*u),20) for x,y,s in((21,20,1),(21,54,1))]+[rect(4,3+i*9,6,5,2.05) for i in range(8)])
t6=[ext(rrect(80,80,2),2.6).at(40,40),box(24,24,2.6,32,32,2,'a')]+[box(24+i*8.2,14,2.6,7.4,8.6,1.7) for i in range(4)]+[box(24+i*8.2,57.4,2.6,7.4,8.6,1.7) for i in range(4)]+[box(14,24+i*8.2,2.6,8.6,7.4,1.7) for i in range(4)]+[box(57.4,24+i*8.2,2.6,8.6,7.4,1.7) for i in range(4)]
A['bbth6']=render(t6,yaw=-32,pitch=42,lines=[rect(27+i*6.6,27+j*6.6,5.4,5.4,4.65) for i in range(4) for j in range(4)]+[circ(4+i*3,-.05,-.9,.9,'y',8) for i in range(25)]+[rect(4+i*5.2,3.4,3,2.2,2.65) for i in range(14)]+[rect(4+i*5.2,74.4,3,2.2,2.65) for i in range(14)])
ul=[box(-13,-13,0,26,26,3),box(-8,-8,3,16,16,1.6,'a')]; ln=[]
for k in range(8):
    a=2*pi*k/8+pi/8; x,y=46*cos(a),40*sin(a); ul+=[box(x-8,y-7,0,16,14,2.4),box(x-4,y-4,2.4,8,8,1.4)]
    ln+=[L('',(x*.8*(1)-0*d,y*.78+d,.6),(11*cos(a),11*sin(a)+d*.8,.6)) for d in(-1.2,1.2)]
A['bbultra']=render(ul,yaw=-24,pitch=42,lines=ln)
dc=lambda x:[box(x,0,0,34,44,13)]+[box(x+4+i*8,6+j*17,13,5.4,13,3) for i in range(4) for j in range(2)]
A['bbjericho']=render(dc(0)+dc(96),yaw=-20,pitch=26,lines=[curve('a',lambda u,k=k:(34+62*u,14+k*8,5+(16+k*5)*sin(u*pi)),30) for k in range(3)]+[fr(x+3+i*7.4,2,5,4,-.05) for x in(0,96) for i in range(4)]+[('t',[(40,-18,0),(52,-6,0),(50,20,0),(62,44,0),(60,60,0)]),('t',[(58,-18,0),(70,-6,0),(68,20,0),(80,44,0),(78,60,0)])]+ground(-10,-18,150,78))
th=[box(0,0,0,92,1.6,42),box(8,-6,8,44,6,28)]+[box(10+i*4,-14,9,1.2,8,26) for i in range(11)]+[box(64,-9,6,30,9,14,'a'),box(64,-9,24,30,9,14)]+[box(94,-11,-6,1.4,16,54),box(16,0,-5,46,1.6,5)]
A['bbthor']=render(th,yaw=32,pitch=20,lines=[L('t',(17+i*2,-.05,-4.6),(17+i*2,-.05,0)) for i in range(23)]+[sd(-8,7.6,7,10.8,95.45),sd(-8,25.6,7,10.8,95.45)])
cx=[box(0,0,0,100,84,2),box(30,22,2,40,40,2.6),box(39,31,4.6,22,22,1.8,'a')]+[box(33+i*9,8,2,7.6,12,3.4) for i in range(4)]+[box(33+i*9,64,2,7.6,12,3.4) for i in range(4)]+[box(-1,0,2,2,84,14)]
A['bbcpo']=render(cx,yaw=-34,pitch=38,lines=[curve('a' if (i,k)==(0,1) else '',lambda u,i=i,k=k:(33+i*9+2+k*1.8+(-30-i*9)*u*u,8-7*sin(u*pi*.9)*(1+i*.15)+u*(4+i*5),4+3*sin(u*pi)),26) for i in range(4) for k in range(3)]+[curve('',lambda u,i=i,k=k:(33+i*9+2+k*1.8+(-30-i*9)*u*u,76+6*sin(u*pi*.9)*(1+i*.12)-u*(6+i*5),4+3*sin(u*pi)),26) for i in range(4) for k in range(3)]+[sd(4+i*9.8,6,7,6,-1.05) for i in range(8)])
os_=[box(0,0,0,104,2,9),box(0,28,0,104,2,9),box(0,2,0,104,26,1.6),box(6,4,3,90,22,1.4),box(44,7,4.4,18,16,2.2,'a'),box(20,7,4.4,16,7,2.4),box(20,17,4.4,16,7,2.4),box(96,5,3,10,20,1.2),box(4,2,1.6,10,26,8)]+[tube(3.4,2.2,6,ax='x',n=20).at(-5,y,5) for y in(9.6,20.4)]
A['bbdsp']=render(os_,yaw=-30,pitch=38,lines=[L('t',(97,6+i*1.6,4.25),(105,6+i*1.6,4.25)) for i in range(12)]+[L('t',(36,8+i*1.7,4.45),(44,8+i*1.7,4.45)) for i in range(9)]+[L('t',(62,8+i*1.7,4.45),(96,7+i*2,4.45)) for i in range(9)]+[curve('',lambda u,y=y:(20-6*u,y,6),3) for y in(9,11,19,21)]+[curve('',lambda u,y=y:(-5-26*u,y+1*u,5-7*u*u),14) for y in(9.6,20.4)])
rm=[box(0,0,0,74,52,2),box(6,6,2,14,12,2.2),box(6,22,2,14,12,2.2),box(6,38,2,14,9,2.2),box(25,6,2,18,14,2.4),box(48,6,2,20,10,2),box(48,20,2,9,11,2),box(59,20,2,9,11,2),box(25,38,2,43,9,2.2)]+[box(25,24,2,18,11,1.6),box(25,24,14,18,11,1.4,'a')]
A['bbfbar']=render(rm,yaw=-32,pitch=36,lines=[L('t',(x,24,3.6),(x,24,14)) for x in(25,43)]+[('t',[(29+dx,26,3.65),(38+dx*.4,25.6,3.65),(40,31,3.65),(33,33.4,3.65),(28,30,3.65),(29+dx,26,3.65)]) for dx in(0,)]+[rect(27+i*3.4,8,2,10,4.45) for i in range(5)]+[circ(3+i*4,-.05,-.8,.8,'y',8) for i in range(18)])
hd=[box(0,0,0,102,70,3),box(0,0,3,102,3,8),box(0,67,3,102,3,8),box(0,3,3,3,64,8),box(99,3,3,3,64,8),cyl(30,1,n=60).at(36,35,5),cyl(30,1,n=60).at(36,35,8),cyl(8,2.4,n=30).at(36,35,9),tube(6,2.4,8,n=26).at(82,22,3),ext([(78,20),(84,26),(50,50),(46,47)],1.2,'a').at(0,0,9.8),box(84,42,3,12,20,5)]
A['bbhdd']=render(hd,yaw=-30,pitch=40,lines=[circ(36,35,9.05,r,'z',60) for r in(14,22)]+[rect(45,46,4,4,11.05,'a')]+[circ(x,y,11.05,1.2,'z',10) for x in(1.6,100.4) for y in(1.6,68.4)])
gw=[ext(rrect(74,34,4),8),]+[box(-34+i*21,16,6,3,2.4,44) for i in range(4)]+[box(-34+i*21,15.6,4,3,3.4,5) for i in range(4)]
A['bbgateway']=render(gw,yaw=28,pitch=24,lines=[circ(-28+i*6,-17.05,4,1,'y',12,'a' if i==0 else 't') for i in range(7)]+[L('t',(-20+i*4,-10,8.05),(-20+i*4,10,8.05)) for i in range(11)]+[('t',[(8+(6+7*k)*sin(t),16,56+(6+7*k)*cos(t)) for t in np.linspace(-.8,.8,16)]) for k in range(3)])
srv=lambda x:[box(x,0,0,50,40,7)]
vm=[(4,4,12),(22,4,12),(4,22,18),(22,22,9)]
vc=srv(0)+srv(74)+[box(x,y,11,14,14,h) for x,y,h in vm]+[box(78,4,11,14,14,16),box(96,22,11,14,14,10)]+[box(96,4,11,14,14,12,'a')]
A['bbvcf']=render(vc,yaw=-28,pitch=28,lines=[fr(x+3+i*11.6,1.6,10,4,-.05) for x in(0,74) for i in range(4)]+[rect(x+2,2,46,36,11*0+9) for x in(0,74)]+[curve('a',lambda u:(29+74*u,11,24+22*sin(u*pi)),30),('a',[(99.6,11,29),(103,11,24.4),(105.6,11,29.6)])]+[rect(41,4,0.1,0.1,9)])
mf=[box(0,0,0,40,46,82),box(41,0,0,40,46,82)]
A['bbmainframe']=render(mf+[box(100,-10,0,14,3,3)][:0],yaw=-32,pitch=14,lines=[fr(2.5,3,35,76,-.05),fr(43.5,3,35,76,-.05),('a',[(37.6,-.1,3),(28,-.1,41),(37.6,-.1,79)]),('a',[(43.4,-.1,3),(53,-.1,41),(43.4,-.1,79)])]+[L('t',(4,-.06,8+i*5),(28+abs(i-7)*.9-2,-.06,8+i*5)) for i in range(14)]+[L('t',(54-abs(i-7)*.9+2,-.06,8+i*5),(77,-.06,8+i*5)) for i in range(14)]+[L('t',(4+i*4,4,82.05),(4+i*4,42,82.05)) for i in range(9)]+[L('t',(45+i*4,4,82.05),(45+i*4,42,82.05)) for i in range(9)])
rk=[box(0,0,0,30,44,88)]
rk=rack(30,40,88,[(4+j*7.4,5.8,'a' if j in(5,6) else '') for j in range(11)])+[tube(1.8,1,80,n=16).at(34,8,4),tube(1.8,1,80,n=16).at(34,16,4)]+rack(30,40,88,[(4+j*7.4,5.8,'') for j in range(11)],x=44)
A['bbrack']=render(rk,yaw=-26,pitch=16,lines=[circ(6+k*5,.45,7+j*7.4,.9,'y',10) for j in range(11) for k in range(2)]+[circ(50+k*5,.45,7+j*7.4,.9,'y',10) for j in range(11) for k in range(2)])
MAP={}
if __name__=='__main__': print(len(A),max(map(len,A.values())))
