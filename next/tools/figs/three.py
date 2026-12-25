"""BHP 광산, 샤오미 폰, 노보 약: python3 three.py <이름> <px> <ss>"""
import sys; sys.path[:0]=[str(__import__('pathlib').Path(__file__).parent),str(__import__('pathlib').Path(__file__).parent.parent/'art3d')]
import shell3d as K; from shell3d import *
class Z: MAT={}
S=K.S
Z.MAT.update(cu=(203,132,92),cu2=(226,170,136),rock=(214,208,198),rk2=(198,190,178),yel=(236,184,64),pcb=(60,108,112),gold=(214,178,104),blk=(44,50,64),tab=(250,250,252),foil=(196,206,220),scr=(28,40,66),amb=(232,168,44),pw=(232,238,246))
def bhp():
    S.clear(); D=92; cx,rx,ry=98,90,80; n=121; A=np.linspace(0,math.pi,n); steps=8; dz=4.3
    prof=[(1,1.6)]; r=1
    for i in range(steps): prof+= [(r-.012,1.6-(i+1)*dz),(r-.012-.088,1.6-(i+1)*dz)]; r-=.1
    prof+=[(0,1.6-steps*dz)]
    def rr(a,q): j=1+.035*math.sin(3*a+1)+.02*math.sin(7*a); return (cx+rx*q*j*math.cos(a),ry*q*j*math.sin(a))
    for i in range(len(prof)-1):
        (q0,z0),(q1,z1)=prof[i],prof[i+1]; v=[(*rr(a,q),z) for q,z in ((q0,z0),(q1,z1)) for a in A]; m=M(v,[[k,k+1,n+k+1,n+k] for k in range(n-1)]); add(m,'rk2' if abs(z1-z0)>.1 else ('cu2' if i>9 else 'rock'))
    def edge(a):
        x,y=math.cos(a),math.sin(a); t=min(((200-cx)/x) if x>1e-6 else 1e9,(-cx/x) if x<-1e-6 else 1e9,(D/y) if y>1e-6 else 1e9); return cx+x*t,y*t
    AA=sorted(set(list(A)+[math.atan2(D,200-cx),math.atan2(D,-cx)])); m=len(AA); v=[(*rr(a,1),1.6) for a in AA]+[(*edge(a),1.6) for a in AA]; add(M(v,[[k,m+k,m+k+1,k+1] for k in range(m-1)]),'land')
    surf(200,400,0,D,lambda x,y:1.6 if x<338 else (1.6-4.6*min(1,(x-338)/3) if x<341 else -3),200,8,'land')
    # 앞 단면
    B=-46; px=[];
    for q,z in prof: px.append((rr(math.pi,q)[0],z))
    for q,z in prof[::-1]: px.append((rr(0,q)[0],z))
    xs=np.linspace(0,400,900); top=[(x,float(np.interp(x,[p[0]+i*1e-4 for i,p in enumerate(px)],[p[1] for p in px])) if 0<=x<=200 and px[0][0]<=x<=px[-1][0] else 1.6 if x<339 else -.2) for x in xs]
    La=smooth([(0,-9),(100,-13),(200,-10),(300,-11),(400,-14)]); Lb=smooth([(0,-22),(100,-26),(200,-22),(300,-25),(400,-24)]); Lc=smooth([(0,-36),(120,-39),(240,-35),(400,-38)])
    f=lambda c,x:float(np.interp(x,[p[0] for p in c],[p[1] for p in c])); mn=lambda *a:min(a)
    strip(top,[(x,mn(f(La,x),t)) for x,t in top],0,c='s1'); strip([(x,mn(f(La,x),t)) for x,t in top],[(x,mn(f(Lb,x),t)) for x,t in top],0,c='s2'); strip([(x,mn(f(Lb,x),t)) for x,t in top],[(x,mn(f(Lc,x),t)) for x,t in top],0,c='s3'); strip([(x,mn(f(Lc,x),t)) for x,t in top],[(x,B) for x,_ in top],0,c='s4')
    ore=[(x,t) for x,t in top if 44<x<150]; o1=[(x,min(t-.0,-17+9*math.sin((x-44)/106*math.pi)**.6-2)) for x,t in ore]; o2=[(x,-17-23*math.sin((x-44)/106*math.pi)**.7) for x,t in ore]; Z.MAT['ore']=(206,146,110); strip(o1,[(x,min(a,b)) for (x,a),(_,b) in zip(o1,o2)],-.12,c='ore')
    def truck(x,y,z,yaw,k=1,load=1):
        q=G(); q.a('yel',loft([(X,[(-w,z0),(w,z0),(w,z1),(-w,z1)]) for X,w,z0,z1 in ((-4.6,2.1,3.6,6),(-1,2.3,2.8,6),(2.6,2.4,3.6,6.2),(4.4,2.3,6,6.5))])); q.a('yel',box(1.9,-2,1.6,3.4,4,2)); q.a('glass',box(3,-1.7,3.6,1.6,1.6,1.7)); q.a('blk',box(-4,-1.5,1.5,7,3,1),*[cyl(1.45,1.1,n=24).rot('x',90).at(X,Y,1.45) for X in (-2.9,3.2) for Y in (-1.3,2.5)]); q.a('gold',*[cyl(.7,.08,n=18).rot('x',90).at(X,-2.42,1.45) for X in (-2.9,3.2)])
        if load: q.a('cu',loft([(X,[(w*math.cos(t),5.7+h*math.sin(t)) for t in np.linspace(0,math.pi,12)]) for X,w,h in ((-4.2,1.4,.5),(-2.6,1.9,1.7),(.4,2,1.9),(2.4,1.6,.7))]))
        q.put(x,y,z,yaw,k)
    def bench(i,deg,off=.06): a=math.radians(deg); q=1-.1*i-.012-.045; x,y=rr(a,q); return x,y,1.6-(i+1)*dz,deg-90
    for i,d,l in ((0,150,1),(1,122,0),(2,64,1),(3,140,1),(4,96,0),(5,52,1),(1,40,1),(3,38,0)): x,y,z,w=bench(i,d); truck(x,y,z,w+(0 if l else 180),.8,l)
    def shovel(x,y,z,yaw,k):
        q=G(); q.a('blk',box(-3.4,-3,0,6.8,1.6,1.6),box(-3.4,1.4,0,6.8,1.6,1.6)); q.a('a',cyl(2.2,.7,n=30).at(0,0,1.6),box(-4,-2.8,2.3,7,5.6,4.6)); q.a('glass',box(1.6,-2.85,4.4,1.5,1.8,1.9)); q.a('a',box(0,-.5,0,11,1,.9).rot('y',-38).at(2.4,0,4)); q.a('m',box(0,-.35,0,8,.7,.7).rot('y',8).at(5.6,0,7.4)); q.a('blk',box(12.2,-1.5,4,2.6,3,2.8)); q.a('m',hose([(-1,0,6.9),(1.4,0,11.5),(11,0,10.8)],.12,'',6)); q.put(x,y,z,yaw,k)
    shovel(88,12,1.6-steps*dz,10,.9); truck(104,9,1.6-steps*dz,170,.8,1); x,y,z,w=bench(5,120); shovel(x,y,z,w,.62)
    # 나르는 띠와 공장
    q=G(); q.a('g',box(0,-1.2,0,46,2.4,.5).rot('y',-13)); q.a('m',*[box(i*7,-1.2,0,.5,.5,max(.6,i*7*math.sin(math.radians(13)))) for i in range(1,7)]); q.a('cu',box(.4,-.7,.5,45,1.4,.3).rot('y',-13)); q.put(186,34,1.8)
    q=G(); q.a('w',box(-6,-6,0,12,12,9)); q.a('d',box(-6.4,-6.4,9,12.8,12.8,.6)); windows(q,-5,5,-6,5,4); q.a('cu',lathe([(12,0),(1.4,8.4),(0,8.6)],60).at(16,0,0)); q.a('m',tube(12.6,12.2,.8,'',60).at(16,0,0)); q.put(233,34,1.7)
    q=G(); q.a('w',box(0,0,0,40,16,13)); q.a('a',box(-.3,-.3,10.4,40.6,16.6,1)); q.a('g',ext([(0,0),(40,0),(40,16),(0,16)],3,top=[(0,6),(40,6),(40,10),(0,10)]).at(z=13)); windows(q,2,38,0,5.6,11); q.a('d',*[box(4+i*12,-.1,0,5,.2,4.4) for i in range(3)]); q.a('w',*[cyl(1,5,n=22).at(6+i*9,8,15) for i in range(4)]); q.put(262,52,1.6,0,.92)
    q=G()
    for x,y,r in ((0,0,9.4),(20,3,7.4)): q.a('w',lathe([(r,0),(r,2.6),(r-.4,2.6),(r-.4,1.9),(0,1.9)],72).at(x,y,0)); q.a('sea2',lathe([(r-.5,2.1),(0,2.12)],72).at(x,y,0)); q.a('m',box(x-r,y-.5,3,2*r,1,.3),cyl(.8,2,n=18).at(x,y,2.4),box(x-r,y-.5,4,2*r,.08,.08))
    q.put(268,20,1.6)
    q=G(); rack(q,0,44,0,0,5,2.6,1,4); q.put(258,37,1.6,0,.9)
    # 구리판과 배
    q=G()
    for i in range(4):
        for j in range(2): q.a('cu',*[box(i*7,j*7,.5+l*1.25,5.6,5.4,1.25) for l in range(2+((i*3+j)%3))]); q.a('m',box(i*7+.6,j*7,0,.6,5.4,.5),box(i*7+4.2,j*7,0,.6,5.4,.5))
    q.put(307,13,1.6,0,.92); truck(318,44,1.6,0,.62,0)
    q=G(); crane(q,0,0,0,17,22,18); q.a('g',box(-3,-3,0,6,6,1.2)); q.put(330,52,1.6)
    surf(336,400,0,D,lambda x,y:-.2+wave(x,y),160,150,'sea'); strip([(x,-.2+wave(x,0)) for x in np.linspace(339,400,120)],[(x,-14) for x in np.linspace(339,400,120)],-.1,c='sea2')
    q=G().a('k',hull(76,15,5)); q.a('cu',hull(75.6,14.7,6.6,2).at(0,0,.5)) if 0 else q.a('g',hull(75.6,14.7,7,2.2).at(0,0,.5)); q.a('w',box(-35,-6,7.4,8,12,9),box(-34.6,-7,16.2,6.6,14,2.4)); [windows(q,-34.8,-27.2,-6,z,6) for z in (9,11.4,13.8)]; q.a('a',box(-34.8,-2,18.6,3,4,3.4)); q.a('d',*[box(-24+i*10.4,-5.4,7.3,8.8,10.8,1.5) for i in range(5)]); q.a('cu',*[box(-23+i*10.4+a*3.4,-4+b*3.6,8.8,2.8,3,1.5) for i in (1,2) for a in (0,1) for b in (0,1)]); q.put(374,38,-1.4,74,.92)
