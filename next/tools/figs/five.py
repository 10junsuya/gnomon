"""폭스바겐, BYD, 텐센트, 로슈, 아스트라제네카 모형 → 선 그림"""
import sys; sys.path[:0]=[str(__import__('pathlib').Path(__file__).parent),str(__import__('pathlib').Path(__file__).parent.parent/'art3d')]
import shell3d as K, linework as L, hlr, json, time
from shell3d import *
from hlr import rbox, loft, ringx
S=K.S; LN=[]
def wheel(g,x,y,r,w=1.1,sp=5):
    q=lambda m:m.rot('x',90).at(x,y+w/2,r); g.a('w',q(lathe([(r*.72,0),(r,.12),(r,w-.12),(r*.72,w)],44))); g.a('m',q(lathe([(r*.66,w-.3),(0,w-.28)],36)),q(tube(r*.7,r*.64,.12,'',40).at(0,0,w-.1)),*[q(box(-r*.05,r*.16,w-.26,r*.1,r*.48,.14).rot('z',360/sp*i)) for i in range(sp)],q(cyl(r*.15,.25,n=18).at(0,0,w-.24)))
def auto(kind):
    """옆모습 (x, 지붕선, 아랫선), 유리 자리, 바퀴"""
    q=G(); 
    if kind=='hatch': B=[(-9,2.6,5.2),(-8.7,1.6,6),(-6,1.2,6.3),(0,1.2,6.1),(4.6,1.3,5.7),(8,1.5,4.9),(9.1,2.4,4)]; C=[(-8.4,6.2),(-7.2,9.2),(-3,10.1),(1,9.7),(5.2,6)]; W=(-5.6,5.9,1.75)
    elif kind=='sedan': B=[(-11.4,2.6,5.2),(-11,1.6,5.9),(-6,1.2,6),(0,1.2,5.8),(5.6,1.3,5.4),(10,1.5,4.5),(11.2,2.4,3.6)]; C=[(-8.6,5.9),(-5,8.6),(-1.6,9.1),(1.6,8.6),(6,5.4)]; W=(-7,7,1.85)
    else: B=[(-9.6,2.4,4.8),(-9.2,1.4,5.6),(-6,1,5.6),(0,1,5),(5,1.1,5),(8.6,1.2,4.1),(9.8,2,3)]; C=[(-8.8,5.3),(-4.6,7.3),(-1.4,7.9),(1.2,7.4),(4.8,4.9)]; W=(-6,6.2,1.8)
    f=lambda P,i,x:float(np.interp(x,[p[0] for p in P],[p[i] for p in P])); x0,x1=B[0][0],B[-1][0]; secs=[]
    for u in np.linspace(0,1,40):
        x=x0+u*(x1-x0); w=4*(1-.30*abs(2*u-1)**5); zb,zt=f(B,1,x),f(B,2,x); secs.append((x,[(-w*.9,zb),(w*.9,zb),(w,zb+.5*(zt-zb)),(w*.93,zt-.25),(w*.8,zt),(-w*.8,zt),(-w*.93,zt-.25),(-w,zb+.5*(zt-zb))]))
    q.a('w',loft(secs,crease=24)); g2=[]
    for x in np.linspace(C[0][0],C[-1][0],26):
        zt=f(C,1,x); zb=f(B,2,x)-.4; w=3.35-.55*max(0,(zt-6)/4); g2.append((x,[(-3.6,zb),(3.6,zb),(w,max(zt-.35,zb+.05)),(w*.85,max(zt,zb+.1)),(-w*.85,max(zt,zb+.1)),(-w,max(zt-.35,zb+.05))]))
    q.a('w',loft(g2,crease=24))
    for x in W[:2]: wheel(q,x,-3.6,W[2]); wheel(q,x,4.1,W[2])
    a,b=C[0][0]+1.6,C[-1][0]-1.7; m=(a+b)/2-.2
    side=lambda x,z:(x,-3.62+.55*max(0,(z-6)/4)+.0,z)
    def glass(xa,xb):
        zb=max(f(B,2,xa),f(B,2,xb))+.25; ta,tb=f(C,1,xa)-.75,f(C,1,xb)-.75; return [side(xa,zb),side(xa+.1,max(ta,zb+.2)),side((xa+xb)/2,f(C,1,(xa+xb)/2)-.7),side(xb-.1,max(tb,zb+.2)),side(xb,zb),side(xa,zb)]
    lines=[('',glass(a,m-.2)),('',glass(m+.2,b))] if kind!='sport' else [('',glass(a+.8,b))]
    y=-4.03; lines+=[('t',[(m,y,f(B,2,m)-.3),(m-.05,y,2)]),('t',[(b+.3,y,f(B,2,b)-.4),(b+.1,y,2.2)]),('t',[(m-1.7,y,f(B,2,m)-1.1),(m-.6,y,f(B,2,m)-1.1)]),('t',[(W[0]+2.6,y,1.9),(W[1]-2.6,y,1.9)])]
    if kind!='sport': lines.append(('t',[(a+.2,y,f(B,2,a)-.4),(a+.5,y,3.4)])); lines.append(('t',[(b-.8,y,f(B,2,b)-1.1),(b+.0,y,f(B,2,b)-1.1)]))
    q.lines=lines; return q
