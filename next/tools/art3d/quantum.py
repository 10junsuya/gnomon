"""양자컴퓨터 7곳"""
from hlr import *
from famous import limb
from chips import L, rect, fr, sd, laptop, wafer, fab, ground, rack
from machine import P
A = {}
circ = lambda x,y,z,r,ax='z',n=24,c='t': (c,[(x+r*cos(t),y+r*sin(t),z) if ax=='z' else (x+r*cos(t),y,z+r*sin(t)) if ax=='y' else (x,y+r*cos(t),z+r*sin(t)) for t in np.linspace(0,2*pi,n)])
def chand(rs, zs, chip=14, lines=5):
    """층층이 차가워지는 금속판(희석 냉각기 속)"""
    p=[cyl(r,1.6,n=44).at(0,0,z) for r,z in zip(rs,zs)]
    for i in range(len(rs)-1):
        for a in np.arange(3)*2*pi/3+.5: p.append(cyl(.9,zs[i]-zs[i+1]-1.6,n=10).at(rs[i+1]*.86*cos(a),rs[i+1]*.86*sin(a),zs[i+1]+1.6))
    ls=[]
    for i in range(len(rs)-1):
        for k in range(lines*2): a=2*pi*k/(lines*2); r=rs[i+1]*.6; ls.append(('a' if k%3==0 else 't',[(r*cos(a),r*sin(a),zs[i]),(r*cos(a)*1.12,r*sin(a)*1.12,(zs[i]+zs[i+1])/2),(r*cos(a),r*sin(a),zs[i+1]+1.6)]))
    return p,ls
