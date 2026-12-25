import sys,math,json,random; sys.path[:0]=[str(__import__('pathlib').Path(__file__).parent),str(__import__('pathlib').Path(__file__).parent.parent/'art3d')]
import numpy as np; from hlr import M,ext,box,cyl,lathe,tube,loft
from re_16 import hose, rod
S=[]
def add(ms,c='w'): 
    for m in (ms if isinstance(ms,list) else [ms]): S.append((m,c))
class G:   # 물체 하나: 재질과 함께 모아서 돌리고 놓기
    def __init__(s): s.p=[]
    def a(s,c,*m): s.p+=[(x,c) for x in m]; return s
    def put(s,x,y,z=0,yaw=0,k=1): S.extend((m.cp().sc(k,k,k).rot('z',yaw).at(x,y,z),c) for m,c in s.p); return s
def strip(up,lo,y,d=.0,c='s1'):   # 앞에서 본 띠 (위 곡선, 아래 곡선)
    n=len(up); v=[(x,y,z) for x,z in up]+[(x,y,z) for x,z in lo]; add(M(v,[[i,n+i,n+i+1,i+1] for i in range(n-1)]),c)
cur=lambda pts:(lambda xs:[(x,float(np.interp(x,xs,[(p[1]) for p in pts]))) for x in np.linspace(pts[0][0],pts[-1][0],160)])([p[0] for p in pts])
def smooth(pts):
    from numpy.polynomial import polynomial as _
    x=np.linspace(pts[0][0],pts[-1][0],200); xs=np.array([p[0] for p in pts],float); zs=np.array([p[1] for p in pts],float); m=np.gradient(zs,xs); o=[]
    for t in x:
        i=min(max(np.searchsorted(xs,t)-1,0),len(xs)-2); h=xs[i+1]-xs[i]; u=(t-xs[i])/h; o.append((t,(2*u**3-3*u*u+1)*zs[i]+(u**3-2*u*u+u)*h*m[i]+(-2*u**3+3*u*u)*zs[i+1]+(u**3-u*u)*h*m[i+1]))
    return o
SH=176; D=84; BOT=-40
def surf(x0,x1,y0,y1,f,nx,ny,c):
    xs,ys=np.linspace(x0,x1,nx),np.linspace(y0,y1,ny); v=[(x,y,f(x,y)) for y in ys for x in xs]; add(M(v,[[j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i] for j in range(ny-1) for i in range(nx-1)]),c)
coast=lambda y: SH+5*math.sin(y*.07)+2*math.sin(y*.19+1)
wave=lambda x,y:.10*math.sin(x*.42+y*.9)+.08*math.sin(x*.17-y*1.3)+.05*math.sin(x*.9+y*1.7)
surf(0,SH+9,0,D,wave,420,150,'sea')
def land(x,y):
    d=x-coast(y); return -3 if d<-3 else (-3+4.6*(d+3)/6 if d<3 else 1.6)
surf(SH-14,400,0,D,land,300,60,'land')
bed=smooth([(0,-17),(40,-18.5),(85,-17),(122,-15),(150,-9),(SH+1,0)]); L1=smooth([(0,-22),(60,-24.5),(130,-21),(200,-12),(280,-9.5),(340,-11),(400,-8)]); L2=smooth([(0,-28),(70,-31.5),(150,-27.5),(230,-21),(310,-20),(400,-18)]); L3=smooth([(0,-35),(90,-37),(180,-34.5),(270,-31),(400,-30)])
g=lambda c,x:float(np.interp(x,[p[0] for p in c],[p[1] for p in c]))
xs=np.linspace(0,400,400); topc=[(x,wave(x,0) if x<SH-1 else land(x,0)) for x in xs]; sb=[(x,g(bed,x) if x<=SH+1 else land(x,0)) for x in xs]
strip([p for p in topc if p[0]<=SH+1],[p for p in sb if p[0]<=SH+1],0,c='sea2')
strip(sb,[(x,min(g(L1,x),b-.01)) for x,b in sb],0,c='s1'); strip([(x,g(L1,x)) for x in xs],[(x,g(L2,x)) for x in xs],0,c='s2'); strip([(x,g(L2,x)) for x in xs],[(x,g(L3,x)) for x in xs],0,c='s3'); strip([(x,g(L3,x)) for x in xs],[(x,BOT) for x in xs],0,c='s4')
def lens(cx,cz,a,b,c):
    u=[(cx+a*math.cos(t),cz+b*math.sin(t)) for t in np.linspace(math.pi,0,60)]; lo=[(x,cz-b*.55*math.sqrt(max(0,1-((x-cx)/a)**2))) for x,_ in u]; strip(u,lo,-.15,c=c)
