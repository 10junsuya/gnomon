"""바이오젠 · 모더나 · 일루미나 · 인사이트: 약은 쓰는 자리, 만드는 방법, 분자 모양으로 서로 다르게"""
from hlr import *
import os
A = {}; MAP = {}
ONLY = os.environ.get('R40', '').split(',') if os.environ.get('R40') else None   # 고칠 때 몇 개만 뽑기
def art(k):
    def d(f):
        if ONLY and k not in ONLY: return f
        p, l, kw = f(); A['r40_'+k] = render(p, lines=l, **kw); return f
    return d
arr = lambda *p: np.array(p, float)
L = lambda c, *p: (c, list(p))
rect = lambda x, y, w, d, z, c='t': (c, [(x, y, z), (x+w, y, z), (x+w, y+d, z), (x, y+d, z), (x, y, z)])
fr = lambda x, z, w, h, y, c='t': (c, [(x, y, z), (x+w, y, z), (x+w, y, z+h), (x, y, z+h), (x, y, z)])
cz = lambda x, y, z, r, c='t', a=0, b=2*pi, n=33: (c, [(x+r*cos(t), y+r*sin(t), z) for t in np.linspace(a, b, n)])
cf = lambda x, y, z, r, c='t', a=0, b=2*pi, n=33: (c, [(x+r*cos(t), y, z+r*sin(t)) for t in np.linspace(a, b, n)])
P = lambda pts, w, y=0, cls='', cr=28: ext(pts, w, cls, cr).rot('x', 90).at(0, y+w)   # xz 모양을 y 로 두껍게
sph = lambda r, cls='', n=22, m=11: lathe([(r*sin(a), -r*cos(a)) for a in np.linspace(0, pi, m)], n, cls, 40)
ell = lambda a, b, c, cls='', n=22: sph(1, cls, n).sc(a, b, c)
wave = lambda x0, x1, y, z, a=.8, k=.35, n=60, c='t': (c, [(x, y, z+a*sin(x*k)) for x in np.linspace(x0, x1, n)])
def sm(p, n=60):   # 점을 지나는 부드러운 길
    p = np.array(p, float); q = np.vstack([2*p[0]-p[1], p, 2*p[-1]-p[-2]]); o = []
    for i in range(1, len(q)-2):
        for t in np.linspace(0, 1, max(3, n//(len(p)-1)), endpoint=i == len(q)-3): a, b, c, d = q[i-1:i+3]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o)
def sw(pts, r=1, cls='', n=12, cr=50):   # 길을 따라가는 관. r 은 숫자나 점마다의 반지름
    p = np.array(pts, float); m = len(p); r = np.full(m, r, float) if np.isscalar(r) else np.array(r, float); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]+1e-9
    u = np.cross(t[0], [0, 0, 1.]); u = u if np.linalg.norm(u) > .1 else np.cross(t[0], [0, 1., 0]); v = []
    for i in range(m):
        u = u-t[i]*(u@t[i]); u /= np.linalg.norm(u); w = np.cross(t[i], u); v += [p[i]+r[i]*(cos(2*pi*k/n)*u+sin(2*pi*k/n)*w) for k in range(n)]
    return M(v, [[i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k] for i in range(m-1) for k in range(n)]+[list(range(n))[::-1], [(m-1)*n+k for k in range(n)]], cls, cr)
def pipe(pts, r=1, cls='', q=3):   # 모서리를 둥글린 관
    p = [np.array(a, float) for a in pts]; o = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]):
        u = (a-b)/np.linalg.norm(a-b); w = (c-b)/np.linalg.norm(c-b); g = min(q, .45*np.linalg.norm(a-b), .45*np.linalg.norm(c-b)); o += [b+u*g*(1-t)**2+w*g*t*t for t in np.linspace(0, 1, 5)]
    return sw(o+[p[-1]], r, cls)
def rod(a, b, r1, r2=None, cls='', n=14):
    r2 = r1 if r2 is None else r2; a, b = arr(*a), arr(*b); d = b-a; l = np.linalg.norm(d); u = d/l
    return lathe([(r1, 0), (r2, l)], n, cls).rot('y', np.degrees(np.arccos(np.clip(u[2], -1, 1)))).rot('z', np.degrees(np.arctan2(d[1], d[0]))).at(*a)
def cut(prof, a0, a1, n=30, cls=''):   # 일부만 돌린 몸통 (잘라 속 보기). prof 는 닫힌 (r, z)
    m = len(prof); v = [(r*cos(t), r*sin(t), z) for t in np.linspace(radians(a0), radians(a1), n) for r, z in prof]
    return M(v, [[k*m+i, (k+1)*m+i, (k+1)*m+(i+1) % m, k*m+(i+1) % m] for k in range(n-1) for i in range(m)]+[list(range(m)), [(n-1)*m+i for i in range(m)][::-1]], cls)
def vessel(r, h, cls='', n=28): return lathe([(r*cos(t), r*.6+r*.6*sin(t)) for t in np.linspace(-pi/2, 0, 6)]+[(r*cos(t), h-r*.6+r*.6*sin(t)) for t in np.linspace(0, pi/2, 6)], n, cls, 40)
def man(x, y, z=0, h=10): return [lathe([(h*.09, 0), (h*.11, h*.45), (h*.15, h*.5), (h*.17, h*.78), (h*.06, h*.83)], 12, '', 60).at(x, y, z), sph(h*.095, n=12).at(x, y, z+h*.91)]
def tree(x, y, h=8, z=0): return [cyl(h*.07, h*.25, n=8).at(x, y, z), lathe([(h*.3, 0), (.01, h*.8)], 12).at(x, y, z+h*.22)]
def truss(x, y, z0, z1, a, b, n, c='t'):   # 네 다리 격자탑의 선
    o = []; g = lambda t: a+(b-a)*t; q = [(1, 1), (1, -1), (-1, -1), (-1, 1)]; pt = lambda k, t: (x+q[k % 4][0]*g(t), y+q[k % 4][1]*g(t), z0+(z1-z0)*t)
    for k in range(4):
        o.append(L('', pt(k, 0), pt(k, 1)))
        for i in range(n): o += [L(c, pt(k, i/n), pt(k+1, (i+1)/n)), L(c, pt(k, (i+1)/n), pt(k+1, (i+1)/n))]
    return o
def surf(f, xs, ys, z0, cls='', cr=20):   # 울퉁불퉁한 윗면을 가진 덩어리
    nx, ny = len(xs), len(ys); v = [(x, y, f(x, y)) for x in xs for y in ys]+[(x, y, z0) for x in xs for y in ys]; b = nx*ny; i = lambda a, c: a*ny+c; F = []
    for a in range(nx-1):
        for c in range(ny-1): F += [[i(a, c), i(a+1, c), i(a+1, c+1), i(a, c+1)], [b+i(a, c), b+i(a, c+1), b+i(a+1, c+1), b+i(a+1, c)]]
    for a in range(nx-1): F += [[i(a, 0), b+i(a, 0), b+i(a+1, 0), i(a+1, 0)], [i(a, ny-1), i(a+1, ny-1), b+i(a+1, ny-1), b+i(a, ny-1)]]
    for c in range(ny-1): F += [[i(0, c), i(0, c+1), b+i(0, c+1), b+i(0, c)], [i(nx-1, c), b+i(nx-1, c), b+i(nx-1, c+1), i(nx-1, c+1)]]
    return M(v, F, cls, cr)
def yab(x, y, z, h=18, c=''):   # 작은 항체: 굵은 막대 셋
    k = h/18; q = lambda a, b, r, cl: rod((x+a[0]*k, y, z+a[1]*k), (x+b[0]*k, y, z+b[1]*k), r*k, None, cl, 18)
    return [q((0, 0), (0, 9), 1.9, ''), q((-.6, 9.6), (-6.2, 17), 1.7, c), q((.6, 9.6), (6.2, 17), 1.7, c)]

def tap(p, a, b, cls='', n=12): return sw(p, np.linspace(a, b, len(p)), cls, n)   # 끝으로 갈수록 가늘어지는 관

sqrt_i = lambda i: (i/16)**.5
R_ = lambda f, a, b, n=40: [f(t) for t in np.linspace(a, b, n)]
circ = lambda r, n=30, x=0, y=0: [(x+r*cos(t), y+r*sin(t)) for t in np.linspace(0, 2*pi, n+1)[:-1]]
def capsule(r=4, l=9, c1='', c2='', n=24):   # 눕힌 두 쪽 캡슐
    q = [(r*cos(t), -l-r*sin(t)) for t in np.linspace(pi/2, 0, 8)]
    return [lathe(q+[(r, 0)], n, c1, 40, 'x'), lathe([(r*1.07, -.4), (r*1.07, l)]+[(r*1.07*cos(t), l+r*sin(t)) for t in np.linspace(0, pi/2, 8)][1:], n, c2, 40, 'x')]
def blob(pts, cls='', w=4, n=60): return P([tuple(q[:2]) for q in sm([(*a, 0) for a in pts]+[(*pts[0], 0)], n)][:-1], w, 0, cls, 30)

# ===== 바이오젠 (BIIB)
@art('tys')
def _():   # 핏줄 벽을 넘으려는 면역 세포. 벽을 붙잡는 손끝마다 마개(강조)가 씌워져 뒤쪽 신경에 못 감
    s = []; ln = []
    for i in range(6): s.append(ext(rrect(17, 9, 3.6), 7).at(-46+i*18.4, 6, -14))
    for i in range(3):
        x = -36+i*34; z = 8+(i % 2)*3; s.append(sph(9.4, '', 26).at(x, 4, z)); ln.append(cf(x, -5.5, z, 4.4, 't'))
        for a in (-2.35, -1.57, -.79): s += [rod((x+9*cos(a), 4, z+9*sin(a)), (x+13*cos(a), 4, z+13*sin(a)), 1, n=8), ell(2.6, 2.6, 2.2, 'a', 14).at(x+13.6*cos(a), 4, z+13.6*sin(a))]
    for i, x in enumerate((-30, 6, 38)):   # 벽 너머 신경 (막에 싸인 줄기)
        pass
    ax = sm([(-52, 6, -30), (-20, 6, -27), (12, 6, -31), (50, 6, -28)], 60); s.append(sw(ax, 1.2, n=10))
    for k in range(5): s.append(sw(ax[3+k*11:12+k*11], 3.4, n=16))
    return s, ln, dict(yaw=-16, pitch=16)
@art('vum')
def _():   # 서로 다른 두 캡슐이 열려 같은 알갱이가 한 접시에 쏟아짐
    s = []; ln = []
    for d, r, l in ((-1, 5.4, 12), (1, 4.4, 15)):
        a = [m for m in capsule(r, l)]; s += [a[0].rot('y', 38 if d < 0 else 142).at(d*34, 0, 30), a[1].rot('y', 38 if d < 0 else 142).at(d*46, 0, 42)][::1]
    rng = np.random.RandomState(4)
    for k in range(7): t = k/6; s += [sph(1.7, 'a', 10).at(d*(24-14*t+rng.rand()*3), rng.rand()*4-2, 24-24*t**1.5) for d in (-1, 1)]
    s += [lathe([(0, -12), (17, -12), (24, -4), (25, -4), (18, -13.4), (0, -13.4)], 44)]+[sph(1.9, 'a', 10).at(12*sin(i*2.4)*sqrt_i(i), 12*cos(i*2.4)*sqrt_i(i), -10.4+(1-sqrt_i(i))*3) for i in range(16)]
    return s, ln, dict(yaw=0, pitch=24)

@art('avo')
def _():   # 인터페론 단백질(나선 기둥 다섯)에 긴 꼬리(강조)를 달아 천천히 빠져나가게 함
    s = []; ln = []
    for i, (x, y, tilt) in enumerate(((-9, 0, 6), (0, -5, -5), (9, 0, 5), (4, 8, -6), (-5, 8, 4))):
        t = np.linspace(0, 1, 90); s.append(cyl(3, 44, n=18).at(x, y, -22).rot('y', tilt, (x, y, 0))); q = np.array([(x+3.1*cos(u*34), y+3.1*sin(u*34), -21+42*u) for u in t]); q = (q-arr(x, y, 0)) @ R('y', tilt).T+arr(x, y, 0); ln.append(('t', list(map(tuple, q))))
    top = lambda a, b: sw(sm([a, ((a[0]+b[0])/2, (a[1]+b[1])/2, a[2]+(9 if a[2] > 0 else -9)), b], 20), 1, n=8)
    s += [top((-7, 0, 22), (-2, -5, 22)), top((0, -5, -22), (9, 0, -22)), top((11, 0, 22), (2, 8, 22)), top((6, 8, -22), (-6, 8, -22))]
    tail = sm([(-12, 0, -22), (-22, -2, -30), (-34, 0, -22), (-30, 0, -6), (-46, 0, 2), (-58, 0, -10), (-70, 0, -2), (-64, 0, 14), (-46, 0, 20), (-40, 0, 32), (-56, 0, 38), (-72, 0, 30)], 150); s.append(sw(tail, 1.5, 'a', 10))
    s += [sph(2.3, 'a', 12).at(*tail[i]) for i in range(6, len(tail), 11)]
    return s, ln, dict(yaw=-8, pitch=12)