p,l=chand((26,23,19,15,11),(74,58,43,29,15)); A['rgceph']=render(p+[box(-7,-7,2,14,14,2,'a'),cyl(2,11).at(0,0,4)],yaw=20,pitch=14,lines=l)
an=[box(0,0,0,60,60,1.6),box(14,14,1.6,32,32,1.4,'a')]+[box(2+i*6.2,1,1.6,3.6,5,2.4) for i in range(9)]+[box(2+i*6.2,54,1.6,3.6,5,2.4) for i in range(9)]
A['rgankaa']=render(an,yaw=-34,pitch=42,lines=[circ(17+i*4.3,17+j*4.4,3.05,1.3) for i in range(7) for j in range(7)]+[('t',[(3.8+i*6.2,6,1.65),(16+i*3.6,14,1.65)]) for i in range(9)]+[('t',[(3.8+i*6.2,54,1.65),(16+i*3.6,46,1.65)]) for i in range(9)])
nv=[cyl(16,4,n=48).at(0,0,40),box(-10,-10,24,20,20,14),box(-10,-10,4,20,20,17,'a')]+[cyl(1.1,24,n=10).at(x,y,16) for x in (-13,13) for y in (-6,6)]+[cyl(14,2,n=48).at(0,0,0)]
A['rgnovera']=render(nv,yaw=28,pitch=20,lines=[circ(-6+i*6,-10.05,9+j*6,1.8,'y') for i in range(3) for j in range(2)]+[L('t',(-10+i*2.5,-10.05,24),(-10+i*2.5,-10.05,38)) for i in range(1,8)])
w,q=wafer(0,26,7,7,hot={(3,3)}); f=[box(-52,40,-2,150,2,46),box(40,2,-2,40,34,34),box(46,-1,12,28,3,14,'a'),box(-48,8,-2,30,28,24),cyl(5,10).at(-34,20,22)]
A['rgfab']=render(w+f,yaw=-24,pitch=32,lines=q+[rect(-52,-32,150,72,-2)]+[L('t',(-52+i*15,39.95,-2),(-52+i*15,39.95,44)) for i in range(1,10)])
# 아이온큐
tp=rack(26,30,70,[(6+i*7,5.6,'') for i in range(8)])+rack(44,30,70,[],x=26.8)+[box(30,2,8,38,20,2),cyl(9,16,n=40).at(49,12,24),tube(5,3.6,6,'a').rot('x',90).at(49,3.4,33),box(33,6,10,8,8,10),box(58,6,10,8,8,10)]
A['iqtempo']=render(tp,yaw=28,pitch=16,lines=[('a',[(41,10,16),(49,10,16),(49,10,24)]),('a',[(58,10,16),(49,10,16)])]+[L('t',(4,.45,8.6+i*7),(16,.45,8.6+i*7)) for i in range(8)])
ch=[box(0,0,0,70,54,1.6),box(8,8,1.6,54,38,1.2),box(15,20,2.8,40,1.4,1,'a'),box(15,32,2.8,40,1.4,1,'a')]+[box(15+i*4.1,22.6,2.8,3,2.4,.5) for i in range(10)]+[box(15+i*4.1,28.4,2.8,3,2.4,.5) for i in range(10)]
ions=[('a',[(17+i*3+.75*cos(t),26.6+0*t,6+.75*sin(t)) for t in np.linspace(0,2*pi,10)]) for i in range(13)]
A['iqchip']=render(ch,yaw=-32,pitch=36,lines=ions+[L('t',(2+i*4,1.2,1.65),(10+i*3.2,8,1.65)) for i in range(16)]+[L('t',(2+i*4,52.8,1.65),(10+i*3.2,46,1.65)) for i in range(16)])
qk=[box(0,0,0,40,26,9),box(78,0,0,40,26,9)]
A['iqqkd']=render(qk,yaw=-24,pitch=28,lines=[('',[(40,8+0*u,4.5) if u==0 else (40+38*u,8+3*sin(u*pi*4)*0-10*sin(u*pi),4.5) for u in np.linspace(0,1,30)])]+[('a',[(40+38*u+.9*cos(t),8-10*sin(u*pi),4.5+.9*sin(t)) for t in np.linspace(0,2*pi,10)]) for u in (.2,.4,.6,.8)]+[fr(x+4,2,14,5,-.05) for x in (0,78)]+[circ(x+26+i*4,-.05,4.5,1.3,'y') for x in (0,78) for i in range(3)]+[rect(x+6,5,28,16,9.05) for x in (0,78)])
sa=[box(-7,-6,-10,14,12,20),box(-34,-1,-9,26,.8,18),box(8,-1,-9,26,.8,18),lathe([(0,0),(8,1.6),(14,5),(18,10)],44,'a').rot('x',90).at(0,-14,-2)]+[limb((x,-6,-6),(0,-14,-2),.6,.6) for x in (-6,6)]+[limb((0,-14,-2),(0,-30,-2),.5,.5),box(-1.4,-32,-3.4,2.8,3,2.8)]
A['iqsar']=render(sa,yaw=34,pitch=20,lines=[('t',[(s*(8+i*6.5),-1.05,-9),(s*(8+i*6.5),-1.05,9)]) for s in (-1,1) for i in range(1,4)]+[('t',[(s*8,-1.05,z),(s*34,-1.05,z)]) for s in (-1,1) for z in (-3,3)]+[('t',[(18*q*cos(t),-14-10*q*q,-2+18*q*sin(t)) for t in np.linspace(0,2*pi,40)]) for q in (.5,)])
ck=[box(0,0,0,76,40,16),box(6,-1.2,4,22,1.2,8,'a'),box(-4,-2,0,4,3,16),box(76,-2,0,4,3,16)]
A['iqclock']=render(ck,yaw=30,pitch=24,lines=[fr(34,8,12,4,-.05),L('t',(34,-.05,5),(46,-.05,5))]+[circ(53+i*7,-.05,8,2.3,'y') for i in range(3)]+[('a',[(8+u*18,-1.25,8+2*sin(u*6*pi)) for u in np.linspace(0,1,60)])]+[L('t',(8+i*5,6,16.05),(8+i*5,34,16.05)) for i in range(13)])
p,q=fab(70,36,14,0,0,10,4,'',3); A['iqfab']=render(p+[box(-22,4,0,22,20,8),box(14,-14,0,30,12,5,'a')],yaw=30,pitch=26,lines=q+[rect(-28,-20,108,64,0)])
# 디웨이브
db=[box(0,0,0,56,56,72),box(16,-1,6,24,1,54),box(62,12,0,20,32,52)]
A['qbadv']=render(db,yaw=-34,pitch=16,lines=[fr(3,3,50,66,-.05),('a',[(18,-1.05,66-0),(38,-1.05,66)]),L('a',(18,-1.05,56),(38,-1.05,56))]+[L('t',(16,-1.05,12+i*5),(40,-1.05,12+i*5)) for i in range(8)]+[sd(8+i*0,6+j*10,40,8,-.05) for i in (0,) for j in range(6)]+[fr(64,4+i*8,16,6,11.95) for i in range(6)])
A['qbleap']=render([box(0,0,10,74,2.4,42),box(33,2.4,2,8,2,14),ext(rrect(30,18,3),1.6).at(37,4,0)],yaw=26,pitch=14,lines=[fr(2,12,70,38,-.05)]+(lambda N:[('a' if (i,j) in ((0,3),(3,5),(5,8),(8,9)) else 't',[(N[i][0],-.06,N[i][1]),(N[j][0],-.06,N[j][1])]) for i,j in ((0,1),(0,2),(0,3),(1,4),(2,3),(3,5),(4,5),(4,6),(5,7),(5,8),(6,7),(7,9),(8,9),(2,8))]+[circ(x,-.07,z,1.5,'y',c='') for x,z in N])([(8,30),(16,44),(18,18),(28,32),(32,45),(42,36),(50,46),(56,34),(48,20),(66,26)]))
ga=[box(0,0,0,64,48,1.6),box(10,8,1.6,44,32,1.2)]
A['qbgate']=render(ga,yaw=-30,pitch=40,lines=[c for i in range(5) for j in range(3) for c in (circ(16+i*8,14+j*10,2.85,1.9,c='a'),circ(19.4+i*8,17+j*10,2.85,1.1))]+[L('t',(18+i*8,14+j*10,2.85),(22+i*8,14+j*10,2.85)) for i in range(4) for j in range(3)]+[L('t',(16+i*8,16+j*10,2.85),(16+i*8,22+j*10,2.85)) for i in range(5) for j in range(2)]+[L('t',(4+i*5,1,1.65),(12+i*3.6,8,1.65)) for i in range(12)])
# 퀀티넘
he=[box(0,0,0,60,40,30),box(66,0,0,26,40,60),box(16,8,30,28,24,16),tube(6,4.4,4,'a').rot('x',90).at(30,8,38),cyl(3,14).at(30,20,46)]
A['qnhelios']=render(he,yaw=28,pitch=20,lines=[fr(3+i*18.4,3,17,24,-.05) for i in range(3)]+[fr(68,4+i*9,22,7,-.05) for i in range(6)]+[('t',[(10,8,34),(24,8,38)]),('a',[(4,2,38),(24,6,38)]),('a',[(56,2,38),(36,6,38)])])
g=[]
X=[10+i*12 for i in range(5)]; Y=[8+j*12 for j in range(4)]
tr=[box(0,0,0,70,54,2)]
A['qnsol']=render(tr,yaw=-32,pitch=44,lines=[L('t',(x+d,Y[0],2.05),(x+d,Y[-1],2.05)) for x in X for d in (-1.4,1.4)]+[L('t',(X[0],y+d,2.05),(X[-1],y+d,2.05)) for y in Y for d in (-1.4,1.4)]+[circ(x,y,2.1,2.2,c='a') for i,x in enumerate(X) for j,y in enumerate(Y) if (i+j)%2==0]+[circ(x+6,y,2.1,1.0) for x in X[:-1] for y in Y])
lt,f=laptop(64,42,2,110); A['qnnexus']=render(lt,yaw=24,pitch=22,lines=[rect(-10,4,20,12,2.05),rect(-28,19,56,18,2.05)]+[L('t',(-28,19+i*3.6,2.05),(28,19+i*3.6,2.05)) for i in range(1,5)]+f([fr(-30,2,60,36,-.05)]+[L('t',(-26,-.06,8+i*6),(26,-.06,8+i*6)) for i in range(5)]+[fr(x-2.2,z-2.2,4.4,4.4,-.08,'a' if k%3==0 else '') for k,(x,z) in enumerate([(-20,32),(-12,26),(-12,20),(-4,32),(4,14),(4,26),(12,20),(12,8),(20,32),(20,14)])]+[L('t',(-4,-.07,30),(-4,-.07,8)),L('t',(4,-.07,24),(4,-.07,16))]))
# 자나두
au=[]
for i in range(4): au+=rack(20,24,66,[(5+j*7.4,5.6,'a' if (i+j)%5==1 else '') for j in range(8)],x=i*24)
A['xaaurora']=render(au,yaw=-26,pitch=18,lines=[('',[(10+i*24,4,66),(14+i*24,2,72),(24+i*24,2,73),(30+i*24,2,72),(34+i*24,4,66)]) for i in range(3)]+[circ(6+i*24+k*4,.45,8+j*7.4,.9,'y',10) for i in range(4) for j in range(8) for k in range(3)])
pc=[box(0,0,0,76,46,1.6),box(12,8,1.6,52,30,1.2)]+[box(64,12+i*3.2,2,14,1.2,.8) for i in range(7)]
A['xachip']=render(pc,yaw=-28,pitch=40,lines=[('a' if k==0 else 't',[(14+u*48,14+k*4+1.7*sin(u*4*pi)*(1 if k%2 else -1),2.85) for u in np.linspace(0,1,50)]) for k in range(6)]+[circ(22+i*12,34.6,2.85,2) for i in range(4)]+[L('',(78,12.6+i*3.2,2.4),(92,8+i*4.4,1)) for i in range(7)])
A['xapenny']=render([box(0,0,10,70,2.4,44),box(31,2.4,2,8,2,14),ext(rrect(30,18,3),1.6).at(35,4,0)],yaw=-26,pitch=14,lines=[fr(2,12,66,40,-.05),L('t',(26,-.06,12),(26,-.06,52))]+[L('t',(5+(i%3)*2,-.06,48-i*4),(12+(i*5)%9+(i%3)*2,-.06,48-i*4)) for i in range(9)]+[L('t',(30,-.06,44-i*9),(65,-.06,44-i*9)) for i in range(4)]+[fr(36,41.5,5,5,-.08,'a'),fr(46,32.5,5,5,-.08,''),fr(56,14.5,5,5,-.08,'a'),fr(46,23.5,5,5,-.08,''),L('',(41,-.07,44),(41,-.07,44))]+[L('',(58.5,-.07,44),(58.5,-.07,19.5))])
# 인플렉션
ti=[box(0,0,0,70,44,20),box(-3,-1.6,0,3,3,20),box(70,-1.6,0,3,3,20),box(8,-1,6,26,1,9,'a')]
A['iftiqker']=render(ti,yaw=-30,pitch=24,lines=[circ(44+i*8,-.05,10.5,2.4,'y') for i in range(3)]+[('a',[(10+22*u,-1.05,10.5+3*np.exp(-((u-.5)/.12)**2)-1) for u in np.linspace(0,1,40)])]+[circ(35,22,20.05,11,'z',40),circ(35,22,20.05,3,'z',20)]+[('t',[(35+3*cos(a),22+3*sin(a),20.05),(35+11*cos(a),22+11*sin(a),20.05)]) for a in np.arange(8)*pi/4])
rf=[tube(9,8,34,n=40).rot('y',90).at(0,0,14),cyl(9,1.4,ax='x').at(-1.4,0,14),cyl(9,1.4,ax='x').at(34,0,14),box(-4,-10,0,42,20,4),box(58,-8,4,22,16,20),box(-34,-8,6,22,16,16)]
A['ifrf']=render(rf,yaw=-28,pitch=22,lines=[('a',[(-12,0,14),(58,0,14)])]+[('t',[(17+(20+8*k)*sin(t)*.7,-20-6*k,14+(20+8*k)*cos(t)*.9) for t in np.linspace(-.7,.7,16)]) for k in range(3)])
gr=[cyl(13,3,n=44),cyl(13,3,n=44).at(0,0,62),tube(7,6,56,n=36).at(0,0,3)]+[cyl(1.2,59,n=10).at(11*cos(a),11*sin(a),3) for a in np.arange(4)*pi/2+.5]+[tube(3,2,8).rot('x',90).at(0,-6,20),tube(3,2,8).rot('x',90).at(0,-6,46)]
A['ifgrav']=render(gr+[box(22,-10,0,20,20,34)],yaw=-26,pitch=16,lines=[('a',[(3*cos(t),-7.2,33+3*sin(t)) for t in np.linspace(0,2*pi,20)]),L('a',(0,-7.2,30),(0,-7.2,14)),L('a',(0,-7.2,14),(-1.6,-7.2,17)),L('a',(0,-7.2,14),(1.6,-7.2,17))]+[fr(24,6+i*9,16,7,-10.05) for i in range(3)])
sq=[box(-26,-20,0,52,40,3),box(-8,-8,14,16,16,16),tube(7,5,12).at(0,0,32),tube(7,5,9).at(0,0,3),box(-24,-6,14,9,12,12),box(15,-6,14,9,12,12)]
A['ifsqale']=render(sq,yaw=-34,pitch=24,lines=[('a',[(-6+i*3,-8.05,17+j*2.6),(-5.2+i*3,-8.05,17+j*2.6)]) for i in range(5) for j in range(5)]+[('t',[(-15,0,20),(-8,0,22)]),('t',[(15,0,20),(8,0,22)])]+[('t',[(-24+i*6+.6*cos(t),-17+.6*sin(t),3.05) for t in np.linspace(0,2*pi,8)]) for i in range(9)])
lt,f=laptop(62,42,2,112); A['ifsoft']=render(lt+[box(44,-6,0,22,40,30)],yaw=-30,pitch=22,lines=[rect(-9,4,18,12,2.05),rect(-27,19,54,18,2.05)]+[fr(46,3+i*6.6,18,5,-6.05,'a' if i==2 else 't') for i in range(4)]+f([fr(-29,2,58,36,-.05),fr(-25,8,18,24,-.06),fr(7,8,18,24,-.06,'a'),L('',(-7,-.06,20),(7,-.06,20)),L('',(7,-.06,20),(4,-.06,22)),L('',(7,-.06,20),(4,-.06,18))]+[L('t',(-22,-.07,12+i*4),(-11,-.07,12+i*4)) for i in range(5)]+[circ(11+i*5,-.07,13+j*5,1.2,'y',10) for i in range(3) for j in range(4)]))
# 퀀텀 컴퓨팅
w,q=wafer(0,30,20,4,hot={(9,1),(10,1)}); A['qutfln']=render(w+[box(36,-34,0,36,16,1.4),box(40,-31,1.4,28,10,1,'a')],yaw=26,pitch=44,lines=q+[('t',[(42+u*24,-26+1.6*sin(u*2*pi),2.45) for u in np.linspace(0,1,30)]),('t',[(42+u*24,-26-1.6*sin(u*2*pi),2.45) for u in np.linspace(0,1,30)])])
bt=[box(-22,-12,0,44,24,10)]+[cyl(1,12,n=10).rot('x',90).at(-18+i*6,-12,3) for i in range(7)]+[cyl(1,12,n=10).rot('x',-90).at(-18+i*6,12,3) for i in range(7)]+[tube(3.4,2,8,ax='x').at(22,0,5),lathe([(10,0),(10,2),(6,2),(6,10),(0,10)],36).at(44,-16,0),cyl(2.4,.4,'a').at(44,-16,10)]
A['qulsi']=render(bt,yaw=-30,pitch=30,lines=[('a',[(30,0,5),(62,0,5)]),rect(-19,-9,38,18,10.05)]+[('t',[(44+3*cos(a),-16+3*sin(a),0),(44+3*cos(a),-16+3*sin(a),-12)]) for a in np.arange(3)*2*pi/3])
dc=[box(0,0,0,56,46,18),box(0,0,19,56,46,18),box(2,2,-2,6,42,2),box(48,2,-2,6,42,2)]
A['qudirac']=render(dc,yaw=-32,pitch=22,lines=[circ(12,-.05,28,4,'y'),circ(12,-.05,28,1.4,'y',c='a')]+[L('t',(22+i*3.6,-.05,22),(22+i*3.6,-.05,34)) for i in range(9)]+[fr(4,4,20,10,-.05),('a',[(5+18*u,-.06,9+3*sin(u*9)*cos(u*23)) for u in np.linspace(0,1,50)])]+[circ(32+i*7,-.05,9,2,'y') for i in range(3)])
qr=[box(0,0,0,50,30,1.4),box(18,8,1.4,16,14,3,'a'),box(-4,10,1.4,12,10,7),box(42,4,1.4,8,22,3)]+[box(6+i*4,2,1.4,2.4,4,1.4) for i in range(9)]
A['quqrng']=render(qr,yaw=-30,pitch=36,lines=[rect(20,10,12,10,4.45)]+[('t',[(22+(i*7)%9,12+(i*5)%7,4.5),(23+(i*7)%9,12+(i*5)%7,4.5)]) for i in range(10)]+[L('t',(8,14+i*1.6,1.45),(18,12+i*2,1.45)) for i in range(4)]+[L('t',(34,11+i*2.4,1.45),(42,8+i*4,1.45)) for i in range(4)])
# 디테일 보강 (12-22)
su=rack(30,34,78,[(42+i*7,5.6,'') for i in range(4)])+[box(4,-1.4,8,22,1.4,28,'a'),box(48,-6,0,30,30,3),box(52,-2,3,22,22,1.4),box(58,4,4.4,10,10,1.2,'a')]
A['iqsup']=render(su,yaw=28,pitch=20,lines=[fr(7,11,16,22,-1.45),circ(15,-1.45,22,5,'y')]+[L('t',(53+i*2.6,-1.6,4.45),(59+i*1.1,4,4.45)) for i in range(8)]+[L('t',(53+i*2.6,19.6,4.45),(59+i*1.1,14,4.45)) for i in range(8)]+[L('t',(3,5+i*6,78.05),(27,5+i*6,78.05)) for i in range(5)])
tl=[box(0,0,0,66,66,1.6)]+[box(8+i*26,8+j*26,1.6,24,24,1.6,'a' if (i,j)==(1,0) else '') for i in range(2) for j in range(2)]
A['rgtile']=render(tl,yaw=-36,pitch=40,lines=[circ(13+i*26+a*7,13+j*26+b*7,3.25,2) for i in range(2) for j in range(2) for a in range(3) for b in range(3)]+[L('a',(32,14+k*6+j*26,2.6),(34,14+k*6+j*26,2.6)) for j in range(2) for k in range(3)]+[L('t',(3+i*5,1,1.65),(9+i*4.3,8,1.65)) for i in range(12)]+[L('t',(3+i*5,65,1.65),(9+i*4.3,58,1.65)) for i in range(12)])
cq=[cyl(15,44,n=48).at(0,0,16),cyl(18,3,n=48).at(0,0,60),box(-26,-2,60,4,4,6),box(22,-2,60,4,4,6),box(-26,-3,63,52,6,4)]+[box(x-2,-2,0,4,4,60) for x in (-24,24)]
A['rgquanta']=render(cq+[box(42,-14,0,24,28,56)],yaw=-28,pitch=18,lines=[fr(44,4+i*8.4,20,6.6,-14.05,'a' if i in (2,3) else 't') for i in range(6)]+[circ(47+k*4,-14.05,7.3+i*8.4,1,'y',10) for i in range(6) for k in range(4)]+[('a' if k==1 else 't',[(44+k*4,-4+k*3,56),(38+k*2,-4+k*3,74+k*2),(12+k*2,-4+k*2,74+k*2),(4+k*2,-3+k*2,63)]) for k in range(3)])
tb=[cyl(38,1.6,n=60)]+[box(-23+i*16,-23+j*16,1.6,14,14,1.4,'a' if (i,j)==(1,1) else '') for i in range(3) for j in range(3)]
A['qbtile']=render(tb,yaw=-30,pitch=42,lines=[L('t',(-23+i*16+1.5+k*2.8,-23+j*16+1.5,3.05),(-23+i*16+1.5+k*2.8,-23+j*16+12.5,3.05)) for i in range(3) for j in range(3) for k in range(5)]+[L('t',(-23+i*16+1.5,-23+j*16+1.5+k*2.8,3.05),(-23+i*16+12.5,-23+j*16+1.5+k*2.8,3.05)) for i in range(3) for j in range(3) for k in range(5)]+[L('a',(-9+i*16,-18+j*16+k*3,2.6),(-7+i*16,-18+j*16+k*3,2.6)) for i in range(2) for j in range(3) for k in range(2)])
# 디테일 보강 2 (12-22)
ap=[cyl(17,40,n=48).at(-34,0,0),cyl(20,3,n=48).at(-34,0,40),box(-4,-24,0,58,48,3),box(0,-20,3,50,40,1.4)]
A['qnapollo']=render(ap+[box(8+i*13,-14+j*10,4.4,9,7,1,'a' if (i+j)%3==0 else '') for i in range(3) for j in range(3)]+[box(60,-20,0,18,40,46)],yaw=-30,pitch=30,lines=[L('t',(2,-14+j*10+3.5,4.45),(48,-14+j*10+3.5,4.45)) for j in range(3)]+[sd(-17+i*0,4+k*8,34,6,59.95) for i in (0,) for k in range(5)]+[('a',[(-14,0,43),(0,0,52),(14,0,46),(22,0,6)])])
sw=[box(0,0,0,80,40,1.6),box(10,6,1.6,60,28,1),box(28,9,2.6,24,1.6,.8,'a'),box(28,29.4,2.6,24,1.6,.8,'a')]
A['xaswitch']=render(sw,yaw=-28,pitch=42,lines=[('',[(10,15,2.65),(20,15,2.65),(26,14,2.65),(54,14,2.65),(60,18,2.65),(64,19,2.65),(70,15,2.65)]),('a',[(10,25,2.65),(20,25,2.65),(26,26,2.65),(54,26,2.65),(60,22,2.65),(64,21,2.65),(70,25,2.65)]),L('t',(14,1,1.65),(28,9.8,3.4)),L('t',(66,1,1.65),(52,9.8,3.4)),L('t',(14,39,1.65),(28,30.2,3.4)),L('t',(66,39,1.65),(52,30.2,3.4)),L('',(-14,15,1.6),(0,15,2)),L('',(-14,25,1.6),(0,25,2)),L('',(80,15,2),(94,15,1.6)),L('a',(80,25,2),(94,25,1.6))])
bk=[box(0,0,0,84,50,1.6)]+[box(8+i*26,16,1.6,18,18,2.4,'a' if i==1 else '') for i in range(3)]+[box(11+i*26,19,4,12,12,1) for i in range(3)]+[box(6+i*12,42,1.6,8,5,4) for i in range(6)]
A['xaback']=render(bk,yaw=-30,pitch=38,lines=[L('a',(26+i*26,20+k*3,1.65),(34+i*26,20+k*3,1.65)) for i in range(2) for k in range(4)]+[L('t',(10+i*4,34,1.65),(10+i*4,42,1.65)) for i in range(17)]+[L('t',(12+i*4,3,1.65),(12+i*4,15,1.65)) for i in range(16)])
p1,q1=fab(74,40,13,0,0,9,3)
A['xaincep']=render(p1+[box(-30,2,0,26,34,22),box(-30,2,22,26,34,1.4),box(22,-13,0,26,12,6,'a')],yaw=26,pitch=26,lines=q1+[fr(-28+i*6,2+j*7,4.6,5,1.95) for i in range(4) for j in range(3)]+[rect(-38,-22,122,72,0)])
pk=[box(0,0,0,60,48,2.4),box(8,6,4.2,44,36,2),box(12,9,8,16,14,2,'a'),box(32,9,8,16,14,2),box(12,25,8,36,14,2)]
bal=lambda x0,y0,z,nx,ny,sx,sy,r=.8:[cyl(r,1.8,n=10).at(x0+i*sx,y0+j*sy,z) for i in range(nx) for j in range(ny)]
A['qupack']=render(pk+bal(12,9,2.4,8,6,5.2,6)+bal(14,11,6.2,7,5,5.2,6,.6),yaw=-34,pitch=24,lines=[rect(14,27,32,10,10.05),rect(34,11,12,10,10.05)]+[L('a',(14+i*2.4,11,10.05),(14+i*2.4,21,10.05)) for i in range(6)])
nw=[rbox(74,48,14,4).at(37,24,0),box(8,8,14,32,32,1,'a')]
A['quneura']=render(nw,yaw=-32,pitch=36,lines=[('a',[(24+(5+2.1*t/(2*pi))*cos(t),24+(5+2.1*t/(2*pi))*sin(t),15.05) for t in np.linspace(0,2*pi*4,140)]),L('a',(24+13.4,24,15.05),(46,24,15.05))]+[rect(46,10+i*7,18,5,14.05) for i in range(4)]+[circ(10+i*8,-.05,7,2,'y') for i in range(3)]+[fr(40,4,24,6,-.05)])
MAP={}
