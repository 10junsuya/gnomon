"""엔비디아 · 삼성전자 · SK하이닉스 · 애플 · TSMC · 인텔 · AMD"""
from hlr import *
from famous import car, pane, limb
A = {}
def L(c, *p): return (c, list(p))
def rect(x, y, w, d, z, c='t'): return (c, [(x,y,z),(x+w,y,z),(x+w,y+d,z),(x,y+d,z),(x,y,z)])
def fr(x, z, w, h, y, c='t'): return (c, [(x,y,z),(x+w,y,z),(x+w,y,z+h),(x,y,z+h),(x,y,z)])
def sd(y, z, w, h, x, c='t'): return (c, [(x,y,z),(x,y+w,z),(x,y+w,z+h),(x,y,z+h),(x,y,z)])
def hbm(x, y, z, w, d, n=6, t=.42, cls=''): return [box(x,y,z+i*t,w,d,t*.72,cls) for i in range(n)]
def fan(x, y, z, r, n=9, cls=''):
    return [tube(r,r*.93,.7,cls).at(x,y,z), cyl(r*.26,.8).at(x,y,z)], [('t',[(x+r*q*cos(a+q*.7),y+r*q*sin(a+q*.7),z+.72) for q in (.28,.5,.7,.9)]) for a in np.arange(n)*2*pi/n]
def laptop(w, d, t, open_=108, cls=''):
    """펼친 노트북: 아래판과 화면판, 선은 화면 기준으로 돌려서 돌려줘요"""
    lid = box(-w/2,0,0,w,t*.7,d*.96); o=(0,0,0); an=open_-90; R_=R('x',-an)
    f = lambda ls: [(c,[tuple(R_@np.array(p,float)+np.array([0,d,t])) for p in q]) for c,q in ls]
    return [ext(rrect(w,d,2),t).at(0,d/2,0), lid.rot('x',-an).at(0,d,t)], f
def keys(w, d, z, y0, y1, nx=13, ny=5): return [L('t',(-w/2+2,y0+(y1-y0)*j/ny,z),(w/2-2,y0+(y1-y0)*j/ny,z)) for j in range(ny+1)]+[L('t',(-w/2+2+(w-4)*i/nx,y0,z),(-w/2+2+(w-4)*i/nx,y1,z)) for i in range(nx+1)]
def rack(w, d, h, trays, x=0):
    """trays: [(z, 높이, 종류)]"""
    p=[box(x,0,0,w,d,1.6),box(x,0,h-1.6,w,d,1.6),box(x,0,1.6,1.4,d,h-3.2),box(x+w-1.4,0,1.6,1.4,d,h-3.2),box(x+1.4,d-1,1.6,w-2.8,1,h-3.2)]
    for z,t,c in trays: p.append(box(x+1.6,.5,z,w-3.2,d-4,t,c))
    return p