lens(50,-33.5,36,4.6,'oil'); lens(134,-31,27,3.8,'gas')
pipe=lambda pts,r,c,n=14: add(hose(pts,r,'',n),c)
def bez(p0,p1,p2,p3,n=14): return [tuple((1-t)**3*np.array(p0)+3*(1-t)**2*t*np.array(p1)+3*(1-t)*t*t*np.array(p2)+t**3*np.array(p3)) for t in np.linspace(0,1,n)]
for x1,x2 in ((42,24),(48,42),(53,57),(59,76)):
    pipe(bez((50+(x1-50)*.6,-.7,-.5),(x1,-.7,-8),(x1+(x2-x1)*.2,-.7,-14),(x1+(x2-x1)*.35,-.7,-18.2)),.42,'d'); pipe(bez((x1+(x2-x1)*.35,-.6,-18.2),(x1+(x2-x1)*.45,-.6,-24),(x1+(x2-x1)*.8,-.6,-27),(x2,-.6,-32.4)),.34,'k'); add(box(x1+(x2-x1)*.35-1.6,-1.6,-18.6,3.2,2,1.8),'a')
pipe(bez((134,-.6,-30),(134,-.6,-25),(134,-.6,-20),(134,-.6,-14.2)),.34,'k'); add(box(132.4,-1.6,-14.6,3.2,2,1.8),'a'); pipe([(134,-.7,-13.4)]+[(x,-.7,g(bed,x)+.5) for x in np.linspace(138,SH,14)],.42,'d')
# ---- 부품들
def hull(L,B,H,sheer=2.2):
    sec=[]; 
    for u in np.linspace(0,1,34):
        b=B/2*(min(1,(u/.06)**.5) if u<.06 else 1 if u<.74 else max(.02,1-((u-.74)/.26)**2.1)); h=H+(sheer*((u-.8)/.2)**2 if u>.8 else 0); w=.9 if u<.9 else .9-.25*(u-.9)/.1
        sec.append((-L/2+u*L,[(-b*w,0),(b*w,0),(b,H*.55),(b,h),(-b,h),(-b,H*.55)]))
    return loft(sec,crease=20)
def rail(g,x0,x1,y,z,c='m'):
    g.a(c,box(x0,y-.08,z+1.1,x1-x0,.16,.16),*[box(x,y-.08,z,.16,.16,1.1) for x in np.arange(x0,x1,2.4)])
def ladder(x,y,z0,z1): return [box(x-.5,y,z0,.14,.14,z1-z0),box(x+.4,y,z0,.14,.14,z1-z0)]+[box(x-.5,y,z,1,.12,.12) for z in np.arange(z0,z1,1.1)]
def column(g,x,y,z,r,h,c='w',plats=3,cone=1):
    g.a(c,lathe([(r*1.15,0),(r*1.15,1.2),(r,1.8),(r,h-r*.7),(r*.86,h-r*.3),(r*.5,h),(0,h+.05)],48).at(x,y,z))
    for i in range(plats):
        zz=z+h*(.3+.24*i); g.a('m',tube(r+1.5,r,.35,'',40).at(x,y,zz)); g.a('m',tube(r+1.5,r+1.36,.14,'',40).at(x,y,zz+1.3)); 
    g.a('m',*ladder(x,y-r-.5,z+1,z+h*.8)); g.a('m',hose([(x,y,z+h-.2),(x,y,z+h+1.4),(x+r+1.1,y,z+h+1.4),(x+r+1.1,y,z+2)],.34,'',12))
def drum(g,x,y,z,r,l,c='w',ax='x'):
    m=lathe([(0,0),(r*.6,.35*r*.4),(r*.92,r*.28),(r,r*.55),(r,l-r*.55),(r*.92,l-r*.28),(r*.6,l-.14*r),(0,l)],36)
    g.a(c,(m.rot('y',90) if ax=='x' else m.rot('x',-90)).at(x,y,z)); 
    for q in (.24,.76): g.a('m',(box(x+l*q-.4,y-r*.8,z-r-1.1,.8,r*1.6,1.6) if ax=='x' else box(x-r*.8,y+l*q-.4,z-r-1.1,r*1.6,.8,1.6)))