def place(q,x,y,z=0,yaw=0,k=1):
    q.put(x,y,z,yaw,k); a=math.radians(yaw)
    for c,p in getattr(q,'lines',[]): LN.append((c,[((X*math.cos(a)-Y*math.sin(a))*k+x,(X*math.sin(a)+Y*math.cos(a))*k+y,Z*k+z) for X,Y,Z in p]))
def vw():
    # 여덟 칸. 칸마다 26
    P=[13+26*i for i in range(8)]; Y=-28
    place(auto('hatch'),P[0]+3,14,0,Y,.98); place(auto('hatch'),P[0]-4,30,0,Y,.6)
    place(auto('sedan'),P[1],14,0,Y,.92); place(auto('sport'),P[2],14,0,Y,1)
    q=G(); q.a('w',loft([(x,[(-3.9,z0),(3.9,z0),(3.9,z1),(3.5,z2),(-3.5,z2),(-3.9,z1)]) for x,z0,z1,z2 in ((2.4,2,12,13.4),(3.2,1.6,12.6,14),(7.4,1.6,11.6,12.8),(9,1.6,8,8.6),(9.3,1.8,4,4.4))],crease=24)); q.a('g',box(-13,-1.7,2.6,16,3.4,1.1)); q.a('m',box(-7,-3.8,1.5,6,1.4,2.2),cyl(.8,6,n=18,ax='x').at(-7,3,2.6),box(-12.6,-2.6,3.7,4,5.2,.5)); 
    for x in (5.8,-9.4,-5): wheel(q,x,-3.5,1.9,1.3,8); wheel(q,x,4,1.9,1.3,8)
    q.lines=[('',[(4,-3.95,8),(4,-3.95,11.6),(7,-3.95,11.2),(8.2,-3.95,8),(4,-3.95,8)]),('t',[(3.6,-3.95,12),(3.6,-3.95,3.4)]),('',[(7.55,-3.1,11.5),(7.55,3.1,11.5),(9.05,3.1,8.3),(9.05,-3.1,8.3),(7.55,-3.1,11.5)])]+[('t',[(9.32,-2.6,z),(9.32,2.6,z)]) for z in (3,3.8,4.6,5.4,6.2)]; place(q,P[3],14,0,Y,.92)
    q=G(); q.a('w',*[box(-7+i*.5,-9+i*.5,i*.35,14,18,.35) for i in range(3)]); q.a('m',*[box(-4.5+0,5.6-j*1.7,1.06,(11 if j%3 else 6),.35,.03) for j in range(8)],box(-3,-6.6,1.06,6,.3,.03)); q.a('w',lathe([(2.6,0),(2.6,.7),(1.5,.7),(1.5,0),(2.6,0)],40).at(-1,-12.5,0),rbox(4.4,7.4,1.3,1.6).at(3.4,-13,0)); q.a('m',*[cyl(.75,.15,n=22).at(3.4,-13+(i-1)*2,1.3) for i in range(3)]); place(q,P[4],18,0,-24,.86)
    q=G(); q.a('w',rbox(21,14,2.2,1.4)); q.a('g',*[box(-9.4+i*3.2,-5.8+j*6,2.2,2.7,5.5,1.1) for i in range(6) for j in range(2)]); q.a('m',*[box(-9.4+i*3.2+.4+n*.62,-5.5+j*6,3.3,.12,4.9,.05) for i in range(6) for j in range(2) for n in range(4)],box(-9.8,-.25,2.2,19.4,.35,1.3)); q.a('m',cyl(.6,2,n=18,ax='x').at(10.4,-2,1.3),cyl(.6,2,n=18,ax='x').at(10.4,2,1.3)); place(q,P[5],14,0,-30,.94)
    q=G(); q.a('w',rbox(17,12,1.2,1)); q.a('g',rbox(5.4,5.4,.7,.3).at(-2.4,.6,1.2)); q.a('m',rbox(3.6,3.6,.15,.2).at(-2.4,.6,1.9)); q.a('g',*[rbox(2.6,1.7,.5,.2).at(4.2,3.4-i*2.3,1.2) for i in range(4)],*[box(-7.6+i*2.3,-7.4,.2,1.9,2,1.6) for i in range(6)]); q.a('m',*[box(-7.4+i*1.1,4.6,1.2,.6,.4,.3) for i in range(9)],*[box(-7.6,-3.4+i*.95,1.2,.4,.55,.3) for i in range(8)],*[box(-5.8+i*.62,-2.6,1.22,.25,.4,.1) for i in range(11)],*[box(-5.8+i*.62,3.5,1.22,.25,.4,.1) for i in range(11)]); place(q,P[6],14,0,-30,1.0)
    q=G(); [q.a('w' if j==0 else 'w',box(-6+a*4.4,-3+b*4.4,c*3.4,4,4,3)) for j,(a,b,c) in enumerate(((0,0,0),(1,0,0),(2,0,0),(0,1,0),(1,1,0),(2,1,0),(0,1,1),(1,1,1),(0,1,2)))]; q.a('m',*[box(-6+a*4.4+1.7,-3.03+b*4.4,c*3.4,.6,.05,3) for a,b,c in ((0,0,0),(1,0,0),(2,0,0),(0,1,1),(1,1,1),(0,1,2))]); place(q,P[7]-1,14,0,-30,.98)
    return dict(yaw=0,pitch=24,w=1020,h=118,ext=(0,208))