# ===== 엔비디아
tr=[(3+i*2.7,2.1,'') for i in range(8)]+[(25.2+i*1.9,1.4,'a') for i in range(9)]+[(43+i*2.7,2.1,'') for i in range(10)]
ln=[]
for z,t,c in tr: ln+=[L('t',(3,.45,z+t/2),(8,.45,z+t/2)),L('t',(16,.45,z+t/2),(21,.45,z+t/2))]
A['nvrubin']=render(rack(24,30,74,tr)+rack(24,30,74,tr,x=25.4),yaw=-34,pitch=16,lines=ln+[(c,[(a+25.4,b,e) for a,b,e in q]) for c,q in ln])
bd=[box(0,0,0,78,44,1.4)]
for x in (4,30): bd+=[box(x,8,1.4,22,28,1),box(x+5,10,2.4,12,11.6,.9,'a'),box(x+5,22,2.4,12,11.6,.9,'a')]+[m for s in (x+1.2,x+17.8) for i in range(4) for m in hbm(s,9.6+i*6.4,2.4,3,5.2,3,.45)]
bd+=[box(56,12,1.4,17,20,1),box(59.5,16,2.4,10,12,.8)]+[box(56+i*2.6,2,1.4,1.4,7,2.6) for i in range(6)]+[box(56+i*2.6,35,1.4,1.4,7,2.6) for i in range(6)]+[box(6+i*8,1.4,1.4,5,3,2) for i in range(6)]
A['nvblackwell']=render(bd,yaw=-30,pitch=38)
ru=[box(0,0,0,84,46,1.6),box(3,4,1.6,78,38,.9)]+[box(9+i*17.2,11,2.5,15.6,24,1.1,'a') for i in range(4)]+[m for i in range(8) for y in (5,35.6) for m in hbm(8.8+i*8.6,y,2.5,7,5,5,.5)]
A['nvultra']=render(ru,yaw=-32,pitch=34,lines=[rect(10.4+i*17.2,12.6,12.8,20.8,3.62) for i in range(4)]+[L('t',(16.8+i*17.2,12.6,3.62),(16.8+i*17.2,33.4,3.62)) for i in range(4)])
# LPU: 메모리를 따로 안 붙이고 계산 칩 하나가 크게 들어간 카드
lp=[box(0,0,0,72,1.4,30),box(6,-2.6,1.5,56,2.6,27),box(-1.2,-3,-3,1.2,6,36),box(8,-.1,-2.2,36,1.6,2.2)]+[box(22,-3.6,6,20,1,18,'a')]
A['nvlpu']=render(lp,yaw=-32,pitch=18,lines=[fr(24,8,16,14,-3.65)]+[L('t',(24+i*2,-3.65,8),(24+i*2,-3.65,22)) for i in range(1,8)]+[L('t',(24,-3.65,8+i*2.33),(40,-3.65,8+i*2.33)) for i in range(1,6)]+[L('t',(8+i*2.2,-2.65,3),(8+i*2.2,-2.65,27)) for i in range(6)]+[L('t',(46+i*2.2,-2.65,3),(46+i*2.2,-2.65,27)) for i in range(7)])
A['nvdgxst']=render([rbox(24,50,54,2).at(12,25,2),box(2,4,0,4,42,2),box(18,4,0,4,42,2)],yaw=-38,pitch=18,lines=[fr(3,6,18,46,-.1)]+[('t',[(4+(j%2)*1.5+i*3,-.12,z),(5.4+(j%2)*1.5+i*3,-.12,z+1.5)]) for j,z in enumerate(np.arange(8,50,2.6)) for i in range(5)]+[sd(6,8,38,42,-.1),L('a',(8,-.14,54.4),(16,-.14,54.4))])
vc=[ext(rrect(52,52,2),2).at(26,26),box(8,8,2,36,36,1.1),box(12,14,3.1,28,24,.9,'a')]+[box(12+i*7.4,9,3.1,5.4,3.6,.8) for i in range(4)]+[box(12+i*7.4,39.4,3.1,5.4,3.6,.8) for i in range(4)]
A['nvvera']=render(vc,yaw=-38,pitch=38,lines=[L('t',(12,14+i*24/8,4.05),(40,14+i*24/8,4.05)) for i in range(1,8)]+[L('t',(12+i*28/11,14,4.05),(12+i*28/11,38,4.05)) for i in range(1,11)])
nl=[box(0,0,0,60,48,.8),box(0,0,.8,.8,48,5),box(59.2,0,.8,.8,48,5),box(0,0,.8,60,.8,5)]+[m for x in (7,33) for m in (box(x,14,.8,20,16,1.2),box(x+3,17,2,14,10,1,'a'))]+[box(4+i*6.8,44,.8,5.4,4,4.4) for i in range(8)]+[tube(1.1,.7,14).rot('x',-90).at(x,30,2.6) for x in (12,22,38,48)]
A['nvlink']=render(nl,yaw=-32,pitch=36,lines=[('t',[(6.7+i*6.8,44,2),(6.7+i*6.8-1,38,2),(17+(i>3)*26,31,2)]) for i in range(8)]+[fr(3+i*7,2,5,2.4,-.05) for i in range(8)])
sp=[box(0,0,0,76,44,12)]
A['nvspectrum']=render(sp+[box(3+i*4.4,-1.1,2+j*4.6,3.2,1.1,3.2,'a' if (i*3+j)%7==0 else '') for i in range(12) for j in range(2)],yaw=-28,pitch=24,lines=[fr(58,2,15,8,-.05)]+[L('t',(59+i*1.7,-.05,2.6),(59+i*1.7,-.05,9.4)) for i in range(9)]+[rect(6,8,64,30,12.05),rect(30,16,16,14,12.05,'a')]+[L('t',(38,16,12.06),(38,8,12.06)),L('t',(30,23,12.06),(6,23,12.06)),L('t',(46,23,12.06),(70,23,12.06)),L('t',(38,30,12.06),(38,38,12.06))])
nc=[box(0,0,0,48,1.3,26),box(-1,-2.6,-2,1,5.4,31),box(6,-.1,-2.2,30,1.5,2.2),box(18,-2.4,6,16,2.4,16),box(1,-2.4,3,11,2.4,8.6,'a'),box(1,-2.4,14,11,2.4,8.6,'a')]+[box(37.5,-1.2,4+i*5,7,1.2,3.6) for i in range(4)]
A['nvnic']=render(nc,yaw=-36,pitch=18,lines=[L('t',(18+i*2,-2.45,6),(18+i*2,-2.45,22)) for i in range(1,8)])
f1,l1=fan(16,18,8,13.4,11); f2,l2=fan(60,18,8,13.4,11)
gc=[ext(rrect(80,36,2.4),8).at(38,18), box(-4,0,-1,1.4,36,12), box(4,36,1,30,2.4,1.2)]+f1+f2
A['nvrtx']=render(gc,yaw=-26,pitch=42,lines=l1+l2+[('a',[(30,2,8.05),(46,34,8.05)]),('a',[(46,2,8.05),(30,34,8.05)])])
lt,f=laptop(62,42,2); A['nvspark']=render(lt,yaw=-26,pitch=26,lines=keys(62,42,2.05,20,38)+[rect(-9,3,18,13,2.05)]+f([fr(-29,2,58,36,-.05),fr(-20,8,16,12,-.07,'a'),fr(0,8,16,20,-.07)]+[L('t',(-20,-.07,24+i*3),(-6,-.07,24+i*3)) for i in range(3)]))
st=[(0,7.4,4,10,10.8,5.6),(3,9.4,3,11.8,12.4,7.4),(19,10,2.6,13.2,14.2,7.6),(31,10,2.6,13.6,21.8,6.8),(44,10,2.6,14,22.2,6.7),(55,9.8,2.8,14.4,15.6,6.8),(66,9,4,14.2,15.2,6.4),(68,8,5.4,12.6,13.4,6)]
p,S=car(st,(13,53)); 
A['nvhyper']=render(p+[lathe([(2.4,0),(2.6,.6),(2.4,2.2),(0,2.4)],24,'a').at(37,0,22.2),box(33.5,-6.6,21.9,1.6,1.4,1,'a'),box(33.5,5.2,21.9,1.6,1.4,1,'a'),box(17,-10.6,11,1.2,.6,1,'a')],yaw=-36,pitch=22,lines=[pane(S,3,4),pane(S,2,3,.3,.9),pane(S,4,5,.12,.75),('t',[(43,-10.3,13.4),(43,-10.3,4)]),('t',[(29,-10.3,13),(28.5,-10.3,4)])]+[('t',[(37+r*cos(a),r*sin(a)*1.0-0,.05) for a in np.linspace(-2.6,-.55,24)]) for r in (30,36)])
jt=[box(0,0,0,40,34,1.2),box(2,2,1.2,36,30,3.6)]+[box(3+i*2.3,3,4.8,1,28,6.4) for i in range(15)]+[box(5,-1.2,0,30,1.2,1.6,'a')]
A['nvjetson']=render(jt,yaw=-34,pitch=30)
mo=[box(0,0,10,70,2.4,42),box(31,2.4,2,8,2,14),ext(rrect(30,18,3),1.6).at(35,4,0)]
cl=[8,14,11,14,11,5,16,12]
A['nvcuda']=render(mo,yaw=-24,pitch=14,lines=[fr(2,12,66,38,-.05),L('t',(2,-.06,46),(68,-.06,46))]+[('a' if i in(2,5) else 't',[(6+[0,3,6,6,3,0,3,3][i],-.06,43-i*3.6),(6+[0,3,6,6,3,0,3,3][i]+cl[i]*1.3,-.06,43-i*3.6)]) for i in range(8)]+[fr(40+i*6.4,17+j*6.4,5,5,-.06,'a' if (i+j)%3==0 else 't') for i in range(4) for j in range(4)])
# 코스모스 · DSX: 공장 안 로봇 팔을 가상 공간에서 시험하는 장면
A['nvmodels']=render([box(-30,-20,-1.2,64,42,1.2),cyl(7,3).at(-8,0,0),cyl(5,5).at(-8,0,3),limb((-8,0,9),(-14,0,28),3.4,2.6),limb((-14,0,29),(8,0,38),2.8,2),limb((9,0,38),(13,0,24),1.6,1.4),box(10.6,-2.4,20.6,5,1,3.4,'a'),box(10.6,1.4,20.6,5,1,3.4,'a'),cyl(3.4,6).rot('x',90).at(-14,3,28.6),cyl(2.7,5).rot('x',90).at(8.6,2.5,38),box(6,-6,0,14,12,10)],yaw=-24,pitch=22,lines=[L('t',(-30+i*8,-20,.05),(-30+i*8,22,.05)) for i in range(1,8)]+[L('t',(-30,-20+i*8,.05),(34,-20+i*8,.05)) for i in range(1,6)])
# ===== 메모리
def stack(n, w=34, d=28, base='a', t=1.5, g=.5, z=5): return [box(0,0,z+i*(t+g),w,d,t) for i in range(n)]+[box(-1,-1,z-2.4,w+2,d+2,2,base)]
# HBM4E: 뚜껑을 반쯤 벗겨 관통 전극이 보이게
h=[box(-6,-6,0,46,40,2)]+[box(-1,-1,2.4,36,30,2.4,'a')]+[box(0,0 if i<5 else 10,5.4+i*2.2,34,28 if i<5 else 18,1.5) for i in range(12)]
A['seh4e']=render(h,yaw=-32,pitch=30,lines=[('t',[(3+i*3.1+.7*cos(t),2+j*3.2+.7*sin(t),15.75) for t in np.linspace(0,2*pi,9)]) for i in range(10) for j in range(3)])
# HBM5: 아래 칩을 위로 떼어 보여 줌 (분해도)
h=[box(-6,-6,0,46,40,1.6),box(-1,-1,9,36,30,2.6,'a')]+[box(0,0,20+i*1.7,34,28,1.1) for i in range(16)]
A['seh5']=render(h,yaw=-38,pitch=24,lines=[L('t',(x,y,1.6),(x,y,9)) for x,y in ((-1,-1),(35,-1),(-1,29))]+[L('t',(x,y,11.6),(x,y,20)) for x,y in ((0,0),(34,0),(0,28))]+[rect(2+i*8.4,2+j*13,7,11.4,11.65) for i in range(4) for j in range(2)])
def dimm(n, x0=0, y=0, h=17, w=76, reg=True, ch=8):
    p=[box(x0,y,0,w,1.1,h)]; step=(w-12 if reg else w-4)/ch
    for i in range(ch): x=x0+2+i*step+(10 if reg and i>=ch/2 else 0); p.append(box(x,y-.9,3.6,step-1.5,.9,h-6))
    if reg: p.append(box(x0+w/2-3.4,y-1,5,7,1,5.6,'a'))
    return p,[L('t',(x0+2+i*1.6,y-.03,0),(x0+2+i*1.6,y-.03,2)) for i in range(int((w-4)/1.6)) if abs(i*1.6-w/2)>2]
