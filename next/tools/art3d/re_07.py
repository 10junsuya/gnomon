"""일라이 릴리 · 애브비 · 머크 · 화이자 : 약이 담긴 모양과 몸에서 일하는 자리"""
from hlr import *
from famous import limb
from chips import L, rect, fr, sd
A = {}
P = lambda pts, w, y=0, cls='', cr=28: ext(pts, w, cls, cr).rot('x', 90).at(0, y+w)
circ = lambda x, z, r, y, c='t', n=24, k=1: (c, [(x+r*cos(t), y, z+r*k*sin(t)) for t in np.linspace(0, 2*pi, n+1)])
def ball(r, x=0, y=0, z=0, cls='', kx=1, ky=1, kz=1, n=28): return lathe([(r*sin(t), -r*cos(t)) for t in np.linspace(0, pi, 15)], n, cls, 40).sc(kx, ky, kz).at(x, y, z)
def sweep(pts, r, cls='', n=14):
    """길을 따라 도는 관. r 은 숫자이거나 점마다의 굵기"""
    p = np.array(pts, float); m = len(p); r = [r]*m if np.isscalar(r) else list(r); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1)[:,None]
    u = np.cross(T[0], [0,0,1]); u = np.cross(T[0], [0,1,0]) if np.linalg.norm(u) < .1 else u; v = []
    for i in range(m):
        u = u-(u@T[i])*T[i]; u /= np.linalg.norm(u); w = np.cross(T[i], u); v += [tuple(p[i]+r[i]*(cos(2*pi*k/n)*u+sin(2*pi*k/n)*w)) for k in range(n)]
    return M(v, [[i*n+k, i*n+(k+1)%n, (i+1)*n+(k+1)%n, (i+1)*n+k] for i in range(m-1) for k in range(n)]+[list(range(n))[::-1], [(m-1)*n+k for k in range(n)]], cls, 60)