def byd():
    # 차를 싣는 배: 옆을 잘라 갑판마다 실린 차
    q=G(); Lh=150; H=13; q.a('w',hull(Lh,26,6.5,0))
    for d in range(4): z=6.5+d*7; q.a('w',box(-66,-12.4,z,122,24.8,.7)) 
    q.a('w',box(-73,-12.6,6.5,8,25.2,30)); q.a('w',ext([(56,-12.4),(66,-8),(71,0),(66,8),(56,12.4)],28).at(z=6.5)); q.a('w',box(-73,-12.6,34.5,129,25.2,1)); q.a('w',box(-66,11.6,7,122,.8,28))
    q.a('m',*[box(x,-12.2,z+.7,.5,.5,6.3) for x in np.arange(-56,56,15.7) for z in (6.5,13.5,20.5,27.5)])
    q.a('w',box(34,-11,35.5,13,22,6),box(35,-12.6,41.5,10,25.2,3)); windows(q,35,46,-11,38,8); windows(q,36,44.5,-12.6,42.4,6); q.a('g',box(-60,-4,35.5,11,8,6),box(-59.6,-3.6,41.5,3,3,3)); q.a('m',cyl(.35,9,n=10).at(40,0,44.5),*[box(-40+i*13,-9,35.5,3,3,1.6) for i in range(5)],*[box(-40+i*13,5,35.5,3,3,1.6) for i in range(5)]); q.a('m',box(-73,-12.7,37,129,.12,.12),*[box(x,-12.7,35.5,.12,.12,1.6) for x in np.arange(-73,56,5)])
    for d in range(4):
        for i in range(9):
            c=auto(('hatch','sedan')[(i+d)%2]); x,z=-58+i*13.7+(d%2)*1.2,7.2+d*7
            if x>52: continue
            for m,cc in c.p: q.p.append((m.cp().sc(.55,.55,.55).at(x,-8.8,z),cc if d*9+i not in () else 'a'))
    q.lines=[('t',[(-72,-13.0,1.4),(48,-13.0,1.4)])]; q.a('w',box(-88,-6,3,16,12,.8).rot('y',0)); q.a('m',box(-74,-6,4,.4,.4,20),box(-74,5.6,4,.4,.4,20))
    place(q,118,28,-1.8,0,1)
    # 왼쪽 부두: 줄 서 있는 차, 공장 / 오른쪽: 내려서 전시장
    for i in range(4): place(auto(('hatch','sedan')[i%2]),18,8+i*11,.4,0,.62)
    q=G(); q.a('w',box(0,0,0,40,20,13)); [q.a('w',ext([(0,0),(0,5),(9,0)],20).rot('x',90).at(1+i*13,20,13)) for i in range(3)]; q.a('m',*[box(4+i*12,-.1,0,7,.12,7) for i in range(3)],*[box(4+i*12,-.15,1.4+j*1.4,7,.1,.1) for i in range(3) for j in range(4)]); windows(q,2,38,0,9.6,12); place(q,-2,62,0,0,.9)
    q=G(); q.a('w',box(0,0,0,38,18,10),box(-1,-3,10,40,22,1.6)); q.a('m',*[box(1+i*6,-.1,.4,5.4,.12,9) for i in range(6)]); place(q,204,60,0,0,1)
    for x,y,k in ((210,26,'sedan'),(232,34,'hatch'),(222,46,'sedan')): place(auto(k),x,y,.4,-24,.8)
    q=G(); [tree(q,x,y,8) for x,y in ((198,66),(246,60),(250,48),(40,84),(46,72))]; place(q,0,0,0)
    LN.extend([('',[(-4,0,0),(34,0,0)]),('',[(198,0,0),(254,0,0)]),('',[(34,y,0) for y in np.linspace(0,58,20)]),('',[(198,y,0) for y in np.linspace(0,58,20)])]); R=random.Random(4)
    for _ in range(34): x,y=R.uniform(38,190),R.uniform(-1,12) if R.random()<.5 else R.uniform(46,74); l=R.uniform(4,9); LN.append(('t',[(x,y,-.5),(x+l,y,-.5)]))
    return dict(yaw=0,pitch=22,w=1020,h=280,ext=(-4,254))
