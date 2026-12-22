"""암젠 · 길리어드 · 버텍스: 약이 쓰이는 자리, 만드는 방법, 분자 모양으로"""
from hlr import *
import os
A = {}
ONLY = os.environ.get('R20', '').split(',') if os.environ.get('R20') else None   # 고칠 때 몇 개만 뽑기
def art(k):
    def d(f):
        if ONLY and k not in ONLY: return f
        p, l, kw = f(); A['r20_'+k] = render(p, lines=l, **kw); return f
    return d
L = lambda c, *p: (c, list(p))
arr = lambda *p: np.array(p, float)
sph = lambda r, cls='', n=18, m=10, cr=40: lathe([(r*sin(a), -r*cos(a)) for a in np.linspace(0, pi, m)], n, cls, cr)
ell = lambda a, b, c, cls='', n=18: sph(1, cls, n).sc(a, b, c)
def rod(a, b, r1, r2=None, cls='', n=14, rnd=False):
    a, b = arr(*a), arr(*b); d = b-a; l = np.linalg.norm(d); r2 = r1 if r2 is None else r2
    pr = [(r1*sin(t), r1*.7*(1-cos(t))) for t in np.linspace(0, pi/2, 4)]+[(r2*cos(t), l-r2*.7*(1-sin(t))) for t in np.linspace(0, pi/2, 4)] if rnd else [(r1, 0), (r2, l)]
    m = lathe(pr, n, cls, 40 if rnd else 28); u = d/l
    m.rot('y', np.degrees(np.arccos(np.clip(u[2], -1, 1)))).rot('z', np.degrees(np.arctan2(d[1], d[0]))); return m.at(*a)