def rack(g,x0,x1,y,z0,h,w=4,lv=2,n=5,cc=('w','g','b','w','g')):
    for x in np.arange(x0,x1+.1,6.2):
        g.a('m',box(x,y,z0,.55,.55,h),box(x,y+w-.55,z0,.55,.55,h)); 
        for l in range(lv): g.a('m',box(x,y,z0+h-.6-l*2.6,.55,w,.5))
    for l in range(lv):
        for i in range(n): g.a(cc[(i+l)%5],cyl(.28+.12*((i*7+l)%3)/2,x1-x0+.6,n=14,ax='x').at(x0,y+.6+i*(w-1.1)/(n-1),z0+h+.25-l*2.6))
def module(g,x,y,z,w,d,h,seed):
    R=random.Random(seed); g.a('m',*[box(x+i*(w-.5),y+j*(d-.5),z,.5,.5,h) for i in (0,.5,1) for j in (0,1)]); lv=2 if h<9 else 3
    for l in range(lv+1): zz=z+l*(h-.4)/lv; g.a('g',box(x,y,zz,w,d,.35))
    for l in range(lv):
        zz=z+l*(h-.4)/lv; hh=(h-.4)/lv; r=min(hh*.33,1.5)
        if R.random()<.6: drum(g,x+.8,y+d*.28,zz+r+1.1,r,w-1.8,R.choice('wwg')); g.a(R.choice('wg'),box(x+1,y+d*.62,zz+.3,w*.35,d*.3,hh*.6),cyl(1.1,hh*.75,n=22).at(x+w*.72,y+d*.76,zz+.3))
        else: g.a('w',*[cyl(1.25,hh*.8,n=24).at(x+1.8+i*(w-3.6)/2,y+d*.25,zz+.3) for i in range(3)]); g.a('g',box(x+.8,y+d*.55,zz+.3,w*.5,d*.36,hh*.55))
        g.a('b' if R.random()<.35 else 'g',cyl(.3,w,n=12,ax='x').at(x,y+.35,zz+hh*.82),cyl(.24,w,n=12,ax='x').at(x,y+.35,zz+hh*.64))
    rail(g,x,x+w,y+.1,z+h)
    if R.random()<.7: g.a('w',cyl(.9,5,n=20).at(x+w*.3,y+d*.5,z+h)); g.a('m',tube(1.8,.9,.25,'',28).at(x+w*.3,y+d*.5,z+h+2.6))
def windows(g,x0,x1,y,z,n,c='glass'): w=(x1-x0)/n; g.a(c,*[box(x0+i*w+w*.18,y-.07,z,w*.64,.1,1) for i in range(n)])
def crane(g,x,y,z,h,L,ang): 
    g.a('g',cyl(1,h,n=22).at(x,y,z)); g.a('a',box(x-1.6,y-1.4,z+h,3.2,2.8,2.4)); b=G(); 
    for s in (-.6,.6): b.a('a',box(0,s,0,L,.22,.22),box(0,s,1.2,L*.94,.22,.22))
    for i in range(int(L/1.6)): b.a('a',box(i*1.6,-.6,0,.16,1.3,.16),rod(.09,0,i*1.6,-.6,0) if 0 else box(i*1.6,-.6,0,.16,.16,1.2))
    S2=[(m.cp().rot('y',-ang).at(x,y,z+h+1.4),c) for m,c in b.p]; g.p+=S2
def flare(g,x,y,z,h,w0=2.6,w1=1):
    n=int(h/2.6)
    for sx in (-1,1):
        for sy in (-1,1): g.a('m',hose([(x+sx*w0/2,y+sy*w0/2,z),(x+sx*w1/2,y+sy*w1/2,z+h)],.2,'',8))
    for i in range(n):
        t0,t1=i/n,(i+1)/n; a,b=(w0+(w1-w0)*t0)/2,(w0+(w1-w0)*t1)/2
        for s in (-1,1): g.a('m',hose([(x-a,y+s*a,z+h*t0),(x+b,y+s*b,z+h*t1)],.11,'',6),hose([(x+s*a,y-a,z+h*t0),(x+s*b,y+b,z+h*t1)],.11,'',6))
    g.a('g',cyl(.42,h+2,n=14).at(x,y,z)); g.a('d',cyl(.7,1.6,n=16).at(x,y,z+h+1.6))