def dev(q,w,h,t=1.6): q.a('w',rbox(w,h,t,3)); q.a('m',rbox(w-1.6,h-1.6,.05,2.4).at(0,0,t))
def tencent():
    def spot(i): return 21+42*i
    # 1 결제: 네모 무늬 판과 폰, 영수증
    q=G(); dev(q,17,34); R=random.Random(8); n=11; q.a('g',rbox(13.4,13.4,.06,.6).at(0,2,1.65)); 
    for a in range(n):
        for b in range(n):
            cor=(a<3 and b<3) or (a<3 and b>n-4) or (a>n-4 and b<3)
            if not cor and R.random()<.45: q.a('m',box(-5.5+a*1,-3.5+b*1,1.72,.86,.86,.04))
    for a,b in ((0,0),(0,8),(8,0)): q.a('w',box(-5.5+a,-3.5+b,1.72,2.86,2.86,.04)); q.a('m',box(-5.5+a+.9,-3.5+b+.9,1.77,1,1,.04))
    q.a('m',box(-4,-10,1.66,8,1.1,.05),box(-2.6,-12.4,1.66,5.2,.7,.05),box(-3.4,11.5,1.66,6.8,1,.05)); place(q,spot(0)-3,24,0,-28,1)
    q=G(); q.a('w',ext([(-5,-9),(5,-9),(5,9),(4,8.2),(3,9),(2,8.2),(1,9),(0,8.2),(-1,9),(-2,8.2),(-3,9),(-4,8.2),(-5,9)],.2)); q.a('m',*[box(-3.8,-7+i*1.8,.22,(7.6 if i%3 else 4.6),.4,.03) for i in range(8)]); place(q,spot(0)+13,10,0,14,.8)
    # 2 중국 게임: 가로로 든 폰 속 전장, 게임 패드
    q=G(); q.a('w',rbox(38,18,1.6,3)); q.a('m',rbox(35,16.4,.05,2.2).at(0,0,1.6),tube(3.2,2.8,.06,'',36).at(-12.5,-3.4,1.66),cyl(1.4,.08,n=24).at(-12.5,-3.4,1.66),*[cyl(r,.06,n=26).at(x,y,1.66) for x,y,r in ((13,-4.4,2),(9.2,-1.6,1.2),(13.4,.6,1.2))],box(-15.4,5,1.66,6,.7,.05),box(8.4,5,1.66,6,.7,.05)); q.a('w',ext([(-5,-6),(1,-7),(5,-3),(6,3),(1,6),(-4,4),(-7,0)],.12).at(z=1.66),*[lathe([(1.1,0),(1.1,1.4),(.5,2.2),(0,2.2)],18).at(x,y,1.8) for x,y in ((-3,-2),(2,-3),(3,2),(-1,3))]); place(q,spot(1),20,0,-28,.96)
    # 3 광고: 짧은 영상이 도는 폰, 확성기
    q=G(); dev(q,17,34); q.a('m',rbox(14.4,19,.05,1.4).at(0,3,1.65),rbox(3,3,.05,1.4).at(-5,-10.4,1.65),box(-2.6,-10.2,1.65,8.6,.8,.05),box(-2.6,-12,1.65,6,.6,.05)); q.a('w',ext([(-2,-2.6),(3,0),(-2,2.6)],.2).at(0,3,1.7)); q.a('m',*[rbox(1.6,1.6,.05,.7).at(5.6,-4+i*2.8,1.72) for i in range(3)]); place(q,spot(2)-3,24,0,-28,1)
    q=G(); q.a('w',lathe([(1.8,0),(1.8,3.4),(5.6,11),(5.9,11),(5.9,11.6),(5.2,11.6),(1.6,4)],44,ax='x')); q.a('w',cyl(2,2.6,n=30,ax='x').at(-2.4,0,0),box(.4,-.8,-5.4,1.6,1.6,4)); place(q,spot(2)+10,9,5.6,-10,.8)
    # 4 구독: 헤드폰과 원판
    q=G(); q.a('w',cyl(11,.5,n=90)); q.a('m',*[tube(r,r-.12,.03,'',80).at(0,0,.5) for r in (10,8.8,7.6,6.4,5.2)],tube(3.8,3.7,.05,'',48).at(0,0,.5),cyl(.7,.08,n=20).at(0,0,.5)); place(q,spot(3)-3,27,0,0,1)
    q=G(); q.a('w',hose([(8*math.cos(t),0,8.5*math.sin(t)) for t in np.linspace(0,math.pi,26)],.9,'',14)); 
    for s in (-1,1): q.a('w',lathe([(3.4,0),(3.9,.5),(3.9,2.4),(3,3.2),(0,3.2)],44).rot('y',-90*s).at(8*s+.8*s,0,-1)); q.a('m',tube(3.3,2.2,.6,'',40).rot('y',-90*s).at(8*s+1.3*s,0,-1))
    place(q,spot(3)+5,8,6,-24,.86)
    # 5 해외 게임: 지구와 패드
    q=G(); q.a('w',loft([(x,[(w*math.cos(t),h*math.sin(t)+3) for t in np.linspace(0,2*math.pi,24,endpoint=False)]) for x,w,h in ((-11,3,1.6),(-10,4.8,2.6),(-7,5.8,3),(-3,4.6,2.6),(3,4.6,2.6),(7,5.8,3),(10,4.8,2.6),(11,3,1.6))],crease=40)); q.a('m',tube(2.2,1.8,.3,'',34).at(-4.2,-1.2,5.6),tube(2.2,1.8,.3,'',34).at(4.2,-1.2,5.6),*[cyl(.75,.4,n=20).at(8+dx,1.2+dy,5.4) for dx,dy in ((0,1.3),(0,-1.3),(1.3,0),(-1.3,0))],box(-9.4,.8,5.4,3.2,.9,.4),box(-8.3,-.4,5.4,.9,3.2,.4)); q.a('w',cyl(1.4,1.2,n=28).at(-4.2,-1.2,5.6),cyl(1.4,1.2,n=28).at(4.2,-1.2,5.6)); place(q,spot(4),12,0,-20,1.15)
    q=G(); q.a('w',lathe([(7*math.sin(t),-7*math.cos(t)) for t in np.linspace(.01,3.13,40)],64)); place(q,spot(4)+4,34,7,0,1)
    for lat in (-40,-15,15,40): r=7.05*math.cos(math.radians(lat)); LN.append(('t',[(spot(4)+4+r*math.cos(t),34+r*math.sin(t),7+7.05*math.sin(math.radians(lat))) for t in np.linspace(0,2*math.pi,60)]))
    for lo in (0,45,90,135): LN.append(('t',[(spot(4)+4+7.05*math.cos(u)*math.cos(math.radians(lo)),34+7.05*math.cos(u)*math.sin(math.radians(lo)),7+7.05*math.sin(u)) for u in np.linspace(0,2*math.pi,60)]))
    # 6 새 AI: 서버
    q=G(); q.a('w',box(-7,-6,0,14,12,26)); q.a('m',*[box(-6.2,-6.1,1.4+i*2.4,12.4,.12,2) for i in range(10)],*[box(-5.6+j*1.3,-6.2,2+i*2.4,.9,.12,.8) for i in range(10) for j in range(6)],*[cyl(.28,.14,n=10).rot('x',90).at(4.6,-6.1,2.4+i*2.4) for i in range(10)]); place(q,spot(5),16,0,-28,1)
    return dict(yaw=0,pitch=40,w=1020,h=170,ext=(0,252))