d1,q1=dimm(0,0,0); sd1=[ext(rrect(70,50,2.4),4).at(41,-34,0),box(16,-10.6,.8,20,1.6,2,'a')]
A['seserver']=render([m.at(0,2,4) for m in d1]+sd1,yaw=-28,pitch=32,lines=[(c,[(x,y+2,z+4) for x,y,z in p]) for c,p in q1]+[rect(12,-54,58,38,4.05)]+[L('t',(16,-50+i*4,4.06),(16+[40,28,34,20][i],-50+i*4,4.06)) for i in range(4)])
def wafer(cut, r=34, nx=11, ny=9, hot=()):
    ls=[]; sx,sy=2*r/nx,2*r/ny
    for i in range(nx):
        for j in range(ny):
            x,y=-r+i*sx,-r+j*sy
            if all(np.hypot(a,b)<r-1.4 for a in (x,x+sx) for b in (y,y+sy)): ls.append(rect(x+.25,y+.25,sx-.5,sy-.5,1.05,'a' if (i,j) in hot else 't'))
    return [cyl(r,1,n=60)],ls
w,q=wafer(0,hot={(4,3),(5,3),(6,3),(5,4)}); A['se2nm']=render(w+[box(-30,-46,-6,60,3,14),box(-30,-43,-6,3,30,3),box(27,-43,-6,3,30,3)],yaw=-20,pitch=42,lines=q)
ex=[box(0,0,0,40,40,1.2),box(3,3,1.2,34,34,3.2)]+[box(8,8,4.4,24,24,1.2,'a')]
bal=[('t',[(3+i*3.4+.8*cos(t),-.05,-.6+.6*sin(t)) for t in np.linspace(0,2*pi,9)]) for i in range(11)]+[('t',[(-.05,3+i*3.4+.8*cos(t),-.6+.6*sin(t)) for t in np.linspace(0,2*pi,9)]) for i in range(11)]
A['seexynos']=render(ex,yaw=-40,pitch=34,lines=bal+[rect(10,10,9,9,5.65),rect(20.5,10,9.5,9,5.65),rect(10,20.5,6,9.5,5.65),rect(17.5,20.5,12.5,9.5,5.65)])
def fab(w, d, h, x=0, y=0, bays=8, roof=4, cls='', stacks=0):
    p=[box(x,y,0,w,d,h),box(x+w*.08,y+d*.12,h,w*.84,d*.5,2.6,cls)]+[box(x+w*(.1+.8*i/roof),y+d*.7,h,w*.12,d*.18,3.4) for i in range(roof)]+[cyl(1.1,8).at(x+w*(.15+.1*i),y+d*.93,h) for i in range(stacks)]
    ls=[L('t',(x+w*i/bays,y-.03,1.4),(x+w*i/bays,y-.03,h-3)) for i in range(1,bays)]+[L('t',(x,y-.03,h-3),(x+w,y-.03,h-3)),L('t',(x-.03,y,h-3),(x-.03,y+d,h-3))]
    return p,ls
