"""전력 회사 4곳 · 우라늄 회사 6곳"""
from hlr import *
from famous import limb, wheel
from chips import L, rect, fr, sd, fab, ground, fan, rack, merge
from machine import P
from quantum import circ
A = {}
def pylon(x,y,h=60,w=9,arms=((.62,17),(.76,14),(.9,11)),cls=''):
    f=lambda z:w*(1-z/h)*.9+1.1; p=[]; Z=[0,h*.22,h*.42,h*.6,h*.76,h*.9]
    c=lambda z,i:(x+f(z)*(1 if i in(0,1) else -1),y+f(z)*(1 if i in(1,2) else -1),z); ln=[]
    for i in range(4): ln.append(('',[c(z,i) for z in Z]+[(x,y,h)]))
    for a,b in zip(Z,Z[1:]):
        for i in range(4): ln+=[('t',[c(a,i),c(b,(i+1)%4)]),('t',[c(a,(i+1)%4),c(b,i)])]
    tips=[]
    for q,r in arms:
        z=h*q
        for s in (-1,1): ln+=[('',[(x+f(z)*s,y,z+2.2),(x+r*s,y,z),(x+f(z)*s,y,z-1)]),(cls or '',[(x+r*s,y,z),(x+r*s,y,z-4)])]; tips.append((x+r*s,y,z-4))
    return ln,tips
def wire(a,b,s=4,c='t'): return (c,[(a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u,a[2]+(b[2]-a[2])*u-4*s*u*(1-u)) for u in np.linspace(0,1,18)])
def cool(x,y,r=13,h=34): return lathe([(r,0),(r*.86,h*.25),(r*.68,h*.62),(r*.66,h*.78),(r*.74,h)],40).at(x,y,0)
def dome(x,y,r=9,h=20,cls=''): return lathe([(r,0),(r,h)]+[(r*cos(radians(d)),h+r*.8*sin(radians(d))) for d in range(15,91,15)],40,cls,30).at(x,y,0)
def turb(x,y,h=52,r=26,rot=20,base=0,cls=''):
    p=[lathe([(1.7,base),(1,h)],16).at(x,y,0),box(x-1.4,y-3,h-.6,2.8,8,3),lathe([(0,-2),(1.5,-.6),(1.6,1.4)],16).rot('x',90).at(x,y-3,h+1)]
    for k in range(3): p.append(ext([(-.5,1),(1.7,4),(1.3,r*.5),(.3,r),(-.2,r),(-.8,4)],.35,cls).rot('x',90).rot('y',120*k+rot).at(x,y-4,h+1))
    return p
def trafo(x,y,s=1,cls=''):
    p=[box(-11,-6,2,22,12,15,cls)]+[box(-15+i*0,-5+i*2.6,3,4,1.4,12) for i in range(4)]+[box(11,-5+i*2.6,3,4,1.4,12) for i in range(4)]+[lathe([(1,0),(1.6,1.2),(1,2.4),(1.6,3.6),(1,4.8),(1.6,6),(1,7.2),(.5,10)],14).at(-6+i*6,0,17) for i in range(3)]+[cyl(2.4,18,ax='x').at(-9,4,21)]
    return [m.sc(s,s,s).at(x,y,0) for m in p]