# 1 바다 위 채굴선
g=G().a('k',hull(86,18,5.4)); g.a('g',hull(85.6,17.7,7.2,2.6).at(0,0,.6)); g.a('w',ext([(-41,-8.2),(31,-8.2),(31,8.2),(-41,8.2)],.4).at(z=7.6))
g.a('w',box(-41,-7,8,9,14,11),box(-40.5,-7.6,19,7.4,15.2,3)); [windows(g,-40.6,-32.6,-7,z,6) for z in (9.6,12,14.4,16.6)]; windows(g,-40.4,-33.4,-7.6,20.1,5); g.a('d',cyl(5.2,.5,n=48).at(-37,0,24.6)); g.a('w',tube(3.4,3,.1,'',40).at(-37,0,25.15)); g.a('m',cyl(.6,3,n=12).at(-40,-3,22),cyl(.6,3,n=12).at(-34,-3,22),cyl(.6,3,n=12).at(-37,4,22))
for i,(w,h) in enumerate(((10,7.6),(10,10.6),(9,8.4),(10,11),(9,7.4))): module(g,-29+i*11.4,-7.4,8.2,w,14.4,h,11+i)
rack(g,-31,28,-.6+1.4,8.4,3.4,2.6,1,4); crane(g,-30.6,-6.6,8,13,17,24); crane(g,17.4,6.4,8,12,15,34); flare(g,33.5,0,9.4,27,3); rail(g,-32,31,-8.1,8); g.a('a',box(-28,-8.95,4.4,56,.12,.9))
g.put(51,40,-1.6,12,.94)
b=G().a('g',hull(26,6.6,2.6,1.6)); b.a('w',box(3,-2.4,2.8,5.4,4.8,3.4),box(3.6,-2,6.2,3.8,4,2)); windows(b,3.7,7.3,-2,6.8,4); b.a('d',box(-11.5,-2.7,2.8,13,5.4,.3)); b.a('r',box(-9,-2,3.1,3,1.8,1.6)); b.a('b',box(-5,-.4,3.1,3,1.8,1.6)); b.put(24,13,-.7,8)
# 2 가스를 얼려 나르는 배, 저장 탱크, 얼리는 공장
g=G().a('k',hull(80,17,5)); g.a('a',hull(79.6,16.7,7.4,2.4).at(0,0,.5)); g.a('g',ext([(-38,-7.7),(28,-7.7),(28,7.7),(-38,7.7)],.35).at(z=7.8))
for i in range(4): g.a('w',lathe([(6.7,0),(6.9,1.4),(6.9,2.8)]+[(6.7*math.cos(t),2.9+6.3*math.sin(t)) for t in np.linspace(0,1.5,18)]+[(0,9.25)],64).at(-17+i*13.8,0,8)); g.a('m',tube(7.2,6.9,.3,'',56).at(-17+i*13.8,0,10.2)); g.a('g',cyl(1.1,1.5,n=20).at(-17+i*13.8,0,16.9))
g.a('m',box(-24,-.9,18,53,1.8,.25),box(-24,-.95,19.1,53,.1,.1),*[box(x,-.95,18,.1,.1,1.2) for x in np.arange(-24,29,2.4)],*[box(x,-.3,8,.5,.6,10) for x in (-10.1,3.7,17.5)]); g.a('w',box(-37,-7,8.1,10,14,8.5),box(-36.6,-8,16.6,8,16,2.8)); [windows(g,-36.6,-27.4,-7,z,7) for z in (9.6,12,14.3)]; windows(g,-36.3,-28.9,-8,17.7,6); g.a('g',box(-37,-2.4,19.4,4,4.8,4.4)); g.a('a',box(-37.05,-2.45,21.4,4.1,4.9,1.2)); g.a('m',cyl(.25,5,n=10).at(-30.6,0,19.4)); rail(g,-38,28,-7.7,8.1)
g.put(134,30,-1.5,10,.74)
g=G(); 
for x,y in ((0,0),(0,17.5)): g.a('w',lathe([(7.6,0),(7.6,8.6)]+[(7.6*math.cos(t),8.6+2.6*math.sin(t)) for t in np.linspace(0.05,1.5,12)]+[(0,11.25)],72).at(x,y,0)); g.a('g',tube(7.9,7.6,.4,'',64).at(x,y,8.2)); g.a('m',*ladder(x-3,y-7.4,0,8.6)); g.a('m',tube(1.8,1.6,1,'',24).at(x,y,11))
g.put(189.5,54,1.6)
g=G(); g.a('m',*[box(x,-1.2,-3,.5,.5,5) for x in np.arange(-26,2,4)],*[box(x,1.2,-3,.5,.5,5) for x in np.arange(-26,2,4)]); g.a('g',box(-27,-1.8,2,29,3.6,.4)); g.a('b',cyl(.36,29,n=12,ax='x').at(-27,-.8,2.9)); g.a('w',cyl(.36,29,n=12,ax='x').at(-27,.2,2.9)); g.put(182,58,0)
g=G(); column(g,0,0,0,1.5,17); column(g,5,1.4,0,1.1,13,'g',2); module(g,-6.4,-5.5,0,12,4,6.4,5); g.put(188,24,1.6)
# 3 정유 공장
g=G(); column(g,-34,6,0,2.5,33,'w',4); column(g,-25,9,0,1.8,40,'g',4); column(g,-17,5,0,3.1,26,'w',3); column(g,-8,9,0,1.6,36,'w',3); column(g,-1,6,0,2.2,29,'g',3)
g.a('g',box(6,4,3,10,8,8),ext([(6,4),(16,4),(16,12),(6,12)],5,top=[(9.6,6.6),(12.4,6.6),(12.4,9.4),(9.6,9.4)]).at(z=11)); g.a('m',*[box(6+i*3.1,4+j*7.4,0,.6,.6,3) for i in range(4) for j in (0,1)]); g.a('w',lathe([(1.5,0),(1.05,20),(0,20)],32).at(11,8,16)); g.a('r',tube(1.2,1,.1,'',30).at(11,8,33),tube(1.25,1.05,1.3,'',30).at(11,8,31))
rack(g,-38,42,-3,0,8.4,5,3,6); 
for i in range(5): drum(g,-35+i*8,-9,3,1.5,6.2,'wgwbw'[i])
for x,y,r in ((25,8,4.4),(35,8,4.4)): g.a('w',lathe([(r*math.sin(t),-r*math.cos(t)) for t in np.linspace(.02,3.12,30)],48).at(x,y,r+2.6)); g.a('m',*[box(x+r*.94*math.cos(t)-.2,y+r*.94*math.sin(t)-.2,0,.4,.4,r+2.8) for t in np.linspace(0,2*math.pi,8,endpoint=False)],tube(r+.35,r,.25,'',48).at(x,y,r+2.6))
g.put(252,38,1.6,0,.98)
g=G(); 
for x,y,r in ((0,0,6.6),(15,1,6.6),(7,14,5.2),(-9,14,5.6)): g.a('w',lathe([(r,0),(r,6.4),(r-.3,6.4),(r-.3,5.4),(0,5.4)],64).at(x,y,0)); g.a('m',tube(r+.3,r,.3,'',60).at(x,y,5.8)); g.a('m',*[box(x+(r+.25)*math.cos(-2.4+i*.075)-.35,y+(r+.25)*math.sin(-2.4+i*.075)-.3,i*.34,.7,.6,.12) for i in range(18)])
g.put(283,60,1.6,0,.86); g=G(); flare(g,0,0,0,36,3,1.1); g.put(222,66,1.6); g=G(); module(g,0,0,0,13,6,7,21); module(g,15,0,0,12,6,9.6,24); module(g,30,0,0,12,6,6.4,31); g.put(222,11,1.6)
# 4 주유소
def car(g,x,y,c,yaw=0,k=1):
    b=loft([(X,[(-w,z0),(w,z0),(w,z1),(w*.9,z2),(-w*.9,z2),(-w,z1)]) for X,w,z0,z1,z2 in ((-4.6,1.4,.9,1.8,2),(-4.3,1.75,.6,2,2.5),(-2,1.85,.5,2.2,2.7),(2,1.85,.5,2.1,2.6),(4,1.7,.6,1.7,2.1),(4.6,1.3,.9,1.3,1.6))]); t=loft([(X,[(-w,2.4),(w,2.4),(w*.82,z),(-w*.82,z)]) for X,w,z in ((-3.7,1.6,2.55),(-2.6,1.62,3.8),(.6,1.62,3.9),(2.4,1.6,2.5))])
    q=G().a(c,b).a('glass',t).a(c,box(-2.6,-1.35,3.74,3.2,2.7,.18)).a('k',*[cyl(.86,.5,n=26).rot('x',90).at(X,Y,.86) for X in (-2.8,2.8) for Y in (-1.45,1.95)]).a('g',*[cyl(.45,.06,n=18).rot('x',90).at(X,-1.96,.86) for X in (-2.8,2.8)]); g.p+=[(m.cp().sc(k,k,k).rot('z',yaw).at(x,y,0),cc) for m,cc in q.p]