def ground(x,y,w,d): return [rect(x,y,w,d,0,'t')]
def merge(*f): return sum((a for a,_ in f),[]),sum((b for _,b in f),[])
p,q=merge(fab(64,34,15,cls='a',stacks=4),fab(24,16,9,-2,-24,4,2),([box(28,-22,0,20,14,7),cyl(4,9).at(56,-14,0),cyl(4,9).at(66,-14,0)],[]))
A['setaylor']=render(p,yaw=-32,pitch=26,lines=q+ground(-8,-30,82,72))
# 접는 폰: 반쯤 펼친 모습
def foldp(w,h,t,ang,sp='a'):
    a=ext(rrect(w,h,3),t).at(-w/2-.4,0,0); b=ext(rrect(w,h,3),t).at(w/2+.4,0,0)
    ra=lambda m,s: m.rot('y',s*ang)
    return a,b
def tilt(q,ang): r=R('y',ang); return [(c,[tuple(r@np.array(p,float)) for p in z]) for c,z in q]
a,b=foldp(34,72,1.7,22); an=24
sc=lambda x0: [('',[(x0+x,y,1.75) for x,y in rrect(31,69,2)]+[(x0+rrect(31,69,2)[0][0],rrect(31,69,2)[0][1],1.75)])]
A['sefold']=render([a.rot('y',an),b.rot('y',-an),cyl(1,70).rot('x',-90).at(0,-35,.6)],yaw=-24,pitch=50,lines=tilt(sc(-17.4),an)+tilt(sc(17.4),-an)+tilt([rect(-31+i*7,-26,5,5,1.8) for i in range(4)]+[rect(-31,-14,26,20,1.8,'a')],an)+tilt([L('t',(5,24-i*4,1.8),(29-(i%3)*5,24-i*4,1.8)) for i in range(12)],-an))
tv=[box(0,0,9,92,1.6,50),box(30,1.6,3,32,4,20),box(28,-6,1.4,36,16,1.4),box(100,-4,0,26,24,58),box(99.5,-5.4,24,26.6,1.6,33.6),box(99.5,-5.4,1,26.6,1.6,22)]
A['setv']=render(tv,yaw=-24,pitch=14,lines=[fr(1.2,10.4,89.6,47.4,-.05),('a',[(1.2,-.06,26),(20,-.06,38),(34,-.06,29),(54,-.06,44),(74,-.06,30),(90.8,-.06,36)]),L('t',(112.8,-5.45,24),(112.8,-5.45,57.6)),L('',(111,-5.5,34),(111,-5.5,46)),L('',(114.6,-5.5,34),(114.6,-5.5,46))])
def spk(x,z,r,cls='a'):   # 앞에서 본 스피커: 테두리, 원뿔, 가운데 돔, 뒤쪽 자석
    f=[lathe([(r*.42,-r*.95),(r*.42,-r*.6),(r*.8,-r*.18),(r,-r*.1),(r,r*.08),(r*.9,r*.08),(r*.84,r*.02),(r*.36,-r*.3)],48).rot('x',90).at(x,0,z), lathe([(r*.36,-r*.3),(r*.3,-r*.14),(r*.16,-r*.05),(0,-r*.02)],30,cls).rot('x',90).at(x,0,z)]
    return f,[('t',[(x+r*q*cos(t),-r*h-.05,z+r*q*sin(t)) for t in np.linspace(0,2*pi,49)]) for q,h in ((.7,-.07),(.55,-.16))]+[('t',[(x+r*.95*cos(t)+r*.03*cos(u),-r*.08-.05,z+r*.95*sin(t)+r*.03*sin(u)) for u in np.linspace(0,2*pi,7)]) for t in np.arange(6)*pi/3+.3]
p,q=merge(spk(0,17,17),spk(33,10,10),spk(27,29,5.4)); A['seharman']=render(p,yaw=-30,pitch=14,lines=q)
ol=[]
for i,(c,t) in enumerate((('',1.6),('a',.7),('',.7),('',.5),('',.9))): ol.append(ext(rrect(64,44,3),t,c).at(0,0,i*8))
A['sedisplay']=render(ol,yaw=-34,pitch=26,lines=[('t',[(-28+i*5.2+1.5*cos(t),-18+j*5+1.5*sin(t),33) for t in np.linspace(0,2*pi,5)]) for i in range(12) for j in range(8)]+[L('t',(x,-22,1.6+i*8),(x,-22,8+i*8)) for x in (-29,29) for i in range(4)])
# ===== SK하이닉스
h=stack(12,36,30,t=1.5,g=.55,z=6)+[box(-5,-5,1.4,46,40,1.8)]
A['skhbm4']=render(h,yaw=36,pitch=22,lines=[L('t',(36.04,3+i*4,6.2),(36.04,3+i*4,30)) for i in range(7)]+[('t',[(-3+i*3.4+.9*cos(t),-5.05,.8+.7*sin(t)) for t in np.linspace(0,2*pi,9)]) for i in range(13)])
A['skhbm3e']=render([box(0,0,0,76,50,1.6),box(24,8,1.6,28,34,1.6,'a')]+[m for x in (5,56) for y in (4,18.4,32.8) for m in hbm(x,y,1.6,15,13,4,2)],yaw=-34,pitch=30,lines=[rect(26,10+i*8,11.4,6.6,3.25) for i in range(4)]+[rect(38.6,10+i*8,11.4,6.6,3.25) for i in range(4)])
sm=[ext(rrect(74,20,1.4),1.2).at(37,10,0)]+[box(5+i*17,3.6,1.2,12.4,12.8,2,'a' if i==1 else '') for i in range(4)]+[cyl(1.5,1.4).at(x,10,1.2) for x in (2.6,71.4)]
A['sksocamm']=render(sm,yaw=-26,pitch=44,lines=[L('t',(6+i*2,1.2,1.25),(6+i*2,2.6,1.25)) for i in range(32)])
P,Q=[],[]
for k in range(3):
    p,q=dimm(0,0,k*13,19,76,True,10); P+=p; Q+=q