# --- 듀크
a,ta=pylon(0,0,62,9); b,tb=pylon(8,72,62,9); A['dkgrid']=render([box(34,-14,0,14,12,9),P([(33,9),(41,15),(49,9)],14,-15),limb((30,-2,0),(30,-2,22),.7,.7)],yaw=38,pitch=16,lines=a+b+[wire(p,q,5) for p,q in zip(ta,tb)]+[wire(ta[1],(30,-2,22),3,'a'),wire((30,-2,22),(41,-8,15),1,'a')])
def dc(n=1): return
p,q=fab(76,30,13,0,0,12,0); A['dkdc']=render(p+[tube(3.6,3,1.4).at(8+i*8.6,8+j*9,15.6 if j==0 else 13) for i in range(8) for j in (0,)]+[box(80,4+i*7,0,12,5,6,'a' if i==1 else '') for i in range(4)],yaw=-30,pitch=28,lines=q+ground(-6,-10,106,50))
A['dknuke']=render([dome(0,0,9,20),dome(26,0,9,20),box(-12,12,0,50,18,14),cool(62,6,13,38),cool(92,14,13,38)],yaw=-24,pitch=18,lines=ground(-20,-16,132,56)+[L('t',(-12,11.95,7),(38,11.95,7))])
gp=[box(0,0,0,26,14,12),box(-14,3,3,14,8,8),cyl(3.4,34).at(34,7,0),box(26,2,0,12,10,20),box(0,24,0,26,14,12),box(-14,27,3,14,8,8),cyl(3.4,34).at(34,31,0),box(26,26,0,12,10,20),box(50,8,0,22,22,16,'a')]
A['dkgas']=render(gp,yaw=-32,pitch=24,lines=ground(-22,-8,102,56)+[L('t',(-14.05,4+i*24,4+j*2),(-14.05,10+i*24,4+j*2)) for i in (0,1) for j in range(3)])
A['dkpipe']=render([cyl(3,40,ax='x').at(0,0,6),tube(5,3,2,ax='x').at(16,0,6),tube(5,3,2,ax='x').at(26,0,6),cyl(1.3,10).at(22,0,9),tube(7,6,1.4,'a').at(22,0,18),cyl(3,18).at(40,0,0),box(54,-7,0,16,14,26),cyl(5,3,'a').rot('x',90).at(62,-7,17)],yaw=-28,pitch=18,lines=[('',[(40,0,18),(46,0,22),(54,0,22)]),circ(62,-10.05,17,3.6,'y')]+[L('t',(19.4+0*i,7*0,18.7),(22+6*cos(a),6*sin(a),18.7)) for i,a in enumerate(np.arange(4)*pi/2)])
# --- 서던
a,ta=pylon(0,0,54,8,((.72,18),(.88,12))); A['sogrid']=render(trafo(44,0,1.1,'a')+[box(26,-14,-1,40,30,1),box(72,-8,0,12,14,14)],yaw=-28,pitch=18,lines=a+[wire(ta[1],(38,0,29),4),wire(ta[3],(44,0,29),5),wire(ta[1],(50.6,0,29),3)]+[('t',[(66+0*i,-14+i*6,0),(66,-14+i*6,6)]) for i in range(6)]+[L('t',(66,-14,6),(66,16,6))])
p,q=merge(fab(40,56,12,0,0,6,0),fab(40,56,12,50,0,6,0)); A['sodc']=render(p+[box(x+4+i*9,8+j*11,15 if j<3 else 12,7,7,3.4,'a' if (i,j,x)==(1,0,0) else '') for x in (0,50) for i in range(4) for j in range(4)],yaw=-34,pitch=32,lines=q+ground(-6,-10,102,76))
vg=[]
for x in (0,44): vg+=[lathe([(11,0),(11,26),(9,30),(9,34),(4,36),(4,38),(0,38)],44,'a' if x else '').at(x,0,0),box(x-10,11,0,20,24,14)]
A['sovogtle']=render(vg+[cool(84,6,15,44)],yaw=-22,pitch=16,lines=ground(-18,-18,122,60)+[('t',ringz(20,11.05,x)) for x in (0,44)])
sp=[]
for r in range(3):
    for c in range(3): sp+=[box(-11,-7,0,22,14,.8).rot('x',30).at(c*25,r*24,9),limb((c*25,r*24,0),(c*25,r*24,9),.7,.7)]