def roche():
    # 왼쪽: 피를 넣으면 검사하는 장비 줄, 오른쪽: 약
    q=G(); 
    for i,(w,h) in enumerate(((26,17),(20,20),(24,17))): x=sum((28,22,26)[:i]); q.a('w',box(x,0,0,w,18,h),box(x+.6,1.4,h,w-1.2,15.6,3)); q.a('m',box(x+1.2,-.1,1.2,w/2-1.6,.12,h-9),box(x+w/2+.4,-.1,1.2,w/2-1.6,.12,h-9),box(x+1.2,-.1,h-6.2,w-2.4,.12,4.6)); q.a('m',*[cyl(.6,.3,n=16).rot('x',90).at(x+3+j*2.2,-.1,h-3.8) for j in range(4)])
    q.a('w',box(-24,-7,0,120,6,9)); q.a('m',box(-24,-5.6,9,120,.4,.7),box(-24,-2.6,9,120,.4,.7),*[box(-22+i*13,-7.1,1,10,.12,6.4) for i in range(9)]); 
    for i in range(17): 
        x=-20+i*6.8; q.a('w',cyl(1,5.6,n=22).at(x,-3.9,9.6)); q.a('m',cyl(1.25,1.7,n=22).at(x,-3.9,15.2),cyl(1.4,.7,n=22).at(x,-3.9,9)); 
    q.a('w',box(47,1.5,24,1.4,1.4,7),rbox(15,1.2,9,.4).rot('x',0).at(47.6,1,29)); q.a('m',box(41,.3,30,13,.1,7),*[box(42,.25,31+i*1.2,(9,6,8,5)[i],.06,.4) for i in range(4)])
    q.a('w',rbox(17,11,1,.8).at(-14,8,9)) if 0 else None; q.a('w',box(-24,2,0,18,14,9)); q.a('w',box(-22,4,9,14,9,1.4)); q.a('m',*[tube(1.1,.8,.2,'',18).at(-19.8+a*3.2,6+b*2.6,10.4) for a in range(4) for b in range(3)]); q.a('w',*[cyl(.9,4.6,n=20).at(-19.8+a*3.2,6+b*2.6,8) for a,b in ((0,0),(1,0),(3,0),(0,1),(2,1),(3,1),(1,2),(2,2))]); q.a('m',*[cyl(1.15,1.5,n=20).at(-19.8+a*3.2,6+b*2.6,12.6) for a,b in ((0,0),(1,0),(3,0),(0,1),(2,1),(3,1),(1,2),(2,2))]); place(q,28,24,0,0,1)
    vial=lambda s=1:[lathe([(0,0),(4.2,0),(4.4,.5),(4.4,9),(3.8,10.6),(2,11.6),(2,13)],56).sc(s,s,s)]
    for i,(x,y,k) in enumerate(((148,20,1.1),(160,26,1.1),(172,20,1.1),(156,10,.9))): q=G(); q.a('w',*vial()); q.a('m',tube(4.46,4.4,5,'',56).at(0,0,2),lathe([(2.6,0),(2.6,2.2),(2.2,2.5),(0,2.5)],40).at(0,0,12.4),tube(1.5,1.3,.1,'',30).at(0,0,14.9)); place(q,x,y,0,0,k); LN.append(('t',[(x+4.5*k*math.sin(t),y-4.5*k*math.cos(t),4.6*k) for t in np.linspace(-.8,.8,14)])); LN.append(('t',[(x+4.5*k*math.sin(t),y-4.5*k*math.cos(t),5.8*k) for t in np.linspace(-.8,.3,12)]))
    q=G(); q.a('w',cyl(2.1,24,n=44,ax='x'),lathe([(2.1,0),(.8,1.2),(.7,3.4),(0,3.4)],36,ax='x').at(24,0,0),lathe([(3.8,0),(3.8,.6)],40,ax='x').at(-.6,0,0)); q.a('m',cyl(.8,10,n=20,ax='x').at(-10,0,0),lathe([(2.6,0),(2.6,.6)],36,ax='x').at(-10.6,0,0),cyl(.14,9,n=8,ax='x').at(27.4,0,0),*[box(3+i*1.7,-1.2,1.75,.12,1.6 if i%3 else 2.4,.05) for i in range(12)]); place(q,184,10,3.8,14,.95)
    q=G(); q.a('w',box(-9,-3.6,0,18,7.2,11)); q.a('m',box(-7.4,-3.7,7.4,9,.1,1),box(-7.4,-3.7,5.6,12,.1,.6),box(-7.4,-3.7,4.2,10,.1,.6),box(4.6,-3.7,1.4,3,.1,3)); place(q,196,32,0,-18,1.1)
    LN.extend([('',[(0,-1,0),(132,-1,0)]),('',[(140,-1,0),(224,-1,0)])])
    return dict(yaw=0,pitch=24,w=1020,h=215,ext=(0,224))