def tree(g,x,y,h=7,s=1):
    R=random.Random(int(x*13+y*7)); g.a('m',cyl(.35,h*.5,n=10).at(x,y,0)); 
    for _ in range(9): r=1.5+R.random()*1.1; g.a('tree',lathe([(r*math.sin(t),-r*math.cos(t)) for t in np.linspace(.02,3.12,12)],16).at(x+R.uniform(-1.7,1.7),y+R.uniform(-1.6,1.6),h*.55+R.uniform(0,3)))
add(box(300,.1,1.62,100,15,.12),'road'); add([box(302+i*9,7.2,1.75,4.6,.5,.03) for i in range(11)],'w'); add(box(304,17,1.62,92,38,.14),'road')
g=G(); g.a('w',box(-23,-10,12.4,46,21,2.6)); g.a('a',box(-23.2,-10.2,13,46.4,21.4,1.5)); g.a('g',*[box(x,y,0,1.1,1.1,12.4) for x in (-15,-1,13) for y in (-5,5)])
for x in (-14.4,-.4,13.6):
    g.a('w',ext([(x-2.6,-6.6),(x+2.6,-6.6),(x+2.6,7.4),(x-2.6,7.4)],.5))
    for y in (-2.6,2.2): g.a('w',box(x-1.1,y,.5,2.2,1.5,5)); g.a('a',box(x-1.12,y-.02,4.4,2.24,1.54,1.1)); g.a('glass',box(x-.75,y-.06,3,1.5,.1,1.1)); g.a('k',hose([(x+1.1,y+.7,3.6),(x+1.9,y+.7,2.4),(x+1.7,y+.7,1.2),(x+1.15,y+.7,2.2)],.12,'',8))