R30=R('x',30); A['sosolar']=render(sp+turb(70,64,44,20,10),yaw=-30,pitch=26,lines=[(k,[tuple(R30@np.array(p,float)+np.array([c*25,r*24,9])) for p in q]) for r in range(3) for c in range(3) for k,q in [L('t',(-11+i*4.4,-7,.85),(-11+i*4.4,7,.85)) for i in range(1,5)]+[L('t',(-11,0,.85),(11,0,.85))]])
A['sogas']=render([cyl(4,70,ax='x').at(0,0,8),cyl(4,26,ax='x').rot('z',0).at(0,20,8),box(-3,-6,0,6,34,2),box(60,-6,0,6,12,3),box(26,10,0,30,22,16),P([(25,16),(41,24),(57,16)],24,9),tube(6.4,4,2,'a',ax='x').at(12,0,8),tube(6.4,4,2,'a',ax='x').at(18,0,8)],yaw=-28,pitch=24,lines=[fr(34,3,9,11,9.95),('t',ringx(30,4.05,0,8)),('t',ringx(50,4.05,0,8))])
A['sops']=render([box(0,0,0,46,20,20),cyl(1.8,8).at(38,10,20),box(54,2,0,20,16,18),box(80,4,0,12,12,14,'a')],yaw=-30,pitch=24,lines=[L('t',(3+i*2.4,-.05,3),(3+i*2.4,-.05,17)) for i in range(9)]+[fr(27,2,8,16,-.05),fr(36,2,8,16,-.05)]+[fr(56+i*6,2,5,14,1.95) for i in range(3)]+[('',[(46,10,3),(54,10,3)]),('',[(74,10,3),(80,10,3)])]+ground(-5,-6,102,32))
# --- 도미니언
a,ta=pylon(0,0,64,10,((.6,20),(.78,20))); b,tb=pylon(46,30,64,10,((.6,20),(.78,20))); A['dmgrid']=render([box(-30,-26,0,26,14,8),box(-30,-8,0,26,14,8)],yaw=-24,pitch=20,lines=a+b+[wire(p,q,6,'a' if i==0 else 't') for i,(p,q) in enumerate(zip(ta,tb))]+[fr(-28+i*6,2,4,4,-26.05) for i in range(4)])
P1=[]
for i in range(3): p,q=fab(24,44,11,i*30,0,4,0); P1.append((p,q))
p,q=merge(*P1); b,tb=pylon(104,10,46,7,((.7,12),(.86,10))); A['dmdc']=render(p+[cyl(1,4).at(4+i*30+j*4,30,11) for i in range(3) for j in range(4)],yaw=-30,pitch=26,lines=q+b+[wire(tb[0],(84,6,13),4,'a')]+ground(-6,-8,124,62))
A['dmwind']=render(turb(0,0,60,30,10,-8)+turb(46,30,60,30,50,-8)+turb(92,60,60,30,85,-8)+[cyl(2.6,6,'a').at(x,y,-8) for x,y in ((0,0),(46,30),(92,60))]+[P([(-14,-6),(-18,-1),(16,-1),(12,-6)],9,-24),box(-6,-23,-1,8,7,5)],yaw=-20,pitch=12,lines=[('t',[(x,y0+1.6*sin(x/5),-8) for x in np.linspace(-26,112,60)]) for y0 in (-30,-4,24,52)])
A['dmmill']=render([dome(0,0,10,22),lathe([(10,0),(10,30),(8,32),(0,32)],40).at(30,0,0),box(-12,12,0,58,20,13),cyl(1.8,54).at(56,18,0),box(50,-4,0,18,12,8)],yaw=-26,pitch=16,lines=[('t',[(x,-22+1.4*sin(x/4),0) for x in np.linspace(-20,80,50)]),('t',[(x,-28+1.4*sin(x/4+1),0) for x in np.linspace(-20,80,50)]),L('',(-20,-16,0),(80,-16,0)),L('t',(-12,11.95,6.5),(46,11.95,6.5))])
A['dmsc']=render([P([(0,0),(0,30),(4,30),(18,0)],70,-35),box(-10,-35,-1,10,70,20),box(18,-20,0,16,40,12)]+[cyl(2.4,20,'a').rot('y',62).at(5,-20+i*13,24) for i in range(4)],yaw=48,pitch=24,lines=[sd(-16+i*8,3,5,5,34.05) for i in range(4)]+[L('t',(-10,-35+i*7,19.05),(0,-35+i*7,19.05)) for i in range(11)]+[('t',[(x,-26,.05),(x,26,.05)]) for x in (40,46)])
# --- 엑셀
lp=[]; T=[]
for i in range(4): x=i*26; lp+=[cyl(.9,34,n=12).at(x,0,0),box(x-8,-.6,29,16,1.2,1.2)]+[cyl(.6,2,'a',10).at(x+d,0,30.2) for d in (-7,0,7)]; T.append([(x+d,0,32) for d in (-7,0,7)])
A['xlgrid']=render(lp+[box(14,-20,0,14,12,8),P([(13,8),(21,14),(29,8)],14,-21),cyl(5,18).at(50,-16,0),lathe([(5,0),(0,5)],30).at(50,-16,18)],yaw=-30,pitch=16,lines=[wire(p,q,3) for a,b in zip(T,T[1:]) for p,q in zip(a,b)])
p,q=fab(60,40,13,0,0,9,0); A['xldc']=render(p+trafo(82,10,.9,'a')+[box(66,-4,-1,32,30,1),lathe([(6,0),(7,1),(7,8),(6,9)],30).at(12,14,15.6),lathe([(6,0),(7,1),(7,8),(6,9)],30).at(30,14,15.6)],yaw=-32,pitch=26,lines=q+ground(-6,-10,112,60))
A['xlwind']=render(turb(0,0,56,28,0,0,'a')+turb(40,44,56,28,40)+turb(84,20,56,28,75)+[P([(-24,0),(-24,7),(-16,12),(-8,7),(-8,0)],14,-20)],yaw=-16,pitch=14,lines=[('t',[(x,y,0.05),(x+90*0+0,y+0,0.05)]) for x,y in ((0,0),)]+[L('t',(-34,-26+i*16,0),(110,-26+i*16,0)) for i in range(6)])
bt=[]
for r in range(2):
    for c in range(4): bt.append(box(c*22,r*24,0,19,9,12,'a' if (r,c)==(0,1) else ''))
A['xlbatt']=render(bt+[box(94,2,0,12,10,10),box(94,22,0,12,10,10)],yaw=-30,pitch=30,lines=[fr(c*22+1+i*4.4,1,3.8,10,r*24-.05) for r in range(2) for c in range(4) for i in range(4)]+[circ(c*22+4+i*5.5,r*24+4.5,12.05,1.9) for r in range(2) for c in range(4) for i in range(3)]+ground(-5,-7,116,48))
A['xlnuke']=render([box(0,0,0,24,24,34),box(24,2,0,40,20,14),cyl(1.6,60).at(-10,12,0),dome(82,10,9,20),lathe([(4,0),(4,14),(0,16)],24,'a').at(40,-10,0)],yaw=-28,pitch=18,lines=[('t',[(x,-28+1.3*sin(x/4),0) for x in np.linspace(-20,96,60)])]+[L('t',(0,-.05,8+i*8),(24,-.05,8+i*8)) for i in range(3)])
def mono(x,y,h=60):
    return [cyl(1.4,h,n=14).at(x,y,0)]+[limb((x,y,z),(x+s*r,y,z+2),.8,.4) for z,r in ((h*.62,13),(h*.76,12),(h*.9,11)) for s in (-1,1)], [(x+s*r,y,z-2) for z,r in ((h*.62,13),(h*.76,12),(h*.9,11)) for s in (-1,1)]