def sm(p, n=60):
    p = np.array(p, float); q = np.vstack([2*p[0]-p[1], p, 2*p[-1]-p[-2]]); o = []
    for i in range(1, len(q)-2):
        for t in np.linspace(0, 1, max(3, n//(len(p)-1)), endpoint=i == len(q)-3): a, b, c, d = q[i-1:i+3]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o)
def sw(pts, r, cls='', n=12, cr=50):
    """길을 따라가는 관. r: 숫자나 점마다의 반지름"""
    p = np.array(pts, float); m = len(p); r = np.full(m, r, float) if np.isscalar(r) else np.array(r, float); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]+1e-9
    u = np.cross(t[0], [0, 0, 1.]); u = u if np.linalg.norm(u) > .1 else np.cross(t[0], [0, 1., 0]); v = []
    for i in range(m):
        u = u-t[i]*(u@t[i]); u /= np.linalg.norm(u); w = np.cross(t[i], u); v += [p[i]+r[i]*(cos(2*pi*k/n)*u+sin(2*pi*k/n)*w) for k in range(n)]
    f = [[i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k] for i in range(m-1) for k in range(n)]+[list(range(n))[::-1], [(m-1)*n+k for k in range(n)]]
    return M(v, f, cls, cr)
P = lambda pts, w, y=0, cls='', cr=28: ext(pts, w, cls, cr).rot('x', 90).at(0, y+w)      # xz 모양을 y 로 두께
cy = lambda x, y, z, r, c='t', n=28, a0=0, a1=2*pi: (c, [(x+r*cos(t), y, z+r*sin(t)) for t in np.linspace(a0, a1, n)])   # 앞을 보는 동그라미
cz = lambda x, y, z, r, c='t', n=28: (c, ringz(z, r, x, y, n))
def rt(g, *ro, at=(0, 0, 0)):
    ps, ls = g
    for ax, d in ro: [m.rot(ax, d) for m in ps]
    [m.at(*at) for m in ps]; o = []
    for c, q in ls:
        q = np.array(q, float)
        for ax, d in ro: q = q @ R(ax, d).T
        o.append((c, [tuple(x) for x in q+arr(*at)]))
    return ps, o
def syr(r=3, l=26, nd=10, push=.4, fluid=''):   # 바늘 끝이 원점, 위로 선 주사기
    b = nd+3; o = [cyl(.4, nd, n=8), lathe([(1, nd-1), (r*.5, nd+3)], 16), lathe([(r*.6, b), (r, b+1.4), (r, b+l)], 24, fluid), ext(rrect(r*4.4, r*2.1, r), 1.1).at(0, 0, b+l), cyl(r*.42, l*push, n=14).at(0, 0, b+l+1), cyl(r, 1.1, n=20).at(0, 0, b+l+1+l*push)]
    return o, [cz(0, 0, b+l*.42, r+.04)]
def pill(a, b, h, cls='', n=6):   # 길쭉한 알약, 가운데 띠
    q = rrect(a, b, b/2-.01, n); s = lambda k: [(x*k, y*k) for x, y in q]
    return [ext(s(.86), h*.24, cls, 60, top=q), ext(q, h*.52, cls, 60).at(z=h*.24), ext(q, h*.24, cls, 60, top=s(.86)).at(z=h*.76)]
at = lambda ps, x=0, y=0, z=0: [m.at(x, y, z) for m in ps]
ro = lambda ps, ax, d: [m.rot(ax, d) for m in ps]
def igg(arm='', stem=''):   # 항체: 둥근 덩어리 열두 개
    o = []
    for s in (-1, 1):
        for k, d in ((0, 0), (1, 6.4)):
            for q in (-1.9, 1.9): o.append(ell(2.3, 2.3, 3.5, arm, 14).rot('y', s*48).at(s*(5.4+d*.78)+q*.67, 0, 5+d*.67-s*q*.74))
        for k in (0, 1): o.append(ell(2.6, 2.4, 3.6, stem, 14).at(s*2.3, 0, -4.4-k*6.4))
    return o+[rod((-1, 0, -1.6), (-3.6, 0, 3), .6, n=8), rod((1, 0, -1.6), (3.6, 0, 3), .6, n=8)]
# ===== 암젠
@art('repatha')
def f():   # 앉아서 허벅지에 스스로 놓는 펜
    leg = [rod((30, 0, 8), (-20, 0, 7), 8.6, 6.8, n=26, rnd=True), rod((-20, 0, 5), (-22, 0, -28), 6, 3.8, n=24, rnd=True), P([(-18, -33), (-18, -27), (-25, -26), (-37, -31), (-38, -34), (-18, -34)], 7, -3.5)]
    leg += [loft([(z, [(y*w, x*d) for y, x in rrect(2, 2, .9)]) for z, w, d in ((2, 10, 8), (14, 9.4, 7), (30, 12, 8), (44, 13, 7.6), (50, 5, 4), (53, 4, 4))], '', 44).rot('y', -90).at(30, 0, 0)]
    leg += [rod((27, -13, 43), (17, -15, 25), 4, 3.2, n=16, rnd=True), rod((17, -15, 25), (-1, -5, 27), 3.2, 2.4, n=16, rnd=True), ell(3.6, 3.4, 3.4, '', 16).at(-3, -3.4, 27.4)]
    leg += [cyl(3.4, 8, n=16).at(30, 0, 51), ell(6.6, 5.6, 8, '', 24).at(28.6, 0, 65)]
    pen = [cyl(2, 2.6, 'a').at(-5, 0, 13.6), cyl(2.9, 24).at(-5, 0, 16.2), cyl(2.3, 2.2, 'a').at(-5, 0, 40.2)]
    ch = [box(-8, -12, -5, 48, 24, 3.4), box(38, -12, -5, 3.4, 24, 48)]+[box(x, y, -34, 2.6, 2.6, 29) for x in (-6, 37) for y in (-12, 9.4)]
    return leg+pen+ch, [], dict(yaw=20, pitch=12)
@art('evenity')
def f():   # 성긴 뼈 속에 새 기둥을 채워요, 한 번에 주사기 두 개
    b = [M(np.array([(r*cos(a), r*sin(a), z) for a in np.linspace(-.12*pi, 1.12*pi, 25) for r, z in ((16, 0), (16, 40), (12.6, 40), (12.6, 0))]), [[i*4+k, (i+1)*4+k, (i+1)*4+(k+1) % 4, i*4+(k+1) % 4] for i in range(24) for k in range(4)]+[[3, 2, 1, 0], [96, 97, 98, 99]], '', 30)]
    g = [(x, z) for x in (-9, -3, 3, 9) for z in (4, 12, 20, 28, 36)]; h = lambda x, z: (x+1.6*sin(x+z), 2+2*cos(x*z), z+1.4*cos(3*x+z))
    for x, z in g:
        for dx, dz in ((6, 0), (0, 8)):
            if (x+dx, z+dz) in g and (x*3+z*5+dx) % 7 != 2: b.append(rod(h(x, z), h(x+dx, z+dz), 1.1 if z < 18 else .55, cls='a' if z < 18 else '', n=8))
    s = []; l = []
    for i in (0, 1): p, q = rt(syr(2.7, 24, 8), ('y', 0), at=(25+i*10, -6, 0)); s += p; l += q
    return b+s, l, dict(yaw=10, pitch=16)
@art('prolia')
def f():   # 골다공증에 잘 부러지는 엉덩이 관절
    b = [sph(8.4, '', 30, 16).at(-13, 0, 40), rod((-9, 0, 37), (3, 0, 27), 4.8, 6.4, 'a', 22), ell(7.6, 6.8, 9, '', 24).at(6, 0, 24), rod((6, 0, 20), (1, 0, -20), 6.4, 4.6, n=24), ell(3.2, 3, 4, '', 14).at(-1, -3.4, 15)]
    w = sm([(-20, 28), (-30, 30), (-33, 42), (-32, 52), (-40, 64), (-34, 76), (-16, 80), (2, 76), (6, 66), (-1, 58), (-3, 50), (-6, 47)], 70); c = [(-13+10.4*cos(a), 40+10.4*sin(a)) for a in np.linspace(.75, 3.9, 16)]
    return b+[P(list(w)+c, 7, -3, cr=40)], [('t', [(x, -3.05, z) for x, z in sm([(-29, 64), (-20, 72), (-4, 70)], 20)])], dict(yaw=14, pitch=8)
@art('enbrel')
def f():   # 카트리지를 끼우는 자동 주사기와 알약 시작 포장
    d = [loft([(x, [(y*w, z*h+z0) for y, z in rrect(2, 2, .8)]) for x, w, h, z0 in ((-19, 4, 3.4, 8), (-16, 6.4, 5.6, 8), (-4, 7.4, 6.8, 8), (8, 7, 6.2, 8), (17, 5, 4.6, 7.4), (20, 3.4, 3, 7))], '', 32), cyl(2.4, 9, ax='x').at(20, 0, 7), tube(2.6, 1.6, 1.6, 'a', ax='x').at(29, 0, 7)]
    d = at(ro(d, 'z', 14), -4, 20, 0); c = [box(-34, -20, 0, 62, 26, 1.2)]
    for i in range(7):
        for j in (0, 1): r = 1.5+.28*(i+7*j)/2; c.append(lathe([(r, 0), (r, 1.2), (r*.7, 1.9)], 18, 'a' if i+7*j > 11 else '').at(-29+i*8.6, -4-j*10, 1.2))
    return d+c, [L('t', (-34, -8.5, 1.25), (28, -8.5, 1.25)), ('t', [(-9, 13.2, 15.4), (-2, 14.6, 15.6), (0, 17.6, 15.6)])], dict(yaw=-24, pitch=34)
@art('tezspire')
def f():   # 넓은 숨길과 부어서 좁아진 숨길
    o = []; l = []
    for k, y in enumerate((0, 0)):
        x = -19+38*k; o.append(cyl(14.4, 34, n=40).rot('x', -90).at(x, 0, 0))
        r = lambda a: (10.4+.4*sin(10*a)) if not k else (4.2+1.7*sin(6*a)); q = [(x+r(a)*cos(a), -.05, r(a)*sin(a)) for a in np.linspace(0, 2*pi, 73)]
        l += [('a' if k else '', q), cy(x, -.05, 0, 13.2)]+[('t', [(x+14.45*cos(a), 4+j*5, 14.45*sin(a)) for a in np.linspace(0, 2*pi, 40)]) for j in range(6)]
        l += [('t', [(x+s*r(a)*cos(a), -.06, s*r(a)*sin(a)) for a in np.linspace(.2, 1.1, 8)]) for s in (.8,)]
        if k: l += [cy(x+8.6*cos(a), -.05, 8.6*sin(a), 1.1, 't', 12) for a in np.arange(8)*pi/4+.2]
    return o, l, dict(yaw=-28, pitch=20)
@art('tepezza')
def f():   # 눈알 뒤 근육이 부어 앞으로 밀어요
    e = [sph(13, '', 34, 20), lathe([(6, 0), (5, 1.8), (2.6, 3), (0, 3.4)], 26).rot('y', -90).at(-11.4, 0, 0), sw(sm([(12, 0, 0), (22, 1, -1), (34, 2, 1)]), 2.2)]
    for y0, z0 in ((0, 12.6), (0, -12.6), (-12.8, 0)):
        q = sm([(-3, y0*1.0, z0*1.0), (6, y0*1.12, z0*1.1), (17, y0*.86, z0*.86), (31, y0*.26, z0*.26)], 40); e.append(sw(q, [1.1+2.5*sin(pi*min(1, i/len(q)*1.02))**1.2 for i in range(len(q))], 'a', 14))
    return e, [('', ringx(-11.7, 5.9)), ('t', ringx(-13.4, 2.6))], dict(yaw=22, pitch=14)
@art('uplizna')
def f():   # 여섯 달에 한 번, 의자에 기대 맞는 90분
    c = [box(-16, -9, 10, 30, 18, 5), P([(12, 13), (17, 13), (30, 42), (25, 44)], 18, -9), P([(-16, 14), (-16, 9), (-32, 0), (-34, 3)], 18, -9), box(-12, -12.6, 20, 24, 3.4, 2.4), box(-10, -12, 6, 3, 2.4, 14), box(7, -12, 6, 3, 2.4, 14), box(-12, -8, 5, 24, 16, 5)]
    m = [sph(4.6, '', 18).at(20.6, 0, 44), rod((11, 0, 19), (18, 0, 37), 5, 6, n=18, rnd=True), rod((9, -3, 18), (-13, -3, 18), 3.4, 2.8, n=14, rnd=True), rod((-14, -3, 17), (-29, -3, 7), 2.6, 2, n=14, rnd=True), rod((17, -7, 34), (8, -10.6, 25), 2, 1.7, n=12, rnd=True), rod((8, -10.6, 25), (-5, -10.6, 24.4), 1.7, 1.3, n=12, rnd=True)]
    s = [cyl(.7, 66, n=10).at(-26, -14, 0), box(-31, -14.6, 65, 10, 1.2, 1)]+[box(-27, -21+7*0, .4, 2, 14, 1), box(-33, -15, .4, 14, 2, 1), P([(-35, 47), (-35, 61), (-33, 63), (-28, 63), (-26.8, 61), (-26.8, 47), (-31, 44.4)], 2.6, -16.6, 'a'), cyl(1, 4).at(-31, -15.3, 39.4), sw(sm([(-31, -15.3, 39.4), (-30, -16, 26), (-18, -17, 18), (-6, -13, 22), (-2, -11, 26.2)]), .35, '', 6)]
    return c+m+s, [], dict(yaw=22, pitch=14)
@art('krystexxa')
def f():   # 엄지발가락 관절에 박힌 바늘 결정
    b = []
    for i, (y, ln, sp) in enumerate(((0, 26, 0), (7, 27, 3), (13, 25, 6), (18.6, 22.5, 9), (23.6, 19, 12))):
        r = 3.4 if i == 0 else 2.1; z = 9-i*1.2; a = arr(-6-i*1.4, 4+y*.66, z+3); m = arr(ln-8, y+sp*.1, z*.42+1); u = (m-a)/np.linalg.norm(m-a)
        b += [rod(a, m-u*1, r*.86, r*.7, n=14), sph(r*1.12, '', 14).at(*a), sph(r*1.16, '', 14).at(*m)]
        x = m[0]+2.6
        for l2 in ((11, 7) if i == 0 else (7, 4.6, 3.6)): b.append(rod((x+.8, m[1], 4), (x+l2, m[1]+.4, 3.2), r*.95, r*.72, n=14, rnd=True)); x += l2+1
    b += [ell(9, 9, 6, '', 20).at(-13, 11, 11), ell(10, 6.4, 6.4, '', 20).at(-25, 12, 6), rod((-16, 11, 14), (-18, 11, 36), 5, 4.4, n=18)]
    rng = np.random.RandomState(4); c = arr(19.4, -3.4, 5)
    for i in range(13): v = rng.normal(size=3); v[1] = -abs(v[1]); v /= np.linalg.norm(v); b.append(rod(c+v*1, c+v*(6+2.6*rng.rand()), .5, .05, 'a', 5))
    return b, [], dict(yaw=24, pitch=40)
@art('blincyto')
def f():   # 어깨에 메고 다니는 주입 펌프
    b = [P([(-18, 0), (-20, 26), (-18, 30), (18, 30), (20, 26), (18, 0)], 12, -6), P([(-19.8, 24), (-18, 30.6), (18, 30.6), (19.8, 24), (10, 15), (-10, 15)], 1, -7.2), sw(sm([(-17, 0, 29), (-19, 1, 46), (0, 3, 64), (19, 1, 46), (17, 0, 29)]), 1.1, '', 8), rbox(4, 1.4, 5, .8).at(0, -7.6, 13)]
    p = [rbox(18, 8, 26, 2).at(33, -10, 0), box(26, -14.4, 14, 14, .5, 8)]+[cyl(1.3, .7, 'a' if i == 1 else '', 14).rot('x', 90).at(28.6+i*4.4, -14, 9) for i in range(3)]+[cyl(3.4, .8, n=22).rot('x', 90).at(33, -14, 4)]
    return b+p+[sw(sm([(33, -10, 26), (34, -10, 36), (44, -9, 38), (50, -8, 26), (52, -8, 8), (58, -8, 2)]), .7, 'a', 8)], [('t', [(30+x, -14.45, 15.6+z) for x, z in ((0, 5), (-1.7, 2.2), (-1.5, .7), (0, 0), (1.5, .7), (1.7, 2.2), (0, 5))]), ('t', [(34, -14.45, 19), (39, -14.45, 19)]), ('t', [(34, -14.45, 16.6), (37.4, -14.45, 16.6)])], dict(yaw=-16, pitch=18)
@art('imdelltra')
def f():   # 뭉친 작은 암세포에 면역 세포를 붙이는 두 팔 다리
    c = [(-18, 0, 0, 7), (-10, 4, 9, 6.4), (-24, 5, 10, 6.6), (-29, 0, -3, 6), (-13, -2, -11, 6.8), (-25, 0, -13, 6.2), (-34, 4, 6, 5.6), (-15, 8, 18, 5.4), (-6, 5, -3, 6)]
    o = [sph(r, '', 20, 12).at(x, y, z) for x, y, z, r in c]; o.append(sph(12.6, '', 30, 18).at(28, 0, 2))
    for z, t in ((8, .5), (-4, -.4)):
        a, b = arr(1.4 if z < 0 else -2.6, -1, z*.9-1), arr(17, -2.4, z*.62+1.6); m = (a+b)/2; u = (b-a)/np.linalg.norm(b-a)
        o += [ell(3.4, 2.1, 2.1, 'a', 14).at(*(a+u*3.6)), ell(3.4, 2.1, 2.1, 'a', 14).at(*(b-u*3.4)), rod(a+u*6, b-u*6, .6, cls='a', n=8)]
    for a, b in ((60, 0), (100, -30), (10, 20), (-60, 0), (-100, -30), (-20, -40), (140, -50)):
        v = arr(cos(radians(a))*cos(radians(b)), sin(radians(b)), sin(radians(a))*cos(radians(b))); q = arr(28, 0, 2)+v*12.4; o += [rod(q, q+v*3, .5, n=8), sph(1.1, '', 10, 7).at(*(q+v*3.4))]
    l = [cy(x+.5, y-r*.97, z, r*.42, 't', 16) for x, y, z, r in c[:7]]+[('t', [(28+6*cos(t)*(1+.12*cos(2*t)), -11, 2+6*sin(t)) for t in np.linspace(0, 2*pi, 30)])]
    return o, l, dict(yaw=6, pitch=10)
@art('nplate')
def f():   # 허벅지뼈 끝을 자른 속 골수에서 나오는 세 가지 세포
    q = [(x, z) for x, z in sm([(-13, 38), (-6, 40), (0, 37), (6, 40), (13, 38), (16, 31), (13, 23), (8, 15), (6.6, 4), (6.6, -8), (-6.6, -8), (-6.6, 4), (-8, 15), (-13, 23), (-16, 31), (-13, 38)], 70)[:-1]]
    b = [P(q, 9, -4.5, '', 34).rot('z', 0).at(-24, 0, -14)]
    m = [('a', [(-24+x, -4.7, -14+z) for x, z in sm([(-3.6, -7.6), (-3.8, 6), (-5, 14), (-4, 19), (0, 21), (4, 19), (5, 14), (3.8, 6), (3.6, -7.6)], 40)])]
    m += [cy(-24+x, -4.7, -14+z, r, 't', 12) for x, z, r in ((-1, -3, 1.3), (1.2, 2, 1.1), (-1.2, 7, 1.4), (1.4, 12, 1.2), (-1.6, 16, 1.1), (-9, 29, 1.5), (-3, 31, 1.2), (4, 30, 1.6), (10, 30, 1.2), (0, 26, 1.1))]
    rbc = lambda: lathe([(0, -.5), (2.4, -.9), (4.6, -1.3), (5.4, 0), (4.6, 1.3), (2.4, .9), (0, .5)], 24, '', 34)
    b += [rbc().rot('x', a).rot('y', c).at(*p) for p, a, c in (((4, 0, 17), 60, 20), ((17, 0, 20), 80, -20), ((31, 0, 16), 40, 30), ((11, 0, 6), 70, 0), ((25, 0, 5), 100, 20))]
    b += [sph(6.4, '', 24, 14).at(5, 0, -11)]+[ell(2.3, 2.3, 1, 'a', 12).rot('x', 50+i*25).at(*p) for i, p in enumerate(((17, 0, -7), (23, 0, -13), (28, 0, -6), (33, 0, -13), (37, 0, -4), (17, 0, -16)))]
    m += [cy(5+dx, -6.6, -11+dz, 1.9, 't', 14) for dx, dz in ((-2, 1.4), (1.6, 1.9), (.4, -1.8))]
    return b, m, dict(yaw=10, pitch=12)
@art('vectibix')
def f():   # 큰창자에 자란 덩어리
    q = sm([(-20, 0, -14), (-20, 0, 2), (-19, 0, 16), (-8, -2, 14), (6, -2, 14), (18, 0, 20), (21, 1, 6), (21, 1, -8), (14, 0, -16), (5, 0, -13), (1, 1, -20), (1, 2, -28)], 220); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    r = [(4.7-.012*x*1.4)*(1+.15*abs(sin(x*.62))) for x in s]; o = [sw(q, r, '', 18, 60), ell(5.6, 5, 5, '', 18).at(-20, 0, -15), sw(sm([(-22, -1, -19), (-23, -2, -24), (-20, -2, -27)]), 1, '', 8), sw(sm([(-15, 0, -11), (-9, 0, -9), (-7, 1, -14)]), 2, '', 12)]
    o += [sph(2.2, 'a', 14, 9).at(x, y, z) for x, y, z in ((18.6, -4.4, 1), (21.6, -4.8, 2.6), (20.6, -4.7, -1.4))]
    return o, [], dict(yaw=8, pitch=8)
@art('pavblu')
def f():   # 살아 있는 세포를 키우는 배양 탱크와 걸러 내는 기둥
    t = [lathe([(0, 9), (5, 9.6), (11, 12), (13, 16), (13, 44), (11, 48), (5, 50.4), (0, 51)], 36), cyl(3, 9).at(0, 0, 50), cyl(4.4, 6, 'a').at(0, 0, 59)]+[rod((11.4*cos(a), 11.4*sin(a), 18), (13*cos(a), 13*sin(a), 0), 1, n=10) for a in (radians(-60), radians(-150), radians(30), radians(120))]
    t += [tube(3.6, 2.6, 1).rot('x', 90).at(2, -12.4, 36), cyl(1, 6).at(-7, -3, 48), cyl(1, 5).at(7, -2, 48), sw(sm([(7, -2, 53), (14, -2, 56), (24, -2, 52), (30, 0, 48)]), .9, '', 8), sw(sm([(0, 0, 9), (0, -2, 5), (14, -6, 3), (30, -4, 6)]), .9, '', 8)]
    t += [cyl(6.4, 24, n=30).at(32, 0, 16), cyl(7.6, 2.4, n=30).at(32, 0, 14), cyl(7.6, 2.4, n=30).at(32, 0, 40), cyl(1.2, 6).at(32, 0, 42)]+[rod((32+7*cos(a), 7*sin(a), 14), (32+7*cos(a), 7*sin(a), 42), .5, n=6) for a in np.arange(4)*pi/2+.6]+[box(24, -8, 0, 16, 16, 2), rod((32, 0, 2), (32, 0, 14), 2)]
    return t, [cz(0, 0, z, 13.05) for z in (20, 28, 42)]+[cz(32, 0, 30, 6.45, 'a')], dict(yaw=20, pitch=16)
def helix(p0, p1, r, turns, th=.55, cls='a'):
    p0, p1 = arr(*p0), arr(*p1); d = (p1-p0)/np.linalg.norm(p1-p0); u = np.cross(d, [0, 1., 0]); u /= np.linalg.norm(u); w = np.cross(d, u); return sw([p0+(p1-p0)*t+r*(cos(2*pi*turns*t)*u+sin(2*pi*turns*t)*w) for t in np.linspace(0, 1, int(turns*14))], th, cls, 8)
@art('maritide')
def f():   # 항체 하나에 식욕 호르몬 조각 둘
    return igg()+[rod((s*1.6, -2, -13), (s*8, -2.4, -14), .4, n=6) for s in (-1, 1)]+[helix((s*8, -2.4, -14), (s*25, -2.4, -9), 1.9, 5) for s in (-1, 1)], [], dict(yaw=-14, pitch=8)
# ===== 길리어드
@art('biktarvy')
def f():   # 한 알에 세 성분
    q = rrect(40, 17, 8.4, 9); o = [ext([(x*.88, y*.88) for x, y in q], 1.6, '', 50, top=q), ext(q, 3).at(0, 0, 1.6), ext(q, 4.6, 'a').at(0, 0, 13), ext(q, 3).at(0, 0, 25), ext(q, 1.6, '', 50, top=[(x*.88, y*.88) for x, y in q]).at(0, 0, 28)]
    return o+at(ro(pill(26, 11, 6), 'z', 0), 38, -8, 0), [L('t', (x, y, a), (x, y, b)) for x, y in ((-20, 0), (20, 0)) for a, b in ((4.6, 13), (17.6, 25))]+[L('t', (38, -13, 6.05), (38, -3, 6.05))], dict(yaw=-24, pitch=26)
@art('bixlenvo')
def f():   # 여러 알을 한 알로
    dish = lambda x, r: lathe([(0, 1), (r*.7, 1), (r, 4.4), (r+1, 4.4), (r*.74, 0), (0, 0)], 40).at(x, 0, 0)
    o = [dish(-19, 17), dish(24, 12)]
    for a, b, x, y, z, t, k in ((11, 5, -26, -5, 1.2, 20, 0), (9, 9, -14, -7, 1.2, 0, 1), (12, 5, -13, 4, 1.2, -40, 0), (7, 7, -24, 6, 1.2, 0, 1), (10, 5, -21, -1, 5, 70, 0), (7, 7, -13, -2, 4.6, 0, 1), (11, 4.6, -18, 1, 8.4, -14, 0)): o += at(ro(pill(a, b, 3.6), 'z', t), x, y, z)
    return o+at(ro(pill(13, 6.4, 4.2, 'a'), 'z', 24), 24, 0, 1.2), [('', [(2, -13, 1), (9, -13, 1)]), ('', [(6.6, -15, 1), (9, -13, 1), (6.6, -11, 1)])], dict(yaw=0, pitch=38)
@art('genvoya')
def f():   # 두 회사 성분을 맞물려 한 알로
    q = [(x, y) for x, y in rrect(44, 20, 9.9, 10)]; k = [(4*sin(t)+2.6, 4*cos(t)) for t in np.linspace(-.7+pi, .7, 12)]; k = [(2.6-0*1+4*cos(t), 4*sin(t)) for t in np.linspace(-2.3, 2.3, 14)]
    lf = [p for p in q if p[0] < 0]; rt_ = [p for p in q if p[0] > 0]
    left = [(0, -10)]+k+[(0, 10)]+sorted([p for p in lf if p[1] >= 0], key=lambda p: -p[0])+sorted([p for p in lf if p[1] < 0], key=lambda p: p[0]); right = [(0, 10)]+k[::-1]+[(0, -10)]+sorted([p for p in rt_ if p[1] < 0], key=lambda p: p[0])+sorted([p for p in rt_ if p[1] >= 0], key=lambda p: -p[0])
    return [ext(left, 8).at(-6, 0, 0), ext(right, 8, 'a').at(8, 0, 0)], [], dict(yaw=-22, pitch=42)
@art('descovy')
def f():   # 겉에 돌기, 속에 고깔 껍질을 가진 바이러스
    pr = [(18*sin(a), -18*cos(a)) for a in np.linspace(0, pi, 19)]; n = 34; v = []; ins = [(15.6*sin(a), -15.6*cos(a)) for a in np.linspace(pi, 0, 19)]; al = pr+ins; m = len(al)
    for j in range(n): t = radians(-28)+radians(236)*j/(n-1); v += [(max(r, .01)*cos(t), max(r, .01)*sin(t), z) for r, z in al]
    f_ = [[j*m+i, (j+1)*m+i, (j+1)*m+(i+1) % m, j*m+(i+1) % m] for j in range(n-1) for i in range(m)]; f_ += [[(0 if e == 0 else (n-1)*m)+w for w in ((i, i+1, m-2-i, m-1-i) if e == 0 else (m-1-i, m-2-i, i+1, i))] for i in range(18) for e in (0, 1)]
    o = [M(v, f_, '', 40), lathe([(0, -11), (3, -10.4), (4.4, -8), (7.6, 6), (7, 9.4), (4, 11.4), (0, 12)], 7, 'a', 20).rot('y', 24)]
    rng = [(80, 10), (50, 30), (110, 40), (20, 60), (150, 20), (0, 25), (180, 30), (-24, 40), (204, 40), (130, 80), (-50, 40), (230, 45), (250, 70), (-70, 65)]
    for a, b in rng: u = arr(cos(radians(a))*sin(radians(90)), sin(radians(b)), sin(radians(a))); u /= np.linalg.norm(u); o += [rod(u*17.8, u*21, .6, n=8), ell(1.9, 1.9, 1.9, '', 10).at(*(u*22))]
    return o, [], dict(yaw=0, pitch=12)
@art('yeztugo')
def f():   # 열두 달 가운데 두 번
    o = []
    for i in range(12):
        a = pi/6*i+.26; o.append(rbox(9.4, 7, 7 if i % 6 else 10, 1.6, '' if i % 6 else 'a').rot('z', np.degrees(a)+90).at(25*cos(a), 25*sin(a), 0))
    p, l = rt(syr(3.4, 22, 6, .35), ('y', 90), ('z', 28), at=(-15, -8, 3.6)); return o+p, l, dict(yaw=0, pitch=44)
def liver(cls=''):
    k = arr((-28, 3, 4, 1), (-27, 11, 9, 0), (-23, 18, 14, -1), (-14, 21, 17, 0), (-4, 18, 16, 2.4), (7, 13, 13, 6), (17, 8.4, 10, 9), (24, 5, 7, 11), (28, 1.6, 3, 12)); q = sm(k, 48)
    return loft([(x, [(d/2*cos(t), z+h/2*sin(t)) for t in np.linspace(0, 2*pi, 25)[:-1]]) for x, h, d, z in q], cls, 60)
@art('vemlidy')
def f():   # 간과 거기 숨은 B형 바이러스
    o = [liver(), ell(3, 2.6, 6.4, '', 16).rot('y', 18).at(-7, -7, -11), sw(sm([(-3, -4, -7), (0, -5, -13), (0, -4, -20)]), 1.5, '', 10)]
    for x, z in ((20, -7), (30, -1), (12, -16)):
        c = arr(x, -8, z); o.append(sph(3.4, 'a', 16, 10).at(*c)); o += [sph(.8, 'a', 8, 5).at(*(c+arr(cos(a), -.2, sin(a))*3.9)) for a in np.arange(8)*pi/4]
    return o, [('t', [(1.6, -7.8, 11), (2.4, -8, 4), (1, -7.2, -3)]), ('t', [(-24, -5, 5), (-20, -7.6, 8), (-13, -8.6, 9)])], dict(yaw=0, pitch=10)
@art('epclusa')
def f():   # 열두 주, 여든네 알
    o = [rbox(76, 46, 2, 3)]+[lathe([(1.9, 0), (1.9, 1), (1.3, 1.6)], 12, 'a' if i == 11 else '').at(-33+i*6, -18+j*6, 2) for i in range(12) for j in range(7)]
    return o, [L('t', (x, -21.6, 2.05), (x, 21.6, 2.05)) for x in (-18, 0, 18)], dict(yaw=-20, pitch=46)
@art('livdelzi')
def f():   # 간 속 가는 쓸개관부터 쓸개까지
    o = [sw(sm([(0, 0, -26), (0, 0, -12), (1, 0, 0)]), [2.2]*len(sm([(0, 0, -26), (0, 0, -12), (1, 0, 0)])), '', 14), sw(sm([(.4, 0, -8), (-6, -1, -6), (-10, -2, -10), (-13, -2, -14)]), 1.2, '', 10), ell(4.6, 4.4, 8, '', 20).rot('y', 24).at(-16.6, -2, -19)]
    def br(p, a, l, r, k):
        q = p+arr(cos(a), .12*sin(7*a), sin(a))*l; o.append(rod(p, q, r, r*.74, 'a' if k == 0 else '', 10))
        if k: [br(q, a+d, l*.76, r*.7, k-1) for d in (.42, -.4)]
    br(arr(1, 0, -1), 2.25, 12, 1.9, 3); br(arr(1, 0, -1), .85, 12, 1.9, 3)
    c = rod((17, -8, -20), (31, -8, -16), 3.3, n=18, rnd=True); return o+[c, tube(3.5, 3.3, 8).rot('y', 74).at(17.2, -8, -20)], [], dict(yaw=0, pitch=8)
@art('hepcludex')
def f():   # 세포로 들어가는 문을 마개로 막아요
    q = [(-38, 0), (38, 0), (38, -7), (-38, -7)]; o = [P([(x, z-.006*x*x) for x, z in [(a, 0) for a in np.linspace(-38, 38, 20)]+[(a, -8) for a in np.linspace(38, -38, 20)]], 26, -13, cr=30)]
    for i, x in enumerate((-26, -9, 9, 26)):
        z = -.006*x*x; o += [tube(4.6, 2.2, 4.4).at(x, -4, z), lathe([(2, -2), (2.4, 1), (4.2, 1.4), (4.2, 3.4), (0, 4)], 20, 'a').at(x, -4, z+4.6)]
    for x, y, z, r in ((-17, -2, 25, 6.6), (12, 0, 28, 7.4)):
        o.append(sph(r, '', 22, 14).at(x, y, z)); o += [rod(arr(x, y, z)+u*r*.96, arr(x, y, z)+u*(r+2.2), .8, 1.1, n=8) for u in [arr(cos(a), -.35, sin(a))/1.06 for a in np.arange(10)*pi/5+.2]]
    return o, [cy(x, -13.05, z-4-.006*x*x*1, 1.3, 't', 10) for x in range(-34, 36, 4) for z in (1.6, -1.6)], dict(yaw=10, pitch=20)
@art('trodelvy')
def f():   # 항암제 알갱이를 매단 항체가 암세포 표지를 붙잡아요
    g = ro(igg(), 'y', 180); g = at(g, 0, 0, 27); b = []
    for s in (-1, 1):
        for x, z in ((6, 25), (11.4, 20.6), (5, 32), (5, 38)): p = arr(s*(x-1.4), -1.4, z); q = arr(s*(x+4.4), -3, z+3.6); b += [rod(p, q, .35, n=6), sph(1.9, 'a', 12, 8).at(*(q+arr(s, 0, .8)))]
    m = [lathe([(0, 0), (12, -.7), (24, -3), (32, -6.6), (34, -9)], 44, '', 50).at(0, 0, 8.6)]+[z for x in (-13, 13, -22, 2, 23, -4) for z in (cyl(.7, 6, n=8).at(x, -8 if abs(x) < 6 else 0, 5.6 if abs(x) > 6 else 6.4), sph(1.7, '', 10, 7).at(x, -8 if abs(x) < 6 else 0, 12))]
    return g+b+m, [], dict(yaw=8, pitch=12)
@art('yescarta')
def f():   # 얼려 보내는 통과 세포 주머니
    d = [lathe([(12.6, 0), (14, 1.4), (14, 32), (10, 37), (8.6, 38), (8.6, 40), (7, 40), (7, 30)], 40), tube(15, 14.1, 2).at(0, 0, 6), tube(15, 14.1, 2).at(0, 0, 26), cyl(9.4, 3).at(0, 0, 52), cyl(6.6, 7).at(0, 0, 45), tube(3, 2, 1.4).rot('x', 90).at(0, .7, 57.6)]
    c = [rbox(22, 3, 30, 1.2).at(33, -4, 0), P([(26, 6), (26, 21), (28, 24), (38, 24), (40, 21), (40, 6), (37, 3.6), (29, 3.6)], 1.6, -7, 'a'), cyl(.9, 4, 'a', 10).at(30, -6.2, 24), cyl(.9, 4, 'a', 10).at(33, -6.2, 24), cyl(.9, 4, 'a', 10).at(36, -6.2, 24)]
    return d+c, [('t', [(27, -7.1, 14), (30, -7.1, 14.8), (33, -7.1, 13.8), (36, -7.1, 14.8), (39, -7.1, 14)])], dict(yaw=-14, pitch=18)
@art('anito')
def f():   # 두 세포막이 마주한 틈: 아래 손잡이가 위 표지를 잡아요
    o = [box(-34, -9, 0, 68, 18, 6), box(-34, -9, 38, 68, 18, 6)]; l = []
    for x in (-24, -8, 8, 24):
        o += [cyl(1.1, 8, n=12).at(x, -4, 6), ell(1.8, 1.8, 2.4, '', 12).at(x, -4, 14.4), lathe([(1.4, 0), (3.6, 2), (4, 5), (2.6, 5.4), (1.8, 3.4), (0, 3)], 18, 'a').at(x, -4, 17.6)]
        o += [cyl(1, 6, n=12).at(x, -4, 32), ell(2.7, 2.6, 4.4, '', 14).at(x, -4, 27.6)]
    for z in (1.5, 4.5, 39.5, 42.5): l += [cy(x, -9.05, z, 1.1, 't', 10) for x in np.arange(-32.4, 33, 3.24)]
    for x in (-24, -8, 8, 24): l += [L('t', (x, -9.05, 0), (x, -9.05, 6))]
    return o, l, dict(yaw=-18, pitch=14)
@art('veklury')
def f():   # 약을 가둔 기름막 방울, 반으로 자른 모습
    o = [lathe([(20, 0)]+[(20*cos(a), -20*sin(a)) for a in np.linspace(.12, pi/2, 9)], 44, '', 50), tube(20.4, 13, 1).at(0, 0, 0)]; l = []
    for i in range(26): a = 2*pi*i/26; o += [sph(1.75, '', 10, 7).at(18.4*cos(a), 18.4*sin(a), 1.6)]
    for i in range(20): a = 2*pi*i/20; o += [sph(1.6, '', 10, 7).at(13.2*cos(a), 13.2*sin(a), 1.6)]
    o += [rod((15.8*cos(a)-1*sin(a), 15.8*sin(a)+1*cos(a), 2), (15.8*cos(a)+1.6*sin(a), 15.8*sin(a)-1.6*cos(a), 2), .8, cls='a', n=8, rnd=True) for a in np.arange(9)*2*pi/9]
    o += [cyl(13, .4, n=36).at(0, 0, -.2)]+[ell(3, 1.3, 1.2, 'a', 10).rot('z', t).at(x, y, 1.4) for x, y, t in ((-4, 3, 20), (4, 4, 70), (0, -4, -20), (6, -3, 40), (-6, -3, 90))]
    return o, l, dict(yaw=0, pitch=40)
@art('inflam')
def f():   # 장 안쪽 벽의 융털과 내려오는 알약
    o = [box(-34, -12, -8, 68, 24, 8)]; l = []
    for i in range(6):
        for j in range(2):
            x = -28+i*11.2+j*4; h = 17+2.4*sin(i*2+j); w = 3.4; red = (i, j) in ((3, 0),); o.append(lathe([(w, 0), (w*.92, h*.6), (w*.84, h*.84), (w*.5, h*.97), (0, h)], 18, 'a' if red else '', 50).at(x, -6+j*11, 0))
    for i in range(9): l += [cy(-30+i*7.4, -12.05, -4, 2.2, 't', 14)]
    return o+at(ro(ro(pill(15, 7.4, 5, 'a'), 'y', 24), 'x', 40), 2, -2, 27), l, dict(yaw=-16, pitch=18)
# ===== 버텍스
def memb(x0, x1, z=0, y0=-9, d=18): return [box(x0, y0, z, x1-x0, d, 9)], [cy(x, y0-.05, z+k, 1.25, 't', 10) for x in np.arange(x0+1.8, x1-1, 3.2) for k in (1.5, 7.5)]+[L('t', (x-.4, y0-.05, z+2.8), (x-.4, y0-.05, z+6.2)) for x in np.arange(x0+1.8, x1-1, 3.2)]
@art('trikafta')
def f():   # 세포막의 문이 열려 소금이 나가요
    a, l = memb(-36, -11); b, k = memb(11, 36); o = a+b
    for i in range(8):
        t = pi/4*i+.2; x, y = 7.4*cos(t), 7.4*sin(t); o.append(rod((x*.92, y*.92, -4), (x*1.06, y*1.06, 14), 2.5, 2.5, n=14, rnd=True) if y > -5.5 else rod((x*.92, y*.92, -4), (x*1.06, y*1.06, 4), 2.5, 2.5, n=14, rnd=True))
    o += [sph(1.8, 'a', 14, 9).at(x, y, z) for x, y, z in ((0, -3, 7), (1.4, -2, 13), (-2, -2, 19), (5, -2, 22), (-7, -2, 24), (1, -2, 27))]
    o += [ell(5.4, 4, 5, '', 16).at(-7, 0, -9), ell(5.4, 4, 5, '', 16).at(7, 0, -9)]; return o, l+k, dict(yaw=-8, pitch=22)
@art('alyftrek')
def f():   # 하루 한 번, 일주일 치를 접은 포장
    o = []; l = []
    for s, ang in ((0, 0), (1, -58)):
        c = [box(0, 0, 0, 58, 26, 1)]
        if s == 0:
            for i in range(7): c += at(pill(5.4, 9, 2.6, 'a' if i == 2 else ''), 5+i*8, 7.4, 1) if False else [m.rot('z', 90).at(5+i*8, 7.6, 1) for m in pill(9, 5.2, 2.6, 'a' if i == 2 else '')]+[m.rot('z', 90).at(5+i*8, 18.6, 1) for m in pill(9, 5.2, 2.6, 'a' if i == 2 else '')]
            o += c; l += [L('t', (9+i*8, 2, 1.05), (9+i*8, 24, 1.05)) for i in range(6)]
        else:
            g = (c, [('t', [(6, y, -.05), (40-3*k, y, -.05)]) for k, y in enumerate((6, 10, 14))]+[cy(50, 0, 0, 0, 't', 2)]); p, q = rt(g, ('x', 112), at=(0, 27, 1)); o += p
            o_ = R('x', 112); l += [('t', [tuple(o_@arr(x, y, 1.05)+arr(0, 27, 1)) for x, y in z]) for z in (((8, 7), (8, 19), (30, 19), (30, 7), (8, 7)), ((36, 9), (50, 9)), ((36, 13), (50, 13)), ((36, 17), (46, 17)))]
    return o, [q for q in l if len(q[1]) > 1], dict(yaw=-24, pitch=28)
@art('kalydeco')
def f():   # 아기에게 먹이는 알갱이 봉지와 숟가락
    q = [(-10, 0), (-10, 26), (10, 26), (10, 4), (6, 0)]; s = P(q, 3, -1.5).rot('y', 138).at(-14, 0, 38); w = sm([(20, 0, 5.4), (28, 0, 7), (44, 0, 10), (54, 0, 11)]); o_ = R('y', 138)
    sp = [lathe([(0, 0), (6, .8), (10, 3.4), (11, 6), (10.4, 6), (9, 4), (0, 2)], 34).sc(1.35, 1, 1).at(8, 0, 0), sw(w, 1.6, '', 10)]; r = np.random.RandomState(2)
    g = [ell(10.6, 7.6, 3.2, '', 26).at(8, 0, 4)]+[sph(1, 'a', 8, 5).at(8+x*8.4, y*5.4, 7.2-2.2*(x*x+y*y)) for x, y in r.uniform(-.8, .8, (18, 2))]
    g += [sph(1, 'a', 8, 5).at(x, y, z) for x, y, z in ((2, 0, 16), (4.4, -1, 13.6), (.4, -2, 20), (6, 0, 17.6), (3.6, 1, 21), (7.4, -1, 12.4))]
    ln = [('t', [tuple(o_@arr(x, -1.55, z)+arr(-14, 0, 38)) for x, z in z2]) for z2 in (((-10, 23), (10, 23)), ((-6, 8), (6, 8)), ((-6, 11), (2, 11)))]
    return [s]+sp+g, ln, dict(yaw=-12, pitch=24)
@art('casgevy')
def f():   # 유전자 사슬 한 곳을 자르는 가위 단백질
    o = []; x = np.linspace(-42, 42, 130); g = lambda X: 0 if abs(X) > 2 else 1
    for ph in (0, 2.3):
        for a, b in ((-42, -2.2), (2.2, 42)): X = np.linspace(a, b, 62); o.append(sw([(t, 6.6*cos(t*.24+ph), 6.6*sin(t*.24+ph)+(-1.6 if t < 0 else 1.6)) for t in X], 1, '', 9))
    for t in np.arange(-40, 41, 3.3):
        if abs(t) > 2.6: d = -1.6 if t < 0 else 1.6; o.append(rod((t, 6.6*cos(t*.24), 6.6*sin(t*.24)+d), (t, 6.6*cos(t*.24+2.3), 6.6*sin(t*.24+2.3)+d), .5, n=6))
    o += [ell(9.6, 6, 8, '', 24).at(-3.4, 6, 13), ell(8, 6, 7, '', 24).at(7, 6, 12), ell(9, 6, 6.6, '', 24).at(2, 7, -13)]
    q = sm([(-9, -3, 17), (-3, -4, 11), (-10, -7.6, 7), (-14, -7.6, 1)]); return o+[sw(q, .8, 'a', 8), P([(-2, 9), (0, 3), (2, 9)], 1.4, -7.4, 'a')], [], dict(yaw=-10, pitch=12)
@art('journavx')
def f():   # 다리를 다쳐 깁스하고 목발을 짚는 때
    c = [rod((0, 0, 58), (0, 0, 50), 8, 7.4, n=26), lathe([(6.4, 14), (7.4, 26), (8.6, 42), (8.8, 50), (7.6, 50)], 30, '', 40), loft([(x, [(y*w, z0+h*(z+1)/2) for y, z in rrect(2, 2, .9)]) for x, w, h, z0 in ((-7, 5, 15, 1), (0, 6.6, 18, 0), (6, 6.4, 13, 0), (13, 6, 8.6, 0), (19, 5.4, 6.6, 0))], '', 40)]
    c += [ell(3 if i == 0 else 2, 1.5 if i == 0 else 1, 1.5 if i == 0 else 1.1, '', 12).at(21-i*.7, -3.4+i*2.1, 3.2) for i in range(5)]
    k = [rod((30, 0, 2), (31.6, 0, 26), 1, n=10), rod((31.4, 0, 24), (27, 0, 62), .9, n=10), rod((31.8, 0, 24), (37, 0, 62), .9, n=10), rod((25, 0, 63), (39, 0, 63), 2, n=14, rnd=True), rod((29.6, 0, 42), (34.6, 0, 42), 1.4, n=12), cyl(1.8, 2.6).at(30, 0, 0)]
    b = [('t', [(r*cos(t), r*sin(t), z+2*sin(t)) for t in np.linspace(0, 2*pi, 30)]) for r, z in ((7.2, 22), (7.95, 30), (8.6, 38), (9, 45))]
    return c+k+at(pill(8, 5, 3, 'a'), 12, -24, 0)+at(pill(8, 5, 3, 'a'), 24, -22, 0), b, dict(yaw=-14, pitch=14)
@art('palsonify')
def f():   # 뼈 안장에 앉은 뇌밑샘과 거기 생긴 혹
    pr = [(-32, -4), (-32, 12), (-22, 14), (-15, 11), (-10, 5), (-4, 2.6), (4, 2.6), (10, 6), (13, 14), (17, 16), (20, 11), (24, 3), (33, 0), (33, -4)]; o = [P(pr, 12, -3, cr=20)]
    o += [ell(10, 7.4, 6.6, '', 26).at(0, 0, 11), sph(5.4, 'a', 22, 14).at(-5, -7, 12.4), sw(sm([(1, 0, 17), (2, 0, 24), (0, 0, 32)]), 1.6, '', 12), lathe([(1.6, 31), (5, 35), (12, 39), (13.4, 42), (0, 43)], 34, '', 40)]
    return o+at(ro(pill(12, 7, 4), 'z', 16), 24, -18, -4), [cy(x, -3.05, z, .9, 't', 9) for x, z in ((-28, 1), (-25, 7), (-21, 1.4), (-16, 5), (-13, -.6), (-6, -1), (2, -.8), (10, 1.4), (15, 9), (16, 2), (22, .4))], dict(yaw=-16, pitch=14)
def bean(a=1): return [(a*x, a*z) for x, z in sm([(2, 20), (9, 18), (14, 9), (15, -3), (11, -15), (3, -20), (-4, -17), (-5, -10), (-1.6, -4), (-1.6, 3), (-5, 9), (-4.6, 16), (2, 20)], 72)[:-1]]
@art('pove')
def f():   # 신장 단면: 겉질의 거름망이 막히는 자리
    q = bean(); o = [P(q, 7, 0, cr=50), sw(sm([(-3, -1, -1), (-9, -1, -2), (-12, -1, -9), (-12.6, -1, -25)]), 1.7, '', 12), sw(sm([(-3, 0, 3), (-9, 0, 5), (-17, 0, 5)]), 1.6, 'a', 12), sw(sm([(-3, 1, 7), (-9, 1, 10), (-17, 1, 10)]), 2, '', 12)]
    l = [('', [(x*.88+.6, -.06, z*.9) for x, z in q+q[:1]])]; c = arr(1, 0)
    for a in (72, 38, 6, -26, -58): u = arr(cos(radians(a)), sin(radians(a))); s = arr(-u[1], u[0]); k = [5, 11.4]; e = [.5, 3.3]; b = arr(2.4, 11*sin(radians(a))*.72); p0 = b+u*1.6; r1 = 8.4 if abs(a) < 30 else 7.4; l.append(('t', [(x, -.07, z) for x, z in [p0, p0+u*r1+s*2.9, p0+u*(r1+1), p0+u*r1-s*2.9, p0]]))
    l += [('a', [(12.2*cos(a)*1.04+.5+1*cos(t), -.08, 17.2*sin(a)+1*sin(t)) for t in np.linspace(0, 2*pi, 10)]) for a in np.linspace(-1.05, 1.05, 8)]
    l.append(('t', [(-2, -.08, 8), (0, -.08, 4), (-1, -.08, 0), (0, -.08, -5), (-2, -.08, -9)])); return o, l, dict(yaw=-16, pitch=12)
@art('inax')
def f():   # 신장 속 거름망 하나: 실핏줄 뭉치와 반으로 가른 잔
    ou = [(2.6, -27), (2.6, -20), (7, -17.6), (13, -12), (17, -3), (17.4, 5), (15, 12), (11, 15)]; inn = [(1.4, -27), (1.4, -18.6), (6, -16), (11.6, -10.8), (15.2, -2.6), (15.6, 4.6), (13.6, 10.8), (10.4, 13.6)]; al = ou+inn[::-1]; m = len(al); n = 25
    v = [(max(r, .01)*cos(t), max(r, .01)*sin(t), z) for t in np.linspace(-.1, pi+.1, n) for r, z in al]; fa = [[j*m+i, (j+1)*m+i, (j+1)*m+(i+1) % m, j*m+(i+1) % m] for j in range(n-1) for i in range(m)]
    for i in range(7): fa += [[i, i+1, m-2-i, m-1-i], [(n-1)*m+w for w in (m-1-i, m-2-i, i+1, i)]]
    o = [M(v, fa, '', 40)]
    for k in range(5):
        a = k*2*pi/5+.3; p = [(1.4*cos(a), 1.4*sin(a), 14)]
        for j, (rr, z) in enumerate(((7, 11), (10, 4), (7.6, -4), (3, -8), (5, 0), (3.4, 8), (1.2, 14))): b = a+.6*sin(j*2.1+k); p.append((rr*cos(b), rr*sin(b)-1, z))
        o.append(sw(sm(p, 44), 2.2, 'a' if k == 3 else '', 10))
    return o+[sw(sm([(-1, 0, 13), (-5, 0, 21), (-18, 0, 25)]), 2.8, '', 12), sw(sm([(1, 0, 13), (5, 0, 20), (17, 0, 23)]), 1.9, '', 12)], [], dict(yaw=6, pitch=10)
@art('atumel')
def f():   # 두 신장 위에 얹힌 부신
    o = []
    for s in (-1, 1):
        k = P(bean(.86), 9, -4.5, cr=50).at(12, 0, 0); a = P([(9.6, 15), (12, 24), (16, 26.6), (21, 19), (25, 11), (20, 15), (15, 18), (11.6, 17)], 6, -3, 'a', 30); g = [k, a, sw(sm([(9, 0, 0), (6, 0, -8), (5, 0, -30)]), 1.1, '', 10), sw(sm([(9, 0, 4), (5, 0, 5), (0, 0, 6)]), 1.4, '', 10)]
        o += [m if s > 0 else m.sc(-1, 1, 1) for m in g]
    return o+[cyl(2.4, 62, n=16).at(-2.4, 1, -31), cyl(2.7, 62, n=16).at(2.8, 2, -31)], [], dict(yaw=0, pitch=8)
@art('vx017')
def f():   # 줄기세포를 인슐린 세포 덩어리로 키우는 병
    g = [lathe([(14, 0), (16, 2), (16, 26), (12, 32), (10, 33), (10, 38)], 40), cyl(11.4, 5).at(0, 0, 38)]
    l = [cz(0, 0, 22, 16.05), cz(0, 0, 30, 13.7)]; r = np.random.RandomState(3); o = []
    for s in (-1, 1): o += [rod((s*11, -3, 27), (s*20, -3, 36), 3, n=16), rod((s*20, -3, 36), (s*22.4, -3, 38.4), 3.7, n=16)]
    for x, z in ((-8, 7), (-2, 14), (6, 8), (9, 16), (-10, 17), (1, 5)): y = -(16.1**2-x*x)**.5; l += [cy(x+dx, y, z+dz, 1.25, 'a', 12) for dx, dz in ((0, 1.3), (1.2, -.6), (-1.2, -.6))]
    c = arr(38, -6, 9)
    for i in range(26): t = i*2.4; h = 1-2*(i+.5)/26; o.append(sph(2.5, 'a' if i % 4 == 1 else '', 12, 8).at(*(c+7*arr((1-h*h)**.5*cos(t), (1-h*h)**.5*sin(t), h))))
    return g+o, l, dict(yaw=0, pitch=16)
@art('vx670')
def f():   # 층층이 잘라 본 근육 다발
    o = [cyl(14, 26, n=40, ax='x').at(-44, 0, 0), lathe([(3, 0), (3.4, 10), (8, 20), (12.6, 28), (14, 34)], 30, '', 50, 'x').at(-78, 0, 0)]
    for i, (y, z) in enumerate([(0, 0)]+[(8.6*cos(a), 8.6*sin(a)) for a in np.arange(6)*pi/3+.3]):
        ln = 18+(i*7) % 11; o.append(cyl(4.1, ln, n=22, ax='x').at(-18, y, z))
        if i in (0, 5, 6, 1): o += [cyl(1.15, 8+3*((i+j) % 3), 'a' if i == 0 else '', 10, 'x').at(-18+ln, y+2.1*cos(b), z+2.1*sin(b)) for j, b in enumerate(np.arange(4)*pi/2+.4)]
    l = [('t', ringx(x, 14.05)) for x in (-38, -30, -22)]; return o, l, dict(yaw=34, pitch=16)
MAP = {'AMGN': {'레파타': 'r20_repatha', '이베니티': 'r20_evenity', '프롤리아 · 엑스지바': 'r20_prolia', '엔브렐 · 오테즐라': 'r20_enbrel', '테즈파이어': 'r20_tezspire', '테페자': 'r20_tepezza', '업리즈나': 'r20_uplizna', '크리스텍사': 'r20_krystexxa', '블린사이토': 'r20_blincyto', '엔플레이트 · 아라네스프 · 뉴라스타': 'r20_nplate', '임델트라': 'r20_imdelltra', '벡티빅스 · 키프롤리스 · 루마크라스': 'r20_vectibix', '파브블루와 바이오시밀러': 'r20_pavblu', '마리타이드': 'r20_maritide'},
  'GILD': {'빅타비': 'r20_biktarvy', '젠보야 · 오데프시 · 심투자': 'r20_genvoya', '빅슬렌보': 'r20_bixlenvo', '데스코비': 'r20_descovy', '예즈투고': 'r20_yeztugo', '베믈리디': 'r20_vemlidy', '앱클루사': 'r20_epclusa', '리브델지': 'r20_livdelzi', '헵클루덱스': 'r20_hepcludex', '트로델비': 'r20_trodelvy', '예스카타 · 테카투스': 'r20_yescarta', '아니토셀': 'r20_anito', '베클루리 · 암비솜': 'r20_veklury', '먹는 염증약 후보들': 'r20_inflam'},
  'VRTX': {'트리카프타': 'r20_trikafta', '알리프트렉': 'r20_alyftrek', '칼리데코 · 오캄비 · 심데코': 'r20_kalydeco', '카스게비': 'r20_casgevy', '저나벡스': 'r20_journavx', '팔손시파이': 'r20_palsonify', '포베타시셉트': 'r20_pove', '이낙사플린 · VX-407': 'r20_inax', '아투멜난트': 'r20_atumel', 'VX-017 췌도 세포': 'r20_vx017', 'VX-670': 'r20_vx670'}}