@art('ocr')
def _():   # B세포 겉에 솟은 표지(짧은 말뚝)를 항체 셋이 내려와 붙잡음
    s = [ell(38, 30, 34).at(0, 0, -34)]; ln = []; f = lambda a: (38*sin(a), -4, -34+34*cos(a))
    for a in np.linspace(-1.15, 1.15, 12):
        x, y, z = f(a); s.append(rod((x, y, z), (x*1.1, y, -34+(z+34)*1.12), 1.5, n=10)); s.append(sph(2, '', 12).at(x*1.12, y, -34+(z+34)*1.14))
    for a in (-.63, 0, .63):
        q = [m for m in yab(0, 0, 0, 22, 'a')]; s += [m.rot('x', 180).rot('y', np.degrees(a)).at(60*sin(a), -4, -34+60*cos(a)) for m in q]
    s.append(ell(17, 1, 14).at(2, -27, -38)) if 0 else ln.append(('t', [(4+15*cos(t), -26-0*t, -40+11*sin(t)) for t in np.linspace(0, 2*pi, 40)]))
    return s, ln, dict(yaw=-8, pitch=10)
@art('spin')
def _():   # 등뼈 옆모습. 허리 아래 마디 사이로 바늘이 들어가 척수액 길(강조)에 닿음
    s = []; ln = []; c = lambda t: (6*sin(t*2.6-.4), 0, 40-84*t)
    for i in range(6):
        t = i/5.4; x, _, z = c(t); s += [ell(10.4, 9, 5.8).at(x-10, 0, z) if 0 else lathe([(9, -5), (8, 0), (9, 5)], 28).at(x-12, 0, z), P([(0, 2), (7, 3.4), (22, -4), (22, -7), (6, -4), (0, -3)], 3.4, -1.7).at(x+4, 0, z)]
        if i < 5: x2, _, z2 = c((i+.5)/5.4); s.append(cyl(8.6, 3.4, n=26).at(x2-12, 0, z2-1.7))
    tube_ = [arr(*c(t))+arr(.8, 0, 0) for t in np.linspace(-.04, .98, 44)]; s.append(sw(tube_, 2.3, 'a', 12))
    x, _, z = c(3.5/5.4); d = arr(1, 0, .16); d /= np.linalg.norm(d); o = arr(x+2, 0, z-2); q = lambda k: tuple(o+d*k)
    s += [rod(q(0), q(34), .55, n=8), rod(q(34), q(38), 1.6, 3), rod(q(38), q(58), 4, n=20), rod(q(58), q(59.4), 6, n=20), rod(q(59.4), q(70), 1.2), rod(q(70), q(71.4), 4, n=20)]
    return s, ln, dict(yaw=-14, pitch=10)
@art('sky')
def _():   # 세포 속 발전소를 갈라 본 모습. 안쪽 주름 막(강조)과 하루치 캡슐 셋
    n = 40; t = np.linspace(0, 2*pi, n+1)[:-1]; pr = lambda a, b: [(a*cos(u), b*sin(u)) for u in t]
    s = [M([(x, y0, z) for y0 in (0,) for x, z in pr(44, 21)]+[(x*.97, 10, z*.94) for x, z in pr(44, 21)]+[(x*.86, 17, z*.8) for x, z in pr(44, 21)]+[(x*.6, 21, z*.5) for x, z in pr(44, 21)]+[(x, 0, z) for x, z in pr(41, 18.4)]+[(x, 9, z) for x, z in pr(39, 17)], [[k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i] for k in range(3) for i in range(n)]+[[4*n+i, 4*n+(i+1) % n, (i+1) % n, i] for i in range(n)]+[[5*n+i, 5*n+(i+1) % n, 4*n+(i+1) % n, 4*n+i] for i in range(n)]+[[5*n+i for i in range(n)][::-1], [3*n+i for i in range(n)]], '', 40)]
    for i, x in enumerate(np.linspace(-30, 30, 9)):
        h = 17*(1-(x/41)**2)**.5; d = 1 if i % 2 else -1; s.append(P([(x-1.7, d*h), (x-1.7, -d*h*.35), (x, -d*h*.55), (x+1.7, -d*h*.35), (x+1.7, d*h)], 8, 1, 'a', 40))
    for i in range(3): s += [m.rot('z', -18).at(-28+i*28, -30, -26) for m in capsule(4, 7)]
    return s, [], dict(yaw=-14, pitch=26)
@art('qal')
def _():   # 설계도 가닥(위)에 짧은 조각(강조)이 붙은 자리를 가위 효소가 잘라 냄
    s = []; ln = []; f = lambda x: (x, 0, 5*sin(x*.055)); xs = np.linspace(-66, 66, 120)
    for a, b in ((0, 66), (72, 120)): s.append(sw([f(x) for x in xs[a:b]], 1.8, n=12))
    for i, x in enumerate(np.linspace(-62, 62, 22)):
        z = f(x)[2]; hit = -34 < x < 34
        if abs(x-9.4) < 3: continue
        s.append(rod((x, 0, z), (x, 0, z-(7.2 if hit else 6)), 1, n=8))
        if hit: s.append(rod((x, 0, z-7.6), (x, 0, z-13), 1, n=8, cls='a'))
    s.append(sw([(x, 0, 5*sin(x*.055)-14) for x in np.linspace(-35, 35, 40)], 1.8, 'a', 12))
    o = arr(9.5, -3, 3); 
    for d in (1, -1):
        u = arr(d*.34, 0, 1); u /= np.linalg.norm(u); v = arr(u[2], 0, -u[0])
        pt = [o-u*14+v*d*.2, o-u*4-v*2.2, o+u*10-v*1.6, o+u*22-v*1.3, o+u*22+v*1.3, o+u*10+v*1.6, o-u*4+v*2.2]; s.append(P([(q[0], q[2]) for q in pt], 1.4, -6+d*.8)); s.append(tube(7.4, 5, 1.6, n=30).rot('x', 90).sc(.8, 1, 1.15).rot('y', d*18).at(*(o+u*30+arr(d*1.5, -1.6+d*.8, 0))))
    s.append(cyl(1.5, 5, n=16).rot('x', 90).at(o[0], -4, o[2]+3))
    return s, ln, dict(yaw=-10, pitch=12)
@art('leq')
def _():   # 뇌 옆모습. 겉주름과 소뇌, 뇌 속에 쌓인 아밀로이드 덩이(강조)
    b = [(-46, -4), (-43, 12), (-32, 25), (-14, 33), (8, 34), (28, 27), (42, 14), (46, -2), (40, -14), (24, -17), (10, -16), (-4, -22), (-20, -25), (-30, -18), (-40, -15)]
    s = [blob(b, '', 16, 110).at(0, -8, 0), sw(sm([(8, 0, -14), (12, 0, -28), (10, 0, -46)], 24), [8]*4+list(np.linspace(8, 5, 20)), n=20), ell(17, 9, 10).at(30, 0, -24)]
    ln = [('t', [(x, -9.4 if 0 else 9*0-9.1, z) for x, z in zip(np.linspace(18, 43, 20), [zz+1.4*sin(k) for k in range(20)])]) for zz in ()]
    c = [[(-40, 4), (-30, 8), (-26, 16), (-16, 14), (-10, 22), (-12, 30)], [(-34, -10), (-22, -6), (-10, -10), (2, -4), (16, -6), (30, 2)], [(-4, 6), (4, 12), (2, 20), (10, 24), (12, 31)], [(20, 24), (18, 14), (26, 10), (30, 18)], [(38, 14), (32, 6), (40, 0)], [(-24, -20), (-14, -16), (-6, -20)], [(-30, 22), (-24, 24), (-20, 29)]]
    ln += [('', [(x, -8.05, z) for x, _, z in sm([(a, 0, d) for a, d in q], 30)]) for q in c]
    ln += [('t', [(30+16*cos(t)*.96, -9.2+abs(k)*.35, -24+k*2.6+1.2*cos(t)) for t in np.linspace(-pi*.98, -.02, 18)]) for k in ()]
    ln += [('t', [(30+r*cos(t), -8.6, -24+r*.6*sin(t)) for t in np.linspace(pi*.1, pi*1.0, 20)]) for r in (5, 9.4, 13.4)]
    rng = np.random.RandomState(2)
    for x, z, r in ((-12, 4, 4.6), (22, -10+6, 0), (-30, -2, 3), (12, 2, 3.6), (28, 22-22, 0)):
        if r: s += [ell(r*.55, 1.2, r*.55, 'a', 10).at(x+r*.8*cos(k*1.26), -8.4, z+r*.8*sin(k*1.26)) for k in range(5)]+[ell(r*.6, 1.6, r*.6, 'a', 12).at(x, -8.6, z)]
    return s, ln, dict(yaw=-12, pitch=8)