m=[mono(0,0),mono(34,46),mono(68,92)]; A['xlline']=render(sum((x[0] for x in m),[])+[cyl(.7,3,'a',10).at(a,b,c) for x in m for a,b,c in x[1]],yaw=38,pitch=20,lines=[wire(p,q,6) for a,b in zip(m,m[1:]) for p,q in zip(a[1],b[1])]+[('t',[(-20,-10+0*i,0),(90,110,0)]) for i in (0,)])
# ================= 우라늄: 용해 채굴 단면
def ground3(w,d,zs,cls='t'): return [(cls,[(0,-.05,z),(w,-.05,z)]) for z in zs]+[(cls,[(w+.05,0,z),(w+.05,d,z)]) for z in zs]
def isr(w,d,h,wells,orez,oreh,extra=(),lines=()):
    p=[box(0,0,-h,w,d,h)]+[cyl(1.2,4,'' if i%2 else 'a',12).at(x,y,0) for i,(x,y) in enumerate(wells)]
    ore=[('a',[(x,-.08,-orez+oreh*.5+1.2*sin(x/4)) for x in np.linspace(w*.12,w*.88,30)]),('a',[(x,-.08,-orez-oreh*.5+1.2*sin(x/5+1)) for x in np.linspace(w*.12,w*.88,30)])]
    pipe=[('',[(x,-.1,0),(x,-.1,-orez)]) for x in (w*.25,w*.5,w*.75)]
    return p+list(extra),ore+pipe+ground3(w,d,(-h*.3,-h*.8))+list(lines)