def curve(pts, n=24):
    """점들을 부드럽게 지나는 길"""
    p = np.array(pts, float); q = np.vstack([2*p[0]-p[1], p, 2*p[-1]-p[-2]]); out = []
    for i in range(1, len(q)-2):
        for t in np.linspace(0, 1, max(3, n//(len(p)-1)), endpoint=i==len(q)-3): a, b, c, d = q[i-1:i+3]; out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(out)
def shell(outer, inner, n=24, cls=''):
    """반으로 가른 통. outer, inner: 점 수가 같은 (반지름, 높이)"""
    k = len(outer); prof = list(outer)+list(inner)[::-1]; m = len(prof); v = [(max(r,1e-3)*cos(pi*j/n), max(r,1e-3)*sin(pi*j/n), z) for j in range(n+1) for r, z in prof]
    f = [[j*m+i, (j+1)*m+i, (j+1)*m+(i+1)%m, j*m+(i+1)%m] for j in range(n) for i in range(m)]
    f += [[i, i+1, m-2-i, m-1-i] for i in range(k-1)]+[[n*m+q for q in (m-1-i, m-2-i, i+1, i)] for i in range(k-1)]
    return M(v, f, cls, 34)
def mv(g, rots=(), at=(0,0,0)):
    ps, ls = g; o = []
    for m in ps:
        for ax, d in rots: m = m.rot(ax, d)
        o.append(m.at(*at))
    q = []
    for c, p in ls:
        p = np.array(p, float)
        for ax, d in rots: p = p @ R(ax, d).T
        q.append((c, [tuple(x) for x in p+np.array(at, float)]))
    return o, q
def syr(r=3.4, l=30, nd=12, push=.45, cls='', nc='', fl=8):
    """바늘 끝이 원점, 위로 선 주사기"""
    b = nd+3.4
    o = [cyl(.35,nd,nc,8), lathe([(1.1,nd-1),(1.4,nd+1.6),(r*.5,nd+3.4)],20,cls), lathe([(r*.6,b),(r,b+1.6),(r,b+l)],30,cls), ext(rrect(fl*2,r*2.2,r),1.2,cls).at(0,0,b+l), cyl(r*.42,l*push,cls).at(0,0,b+l+1), cyl(r*1.05,1.2,cls).at(0,0,b+l+1+l*push)]
    return o, [('t',ringz(b+l*(1-push),r+.04))]+[('t',[((r+.04)*sin(t),-(r+.04)*cos(t),b+4+i*3) for t in np.linspace(-.5,.4 if i%2 else .1,6)]) for i in range(int((l-6)/3))]
def vial(r=8, h=18, neck=.62, cap='', x=0, y=0, z=0): return [lathe([(r*.94,0),(r,.8),(r,h),(r*neck,h+r*.42),(r*neck,h+r*.42+1.6)],36).at(x,y,z), cyl(r*neck+1.1,2.6).at(x,y,z+h+r*.42+1.4), cyl(r*neck+1.5,2,cap).at(x,y,z+h+r*.42+4)]
def anti(s=1, cls='', stem='', tip=''):
    """Y 모양 항체. 갈라지는 곳이 원점, 팔은 위로"""
    o = [limb((-1.3*s,0,-1*s),(-1.3*s,0,-15*s),1.3*s,1.3*s,stem), limb((1.3*s,0,-1*s),(1.3*s,0,-15*s),1.3*s,1.3*s,stem)]
    for k in (-1,1): c = cls if k < 0 else (tip or cls); o += [limb((k*1.6*s,0,.6*s),(k*9*s,0,12*s),1.4*s,1.4*s,c), limb((k*5.6*s,0,1.8*s),(k*11.6*s,0,10.6*s),1.3*s,1.3*s,c)]
    return o
def ellz(H, n=40, cls='', cr=40): return M([(cx+rx*cos(2*pi*k/n), ry*sin(2*pi*k/n), z) for z,rx,ry,cx in H for k in range(n)], [[i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k] for i in range(len(H)-1) for k in range(n)]+[list(range(n))[::-1],[(len(H)-1)*n+k for k in range(n)]], cls, cr)
def skin(w, d, hs=(2,7,16), top=0, seed=3):
    """피부 토막: 겉층, 진피, 지방. 윗면이 z=top"""
    z, o = top, []
    for h in hs: z -= h; o.append(box(-w/2,-d/2,z,w,d,h))
    rs = np.random.RandomState(seed); ls = []; r = hs[2]/4.6
    for j in range(2):
        for i in range(int(w/(r*2.3))): x = -w/2+r*1.5+i*r*2.25+(j%2)*r*.9; (x+r < w/2) and ls.append(circ(x, z+r*1.25+j*r*2.15, r*(.86+.14*rs.rand()), -d/2-.05, 't', 12, .9))
    return o, ls
tab = lambda r, h, cls='': lathe([(0,0),(r*.8,0),(r,h*.28),(r,h*.72),(r*.8,h),(0,h)], 32, cls, 40)
def cap(r, l, c1='', c2=''):
    """x 로 누운 캡슐"""
    f = lambda s, c: lathe([(r*s*sin(t), -r*s*cos(t)) for t in np.linspace(0,pi/2,8)]+[(r*s,l*.5)], 24, c, ax='x')
    return [f(1.06,c1), f(1,c2).rot('z',180).at(l,0,0)]
# ===== 일라이 릴리
# 마운자로: 배에 대고 누르는 굵은 펜, 바늘이 지방층까지
s, ls = skin(56,30); s += [lathe([(8.8,0),(8.8,3),(7.4,5),(7.2,33),(6.4,35)],40).at(0,-4,0), tube(8,6.4,3.4,'a').at(0,-4,35), lathe([(5.6,0),(5.6,6),(4.8,7)],32).at(0,-4,37)]
A['r07_mounj'] = render(s, yaw=28, pitch=18, lines=ls+[('t',ringz(10,7.4,0,-4)), ('t',ringz(15,7.36,0,-4)), ('a',[(0,-15.06,0),(0,-15.06,-13)]), ('a',[(-2.4,-15.06,-14),(0,-15.06,-17),(2.4,-15.06,-14)]), ('a',[(-5,-15.06,-13),(-6.4,-15.06,-16)]), ('a',[(5,-15.06,-13),(6.4,-15.06,-16)])])
# 파운데이요: 이레치 알약 통, 오늘 칸만 열렸어요
b, ls = [box(0,0,0,99,18,2)]+[box(i*14,0,2,1,18,9) for i in range(8)]+[box(0,0,2,99,1,9), box(0,17,2,99,1,9)], []
for i in range(7):
    b += [tab(4.6,3,'a').at(i*14+7.5,8.5,7.4)] if i==3 else []
    b += [box(i*14+1,0,11,13,18,1.2)] if i != 3 else [box(i*14+1,17,11,13,1.2,18)]
    if i != 3: ls += [rect(i*14+4,4,7,10,12.25)]
b += [tab(4.6,3.4,'a').at(66,-13,0)]
A['r07_found'] = render(b, yaw=-26, pitch=34, lines=ls+[('a',[(62.4,-13,3.45),(69.6,-13,3.45)])])
# 레타트루타이드: 한 가닥이 세포막의 받는 자리 셋에 한꺼번에 닿아요
b, ls = [box(-46,-13,-9,92,26,9)], [('t',[(-46,-13.05,-4.5),(46,-13.05,-4.5)])]
for i in range(15): x = -42.8+i*6.1; ls += [circ(x,-1.9,1.5,-13.05,'t',12), circ(x,-7.1,1.5,-13.05,'t',12)]
for x, k in ((-29,5),(0,6),(29,4)): b += [cyl(3,7+k%3,n=18).at(x+6*cos(2*pi*j/k+.3),6*sin(2*pi*j/k+.3),0) for j in range(k)]+[shell([(7,10),(9,18)],[(5.4,10),(7.4,18)]).at(x,1,0)]
b += [sweep(curve([(-42,0,25),(-36,0,20),(-29,0,13),(-21,0,20),(-14.5,0,25),(-8,0,20),(0,0,13),(8,0,20),(14.5,0,25),(21,0,20),(29,0,13),(36,0,20),(42,0,25)],120),1.7,'a',14)]
A['r07_reta'] = render(b, yaw=-22, pitch=20, lines=ls)
# 키순라: 신경 세포 사이에 쌓인 덩어리를 항체가 붙잡아요
def nerve(x, z, s, sd0, skip):
    o = [ball(7*s,x,0,z,kx=1.1,kz=.95)]
    for i, a in enumerate(range(20,380,60)):
        if i in skip: continue
        c, q = cos(radians(a)), sin(radians(a)); g = 1 if i%2 else -1
        o += [sweep(curve([(x+c*5*s,0,z+q*5*s),(x+c*13*s,g*2,z+q*12*s+g*1.4),(x+c*21*s-g*q*4,g*3,z+q*20*s)]),np.linspace(2.4*s,.7*s,24)), sweep(curve([(x+c*13*s,g*2,z+q*12*s+g*1.4),(x+c*18*s+g*q*5,-2,z+q*16*s-c*g*5)]),np.linspace(1.3*s,.6*s,24))]
    return o
pl = [ball(r,x,y,z,'a',n=16) for r,x,y,z in ((5,0,0,0),(4,5,-2,3),(4,-4,-3,4),(3.6,4,-3,-4),(3.8,-5,-1,-3),(3,0,-5,-1),(3,1,-2,7),(2.6,9,0,-1))]
b = nerve(-31,3,1,0,(0,))+nerve(33,-2,1.05,0,(2,3))+pl
for a, p in ((150,(3,-1,15)),(20,(-6,-1,-14)),(-55,(18,-2,-9))): b += mv((anti(.62),[]),[('y',a)],p)[0]
A['r07_kis'] = render(b, yaw=8, pitch=12, lines=[circ(x,z,2.6,-8.5,'t') for x,z in ((-31,3.6),(33,-1.4))])
# 버제니오: 세포가 둘로 늘어나는 길목을 막아요
def pc(a, r, z=2, k=0): x, y = 35*cos(radians(a)), 35*sin(radians(a)); return [lathe([(r,0),(r,1.6),(r*.9,2.6)],36).at(x,y,z), lathe([(r*.42,0),(r*.42,1),(r*.3,1.8)],24).at(x,y,z+2.6)]
b = [tube(37,33,2,n=64)]+pc(200,8)+pc(112,10)+pc(38,13)+pc(-26,10)+pc(-58,10)
u = radians(160); g = [cyl(1.5,15).at(-9,0,0), cyl(1.5,9).at(9,0,0), box(-12,-1.4,11,25,2.4,3.2,'a'), box(-11.5,-2.5,0,5,5,2), box(6.5,-2.5,0,5,5,2)]
b += mv((g,[]),[('z',160)],(35*cos(u),35*sin(u),0))[0]
A['r07_verz'] = render(b, yaw=30, pitch=38, lines=[('',[((35+k)*cos(radians(a)),(35+k)*sin(radians(a)),2.05) for a,k in ((z-5,-5),(z,0),(z-5,5))]) for z in (84,262)])
# ===== 애브비
# 스카이리치: 배에 붙여 두면 약이 들어가는 주입기
arc = [(90*sin(t),90*cos(t)-90) for t in np.linspace(-.42,.42,22)]
b = [P(arc+[(x*.93,z-7) for x,z in arc[::-1]],50,-25,cr=40), ext(rrect(52,38,15),1.4).at(0,0,-1), ext(rrect(44,31,13),9,top=rrect(36,24,10)).at(0,0,.4), ext(rrect(8,8,3.9),1.4,'a').at(-12,0,9.4)]
pil = lambda w, d, r, x, z, c='': (c,[(px+x,py,z) for px,py in rrect(w,d,r)]+[(rrect(w,d,r)[0][0]+x,rrect(w,d,r)[0][1],z)])
A['r07_sky'] = render(b, yaw=-28, pitch=36, lines=[pil(20,9,4.4,5,9.5), pil(14,5,2.4,4,9.5,'t'), ('t',[(7,-2.5,9.5),(7,2.5,9.5)])]+[('t',[(-24+k,-17-k*.3,.45) for k in (0,.01)])])
# 린버크: 무릎 관절. 부어오른 자리만 노랗게
b = [limb((3,4,34),(0,0,12),5.8,5.6), ball(8,-6.4,0,8,ky=1.25), ball(8,6.4,0,8,ky=1.25), lathe([(5.4,-32),(5.8,-18),(10,-7),(12.6,-3.4),(12,-1.4)],36).sc(1,.8,1), limb((11,6,-8),(10,5,-32),2.4,2), ball(5,0,-11.5,13,ky=.55,kz=1.1)]
b += [tube(6.4,3.6,2.4,'a',28).sc(1,1.2,1).at(x,-1,-1.4) for x in (-6.2,6.2)]+[sweep(curve([(0,-12,9),(0,-12,0),(0,-8,-11)]),2)]
b += [ext(rrect(20,10,4.9),2.4,top=rrect(17,7.4,3.6)).rot('x',68).at(33,-4,-18), ext(rrect(20,10,4.9),2.4,top=rrect(17,7.4,3.6)).rot('x',180).rot('x',68).at(33,-4,-18)]
A['r07_rinv'] = render(b, yaw=26, pitch=10)
# 휴미라: 미리 채운 주사기 하나 뒤로 똑같이 만든 복제약이 줄줄이
b, ls = [], []
for i in range(5):
    g = mv(syr(3.6 if i==0 else 2.8,30,10,.4,'a' if i==0 else '','a' if i==0 else '',8 if i==0 else 6.4),[('y',90)],(0 if i==0 else 12+i*3,(0 if i==0 else 4+i*11),3.6)); b += g[0]; ls += [(('a' if i==0 else c),p) for c,p in g[1]]
A['r07_humi'] = render(b, yaw=-38, pitch=42, lines=ls)
# 브레일라: 신경 끝과 끝 사이에서 신호를 조절해요
up = [(-4,44),(-4,30),(-8,24),(-19,20),(-23,13),(-22,6),(-18,4),(18,4),(22,6),(23,13),(19,20),(8,24),(4,30),(4,44)]; dn = [(-20,-9),(-24,-12),(-23,-18),(-12,-25),(-6,-32),(-6,-40),(6,-40),(6,-32),(12,-25),(23,-18),(24,-12),(20,-9)]
b = [P(up,14,-7,cr=40), P(dn,14,-7,cr=40)]+[box(x+k,-5,-9,1.8,8,3.4) for x in (-15,-5,5,15) for k in (-2.4,1)]
b += [ball(1.35,x,-4,z,'a',n=12) for x,z in ((-15,-3),(-9,0),(-5,-2.6),(0,.6),(5,-3),(11,0),(15.4,-2.4))]
v = [(-13,13),(-4,16),(6,14),(14,12),(-7,8.6),(1,8.8),(10,7.6)]
A['r07_vray'] = render(b, yaw=26, pitch=14, lines=[circ(x,z,2.7,-7.05,'',18) for x,z in v]+[circ(x+q,z+w,.6,-7.06,'a',8) for x,z in v for q,w in ((-.9,.5),(1,.2),(0,-1.1))])
# 보톡스(치료용): 편두통에 맞는 이마, 관자놀이, 뒷목 자리
def head():
    H = [(-26,5.4,5.6,3),(-16,5.2,5.6,2.4),(-11,5.4,6.4,1.4),(-9.6,6.2,9.6,-1.4),(-6,7.4,10.8,-1.4),(0,8.6,11.4,-.8),(6,9.4,12,0),(12,9.6,12.4,.4),(17,9,11.8,.8),(21,7,9.4,1),(23.6,4,5.4,1.2),(24.6,.4,.6,1.2)]; n = 36
    v = [(rx*cos(2*pi*k/n), cy+ry*sin(2*pi*k/n), z) for z,rx,ry,cy in H for k in range(n)]
    f = [[i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k] for i in range(len(H)-1) for k in range(n)]+[list(range(n))[::-1]]
    nose = M([(0,-11.6,8),(-2.2,-11,.6),(2.2,-11,.6),(0,-15.4,1.4)],[[0,1,3],[0,3,2],[1,2,3],[0,2,1]])
    return [M(v,f,'',44), nose]+[ball(3.2,k*9.2,1.6,3.4,kx=.35,ky=.7) for k in (-1,1)]
b = head()+[ellz([(-36,25,10,0),(-31,24,9.6,0),(-27.6,17,7.6,0),(-26,11,6.6,0),(-24.4,7.4,6,0),(-22,5.4,5.6,0)]).at(0,3,0)]
b += [ball(1.1,x,y,z,'a',n=12) for x,y,z in ((3,-11.4,14),(7,-8,14.6),(9.2,-2.4,12),(9.4,1.4,10.4),(9,4.6,13),(7.4,9,2),(5.6,10,-1.6),(5,7.4,-12),(4.6,7.8,-17))]
g = mv(syr(1.9,17,8,.45,fl=4.4),[('y',72)],(9.6,-2.2,12)); b += g[0]
A['r07_btx'] = render(b, yaw=58, pitch=8, lines=g[1])
# 보톡스 코스메틱: 납작한 유리병에서 가는 주사기로 뽑아요
b = vial(11,14,.6,'a'); g = mv(syr(2.8,28,13,.6,fl=7),[],(0,0,13)); b += g[0]+vial(11,14,.6,'',30,12)
A['r07_btxc'] = render(b, yaw=24, pitch=20, lines=g[1]+[('t',ringz(4,11.04)), ('t',ringz(12,11.04)), ('t',ringz(4,11.04,30,12)), ('t',ringz(12,11.04,30,12))])
# 쥬비덤: 피부 밑에 젤을 채우면 꺼진 자리가 올라와요
xs = np.linspace(-32,32,34); tp = [(x, 6.4*np.exp(-(x/11)**2)) for x in xs]
b = [P([(-32,-24),(32,-24)]+[(x,z*.55-9) for x,z in tp[::-1]],28,-14,cr=40), P([(x,z*.55-9) for x,z in tp]+tp[::-1],28,-14,cr=40), P([(9*cos(t),-3.4+3.6*sin(t)+(1 if sin(t)>0 else 0)) for t in np.linspace(0,2*pi,26)],1.4,-15.2,'a',40)]
g = mv(syr(3.6,26,15,.5,fl=8),[('y',52)],(6,-15,-2)); b += g[0]
A['r07_juve'] = render(b, yaw=14, pitch=18, lines=g[1]+[('t',[(x,-14.05,z-2.4) for x,z in tp])]+[circ(x,-18+k*4,2.1,-14.05,'t',12) for k in range(2) for x in np.arange(-28+k*2.4,31,5.4)])
# 벤클렉스타: 다섯 주에 걸쳐 알약을 조금씩 키워요
b, ls = [], []
for i, r in enumerate((2.4,3.4,4.6,6,7.6)): b += [box(i*18,0,0,18,20,5+i*6), tab(r,r*.55,'a' if i==4 else '').sc(1.15,.8,1).at(i*18+9,10,5+i*6)]
A['r07_venc'] = render(b, yaw=-28, pitch=28, lines=[L('t',(i*18+3+k*2.6,-.05,2),(i*18+3+k*2.6,-.05,4)) for i in range(5) for k in range(i+1)])
# 바이알레브: 허리에 찬 펌프에서 배로 하루 종일
b = [ellz([(-16,25,15,0),(-8,25.4,15.4,0),(0,23,14,0),(12,20.6,12.6,0),(24,22,13.4,0),(34,24,14,0)]), ellz([(-7,26,16,0),(-2,24.8,15,0)],cr=50)]
b += [rbox(17,8,30,2.4).at(15,-19,-17), rbox(7,5,7,2).at(15,-19,13), cyl(4.4,1.4,'a').rot('x',90).at(-6,-12.6,10), cyl(2,1.4,'a').rot('x',90).at(-6,-14,10)]
b += [sweep(curve([(15,-19,20),(15,-19,25),(8,-18,27),(0,-17,20),(-1,-16.6,12),(-4,-15.4,10)],50),.7,'a',12)]
A['r07_vya'] = render(b, yaw=16, pitch=12, lines=[fr(9,-1,12,9,-23.05), circ(12,-7,1.7,-23.05), circ(18,-7,1.7,-23.05), circ(15,-12,1.7,-23.05), ('t',[(10.6,-23.06,2),(13,-23.06,5),(15,-23.06,3),(19,-23.06,5.6)]), circ(0,2,.9,-14.6,'t')])
# 엘라히어: 항암제를 매단 항체가 암세포의 손잡이에 앉아요
dome = lathe([(44,-8),(41,-2),(35,3),(26,7),(15,9.6),(0,10.6)],56,crease=40)
rec = lambda x, y, z: [cyl(1.1,4.6,n=14).at(x,y,z), ball(2.3,x,y,z+5.6,n=16)]
b = [dome]; 
for x, y, z in ((-23,-10,6),(-6,-12,8),(12,-14,7),(30,-8,4),(-30,6,3.4),(24,8,6)): b += rec(x,y,z)
def adc(s): return anti(s)+[m for k in (-1,1) for z in (-6,-12) for m in (limb((k*2.4*s,0,z*s),(k*6*s,0,(z-1)*s),.4*s,.4*s,'a'), ball(2*s,k*7*s,0,(z-1.2)*s,'a',n=16))]
b += mv((adc(1),[]),[('x',180)],(-14.4,-11,28))[0]+mv((adc(.9),[]),[('x',180),('y',-32)],(22,-10,33))[0]
A['r07_elah'] = render(b, yaw=6, pitch=14)
# 엡킨리: 한쪽 팔은 면역 세포, 다른 팔은 림프종 세포를 잡아 붙여요
def cell(x, r, k, cls=''):
    o = [ball(r,x,0,0,cls)]
    for a in range(0,360,45):
        c, q = cos(radians(a+10)), sin(radians(a+10)); o += [limb((x+c*r*.96,-2,q*r*.96),(x+c*(r+3.4),-2,q*(r+3.4)),.8,.8), ball(1.7,x+c*(r+4),-2,q*(r+4),n=14)] if k else [limb((x+c*r*.96,-2,q*r*.96),(x+c*(r+4),-2,q*(r+4)),1.5,.8)]
    return o
b = cell(-37,16,1)+cell(36,18,0)
b += [limb((-1.6,0,-3),(-1.6,0,-22),1.8,1.8), limb((1.6,0,-3),(1.6,0,-22),1.8,1.8), limb((-1.6,0,0),(-14,-2,11),1.9,1.9), limb((-6,0,-1),(-17,-2,8),1.8,1.8), limb((1.6,0,0),(14,-2,11),1.9,1.9,'a'), limb((6,0,-1),(17,-2,8),1.8,1.8,'a')]
A['r07_epk'] = render(b, yaw=10, pitch=14, lines=[('t',[(-37+8*cos(t),-14.6,8*sin(t)) for t in np.linspace(0,2*pi,30)]), ('t',[(37+(9+1.4*sin(3*t))*cos(t),-15.8,(9+1.4*sin(3*t))*sin(t)) for t in np.linspace(0,2*pi,40)])])
# 개발 중인 약: 시험관 줄에 여러 갈래 피펫으로 후보를 나눠 담아요
b = [box(-4,-7,0,76,14,3), box(-4,-7,14,76,14,2), box(-4,-7,3,2,14,11), box(70,-7,3,2,14,11)]
for i in range(6): b += [lathe([(0,3),(3,4.6),(4,7),(4,24)],24,'a' if i==3 else '').at(4+i*12,0,0), lathe([(.5,0),(1.6,9),(2,10),(2,13)],18).at(4+i*12,0,24.6+2)]
b += [rbox(72,9,9,2).at(34,0,38), rbox(12,9,26,3).at(34,0,47), box(26,-3,68,16,6,3), cyl(3,6).at(34,0,73)]
A['r07_pipe'] = render(b, yaw=-26, pitch=16, lines=[fr(30,55,8,6,-4.55), fr(2,41,64,3,-4.55)])
# ===== 머크
# 키트루다: 면역 세포가 암 덩어리에 달라붙어요
b = [ball(r,x,y,z,n=22) for r,x,y,z in ((12,-2,0,1),(8,12,2,9),(10,-12,3,10),(7,1,2,17),(7,-16,0,-6),(11,10,2,-8),(8,-5,-4,-13),(6,5,-11,3))]
def tc(x, z, a, cls='a'):
    c, q = cos(radians(a)), sin(radians(a)); o = [ball(6.4,x,-6,z,cls,n=22)]
    for d in (-38,0,38): o += [limb((x+6*cos(radians(a+d)),-6,z+6*sin(radians(a+d))),(x+6*c+4.6*cos(radians(a+d*.6)),-6,z+6*q+4.6*sin(radians(a+d*.6))),1.2,.8,cls)]
    return o
b += tc(-37,2,0)+tc(31,14,205)+tc(28,-19,150)
A['r07_key'] = render(b, yaw=0, pitch=8, lines=[circ(x,z,r,y,'t',18) for x,z,r,y in ((5.4,4.4,2.2,-17.2),(13.6,11,2.8,-6.6),(-14,12.6,3.4,-7.8),(1,19.6,2.4,-6),(-17.4,-6,2.4,-7.6),(12,-11,3.8,-9.6),(-6,-13.6,2.8,-12.4),(-5,1.6,3.6,-12.6))])
# 가다실: 속이 빈 바이러스 껍질 흉내와 미리 채운 주사기
def ico(r, s=5.2, h=2.2):
    g = (1+5**.5)/2; V = np.array([(a,b*g,0) for a in (-1,1) for b in (-1,1)]+[(0,a,b*g) for a in (-1,1) for b in (-1,1)]+[(b*g,0,a) for a in (-1,1) for b in (-1,1)], float)
    pts = [v for v in V]+[(V[i]+V[j]) for i in range(12) for j in range(i) if abs(np.linalg.norm(V[i]-V[j])-2) < .01]; o = []
    for p in pts:
        u = p/np.linalg.norm(p); a, e = np.degrees(np.arctan2(u[1],u[0])), np.degrees(np.arccos(u[2]))
        o += [lathe([(s,0),(s*.62,h)],5).at(0,0,r).rot('y',e).rot('z',a)]
    return o+[ball(r*.99)]
b = [m.rot('x',17).rot('z',20) for m in ico(17)]
g = mv(syr(4,30,12,.42,nc='a',fl=9),[('y',26)],(26,-4,-24)); b += g[0]
A['r07_gard'] = render(b, yaw=6, pitch=12, lines=g[1])
# 윈레보어: 심장에서 허파로 가는 핏줄
lu = curve([(6,24),(12,27),(18,20),(23,6),(25,-12),(21,-17),(13,-13),(8,-8),(7,2),(5,12),(6,24)],60)[:-1]
b = [P([(k*(x+2),z) for x,z in lu],10,-2,cr=40) for k in (1,-1)]
b += [sweep([(0,2,36),(0,2,27),(0,2,20)],2.6), sweep(curve([(0,2,22),(4,2,18),(9,2,15)]),1.9), sweep(curve([(0,2,22),(-4,2,18),(-9,2,15)]),1.9)]
b += [ellz([(-19,1,1,5.6),(-17.6,4,4,5),(-13,7,6.4,3.4),(-7,8.6,7.4,1.4),(-1,8,7,-.4),(3,5.4,5,-.6),(4.4,2,2,-.6)],cr=60).at(0,-7,0), ball(4,-7.4,-8,0,kz=1.2)]
b += [sweep(curve([(0,-9,-1),(-1,-10,6),(0,-9,10)]),2.4,'a')]
for k in (1,-1):
    for p, r0, r1 in (([(0,-9,9),(8,-8,12),(14,-6,9),(17,-5,0),(19.6,-5,-10)],2.2,.7), ([(13,-6,9.6),(15.6,-5,14),(16.4,-5,19)],1.3,.6)): q = curve([(k*x,y,z) for x,y,z in p],30); b += [sweep(q,np.linspace(r0,r1,len(q)),'a')]
A['r07_winr'] = render(b, yaw=12, pitch=8, lines=[('t',[(0,2-2.7*1,z)]*1+[(2.7*sin(t),2-2.7*cos(t),z) for t in np.linspace(-1.4,1.4,12)]) for z in (25,28,31,34)])
# ===== 화이자
# 엘리퀴스: 갈라 본 핏줄 속, 피떡이 길을 막기 전
def pipe(ro, ri, l, n=22): return M([(x,r*cos(pi*j/n-pi*.0),r*sin(pi*j/n)) for x in (0,l) for r in (ro,ri) for j in range(n+1)], [[i for i in q] for j in range(n) for q in ([j,j+1,n+1+j+1,n+1+j],)]+[[2*(n+1)+j,3*(n+1)+j,3*(n+1)+j+1,2*(n+1)+j+1] for j in range(n)]+[[j,2*(n+1)+j,2*(n+1)+j+1,j+1] for j in range(n)]+[[n+1+j,n+2+j,3*(n+1)+j+1,3*(n+1)+j] for j in range(n)]+[[0,n+1,3*(n+1),2*(n+1)],[n,2*(n+1)+n,3*(n+1)+n,n+1+n]],'',40)
b = [pipe(17,14,92).rot('x',-112).at(-46,0,0)]
rbc = lambda x, y, z, a, e: lathe([(0,.9),(2.2,1),(3.8,1.6),(5,.6),(5,-.6),(3.8,-1.6),(2.2,-1),(0,-.9)],26,'',50).rot('y',a).rot('x',e).at(x,y,z)
b += [rbc(-37,2,3,20,40),rbc(-27,4,-6,60,20),rbc(-24,1,7,-30,60),rbc(-12,3,-1,40,50),rbc(38,3,-3,-50,30),rbc(9,-3,7,80,20),rbc(17,-4,-2,20,70)]
rs = np.random.RandomState(5); th = [sweep(curve([(x+rs.randn()*1.5,-3+rs.randn(),-9),(x+7*rs.randn(),-7+rs.randn()*2,0),(x+rs.randn()*4,-2,10)],16),.6,'a',12) for x in (4,9,14,19,24)]+[sweep(curve([(-1,-3,z),(12,-8,z+rs.randn()*4),(27,-3,z+rs.randn()*3)],16),.6,'a',12) for z in (-6,0,6)]
A['r07_eliq'] = render(b+th, yaw=-20, pitch=16)
# 프리베나: 짧은 소매 아래 위팔에 맞는 백신
b = [ellz([(-30,15,9,0),(-14,16,9.6,0),(0,18,9.8,0),(9,17.6,8.8,0),(14,12,7,0),(17,6,5.4,0)])]+[m.sc(.86,.86,.86).at(0,-1,38) for m in head()]
q = curve([(15,0,8),(22,-1,3),(25,-1,-8),(26,-1,-19),(24,-4,-27)],40); b += [sweep(q,np.interp(np.linspace(0,1,len(q)),[0,.25,.6,1],[6,6.6,5.4,4.4]),n=20), tube(7.4,5.8,3.4).rot('y',-10).at(24,-1,-6.4)]
q = curve([(24,-4,-26),(16,-14,-28),(4,-17,-26)],24); b += [sweep(q,np.linspace(4.4,2.8,len(q)),n=20), ball(3.4,1,-17,-25.4,kx=1.4,kz=.8)]
g = mv(syr(3.4,20,8,.5,nc='a',fl=6.4),[('y',72)],(30.4,-3,-13)); b += g[0]
A['r07_prev'] = render(b, yaw=14, pitch=8, lines=g[1])
# 빈다켈: 갈라 본 심장 벽에 단백질이 쌓여 두꺼워져요
ho = curve([(0,20),(9,23),(20,18),(24,6),(19,-10),(8,-24),(1,-30),(-8,-22),(-19,-8),(-23,6),(-18,18),(-9,22),(0,20)],72)[:-1]
b = [P([tuple(q) for q in ho],16,-8,cr=40), sweep(curve([(-5,0,18),(-5,0,31),(2,0,38),(11,0,35),(12,0,27)],40),4), sweep([(-14,2,18),(-14,2,27),(-14,2,34)],3.2), sweep(curve([(5,-3,19),(3,-4,27),(-4,-6,30)]),3.4)]
lv = curve([(4,9),(11,10),(14,4),(10,-8),(4,-18),(2,-10),(2,2),(4,9)],50); rv = curve([(-6,10),(-14,10),(-16,3),(-11,-8),(-5,-14),(-5,-4),(-6,10)],44)
sp = [(19,8),(19.6,1),(17.4,-6),(13.6,-13),(8.6,-19.6),(-1.6,4),(-1.6,-4),(-1,-12),(0,-20),(-19.4,4),(-16.4,-6),(-11.4,-13.6),(6,14.6),(14,15),(-10,15.6)]
A['r07_vynd'] = render(b, yaw=-20, pitch=12, lines=[('',[(x,-8.05,z) for x,z in q]) for q in (lv,rv)]+[(c,[(x+r*cos(t)*(1+.25*sin(2*t+x)),-8.06,z+r*sin(t)) for t in np.linspace(0,2*pi,9)]) for x,z in sp for c,r in (('a',1.35),)]+[('t',[(2.6,-8.06,1),(7,-8.06,-1),(12.6,-8.06,1)]), ('t',[(-6,-8.06,1),(-10,-8.06,-1),(-15,-8.06,1)])])
# 입랜스: 스물하루 먹고 이레 쉬는 네 주짜리 판
b, ls = [ext(rrect(92,56,4),1.6).at(46,28,0)], []
for j in range(4):
    for i in range(7):
        x, y = 4.4+i*12.2, 46-j*12.6
        if j < 3: b += [m.at(x+2.2,y,3.2) for m in cap(2.3,5.6)]
        else: ls += [pil(10.4,6.4,3.1,0,1.65,'a')]; c, p = ls.pop(); ls += [(c,[(px+x+5,py+y,pz) for px,py,pz in p])]
A['r07_ibr'] = render(b, yaw=-24, pitch=46, lines=ls+[L('t',(3,y,1.65),(89,y,1.65)) for y in (39.7,27.1,14.5)])
# 엑스탄디: 넘어진 약병에서 길쭉한 물렁 캡슐이 굴러 나와요
b = [lathe([(12,0),(13,1),(13,30),(9.6,34),(9.6,40),(8,40),(8,34)],44,ax='x').rot('z',180).at(0,0,13), lathe([(11,0),(11,8),(10,9)],36).at(-4,-30,0)]
soft = lambda x, y, z, a, c='': lathe([(3.5*sin(t)**.8,-9.6*cos(t)) for t in np.linspace(0,pi,17)],24,c,50,'x').rot('z',a).at(x,y,z)
b += [soft(-46,-2,3.5,20),soft(-52,-16,3.5,-35),soft(-34,-14,3.5,75,'a'),soft(-62,-3,3.5,-70),soft(-44,-28,3.5,8)]
A['r07_xtan'] = render(b, yaw=-34, pitch=30, lines=[('t',[(-11.4-k*0,13.05*cos(t)*1,13+13.05*sin(t)) for t in np.linspace(0,2*pi,40)]) for k in (0,)]+[('t',[(-26,13.05*cos(t),13+13.05*sin(t)) for t in np.linspace(0,2*pi,40)])]+[('t',[(-4+11.05*cos(2*pi*k/24),-30+11.05*sin(2*pi*k/24),z) for z in (1,7.4)]) for k in range(24)])
# 파드셉: 갈라 본 방광 안벽의 암
t = np.linspace(.03,pi-.22,20); ou = [(19*sin(u)*(1+.05*cos(u)),19*cos(u)*-1*-1) for u in t]; inn = [(15*sin(u),15*cos(u)) for u in t]
b = [shell(ou+[(3.6,-25)],inn+[(1.6,-25)])]+[sweep(curve([(k*13,8,11),(k*21,8,16),(k*22,8,22),(k*20,8,29)],30),1.7) for k in (-1,1)]
b += [ball(r,x,y,z,'a',n=18) for r,x,y,z in ((5,7,9,-2),(3.8,11,5,-6.6),(3.4,3,11,-7),(3.2,12.4,4,1.4),(3,4,12,4))]
b += [sweep([(0,1,-25),(0,1,-30),(0,1,-35)],2.4)]
A['r07_padc'] = render(b, yaw=-16, pitch=16)
# 너텍: 뜯어 여는 포장에서 꺼낸 한 알, 손끝에 얹혀요
b, ls = [ext(rrect(70,38,3),1.2).at(35,19,0)], []
for i in range(4):
    for j in range(2):
        x, y = 9.4+i*17, 10+j*18
        if (i,j) == (3,0): b += [tube(6.4,5.6,.8).at(x,y,1.2)]
        else: b += [lathe([(6.4,0),(6,1.6),(0,1.8)],30).at(x,y,1.2)]
ls += [L('t',(x,1,1.25),(x,37,1.25)) for x in (18,35,52)]+[L('t',(1,19,1.25),(69,19,1.25))]
fl = [(17*0+1.5+15*u, 0, 9*(1-cos(u*pi*.9))/2*1.6) for u in np.linspace(0,1,12)]
b += [P([(x+52,z+1.4) for x,_,z in fl]+[(x+52.5,z+.9) for x,_,z in fl[::-1]],16,1.6,cr=40)]
def fing(p, r): q = curve(p,30); k = np.linspace(0,1,len(q)); return sweep(q,[r*(.35 if u<.02 else .75 if u<.07 else .94 if u<.14 else 1+.12*u) for u in k],n=20)
b += [tab(6.4,3,'a').rot('x',78).at(68,-16,5), fing([(71.6,-19,11.4),(79,-20,17.6),(91,-22,17.6),(103,-24,9)],4.6), fing([(71.6,-19,-2.4),(79,-21,-7),(91,-23,-10),(103,-25,-13)],5.2)]
A['r07_nurt'] = render(b, yaw=-22, pitch=36, lines=ls)
# 아브리스보: 가루가 든 병, 물이 든 주사기, 둘을 잇는 꼭지
b = [box(0,0,0,74,44,1.4), box(0,0,1.4,74,1.4,7), box(0,42.6,1.4,74,1.4,7), box(0,1.4,1.4,1.4,41.2,7), box(72.6,1.4,1.4,1.4,41.2,7), box(1.4,22,1.4,71.2,1.4,5)]
g = mv(syr(3.8,34,0,.36,fl=8),[('y',90)],(8,11,5.6)); b += g[0]
b += vial(7,14,.62,'',16,33,1.4)+[lathe([(7,0),(7,6),(3,8),(3,12),(2.2,12)],32,'a').at(40,33,1.4), cyl(5.6,8).at(60,33,1.4)]
A['r07_abry'] = render(b, yaw=-24, pitch=36, lines=g[1]+[('t',ringz(7,7.04,16,33)), ('t',ringz(12,7.04,16,33))])
# 코미나티: 기름 방울 껍질 속에 감긴 mRNA 가닥
t = np.linspace(.02,pi-.02,22); b = [shell([(20*sin(u),20*cos(u)) for u in t],[(16.6*sin(u),16.6*cos(u)) for u in t],30)]
for i in range(26):
    a = 2*pi*i/26; b += [ball(1.7,18.3*cos(a),-.6,18.3*sin(a),n=12)]
b += [sweep(curve([(-9,4,12),(-2,2,11),(6,3,8),(3,3,3),(-7,3,3),(-11,3,-2),(-4,2,-4),(5,3,-2),(11,3,1),(10,3,-6),(2,2,-9),(-6,3,-9),(-2,3,-13),(5,3,-12)],120),1,'a',8)]
b += [sweep(curve([(18.8*cos(a),4,18.8*sin(a)),(24*cos(a+.05),3,24*sin(a+.05)),(27.4*cos(a-.05),2,27.4*sin(a-.05))]),.5,'',12) for a in np.arange(.2,2*pi,.52)]
A['r07_comi'] = render(b, yaw=-14, pitch=12)
# 팍스로비드: 아침과 저녁, 세 알씩 묶인 하루치
b, ls = [ext(rrect(88,40,3),1.2).at(44,20,0)], []
for s0 in (0,44):
    for k in range(3):
        x = s0+12+k*11.4; w = (9,22) if k < 2 else (8.4,17); c = 'a' if k == 2 and s0 == 0 else ''
        b += [ext(rrect(w[0],w[1],w[0]/2-.1),3.4,c,top=rrect(w[0]-2.4,w[1]-3,w[0]/2-1.3)).at(x,15,1.2)]
ls += [('t',[(44,1+i*3,1.25),(44,2.6+i*3,1.25)]) for i in range(13)]
ls += [('',ringz(1.25,2.4,22,33.6))]+[('t',[(22+3.4*cos(a),33.6+3.4*sin(a),1.25),(22+4.8*cos(a),33.6+4.8*sin(a),1.25)]) for a in np.arange(0,2*pi,pi/4)]
ls += [('',[(66+3.4*cos(a),33.6+3.4*sin(a),1.25) for a in np.linspace(.9,5.4,18)]+[(67.6+2.6*cos(a),33.8+2.9*sin(a),1.25) for a in np.linspace(5,1.2,14)])]
A['r07_paxl'] = render(b, yaw=-20, pitch=44, lines=ls)
# 베로베나타이드: 달력에 한 칸, 한 달에 한 번만
def cal(p): q = np.array(p, float) @ R('x',-14).T; return tuple(q+np.array([0,0,0]))
b = [box(0,0,0,60,1.6,46).rot('x',-14), box(0,0,0,60,1.6,46).rot('x',14).at(0,21,0)]+[tube(2.2,1.6,1.2,ax='x').at(6+i*9.4,10.6,45.4) for i in range(6)]
ls = [('t',[cal((x,-.05,z)) for x,z in ((3,4),(57,4),(57,36),(3,36),(3,4))])]+[('t',[cal((3+i*7.71,-.05,4)),cal((3+i*7.71,-.05,36))]) for i in range(1,7)]+[('t',[cal((3,-.05,4+i*8)),cal((57,-.05,4+i*8))]) for i in range(1,4)]
b += [box(3+7.71*2+.8,-1,20.8,6.1,1,6.4,'a').rot('x',-14)]
pn = [lathe([(2,0),(3,2),(3,17),(3.6,17.6),(3.6,44),(3,45)],30), cyl(2.6,6,'a').at(0,0,45), cyl(.4,6,n=8).at(0,0,-6)]
b += mv((pn,[]),[('y',90)],(12,-17,3.6))[0]
A['r07_bero'] = render(b, yaw=-24, pitch=22, lines=ls+[('t',ringx(36,3.65,-17,3.6)), ('t',ringx(50,3.65,-17,3.6))])
# 항암제 후보: 현미경으로 세포를 보며 골라요
b = [ext([(-14,-12),(14,-12),(14,22),(-14,22)],5), box(-6,12,5,12,9,30), box(-6,-6,35,12,27,9)]
b += [box(-13,-13,17,26,25,2.4), box(-6,10,14,12,3,6), cyl(5,4).at(0,-2,5), cyl(6.4,4).at(0,-2,31), limb((0,-3,32),(0,-3.6,22),2.6,2), limb((3,0,32),(8,3,24),2.4,1.8), limb((-3,0,32),(-8,3,24),2.4,1.8)]
b += [limb((-3.6,-2,43),(-3.6,-14,55),2.6,2.6), limb((3.6,-2,43),(3.6,-14,55),2.6,2.6), box(-9,-7,19.4,18,8,.8,'a'), cyl(4,3).rot('y',90).at(6,17,12), cyl(2.6,3).rot('y',90).at(9,17,12)]
A['r07_onc'] = render(b, yaw=42, pitch=20)
# 백신 후보: 라임병을 옮기는 진드기가 풀잎 끝에 매달려 있어요
lf = curve([(-44,0),(-20,-15),(16,-17),(52,0)],30); b = [ext([tuple(p) for p in lf]+[(x,-y) for x,y in lf[::-1][1:-1]],1.4,'',50).at(0,0,-1.4)]
b += [ellz([(1.6,12,9.4,7),(3.6,15,11.6,8),(6,14.4,11,8),(8.4,9.6,7,8),(9.6,3,2,8)],cr=60), ellz([(5,9,8.6,-.6),(10,7.6,7.2,-.2),(11.4,4,4,0),(11.6,.4,.4,0)],cls='a',cr=60)]
b += [ball(3,-9.4,0,4.6,kx=1.1,kz=.7), limb((-11.6,-1.4,4.4),(-17,-1.8,2.6),.9,.8), limb((-11.6,1.4,4.4),(-17,1.8,2.6),.9,.8)]
for k in (-1,1):
    for x0, x1, y1 in ((-6,-15,13),(-3,-6,18),(1,6,20),(5,17,19)): q = curve([(x0,k*6,4),((x0*.5+x1*.5),k*(y1*.72),8.4),(x1,k*y1*.95,3.4),(x1*1.1,k*(y1+2),.4)],24); b += [sweep(q,np.linspace(1.3,.6,len(q)),n=12)]
A['r07_tick'] = render(b, yaw=-32, pitch=42, lines=[L('t',(-42,0,.05),(50,0,.05))]+[('t',[(x,0,.05),(x+6,k*(6.4 if x<30 else 4.6),.05)]) for x in (-28,-16,22,32) for k in (-1,1)])
MAP = {
 'LLY': {'마운자로 · 젭바운드':'r07_mounj','파운데이요':'r07_found','레타트루타이드':'r07_reta','키순라':'r07_kis','버제니오':'r07_verz'},
 'ABBV': {'스카이리치':'r07_sky','린버크':'r07_rinv','휴미라':'r07_humi','브레일라':'r07_vray','보톡스 (치료용)':'r07_btx','보톡스 코스메틱':'r07_btxc','쥬비덤':'r07_juve','바이알레브 · 주브모':'r07_vya','벤클렉스타':'r07_venc','엘라히어':'r07_elah','엡킨리':'r07_epk','개발 중인 약':'r07_pipe'},
 'MRK': {'키트루다':'r07_key','가다실':'r07_gard','윈레보어':'r07_winr'},
 'PFE': {'엘리퀴스':'r07_eliq','프리베나':'r07_prev','빈다켈':'r07_vynd','입랜스':'r07_ibr','엑스탄디':'r07_xtan','파드셉':'r07_padc','너텍':'r07_nurt','아브리스보':'r07_abry','코미나티':'r07_comi','팍스로비드':'r07_paxl','비만약 — 베로베나타이드':'r07_bero','항암제 후보':'r07_onc','백신 · 면역 후보':'r07_tick'}}