def azn():
    el=lambda a,b,n=30:[(a*math.cos(t),b*math.sin(t)) for t in np.linspace(0,2*math.pi,n,endpoint=False)]
    def tubeb(secs): # (z,cx,cy,a,b)
        v=[(cx+x,cy+y,z) for z,cx,cy,a,b in secs for x,y in el(a,b)]; n=30; return M(v,[[i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k] for i in range(len(secs)-1) for k in range(n)]+[list(range(n))[::-1],[(len(secs)-1)*n+k for k in range(n)]],crease=40)
    def den(secs,m=60):
        z=np.array([s[0] for s in secs],float); u=np.arange(len(secs)); t=np.linspace(0,len(secs)-1,m); o=[]
        for q in t:
            i=min(int(q),len(secs)-2); f=q-i; p=[secs[max(0,min(len(secs)-1,i+d))] for d in (-1,0,1,2)]; o.append(tuple(.5*((2*p[1][k])+(p[2][k]-p[0][k])*f+(2*p[0][k]-5*p[1][k]+4*p[2][k]-p[3][k])*f*f+(3*p[1][k]-p[0][k]-3*p[2][k]+p[3][k])*f**3) for k in range(5)))
        return o
    q=G(); q.a('w',tubeb(den([(0,0,0,15.5,9.4),(6,0,0,15.8,9.6),(14,0,0,13.6,8.6),(22,0,0,13.4,8.4),(32,0,0,15.4,9.2),(40,0,0,17,9.4),(46,0,0,17.4,8.6),(50,0,0,14,7),(53,0,0,7,5.4),(55,0,0,4.7,4.9),(59,0,0,4.4,4.8)]))); q.a('w',tubeb(den([(57.6,0,-.4,3.6,4.4),(60,0,-1,5,6),(64,0,-.8,6.2,7.2),(69,0,0,6.9,7.8),(74,0,.4,6.5,7.4),(78,0,.6,4.2,5),(79.4,0,.6,.6,.8)])))
    for s in (-1,1): q.a('w',tubeb(den([(2,s*24.6,1,3,3.2),(10,s*24,.6,3.4,3.6),(20,s*23,.4,3.9,4),(28,s*21.8,.2,4.1,4.2),(38,s*19.8,0,4.7,4.8),(45,s*17.6,0,4.6,4.9),(49,s*14.4,0,2.8,3.4)]))); q.a('m',tubeb(den([(66,s*7,.4,.4,1.2),(68,s*7.5,.4,.5,1.7),(71,s*7.4,.4,.4,1.4)],14)))
    place(q,40,20)
    # 장기는 몸 앞에 선으로
    B=lambda pts:[(40+x,6,z) for x,z in sm2(pts)]
    def sm2(p): p=p+[p[0]]; n=len(p)-1; o=[]; 
    def sm2(p):
        n=len(p); o=[]
        for i in range(n):
            a,b,c,d=(np.array(p[(i+k)%n],float) for k in (-1,0,1,2))
            for t in np.linspace(0,1,8)[:-1]: o.append(tuple(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)))
        return o+[o[0]]
    lung=lambda s:[(s*2,45),(s*5,47.6),(s*9,45),(s*11.4,38),(s*11.8,30),(s*9.6,27.6),(s*5,29.4),(s*2.4,31),(s*2.6,38)]
    LN.extend([('',B(lung(1))),('',B(lung(-1))),('',B([(-1.6,37.4),(1.4,38.6),(4.6,36.6),(5.4,32.6),(2.6,28.8),(-1.6,31.6),(-2.6,35)])),('',B([(-11.8,26),(-6,27.4),(2,26.2),(5,24),(-1,21.6),(-7,18.6),(-11.4,19.4)])),('',B([(-8.6,16.8),(-6.6,17.4),(-5.4,15),(-6.6,13.6),(-5.6,11.4),(-7.4,10),(-9.4,12.6)])),('',B([(8.6,16.8),(6.6,17.4),(5.4,15),(6.6,13.6),(5.6,11.4),(7.4,10),(9.4,12.6)]))])
    LN.extend([('',[(40+x,6,z) for x,z in ((-.9,57),(-.9,46.6),(-4,43.4))]),('',[(40+x,6,z) for x,z in ((.9,57),(.9,46.6),(4,43.4))])]+[('t',[(39.1,6,z),(40.9,6,z)]) for z in np.arange(47.5,57,1.3)]+[('t',[(40+s*a,6,b),(40+s*c,6,d)]) for s in (-1,1) for a,b,c,d in ((3,43,7,40),(5,41.4,6,36),(6,37,9.4,34),(6,36,6,31))])
    LN.extend([('t',B([(-3.4,67.6),(-1.8,67.9),(-1.4,67.4),(-2.4,67)])),('t',B([(3.4,67.6),(1.8,67.9),(1.4,67.4),(2.4,67)])),('t',[(38.4,6,63),(40,6,62.7),(41.6,6,63)])])
    return dict(yaw=0,pitch=4,w=330,h=400,ext=None)
def run(nm):
    S.clear(); LN.clear(); kw=globals()[nm](); FL=set(L.FLAT); L.FLAT.clear(); ext=kw.pop('ext'); lines=list(LN)
    if nm=='azn': # 장기 선은 가려지지 않게 맨 앞
        pass
    P=L.parts(S,accent={'vw':lambda m,c:False}.get(nm,lambda m,c:False),skip=lambda m,c:c=='a' and nm!='vw'); t=time.time(); g=hlr.render(P,pad=1,step=.45,lines=lines,**kw); L.FLAT.update(FL); json.dump(g,open(__import__('pathlib').Path(__file__).parent/'lines'/f'{nm}.json','w')); al=np.concatenate([m.v for m in P]+[np.array(p,float) for _,p in lines]); print(nm,len(P),len(g),round(time.time()-t),'x',al[:,0].min().round(1),al[:,0].max().round(1),flush=True)
if __name__=='__main__':
    for n in sys.argv[1:]: run(n)