def xiaomi():
    S.clear(); W,H=74,158; OX=[0]; YAW=-32; add(box(-80,-130,-3,620,330,3),'pw'); rr2=lambda w,h,r,z,c,t:S.append((K.box and __import__('hlr').rbox(w,h,t,r).at(0,0,z),c)); from hlr import rbox
    def P(c,*ms): S.extend((m.rot('z',YAW).at(OX[0],0,0),c) for m in ms)
    OX[0]=444; z=0; P('w',rbox(W,H,2.2,11).at(0,0,0)); P('g',rbox(W-3,H-3,.3,10).at(0,0,2.2)); P('w',tube(14,13,.5,'',64).at(0,48,2.5)); 
    OX[0]=300; z=0; P('g',rbox(W,H,1.2,11).at(0,0,z)); fr=[]
    P('m',box(-W/2,-H/2+11,z,1.8,H-22,7),box(W/2-1.8,-H/2+11,z,1.8,H-22,7),box(-W/2+11,-H/2,z,W-22,1.8,7),box(-W/2+11,H/2-1.8,z,W-22,1.8,7)); 
    for sx in (-1,1):
        for sy in (-1,1): v=[]; a0=math.atan2(sy,sx)-math.pi/4; P('m',M([(sx*(W/2-11)+r*math.cos(a),sy*(H/2-11)+r*math.sin(a),z+h) for r,h in ((11,0),(11,7),(9.2,7),(9.2,0)) for a in np.linspace(a0,a0+math.pi/2,14)],[[i*14+k,i*14+k+1,((i+1)%4)*14+k+1,((i+1)%4)*14+k] for i in range(4) for k in range(13)]))
    P('blk',rbox(44,74,4.6,3).at(-9,-22,z+1.2)); P('g',rbox(40,70,.2,2).at(-9,-22,z+5.8)); P('a',box(-27,8,z+5.9,36,3.4,.12)); P('gold',box(-14,15,z+3,10,5,.6))
    P('w',rbox(16,28,4,3).at(25,-44,z+1.2)); P('gold',tube(5,3,.4,'',40).at(25,-44,z+5.2))
    OX[0]=146; z=4; P('pcb',rbox(W-8,48,1.3,3).at(0,46,z),rbox(18,70,1.3,2).at(24,-12,z)); 
    P('blk',rbox(17,17,1.9,.8).at(-12,40,z+1.3)); P('m',rbox(13,13,.2,.6).at(-12,40,z+3.2)); P('amb',rbox(14,20,2.2,.8).at(9,40,z+1.3),rbox(14,14,2.2,.8).at(9,61,z+1.3)); P('blk',rbox(11,.9,.2,.2).at(9,46,z+3.5),rbox(11,.9,.2,.2).at(9,43.6,z+3.5),rbox(11,.9,.2,.2).at(9,64,z+3.5))
    R=random.Random(4)
    for i in range(64): x,y=R.uniform(-30,30),R.uniform(25,67); 
    for x,y in [(X,Y) for X in np.arange(-31,-21,3.2) for Y in np.arange(26,68,3.6)]+[(X,26.5) for X in np.arange(-18,18,2.8)]+[(X,Y) for X in (19.6,22.6) for Y in np.arange(30,66,2.7)]+[(X,Y) for X in (19,24,29) for Y in np.arange(-42,16,5)]: P(('g','gold','blk')[int(x*3+y)%3],box(x,y,z+1.3,1.7,1.1,.8+.4*(int(x+y)%2)))
    P('g',rbox(10,9,1.6,.6).at(-12,59,z+1.3),rbox(9,8,1.6,.6).at(25,58,z+1.3),box(16,-46,z+1.3,16,5,2.4)); P('gold',box(20,-47,z+1.4,8,1.4,1.4))
    OX[0]=146; z=15; P('d',rbox(33,31,3,6).at(-22,-34,z-15)); 
    for x,y,r in ((-30,-27,6),(-15,-27,6),(-30,-41,6)): P('blk',cyl(r,5.4,n=56).at(x,y,1.4)); P('m',tube(r+.7,r,3.4,'',56).at(x,y,1.6)); P('glass',cyl(r*.62,.3,n=44).at(x,y,6.9))
    OX[0]=20; z=0; P('g',rbox(W-2,H-2,1.4,10).at(0,0,z)); P('scr',rbox(W,H,1.2,11).at(0,0,z+1.4)); P('b',*[rbox(12,12,.12,3).at(-23+i*15.4,-60+j*17,z+2.6) for i in range(4) for j in (0,)]); P('a',rbox(58,30,.12,4).at(0,16,z+2.6)); P('w',box(-22,20,z+2.75,26,2.4,.06),box(-22,14,z+2.75,36,1.4,.06)); P('w',box(-15,56,z+2.6,30,7,.08)); P('k',cyl(2,.14,n=30).at(0,72,z+2.6))
    OX[0]=146; z=4; P('m',*[box(8+3.2*i,-0.5+0,z+1.3,1.6,.5,.4) for i in range(0)]); P('g',tube(4.4,3.6,.5,'',36).at(24,14,z+1.3),rbox(9,14,1.4,.8).at(24,-30,z+1.3)); P('m',*[cyl(1.7,1.6,n=22).at(X,Y,z+1.3) for X,Y in ((-30,24.5),(30,24.5),(-30,67),(30,67),(24,-44))]); P('m',*[box(-19.4,33+i*1.5,z+1.32,.5,.8,.3) for i in range(10)],*[box(-4.8,33+i*1.5,z+1.32,.5,.8,.3) for i in range(10)])
    P('t',rbox(5,34,.3,1).at(-2,2,z+.2),rbox(9,5,1.2,.6).at(-2,-16,z+.2))
    OX[0]=300; P('m',*[cyl(1.5,2,n=20).at(X,Y,1.2) for X in (-31,31) for Y in (-60,-8,30,62)]); P('g',box(-30,20,1.2,60,.9,3),box(-30,58,1.2,26,.9,3),box(-4,20,1.2,.9,38,3)); P('m',*[box(-26,-54+i*6,7.05,34,.25,.05) for i in (1,2,3)]); P('g',tube(11,10,1,'',48).at(16,40,1.2),*[box(9+i*2.4,34,1.2,1,12,.8) for i in range(6)])
    OX[0]=444; P('m',tube(26,25.4,.2,'',90).at(0,-18,2.5),tube(23,22.4,.2,'',90).at(0,-18,2.5),tube(20,19.4,.2,'',90).at(0,-18,2.5),tube(17,16.4,.2,'',80).at(0,-18,2.5)); P('g',rbox(30,28,.6,6).at(-17,58,2.5)); P('m',*[tube(6,5.2,.8,'',44).at(X,Y,3.1) for X,Y in ((-24,64),(-9,64),(-24,51))],cyl(2.2,.7,n=26).at(-9,51,3.1))
    OX[0]=20; P('m',box(-9,-74.5,2.6,18,1.1,.1)); P('b',*[rbox(12,12,.12,3).at(-23+i*15.4,-41,2.6) for i in range(4)],rbox(27,22,.12,3).at(-15.5,-16,2.6),rbox(27,22,.12,3).at(15.5,-16,2.6)); P('m',*[box(4+i*4,-24,2.75,2.4,4+((i*5)%9),.06) for i in range(6)],box(-26,-22,2.75,14,1.2,.06),box(-26,-17,2.75,20,1.2,.06))