W=[(10+i*14,8+j*12) for i in range(5) for j in range(3)]
p,q=isr(76,38,30,W,18,7,[box(84,6,-1,26,24,13),cyl(5,14).at(92,-4,-1)],[]); A['uglost']=render(p,yaw=-28,pitch=26,lines=q+[('t',[(66,20,1.5),(84,18,3)])]+[rect(80,-12,36,46,-1)])
tk=lambda x,y,s=1,c='':[m.at(x,y,0) for m in wheel(4,-5,2.6,2)+wheel(4,3,2.6,2)+wheel(24,-5,2.6,2)+wheel(24,3,2.6,2)+wheel(30,-5,2.6,2)+wheel(30,3,2.6,2)+[box(-2,-4,3,8,8,8),box(8,-4,4,28,8,1.4),cyl(4,26,c,ax='x').at(9,0,9.6)]]
A['ugshir']=render([box(0,10,0,34,22,14),cyl(4.4,18).at(42,16,0),cyl(4.4,18).at(42,28,0),lathe([(4.4,0),(0,3)],30).at(42,16,18),lathe([(4.4,0),(0,3)],30).at(42,28,18)]+tk(4,-10,1,'a'),yaw=-32,pitch=24,lines=[fr(4,1,10,10,9.95),fr(20,1,10,10,9.95)]+ground(-6,-20,64,60))
rig=lambda x,y,h=44,c='':[box(x-8,y-4,3,26,8,3)]+wheel(x-4,y-5,3,2)+wheel(x-4,y+3,3,2)+wheel(x+12,y-5,3,2)+wheel(x+12,y+3,3,2)+[limb((x-6,y-2,6),(x-6,y-2,h),.6,.6),limb((x-6,y+2,6),(x-6,y+2,h),.6,.6),limb((x-10,y,6),(x-10,y,h),.6,.6),box(x-11,y-3,h,7,6,2.4),cyl(1,h-4,c or 'a',12).at(x-8,y,0),box(x+10,y-4,6,7,8,8)]
hl=lambda x,y,w,h:('t',[(x+w*u,y,h*sin(pi*u)) for u in np.linspace(0,1,24)])
A['uglsold']=render(rig(20,0,46),yaw=-32,pitch=18,lines=[('t',[(9+5*0,-2,8+i*5),(14,-2,11+i*5)]) for i in range(7)]+[hl(-40,40,70,16),hl(10,46,80,22)]+ground(-20,-14,70,40))
dr=lambda x,y,c='':[lathe([(6,0),(6.3,.6),(6,1.2),(6,8),(6.3,8.6),(6,9.2),(6,16.4),(6.3,17),(6,17.6)],36,c,50).at(x,y,0)]
A['ugdrum']=render(sum([dr(i*14,j*14,'a' if (i,j)==(1,0) else '') for i in range(4) for j in range(2)],[])+sum([[m.at(0,0,18) for m in dr(i*14+7,8)] for i in range(2)],[])+[box(-8,-8,-3,58,30,3)],yaw=-30,pitch=24,lines=[circ(i*14,j*14,17.65,4.6) for i in range(4) for j in range(2)])
# --- UEC
p,q=isr(70,46,26,[(8+i*11,6+j*11) for i in range(6) for j in range(4)],16,8,[box(24,18,0,12,8,6)]); A['uechris']=render(p,yaw=32,pitch=28,lines=q+[('t',[(30,22,3),(8+i*11,6+j*11,1.5)]) for i in range(6) for j in range(4) if (i+j)%2==0])
mill=[box(0,0,0,30,24,26),box(30,4,0,34,18,16),P([(-26,0),(-26,4),(0,22),(0,17)],6,9),lathe([(9,0),(9,6),(8,7)],40).at(20,-18,0),lathe([(9,0),(9,6),(8,7)],40).at(42,-18,0),lathe([(9,0),(9,6),(8,7)],40).at(64,-18,0),cyl(2,38).at(58,28,0)]
A['uesweet']=render(mill,yaw=-28,pitch=26,lines=[circ(x,-18,7.05,1.4,c='a') for x in (20,42,64)]+[L('t',(x-8,-18,7.05),(x+8,-18,7.05)) for x in (20,42,64)]+[hl(-50,0,28,14)]+[fr(4+i*8,14,5,7,-.05) for i in range(3)]+ground(-52,-32,130,70))
A['ueburke']=render([box(-46,-10,0,16,20,10)]+[box(-8,18+i*0,0,20,14,9,'a')]+[cyl(1,3,n=10).at(-20+i*9,-18+j*9,0) for i in range(8) for j in range(3)]+tk(18,24),yaw=-30,pitch=30,lines=[('t',[(-20+i*9,-18,1),(-20+i*9,8,1),(2,8,1),(2,18,2)]) for i in range(8)]+[('t',[(-30,0,2),(-8,24,2)])]+ground(-50,-26,112,64))
hf=[box(-10,-8,0,22,16,14),P([(-6,14),(-2,50),(4,50),(8,14)],8,-4),tube(6,5,2,'a').rot('x',90).at(1,-4,46),box(16,-6,0,24,14,10)]
A['uerough']=render(hf,yaw=-30,pitch=16,lines=[L('',(6,-4.4,48),(30,0,12))]+[('t',[(x+2.6*0,y,0),(x,y,7)]) for x,y in ((-26,10),(-32,2),(-22,20),(50,14),(56,6))]+[('t',[(x-3,y,2),(x,y,10),(x+3,y,2),(x-3,y,2)]) for x,y in ((-26,10),(-32,2),(-22,20),(50,14),(56,6))]+ground(-40,-14,104,46))
cv=[lathe([(6,0),(6,30),(5,33),(0,34)],36).at(0,0,0),lathe([(5,0),(5,38),(4,41),(0,42)],36,'a').at(18,0,0),lathe([(6,0),(6,24),(5,27),(0,28)],36).at(36,0,0),box(48,-10,0,30,20,16)]+[cyl(4,26,ax='x').at(48,-20,5)]
A['ueconv']=render(cv,yaw=-26,pitch=18,lines=[('',[(0,0,34),(0,0,38),(18,0,38+4)]),('',[(18,0,10),(30,0,10)]),('',[(36,0,28),(36,0,32),(56,0,32),(56,0,16)]),('t',[(-8,-7,14),(-8,7,14)])]+[('t',ringz(z,6.05)) for z in (10,20)]+[L('t',(48+i*3,-10.05,2),(48+i*3,-10.05,14)) for i in range(10)]+ground(-10,-28,94,44))
# --- 엔코어
el=[box(0,0,0,40,26,16),P([(-1,16),(20,24),(41,16)],28,-1)]+[lathe([(5,0),(5,16),(4,18),(0,19)],32,'a' if i==1 else '').at(50+i*12,6,0) for i in range(3)]+[lathe([(5,0),(5,16),(4,18),(0,19)],32).at(50+i*12,20,0) for i in range(3)]
A['eualta']=render(el,yaw=-30,pitch=24,lines=[fr(6,1,12,12,-.05),fr(24,6,8,6,-.05)]+[('',[(50+i*12,6,19),(50+i*12,20,19)]) for i in range(3)]+ground(-6,-10,96,46))
A['eurosita']=render([box(0,0,0,26,20,12),lathe([(9,0),(9,9),(0,12)],36).at(42,10,0),lathe([(7,0),(7,12),(0,15)],36,'a').at(60,8,0),box(30,-14,0,34,8,1),box(0,26,0,60,10,7)],yaw=30,pitch=26,lines=[fr(3,1,8,9,-.05)]+[L('t',(4+i*7,25.95,1),(4+i*7,25.95,6)) for i in range(8)]+ground(-6,-18,80,58))
ix=[box(0,0,0,50,20,2)]+[lathe([(5,0),(6,3),(6,20),(5,23),(0,24)],36,'a' if i==2 else '').at(8+i*14,10,3) for i in range(3)]
A['euupper']=render(ix+tk(56,-14)+[box(-14,2,0,10,14,9)],yaw=-28,pitch=24,lines=[('',[(8+i*14,4,6),(8+i*14,-2,6)]) for i in range(3)]+[L('',(2,-2,6),(46,-2,6))]+ground(-18,-22,112,48))
p,q=isr(64,30,34,[(8+i*12,8+j*14) for i in range(5) for j in range(2)],22,6); p2=[box(66,0,-26,30,30,26)]
A['eudewey']=render(p+[m.at(24,34,0) for m in rig(0,0,30)],yaw=-26,pitch=22,lines=q+[('a',[(x,-.08,-11+1*sin(x/3)) for x in np.linspace(30,58,20)]),hl(-10,50,50,14),hl(30,56,60,20)])
A['eugas']=render([box(0,0,-24,80,34,24),P([(6,0),(20,9),(44,9),(56,0)],34,0),cyl(1,3,'a',12).at(24,10,9),cyl(1,3,'a',12).at(34,18,9),cyl(1,3,'a',12).at(42,8,9)],yaw=30,pitch=22,lines=[('a',[(x,-.08,-14+3*sin(x/12)) for x in np.linspace(8,72,30)]),('a',[(x,-.08,-19+3*sin(x/12+.3)) for x in np.linspace(8,72,30)]),L('',(24,-.1,9),(24,-.1,-13)),L('',(40,-.1,9),(40,-.1,-14)),L('t',(0,-.05,-7),(80,-.05,-7))])
# --- 데니슨
fz=[box(0,0,-40,66,40,40)]+[cyl(.9,5,'a',10).at(8+i*7.2,y,0) for i in range(8) for y in (6,34)]+[cyl(.9,5,'a',10).at(x,13+j*7,0) for j in range(3) for x in (8,58.4)]+[cyl(1.3,4,n=12).at(24+i*9,20,0) for i in range(3)]
A['dnphoenix']=render(fz+[box(74,4,-1,24,26,12)],yaw=-30,pitch=30,lines=[('a',[(8+i*7.2,-.08,0),(8+i*7.2,-.08,-32)]) for i in range(8)]+[('',[(24+i*9,-.1,0),(24+i*9,-.1,-26)]) for i in range(3)]+[('',[(18+30*u,-.1,-26+3.4*sin(u*pi)*(1)) for u in np.linspace(0,1,20)]),('',[(18+30*u,-.1,-26-3.4*sin(u*pi)) for u in np.linspace(0,1,20)]),L('t',(0,-.05,-14),(66,-.05,-14))]+[rect(70,0,34,36,-1)])
A['dngryph']=render([box(0,0,-50,70,20,50),box(14,4,0,12,12,8),P([(16,8),(18,26),(22,26),(24,8)],6,7)],yaw=-28,pitch=16,lines=[('',[(18,-.06,0),(18,-.06,-42)]),('',[(22,-.06,0),(22,-.06,-42)])]+[('',[(22,-.06,-16-i*12),(52+i*3,-.06,-16-i*12)]) for i in range(3)]+[('',[(22,-.06,-19-i*12),(52+i*3,-.06,-19-i*12)]) for i in range(3)]+[('a',[(50+i*4+4*cos(t)+(z+30)*.12,-.08,z+3.4*sin(t)) for t in np.linspace(0,2*pi,14)]) for i,z in enumerate((-13,-25,-37))]+[L('t',(0,-.05,-8),(70,-.05,-8))])
ml=[box(0,0,0,30,26,20),box(30,4,0,26,20,12),cyl(5,22).at(66,8,0),cyl(5,22,'a').at(78,8,0),cyl(5,22).at(66,22,0),cyl(5,22).at(78,22,0),P([(-24,0),(-24,3),(0,17),(0,13)],5,8),cyl(1.4,34).at(50,20,0)]
A['dnmill']=render(ml,yaw=-30,pitch=24,lines=[('',[(66,8,22),(78,8,22)]),('',[(66,22,22),(78,22,22)]),('',[(56,12,8),(61,10,8)])]+[fr(4+i*8,10,5,6,-.05) for i in range(3)]+ground(-28,-8,120,44))
sb=[box(0,0,-44,60,18,44)]+[m.at(26,9,0) for m in rig(0,0,34)]
A['dnsabre']=render(sb,yaw=-26,pitch=16,lines=[('',[(16.6,-.06,0),(16.6,-.06,-26)]),('',[(19.4,-.06,0),(19.4,-.06,-26)])]+[('a',[(18+13*cos(t)*(1+.08*sin(5*t)),-.08,-32+8*sin(t)*(1+.08*cos(7*t))) for t in np.linspace(0,2*pi,50)])]+[('a',[(18,-.1,-30),(18+s*10,-.1,-30+k)]) for s in (-1,1) for k in (-3,0,3)]+[L('t',(0,-.05,-12),(60,-.05,-12))])
A['dndrill']=render(rig(0,0,40)+[box(34,-10+i*5,0,22,4,2,'a' if i==1 else '') for i in range(4)],yaw=30,pitch=20,lines=[('t',[(35+j*0,-8+i*5+k,2.05),(55,-8+i*5+k,2.05)]) for i in range(4) for j in (0,) for k in (-.8,.8)]+[('t',[(-34+t*110,34+3*sin(t*9),0) for t in np.linspace(0,1,40)])]+ground(-22,-16,84,44))
# --- 넥스젠
nx=[box(0,0,-54,84,16,54),P([(14,0),(16,30),(22,30),(24,0)],8,4),P([(54,0),(55.6,22),(60,22),(61.6,0)],7,4.5),box(28,3,0,20,11,10)]
A['nxrook']=render(nx,yaw=-24,pitch=14,lines=[('',[(x,-.06,0),(x,-.06,-48)]) for x in (17,21,56,59.4)]+[('',[(21,-.06,z),(56,-.06,z)]) for z in (-26,-28,-38,-40)]+[('a',[(66+i*5+2.6*cos(t),-.08,-34+12*sin(t)) for t in np.linspace(0,2*pi,24)]) for i in range(3)]+[('',[(59.4,-.06,-32),(64,-.06,-32)]),L('t',(0,-.05,-12),(84,-.05,-12))])
nm=[box(0,0,0,24,30,28),box(24,0,0,44,30,18),lathe([(10,0),(10,8),(9,9)],40).at(82,6,0),lathe([(10,0),(10,8),(9,9)],40,'a').at(82,30,0),P([(-34,0),(-34,4),(0,26),(0,21)],6,12),lathe([(9,0),(2,11),(0,12)],36).at(-38,15,0)]
A['nxmill']=render(nm,yaw=-28,pitch=26,lines=[fr(28+i*10,3,7,11,-.05) for i in range(4)]+[circ(82,y,9.05,1.6) for y in (6,30)]+ground(-52,-10,150,56))