A['skddr5']=render(P+[box(-3,-3+k*13,-3,82,6,3) for k in range(3)],yaw=-30,pitch=24,lines=Q)
w,q=wafer(0,30,16,13); A['sk1c']=render(w+[box(44,-24,0,30,22,2),box(47,-21,2,24,16,3,'a')],yaw=-24,pitch=40,lines=q+[rect(48+i*5.6,-20+j*7.4,4.6,6.2,5.05) for i in range(4) for j in range(2)]+[('t',[(19,-12,1.05),(44,-24,2)]),('t',[(19,-7,1.05),(44,-2,2)])])
gd=[]
for i in range(3): gd+=[box(i*24,0,0,18,26,1),box(i*24+.8,.8,1,16.4,24.4,2.4,'a' if i==1 else '')]
A['skgddr']=render(gd+[box(-4,-4,-4,74,34,1.4)],yaw=-30,pitch=34,lines=[('t',[(i*24+1.6+j*2.4+.6*cos(t),-.05,-.5+.45*sin(t)) for t in np.linspace(0,2*pi,8)]) for i in range(3) for j in range(7)]+[('t',[(i*24+3+.8*cos(t),4+.8*sin(t),3.45) for t in np.linspace(0,2*pi,12)]) for i in range(3)])
# 321단 낸드: 계단 모양으로 드러난 층과 세로 구멍
nd=[box(0,0,i*1.3,58-i*1.5,30,.95) for i in range(24)]+[box(-3,-3,-2.6,66,36,2.4)]+[cyl(.5,14+i*2.2,'a',12).at(50-i*6,15,30-i*0-(8-i)*2.6) for i in range(0)]
A['sknand']=render(nd,yaw=28,pitch=26,lines=[('a',[(3+i*4+1.1*cos(t),4+j*5.4+1.1*sin(t),30.95) for t in np.linspace(0,2*pi,12)]) for i in range(5) for j in range(5)])
ss=[ext(rrect(62,42,2),7).at(31,21),box(18,42,1.4,26,1.4,3.4,'a')]+[cyl(.9,.3).at(x,y,7) for x in (4,58) for y in (4,38)]
A['skssd']=render(ss+[box(66,0,0,26,3.4,60)]+[box(68+i*0,-.8,5+i*13,22,.8,10) for i in range(4)],yaw=-30,pitch=32,lines=[rect(8,8,46,26,7.05)]+[L('t',(8+i*2.4,-.05,1.4),(8+i*2.4,-.05,5.6)) for i in range(20)])
p,q=merge(fab(58,40,24,0,0,9,5,'',5),([box(58,10,14,16,6,5,'a'),box(74,4,0,18,30,14)],[])); A['skm15x']=render(p,yaw=-34,pitch=24,lines=q+ground(-6,-10,104,60)+[L('t',(0,-.04,8+i*5),(58,-.04,8+i*5)) for i in range(3)])
p,q=merge(fab(80,30,11,0,0,14,7,'a',0),([box(6+i*14,-7,0,10,7,5) for i in range(5)],[fr(7.6+i*14,.4,6.8,3.6,-7.05) for i in range(5)])); A['skpt7']=render(p,yaw=-28,pitch=28,lines=q+ground(-6,-18,92,56))
p,q=merge(*[fab(30,46,15,i*36,0,4,3,'a' if i==0 else '',2) for i in range(4)],([box(i*36+30,18,8,6,5,4) for i in range(3)]+[box(20,-26,0,40,12,7),cyl(5,8).at(80,-20,0),cyl(5,8).at(94,-20,0)],[])); A['skyongin']=render(p,yaw=-28,pitch=32,lines=q+ground(-6,-34,152,88))
p,q=merge(fab(60,28,10,0,0,10,3),([ext([(66,0),(92,0),(92,20),(66,20)],8,top=[(68,2),(90,2),(90,18),(68,18)]),box(60,8,3,6,6,4,'a')]+[lathe([(0,7),(2.6,5.4),(3,3.4),(1.8,1.8),(.5,1.6),(.5,0)][::-1],14).at(x,-9,0) for x in (6,18,30,42,70,82)],[])); A['skindiana']=render(p,yaw=-32,pitch=24,lines=q+ground(-8,-16,108,50))
# ===== 애플 (상표는 그리지 않음)
def cam(x,y,z,r,cls=''): return [cyl(r,1.4,n=30).at(x,y,z),tube(r*.78,r*.5,.5,cls,n=30).at(x,y,z+1.4)]
bk=ext(rrect(36,76,5.4),3).at(0,0,0); ip=[bk,ext(rrect(34,18,4.6),1.2).at(0,28,3)]+cam(-10.4,32,4.2,4)+cam(-10.4,23.6,4.2,4)+cam(-1.4,28,4.2,4,'a')+[cyl(1.3,.4).at(11,32,4.2),cyl(1.1,.4).at(11,24,4.2)]
ft=ext(rrect(36,76,5.4),3).at(44,-6,0)
pts=rrect(33.6,73.6,4.6); A['apiphone']=render(ip+[ft],yaw=-24,pitch=52,lines=[('',[(44+x,-6+y,3.05) for x,y in pts+[pts[0]]]),('',[(44+x,24.6+y,3.1) for x,y in (lambda q:q+[q[0]])(rrect(9,2.6,1.2))])]+[rect(31.6+i*6.6,-36,4.8,4.8,3.08) for i in range(4)])
a,b=foldp(40,54,1.5,0); an=16
A['apfold']=render([a.rot('y',an),b.rot('y',-an)],yaw=22,pitch=46,lines=tilt([('',[(-20.4+x,y,1.55) for x,y in rrect(38,52,2.4)+[rrect(38,52,2.4)[0]]]),rect(-36,-20,30,28,1.6),L('t',(-36,14,1.6),(-10,14,1.6)),L('t',(-36,18,1.6),(-18,18,1.6))],an)+tilt([('',[(20.4+x,y,1.55) for x,y in rrect(38,52,2.4)+[rrect(38,52,2.4)[0]]])]+[rect(5+i*11,-20+j*11,8.6,8.6,1.6,'a' if (i,j)==(1,2) else 't') for i in range(3) for j in range(4)],-an))
lt,f=laptop(60,40,1.6,104); pad=ext(rrect(32,44,2.6),1.2).rot('x',68).at(52,20,20.6); r68=R('x',68)
A['apmac']=render(lt+[pad],yaw=-22,pitch=20,lines=keys(60,40,1.65,19,37,14,5)+[rect(-13,3,26,14,1.65)]+f([fr(-28.6,1.4,57.2,35.4,-.05)]+[('a',[(-28.6,-.06,10),(-14,-.06,20),(2,-.06,13),(16,-.06,26),(28.6,-.06,18)])])+[(c,[tuple(r68@np.array(p,float)+np.array([52,20,20.6])) for p in q]) for c,q in [('',[(x,y,1.25) for x,y in rrect(29.6,41.6,2)+[rrect(29.6,41.6,2)[0]]]),rect(-11,-16,22,14,1.3)]])
wt=[ext(rrect(22,26,6),7).at(0,0,0),ext(rrect(20,24,5.4),1).at(0,0,7),cyl(1.8,1.6,'a').rot('y',90).at(11,5,3.6),box(11,-6,2.6,.6,5,2),ext([(-8,13),(8,13),(7,34),(-7,34)],2).at(0,0,2),ext([(-8,-13),(8,-13),(7,-34),(-7,-34)],2).at(0,0,2)]
bud=lambda x,s:[lathe([(0,0),(3,.8),(4.2,3),(4,5.4),(2.6,7.4),(1.8,8.6),(0,9)],24).rot('y',s*70).at(x,0,10), cyl(1.5,12,n=20).at(x+s*1.2,0,-2)]
A['apwatch']=render(wt+[m.rot('x',60).at(32,0,8) for m in bud(0,-1)+bud(12,1)],yaw=-20,pitch=50,lines=[('t',[(7.4*cos(t),7.4*sin(t),8.05) for t in np.linspace(0,2*pi,30)]),('a',[(5.6*cos(t),5.6*sin(t),8.05) for t in np.linspace(.4,5,24)]),L('t',(0,0,8.06),(0,5,8.06)),L('t',(0,0,8.06),(3.4,-1.6,8.06))]+[('t',[(x,-17-i*3.4,4.02),(x+1.4,-17-i*3.4,4.02)]) for i in range(5) for x in (-.7,)])
ap=[ext(rrect(40,80,5),2.4)]+[ext(rrect(8.6,8.6,2.2),1.6,'a' if k==4 else '').at(-13+(k%3)*13,20-(k//3)*13,7+(k%2)*3) for k in range(9)]
pts=rrect(37.4,77.4,4.2); A['apstore']=render(ap,yaw=-30,pitch=36,lines=[('',[(x,y,2.45) for x,y in pts+[pts[0]]])]+[rect(-14+i*10,-35,7,7,2.5) for i in range(3)])
sv=[box(0,0,i*9,70,50,7.4) for i in range(3)]+[box(75-3,0,0,0.1,.1,.1)]
A['apintel']=render(sv[:3]+[box(6+i*15,8,25.4,11,14,1.6,'a' if i==1 else '') for i in range(4)]+[box(6+i*7.5,30,25.4,1.4,16,3) for i in range(8)],yaw=-34,pitch=28,lines=[('t',[(3+c*3.4+(r%2)*1.7,-.05,j*9+1.6+r*2),(4.6+c*3.4+(r%2)*1.7,-.05,j*9+1.6+r*2)]) for j in range(3) for r in range(3) for c in range(18)])
# ===== TSMC
def gaa(n, x0=0, back=False, w=9, gate='a', sheets=3, y0=0):
    """나노시트 트랜지스터: 게이트가 판을 네 면에서 감싸요"""
    p=[]
    for k in range(n):
        x=x0+k*17; p+=[box(x,-12,3+i*4.4,w,44,1.5) for i in range(sheets)]+[box(x-.6,-20+y0,1,w+1.2,8.4,sheets*4.4+1.4),box(x-.6,32,1,w+1.2,8.4,sheets*4.4+1.4)]
    p+=[box(x0-4,4,0,n*17-1,12,sheets*4.4+5,gate)]
    return p
A['tsn2']=render(gaa(3)+[box(-8,-26,-5,62,72,5)],yaw=-36,pitch=28)
A['tsa16']=render(gaa(2,4)+[box(-6,-24,-3,50,68,3)]+[box(-6+i*13.4,-24,-9,8,68,3.6) for i in range(4)]+[box(-6,-24+i*17.5,-16,50,11,4.4,'a') for i in range(4)]+[box(9+k*17,-17,-3.02,3,3,.02) for k in range(2)],yaw=-36,pitch=20)
A['tsa14']=render([box(-6,-24,-4,72,66,4)]+gaa(4,2,w=6,sheets=4)+[box(0,-18+i*0,24+i*5,62,5,2.4) for i in range(1)]+[box(4+k*17,-20,22,3,58,2) for k in range(4)],yaw=-32,pitch=30)
co=[box(0,0,0,84,60,2.4),box(8,7,3.4,68,46,1.2),box(27,10,5.2,14.4,40,1.8,'a'),box(42.6,10,5.2,14.4,40,1.8,'a')]+[m for x in (11,60.6) for i in range(4) for m in hbm(x,10+i*10.3,5.2,12.6,9,3,1.7)]
A['tscowos']=render(co,yaw=-30,pitch=30,lines=[('t',[(4+i*4+1.1*cos(t),-.05,-.9+.8*sin(t)) for t in np.linspace(0,2*pi,9)]) for i in range(20)]+[rect(28+(i%2)*6.6,11.4+j*7.6,5.8,6.4,7.05) for i in range(2) for j in range(5)]+[rect(43.6+(i%2)*6.6,11.4+j*7.6,5.8,6.4,7.05) for i in range(2) for j in range(5)])
p,q=merge(fab(50,40,16,0,0,7,4,'a',3),fab(50,40,16,58,0,7,4,'',3),([box(50,14,7,8,7,5),ext([(20,-26),(64,-22),(64,-10),(20,-10)],8),cyl(4.4,9).at(80,-18,0),cyl(4.4,9).at(92,-18,0)]+[cyl(.9,8,n=10).at(x,-22,0) for x in (2,8)]+[limb((2,-22,3.6),(4.6,-22,3.6),.6,.6),limb((4.6,-22,3.4),(4.6,-22,6.6),.6,.6)],[])); A['tsarizona']=render(p,yaw=-28,pitch=28,lines=q+ground(-8,-32,124,82))
# ===== 인텔
pk=[box(0,0,0,58,40,1.6),box(8,8,1.6,20,24,1.4,'a'),box(28.6,8,1.6,12,15,1.4),box(28.6,23.6,1.6,12,8.4,1.4),box(41.2,8,1.6,8,24,1.4)]+[box(3+i*5.4,2.4,1.6,3.2,2,.9) for i in range(10)]+[box(3+i*5.4,35.6,1.6,3.2,2,.9) for i in range(10)]
A['inpanther']=render(pk,yaw=-32,pitch=40,lines=[rect(9.6+i*4.6,9.6+j*7.4,3.8,6.4,3.05) for i in range(4) for j in range(3)]+[rect(42.4,9.4+j*5.8,5.6,4.8,3.05) for j in range(4)])
nv=[ext(rrect(46,54,1.6),1.6).at(23,27),ext(rrect(38,40,2.4),1.6).at(23,27,1.6),ext(rrect(32,34,2),1.8).at(23,27,3.2)]
A['innova']=render(nv+[box(-10,-10,-5,66,74,3),box(-4,-3,-2,3,60,5),box(47,-3,-2,3,60,5),limb((53,-6,1.6),(53,58,1.6),.7,.7,'a')],yaw=-34,pitch=36,lines=[rect(10,14,8,3,5.05),L('t',(10,40,5.05),(30,40,5.05)),L('t',(10,37,5.05),(24,37,5.05))])
cw=[box(0,0,0,78,54,2),box(2,14,2,9,26,1.2),box(67,14,2,9,26,1.2)]
for i in range(3): cw+=[box(13+i*17.6,4,2,16.4,46,1.4,'a')]+[box(14+i*17.6,5+j*11.4,4.4,14.4,10,1.2) for j in range(4)]
A['inclear']=render(cw,yaw=-30,pitch=34,lines=[rect(15+i*17.6+a*3.4,6+j*11.4+b*4.4,2.8,3.8,5.65) for i in range(3) for j in range(4) for a in range(4) for b in range(2)])
A['in18a']=render(gaa(2,6,sheets=4,w=10)+[box(-2,-22,-3,46,64,3)]+[box(6+k*17,-22,-8,10,64,4) for k in range(2)]+[box(-2,-22+i*22,-14,46,14,4.4,'a') for i in range(3)]+[box(0,-18,28,42,5,2.4),box(0,30,28,42,5,2.4)],yaw=30,pitch=22)
eu=[box(0,0,0,96,34,6),box(2,2,6,26,30,26),box(30,2,6,34,30,36),box(66,2,6,28,30,22),cyl(8,9,'a').at(47,17,42),box(70,8,28,18,16,5),box(-18,8,0,16,18,20),limb((-3,17,12),(3,17,14),2,2),box(100,6,0,16,22,30)]
A['in14a']=render(eu,yaw=-28,pitch=22,lines=[fr(5,10,20,18,1.95),fr(33,10,12,28,1.95),fr(48,10,13,28,1.95),fr(69,10,10,14,1.95),fr(81,10,10,14,1.95)]+[L('t',(102+i*2.4,5.95,3),(102+i*2.4,5.95,26)) for i in range(6)]+[rect(-22,-8,142,52,0)])
# ===== AMD
mi=[box(0,0,0,76,62,2),box(5,5,2,66,52,1)]
for i in range(2):
    for j in range(2): mi+=[box(20+i*18.6,8+j*23.6,3,17.4,22.4,1.6)]+[box(21+i*18.6+a*8,9+j*23.6+b*10.4,4.6,7.4,9.6,1,'a') for a in range(2) for b in range(2)]
mi+=[m for x in (7,58) for k in range(6) for m in hbm(x,7+k*8.1,3,11,7,2,2)]
A['ammi']=render(mi,yaw=-34,pitch=34)
tr=[(4+i*3.5,2.8,'') for i in range(9)]+[(36.4+i*2.6,1.9,'a') for i in range(5)]+[(50+i*3.5,2.8,'') for i in range(7)]
hp=rack(52,30,78,tr); A['amhelios']=render(hp,yaw=-30,pitch=16,lines=[fr(4+k*11.4,z+.5,9.6,t-1,.45) for z,t,c in tr if c=='' for k in range(4)]+[L('t',(4,.45,z+1),(48,.45,z+1)) for z,t,c in tr if c])
ve=[box(0,0,0,76,68,2),box(28,14,2,20,40,1.6,'a')]+[box(x,5+k*15,2,10,13.4,1.4) for x in (3.4,15.4,50.6,62.6) for k in range(4)]
A['amvenice']=render(ve,yaw=-34,pitch=38,lines=[rect(29.6,16+k*9.2,16.8,8,3.65) for k in range(4)]+[('t',[(x+5,5+k*15,3.45),(x+5,18.4+k*15,3.45)]) for x in (3.4,15.4,50.6,62.6) for k in range(4)])
# 여덟 다리 모양 뚜껑의 데스크톱 CPU
oc=[(4,0),(12,0),(12,4),(18,4),(18,0),(26,0),(26,4),(30,4),(30,12),(26,12),(26,18),(30,18),(30,26),(26,26),(26,30),(18,30),(18,26),(12,26),(12,30),(4,30),(4,26),(0,26),(0,18),(4,18),(4,12),(0,12),(0,4),(4,4)]
A['amryzen']=render([box(-4,-4,0,38,38,1.4),ext(oc,2.6).at(0,0,1.4)]+[box(5+i*3,-3,1.4,1.4,1.6,.8,'a') for i in (3,4)],yaw=-36,pitch=38,lines=[rect(7,8,16,1.6,4.05),L('t',(7,13,4.05),(19,13,4.05)),L('t',(7,16,4.05),(21,16,4.05)),rect(8,19,5,5,4.05)]+[('t',[(-4+1.4+i*1.7,-4.05,-.0),(-4+1.4+i*1.7,-4.05,-.01)]) for i in range(2)])
gp=[ext(rrect(30,16,7),4).at(0,-34,0),limb((-10,-36,2),(-15,-48,1.6),4.6,3.4),limb((10,-36,2),(15,-48,1.6),4.6,3.4),cyl(2.6,1.6).at(-5,-38,4),cyl(2.6,1.6).at(5,-38,4)]
A['amradeon']=render([ext(rrect(30,62,3),13).rot('x',90).at(-14,16,33),box(-24,2,0,20,14,2)]+gp+[box(12,0,6,52,3,24),box(10.8,-3,2,1.2,9,34)]+sum([[tube(9.4,8.8,.8).rot('x',90).at(x,0,18),cyl(2.6,1,'a').rot('x',90).at(x,0,18)] for x in (25,46.6)],[]),yaw=-22,pitch=26,lines=[L('a',(-28.6,2.9,58),(-28.6,2.9,8))]+[('t',[(x+9*q*cos(a+q*.7),-.85,18+9*q*sin(a+q*.7)) for q in (.32,.6,.92)]) for x in (25,46.6) for a in np.arange(9)*2*pi/9]+[('t',[(-10+1*cos(t),-32+1*sin(t),4.05) for t in np.linspace(0,2*pi,9)])])
fp=[box(0,0,0,80,56,1.4),box(28,18,1.4,22,22,1.2),box(31,21,2.6,16,16,1.6,'a'),box(-2,6,1.4,10,9,6),box(-2,20,1.4,8,12,8),box(60,4,1.4,18,8,3.4),box(60,44,1.4,18,8,3.4)]+[box(30+i*8,44,1.4,6,8,1) for i in range(3)]+[box(14+i*4,4,1.4,2.4,5,2.2) for i in range(6)]+[cyl(1.6,.4).at(x,y,1.4) for x in (4,76) for y in (3,53)]
A['amfpga']=render(fp,yaw=-30,pitch=38,lines=[L('t',(31+i*2,21,4.25),(31+i*2,37,4.25)) for i in range(1,8)]+[L('t',(31,21+i*2,4.25),(47,21+i*2,4.25)) for i in range(1,8)]+[('t',[(50,22+i*3,1.45),(56,22+i*3,1.45),(60,8+i*.8,1.45)]) for i in range(5)])
MAP={'NVDA':{'베라 루빈':'nvrubin','블랙웰 · 블랙웰 울트라':'nvblackwell','루빈 울트라':'nvultra','그록 LPU 추론 가속기':'nvlpu','DGX 스테이션':'nvdgxst','베라 CPU':'nvvera','NV링크':'nvlink','스펙트럼 이더넷 스위치':'nvspectrum','커넥트X · 블루필드':'nvnic','지포스 RTX 50 시리즈':'nvrtx','RTX 스파크':'nvspark','드라이브 하이페리온':'nvhyper','젯슨 토르 · 아이작 그루트':'nvjetson','쿠다':'nvcuda','AI 모델 · 플랫폼':'nvmodels'},
'005930':{'HBM4E':'seh4e','HBM5':'seh5','서버 D램 · SSD':'seserver','2나노 공정':'se2nm','엑시노스 2600':'seexynos','테슬라 AI6 위탁 생산':'setaylor','갤럭시 스마트폰':'sefold','TV · 가전':'setv','하만':'seharman','삼성디스플레이':'sedisplay'},
'SKHY':{'HBM4':'skhbm4','HBM3E · 맞춤형 HBM':'skhbm3e','AI 서버용 SOCAMM':'sksocamm','서버용 DDR5':'skddr5','1c 공정':'sk1c','모바일 · 그래픽 D램':'skgddr','321단 낸드':'sknand','기업용 SSD · 솔리다임':'skssd','청주 M15X':'skm15x','청주 P&T7':'skpt7','용인 클러스터':'skyongin','미국':'skindiana'},
'AAPL':{'아이폰 18 프로 · 프로 맥스':'apiphone','아이폰 듀오':'apfold','맥 · 아이패드':'apmac','애플 워치 · 에어팟':'apwatch','앱스토어 · 구독 서비스':'apstore','애플 인텔리전스':'apintel'},
'TSM':{'N2 (2나노)':'tsn2','A16 (1.6나노)':'tsa16','A14 이후':'tsa14','CoWoS 패키징':'tscowos','해외 공장':'tsarizona'},
'INTC':{'코어 울트라 시리즈 3':'inpanther','노바 레이크':'innova','제온 6+ 클리어워터 포레스트':'inclear','인텔 18A 공정':'in18a','인텔 14A 공정':'in14a'},
'AMD':{'인스팅트 MI455X':'ammi','헬리오스 랙':'amhelios','에픽 베니스':'amvenice','라이젠':'amryzen','라데온 · 게임기 칩':'amradeon','FPGA · 임베디드':'amfpga'}}