def novo():
    S.clear(); 
    def pen(x,y,c,yaw):
        q=G(); q.a('w',cyl(3.6,48,n=64,ax='x').at(-34,0,0)); q.a(c,cyl(3.66,13,n=64,ax='x').at(-20,0,0)); q.a('g',tube(3.9,3.5,1.6,'',64,ax='x').at(13,0,0)); q.a('glass',box(-2,-1.1,3.34,11,2.2,.4)); q.a('tab',box(1,-.9,3.6,3,1.8,.2)); q.a(c,lathe([(3.3,0),(3.5,.6),(3.5,5),(3.1,5.8),(0,5.8)],64,ax='x').rot('z',180).at(-34.4,0,0)); q.a('g',cyl(2.6,2,n=40,ax='x').at(-36,0,0))
        q.a('b',cyl(2.7,17,n=56,ax='x').at(14.6,0,0)); q.a('w',cyl(1.2,14,n=32,ax='x').at(15,0,0)); q.a('g',lathe([(2.5,0),(2.5,3.4),(1.2,4.4),(1,7),(0,7)],40,ax='x').at(31.4,0,0)); q.a('m',cyl(.16,6,n=10,ax='x').at(38,0,0)); q.a('m',*[lathe([(3.55,0),(3.75,.25),(3.55,.5)],56,ax='x').at(-32.4+i*1.1,0,0) for i in range(8)],*[box(16.4+i*1.5,-1.3,2.38,.18,1.5 if i%4 else 2.4,.05) for i in range(9)]); q.a('g',lathe([(2.75,0),(2.75,1.6)],48,ax='x').at(17.2,0,0),lathe([(2.75,0),(2.75,.4)],48,ax='x').at(30.6,0,0),box(-31,3.3,-.6,17,1.1,1.2)); q.put(x,y,4.2,yaw,1.02)
        q=G(); q.a(c,lathe([(3.9,0),(3.9,19),(3.4,20.4),(0,20.4)],64,ax='x')); q.a('w',box(3,-.4,3.6,13,.8,.6)); q.put(x+17,y-15,4,yaw-26)
    pen(50,34,'a',24); 
    q=G(); q.a('w',lathe([(5,0),(5.4,.8),(5.4,34),(5,35),(0,35)],72,ax='x').at(-22,0,0)); q.a('g',lathe([(5.9,0),(5.9,1),(5.5,1.3)],72,ax='x').at(12,0,0),lathe([(5.2,0),(5.2,13),(4.2,14.6),(0,14.6)],72,ax='x').at(13.4,0,0)); q.a('m',*[lathe([(5.2,0),(5.42,.2),(5.2,.4)],60,ax='x').at(15.4+i*1.3,0,0) for i in range(7)])
    from hlr import rbox
    q.a('glass',rbox(15,4.2,.3,1.6).at(1,0,5.2)); q.a('m',cyl(1.5,12,n=36,ax='x').at(-5,0,4.1),box(-4,-1.2,5.55,.2,2.4,.05),box(5,-1.2,5.55,.2,2.4,.05)); q.a('g',lathe([(4.4,0),(4.4,3),(3.6,3.8),(0,3.8)],64,ax='x').rot('z',180).at(-22,0,0)); q.a('m',*[box(-19+i*1.6,-1.8,5.2,.5,3.6,.25) for i in range(5)]); q.put(150,34,5.6,24,1.02)
    q=G(); q.a('g',box(-13,-7.5,0,26,15,2.2)); q.a('m',box(-11,-5.6,2.25,14,1,.06),box(-11,-3,2.25,20,.7,.06),box(-11,-1,2.25,20,.7,.06),box(-11,1,2.25,17,.7,.06)); q.put(172,14,0,-6)
    q=G(); q.a('w',cyl(11,24,n=80)); q.a('b',cyl(11.1,13,n=80).at(0,0,5)); q.a('w',box(-7,-11.3,8,14,.3,1.4)) if 0 else None; q.a('g',lathe([(9.6,0),(9.6,1.6)],72).at(0,0,24)); q.a('w',lathe([(11.4,0),(11.4,7.4),(10.6,8.2),(0,8.2)],90).at(0,0,25.6)); q.a('g',*[box(11.3*math.cos(t)-.2,11.3*math.sin(t)-.2,26,.4,.4,6.6) for t in np.linspace(0,2*math.pi,60)]); q.put(238,50,0)
    tab=lambda:lathe([(0,0),(3,.1),(4,.8),(4,2),(3,2.7),(0,2.8)],48).sc(1.25,.8,1)
    R=random.Random(2)
    for x,y in ((250,24),(261,31),(256,13),(243,17),(268,19),(234,26),(272,30)): add(tab().rot('z',R.uniform(0,180)).at(x,y,0),'tab')
    def bl(x,y,yaw,c,z=0):
        from hlr import rbox; q=G(); q.a('foil',rbox(38,62,.7,3)); 
        for i in range(2):
            for j in range(5): q.a('g',lathe([(5.4,0),(5,2.6),(3.8,3.8),(0,4)],40).sc(1.2,.8,1).at(-9+i*18,-23+j*11.5,.7)); q.a(c,lathe([(3.4,0),(3,.3),(0,.34)],36).sc(1.2,.8,1).at(-9+i*18,-23+j*11.5,4.6))
        q.put(x,y,z,yaw,.86)
    bl(352,42,58,'b'); bl(346,33,30,'a',5.4) if 0 else None
    for x,y in ((322,14),(334,9),(378,16),(390,24)): add(tab().rot('z',R.uniform(0,180)).at(x,y,0),'tab')
    add(box(-60,-60,-3,520,240,3),'pw')