car(g,-7.4,-2.4,'w',90,.92); car(g,6.6,1,'d',90,.92); g.put(331,35,1.7)
g=G(); g.a('w',box(0,0,0,30,15,8.6)); g.a('d',box(-.6,-1.6,8.6,31.2,17,.7)); g.a('a',box(-.6,-1.65,7.4,31.2,.3,1.3)); g.a('glass',*[box(1+i*4,-.1,.5,3.7,.15,6.2) for i in range(5)],box(22.4,-.1,.2,3,.15,6.6)); g.a('g',box(6,5,9.3,5,4,2),box(15,6,9.3,4,4,1.6)); g.a('b',*[box(26.6,-.12,1,2.6,.15,5)]); g.put(361,44,1.7)
g=G(); g.a('g',box(-.5,-.5,0,1,1,13)); g.a('a',box(-3.4,-.8,13,6.8,1.6,7)); g.a('w',*[box(-2.6,-.9,14.2+i*1.9,5.2,.1,1.2) for i in range(3)]); g.put(309,24,1.7)
g=G(); 
for i in range(4): g.a('w',box(i*5,0,0,1.3,.9,4.6)); g.a('a',box(i*5-.02,-.04,3.3,1.34,.98,.7)); 
car(g,2.6,-5.4,'b',90,.82); car(g,12.6,-5.4,'g',90,.82); g.put(366,31,1.7)
g=G(); car(g,0,0,'a',0,.9); g.put(377,11,1.75); g=G(); g.a('w',loft([(X,[(r*math.cos(t),r*math.sin(t)*.9) for t in np.linspace(0,2*math.pi,20,endpoint=False)]) for X,r in ((-9,1.6),(-8.6,2),(5.4,2),(5.8,1.6))]).at(0,0,3.6)); g.a('a',box(-8.8,-2.05,3.3,14.4,.1,.7)); g.a('d',box(-9,-1.6,1.1,22,3.2,.6)); g.a('w',box(7.4,-1.8,1.4,4.6,3.6,4.6)); g.a('glass',box(10.6,-1.9,3.6,1.5,3.8,1.7)); g.a('k',*[cyl(.95,.6,n=26).rot('x',90).at(X,Y,.95) for X in (-7,-4.6,3.4,9.6) for Y in (-1.3,1.9)]); g.put(326,4.4,1.75,180,.9)
g=G(); [tree(g,x,y,h) for x,y,h in ((304,64,8),(311,70,9),(320,66,7),(330,73,9),(341,68,8),(352,74,9),(362,69,8),(374,75,9),(385,70,8),(394,64,9),(394,26,7),(208,74,8),(214,80,7),(301,76,8),(398,48,7))]; g.put(0,0,1.6)