def slab(i,h=40):
    s=[]
    for z in np.linspace(0,h,9): q=sin(pi*(z/h*.86+.07)); s.append((z,[(1.6*cos(a)*q+i*9,(15+3*sin(i*1.7+z/8))*q*sin(a)) for a in np.arange(16)*2*pi/16]))
    v=[(x,y,z) for z,p in s for x,y in p]; n=16; f=[[k*n+j,k*n+(j+1)%n,(k+1)*n+(j+1)%n,(k+1)*n+j] for k in range(8) for j in range(n)]+[list(range(n))[::-1],[8*n+j for j in range(n)]]
    return M(v,f,'a' if i==2 else '',70)
A['nxarrow']=render([slab(i) for i in range(5)],yaw=-36,pitch=16,lines=[('t',[(-10,-24,60),(50,-24,60),(50,24,60),(-10,24,60),(-10,-24,60)])]+[('t',[(i*9,0,60),(i*9,0,41)]) for i in range(5)])
A['nxpce']=render([box(0,0,-34,96,30,34)]+[m.at(66,14,0) for m in rig(0,0,30)],yaw=-24,pitch=22,lines=[('t',[(20+i*4+2*cos(t),-.08,-20+9*sin(t)) for t in np.linspace(0,2*pi,20)]) for i in range(3)]+[('a',[(72+i*4+2*cos(t),-.08,-24+7*sin(t)) for t in np.linspace(0,2*pi,20)]) for i in range(3)]+[('',[(58,-.1,0),(70+i*5,-.1,-24)]) for i in range(3)]+[('t',[(34,-.06,-20),(68,-.06,-23)]),L('t',(0,-.05,-9),(96,-.05,-9))])
# --- 센트러스
ce=lambda x,y,c='':[cyl(2.8,60,c,28).at(x,y,4),cyl(3.4,2,n=28).at(x,y,64),cyl(3.4,4,n=28).at(x,y,0)]
A['lecent']=render(sum([ce(i*9,j*10,'a' if (i,j)==(2,0) else '') for i in range(6) for j in range(2)],[]),yaw=-28,pitch=14,lines=[('',[(-5,j*10,68),(50,j*10,68)]) for j in (0,1)]+[('t',[(i*9,j*10,66),(i*9,j*10,68)]) for i in range(6) for j in (0,1)])
p,q=fab(100,44,18,0,0,14,0); A['lepike']=render([p[0]]+[P([(0+i*20,18),(10+i*20,24),(20+i*20,18)],44,0) for i in range(5)]+[box(20,-16,0,40,16,9,'a'),box(108,8,0,16,22,10)],yaw=-30,pitch=24,lines=q[:-2]+ground(-6,-22,138,74))
cy=lambda x,y,z,c='':[lathe([(0,0),(5,1),(7,3),(7,34),(5,36),(0,37)],32,c,ax='x').at(x,y,z)]
A['lecyl']=render(cy(0,0,8)+cy(0,17,8,'a')+cy(0,34,8)+[box(4+i*22,-8,0,4,50,2.4) for i in range(2)]+[cyl(1.4,3,ax='x').at(37,y,8) for y in (0,17,34)],yaw=-34,pitch=26,lines=[('t',ringx(x,7.06,y,8)) for y in (0,17,34) for x in (10,18,27)])
A['lehaleu']=render([box(-10,-10,0,20,20,2.4),tube(9,7.6,30).at(0,0,2.4),cyl(9.4,2.4).at(0,0,46),cyl(5,18,'a').at(0,0,28)]+[cyl(.6,42,n=10).at(x,y,2.4) for x in (-9.4,9.4) for y in (-9.4,9.4)]+[box(-10,-10,44,20,20,1.6)]+[sph_ for sph_ in [lathe([(0,-3)]+[(3*cos(radians(d)),3*sin(radians(d))) for d in range(-75,76,15)]+[(0,3)],18,'a',40).at(24+i*7,-4+j*7,3) for i in range(3) for j in range(2)]],yaw=-26,pitch=20)
# 디테일 보강 (12-22)
A['dkcoal']=render([box(0,0,0,50,30,34),box(54,4,0,20,22,24),lathe([(5.5,0),(3.4,74)],30).at(88,14,0),box(-34,6,0,30,14,9),lathe([(17,0),(0,13)],30).at(-62,12,0),lathe([(12,0),(0,9)],30).at(-88,16,0)]+[box(-2,10,30,2,6,3)],yaw=-28,pitch=22,lines=[('a',[(-62,12,13),(-34,12,18),(0,13,31)]),('a',[(-62,15,12),(-34,15,16.6),(0,16,30)])]+[('t',[(-34+k*8,13.5,17.3+k*3.2),(-34+k*8,13.5,9)]) for k in range(1,4)]+[('t',[(0,-.05,8+i*8),(50,-.05,8+i*8)]) for i in range(4)]+[('t',[(-108,-16,0),(100,-16,0),(100,44,0),(-108,44,0),(-108,-16,0)])])
bc=[box(i*26,j*24,0,20,11,13,'a' if (i,j)==(1,0) else '') for i in range(4) for j in range(3)]
A['sobatt']=render(bc+[box(112,4,0,14,14,12),cyl(1.6,8,n=14).at(116,8,12),cyl(1.6,8,n=14).at(122,8,12)],yaw=-34,pitch=30,lines=[('t',[(i*26+3+k*4.6,j*24-.05,1.5),(i*26+3+k*4.6,j*24-.05,11.5)]) for i in range(4) for j in range(3) for k in range(4)]+[('t',[(i*26+3+k*5,j*24+2,13.05),(i*26+3+k*5,j*24+9,13.05)]) for i in range(4) for j in range(3) for k in range(3)]+[('a',[(98,54,.1),(108,54,.1),(108,11,.1),(112,11,3)]),('t',[(-6,-8,0),(132,-8,0),(132,66,0),(-6,66,0),(-6,-8,0)])])
hull=ext([(0,0),(96,0),(108,12),(108,18),(96,30),(0,30)],9).at(0,0,24)
leg=lambda x,y,c='':[box(x,y,-6,4,4,78,c)]
cr=[cyl(5,16,n=24).at(20,15,33)]
A['dmship']=render([hull,box(82,7,33,16,16,14),box(85,9,47,10,12,5)]+leg(10,2)+leg(10,24)+leg(72,2)+leg(72,24)+cr+[box(36,5,33,3,3,26),box(44,5,33,3,3,26),box(52,4,33,14,2,3),box(52,9,33,14,2,3)],yaw=-30,pitch=16,lines=[('a',[(20,15,49),(64,15,92)]),('a',[(24,15,49),(64,15,90)]),('t',[(20,15,49),(14,15,66),(64,15,92)]),('t',[(64,15,91),(64,15,66)])]+[('a',[(20+44*u,15,49+43*u),(24+40*min(1,u+.06),15,49+41*min(1,u+.06))]) for u in (0,.12,.24,.36,.48,.6,.72,.84)]+[('t',[(x+w*3,-22+9*k,0+.6*sin(w)) for w in range(0,46)]) for k,x in ((0,-20),(1,-12),(7,-18),(8,-10))]+[('t',[(84+i*3,6.95,40),(84+i*3,6.95,44)]) for i in range(5)])
A['xlgaspipe']=render([cyl(3.4,120,ax='x',n=26).at(-60,0,6),tube(5,3.4,3,'a',ax='x',n=26).at(-20,0,6),tube(5,3.4,3,'a',ax='x',n=26).at(18,0,6),cyl(4.4,18,n=24).at(0,0,8),cyl(1.2,7,n=12).at(0,0,26),tube(8,6.6,1.4,'a').at(0,0,32),box(-52,22,0,30,20,14),cyl(14,17,n=44).at(26,34,0),cyl(9,13,n=36).at(54,32,0)],yaw=-30,pitch=28,lines=[('t',[(-8,0,32.7),(8,0,32.7)]),('t',[(0,-8,32.7),(0,8,32.7)]),('t',[(-48,21.95,0),(-48,21.95,9),(-41,21.95,9),(-41,21.95,0)]),('',[(-22,32,6),(-4,32,6),(12,34,6)]),('',[(-10,32,6),(-10,3,6)]),('t',[(-64,-14,0),(70,-14,0),(70,52,0),(-64,52,0),(-64,-14,0)])])
MAP={}