@art('zur')
def _():   # 아기 침대와 두 주치 캡슐. 하루 한 알씩, 먹은 날은 비고 남은 날(강조)이 있음
    s = [box(-40, 0, 6, 52, 26, 2.4)]; ln = []
    for x, y in ((-40, 0), (10, 0), (-40, 24), (10, 24)): s.append(box(x, y, -10, 2.4, 2.4, 46))
    for y in (0, 24): s += [box(-40, y, 28, 52, 2.4, 2.4)]+[box(-34+i*6.4, y+.6, 8.4, 1.1, 1.1, 20) for i in range(7)]
    for x in (-40, 10): s += [box(x, 2, 34, 2.4, 22, 2.4)]
    s += [ell(12, 6.4, 5).at(-16, 13, 13), sph(4.6, '', 16).at(-31, 13, 12.6), sw(sm([(11, 25, 36), (12, 25, 56), (0, 20, 62), (-14, 14, 58)], 30), .8, n=8)]+[rod((x, 14, 58), (x, 14, 50), .25, n=6) for x in (-20, -14, -8)]+[rod((-20, 14, 58), (-8, 14, 58), .6, n=6)]+[sph(2.4, '', 12).at(x, 14, 48) for x in (-20, -14, -8)]
    s += [ext(rrect(70, 26, 3), 1.6).at(44, -30, -10)]
    for i in range(14):
        x, y = 15+(i % 7)*9.6, -24-(i//7)*11.6; s += [m.rot('z', 90).at(x, y, -7) for m in capsule(2.7, 2, 'a', 'a', 14)] if i >= 5 else []
        if i < 5: ln.append(('t', [(x+2.2*cos(t), y+3.6*sin(t), -8.35) for t in np.linspace(0, 2*pi, 20)]))
    return s, ln, dict(yaw=-24, pitch=28)
@art('syf')
def _():   # 의사가 들여다본 망막. 시신경에서 뻗은 핏줄과 가운데에 지도처럼 말라 간 자리(강조)
    s = [cyl(36, 3, n=70).rot('x', 90)]; ln = [cf(0, -3.05, 0, 33.6), cf(19, -3.1, 1, 5.4, ''), cf(19, -3.1, 1, 2.6)]
    y = -3.1; f = lambda p, c='': (c, [(a, y, b) for a, _, b in sm([(q[0], 0, q[1]) for q in p], 40)])
    for d in (1, -1):
        ln += [f([(19, 1+d*2), (16, d*12), (4, d*19), (-12, d*18), (-22, d*9)]), f([(16, d*12), (10, d*22), (0, d*29)], 't'), f([(4, d*19), (-6, d*26), (-16, d*27)], 't'), f([(20, d*4), (26, d*12), (24, d*22)], ''), f([(-12, d*18), (-22, d*21)], 't'), f([(26, d*12), (31, d*13)], 't')]
    g = [(-15, 3), (-13, 8), (-7, 7), (-3, 10), (2, 6), (0, 1), (4, -4), (-2, -9), (-7, -7), (-12, -10), (-16, -5), (-13, -1)]; s.append(blob(g, 'a', 1, 60).at(0, -4.4, 0)); s.append(blob([(4, 12), (8, 13), (9, 9), (5, 8)], 'a', 1, 24).at(0, -4.4, 0)); s.append(blob([(-20, 6), (-17, 11), (-21, 13), (-24, 9)], 'a', 1, 24).at(0, -4.4, 0))
    s += [tube(39.4, 36.6, 5, n=70).rot('x', 90).at(0, 1, 0), rod((28, 0, -28), (52, 0, -52), 3.4, n=20)]
    return s, ln, dict(yaw=-16, pitch=8)
@art('emp')
def _():   # 배에 붙인 주입기(강조)와 20mL 병
    q = [(-24, 46), (-22, 26), (-18, 8), (-19, -8), (-25, -24), (-27, -40), (27, -40), (25, -24), (19, -8), (18, 8), (22, 26), (24, 46)]; z = [b for a, b in q[:6]]; w = [-a for a, b in q[:6]]
    zz = np.linspace(46, -40, 30); ww = np.interp(-zz, [-v for v in z], w); ww = np.convolve(np.pad(ww, 3, 'edge'), np.ones(7)/7, 'valid')
    s = [M([(a*cos(t), a*.52*sin(t), h) for a, h in zip(ww, zz) for t in np.linspace(0, 2*pi, 41)[:-1]], [[k*40+i, (k+1)*40+i, (k+1)*40+(i+1) % 40, k*40+(i+1) % 40] for k in range(29) for i in range(40)]+[list(range(40)), [29*40+i for i in range(40)][::-1]], '', 40)]
    ln = [('', [(1.7*cos(t), -10.6, -12+2.4*sin(t)) for t in np.linspace(0, 2*pi, 20)]), ('t', [(0, -11.8, zq) for zq in np.linspace(38, 12, 10)])]
    s += [ext(rrect(17, 13, 5), 5, 'a').rot('x', 90).at(9, -9, 2).rot('z', 0), cyl(3, 1.4, 'a', 20).rot('x', 90).at(9, -14, 2)]
    s += [lathe([(0, 0), (8, 0), (8, 17), (3.6, 22), (3.6, 24), (4.6, 24), (4.6, 29), (0, 29)], 30).at(46, -6, -40)]; ln += [cz(46, -6, -29, 8.05)]
    return s, ln, dict(yaw=-14, pitch=12)
@art('ben')
def _():   # 양팔저울에 올린 원래 약과 본뜬 약(강조). 무게와 모양이 거의 같음
    s = [cyl(15, 3, n=40).at(0, 0, -34), lathe([(4, 0), (2, 4), (1.7, 56), (3, 58), (0, 62)], 20).at(0, 0, -31), rod((-38, 0, 24), (38, 0, 24), 1.4, n=12)]; ln = []
    for d in (-1, 1):
        x = d*38; s.append(lathe([(0, 0), (12, 1), (17, 5), (17.6, 5), (12.6, 0), (0, -1.2)], 40).at(x, 0, -18)); s.append(sph(1.8, '', 12).at(x, 0, 24))
        ln += [L('t', (x, 0, 24), (x+17*cos(a), 17*sin(a), -13)) for a in (-.6, 1.5, 3.7)]
        s += [m for m in yab(x, 0, -16, 21, 'a' if d > 0 else '')] if d < 0 else [M(m.v, m.f, 'a', m.crease) for m in yab(x, 0, -16, 21, 'a')]
    return s, ln, dict(yaw=0, pitch=16)
@art('lit')
def _():   # 두 볼과 콧등에 나비 모양으로 번진 루푸스 발진(강조)
    g = lambda z: 22*np.sqrt(max(0, 1-(z/34)**2))*(1-.0045*(8-z)) if z < 8 else 24*np.sqrt(max(0, 1-(z/34)**2)); zs = np.linspace(-33.5, 33.5, 40); n = 44
    s = [M([(max(g(z), .3)*cos(t), max(g(z), .3)*.95*sin(t), z) for z in zs for t in np.linspace(0, 2*pi, n+1)[:-1]], [[k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i] for k in range(39) for i in range(n)]+[list(range(n))[::-1], [39*n+i for i in range(n)]], '', 60)]
    s += [rod((0, 4, -24), (0, 5, -48), 9, 10, n=26), ell(2.4, 4.6, 6.6).at(-24, 2, 0), ell(2.4, 4.6, 6.6).at(24, 2, 0), P([(0, 8), (3, -4), (2.4, -6), (-2.4, -6), (-3, -4)], 5, -27)]
    f = lambda x, z: (x, -.95*np.sqrt(max(0, g(z)**2-x*x))-.35, z); ln = []
    for d in (1, -1):
        ln += [('', [f(d*(9+5.4*cos(t)), 6+2.4*sin(t)) for t in np.linspace(0, 2*pi, 26)]), ('', [f(d*(4+u*11), 11.6+2*sin(u*pi)) for u in np.linspace(0, 1, 12)])]
        w = sm([(d*3.6, 0, 1), (d*9, 0, 1.6), (d*17, 0, 1), (d*18.4, 0, -5), (d*14, 0, -12), (d*8, 0, -9), (d*4, 0, -5)], 60); ln.append(('a', [f(a, c) for a, _, c in w]+[f(d*3.8, -5)])); ln += [('a', [f(d*(7+k*3.4+u*2), -1-u*6) for u in np.linspace(0, 1, 6)]) for k in range(3)]
    ln += [('', [f(u, -17-1.6*sin(abs(u)/6*pi*.5)*0-1.4*cos(u/6*pi*.5)) for u in np.linspace(-6, 6, 14)]), ('', [f(u, -20.6+.03*u*u) for u in np.linspace(-4, 4, 10)])]
    ln += [('a', [(-2, -27.3, 4), (2, -27.3, 4)])] if 0 else []
    return s, ln, dict(yaw=-12, pitch=4)
@art('fel')
def _():   # 옮겨 심은 콩팥(강조)은 제자리가 아니라 골반 핏줄에 이어 붙임. 위쪽 원래 콩팥은 쪼그라듦
    k = lambda r, c='': P([(r*a, r*b) for a, b in [q[:2] for q in sm([(0, 1, 0), (.55, .8, 0), (.62, 0, 0), (.5, -.8, 0), (0, -1, 0), (-.3, -.6, 0), (-.12, 0, 0), (-.3, .6, 0), (0, 1, 0)], 48)][:-1]], r*.62, -r*.31, c, 30)
    s = [sw([(0, 0, 48), (0, 0, 4)], 3.4, n=20), sw(sm([(0, 0, 6), (-6, 0, -6), (-16, 0, -22), (-22, 0, -44)], 30), 2.6, n=16), sw(sm([(0, 0, 6), (6, 0, -6), (16, 0, -22), (22, 0, -44)], 30), 2.6, n=16)]
    s += [k(10).at(18, 0, 28), k(10).sc(-1, 1, 1).at(-18, 0, 28), rod((2, 0, 30), (17, 0, 28), 1.2), rod((-2, 0, 30), (-17, 0, 28), 1.2)]
    s += [k(17, 'a').at(32, -6, -14), sw(sm([(12, 0, -14), (18, -4, -10), (31, -6, -10)], 20), 1.6, 'a', 12), sw(sm([(17, 0, -24), (22, -4, -20), (31, -6, -17)], 20), 1.6, 'a', 12), sw(sm([(30, -6, -20), (24, -8, -34), (8, -6, -42)], 24), 1.1, n=10), ell(11, 8, 9).at(0, -2, -46)]
    hip = lambda d: [('', [(d*a, 6, b) for a, _, b in sm([(14, 0, 2), (30, 0, 12), (50, 0, 8), (56, 0, -10), (46, 0, -28), (34, 0, -40), (30, 0, -54)], 40)])]
    return s, hip(1)+hip(-1), dict(yaw=-10, pitch=8)
MAP['BIIB'] = {'타이사브리': 'r40_tys', '부메리티 · 텍피데라': 'r40_vum', '아보넥스 · 플레그리디': 'r40_avo', '오크레부스 로열티와 CD20 항체': 'r40_ocr', '스핀라자': 'r40_spin', '스카이클라리스': 'r40_sky', '칼소디': 'r40_qal', '레켐비': 'r40_leq', '주르주베': 'r40_zur', '시포브레': 'r40_syf', '엠파벨리': 'r40_emp', '베네팔리 · 임랄디 · 플릭사비': 'r40_ben', '리티필리맙': 'r40_lit', '펠자르타맙': 'r40_fel'}

# ===== 모더나 (MRNA)
@art('mnex')
def _():   # 바이러스 겉막에 선 돌기 하나. 꼭대기 두 토막(강조)만 담아, 오른쪽 mRNA 가닥이 긴 것(흰색)의 5분의 1
    s = []; ln = []
    for k in range(-4, 5):   # 겉막: 머리와 꼬리가 있는 지방 두 줄
        x = -24+k*6.4; z = -30-.16*k*k; s += [sph(2.7, '', 18).at(x, 0, z), sph(2.7, '', 18).at(x, 0, z-16)]; ln += [('t', [(x+d, 0, z-2.8), (x+d, 0, z-7)]) for d in (-1, 1)]+[('t', [(x+d, 0, z-13.2), (x+d, 0, z-9)]) for d in (-1, 1)]
    s += [lathe([(3, -29), (3, -12), (5, -8), (9.6, 0), (10.6, 8), (8.6, 14)], 30).at(-24, 0, 0)]
    s += [ell(8.2, 7, 8.6, 'a', 26).at(-38, -2, 19), ell(6.4, 6, 8.4, 'a', 26).at(-28.4, -4, 32), ell(8.2, 7, 8.6, '', 26).at(-10, 0, 19), ell(6.4, 6, 8.4, '', 26).at(-17.6, 0, 31)]
    a = sm([(8, 0, 36), (18, 0, 42), (28, 0, 34), (38, 0, 42), (48, 0, 34), (52, 0, 24), (42, 0, 20), (32, 0, 26), (22, 0, 18), (12, 0, 24), (6, 0, 14), (14, 0, 6), (26, 0, 10), (38, 0, 4), (50, 0, 8)], 160); s.append(sw(a, 1.5, '', 10))
    b = sm([(14, 0, -22), (22, 0, -16), (31, 0, -23), (40, 0, -18)], 40); s.append(sw(b, 1.5, 'a', 10))
    return s, ln, dict(yaw=-6, pitch=8)
@art('spk')
def _():   # 지방 방울을 갈라 본 모습. 겉은 머리 둘 꼬리 지방, 속에는 돌돌 말린 mRNA 가닥(강조)
    R0 = 34; s = [cut([(R0*sin(a), -R0*cos(a)) for a in np.linspace(.02, pi-.02, 26)]+[((R0-3)*sin(a), -(R0-3)*cos(a)) for a in np.linspace(pi-.02, .02, 26)], 0, 180, 50)]; ln = []
    for a in np.linspace(0, 2*pi, 27)[:-1]:
        c = (cos(a), sin(a)); s.append(sph(2.3, '', 16).at((R0-1)*c[0], -4, (R0-1)*c[1])); ln += [('t', [((R0-3)*c[0]-c[1]*d, -4, (R0-3)*c[1]+c[0]*d), ((R0-7)*c[0]-c[1]*d*1.4, -4, (R0-7)*c[1]+c[0]*d*1.4), ((R0-11)*c[0]-c[1]*d*.9, -4, (R0-11)*c[1]+c[0]*d*.9)]) for d in (-1, 1)]
    q = sm([(-14, -8, -8), (-15, -9, 6), (-5, -8, 15), (4, -9, 6), (-4, -10, -2), (-8, -8, -12), (4, -9, -17), (8, -10, -5), (3, -8, 5) if 0 else (13, -8, 4), (9, -9, 15), (17, -10, 9), (18, -8, -4), (13, -8, -13)], 170); s.append(sw(q, 1.4, 'a', 10))
    return s, ln, dict(yaw=-10, pitch=8)
@art('flu')
def _():   # 독감 바이러스를 갈라 본 모습. 겉에 막대와 버섯 두 가지 돌기, 속에 유전자 여덟 가닥(강조)
    R0 = 25; s = [cut([(R0*sin(a), -R0*cos(a)) for a in np.linspace(.02, pi-.02, 26)]+[((R0-2.4)*sin(a), -(R0-2.4)*cos(a)) for a in np.linspace(pi-.02, .02, 26)], 0, 180, 46)]
    for i, a in enumerate(np.linspace(0, 2*pi, 23)[:-1]):
        c = arr(cos(a), 0, sin(a)); o = c*(R0+.2)+arr(0, 1, 0)
        s += [rod(o, o+c*9, 1.1, 1.7, n=10)] if i % 3 else [rod(o, o+c*6.4, .7, n=8), ell(3.2, 3.2, 1.8, '', 14).rot('y', 90-np.degrees(a)).at(*(o+c*7.4))]
    for i in range(8):
        x = -15+i*4.3; h = (R0-6)*np.sqrt(1-(x/(R0-1))**2)*(.86 if i % 2 else .94); t = np.linspace(-1, 1, 40); s.append(sw([(x+.9*sin(u*9), -5, h*u) for u in t], .95, 'a', 10))
    return s, [], dict(yaw=-14, pitch=10)
@art('comb')
def _():   # 한 주사기에 두 가지 mRNA 방울(하나는 강조). 양옆에 독감과 코로나 바이러스
    s = [tube(7.4, 6.8, 44, n=36).at(0, 0, -10)] if 0 else []; ln = []
    s += [cut([(6.6, -14), (7.8, -14), (7.8, 30), (6.6, 30)], 0, 180, 30), lathe([(.6, -44), (.6, -22), (2, -21), (2.6, -16), (7.8, -14)], 24), tube(12, 7, 1.6, n=36).at(0, 0, 30), cyl(6.4, 3.4, n=30).at(0, 0, 18), cyl(1.6, 26, n=14).at(0, 0, 21), cyl(8, 1.8, n=30).at(0, 0, 47)]
    ln += [L('', (-7.8, 0, -14), (-7.8, 0, 30)), L('', (7.8, 0, -14), (7.8, 0, 30))]
    for i, (x, z) in enumerate(((-3.4, -10), (2.6, -8), (-1, -3.4), (4, -1), (-4, 1.4), (1, 4.4), (-3, 8.4), (4, 8), (.4, 13))): s.append(sph(2.5, 'a' if i % 2 else '', 16).at(x, -.4, z))
    for i, a in enumerate(np.linspace(0, 2*pi, 13)[:-1]):
        c = arr(cos(a), 0, sin(a)); s += [rod(arr(-36, 0, 2)+c*13, arr(-36, 0, 2)+c*19, 1, 1.5, n=8), rod(arr(36, 0, 2)+c*13, arr(36, 0, 2)+c*17, .8, n=8, cls='a'), ell(2.7, 2.7, 2, 'a', 12).rot('y', 90-np.degrees(a)).at(*(arr(36, 0, 2)+c*18.4))]
    s += [sph(13, '', 30).at(-36, 0, 2), sph(13, 'a', 30).at(36, 0, 2)]
    return s, ln, dict(yaw=-6, pitch=10)
@art('rsv')
def _():   # 허파와 갈라지는 숨길. 맨 끝 가는 숨길(강조)이 이 바이러스가 막는 자리
    lung = lambda d: P([(d*a, b) for a, b in [q[:2] for q in sm([(8, 26, 0), (16, 32, 0), (28, 24, 0), (37, 4, 0), (40, -20, 0), (36, -31, 0), (22, -26, 0), (10, -20, 0), (9 if d > 0 else 14, -4, 0), (7, 10, 0), (8, 26, 0)], 70)][:-1]], 2, 7)
    s = [lung(1), lung(-1)]; ln = []
    s += [cyl(4.2, 26, n=26).at(0, 0, 20)]+[tube(4.9, 4, 1.8, n=26).at(0, 0, 23+k*4.6) for k in range(5)]
    def br(p, a, l, r, k):
        q = (p[0]+l*sin(a), 0, p[2]+l*cos(a)); s.append(rod(p, q, r, r*.74, 'a' if k > 2 else '', 12))
        if k < 4: [br(q, a+d, l*.72, r*.7, k+1) for d in (-.46, .42)]
    for d in (1, -1): br((d*1, 0, 21), d*2.15, 17, 3, 1)
    return s, ln, dict(yaw=-10, pitch=8)
@art('int')
def _():   # 떼어 낸 암 덩이에서 골라낸 표지를 긴 띠 하나에 이어 담아, 한 사람분 한 병을 만듦
    s = []; ln = []; rng = np.random.RandomState(7)
    for x, z, r in ((-50, 10, 9), (-41, 16, 8), (-38, 5, 8.4), (-48, -1, 7), (-58, 3, 6.4), (-56, 15, 6)): s.append(sph(r, '', 22).at(x, 4, z))
    for x, z in ((-50, 9), (-40, 15), (-38, 3), (-49, -2)): s.append(ext([(2.6*cos(k*pi/2), 2.6*sin(k*pi/2)) for k in range(4)], 1.4, 'a').rot('x', 90).at(x, -5.2, z))
    path = sm([(-30, 0, 8), (-18, 0, 20), (-4, 0, 22), (2, 0, 10), (-8, 0, 0), (-22, 0, -8), (-20, 0, -22), (-4, 0, -24), (12, 0, -16), (26, 0, -8), (30, 0, 6)], 400); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    for i in range(34):
        d = (i+.5)/34*L_[-1]; k = min(np.searchsorted(L_, d), len(path)-2); t = path[k+1]-path[k]; a = np.degrees(np.arctan2(t[2], t[0])); w = L_[-1]/34
        s.append(ext(rrect(w*.86, 5, .8, 2) if i % 3 else [(w*.43*cos(u), 2.7*sin(u)) for u in np.linspace(0, 2*pi, 13)[:-1]], 2.6, 'a' if i % 3 == 0 else '').rot('x', 90).rot('y', -a).at(*path[k]))
    s += [lathe([(0, 0), (9, 0), (9, 20), (4.4, 25), (4.4, 27), (5.6, 27), (5.6, 32), (0, 32)], 34).at(46, 0, -20)]; ln += [cz(46, 0, -4, 9.05, 't'), cz(46, 0, -14, 9.05, 't')]
    ln += [('', [(46+9.1*sin(u), -9.1*cos(u), -7+0*u) for u in ()])] if 0 else [cf(45, -9.3, -7.4, 1.7), ('', [(45+3.2*cos(u), -9.3, -13+3.4*sin(u)) for u in np.linspace(0, pi, 14)])]
    return s, ln, dict(yaw=-10, pitch=14)
@art('m4359')
def _():   # 암 덩이가 방패 두 가지(강조)로 면역 세포를 막음. 방패 자체를 표지로 삼으려는 후보
    s = []; ln = []
    for x, y, z in ((20, 6, 0), (34, 8, 8), (33, 4, -9), (46, 6, -1), (22, 8, 15), (24, 6, -16), (44, 8, 16), (45, 6, -17)): s += [sph(8, '', 24).at(x, y, z)]; ln.append(cf(x, y-8.05, z, 3, 't'))
    for i, (z, k) in enumerate(((17, 1), (0, 0), (-17, 1))):
        q = [(-7, 8), (0, 10), (7, 8), (7, -1), (0, -10), (-7, -1)] if k else [(-7, 8), (7, 8), (7, -9), (-7, -9)]; s.append(ext(q, 2, 'a').rot('z', 0).rot('x', 90).rot('z', 30).at(1+abs(i-1)*3, -8, z))
    for x, z in ((-44, 14), (-28, 1), (-45, -13)):
        s.append(sph(9.6, '', 28).at(x, 0, z)); ln.append(cf(x, -9.65, z, 4.6, 't'))
        s += [rod((x+9.4*cos(a), -1, z+9.4*sin(a)), (x+13.4*cos(a), -1, z+13.4*sin(a)), .9, 1.6, n=8) for a in (-.7, 0, .7)]
    return s, ln, dict(yaw=-14, pitch=12)
@art('pa')
def _():   # 고기 · 우유 · 달걀 속 단백질을 분해하는 톱니 줄. 빠졌던 가운데 톱니(강조)를 몸이 만들어 끼움
    def gear(r, n, c=''):
        q = []
        for i in range(n): a = 2*pi*i/n; w = pi/n; q += [(r*cos(a-w*.95), r*sin(a-w*.95)), (r*cos(a-w*.5), r*sin(a-w*.5)), ((r+3.4)*cos(a-w*.3), (r+3.4)*sin(a-w*.3)), ((r+3.4)*cos(a+w*.3), (r+3.4)*sin(a+w*.3)), (r*cos(a+w*.5), r*sin(a+w*.5))]
        return ext(q, 5, c, 34).rot('x', 90)
    s = [gear(14, 14).at(-14, 0, -8), gear(10, 10, 'a').rot('y', 10).at(12.6, 0, 1), gear(14, 14).rot('y', 4).at(40, 0, -8)]+[tube(3.4, 1.6, 7, c, 20).rot('x', 90).at(x, 1, z) for x, z, c in ((-14, -8, ''), (12.6, 1, 'a'), (40, -8, ''))]
    s += [ell(9, 7, 11).rot('y', 34).at(-52, 0, 20), rod((-46, 0, 10), (-39, 0, 0), 2, 1.7), sph(2.6, '', 14).at(-37, 0, -1.4), sph(2.6, '', 14).at(-39.6, 0, -3)]
    s += [lathe([(0, 0), (6, 0), (6, 13), (3.4, 18), (3.4, 23), (4.2, 23), (4.2, 25.6), (0, 25.6)], 26).at(-26, 0, 16), ell(6, 6, 7.6).at(-60, 0, -10)]
    s += [sph(1.5, '', 10).at(x, 0, z) for x, z in ((58, -10), (63, -5), (65, -13), (60, -17))]
    return s, [], dict(yaw=-10, pitch=12)
@art('noro')
def _():   # 굴 접시와 노로바이러스 알갱이(강조). 겉이 축구공처럼 오목한 다면체
    s = [lathe([(0, 0), (22, 0), (34, 5), (35, 5), (24, -1.6), (0, -1.6)], 60)]; ln = []
    for i, a in enumerate((.5, 2.1, 3.7, 5.3)):
        x, y = 14.5*cos(a), 14.5*sin(a); o = [(9*cos(t)*(1+.12*sin(5*t)), 6*sin(t)*(1+.1*sin(4*t))+1.6*cos(t)) for t in np.linspace(0, 2*pi, 34)[:-1]]; m = ext([(u*.7, v*.7) for u, v in o], 3, '', 40, o); s.append(m.rot('z', np.degrees(a)).at(x, y, 1)); ln.append(('', [(x+(u*cos(a)-v*sin(a))*.6, y+(u*sin(a)+v*cos(a))*.6, 4.05) for u, v in o+[o[0]]]))
    g = (1+5**.5)/2; V = [arr(*v)/np.linalg.norm(v) for v in [(0, a, b*g) for a in (1, -1) for b in (1, -1)]+[(a, b*g, 0) for a in (1, -1) for b in (1, -1)]+[(b*g, 0, a) for a in (1, -1) for b in (1, -1)]]
    F = []
    for i in range(12):
        for j in range(i+1, 12):
            for k in range(j+1, 12):
                if max(np.linalg.norm(V[i]-V[j]), np.linalg.norm(V[j]-V[k]), np.linalg.norm(V[i]-V[k])) < 1.1: F.append([i, j, k] if np.cross(V[j]-V[i], V[k]-V[i])@V[i] > 0 else [i, k, j])
    for x, y, z, r in ((44, -10, 20, 11), (58, 4, 2, 7), (30, 8, 34, 6)): s.append(M([v*r for v in V], F, 'a', 10).rot('z', 20).rot('x', 16).at(x, y, z))
    s += [rod((-44, -12, 0), (-44, 14, 0), 1.2, n=8), box(-47, 14, -.8, 6, 3, 1.6)]+[box(-47+k*2.1, 17, -.6, 1.1, 9, 1.2) for k in range(3)]
    return s, ln, dict(yaw=-18, pitch=34)
@art('ebo')
def _():   # 실처럼 긴 에볼라 바이러스(강조)와 조류독감을 옮기는 닭
    s = [ell(17, 11, 13).rot('y', 10).at(24, 0, 0), sw(sm([(12, 0, 6), (6, 0, 16), (6, 0, 25)], 20), list(np.linspace(8, 4.6, 20)), n=18), sph(5.4, '', 18).at(5, 0, 28), lathe([(1.9, 0), (.1, 5.4)], 12).rot('y', -96).at(.6, 0, 27.4)]
    s += [P([(1, 32), (2, 37), (4, 34.6), (6, 38), (8, 34.6), (10, 36), (9, 31)], 1.6, -.8), ell(1.3, 1, 2.6).at(1.4, 0, 22), P([(36, 4), (44, 20), (47, 18), (45, 13), (50, 14), (47, 8), (51, 7), (42, -3)], 3, -1.5), P([q[:2] for q in sm([(14, 3, 0), (26, 6, 0), (37, 1, 0), (28, -7, 0), (17, -5, 0), (14, 3, 0)], 40)][:-1], 1.4, -11.4)]
    for x in (20, 27): s += [rod((x, -2, -11), (x, -2, -24), .9, n=8)]+[rod((x, -2, -24), (x+dx, -2+dy, -24), .7, n=8) for dx, dy in ((-5, -2), (-5, 2), (3, 0))]
    s.append(sw(sm([(-60, 0, -24), (-52, 0, -4), (-58, 0, 14), (-48, 0, 28), (-34, 0, 26), (-31, 0, 14), (-39, 0, 8), (-44, 0, 14)], 90), 2.6, 'a', 14)); s.append(sw(sm([(-34, 0, -26), (-22, 0, -14), (-30, 0, -4), (-22, 0, 6)], 40), 2.6, 'a', 14))
    return s, [L('', (3, -5.2, 29.4), (4, -5.2, 29.6))], dict(yaw=-10, pitch=10)
@art('fac')
def _():   # 지붕을 벗긴 백신 공장. 물과 지방을 섞는 통에서 주사기 줄(강조)까지 한 지붕 아래
    s = [box(-60, -26, -3, 120, 52, 3), box(-60, 24, 0, 120, 2, 24), box(-60, -26, 0, 2, 50, 24), box(-8, -4, 0, 2, 28, 18)]; ln = []
    for x, r, h in ((-46, 6, 18), (-29, 8, 24)): s += [vessel(r, h, '', 30).at(x, 12, 3)]+[cyl(1, 4, n=8).at(x+r*.7*cos(a), 12+r*.7*sin(a), 0) for a in (.6, 2.6, 4.7)]+[cyl(1.6, 3, n=12).at(x, 12, 3+h)]
    s += [pipe([(-46, 12, 24), (-46, 12, 29), (-20, 12, 29), (-20, 8, 12), (4, 8, 12)], .9), box(4, 4, 0, 12, 10, 15), box(22, 6, 0, 16, 12, 9), pipe([(16, 9, 8), (22, 10, 8)], .9)]
    s += [box(-50, -18, 0, 104, 8, 6)]+[m for i in range(9) for m in (cyl(1.7, 7.4, 'a', 14).at(-43+i*11.4, -14, 8), cyl(.4, 2.2, 'a', 6).at(-43+i*11.4, -14, 6), cyl(2.4, .8, 'a', 14).at(-43+i*11.4, -14, 15.4))]
    s += [box(44, 6, 0, 10, 12, 5), box(44, 6, 5.4, 10, 12, 5), box(44, 6, 10.8, 10, 12, 5)]+man(-20, -4, 0, 13)+man(33, -5, 0, 13)
    s += [cyl(.6, 34, n=8).at(-57, 28, 24), M([(-57, 28, 56), (-40, 28, 54), (-40, 28, 45), (-57, 28, 47)], [[0, 1, 2, 3], [3, 2, 1, 0]])]
    return s, ln, dict(yaw=-24, pitch=32)
@art('marl')
def _():   # 칸칸이 나뉜 선반마다 한 사람분 한 봉지. 로봇 팔이 하나(강조)를 집어 옮김
    s = [box(-56, 14, -26, 74, 2, 60)]; ln = []
    for i in range(6): s.append(box(-56+i*14.4, -2, -26, 1.6, 18, 60))
    for j in range(5): s.append(box(-56, -2, -26+j*14.6, 73.6, 18, 1.6))
    bag = lambda x, z, c='', y=4: [P([(x-3.4, z), (x+3.4, z), (x+3.4, z+7.4), (x+1.6, z+9.6), (x-1.6, z+9.6), (x-3.4, z+7.4)], 2, y, c)]
    for i in range(5):
        for j in range(4):
            if (i, j) != (4, 2): s += bag(-48+i*14.4, -23.6+j*14.6)
    s += bag(33, 2, 'a', -8); s += [box(28, -14, -29, 34, 26, 3), cyl(8, 6, n=30).at(52, 0, -26), sph(6, '', 22).at(52, 0, -16), rod((52, 0, -16), (58, -2, 12), 3.6, 3), sph(4.6, '', 20).at(58, -2, 12), rod((58, -2, 12), (38, -7, 24), 3, 2.4), sph(3.6, '', 18).at(38, -7, 24), rod((38, -7, 24), (33.4, -7, 17), 2, 2)]
    s += [box(29.6, -9, 14.4, 7.4, 4, 2.4), box(29.4, -9, 8.6, 1.4, 4, 6), box(35.8, -9, 8.6, 1.4, 4, 6)]
    return s, ln, dict(yaw=-20, pitch=16)
MAP['MRNA'] = {'엠넥스파이크': 'r40_mnex', '스파이크백스': 'r40_spk', '엠플루시바': 'r40_flu', '엠콤브리악스 · 엠코플루': 'r40_comb', '엠레스비아': 'r40_rsv', '인티스메란': 'r40_int', 'mRNA-4359와 초기 암 후보': 'r40_m4359', '프로피온산혈증 후보': 'r40_pa', '노로바이러스 백신 후보': 'r40_noro', '에볼라와 조류독감 백신 후보': 'r40_ebo', '나라마다 지은 백신 공장': 'r40_fac', '몰버러 맞춤 치료제 공장': 'r40_marl'}

# ===== 일루미나 (ILMN)
@art('flow')
def _():   # 유리판(플로셀)과 확대해 본 홈들. 홈마다 같은 조각 뭉치가 자라고 그 가운데 몇 개가 빛남(강조)
    s = [rbox(26, 62, 3, 2).at(-40, 0, -14)]; ln = [rect(-50+i*2.6 if 0 else -50.4+i*5.4, -25, 3.6, 50, -10.95, 't') for i in range(4)]
    s += [cyl(1.1, .6, n=12).at(-48.6+i*5.4, d*28, -11) for i in range(4) for d in (1, -1)]
    s += [box(-6, -26, -16, 60, 46, 5)]; hx = [(i, j) for i in range(4) for j in range(3)]
    for i, j in hx:
        x, y = 3+i*14+(j % 2)*5, -17+j*14; s.append(tube(5.4, 4.4, 2, n=22).at(x, y, -11)); hot = (i, j) in ((1, 0), (2, 1), (0, 2)); ln += [L('a' if hot else '', (x+a, y+b, -10), (x+a*1.8, y+b*1.6, 1+(k % 2)*3)) for k, (a, b) in enumerate(((-1.8, 0), (0, 1), (1.8, -.4)))]
        if hot: s += [sph(1.9, 'a', 16).at(x+a*1.8, y+b*1.6, 3+(k % 2)*3) for k, (a, b) in enumerate(((-1.8, 0), (0, 1), (1.8, -.4)))]
    ln += [L('t', (-39, -8, -10.9), (-6, -26, -11)), L('t', (-39, 4, -10.9), (-6, 20, -11))]
    return s, ln, dict(yaw=-22, pitch=36)
@art('nvx')
def _():   # 사람 가슴 높이의 큰 장비. 비스듬한 큰 화면, 판 두 장이 나온 서랍(강조), 아래 시약 문
    s = [box(-38, 0, -34, 76, 40, 4), box(-37, 1, -30, 74, 38, 40), M([(-37, 1, 10), (37, 1, 10), (37, 39, 10), (-37, 39, 10), (-37, 12, 30), (37, 12, 30), (37, 39, 30), (-37, 39, 30)], [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])]; ln = []
    f = lambda u, v: (u, 1-.1+11*v, 10+20*v); ln.append(('', [f(-8, .16), f(32, .16), f(32, .86), f(-8, .86), f(-8, .16)])); ln += [('t', [f(-4+k*7, .3), f(-4+k*7, .3+.1*(k % 3+1)+.1)]) for k in range(5)]
    ln += [fr(-34, -27, 33, 26, .95, ''), fr(1, -27, 33, 26, .95, ''), L('', (-4, .9, -17), (-4, .9, -10)), L('', (4, .9, -17), (4, .9, -10))]
    s += [box(-30, -12, 2.4, 24, 13, 2), rbox(8, 10, 1, 1, 'a').at(-24.4, -6, 4.4), rbox(8, 10, 1, 1, 'a').at(-12.4, -6, 4.4)]
    s += man(56, -6, -34, 62)
    return s, ln, dict(yaw=-24, pitch=16)
@art('next')
def _():   # 책상에 올리는 네모난 장비에 카트리지(강조)를 밀어 넣음. 뒤에는 바퀴 달린 앞 세대 큰 장비
    s = [rbox(44, 40, 42, 4).at(-22, 0, -20), box(-52, -24, -24, 62, 50, 4)]; ln = [fr(-38, 4, 32, 14, -20.05, ''), L('t', (-34, -20.1, 8), (-28, -20.1, 14), (-22, -20.1, 9), (-14, -20.1, 15))]
    s += [box(-34, -21, -12, 24, 3, 11), box(-31, -36, -10, 18, 20, 7, 'a'), box(-31, -37.4, -10.6, 18, 1.6, 8.4, 'a')]; ln += [L('t', (-28+i*4, -35.6, -2.95), (-28+i*4, -22, -2.95)) for i in range(4)]
    s += [box(24, 22, -44, 38, 34, 64), box(26, 20, -40, 34, 2.4, 26)]+[cyl(2.6, 3, n=12).rot('x', 90).at(x, 27, -46) for x in (28, 58)]+[ext(rrect(20, 14, 1.4), 1.6).rot('x', 78).at(44, 20, 32), box(42.6, 24, 20, 2.6, 4, 10)]; ln += [fr(27, -10, 32, 6, 21.9, 't')]
    s += [box(-50, -22, -48, 3, 3, 24), box(5, -22, -48, 3, 3, 24), box(5, 21, -48, 3, 3, 24)]
    return s, ln, dict(yaw=-28, pitch=18)
@art('mis')
def _():   # 손에 든 상온 카트리지(강조)를 작은 장비에 바로 꽂음. 옆 시계는 네 시간
    s = [ext(rrect(34, 36, 5), 34).at(-20, 0, -18), box(-64, -26, -21, 128, 52, 3)]; ln = [('', [(-32, -18.1, 1), (-8, -18.1, 1), (-8, -18.1, 13), (-32, -18.1, 13), (-32, -18.1, 1)]), L('t', (-29, -18.15, 4), (-24, -18.15, 9), (-18, -18.15, 5), (-12, -18.15, 10))]
    s += [box(-30, -19.4, -14, 20, 2, 10), box(4, -30, -11, 22, 6, 8, 'a'), box(6, -30, -3, 5, 6, 2.6, 'a'), box(13, -30, -3, 5, 6, 2.6, 'a')]
    s += [sw(sm([(22, -31, -8), (32, -32, -9), (46, -34, -12), (62, -36, -18)], 24), [4]*6+list(np.linspace(4.4, 6.4, 18)), n=18), sw(sm([(30, -33, -2), (22, -32.4, 0), (15, -31.6, -1)], 14), 1.9, n=12)]+[sw(sm([(30, -35, -9-k*2.4), (22, -36, -8.6-k*2.4), (18, -33, -8.6-k*2.4)], 12), 1.6, n=10) for k in range(2)]
    s += [cyl(11, 4, n=44).rot('x', 90).at(38, 18, 10), box(36, 14, -18, 4, 4, 18)]; ln += [cf(38, 13.9, 10, 9.4, 't'), L('a', (38, 13.8, 18), (38, 13.8, 10), (44, 13.8, 6.6))]
    return s, ln, dict(yaw=-14, pitch=20)
@art('tru')
def _():   # 긴 유전자 한 가닥을 자르지 않고 판 위에 눕힘. 이웃해 자란 뭉치(강조)끼리 한 가닥에서 왔음을 앎
    s = [box(-60, -22, -16, 120, 44, 4)]; ln = []; f = lambda x: (x, 3*sin(x*.09), 9+2.4*sin(x*.13)+(max(0, x-22)**1.55)*.11)
    xs = np.linspace(-54, 58, 230)
    for o in (0, pi): s.append(sw([tuple(arr(*f(x))+arr(0, 3.3*cos(x*.5+o), 3.3*sin(x*.5+o))) for x in xs], .85, n=8))
    s += [rod(arr(*f(x))+arr(0, 3.2*cos(x*.5), 3.2*sin(x*.5)), arr(*f(x))-arr(0, 3.2*cos(x*.5), 3.2*sin(x*.5)), .4, n=14) for x in np.arange(-52, 57, 3.6)]
    rng = np.random.RandomState(3)
    for i in range(8):
        for j in range(4):
            x, y = -50+i*14.4+(j % 2)*5, -16+j*11; hit = j == 1 and i < 6; s.append(cyl(3.2, 1, n=18).at(x, y, -12))
            if hit: s += [rod((x+a, y+b, -11), (x+a*1.4, y+b, -4), .7, n=14, cls='a') for a, b in ((-1.6, 0), (1.6, .3), (0, 1.5))]; ln.append(L('a', (x, y, -4), (x, y+1, 2)))
    return s, ln, dict(yaw=-16, pitch=26)
@art('sin')
def _():   # 시험관을 흔들면 방울마다 세포 하나씩 갇힘. 오른쪽은 유전자 가닥에 꽂힌 메틸 깃발(강조)
    s = [cut([(12, 34), (12, 0), (8, -18), (2, -26), (0, -27), (0, -25.6), (2, -24), (7, -17), (10.8, 0), (10.8, 34)], -20, 200, 40).at(-36, 0, 0), tube(14, 10.8, 2.6, n=40).at(-36, 0, 32)]; ln = [('t', [(-36+10.8*cos(t), 10.8*sin(t), 18) for t in np.linspace(0, 2*pi, 40)])]
    for x, z, r in ((-41, 10, 4.4), (-31, 11.4, 4), (-36, 2, 4.4), (-28.6, 2.6, 3), (-43, .6, 3.2), (-38, -7, 4), (-31.4, -5.4, 3), (-35.4, -15, 3.4)): s += [sph(r, '', 22).at(x, -1, z)]; ln.append(cf(x, -1-r-.05, z, r*.36, 'a'))
    ln += [('t', [(-36+d*(19+k*4), 0, 6+13*sin(t)) if 0 else (-36+d*(17+k*3.6+2.6*cos(t)), 0, 4+(9+k*2)*sin(t)) for t in np.linspace(-1.1, 1.1, 14)]) for d in (1, -1) for k in range(2)]
    zs = np.linspace(-26, 36, 130); g = lambda z, o: (28+8*cos(z*.2+o), 8*sin(z*.2+o), z)
    for o in (0, 2.6): s.append(sw([g(z, o) for z in zs], 1.4, n=8))
    s += [rod(g(z, 0), g(z, 2.6), .7, n=14) for z in np.arange(-24, 35, 4.6)]
    for z in (-17.5, -2, 13.6, 29.2):
        p = g(z, 0); d = 1 if p[0] > 28 else -1; s += [rod(p, (p[0]+d*10, p[1]-3, z+3), .6, n=14, cls='a'), sph(2.7, 'a', 14).at(p[0]+d*11.6, p[1]-3.4, z+3.6)]
    return s, ln, dict(yaw=-10, pitch=10)
@art('str')
def _():   # 얇은 조직 한 장을 주소 칸이 깔린 판에 내려놓음. 칸 몇 곳(강조)이 같은 유전자를 켬
    s = [box(-48, -28, -18, 96, 56, 3)]; ln = [L('t', (-44+i*8, -24, -14.95), (-44+i*8, 24, -14.95)) for i in range(12)]+[L('t', (-44, -24+j*8, -14.95), (44, -24+j*8, -14.95)) for j in range(7)]
    o = [q[:2] for q in sm([(-32, 2, 0), (-26, 16, 0), (-8, 17, 0), (4, 12, 0), (22, 18, 0), (34, 6, 0), (28, -12, 0), (10, -17, 0), (-6, -12, 0), (-22, -16, 0), (-32, 2, 0)], 80)][:-1]
    s.append(ext(o, 1.4).at(0, 0, 10)); ln += [('', [(a, b, 11.45) for a, b, _ in sm([(-20, 4, 0), (-10, 9, 0), (2, 3, 0), (14, 8, 0), (24, 3, 0)], 40)]), ('t', [(a, b, 11.45) for a, b, _ in sm([(-22, -6, 0), (-8, -3, 0), (6, -8, 0), (20, -4, 0)], 40)])]
    for i, j in ((3, 3), (4, 3), (4, 2), (5, 2), (7, 4), (8, 4), (8, 3)): s.append(box(-43.4+i*8, -23.4+j*8, -15, 6.8, 6.8, 2+((i*j) % 3)*1.8, 'a'))
    ln += [L('t', (x, y, 10), (x, y, -11)) for x, y in ((-31, -2), (34, 4), (10, -17))]
    s += [sw([(47, -16, 11), (40, -10, 11.4), (33.4, -4, 11.6)], [2, 1.4, .5], n=10), rod((47, -16, 11), (62, -28, 15), 2, 2.4)]
    return s, ln, dict(yaw=-24, pitch=32)
@art('som')
def _():   # 접힌 유전자 미끼(강조)가 단백질의 움푹한 곳을 꼭 맞게 물고, 옆에는 혈장 방울
    s = []; ln = []; rng = np.random.RandomState(5)
    for x, y, z, r in ((14, 4, 8, 13), (30, 5, 2, 12), (24, 5, 18, 11), (18, 4, -10, 11), (34, 4, -10, 9), (38, 6, 12, 9)): s.append(sph(r, '', 28).at(x, y, z))
    h = sm([(-30, -6, -34), (-24, -6, -20), (-16, -7, -8), (-6, -8, 2), (2, -10, 12), (6, -12, 20), (0, -12, 25), (-6, -11, 20), (-9, -9, 9), (-15, -8, 0), (-25, -7, -10), (-34, -6, -20), (-42, -6, -30)], 130); s.append(sw(h, 1.7, 'a', 10))
    a, b = h[8:52], h[::-1][8:52]; s += [rod(a[i], b[i], .7, n=14, cls='a') for i in range(0, 44, 5)]
    s += [lathe([(0, -9), (5, -8), (8, -3), (7.4, 3), (4, 9), (0, 16)], 30).at(-46, 0, 18)]; ln += [cf(-46, -8.1, 14, 4, 't', 3.6, 5.6)]
    return s, ln, dict(yaw=-10, pitch=10)
@art('tso')
def _():   # 파라핀에 굳힌 암 조직을 얇게 깎아 낸 띠. 조직(강조) 옆에 유전자 517개 결과 막대
    s = [box(-52, -14, -22, 34, 28, 8), box(-49, -11, -14, 28, 22, 10)]; ln = []
    q = [q[:2] for q in sm([(-42, 0, 0), (-38, 6, 0), (-31, 5, 0), (-27, 0, 0), (-32, -6, 0), (-39, -5, 0), (-42, 0, 0)], 40)]; ln.append(('a', [(a, b, -3.95) for a, b in q]))
    dz = lambda x: -10+3.4*sin((x+14)*.09)
    for i in range(5):
        x0 = -14+i*13.4; c = x0+6.2; s.append(loft([(x, [(-10, dz(x)-.5), (10, dz(x)-.5), (10, dz(x)), (-10, dz(x))]) for x in np.linspace(x0, x0+12.4, 8)], '', 40)); ln.append(('a', [(c+(a+35)*.62, b*.8, dz(c+(a+35)*.62)+.15) for a, b in q]))
    s += [P([(-18, -16), (-10, -2), (-8, -2), (-14, -16)], 30, -15)] if 0 else []
    s += [box(-20, 22, -2, 76, 3, 38)]; hs = [6, 14, 9, 22, 11, 7, 27, 12, 8, 17, 10, 6, 13]; ln += [L('', (-16, 21.9, 2), (52, 21.9, 2))]; s += [box(-14+i*5, 20.8, 2, 3, 1.2, h, 'a' if h == 27 else '') for i, h in enumerate(hs)]
    return s, ln, dict(yaw=-18, pitch=26)
@art('arr')
def _():   # 칸을 나눈 유리 칩과 확대한 홈 속 구슬. 맞는 유전자가 붙은 구슬만 빛남(강조)
    s = [box(-62, -18, -12, 40, 62, 2.4)]; ln = [rect(-59+i*18, -15+j*9.6, 15, 7.4, -9.55, 't' if (i, j) != (1, 1) else 'a') for i in range(2) for j in range(6)]
    s += [box(-4, -22, -14, 64, 50, 6)]
    for i in range(4):
        for j in range(3):
            x, y = 5+i*15, -13+j*16; hot = (i, j) in ((1, 0), (3, 1), (0, 2)); s += [tube(6.8, 5.8, 1.2, n=24).at(x, y, -8), sph(5.7, 'a' if hot else '', 22).at(x, y, -5.4)]
            if hot: s += [sw(sm([(x+a, y+b, 0), (x+a*2.2, y+b*1.5, 6), (x+a*1.4, y+b*2, 12)], 12), .55, 'a', 8) for a, b in ((-1.6, .5), (1.4, .4))]
    ln += [L('t', (-26, -5.4, -9.5), (-4, -22, -8)), L('t', (-26, 2, -9.5), (-4, 28, -8))]
    return s, ln, dict(yaw=-20, pitch=36)
@art('svc')
def _():   # 산전 검사: 엄마 피 한 대롱에서 염색체 짝을 세어 봄. 21번이 셋이면(강조) 알림
    s = [cyl(6.4, 40, n=30).at(-50, 0, -26), sph(6.4, '', 30).sc(1, 1, .8).at(-50, 0, -26), cyl(7.4, 9, n=30).at(-50, 0, 13)]; ln = [cz(-50, 0, -2, 6.45), cz(-50, 0, -12, 6.45, 't')]
    s.append(P([(-34, -34), (56, -34), (56, 28), (-34, 28)], 2, 6)); 
    ch = lambda x, z, h, c='': [sw([(x-1.2, 3, z+h), (x-.5, 3, z+h*.45), (x-.9, 3, z)], 1.35, c, 10)]
    k = 0; H = [15, 14, 13.4, 13, 12.4, 12, 11.6, 11, 10.6, 10.4, 10, 9.8, 9.4, 9, 8.8, 8.4, 8, 7.8, 7.6, 7.4, 7, 7, 10] or [13, 12.4, 11, 10.6, 10, 9.6, 9, 8.6, 8.4, 8.2, 8, 7.8, 7, 6.8, 6.6, 6, 5.8, 5.6, 5, 5, 4.4, 4.4, 8.6]
    for i, h in enumerate(H):
        r, c = i//6, i % 6; x, z = -27+c*14.6, 14-r*14.4; n = 3 if i == 20 else 2; s += [m for u in range(n) for m in ch(x+u*3.8, z, h*.72, 'a' if n == 3 else '')]
    return s, ln, dict(yaw=-14, pitch=12)
@art('dra')
def _():   # 쏟아진 짧은 조각을 기준 줄 밑에 차곡차곡 맞춤. 한 세로줄(강조)에서만 글자가 다름
    s = [box(-58, 2, 22, 116, 3, 5)]; ln = [L('t', (-58+i*4, 1.95, 22), (-58+i*4, 1.95, 27)) for i in range(1, 29)]; rng = np.random.RandomState(11)
    for j in range(7):
        x = -56+rng.randint(0, 4)*4
        while x < 40:
            w = rng.randint(6, 10)*4; w = min(w, 57-x); s.append(box(x, 2, 14-j*6.4, w-1.4, 3, 4.2))
            if x < 8 < x+w-4: s.append(box(8, .8, 14-j*6.4, 3.6, 2, 4.2, 'a'))
            x += w+rng.randint(0, 3)*4
    s += [box(8, .8, 22, 3.6, 2, 5)]
    for i, (x, z, a) in enumerate(((-46, 44, 30), (-28, 38, -20), (-12, 47, 12), (6, 38, -38), (24, 46, 24), (42, 39, -14))): s.append(box(-10, 2, -2, 20, 3, 4.2).rot('y', a).at(x, 0, z))
    return s, ln, dict(yaw=-10, pitch=12)
@art('atl')
def _():   # 세포마다 유전자 스위치 하나씩. 한 칸에서 하나만 내리고(강조) 달라진 모습을 기록
    s = [box(-56, -32, -16, 112, 64, 4)]; ln = []
    for i in range(6):
        for j in range(3):
            x, y = -46+i*18.4, -21+j*21; off = (i, j) in ((1, 0), (4, 1), (2, 2)); c = 'a' if off else ''
            s += [cyl(7.2, 1.2, n=30).at(x, y+2, -12), (ell(5.6, 5.6, 4.4, c, 22) if not off else ell(4.4, 6.4, 6.4, c, 22)).at(x, y+2, -10), box(x-2.4, y-9.6, -12, 4.8, 4.8, 1.6), rod((x, y-7.2, -10.6), (x+(-3 if off else 3), y-7.2, -5), .9, n=14, cls=c), sph(1.4, c, 10).at(x+(-3 if off else 3), y-7.2, -4.6)]
    return s, ln, dict(yaw=-24, pitch=40)
MAP['ILMN'] = {'플로셀과 읽기 시약': 'r40_flow', '노바섹 X': 'r40_nvx', '넥스트섹 · 노바섹 6000': 'r40_next', '미섹 i100': 'r40_mis', '트루패스 지놈': 'r40_tru', '단일 세포 · 5베이스 키트': 'r40_sin', '스트라타맵 스페이셜': 'r40_str', '단백질 분석 (소마로직)': 'r40_som', '트루사이트 온콜로지': 'r40_tso', '마이크로어레이 칩': 'r40_arr', '유전체 읽기 대행과 산전 검사': 'r40_svc', '드라겐과 분석 소프트웨어': 'r40_dra', '빌리언 셀 아틀라스': 'r40_atl'}

# ===== 인사이트 (INCY)
@art('jak')
def _():   # 세포막을 가로지른 두 줄기 끝에 달린 스위치(JAK). 벌어진 틈에 알약(강조)이 끼어 눌림
    s = []; ln = []
    for d in (1, -1): s += [box(-60 if d < 0 else 22, 0, -3, 38, 16, 8)]
    ln += [cf(x, -.05, z, 1.7, 't') for x in list(range(-57, -23, 4))+list(range(25, 60, 4)) for z in (-1, 3)]
    for d in (1, -1):
        s += [sw(sm([(d*20, 6, 34), (d*12, 6, 26), (d*10, 6, 10), (d*10, 6, -10), (d*13, 6, -17)], 40), 3.4, n=18), ell(9, 8, 7).at(d*22, 6, 37)]
        m = ext([(15*cos(t), 13*sin(t)) for t in np.linspace(.5, 2*pi-.5, 34)]+[(4, 0)], 10).rot('x', 90); s.append((m if d < 0 else m.rot('z', 180, (0, -5, 0))).at(d*19, 9, -28))
    s += [ell(8, 6, 8, '', 26).at(0, 4, 38), cyl(6.4, 5, 'a', 34).rot('x', 90).at(0, 6, -28), tube(6.6, 5.6, .8, 'a', 34).rot('x', 90).at(0, .4, -28)]
    return s, ln, dict(yaw=-10, pitch=12)
@art('nik')
def _():   # 굳은 살을 짜는 대식세포. 먹이 신호를 받는 줄기에 마개(강조)가 꽂혀 힘을 잃음
    q = [(-12, 18), (0, 13), (10, 22), (16, 13), (30, 12), (22, 2), (30, -10), (17, -11), (10, -22), (2, -13), (-10, -20), (-14, -10), (-28, -8), (-18, 2), (-27, 13)]
    s = [blob(q, '', 9, 110).at(-20, 0, 6), ell(8, 4, 5.4).at(-24, 0, 5)]; ln = []
    for i, z in enumerate((-34, -27, -20)): s.append(sw([(x, 14+i*3, z+2.4*sin(x*.09+i*1.7)) for x in np.linspace(-62, 60, 60)], 1.9, n=12))
    for x0 in (-46, -14, 18, 44): s.append(sw(sm([(x0-12, 10, -39), (x0, 10, -28), (x0+10, 10, -14)], 24), 1.7, n=12))
    for k, (x, z) in enumerate(((12, 19), (11, -4), (-4, 30))):
        a = np.arctan2(z-6, x+20); u = arr(cos(a), 0, sin(a)); o = arr(-20, 4, 6)+u*(27 if k != 2 else 20); s += [rod(o, o+u*9, 1.6, n=16), lathe([(1.6, 0), (4.4, 4), (4.4, 6)], 24).rot('y', 90-np.degrees(a)).at(*(o+u*9)), sph(4, 'a', 20).at(*(o+u*16.6)), rod(o+u*18, o+u*26, 2.2, n=18, cls='a')]
    for x, z in ((46, 26), (54, 8), (40, 6)): s.append(sph(2.6, '', 14).at(x, 0, z))
    return s, ln, dict(yaw=-10, pitch=12)
@art('mon')
def _():   # 목 옆으로 이어진 림프절 줄과 반으로 가른 림프절. 속 주머니 하나(강조)가 암으로 부풂
    s = []; ln = []; o = [(0, 26), (15, 23), (24, 9), (24, -9), (15, -23), (0, -26), (-11, -20), (-13, -8), (-8, 0), (-13, 8), (-11, 20)]
    s += [blob(o, '', 12, 90).at(20, 0, 0)]; ln.append(('t', [(20+a*.88, -.06, b*.9) for a, _, b in sm([(*q, 0)[:1]+(0, q[1]) for q in o]+[(o[0][0], 0, o[0][1])], 90)]))
    for x, z, r in ((22, 17.4, 4.4), (33, 10, 4), (32.6, -10.6, 4), (22, -17.6, 4.2)): s.append(ell(r, 1.4, r, '', 24).at(x, -.4, z)); ln.append(cf(x, -1.9, z, r*.45, 't'))
    s.append(ell(8.4, 3, 8.4, 'a', 30).at(27, -.6, 0)); ln += [cf(27+a, -3.2, b, 1.7, 'a') for a, b in ((-3, 2), (2, 3), (0, -3), (4, -1.6))]
    s += [sw(sm([(8, 5, 2), (-4, 5, 3), (-16, 5, 10), (-22, 5, 24), (-20, 5, 44)], 40), 1.8, n=14), sw(sm([(8, 5, -2), (-4, 5, -4), (-18, 5, -10), (-24, 5, -26), (-22, 5, -44)], 40), 1.8, n=14)]
    s += [sw(sm([(44, 5, 9), (54, 5, 14), (64, 5, 26)], 20), 1.4, n=12), sw(sm([(44, 5, -9), (54, 5, -14), (64, 5, -26)], 20), 1.4, n=12), sw(sm([(45, 5, 0), (56, 5, 0), (68, 5, 2)], 20), 1.4, n=12)]
    s += [ell(4.4, 4, 6.4).at(-21.6, 5, 28), ell(4, 4, 6).at(-20.6, 5, 42) if 0 else ell(3.6, 3.6, 5.6).at(-23.6, 5, -26)]
    return s, ln, dict(yaw=-12, pitch=8)
@art('icl')
def _():   # 9번과 22번 염색체가 끝을 맞바꿔, 작은 쪽에 새 이음매(강조)가 생김
    def chrom(x, top, bot, w, cl=None, z0=0):
        o = []
        for d in (1, -1):
            for a, b in ((0, top), (0, -bot)):
                p = sm([(x+d*1.6, 0, z0), (x+d*w*.8, 0, z0+b*.3), (x+d*w, 0, z0+b*.7), (x+d*w*.94, 0, z0+b)], 30); o.append((p, d, b))
        return o
    s = []; ln = []
    for x, top, bot, sw_at in ((-42, 16, 32, None), (-14, 9, 14, None), (18, 16, 34, 'big'), (48, 9, 16, 'ph')):
        for p, d, b in chrom(x, top, bot, 5.4):
            if b < 0 and sw_at and d > 0: k = int(len(p)*.62); s += [sw(p[:k], 3.4, n=20), sw(p[k:], 3.7, 'a', 20)]
            else: s.append(sw(p, 3.4, n=20))
        ln += []
    s += [sw(sm([(24, -6, -24), (34, -8, -34), (48, -6, -22)], 24), .6, 'a', 8), lathe([(2, 0), (.05, 4.4)], 14, 'a').rot('y', 24).at(47.4, -6, -23)]
    s += [rod((-2, 0, 0), (4, 0, 0), .7, n=14), lathe([(2, 0), (.05, 4.4)], 14).rot('y', 90).at(4, 0, 0)]
    return s, ln, dict(yaw=-6, pitch=10)
@art('opz')
def _():   # 색이 빠진 손등에 튜브 크림(강조)을 짜 바름
    s = [blob([(-31, 14), (-18, 17), (-5, 14), (-2, 2), (-5, -14), (-10, -22), (-27, -22), (-32, -12), (-34, 2)], '', 9, 70).at(0, -4.5, 0), rod((-18.5, 0, -19), (-19, 0, -46), 8.6, 10, n=30)]; ln = []
    for x, l, a in ((-29.4, 22, -9), (-21.6, 28, -3), (-13.6, 27, 3), (-6.4, 21, 9)):
        u = arr(sin(radians(a)), 0, cos(radians(a))); o = arr(x, 0, 9); s += [rod(o, o+u*l, 3.9, 3.4, n=22), sph(3.4, '', 20).at(*(o+u*l))]; e = o+u*(l-.6); ln.append(('t', [(e[0]+2*cos(t), -3.5, e[2]+2.4*sin(t)) for t in np.linspace(-.2, pi+.2, 14)]))
    s += [sw(sm([(-8, 0, -14), (2, -1, -6), (7, -2, 3), (8, -2, 9)], 24), list(np.linspace(6, 3.6, 24)), n=22), sph(3.6, '', 20).at(8, -2, 9)]
    ln += [('', [(a, -4.6, b) for a, _, b in sm(q, 40)]) for q in ([(-31, 0, 4), (-26, 0, 11), (-20, 0, 7), (-22, 0, -1), (-28, 0, -3), (-31, 0, 4)], [(-14, 0, -9), (-10, 0, -12), (-13, 0, -18), (-20, 0, -16), (-20, 0, -10), (-14, 0, -9)])]
    d = lambda x, y, z: (x, y, z); s += [lathe([(2, 0), (2, 5), (3, 5), (8.4, 9), (8.6, 12)], 30).rot('y', 58).at(16, -14, 20), M([(0, -8.6*sin(0), 0)], [], '')][:1]
    n = 30; t = np.linspace(0, 2*pi, n+1)[:-1]; m = M([(8.6*cos(u)*(1-.0*k)+0, 8.6*sin(u)*(1-k), 12+30*k) if k < 1 else (10.4*cos(u), .5*sin(u), 42) for k in (0, .3, .7, 1) for u in t], [[k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i] for k in range(3) for i in range(n)]+[list(range(n))[::-1], [3*n+i for i in range(n)]], '', 40); s.append(m.rot('y', 58).at(16, -14, 20)); s.append(box(-10.6, -1, 42, 21.2, 2, 4).rot('y', 58).at(16, -14, 20))
    s.append(sw(sm([(17, -14, 20.6), (8, -13, 17), (0, -10, 8), (-7, -7, 6), (-12, -6.6, 10), (-15, -6.6, 3), (-19, -6.6, 6), (-22, -6.6, 0)], 60), 1.9, 'a', 14))
    return s, ln, dict(yaw=-8, pitch=10)
@art('pov')
def _():   # 한 팔을 머리 뒤로 든 사람. 드러난 겨드랑이의 고름 덩이와 살 밑 굴(강조), 곁에 물 한 잔과 한 알
    b = sm([(-30, 0, -44), (-31, 0, -24), (-32, 0, -4), (-28, 0, 6), (-18, 0, 11), (-13, 0, 15), (-12.6, 0, 22)], 40); c = sm([(-1.4, 0, 22), (-1, 0, 15), (5, 0, 12), (12, 0, 18), (19, 0, 32), (25, 0, 44)], 40)
    d = sm([(35, 0, 40), (31, 0, 24), (24, 0, 8), (17, 0, -3), (14.6, 0, -14), (13, 0, -28), (13.6, 0, -44)], 40)
    s = [P([(q[0], q[2]) for q in np.vstack([b, c, sm([(25, 0, 44), (30, 0, 47.4), (35, 0, 45), (35, 0, 40)], 12)[1:-1], d])], 8, 0, '', 60)]
    s += [sw(sm([(29, 12, 41), (16, 14, 43), (2, 14, 42), (-8, 14, 40)], 24), np.linspace(5.6, 4.2, len(sm([(0, 0, 0)]*2+[(1, 0, 0), (2, 0, 0)], 24))), n=20, cr=60), ell(8.6, 9, 11.4, '', 30).at(-7, 0, 33)]
    ln = [('', [(-21, -.4, z) for z in (-44, -30, -14, -6)]), ('t', [(-13+3*k, -.4, 7.6-.5*k) for k in range(4)]), ('t', [(17.6-2.2*k, -.4, -2+2.6*k) for k in range(4)])]
    g = [(12.6, 3.4, 3.5), (18.6, 9.6, 2.8), (8.4, -5.6, 2.9), (11.2, -13.6, 2.3)]; s += [sph(r, 'a', 20).at(x, -2, z) for x, z, r in g]; s += [rod((g[i][0], -1.6, g[i][1]), (g[j][0], -1.6, g[j][1]), .9, cls='a') for i, j in ((0, 1), (0, 2), (2, 3))]
    s += [lathe([(6, 0), (7.6, 24), (6.9, 24), (5.4, 1.6), (0, 1.6)], 36).at(38, 0, -44), cyl(4.4, 2.6, n=34).at(53, -4, -44)]; ln += [cz(38, 0, -28, 6.4)]
    return s, ln, dict(yaw=-6, pitch=10)
@art('zyn')
def _():   # 면역 세포(왼쪽)의 멈춤 단추를 암세포(오른쪽)가 누르려 하지만 덮개(강조)가 먼저 씌워짐
    s = [ell(25, 22, 25, '', 40).at(-34, 0, 0), ell(9, 5, 9, '', 28).at(-40, -19, 4)]; ln = []
    s += [cyl(12, 6, n=40).rot('y', 90).at(-13, 0, 0), cyl(5, 5, n=30).rot('y', 90).at(-7, 0, 0), lathe([(0, 0), (8.6, 0), (8.6, 3), (6, 5.6), (0, 6.6)], 34).rot('y', 90).at(-2.4, 0, 0)]
    s += [cut([(17, -3), (17, 9), (14, 16), (8, 20), (.1, 21), (.1, 18.6), (7, 17.6), (12, 14.2), (14.6, 8.4), (14.6, -3)], 0, 180, 40, 'a').rot('y', 90).at(-8, 0, 0)]
    s += [rod((18, 0, 0), (30, 0, 0), 3, 4.4), sph(3.6, '', 22).at(17.4, 0, 0)]
    s += [ell(r, r, r, '', 28).at(x, y, z) for x, y, z, r in ((42, 0, 0, 15), (36, 1, 15, 9), (52, 2, 14, 10), (57, 2, -4, 9), (49, 1, -15, 10), (35, 1, -14, 8))]+[ell(6, 4, 7, '', 24).at(44, -14, 1)]
    s += [rod((-34+25*cos(a), 0, 25*sin(a)), (-34+30*cos(a), 0, 30*sin(a)), 1.3) for a in (1.0, 1.7, 2.4, 3.2, 4.0, 4.7, 5.3)]
    return s, ln, dict(yaw=-12, pitch=14)
@art('pem')
def _():   # 간에서 내려온 쓸개즙 관을 가른 모습. 암이 좁힌 목(강조)을 그물 관으로 벌림
    r = lambda x: 12-7.4*np.exp(-((x-4)/13)**2); xs = np.linspace(-46, 46, 50); s = []; ln = []; n = 26; t = np.linspace(-.05*pi, 1.05*pi, n)
    for rr, c in ((lambda x: r(x), ''), (lambda x: 15, '')): s.append(M([(x, rr(x)*cos(u), rr(x)*sin(u)) if 0 else (x, rr(x)*sin(u), rr(x)*cos(u)) for x in xs for u in t], [[i*n+j, (i+1)*n+j, (i+1)*n+j+1, i*n+j+1] for i in range(49) for j in range(n-1)], c, 60))
    q = [(x, z) for x, z in [(x, -15) for x in xs]+[(x, -r(x)) for x in xs[::-1]]]
    k = [i for i, x in enumerate(xs) if -22 < x < 30]
    for d in (1, -1):
        for a, b, c in ((0, k[0], ''), (k[0], k[-1], 'a'), (k[-1], 49, '')): p = [(xs[i], d*r(xs[i])) for i in range(a, b+1)]+[(xs[i], d*15) for i in range(b, a-1, -1)]; s.append(P(p, 1.2, -2.2, c, 50))
    for i in range(9):
        for sg in (1, -1): ln.append(('', [(-30+68*u, -3, sg*min(4.4, 9)*sin(u*pi*4.5+i*pi/4.5)) for u in np.linspace(0, 1, 60)])) if i < 1 else None
    s += [rod((-30, -3, 4.6), (38, -3, 4.6), .5, n=14), rod((-30, -3, -4.6), (38, -3, -4.6), .5, n=14)]
    s += [sw(sm([(-46, 6, 0), (-58, 6, 8), (-66, 6, 22)], 20), [15]*3+list(np.linspace(14, 8, 17)), n=26), sw(sm([(-48, 6, 0), (-58, 6, -8), (-68, 6, -18)], 20), [13]*3+list(np.linspace(12, 7, 17)), n=26)]
    s += [sph(1.5, '', 12).at(x, -3, z) for x, z in ((-38, 3), (-40, -4), (43, 2), (42, -5))]
    return s, ln, dict(yaw=-14, pitch=14)
@art('jav')
def _():   # 지구본. 미국은 비우고 나머지 나라에서 팔린 몫(강조 동전)이 돌아옴
    s = [sph(28, '', 60, 30).at(0, 0, 4), sw([(33*cos(u), 0, 4+33*sin(u)) for u in np.linspace(-1.25, 1.9, 40)], 1.6, n=12), rod((10.4, 0, -28), (10, 0, -38), 2, n=16), cyl(16, 3, n=44).at(8, 0, -41)]; ln = []
    f = lambda lo, la, k=28.1: (k*cos(la)*sin(lo), -k*cos(la)*cos(lo), 4+k*sin(la))
    ln += [('t', [f(lo, a) for a in np.linspace(-1.5, 1.5, 40)]) for lo in np.arange(-1.4, 1.5, .47)]+[('t', [f(a, la) for a in np.linspace(-1.55, 1.55, 40)]) for la in (-.8, -.4, 0, .4, .8)]
    us = [(-1.02, .72), (-.7, .74), (-.42, .7), (-.28, .76), (-.34, .56), (-.44, .44), (-.5, .38), (-.62, .42), (-.72, .4), (-.86, .5), (-.98, .56), (-1.02, .72)]; ln.append(('', [f(lo+.1, la-.12, 28.2) for lo, la in us])); ln += [L('', f(-.92+k*.12+.1, .43-.12+(k % 2)*0, 28.2), f(-.8+k*.12+.1 if 0 else -.76+k*.12+.1, .6, 28.2)) for k in range(3)]
    for i, h in enumerate((7, 4, 9)): s += [cyl(6, 2, 'a', 34).at(38+i*13.4, -8, -38+j*2.3) for j in range(h)]
    s.append(sw(sm([(32, -14, 16), (46, -14, 20), (54, -12, 6)], 24), .7, 'a', 8)); s.append(lathe([(2.4, 0), (.05, 5)], 16, 'a').rot('y', 164).at(54.4, -12, 7))
    return s, ln, dict(yaw=-6, pitch=14)
@art('olu')
def _():   # 뒤통수에 동그랗게 털이 빠진 자리(강조)
    s = [ell(25, 27, 29).at(0, 0, 12), rod((0, 2, -12), (0, 2, -42), 12, 13.6, n=32), ell(3, 5, 7.4).at(-25, 0, 6), ell(3, 5, 7.4).at(25, 0, 6)]; ln = []
    f = lambda x, z: (x, -27*np.sqrt(max(0, 1-(x/25)**2-((z-12)/29)**2))-.2, z)
    sp = ((-7, 20, 8.4), (10, 4, 5.2)); inn = lambda x, z: any((x-a)**2+(z-b)**2 < (r+.8)**2 for a, b, r in sp)
    rng = np.random.RandomState(1)
    for x in np.linspace(-22, 22, 15):
        for z in np.arange(38, -8, -6.4):
            z1 = z+rng.rand()*3; q = [(x*(1+.018*(38-z1+u))*.95+.8*sin(u*.9+x), z1-u) for u in np.linspace(0, 4.6, 6)]
            if any(inn(a, b) or (a/25)**2+((b-12)/29)**2 > .95 for a, b in q): continue
            ln.append(('t', [f(a, b) for a, b in q]))
    ln += [('a', [f(a+r*(1+.05*sin(5*u))*cos(u), b+r*(1+.06*sin(4*u))*sin(u)) for u in np.linspace(0, 2*pi, 40)]) for a, b, r in sp]
    s.append(M([(a*cos(u), 2+b*sin(u), z) for a, b, z in ((14, 13, -34), (24, 16, -40), (46, 18, -52), (50, 18, -60)) for u in np.linspace(0, 2*pi, 41)[:-1]], [[k*40+i, (k+1)*40+i, (k+1)*40+(i+1) % 40, k*40+(i+1) % 40] for k in range(3) for i in range(40)], '', 60))
    return s, ln, dict(yaw=-10, pitch=8)
@art('mut')
def _():   # 혈소판을 쏟아 내는 큰 골수 세포. 겉에 튀어나온 바뀐 단백질 꼬리만 항체(강조)가 붙잡음
    s = [ell(24, 18, 20).at(-24, 4, 4)]; ln = []
    for x, z, r in ((-34, 8, 6), (-26, 13, 6), (-17, 8, 6.4), (-20, -2, 6), (-31, -3, 6.4)): ln.append(cf(x, -14.4, z, r, 't'))
    for k, (x, z, a) in enumerate(((-2, -2, -.35), (-8, -10, -.8))):
        s += [sw(sm([(x, 2, z), (x+14, 0, z-3-k*4), (x+30, 0, z-2-k*9), (x+48, 0, z-8-k*7)], 40), 3+1.2*np.abs(np.sin(np.arange(len(sm([(0, 0, 0), (1, 0, 0), (2, 0, 0), (3, 0, 0)], 40)))*.24)), n=16, cr=60)]
    s += [ell(4, 4, 1.8, '', 16).rot('y', a).at(x, 0, z) for x, z, a in ((54, -12, 20), (62, -2, -30), (58, -26, 50), (46, -32, 0), (66, -18, 70), (36, -34, -20))]
    for a in (2.5, 1.75, 1.05):
        o = arr(-24+24*cos(a), -2, 4+20*sin(a)); u = arr(cos(a), 0, sin(a)); s += [sw([tuple(o+u*k*6+arr(-u[2], 0, u[0])*1.6*sin(k*6)) for k in np.linspace(0, 1.4, 22)], 1, n=8)]
        s += [m.rot('x', 180).rot('y', 90-np.degrees(a)).at(*(o+u*24)) for m in yab(0, 0, 0, 18, 'a')]
    return s, ln, dict(yaw=-8, pitch=10)
@art('lat')
def _():   # 찢어진 핏줄. 긴 실 단백질이 그물처럼 걸려 혈소판을 붙잡고, 모자라면 피(강조)가 샘
    n = 40; s = []; ln = []; hole = lambda x, u: (x/11)**2+((u-pi*1.5)/.5)**2 < 1
    xs = np.linspace(-56, 56, 57); us = np.linspace(0, 2*pi, n+1); V = [(x, 17*cos(u), 17*sin(u)) for x in xs for u in us[:-1]]
    s.append(M(V, [[i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j] for i in range(56) for j in range(n)], '', 60)); s.append(M([(x, 17*.8*cos(u), 17*.8*sin(u)) for x in (-56.05, 56.05) for u in us[:-1]], [[j for j in range(n)][::-1], [n+j for j in range(n)]], '', 60))
    h = [(15*cos(t)*(1+.12*sin(5*t)), 9.4*sin(t)*(1+.14*sin(4*t+1))) for t in np.linspace(0, 2*pi, 44)]; yy = lambda z: -np.sqrt(max(0, 17**2-z*z))-.2
    ln.append(('', [(a, yy(b), b) for a, b in h]))
    for a, b in (((-15, 4), (13, -5)), ((-13, -5), (14, 5)), ((-6, 9), (5, -9)), ((6, 9), (-7, -9)), ((-15, 0), (15, 1))): s.append(sw([(a[0]+(b[0]-a[0])*t, yy(0)-1-1.5*sin(t*pi), a[1]+(b[1]-a[1])*t+1.1*sin(t*9)) for t in np.linspace(0, 1, 24)], .6, n=8))
    s += [ell(3.4, 1.8, 3, '', 18).at(x, -19.6, z) for x, z in ((-6, 2), (4, -1.6), (7, 4), (-2, -5.4))]
    for x, z, k in ((2, -22, 1), (6, -33, .8), (-7, -28, .6)): s.append(lathe([(0, -4), (3, -3), (4, 0), (3, 3), (0, 9)], 20, 'a').sc(k, k, k).at(x, -19, z))
    return s, ln, dict(yaw=-16, pitch=10)
@art('kra')
def _():   # 샘창자가 감싼 췌장. 머리 쪽에 생긴 덩이(강조)
    c = sm([(-22, 0, 8), (-16, 0, 10), (-6, 0, 6), (8, 0, 8), (24, 0, 14), (40, 0, 20), (52, 0, 24)], 70); r = np.interp(np.linspace(0, 1, len(c)), [0, .08, .3, .7, .93, 1], [6, 12, 9, 7.6, 5, 1.6])+.7*np.sin(np.arange(len(c))*.9)
    s = [sw(c, r, n=26, cr=70), ell(9, 8, 10).at(-21, 0, -2)]; ln = [('t', [(p[0], p[1]-r[i]-.3, p[2]-1) for i, p in enumerate(c) if 6 < i < len(c)-4])]
    d = sm([(-14, 2, 34), (-28, 2, 36), (-40, 2, 28), (-43, 2, 8), (-40, 2, -16), (-28, 2, -26), (-8, 2, -26), (12, 2, -20), (22, 2, -22)], 100); s.append(sw(d, 7.6, n=26, cr=60)); 
    ln += [('t', [tuple(d[i]+arr(0, -7.7*cos(u), 0)+np.cross((d[i+1]-d[i])/np.linalg.norm(d[i+1]-d[i]), [0, 1, 0])*7.7*sin(u)) for u in np.linspace(-1.2, 1.2, 12)]) for i in range(8, 94, 7)]
    s += [ell(6.4, 5, 6, 'a', 24).at(-18, -9, 6), ell(4.4, 4, 4, 'a', 20).at(-11, -10, 3), ell(3.6, 4, 3.6, 'a', 20).at(-19, -9.6, -1)]
    s += [capsule(3, 4.4)[0].rot('z', -20).at(38, -14, -24), capsule(3, 4.4)[1].rot('z', -20).at(38, -14, -24)]
    return s, ln, dict(yaw=-8, pitch=10)
@art('tgf')
def _():   # 한쪽 팔은 둥근 손, 다른 팔(강조)은 네모 손. 한 세포의 서로 다른 두 표지를 함께 덮음
    s = [ell(58, 20, 26).at(0, 0, -46)]; ln = [('t', [(-8+22*cos(u), -19, -44+8*sin(u)) for u in np.linspace(0, 2*pi, 40)])]
    for x, k in ((-26, 0), (26, 1), (-48, 2), (48, 2)):
        z = -46+26*np.sqrt(1-(x/58)**2); s.append(rod((x, -4, z-1), (x, -4, z+8), 1.8, n=18)); s.append(sph(4.6, '', 24).at(x, -4, z+11) if k == 0 else box(x-4.4, -8.4, z+7.6, 8.8, 8.8, 8) if k == 1 else ell(2.4, 2.4, 3).at(x, -4, z+9))
    pr = lambda a, b, r1, c='': [rod(a, b, r1, n=22, cls=c), sph(r1, c, 20).at(*b)]
    for d, c in ((-1, ''), (1, 'a')):
        s += [rod((d*3.6, -4, 24), (d*3.6, -4, 42), 3.4, n=22, cls=c), rod((d*3.6, -4, 23), (d*24, -4, 0), 3.4, n=22, cls=c), sph(3.9, c, 22).at(d*3.6, -4, 23), sph(3.6, c, 22).at(d*3.6, -4, 43)]
    s += [cut([(5.4, -6), (8.6, -6), (8.6, 2), (4, 5), (0, 5), (0, 2.6), (3, 2.6), (5.4, 0)], 0, 360, 34).at(-26, -4, -9), box(18.6, -12, -14, 15, 16, 4, 'a') if 0 else box(17.6, -12.4, -11.6, 3, 16.8, 10, 'a'), box(31.4, -12.4, -11.6, 3, 16.8, 10, 'a'), box(17.6, -12.4, -1.6, 16.8, 16.8, 4, 'a')]
    return s, ln, dict(yaw=-8, pitch=12)
MAP['INCY'] = {'자카피 · 자카피 XR': 'r40_jak', '닉팀보': 'r40_nik', '몬주비 · 민주비': 'r40_mon', '아이클루시그': 'r40_icl', '옵젤루라': 'r40_opz', '포보포타이': 'r40_pov', '진이즈': 'r40_zyn', '페마자이르': 'r40_pem', '자카비 로열티': 'r40_jav', '올루미언트 로열티': 'r40_olu', 'INCA033989': 'r40_mut', '라타르시바트': 'r40_lat', 'INCB161734': 'r40_kra', 'INCA33890': 'r40_tgf'}
