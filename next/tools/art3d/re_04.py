"""월마트 · 코스트코 · 홈디포 · 나이키"""
from hlr import *
from famous import limb, wheel, car, pane
from chips import L, rect, fr, sd
A = {}
P = lambda pts, w, y=0, cls='', cr=28: ext(pts, w, cls, cr).rot('x', 90).at(0, y+w)     # xz 옆모습을 y 로 밀어내기
cf = lambda x, y, z, r, c='t', a=0, b=2*pi, n=25: (c, [(x+r*cos(t), y, z+r*sin(t)) for t in np.linspace(a, b, n)])
ct = lambda x, y, z, r, c='t', a=0, b=2*pi, n=25: (c, [(x+r*cos(t), y+r*sin(t), z) for t in np.linspace(a, b, n)])
def pipe(pts, r=1, cls=''):
    o = [limb(a, b, r, r) for a, b in zip(pts, pts[1:])]
    for m in o: m.cls = cls
    return o
def crv(xs, ys):
    """꺾이지 않고 이어지는 곡선 (단조 3차)"""
    xs, ys = np.array(xs, float), np.array(ys, float); h = np.diff(xs); d = np.diff(ys)/h; m = np.zeros(len(xs)); m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(d)): m[i] = 0 if d[i-1]*d[i] <= 0 else 2*d[i-1]*d[i]/(d[i-1]+d[i])
    def f(x):
        x = min(max(x, xs[0]), xs[-1]); i = min(np.searchsorted(xs, x, 'right')-1, len(h)-1); t = (x-xs[i])/h[i]
        return (2*t**3-3*t*t+1)*ys[i]+(t**3-2*t*t+t)*h[i]*m[i]+(-2*t**3+3*t*t)*ys[i+1]+(t**3-t*t)*h[i]*m[i+1]
    return f
def man(x, y, z=0, s=1, cls='', arm=((3.6,-5,10),(-3.6,-5,10)), turn=0):
    """서 있는 사람 (키 18)"""
    o = [lathe([(0,0),(1.2,.4),(1.6,1.8),(1.2,3.2),(0,3.6)],16).at(0,0,14.8), limb((0,0,8),(0,0,14.4),2,2.5,cls)]+[limb((k*1.1,0,8),(k*1.4,0,0),1.2,.8) for k in (-1,1)]
    o += [limb((k*2.6,0,13.6),a,.8,.6) for k, a in zip((1,-1), arm)]
    for m in o: m.v = m.v*s
    return [m.rot('z', turn).at(x, y, z) for m in o]

# ======================================================================= 나이키: 신발 틀
# 뒤꿈치 x=0, 앞코 x=100, 보이는 바깥 옆이 -y. 1 = 약 3mm.
# 실제 신발처럼 만들어요: 밑창은 발바닥 모양 고리를 층층이 쌓고(Sole), 갑피는 밑창 둘레에서 발목 구멍 · 끈 구멍 가장자리까지 천을 씌워요(Shoe).
import re
_b = crv([0,12,40,56,74,88,100], [13.6,14.2,12.6,14.8,18,17.6,14]); _c = crv([0,40,70,100], [0,0,.6,4.4])
def hw(x, x0=0, x1=100):
    e = 1.
    if x < x0+14: e = max(0, 1-((x0+14-x)/14)**2)**.5
    if x > x1-23: e = min(e, max(0, 1-((x-x1+23)/23)**2.6)**.5)
    return _b(x)*e
NU = 44; US = (1-np.cos(np.linspace(0, pi, NU+1)))/2*.8+np.linspace(0, 1, NU+1)*.2; US = US*US*(3-2*US)*.35+US*.65
def outl(x0=0, x1=100, us=US):
    """발바닥 모양: 뒤꿈치 가운데에서 바깥 옆을 지나 앞코 가운데까지. 점, 바깥 방향"""
    X = x0+(x1-x0)*np.array(us); p = np.array([(x, _c(x)-hw(x, x0, x1)) for x in X]); t = np.gradient(p, axis=0); t[0], t[-1] = (0,-1), (0,1); t /= np.linalg.norm(t, axis=1)[:,None]
    return p, np.stack([t[:,1], -t[:,0]], 1)
def ringm(near, far, cls='', cr=40, caps=(1,1)):
    """near, far: [층][점] 좌우 점들. 층층이 잇고 위아래를 막아요"""
    n = near.shape[1]; rings = [np.concatenate([a, b[1:-1][::-1]]) for a, b in zip(near, far)]; m = len(rings[0]); v = np.concatenate(rings); f = []
    for i in range(len(rings)-1): f += [[i*m+k, i*m+(k+1)%m, (i+1)*m+(k+1)%m, (i+1)*m+k] for k in range(m)]
    for i, up_, ok in ((0, 0, caps[0]), (len(rings)-1, 1, caps[1])):
        if not ok: continue
        for k in range(n-1):
            q = [k, k+1, (m-k-1)%m, (m-k)%m]; q = [a for j, a in enumerate(q) if a not in q[:j]]; q = [i*m+a for a in q]; f.append(q if up_ else q[::-1])
    return M(v, f, cls, cr)
ROUND = ((0,-1.8),(.1,-.5),(.3,.4),(.55,.7),(.8,.3),(.95,-.3),(1,-1)); FLATW = ((0,-.5),(.05,0),(.5,0),(.95,0),(1,-.5))
def giso(A, V, sd_, c='', o=.16):
    """격자 겉면 A 에서 값 V 가 0 인 곳을 따라 그은 선"""
    S_ = []; sg = 1 if sd_ < 0 else -1
    for i in range(A.shape[0]-1):
        for k in range(A.shape[1]-1):
            q = [(i,k),(i,k+1),(i+1,k+1),(i+1,k)]; h = []
            for a, b in zip(q, q[1:]+q[:1]):
                if (V[a] > 0) != (V[b] > 0): t = V[a]/(V[a]-V[b]); h.append(A[a]*(1-t)+A[b]*t)
            if len(h) == 2: nn = np.cross(A[i,k+1]-A[i,k], A[i+1,k]-A[i,k]); nn = nn/(np.linalg.norm(nn)+1e-9)*sg; S_.append((c, [tuple(h[0]+nn*o), tuple(h[1]+nn*o)]))
    return S_
def sil(A, B, yaw, pitch, c='', o=.4):
    """매끈한 겉면의 윤곽선 (가까운 쪽 A, 먼 쪽 B)"""
    a, e = radians(yaw), radians(pitch); fw = np.array([-sin(a)*cos(e), cos(a)*cos(e), -sin(e)]); out = []
    Ns = [np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0))*sg for G, sg in ((A, 1), (B, -1))]
    for n in Ns: n /= np.linalg.norm(n, axis=2)[:,:,None]+1e-9
    for k in (0, -1): Ns[0][:,k] = Ns[1][:,k] = Ns[0][:,k]+Ns[1][:,k]     # 앞뒤 가운데 선에서 양쪽이 이어지게
    for G, n, sg in zip((A, B), Ns, (1, -1)): out += giso(G, n@fw, -sg, c, o)
    return out
def shot(forms, parts, yaw, pitch, lines=()):
    """forms: 신발 몸통과 밑창 (또는 (몸통, 올릴 높이)). 윤곽선을 매끈하게 더해 그려요"""
    P_, L_ = list(parts), list(lines)
    for q in forms:
        f, z = q if isinstance(q, tuple) else (q, 0); m = f.m.cp().at(z=z); P_.append(m); n = 14 if isinstance(f, Shoe) else len(f.N); L_ += mv(sil(f.N[:n], f.Fa[:n], yaw, pitch, f.c, .4 if n == 14 else .06), z=z)
        if isinstance(f, Shoe): m.cls = 'x'; L_ += mv([f.lip('t')]+[(f.c, [tuple(q+(0,0,.1)) for q in list(f.T)+list(f.Fa[13][::-1])])], z=z)
    s = render(P_, yaw=yaw, pitch=pitch, lines=L_); i = s.find('<path class="x"'); s = s if i < 0 else s[:i]+s[s.index('/>', i)+2:]
    def keep(m): q = np.array([[float(v) for v in p.split()] for p in m[0][1:].split('L')]); return m[0] if np.linalg.norm(np.diff(q, axis=0), axis=1).sum() > .75 else ''     # 점처럼 남은 부스러기는 지워요
    return re.sub(r'M[^M"]+', keep, s)
class Sole:
    """밑창 한 겹. zb, zt: x 에 따른 아랫면, 윗면 높이. prof: (높이 비율, 바깥으로 나온 정도), grow: x 에 따라 더 넓히기"""
    def __init__(s, zb, zt, prof=ROUND, x0=0, x1=100, cls='', grow=0, tail=0, cr=40):
        s.p, s.n = outl(x0, x1); s.zb, s.zt, s.prof = zb, zt, prof; s.g = grow if callable(grow) else (lambda x: grow); s.pf = crv(*zip(*prof)); s.tail, s.c = tail, cls
        s.N, s.Fa = [np.array([[s.at(i, f, sd_) for i in range(NU+1)] for f, _ in prof]) for sd_ in (-1, 1)]; s.m = ringm(s.N, s.Fa, cls, cr)
    def at(s, i, f, side=-1, o=0):
        (x, y), (a, b) = s.p[i], s.n[i]; k = s.pf(f)+s.g(x)+o; q = (x+a*k-s.tail*f*f*np.exp(-x/9), y+b*k); return (q[0], q[1] if side < 0 else 2*_c(x)-q[1], s.zb(x)+(s.zt(x)-s.zb(x))*f)
    def pt(s, x, f, side=-1, o=.15):
        i = min(max(np.searchsorted(s.p[:,0], x), 1), NU); t = min(1, max(0, (x-s.p[i-1,0])/(s.p[i,0]-s.p[i-1,0]+1e-9))); return tuple(np.array(s.at(i-1, f, side, o))*(1-t)+np.array(s.at(i, f, side, o))*t)
    def ring(s, f, c='t', x0=0, x1=0):
        """옆면을 따라 한 바퀴. f 는 높이 비율이나 x 의 함수. x0: 가까운 쪽 시작, x1: 먼 쪽 끝"""
        g = f if callable(f) else (lambda x: f); return (c, [s.at(i, g(s.p[i,0]), -1, .15) for i in range(NU+1) if s.p[i,0] >= x0]+[s.at(i, g(s.p[i,0]), 1, .15) for i in range(NU, -1, -1) if s.p[i,0] >= x1])
    def ln(s, pts, c='t', n=10, side=-1):
        q = [pts[0]]
        for a, b in zip(pts, pts[1:]): q += [(a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t) for t in np.linspace(0, 1, n)[1:]]
        return (c, [s.pt(x, f, side) for x, f in q])
def pch(k, V):
    f = [crv(k, v) for v in np.array(V, float).T]; return lambda s: np.array([g(s) for g in f])
def sweep(pts, w, h, cls='', nrm=None, n=8, taper=0):
    """납작한 끈: 점들을 따라 타원 단면(w: 폭, h: 두께)을 끌어요"""
    p = np.array(pts, float); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:,None]; v = []
    for i, (q, d) in enumerate(zip(p, t)):
        u = np.array(nrm if nrm is not None else (0,0,1), float); a = np.cross(u, d); a /= np.linalg.norm(a)+1e-9; u = np.cross(d, a); v += [tuple(q+a*w*cos(k)+u*h*sin(k)) for k in np.linspace(0, 2*pi, n+1)[:-1]]
    f = [[i*n+k, i*n+(k+1)%n, (i+1)*n+(k+1)%n, (i+1)*n+k] for i in range(len(p)-1) for k in range(n)]+[list(range(n))[::-1], [(len(p)-1)*n+k for k in range(n)]]
    return M(v, f, cls, 60)
class Shoe:
    """갑피. z0(x): 밑창과 만나는 높이. rows: 뒤꿈치 가운데 → 발목 → 첫 끈 구멍 → 끈 구멍 앞 끝 → 앞쪽 가운데 순서로
    (x, 바깥 폭 y, z, 아래 밑창 x, 아래에서 솟는 높이, 아래에서 나오는 정도, 위로 들어올 때 (dx, dy, dz)). ie: 첫 끈 구멍 줄 번호, ic: 끈 구멍 앞 모서리 줄 번호"""
    def __init__(s, z0, rows, ie=5, ic=8, th=1., inset=1.2, deep=13, x0=0, x1=100, cls=''):
        r = np.array(rows, float); s.z0, s.ie, s.ic = z0, ie, ic; d = np.r_[0, np.cumsum([max(2.5, np.hypot((a[0]-b[0])*.5+(a[3]-b[3])*.5, (a[1]-b[1])*.6+(a[2]-b[2])*.3)) for a, b in zip(r, r[1:])])]; s.k = d/d[-1]
        f = pch(s.k, r); s.f = f; s.op = pch(np.arange(NU*4+1), np.c_[outl(x0, x1, np.linspace(0,1,NU*4+1)**1.0)]); ss = np.unique(np.r_[np.linspace(0, 1, 57), s.k]); s.ss = ss; s.x0, s.x1 = x0, x1
        ts = np.array([0,.04,.1,.17,.25,.34,.43,.52,.61,.7,.78,.86,.93,1.]); C = np.array([f(u) for u in ss]); T = np.c_[C[:,0], -C[:,1], C[:,2]]; ct_ = np.array([_c(x) for x in C[:,0]]); cs = []     # y 는 가운데 선에서 잰 값
        tg = np.gradient(T[:,:2], axis=0); tg[0], tg[-1] = (0,-1), (0,1); tg /= np.linalg.norm(tg, axis=1)[:,None]; inn = np.stack([-tg[:,1], tg[:,0]], 1)
        G = []
        for c, t in zip(C, T):
            p, n = s.plan(c[3]); n = np.array([n[0], n[1], 0]); B = np.array([p[0], p[1]-_c(p[0]), z0(p[0])-.6])-n*inset; cs.append([((1-a)**3+3*a*(1-a)**2)*_c(p[0])+(3*a*a*(1-a)+a**3)*_c(t[0]) for a in ts]); P1 = B+n*c[5]+(0,0,c[4]); P2 = t+(c[6], -c[7], c[8]); G.append([(1-a)**3*B+3*a*(1-a)**2*P1+3*a*a*(1-a)*P2+a**3*t for a in ts])
        G = np.array(G).transpose(1,0,2); se = s.k[ie]; L = []
        for q, h in ((.45,.4),(1.2,.35),(1.9,-.3),(2.3,-1)):
            w = np.array([th if u <= se else max(.55, th-(u-se)*9*th) for u in ss]); dp = np.array([deep if u <= se else max(1.2, deep-(u-se)*60) for u in ss]); L.append(np.c_[T[:,0]+inn[:,0]*q*w, T[:,1]+inn[:,1]*q*w, T[:,2]+(h*w if h > -1 else -dp)])
        near = np.concatenate([G, np.array(L)]); near[:,0,1] = near[:,-1,1] = 0; far = near*(1,-1,1); cc = np.concatenate([np.array(cs).T, np.tile(ct_, (len(L), 1))]); near[:,:,1] += cc; far[:,:,1] += cc
        s.T, s.G, s.N, s.Fa = near[13], near[:14], near, far; s.c = cls; s.m = ringm(near, far, cls, 58)
        s.tri = np.array([t for i in range(13) for k in range(len(ss)-1) for t in ((near[i,k],near[i,k+1],near[i+1,k+1]),(near[i,k],near[i+1,k+1],near[i+1,k]))]); s.nT = len(ss)
    def plan(s, x):
        i = np.linspace(0, 1, NU*4+1); u = (x-s.x0)/(s.x1-s.x0)*NU*4; v = s.op(u); n = v[2:]/(np.linalg.norm(v[2:])+1e-9); return v[:2], n
    def rim(s, u, side=-1):
        """구멍 가장자리 위의 점 (u: 0 뒤꿈치 ~ 1 앞)"""
        A = (s.N if side < 0 else s.Fa)[13]; return np.array([np.interp(u, s.ss, A[:,j]) for j in range(3)])
    def grid(s, u, t, side=-1, o=.15):
        A = (s.N if side < 0 else s.Fa)[:14]; ts = np.linspace(0, 1, 14); q = np.array([[np.interp(u, s.ss, a[:,j]) for j in range(3)] for a in A]); return np.array([np.interp(t, ts, q[:,j]) for j in range(3)])
    def pt(s, x, z, side=-1, o=.16):
        """옆에서 본 (x, z) 자리를 갑피 겉면에 붙여요"""
        a, b, c = s.tri[:,0], s.tri[:,1], s.tri[:,2]; den = (b[:,2]-c[:,2])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,2]-c[:,2]); ok = abs(den) > 1e-9; den = np.where(ok, den, 1); u = ((b[:,2]-c[:,2])*(x-c[:,0])+(c[:,0]-b[:,0])*(z-c[:,2]))/den; v = ((c[:,2]-a[:,2])*(x-c[:,0])+(a[:,0]-c[:,0])*(z-c[:,2]))/den; w = 1-u-v; hit = ok&(u>-1e-6)&(v>-1e-6)&(w>-1e-6)
        if hit.any(): y = (u*a[:,1]+v*b[:,1]+w*c[:,1])[hit].min()
        else: g = s.N[:14].reshape(-1,3); q = g[((g[:,0]-x)**2+(g[:,2]-z)**2).argmin()]; x, y, z = q
        y -= o; return (x, y if side < 0 else 2*_c(x)-y, z)
    def ln(s, pts, c='', n=9, sm=True, side=-1):
        if sm and len(pts) > 2:
            t = np.linspace(0, len(pts)-1, (len(pts)-1)*n+1); d = np.r_[0, np.cumsum([np.hypot(a[0]-b[0], a[1]-b[1]) for a, b in zip(pts, pts[1:])])]; P_ = np.array(pts, float); m = np.gradient(P_, d, axis=0, edge_order=1); q = []
            for i in range(len(pts)-1):
                h = d[i+1]-d[i]
                for u in np.linspace(0, 1, n+1)[(i>0):]: q.append((2*u**3-3*u*u+1)*P_[i]+(u**3-2*u*u+u)*h*m[i]+(-2*u**3+3*u*u)*P_[i+1]+(u**3-u*u)*h*m[i+1])
        else: q = [pts[0]]+[(a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t) for a, b in zip(pts, pts[1:]) for t in np.linspace(0, 1, n)[1:]]
        return (c, [s.pt(*u, side=side) for u in q])
    def iso(s, g, c='', o=.16, sides=(-1,1)):
        """겉면에서 g(x, y, z)=0 인 곳을 따라 그은 선 (앞코 덮개, 옆 띠처럼 앞을 넘어가는 선). y 는 중심선에서 잰 값"""
        o_ = []
        for sd_ in sides: A = (s.N if sd_ < 0 else s.Fa)[:14]; o_ += giso(A, np.array([[g(p[0], p[1]-_c(p[0]), p[2]) for p in r] for r in A]), sd_, c, o)
        return o_
    def band(s, t, c='t', x0=0, x1=0):
        """밑창에서 t 만큼 위로 올라간 띠를 한 바퀴"""
        f = t if callable(t) else (lambda x: t); out = []
        for sd_ in (-1, 1):
            q = []
            for i, u in enumerate(s.ss):
                p = s.grid(u, f(s.f(u)[3]), sd_); b = s.f(u)[3]
                if b >= (x0 if sd_ < 0 else x1): _, n = s.plan(b); q.append((p[0]+n[0]*.2, p[1]+n[1]*.2*(1 if sd_ < 0 else -1), p[2]+.1))
            out.append(q)
        return (c, out[0]+out[1][::-1])
    def stay(s, d=2.2, c='t', u1=1, u0=None):
        """끈 구멍 가장자리에서 d 만큼 바깥 재봉선 (양쪽)"""
        o = []
        for sd_ in (-1, 1):
            q = []
            for u in np.linspace(u0 or s.k[s.ie], u1, 26):
                a, b = s.grid(u, 1, sd_), s.grid(u, .7, sd_); v = (b-a)/np.linalg.norm(b-a); q.append(tuple(a+v*d+(0,0,.25)+np.array([0,sd_*.12,0])))
            o.append(q)
        return (c, o[0]+o[1][::-1])
    def lip(s, c=''):
        A, B = s.N[14], s.Fa[14]; n = [i for i, u in enumerate(s.ss)]; return (c, [tuple(A[i]+(0,0,.12)) for i in n]+[tuple(B[i]+(0,0,.12)) for i in n[::-1]])
    def ax(s, u): a, b = s.rim(u), s.rim(u, 1); return (a+b)/2, abs(a[1]-b[1])/2
    def tongue(s, up=6, lean=None, t=1.4, cr=1.1, cls='', w=1.18):
        """혀: 끈 밑에 붙어 있다가 발목 앞에서 살짝만 올라와요"""
        ke = s.k[s.ie]; U = np.linspace(s.k[s.ic]+.0, ke, 9); secs = []; C = [(s.ax(u)) for u in U]; a, b = C[-3][0], C[-1][0]; d = (b-a)/np.linalg.norm(b-a); d = d if lean is None else np.array([-cos(radians(lean)), 0, sin(radians(lean))]); e = C[-1][1]
        rows = [(c, max(.6, h-.35), -.5) for c, h in C]+[(b+d*up*k, e*(1+(w-1)*q), -.5+.5*min(1, k*2)) for k, q in ((.25,.5),(.55,.9),(.8,1),(.93,.93),(1,.75))]
        v = []; n = 13
        for i, (c, h, dz) in enumerate(rows):
            dd = d if i >= 8 else (rows[min(i+1, len(rows)-1)][0]-rows[max(i-1, 0)][0]); dd = dd/np.linalg.norm(dd); nn = np.array([dd[2], 0, -dd[0]]); nn = nn if nn[2] > 0 or i >= 8 else -nn
            for side in (1, 0):
                for q in (np.linspace(-1, 1, n) if side else np.linspace(1, -1, n)): v.append(tuple(c+(0, q*h, dz)+nn*(cr*(1-q*q)-(0 if side else t))))
        m = 2*n; f = [[i*m+k, i*m+(k+1)%m, (i+1)*m+(k+1)%m, (i+1)*m+k] for i in range(len(rows)-1) for k in range(m)]+[[k, k+1, m-2-k, m-1-k] for k in range(n-1)]+[[(len(rows)-1)*m+a for a in (k, k+1, m-2-k, m-1-k)] for k in range(n-1)]
        return [M(v, f, cls, 62)]
    def lace(s, n=6, w=.95, h=.5, a=.06, b=.88, out=1.8, cr=1.5, cls='', cross=False):
        """끈 구멍 n 줄. cross: 엇갈려 묶기"""
        k0, k1 = s.k[s.ie], s.k[s.ic]; U = k0+(k1-k0)*np.linspace(a, b, n); o = []
        def hole(u, sd_): p, q = s.grid(u, 1, sd_), s.grid(u, .7, sd_); v = (q-p)/np.linalg.norm(q-p); return p+v*out, p
        def strap(u, v):
            A, Ar = hole(u, -1); B, Br = hole(v, 1); m = (Ar+Br)/2+(0,0,cr); P_ = np.array([A-(0,0,.1), Ar+(0,0,.55), (Ar+m)/2+(0,0,.42), m, (Br+m)/2+(0,0,.42), Br+(0,0,.55), B-(0,0,.1)]); g = pch(range(7), P_); return sweep([g(x) for x in np.linspace(0, 6, 17)], w, h, cls)
        for i in range(n):
            if cross and i < n-1: o += [strap(U[i], U[i+1]), strap(U[i+1], U[i])]
            elif not cross: o.append(strap(U[i], U[i]))
        if cross: o.append(strap(U[-1], U[-1]))
        return o
    def bow(s, at=.05, r=9, cls='', w=.7):
        """나비 매듭"""
        c, h = s.ax(s.k[s.ie]+(s.k[s.ic]-s.k[s.ie])*at); c = c+(0,0,2.4); o = [lathe([(0,-1.1),(1.2,-.7),(1.5,0),(1.2,.7),(0,1.1)],14,cls,60).at(*c)]
        for sd_ in (-1, 1):
            lp = [(0,0,0),(r*.15,sd_*r*.45,r*.16),(r*.3,sd_*r*.9,r*.04),(r*.5,sd_*r*1.02,-r*.2),(r*.52,sd_*r*.7,-r*.16),(r*.28,sd_*r*.3,.0),(0,0,-.2)]; g = pch(range(7), lp); o.append(sweep([c+g(x) for x in np.linspace(0,6,28)], w, .45, cls))
            tl = [(0,0,0),(-r*.02,sd_*r*.4,-r*.02),(r*.06,sd_*r*.72,-r*.3),(r*.16,sd_*r*.86,-r*.62)]; g = pch(range(4), tl); o.append(sweep([c+g(x) for x in np.linspace(0,3,14)], w*.8, .4, cls))
        return o
K = lambda v: (lambda x: v)
up = lambda f, d: (lambda x: f(x)+d)
def mv(ls, x=0, y=0, z=0, r=None):
    """선들을 통째로 옮겨요 (r: 돌리기 행렬)"""
    return [(c, [tuple((r@np.array(q, float) if r is not None else np.array(q, float))+(x, y, z)) for q in p]) for c, p in ls]
# --- 몸통 틀 세 가지: 러닝화(낮은 뒤꿈치, 비스듬한 타원 구멍, 둥글고 낮은 앞코) / 코트화(납작한 고무 컵 밑창, 통통한 앞코) / 발목 높은 신발
def last_run(z=0, heel=0, toe=0, w=1., tab=0, ank=0):
    """z: 밑창이 두꺼워진 만큼 통째로 올리기, tab: 뒤꿈치 위 손잡이, ank: 복숭아뼈 자리 깊이"""
    r = [(2.2-tab,0,36.5+heel,0,8,1.0,2.4,0,-9),(4.6-tab*.6,5,35.6+heel,2,8,1,1.6,1,-8.6),(11,8.4,30.6+heel*.4-ank,10,8,1.6,0,2.4,-7),(19,9.4,27.4-ank,20,7,1.8,0,3.4,-6),(27,8.8,29.2-ank*.6,30,7,1.8,0,4,-6),(33.5,6.2,35,40,8,1.4,1,6,-6.4),(43,5,31.2,52,7,1,1.6,8,-5),(53,4.6,27.2,66,6.6,1,3,9,-3.2),(62,4,23.8,83,7.2+toe*.5,1.2,8,9,-1.4+toe*.3),(65,2.2,22.9,94,8.6+toe*.7,1.6,15,6,-1.2+toe*.4),(65.8,0,22.7,100,9.2+toe*.8,1.8,18,0,-1.2+toe*.5)]
    return [(a,b*w,c+z,*q) for a,b,c,*q in r]
def last_court(z=0, toe=0, w=1.):
    r = [(2.6,0,36,0,11,.8,-.4,0,-9),(5.6,6,35.6,2.6,11,.8,-.4,1,-9),(12.6,9.6,33,10,10,1,0,1.6,-8),(20,10.2,30.6,20,9,1.2,0,2.4,-7),(28,9.4,32.6,30,9,1.2,0,3.4,-7),(34.5,6.8,38,40,9,1,1,5.4,-7),(43.5,5.6,33.4,52,8.6,1,1.6,8,-5),(53,5.2,28.2,66,8,1,3,9.4,-3),(61,4.6,24.8,82,9.6+toe,1.2,9,10,-.2),(64,2.6,23.9,93,10.8+toe,1.6,16,7,.2),(64.8,0,23.7,100,11.2+toe,1.8,20,0,.2)]
    return [(a,b*w,c+z,*q) for a,b,c,*q in r]
def drop(h, f, toe=7, hb=2.5, x=62):
    """달리기 밑창: 뒤 두께 h, 앞 두께 f, toe: 앞코 들림, hb: 뒤꿈치 깎임"""
    return crv([0,7,18,x,82,100], [hb,hb*.25,0,0,toe*.28,toe]), crv([0,8,34,62,82,100], [h+1.4,h+.6,h*.72+f*.28,f,f+toe*.2,f*.86+toe*.72])
def lugs(S, xs, h=1.3, w=3.6, cls=''): return [box(x, S.pt(x+w/2,0)[1]+.5, S.zb(x+w/2)-h, w, 26, h+.5, cls) for x in xs]
def last_race(z=0, heel=0, w=.97):
    """대회화: 얇고 낮은 양말 같은 갑피, 날렵한 앞코"""
    r = [(1.4,0,35+heel,0,7,.4,3.6,0,-9),(4,4.6,34.2+heel,2,7,.5,2.6,1,-8.6),(11,7.8,29.6,10,7,1.2,0,2.2,-7),(19,8.6,27,20,7,1.4,0,3,-6),(27,8,29,30,7,1.4,0,4,-6),(33,5.4,34.6,40,8,1,1,6,-6.4),(43,4.2,30,52,6.6,.7,1.6,8,-5),(53,3.8,25.4,66,5.4,.7,3,8.6,-3.6),(62,3.2,21.9,83,6,.9,8,8.4,-1.8),(65,1.8,21.2,94,7,1.2,14,5.6,-1.6),(65.6,0,21,100,7.4,1.4,17,0,-1.6)]
    return [(a,b*w,c+z,*q) for a,b,c,*q in r]
def last_high(z=0, h=0, toe=0, w=1., front=0):
    """발목 높은 신발. h: 목 높이 더하기, front: 목 앞쪽 끝을 뒤로"""
    r = [(4,0,58+h,0,15,.6,.6,0,-17),(6.6,6,58+h,2.6,15,.6,.6,.6,-17),(14,9.4,55.6+h,10,14,.8,-.4,.6,-16),(22,9.6,55.4+h,20,13,1,-.6,1,-15),(30.6-front,8.6,58+h,30,13,1,0,2,-15),(36-front,6.6,60.6+h,38,14,1,1,4,-14),(39.4-front*.7,6.2,50+h*.7,46,12,1,1.4,5.6,-10),(45,5.8,40.4+h*.2,55,10,1,2,8,-7),(53.4,5.4,31.6,67,8.4,1,4,9.4,-4),(61,4.7,25.6,82,9.6+toe,1.2,9,10,-.4),(64,2.6,24.6,93,10.6+toe,1.6,16,7,0),(64.8,0,24.4,100,11+toe,1.8,20,0,0)]
    return [(a,b*w,c+z,*q) for a,b,c,*q in r]
hole = lambda U, x, y, r=.75, c='t': (c, [tuple(U_top(U, x+r*cos(t), y+r*sin(t))) for t in np.linspace(0, 2*pi, 9)])
def U_top(U, x, y):
    """앞코 위 (x, 중심선에서 y) 의 겉면"""
    A = (U.N if y <= 0 else U.Fa)[:14].reshape(-1,3); d = (A[:,0]-x)**2+(A[:,1]-_c(x)-y)**2-1e-3*A[:,2]; i = np.argsort(d)[:4]; w = 1/(d[i]-d[i].min()+.3); return (x, _c(x)+y, float((A[i,2]*w).sum()/w.sum())+.25)
def vamp(U, x0, k=.02, c='', cut=None): return U.iso(lambda x, y, z: (x-x0+k*y*y), c)
# --- 페가수스: 매일 신는 기본 운동화. 폼 한 겹, 바닥에 고무 돌기
zb, zt = drop(13.5, 9.8); S = Sole(zb, zt, tail=1.6); O = Sole(up(zb,-1.3), zb, FLATW); U = Shoe(zt, last_run(1,toe=1.6,tab=.8), th=1.2)
A['r04_peg'] = shot([S, U], [O.m]+lugs(O,(12,18,24,30,54,60.5,67,73.5))+U.tongue()+U.lace(5,1.1), 22, 14, [U.stay(), U.band(.16), S.ring(lambda x: .62-.004*x), U.ln([(1.6,25),(9,24.6),(17,20),(22,13)]), U.ln([(44,29),(41,22),(33,12.6)],'a'), U.ln([(50.5,26),(48,19.6),(41,12.2)],'a')]+vamp(U,83,.03))
# --- 페가수스 플러스: 폼 한 겹 아래로 휘어진 에어 판을 빼서 보여요
zb, zt = drop(13, 9.6, 8); S = Sole(zb, zt, tail=2); U = Shoe(zt, last_run(.6,toe=1.2,tab=.8))
ab = crv([0,20,45,70,100],[6,1.6,0,.6,8]); air = Sole(ab, up(ab,3.2), x0=4, x1=96, cls='a'); O = Sole(zb, up(zb,1.8), FLATW)
A['r04_pegplus'] = shot([(S,24), (U,24), (air,12), (O,0)], [m.at(z=24) for m in U.tongue()+U.lace(5,1.1)], 20, 15, mv([U.stay(), S.ring(.5), U.ln([(2,29),(14,24),(30,21),(48,19),(62,15.6)]), U.ln([(3,20),(16,17.6),(34,16.6),(50,14)],'t')]+vamp(U,84,.03,'t'), z=24)+[L('t',(x,-_b(x)-1,2.4),(x,-_b(x)-1,24+zb(x))) for x in (10,86)])
# --- 페가수스 프리미엄: 갑피와 부드러운 폼, 전체 길이 에어 판, 단단한 폼을 층층이 뗀 모습
z1 = crv([0,10,45,72,100],[2.4,.4,0,0,6]); S1 = Sole(z1, up(z1,4.6)); AP = Sole(z1, up(z1,2.4), x0=2, x1=98, cls='a'); S3 = Sole(z1, lambda x: z1(x)+7.6-x*.02, tail=1.4); U = Shoe(S3.zt, last_run(-4.4,toe=1,tab=.8))
cell = [('a',[(x+dx,_c(x)+_b(x)*u,z1(x)+2.55+11.5) for dx, u in ((0,-.86),(2.4,0),(0,.86))]) for x in range(12,92,8)]
A['r04_pegprem'] = shot([(U,24), (S3,24), (AP,11.5), S1], [m.at(z=24) for m in U.tongue()+U.lace(5,1.1)], 24, 22, mv([U.stay(), U.band(.2), U.ln([(2,19),(10,19),(19,14),(23,8)])]+vamp(U,83,.03,'t'), z=24)+cell+[S1.ring(.5)])
# --- 보메로 18: 두툼한 두 겹 폼, 도톰한 발목, 뒤쪽에서 본 모습
zb, zt = drop(18.5, 14, 8, 3); zm = lambda x: zb(x)+(zt(x)-zb(x))*(.46+.1*sin(x/14)); RB = ((0,-1.6),(.12,-.3),(.4,.5),(.8,.4),(1,-.5)); S1, S2 = Sole(zb, zm, RB), Sole(zm, zt, ((0,-.5),(.2,.6),(.5,1.1),(.8,.7),(1,-.6)), tail=1.4)
U = Shoe(zt, last_run(6,heel=1,toe=2,w=1.02,tab=1.2), th=1.9)
A['r04_vom18'] = shot([S1, S2, U], U.tongue(6.5,t=2.4)+U.lace(5,1.2), -32, 17, [U.stay(), U.ln([(2,38),(10,34.6),(19,31),(28,33),(33,37)],'a'), U.ln([(1.4,30),(11,29.4),(20,25),(27,16)]), U.ln([(56,31),(63,25),(71,17)])]+vamp(U,84,.03)+[S1.ln([(x,.12),(x+3.6,.8)]) for x in range(6,36,6)])
# --- 보메로 플러스: 폼 한 덩어리, 옆에 깊은 물결 홈, 앞쪽에서 본 모습
zb, zt = drop(18, 14, 9, 4); S = Sole(zb, zt, ((0,-2.4),(.12,-.4),(.35,.9),(.6,1.2),(.85,.4),(1,-1)), tail=2); U = Shoe(zt, last_run(5.6,toe=1.8,tab=1), th=1.4)
A['r04_vomplus'] = shot([S, U], U.tongue()+U.lace(5,1.15), 48, 20, [S.ln([(x,.56+.2*sin(x/2.9)) for x in np.arange(.5,98,.8)],'a',2), S.ring(.16), U.stay(), U.band(.18), U.ln([(48,31),(52,24),(50,18)])]+vamp(U,72,.012,'t')+vamp(U,77,.012,'t')+vamp(U,82,.012,'t'))
# --- 보메로 프리미엄: 뒤축 55mm. 앞뒤로 드러난 에어 주머니
zb, zt = drop(23, 18, 9, 3); hz = lambda k: (lambda x: zb(x)+(zt(x)-zb(x))*k); T1 = Sole(hz(.46), zt, tail=2.2); BT = Sole(zb, hz(.13), ((0,-1.4),(.4,0),(1,0)))
AF = [Sole(hz(.13), hz(.47), ((0,-1.8),(.25,-.6),(.5,-.2),(.75,-.6),(1,-1.8)), x0=a, x1=b, cls='a') for a, b in ((4,36),(58,90))]; MD = Sole(hz(.13), hz(.47), ((0,-5),(1,-5)), x0=30, x1=64)
U = Shoe(zt, last_run(10,toe=1.8,tab=.8), th=1.4)
A['r04_vomprem'] = shot([T1, BT, U]+AF, [MD.m]+U.tongue()+U.lace(5,1.1), -22, 12, [U.stay(), U.band(.18), T1.ring(.5), U.ln([(1.6,36),(10,35),(18,30),(24,22)]), U.ln([(46,38),(50,29),(48,20.6)])]+[AF[0].ln([(x,.2),(x,.85)],'a') for x in (13,21,28)]+[AF[1].ln([(x,.2),(x,.85)],'a') for x in (66,74,82)]+vamp(U,84,.03,'t'))
# --- 스트럭처: 안쪽 아치와 뒤꿈치를 감싸 올라온 받침
zb, zt = drop(14.5, 10.4); S = Sole(zb, zt, tail=1.2); O = Sole(up(zb,-1.3), zb, FLATW); U = Shoe(zt, last_run(2,toe=1.8), th=1.6); wp = [(1.2,25.6),(9,26.4),(18,22.6),(27,20.4),(37,24.4),(46,23.4),(55,17),(61,12)]; wf = crv(*zip(*wp))
A['r04_struct'] = shot([S, O, U], U.tongue(t=2)+U.lace(5,1.15), 19, 12, [U.ln(wp,'a')]+[U.ln([(x,zt(x)+.9),(x+2.4,wf(x+2.4)-1.4)],'a') for x in (7,14,21,28,35,42,49)]+[U.stay(), S.ring(.56), U.band(.16,'t',62,62), S.ln([(38,.5),(42,.05)]), S.ln([(62,.5),(58,.05)])]+vamp(U,83,.03))
# --- 알파플라이: 높이 뜬 뒤축, 앞발 아래 에어 두 개, 폼 사이 탄소판, 양말 같은 갑피
zp = crv([0,20,45,64,82,100],[12.4,11,8.4,8.2,10,16]); zt = crv([0,14,40,64,82,100],[20.4,19,16,14.6,15.4,19]); T1 = Sole(zp, zt, ((0,0),(.3,.7),(.7,.5),(1,-1)), tail=4); PLT = Sole(up(zp,-.9), zp, FLATW, cls='a', tail=1)
HB = Sole(crv([0,10,28,44,56],[6,.6,0,2.6,7]), up(zp,-.9), ((0,-1.6),(.2,-.2),(.6,.3),(1,-.4)), x0=0, x1=58); FB = Sole(crv([56,72,86,99],[1.2,-1.4,.8,9]), crv([56,72,86,99],[2.4,.2,2.4,10.4]), FLATW, x0=56, x1=99.4)
def pod(x0, x1, z0, z1, k=1.6, cls='a'): return Sole(z0, z1, ((0,-1.2-k),(.2,-.2-k),(.5,.3-k),(.8,-.2-k),(1,-1.2-k)), x0=x0, x1=x1, cls=cls)
def disc(xm, r, z, h, yy=0, cls='a', w=1.5):
    """둥근 에어 주머니 하나"""
    p = [(.8,0),(.97,.18),(1,.5),(.97,.82),(.8,1)]; m = lathe([(r*a, h*b) for a, b in p], 40, cls, 50); m.v = m.v*np.array([1,w,1]); return m.at(xm, _c(xm)+yy, z)
PD = [disc(x, 7, z, h, w=2) for x, z, h in ((66.6,.3,6.9),(82.4,1.9,6.6))]
U = Shoe(zt, last_race(6.6), th=.8)
A['r04_alpha'] = shot([T1, PLT, HB, U], [FB.m]+PD+U.tongue(4.6,t=.8)+U.lace(5,.8), 14, 6, [U.stay(1.6), T1.ln([(2,.5),(30,.42),(60,.5)])]+[U.ln([(a,35.4-abs(a-14)*.1),(a+8,23.4)],'t') for a in (8,15,22,29,36)]+[U.ln([(60,20.4),(68,22.6),(78,21)],'t')])
# --- 에이펙스: 앞발에 두 겹으로 쌓은 에어 네 개를 아래로 떼어 보여요
zb = crv([0,10,40,56,72,86,100],[5,1,0,4,6,7.4,13]); zt = crv([0,14,40,64,82,100],[17,16.6,16.4,16,16.6,19.6]); T1 = Sole(zb, zt, tail=4); U = Shoe(zt, last_race(6.4), th=.8); G = 22
FB = Sole(crv([48,66,84,100],[1.4,0,1.6,7.4]), crv([48,66,84,100],[2.8,1.6,3.2,8.8]), FLATW, x0=48, x1=100); PLT = Sole(crv([48,66,84,100],[1.4,0,1.6,7.4]), crv([48,66,84,100],[2.4,1,2.6,8.4]), FLATW, x0=48, x1=100)
PD = [disc(x, 8, z+j*6.4, 5.6, w=1.7) for x, z in ((64.6,1.9),(83,3.4)) for j in range(2)]
A['r04_apex'] = shot([(T1,G), (U,G), FB, (PLT,G-5.4)], PD+[m.at(z=G) for m in U.tongue(4.6,t=.8)+U.lace(5,.8)], 24, 13, mv([U.stay(1.6), T1.ring(.52), U.ln([(1.6,31),(14,27),(30,24.6),(46,22),(60,19)],'t'), U.ln([(1.4,26.4),(14,23.4),(30,21.6),(44,19.6)],'t')], z=G))
# --- 스우시플라이: 둥글게 구르는 밑창의 마라톤화와 완주 메달
zb = crv([0,12,34,56,80,100],[5,1.2,0,0,3.6,12]); zt = crv([0,14,40,64,82,100],[17.4,16.4,14,12.8,14,17.6]); S = Sole(zb, zt, tail=3); U = Shoe(zt, last_race(4,heel=.6), th=1)
md = [cyl(12,2,'a',40), cyl(9.4,.5).at(z=2), tube(2.4,1.4,1.6).rot('x',90).at(0,13.6,1.8)]; mx, my = 92, -42
rb = [('',[(-2,14,1),(-3,20,1),(0,27,1),(14,30,1),(30,24,1),(34,12,1),(22,7,1),(12,12,1),(2,14.6,1)]), ('',[(-5,14,1),(-7,21,1),(-2.4,30,1),(14,34,1),(33,27.4,1),(38.6,11,1),(23,3,1),(11,8.6,1),(3,12.4,1)])]
A['r04_swfly'] = shot([S, U], [m.at(mx,my,0) for m in md]+U.tongue(5,t=1)+U.lace(5,.95), 16, 20, [S.ring(lambda x: .5+.12*cos(x/16),'a'), U.stay(1.8), U.band(.16), U.ln([(1.6,29),(10,28.4),(19,23),(24,16.6)]), U.ln([(47,31),(50,24),(47,17)])]+vamp(U,84,.03,'t')+mv(rb,mx,my)+[('',[(mx+(6.8 if i%2 else 2.9)*cos(i*pi/5+.3),my+(6.8 if i%2 else 2.9)*sin(i*pi/5+.3),2.65) for i in range(11)])])
# ======================================================================= 나이키: 일상화, 농구화
def cup(t, toe=1.6): zb = crv([0,60,84,100],[0,0,.3,toe]); return zb, (lambda x: zb(x)+(t(x) if callable(t) else t))
def stitch(S, f, d=3.2): p = S.ring(f)[1]; q = np.array(p); k = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; g = lambda s: tuple(np.interp(s, k, q[:,j]) for j in range(3)); return [('t',[g(s), g(s+d*.55)]) for s in np.arange(0, k[-1]-d, d)]
def holes(U, rows=((73,3),(77,4),(81,4),(85,3))): return [hole(U, x, u) for x, n in rows for u in np.linspace(-1.9*(n-1), 1.9*(n-1), n)]
CB = ((0,-.4),(.06,.2),(.5,.4),(.94,.3),(1,-.5))
# 에어 포스 1: 두꺼운 통고무 밑창, 겹친 가죽 조각, 앞코 구멍
zb, zt = cup(lambda x: 13.4-x*.034); S = Sole(zb, zt, CB); U = Shoe(up(zt,-1), last_court(4.6,toe=.8,w=1.05), th=1.9)
A['r04_af1'] = shot([S, U], U.tongue(6,t=2.6)+U.lace(6,1.15), 30, 20, stitch(S,.84)+[S.ring(.62)]+[S.ln([(x,.1),(x,.5)]) for x in list(range(3,17,2))]+[S.ln([(x,.1),(x,.5)]) for x in np.arange(82,99.6,2.2)]+[U.stay(), U.ln([(58,28.4),(63,23),(74,16.6),(86,12.4)]), U.ln([(37,39),(39,29),(50,22.4),(63,22.8)]), U.ln([(2,29),(11,29),(20,22),(23,13.6)]), U.ln([(2,35.4),(11,33),(21,30),(31,34.4)],'a')]+holes(U))
# 덩크: 납작한 밑창, 두 색 가죽 조각. 신발 상자 위에 한 켤레만
zb, zt = cup(8.2); S = Sole(zb, zt, CB); U = Shoe(up(zt,-1), last_court(.2,w=1.02), th=1.7); G = 25
bx = [box(-8,-22,0,118,48,17), box(-9.6,-23.6,17,121.2,51.2,8)]
A['r04_dunk'] = shot([(S,G), (U,G)], bx+[m.at(z=G) for m in U.tongue(6,t=2.4)+U.lace(6,1.1)], 26, 16, mv(stitch(S,.66)+[U.stay(), U.ln([(57,24.6),(62,18.6),(69,8.6)]), U.ln([(36.6,34),(40,25),(51,19.6),(61,19.6)]), U.ln([(2,26),(11,25.4),(20,18),(24,8.6)],'a')]+vamp(U,83,.028,'a')+holes(U,((71,2),(75,3),(79,2))), z=G)+[fr(6,3.4,22,10,-22.05)]+[L('t',(9,-22.06,6+i*2.4),(24,-22.06,6+i*2.4)) for i in range(3)])
# 에어 조던 1: 발목을 덮는 높은 농구화
zb, zt = cup(8.2); S = Sole(zb, zt, CB); U = Shoe(up(zt,-1), last_high(), ie=5, ic=9, th=1.9, deep=18)
A['r04_aj1'] = shot([S, U], U.tongue(4.6,t=2.4,lean=112)+U.lace(8,1.1), 24, 14, stitch(S,.66)+[U.stay(), U.ln([(4,45),(13,43),(23,45),(33,50)],'a'), U.ln([(3,53),(14,50.6),(24,51),(34,56)],'t'), U.ln([(1.6,27),(12,27),(21,19),(25,8.6)],'a'), U.ln([(37,50),(38,36),(46,25),(60,20.4)]), U.ln([(57,27),(62,19.4),(69,8.6)])]+vamp(U,83,.028)+holes(U,((71,2),(75,3),(79,2))))
# P-6000: 2000년대 러닝화. 갈비뼈처럼 겹친 가죽 띠와 그물, 토막 난 뒤축
zb, zt = drop(13.5, 8.4, 6, 1.6); S = Sole(zb, zt, tail=.6); O = Sole(up(zb,-1.5), zb, FLATW); U = Shoe(zt, last_run(.6,heel=1,toe=2.4,w=1.04,tab=1.4), th=1.7)
rib = [U.ln([(17+i*8.6,12.6-i*.4),(23+i*7.6,20-i*.6),(34.5+i*5.4,33-i*2.6)],'a' if i in (1,3) else '') for i in range(5)]
A['r04_p6000'] = shot([S, O, U], U.tongue(6.5,t=2.2)+U.lace(5,1.1), 22, 13, rib+[U.stay(), U.ln([(1.2,27),(9,26.6),(14,21),(12,13)])]+vamp(U,77,.03)+[U.ln([(66+i*3.6,11.4+i*.1),(68.4+i*3.2,17.4-i*.3)],'t') for i in range(3)]+[S.ln([(0,.62),(24,.7),(36,.3),(58,.5),(96,.56)])]+[S.ln([(x,.04),(x,.62)]) for x in (7,13,19,25)])
# 농구공
def ball(r, x, y, z, cls='', n=22): return lathe([(r*sin(t), -r*cos(t)) for t in np.linspace(0, pi, n)], 40, cls, 40).at(x, y, z)
def seams(r, x, y, z, rz=0, rx=0, c=''):
    t = np.linspace(0, 2*pi, 49); g = [[(r*cos(a), r*sin(a), 0) for a in t], [(0, r*cos(a), r*sin(a)) for a in t]]
    for s in (1,-1): g.append([tuple(r*np.array([s*(.66+.12*cos(2*a)), (1-(.66+.12*cos(2*a))**2)**.5*cos(a), (1-(.66+.12*cos(2*a))**2)**.5*sin(a)])) for a in t])
    m = R('z', rz)@R('x', rx); return [(c, [tuple(m@np.array(p, float)*1.012+(x, y, z)) for p in q]) for q in g if len(q)]
# 케이틀린 원: 발목이 살짝 올라온 농구화, 옆을 잡아 주는 밑창 날개, 뒤에 농구공
zb, zt = drop(11, 9, 5, 1.4); S = Sole(zb, lambda x: zt(x)+4.6*np.exp(-((x-68)/11)**2)+5*np.exp(-((x-6)/9)**2), ((0,-1.4),(.12,0),(.4,.7),(.8,.4),(1,-.6)), tail=1); lc = last_run(1.4,toe=1.6,tab=.6); lc = [(a,b,c+q,*r) for (a,b,c,*r), q in zip(lc,(6,6,7.6,8.6,7.6,5,3,1,0,0,0))]; U = Shoe(up(zt,-.4), lc, th=1.7, deep=16)
A['r04_cait'] = shot([S, U], [ball(23,96,50,23)]+U.tongue(6.5,t=2.2)+U.lace(6,1.1), 18, 14, [U.stay(), S.ring(.4)]+[U.ln([(8+i*8,36-i*1.7),(17+i*8,25-i*1.1),(24+i*8.4,15.6-i*.3)],'a' if i in (1,3) else 't') for i in range(5)]+[S.ln([(58+i*4,.1),(59.4+i*4,.36)]) for i in range(6)]+vamp(U,84,.03)+seams(23,96,50,23,35,20))
# 척 테일러: 캔버스 하이탑, 고무 앞코와 밑창 띠, 옆에 바람구멍 두 개
zb, zt = cup(7.6,1); S = Sole(zb, zt, ((0,-.3),(.5,0),(1,-.2))); U = Shoe(up(zt,-1), [(a,b,c-(1.6 if i>7 else 0),*q) for i,(a,b,c,*q) in enumerate(last_high(-.4,3,-.6,.93,2))], ie=5, ic=9, th=.9, deep=20)
A['r04_chuck'] = shot([S, U], U.tongue(4,t=1)+U.lace(8,.9), 27, 15, [S.ring(.78,'a'), S.ring(.6)]+vamp(U,79,.03)+[U.band(.3,'t',84,84), U.stay(3), U.ln([(8,59),(7.4,40),(7,22),(8,7.6)]), U.ln([(11,58),(10.4,40),(10,22),(11,7.6)],'t'), U.ln([(56,26),(63,17),(66,7.6)])]+[('',[U.pt(42+k+1.2*cos(t),14+1.2*sin(t)) for t in np.linspace(0,2*pi,12)]) for k in (0,6.4)]+[S.ln([(x,.08),(x+1.4,.5)]) for x in np.arange(82,99,2.2)])
# ======================================================================= 나이키: 축구, 옷, 회복용
# 축구화: 얇은 바닥판에 박힌 스터드, 앞에 공
zb = crv([0,20,45,70,90,100],[7,6.4,8.4,6,7.4,11]); S = Sole(zb, up(zb,1.8), FLATW); U = Shoe(up(zb,1.6), last_race(1.2,w=1), th=.8)
st = [lathe([(1.4,0),(2.7,6.8)],14,'a').at(x,_c(x)+y,zb(x)-6) for x,y in ((8,-5),(8,5),(20,-5.4),(20,5.4),(62,-8),(74,-9),(85,-7),(62,8),(76,9),(86,7))]
def soccer(r, x, y, z, rz=10, rx=15):
    g = (1+5**.5)/2; V = np.array([p for a in (1,-1) for b in (g,-g) for p in ((0,a,b),(a,b,0),(b,0,a))], float); V /= np.linalg.norm(V[0]); m = R('z',rz)@R('x',rx); V = V@m.T; o = []
    for i in range(12):
        nb = [j for j in range(12) if j != i and np.linalg.norm(V[i]-V[j]) < 1.2]; ax = np.cross(V[i], V[nb[0]]); ax /= np.linalg.norm(ax); ay = np.cross(V[i], ax); nb.sort(key=lambda j: np.arctan2(V[j]@ay, V[j]@ax)); q = [(2*V[i]+V[j])/3 for j in nb]
        o += [('',[tuple(r*1.012*p/np.linalg.norm(p)+(x,y,z)) for p in np.concatenate([np.linspace(a,b,5) for a,b in zip(q,q[1:]+q[:1])])])]+[('t',[tuple(r*1.012*p/np.linalg.norm(p)+(x,y,z)) for p in np.linspace(2*V[i]+V[j],V[i]+2*V[j],5)/3]) for j in nb if j>i]
    return o
A['r04_boot'] = shot([S, U], [ball(21,112,30,21)]+st+U.tongue(4,t=.8)+U.lace(6,.75), 12, 10, soccer(21,112,30,21)+[U.ln([(50+i*6,22.4-i*.6),(54+i*6,17-i*.5),(52+i*6,11.4-i*.2)],'t') for i in range(6)]+[U.ln([(2,25),(12,25),(22,18),(32,11)]), U.stay(1.6)])
# 후드티와 몸에 붙는 운동 바지
hd = [ext([(-13,0),(13,0),(14,24),(12,33),(5,36),(-5,36),(-12,33),(-14,24)],7,crease=40).rot('x',90).at(0,3.5,20), rbox(27,8,3.4,3).at(0,0,17.6), limb((12,0,49),(19,-1,24),4.2,3), limb((-12,0,49),(-19,-1,24),4.2,3), cyl(2.7,3).at(19.2,-1,20.6), cyl(2.7,3).at(-19.2,-1,20.6)]
hd += [lathe([(5.2,0),(8,1.5),(8.4,6),(6.6,11),(3,13),(0,13.4)],28).sc(1,.8,1).at(0,1.6,53.6)]
lg = [loft([(0,[(-5,-4),(5,-4),(5,4),(-5,4)]),(5,[(-6,-4.4),(6,-4.4),(6,4.4),(-6,4.4)])]).rot('y',-90).at(48,0,56) if 0 else rbox(20,8,5,3.4,'a').at(48,0,59), ext(rrect(19,8,3.4),11,top=rrect(20,8,3.4)).at(48,0,48)]
for k in (-1,1): lg += [limb((48+k*5,0,51),(48+k*5.4,-.6,28),5.2,3.3), limb((48+k*5.4,-.6,29),(48+k*5.6,0,6),3.7,2.1)]
fc = lambda x, z: (x, -3.6, z)
A['r04_wear'] = render(hd+lg, yaw=14, pitch=8, lines=[('a',[fc(x,z) for x,z in ((-6,33),(-9,25),(-9,22),(9,22),(9,25),(6,33),(-6,33))]), ('',[(5.6*cos(t),-5.5-.6*sin(t),61+6*sin(t)) for t in np.linspace(0,2*pi,28)]), ('',[(-1.6,-6,55),(-2.2,-4.6,46)]), ('',[(1.6,-6,55),(2.4,-4.6,44)]), ('t',[fc(-12,50),fc(-11,40),fc(-11,24)]), ('t',[fc(12,50),fc(11,40),fc(11,24)])]+[L('t',(x,-4.05,18),(x,-4.05,20.6)) for x in range(-10,11,2)]+[('t',[(48+k*8,-3.6,56),(48+k*7.6,-4,42),(48+k*7,-3.6,30)]) for k in (-1,1)])
# 발바닥 점을 하나씩 누르는 회복용 슬리퍼
zb, zt = drop(12, 10, 4, 1.4); S = Sole(zb, zt, ((0,-.6),(.1,0),(.5,-.2),(.92,.5),(1,0)))
def nodes(): return [lathe([(2,0),(1.6,1.5)],14,'a').at(x,_c(x)+u*hw(x)*.66,zt(x)-.1) for x, us in ((9,(-.5,.5)),(17,(-1,0,1)),(25,(-1,0,1)),(33,(-1,0,1)),(41,(-.9,.1,.9)),(88,(-.8,0,.8)),(94,(-.4,.4))) for u in us]
def strap(x0, x1, h): 
    X = np.linspace(x0, x1, 9); q = []
    for x in X:
        w = hw(x)*1.05; hh = h-(x-x0)*.22; a = np.linspace(pi, 0, 15); o = [(_c(x)+w*cos(t)*1.0, zt(x)-2+hh*max(0,sin(t))**.75) for t in a]; i = [(_c(x)+(w-1.8)*cos(t), zt(x)-2+(hh-1.8)*max(0,sin(t))**.75) for t in a[::-1]]; q.append((x, o+i))
    n = len(q[0][1]); m = loft(q); m.f = m.f[:-2]+[[k*n+a for a in f] for k in (0,len(q)-1) for i in range(14) for f in ([i,i+1,n-2-i,n-1-i],)]; return m
b = strap(50,80,17); A['r04_slide'] = shot([S], [b]+nodes(), 28, 27, [S.ring(.45)]+[S.ln([(x,.4),(x+2,.05)]) for x in range(8,96,8)])
# 달리는 사람과 트랙
rn = [lathe([(0,0),(2.4,.7),(3.2,3.4),(2.6,6.2),(0,7.4)],22).at(9,0,59), limb((8.6,0,58),(8.2,0,60),1.5,1.5), loft([(0,[(-3.4,-2.6),(3.4,-2.6),(3.4,2.6),(-3.4,2.6)]),(14,[(-4.8,-3.2),(4.8,-3.2),(4.8,3.2),(-4.8,3.2)]),(19,[(-3.6,-2),(3.6,-2),(3.6,2),(-3.6,2)])]).rot('y',-76).at(3,0,39)]
rn += [limb((3,-2.4,40),(15,-3,31),3.6,2.5), limb((15,-3,31),(11,-3,14),2.4,1.5), limb((2,2.4,40),(-6,3,24),3.6,2.5), limb((-6,3,24),(-24,3,27),2.3,1.5)]
rn += [limb((7,-5.6,55),(-3,-7.4,47),1.9,1.4), limb((-3,-7.4,47),(4,-7.8,39.6),1.4,1), limb((7,5.6,55),(14,7,45.6),1.9,1.4), limb((14,7,45.6),(22,6,53),1.4,1)]
def mini(x, y, z, a=0, s=1, cls='a', rz=0): return P([(-3,0),(-3.4,1.4),(-3,5.4),(0,4.6),(2.4,5.6),(5,3.4),(8.4,2.4),(9,.8),(8.4,0)],3.4,-1.7,cls).sc(s,s,s).rot('y',a).rot('z',rz).at(x,y,z)
rn += [mini(10,-3,11,-14), mini(-24,3,27,96)]
tk = [box(-40,-22,-1.4,84,44,1.4)]
A['r04_run'] = render([m.at(z=-9.4) for m in rn]+tk, yaw=16, pitch=13, lines=[L('',(-40,y,.05),(44,y,.05)) for y in (-14,-5,5,14)]+[('t',[(-36,-3,31+i*6),(-20-i*3,-3,31+i*6)]) for i in range(3)]+[('t',[(-30,3,14),(-40,3,14)])])
# 농구: 골대와 그물로 떨어지는 공
hp = [box(-22,0,40,44,1.6,28), box(-2,8,0,4,4,48), limb((0,9,46),(0,2,52),1.6,1.6), rbox(16,16,3,3).at(0,11,0), tube(8.6,7.8,.9,'a',36).at(0,-10,46), box(-3,-1.8,44.6,6,1.8,3)]
net = [('t',[((8.2-3.4*u)*cos(a0+k*u*1.2), -10+(8.2-3.4*u)*sin(a0+k*u*1.2), 46-13*u) for u in np.linspace(0,1,10)]) for k in (-1,1) for a0 in np.arange(0,2*pi,2*pi/10)]
A['r04_hoop'] = render(hp+[ball(5.8,1,-12,58)], yaw=24, pitch=10, lines=[fr(-21,41,42,26,-.05), fr(-7,48,14,11,-.05,'')]+net+seams(5.8,1,-12,58,-30,20,'t'))
# 축구: 골대, 그물, 공을 차는 선수
gl = pipe([(0,0,0),(0,0,30),(0,80,30),(0,80,0)],1)+pipe([(0,0,30),(12,0,30),(22,0,0)],.5)+pipe([(0,80,30),(12,80,30),(22,80,0)],.5)
gn = [('t',[(0,y,30),(12,y,30),(22,y,0)]) for y in range(8,80,8)]+[('t',[(12+z*10/30.,0,30-z),(12+z*10/30.,80,30-z)]) for z in (0,7,14,21,28)]
fp = [lathe([(0,0),(1.7,.5),(2.3,2.4),(1.8,4.4),(0,5.2)],18).at(-1,0,27), loft([(0,[(-2.6,-1.9),(2.6,-1.9),(2.6,1.9),(-2.6,1.9)]),(12.6,[(-3.8,-2),(3.8,-2),(3.8,2),(-3.8,2)])]).rot('y',-98).at(0,0,14), limb((0,-1.6,15),(-3,-2,8),2.3,1.6), limb((-3,-2,8),(-2,-2,0),1.5,1), limb((0,1.6,15),(8,2,11),2.3,1.6), limb((8,2,11),(14.6,2,7),1.5,1), limb((-1.4,-4,25.6),(3,-9,20),1.3,.9), limb((-1.4,4,25.6),(-6,9,22),1.3,.9), mini(-2,-2,-.4,0,.5), mini(15,2,5.6,20,.5)]
A['r04_goal'] = render(gl+[m.rot('z',28).at(-52,14,0) for m in fp]+[ball(3.6,-29,14,7,'a')], yaw=42, pitch=16, lines=gn+[L('',(0,-14,0),(0,94,0)), ('t',[(0,-8,0),(-30,-8,0),(-30,88,0),(0,88,0)]), ('t',[(-37,11,4),(-33.4,12.4,5.4)]), ('t',[(-36,13,1.6),(-32.4,14,3.4)])])
# 협력 공장: 재봉틀에 앉은 사람들과 신발이 지나가는 줄
def sew(x, y): return [box(x-9,y-6,13,18,12,1.4), box(x-8,y-5,0,1.4,10,13), box(x+6.6,y-5,0,1.4,10,13), box(x-6,y-1.6,14.4,12,3.2,1.6), box(x+3,y-1.6,16,3,3.2,6), box(x-6,y-1.6,20,9,3.2,3), box(x-6,y-1.4,16.8,1.8,2.8,3.2), cyl(1.8,1.2,'a',ax='x').at(x+6,y,20.5)]
fa = [box(-16,-32,8,100,13,2)]+[box(x,-31,0,2,11,8) for x in (-12,32,78)]
for i in range(5): fa += [mini(-8+i*19,-25,10,0,1.25,'a' if i==2 else '')]
for i in range(3): fa += sew(0+i*32,2)+[lathe([(0,0),(1.7,.5),(2.3,2.4),(1.8,4.4),(0,5.2)],18).at(0+i*32,15,28), limb((i*32,16,14),(i*32,15.4,27),3,3.4), limb((i*32-3,15,25),(i*32-6,8,17),1.2,.9), limb((i*32+3,15,25),(i*32+4,7,15.6),1.2,.9)]
A['r04_factory'] = render(fa, yaw=-26, pitch=24, lines=[])
# 직영 매장: 신발이 줄지어 걸린 벽, 신어 보는 의자
sw = [box(0,0,0,92,2,54)]+[box(5+c*17,-7,13+r_*13,13,7,1) for c in range(5) for r_ in range(3)]+[mini(9+c*17,-3.6,14+r_*13,0,.95,'a' if (c,r_)==(2,1) else '') for c in range(5) for r_ in range(3)]
sw += [rbox(34,11,4,3).at(58,-30,6), box(45,-33,0,2,6,6), box(69,-33,0,2,6,6)]+man(20,-22,0,1.75,'',((3.4,4,10),(-2.6,5,13)),0)
A['r04_store'] = render(sw, yaw=24, pitch=16, lines=[L('t',(0,-.05,50),(92,-.05,50))])
# ======================================================================= 월마트
def auto(x, y, rz=0, s=1, cls=''):
    """작은 차 (길이 20)"""
    o = [P([(0,1.4),(0,4.8),(4,5.8),(6.6,9.4),(13.4,9.4),(16.4,6),(20,5.2),(20,1.4)],8,-4,cls)]+[cyl(1.9,8.6).rot('x',90).at(k,4.3,1.9) for k in (4.4,15.4)]
    for m in o: m.v = m.v*s
    l = [('t',[(6.4,-4.05,6),(7.6,-4.05,8.7),(12.8,-4.05,8.7),(15,-4.05,6),(6.4,-4.05,6)]), ('t',[(10.2,-4.05,8.7),(10.2,-4.05,6)])]
    return [m.rot('z',rz).at(x,y,0) for m in o], mv([(c,[tuple(np.array(q)*s) for q in p]) for c,p in l], x, y, 0, R('z',rz))
def cart(x, y, rz=0, s=1, cls='', full=()):
    """장보기 수레"""
    b = ext([(-7,-4.6),(7,-4),(7,4),(-7,4.6)], 8, cls, top=[(-9,-5.6),(8,-4.8),(8,4.8),(-9,5.6)]).at(z=7)
    o = [b, box(-6,-4,2.6,13,8,.8)]+[tube(1.3,.5,.9).rot('x',90).at(i,j,1.3) for i in (-5,6) for j in (-3,4)]+pipe([(-6,-4,3),(-8.6,-4.6,15)],.4)+pipe([(-9.4,-5.6,16.4),(-9.4,5.6,16.4)],.6)+list(full)
    for m in o: m.v = m.v*s
    g = [('t',[(-7+14*u-.0-2*k*(1-u)*1+k*u,-(4.6-.6*u)-(1-.2*u)*k-.06,7+8*k) for u in (0,1)]) for k in (.33,.66)]+[('t',[(-7+14*u-2*k*(1-u)+k*u,-(4.6-.6*u)-(1-.2*u)*k-.06,7+8*k) for k in (0,1)]) for u in (.17,.33,.5,.67,.83)]
    return [m.rot('z',rz).at(x,y,0) for m in o], mv([(c,[tuple(np.array(q)*s) for q in p]) for c,p in g], x, y, 0, R('z',rz))
# 슈퍼센터: 넓고 낮은 건물에 입구 둘, 옆에 정원 용품 마당, 앞은 주차장
b = [box(0,0,0,120,62,12), box(20,-3,0,20,6,17), box(78,-3,0,20,6,17), box(46,-1,0,26,2,15,'a'), box(120,6,0,22,46,.8), box(122,30,.8,18,18,8)]+[box(12+i*20,14+j*22,12,9,8,2.4) for i in range(5) for j in range(2)]+[lathe([(1.6,0),(2.4,2),(1.2,5),(0,6)],12).at(125+i*5.4,14,.8) for i in range(3)]
cl = []
for i,(x,y) in enumerate([(6+k*11,-24-(j*22)) for j in range(2) for k in range(12)]):
    if i in (2,5,9,14,16,21): continue
    a, l = auto(x, y-8, 90, .8); b += a[:1]
A['r04_super'] = render(b, yaw=26, pitch=30, lines=[fr(x+3,1,14,10,-3.06) for x in (20,78)]+[L('t',(x+10,-3.06,1),(x+10,-3.06,11)) for x in (20,78)]+[L('t',(.5+i*11,-32-j*22,0),(.5+i*11,-14-j*22,0)) for i in range(13) for j in range(2)]+[sd(6+i*6,.8,6,7,142.05) for i in range(0)]+[('t',[(120,6,7),(142,6,7),(142,52,7)])]+[L('t',(121+i*3,6,.8),(121+i*3,6,7)) for i in range(8)]+[L('t',(142,6+i*4.6,.8),(142,6+i*4.6,7)) for i in range(11)])
# 월멕스: 옥상에 물통을 얹은 동네 보데가, 차양 아래 과일 상자, 배달 오토바이
def crate(x, y, z, n=3, cls='', r=1.7): return [box(x,y,z,n*2*r+1,2*2*r+1,3)]+[lathe([(r*sin(t),-r*cos(t)) for t in np.linspace(0,pi,8)],14,cls,50).at(x+.5+r+i*2*r,y+.5+r+j*2*r,z+3.2) for i in range(n) for j in range(2)]
w = [box(0,0,0,64,34,30), box(-1,-1,30,66,36,3), lathe([(5.4,0),(5.6,1),(5.6,8),(4,10.6),(1.8,11.4),(1.8,12.6),(0,12.6)],30,'a').at(50,20,36), box(44,14,33,12,12,3), ext([(0,-11),(40,-11),(40,0),(0,0)],.8).rot('x',18).at(4,-.2,23.6)]+[cyl(.5,20).at(x,-10.4,0) for x in (5,43)]
w += crate(6,-9,5)+crate(18,-9,5)+[box(5,-9.4,0,26,8.6,5)]
mt = [tube(4,2.6,1.6).rot('x',90).at(x,0,4) for x in (0,16)]+pipe([(16,-.8,4),(13.6,-.8,11),(12.4,-.8,14)],.6)+pipe([(12.4,-4,14),(12.4,2.4,14)],.5)+[P([(1,5),(3,8.4),(9,8),(12,10.4),(13.6,8),(10,4),(4,3.6)],3,-2.3), box(-6,-4.4,9.4,9,7.6,8.4,'a'), box(3,-2.8,8.4,6.4,4,1.4)]
A['r04_walmex'] = render(w+[m.at(48,-22,0) for m in mt], yaw=28, pitch=18, lines=[fr(37,0,22,22,-.05)]+[L('t',(37,-.05,2.4+i*2.4),(59,-.05,2.4+i*2.4)) for i in range(8)]+[fr(4,0,28,20,-.05)]+[mv([L('t',(i*5,-11,.85),(i*5,0,.85))],4,-.2,23.6,R('x',18))[0] for i in range(1,8)]+[L('t',(-6,-32,0),(76,-32,0)),L('t',(-6,-12,0),(40,-12,0))])
# 그레이트 밸류: 우유 한 통, 시리얼, 통조림, 식빵
ml = [ext(rrect(21,21,5),24,crease=30), ext(rrect(21,21,5),9,top=rrect(9,9,4)).at(z=24), tube(4.2,3,2.6,'a').at(z=33)]+pipe([(5,-4,31.5),(10.4,-9.6,30),(11.6,-10.8,24),(10,-9.6,16)],1.7)
br = [loft([(x,[(y*k,z*k) for y,z in ((-7,0),(7,0),(7.6,3),(7.4,9),(8.4,12),(6,15.4),(0,16.4),(-6,15.4),(-8.4,12),(-7.4,9),(-7.6,3))]) for x,k in ((0,.96),(1,1),(28,1),(30,.8),(33,.22),(37,.5),(38,.5))],'',34)]
A['r04_gv'] = render([m.at(0,0,0) for m in ml]+[box(17,2,0,24,8,38), cyl(8,20).at(52,4,0), tube(8.4,7.4,1).at(52,4,19.6), cyl(8,.6).at(52,4,19.4), tube(8.4,7.8,.8).at(52,4,0)]+[m.rot('z',-6).at(14,-20,0) for m in br], yaw=16, pitch=18, lines=[ct(52,4,20.05,k) for k in (6,4.4)]+[cf(29,1.95,16,7,'a')]+[('t',[(29+3*cos(t)+a,1.9,15+k+1.4*sin(t)) for t in np.linspace(0,2*pi,14)]) for a,k in ((-2.4,2),(2,3),(0,-1.6))]+[fr(19.4,27,19,7,1.95)]+[('t',[(52+8.05*cos(t),4+8.05*sin(t),z) for t in np.linspace(pi,2*pi,18)]) for z in (5,7,14,16)]+[fr(-7,6,14,12,-10.55)]+[mv([('t',[(x,y,z) for y,z in ((-7.05,.4),(-7.65,3),(-7.45,9),(-8.45,12),(-6,15.5),(0,16.5),(6,15.5))])],14,-20,0,R('z',-6))[0] for x in range(4,28,4)])
# 온라인 판매: 전화기에서 고른 물건이 상자로 나와 현관 앞에
ph = [ext(rrect(34,66,5),3).rot('x',90).at(0,2,33)]
pl = [('',[(x,-1.06,z) for x,z in ((-14.6,5),(14.6,5),(14.6,61),(-14.6,61),(-14.6,5))])]+[fr(-12.6+c*13.4,22+q*17.4,11.8,15.4,-1.07,'a' if (c,q)==(1,0) else 't') for c in range(2) for q in range(2)]+[fr(-12.6,7,25.2,5.6,-1.07,'')]
pl += [('t',[(-9,-1.08,43),(-9,-1.08,49),(-7.6,-1.08,51),(-5.6,-1.08,51),(-4.2,-1.08,49),(-4.2,-1.08,43),(-9,-1.08,43)]), ('t',[(3,-1.08,43),(5,-1.08,51),(9,-1.08,51),(11,-1.08,43),(3,-1.08,43)]), cf(-6.6,-1.08,29,4), cf(-6.6,-1.08,29,1.6), ('a',[(3.4,-1.08,33),(5,-1.08,33),(6,-1.08,27),(10.4,-1.08,27),(11.2,-1.08,31.6),(5.4,-1.08,31.6)]), cf(6.8,-1.08,25.2,.8,'a'), cf(9.8,-1.08,25.2,.8,'a'), L('t',(-12,-1.08,57.4),(6,-1.08,57.4))]
hs = [box(48,14,0,40,3,60), box(56,12.6,3,18,2,42), box(46,-6,0,40,20,3), box(50,-3,3,17,13,11,'a'), box(69,-2,3,12,11,8), box(52,-1.6,14,11,9,6)]
A['r04_ecom'] = render(ph+hs, yaw=26, pitch=16, lines=pl+[fr(58.6,28,12.8,13,12.55),fr(58.6,7,12.8,17,12.55),cf(72.6,12.5,23,.8,'')]+[L('t',(58.5,-3.05,3),(58.5,-3.05,14)),L('t',(58.5,-3,14.05),(58.5,10,14.05)),L('t',(75,-2.05,3),(75,-2.05,11)),L('t',(57.5,-1.65,14),(57.5,-1.65,20))]+[('a',[(18+i*7,-4,30-i*4.4),(22+i*7,-4,27.6-i*4.4)]) for i in range(4)])
# 매장 출발 픽업: 트렁크를 연 차에 직원이 장바구니를 실어 줘요
st=[(0,8.6,4,13,13.6,7.8),(2,9.8,3,13.8,14.4,8.2),(14,10,2.6,14,15,8),(24,10,2.6,14,23.6,6.8),(44,10,2.6,14,24.6,6.8),(58,10,2.8,14,23.6,6.8),(61,9.6,4,13,14,7.6),(62,9,5,12.4,13,7)]
p,S=car(st,(12.5,49))
def bag(x,y,z,c=''): return [ext([(-3,-2.4),(3,-2.4),(3,2.4),(-3,2.4)],8,c,top=[(-3.4,-2.8),(3.4,-2.8),(3.4,2.8),(-3.4,2.8)]).at(x,y,z)]
pk = p+[box(0,-7.4,0,18,14.8,1).rot('y',-24).at(59,0,24.6)]+man(76,3,0,1.75,'a',((-1.4,-6.4,9.6),(1.4,-6.4,9.6)),-90)+bag(62.6,3,16.4)+[box(86,-6,6,16,14,1.4), box(86,-6,16,16,14,1.4)]+[cyl(.7,18).at(x,y,1.4) for x in (87,101) for y in (-5,7)]+bag(91,-1,7.4)+bag(97,-1,7.4)+bag(91,-1,17.4)+bag(98,2,17.4)+[cyl(.8,40).at(30,18,0), box(22,17.4,34,16,1.4,16)]
A['r04_pickup'] = render(pk, yaw=22, pitch=15, lines=[pane(S,2,3,.2),pane(S,3,4),pane(S,4,5),('t',[(34,-10.25,13),(34,-10.25,4)]),('a',[(30,17.3,47.4),(30,17.3,37.6)]),('a',[(26.8,17.3,41),(30,17.3,37.6),(33.2,17.3,41)]),L('t',(-6,-16,0),(70,-16,0)),L('t',(-6,16,0),(20,16,0))])
# 샘스클럽: 나가는 길의 문틀이 수레를 찍어 계산을 확인해요
ar = [box(0,-20,0,8,6,48), box(0,16,0,8,6,48), box(0,-20,48,8,42,7), box(1.6,-14,45.6,4.6,30,2.4,'a')]
goods = [box(-6,-4,9,6,8,11), box(1,-3.4,9,5,7,8.6), cyl(2,10).at(-1,3,8), box(-5,-3,3.6,10,6,3)]
c, l = cart(16,1,180,1.55,'',goods)
A['r04_sams'] = render(ar+c+man(34,1,0,1.95,'',((3.2,-5,8.4),(-3.2,-5,8.4)),-90), yaw=58, pitch=18, lines=l+[('a',[(4,y,45.5),(16,y2,27)]) for y,y2 in ((-8,-6),(10,8))]+[sd(-17+0,6+i*7,2.6,3,8.05) for i in range(5)]+[L('t',(-26,-14,0),(48,-14,0)),L('t',(-26,16,0),(48,16,0))]+[('',[(-20,1,0),(-32,1,0)]),('',[(-28,-2.4,0),(-32,1,0),(-28,4.4,0)])])
# 약국: 약사가 있는 창구, 주황 약병과 알약 판
rx = lathe([(9,0),(9.4,1),(9.4,25),(8.6,27)],40,'a').at(0,0,0); cp = lathe([(10.6,0),(10.6,8),(9.8,9)],44).at(0,0,27)
bl = [ext(rrect(30,19,2),.8)]+[lathe([(2.9,0),(2.6,1.6),(1.2,2.4),(0,2.5)],18).at(-10.5+i*7,-4.4+j*8.8,.8) for i in range(4) for j in range(2) if (i,j)!=(3,0)]
pil = [lathe([(0,0),(1.6,.5),(2.2,2),(2.2,8),(1.6,9.5),(0,10)],18,ax='x').rot('z',a).at(x,y,2.2) for x,y,a in ((9,-17,30),(1,-24,-30))]
A['r04_pharm'] = render([rx,cp]+[m.rot('z',12).at(34,-8,0) for m in bl]+pil+[ext([(0,0),(17,0),(17,8),(0,8)],27,top=[(0,1),(17,1),(17,7),(0,7)]).at(20,12,0)], yaw=14, pitch=26, lines=[('t',[(10.65*cos(a),10.65*sin(a),z) for z in (28,34)]) for a in np.arange(pi,2*pi+.1,pi/16)]+[('t',[(9.45*cos(t),9.45*sin(t),z) for t in np.linspace(pi*1.1,pi*1.85,14)]) for z in (6,20)]+[('t',[(9.45*cos(t),9.45*sin(t),z) for z in (6,20)]) for t in (pi*1.1,pi*1.85)]+[('t',[(9.5*cos(t),9.5*sin(t),z) for t in np.linspace(pi*1.18,pi*(1.75-.1*i),10)]) for i,z in enumerate((16.6,13.6,10.6))]+[cf(34-10.5*0+10.2,-10.6,.9,0.01)]+[L('',(26,12.2,14),(31,12.2,14)),L('',(28.5,12.2,11.5),(28.5,12.2,16.5))])
# 심보틱: 촘촘한 선반 사이를 달리는 납작 로봇과 팔레트를 쌓는 팔
rk = [box(x,y,0,1.2,1.2,58) for x in (0,18,36,54) for y in (0,20)]+[box(0,0,z,55.2,1,1.2) for z in (10,24,38,52)]+[box(0,20,z,55.2,1,1.2) for z in (10,24,38,52)]
for lv,z in enumerate((11.2,25.2,39.2)):
    for i in range(3):
        if (lv,i) in ((1,1),(2,2),(0,0)): continue
        rk += [box(2.4+i*18,2,z,6.4,16,7.4+(i+lv)%2*2), box(9.6+i*18,2,z,6.4,16,9-(i+lv)%2*2)]
bt = lambda x,y,z,c='a': [rbox(12,18,2.6,2.4,c).at(x,y,z+1.4)]+[cyl(1.4,1).rot('x',90).at(x+k,y-9,z+1.4) for k in (-3.6,3.6)]
rk += bt(27.6,-1,25)+[box(23.4,-7,29,8.4,13,7)]+bt(9.6,1,11)
am = [cyl(7,4).at(82,4,0), cyl(5,7).at(82,4,4), limb((82,4,11),(74,1,32),3.4,2.8), limb((74,1,32),(90,-9,42),2.8,2), limb((90,-9,42),(94,-11,34),1.8,1.6), box(88,-16,31.6,12,10,2), box(88.6,-15.4,23.6,10.8,9,8,'a')]
am += [box(84,-26,0,26,22,2.6)]+[box(84.6+i*8.4,-25.4+j*10.6,2.6+k*8,8,10,7.6) for k in range(2) for i in range(3) for j in range(2) if not (k==1 and i>0)]
A['r04_symb'] = render(rk+am, yaw=26, pitch=18, lines=[])
# 드론 배송: 떠 있는 드론이 줄로 상자를 마당에 내려요
dr = [loft([(-11,[(-1,-.8),(1,-.8),(1,.8),(-1,.8)]),(-6,[(-2.6,-2),(2.6,-2),(2.6,2),(-2.6,2)]),(8,[(-3,-2.4),(3,-2.4),(3,2.4),(-3,2.4)]),(13,[(-1.4,-1),(1.4,-1),(1.4,1),(-1.4,1)])]), box(-1,-22,1.6,6.4,44,1), box(-13,-8,1,3.4,16,.8)]+[box(-9,y-.8,1,22,1.6,1.2) for y in (-13,13)]+[cyl(.7,2).at(x,y,2) for x in (-8,-2,4.6,11.6) for y in (-13,13)]
dr = [m.at(4,-10,66) for m in dr]+pipe([(6,-10,64),(6,-10,27)],.3)+[box(-1,-15,16,14,10,9,'a'), limb((6,-10,25),(6,-10,27.6),1.6,.8)]
hm = [box(34,8,0,52,34,22), P([(-3,22),(26,40),(55,22)],40,5).at(34,0,0), box(68,12,30,7,7,14), box(30,-2,0,18,10,1.4)]
A['r04_drone'] = render(dr+hm, yaw=30, pitch=20, lines=[ct(4+x,-10+y,70.1,4.6) for x in (-8,-2+.001,4.6,11.6)[::3] for y in (-13,13)]+[ct(4+x,-10+y,70.1,4.6) for x in (1.8,) for y in (-13,13)]+[fr(41,0,9,16,7.95,''),fr(58,8,18,9,7.95),L('t',(67,7.95,8),(67,7.95,17)),fr(56,26,9,6,4.95),ct(6,-10,0,9,'t'),ct(6,-10,0,4,'t'),L('t',(-14,-26,0),(86,-26,0))])
# 온: 텔레비전, 꽂아 쓰는 작은 상자와 리모컨
tv = [box(0,0,8,84,2.6,48), box(24,2.6,16,36,3,22), P([(12,8),(14,8),(8,0),(5,0)],3,-1), P([(70,8),(72,8),(79,0),(76,0)],3,-1), rbox(13,13,3.6,3,'a').at(38,-22,0), rbox(5.4,24,2,2).rot('z',-24).at(64,-26,0)]
A['r04_onn'] = render(tv, yaw=20, pitch=22, lines=[fr(1.4,9.6,81.2,45,-.05)]+[fr(5+i*19,14,16.4,11,-.06,'a' if i==1 else 't') for i in range(4)]+[fr(5,29,74,20,-.06), ('',[(38,-.07,34.4),(38,-.07,43.6),(46,-.07,39),(38,-.07,34.4)])]+mv([ct(0,8,2.05,1.7,'a')]+[ct(k*1.3,y,2.05,.5) for k in (-1,1) for y in (3.6,1,-1.6,-4.2)],64,-26,0,R('z',-24))+[('',[(38,-15.5,1.6),(39,-8,1),(44,-3,4),(46,2.6,14)])])
# 조달: 항구 크레인이 컨테이너를 배에서 내려요
qc = [box(x,y,0,3,3,46) for x in (0,22) for y in (0,22)]+[box(0,y,20,25,3,3) for y in (0,22)]+[box(x,0,43,3,25,3) for x in (0,22)]+[box(9,-54,46,2.4,100,3.4), box(14,-54,46,2.4,100,3.4), box(5,14,46,15,14,9), box(10,-1,49,5,3,20)]+[limb((12.6,.4,68),(12.6,-50,49.6),.5,.5),limb((12.6,.4,68),(12.6,42,49.6),.5,.5),limb((12.6,.4,68),(12.6,-26,49.6),.5,.5)]
qc += [box(8,-37,44,9.4,8,2)]+pipe([(12.6,-35.6,44),(12.6,-35.6,33)],.3)+pipe([(12.6,-30.4,44),(12.6,-30.4,33)],.3)+[box(2,-37,24.6,22,8,8.4,'a')]
hl = ext([(-34,-60),(46,-60),(62,-43),(46,-26),(-34,-26)],10,top=[(-36,-61),(48,-61),(68,-43),(48,-25),(-36,-25)]).at(z=-10)
qc += [hl]+[box(-30+i*24,-60+j*8.6,z,22,8,7.4) for i in range(3) for j in range(4) for z in (0,8) if not (i==1 and z) and not (i==2 and z and j>1)]+[box(-34,-62+34,0,.1,.1,.1)]
A['r04_port'] = render(qc, yaw=34, pitch=20, lines=[L('t',(-34,-3,-1),(60,-3,-1))]+[L('t',(4+i*3,-37.05,25.4),(4+i*3,-37.05,32.2)) for i in range(7)])
# ======================================================================= 코스트코
def pallet(x, y, z, w=16, d=16): return [box(x,y,z,w,d,1)]+[box(x+k*(w-2)/2,y,z-1.8,2,d,1.8) for k in range(3)]
# 창고형 매장: 천장까지 쌓은 팔레트 선반 사이 통로, 큰 수레를 미는 사람
rk, ln = [], []
rk += [box(x,y,0,2,2,64,'a') for x in (0,41,82) for y in (0,18)]+[box(0,-.6,z,84,1.4,2.4,'a') for z in (22,43)]
for lv,z in enumerate((1.8,26.2,47.2)):
    for j in range(4):
        h = (14,16,12,15)[(j+lv*3)%4]; x = 3.4+(j%2)*19+(j//2)*41; rk += [box(x,1,z,17,17,h)]+[box(x+k,1,z-1.8,2.4,17,1.8) for k in (0,7.3,14.6)]
        ln += [L('t',(x,.95,z+h*k/2),(x+17,.95,z+h*k/2)) for k in (1,)]+[L('t',(x+k,.95,z),(x+k,.95,z+h)) for k in (5.7,11.3)]
rk += [box(-26,-40+0,1.8,17,17,8), box(-26,-40,0,17,17,1.8)]+[lathe([(3.4,0),(3.6,.6),(3.6,6),(2.8,7),(0,7.2)],20).at(-22+i*8.8,-35.6+j*8.4,9.8) for i in range(2) for j in range(2)]
c, l = cart(30,-24,0,1.6,'',[box(-6,-4,9,7,8,9), box(1,-3.4,9,5,7,7)])
A['r04_cwh'] = render(rk+c+man(7,-24,0,1.95,'',((2.8,-5.4,9),(-2.8,-5.4,9)),90), yaw=24, pitch=17, lines=ln+l+[L('t',(-9,-40.05,5.8),(-26,-40.05,5.8))])
# 유료 회원권: 입구 단말기에 회원 카드를 대요
kd = [cyl(9,2).at(0,0,0), cyl(2.4,34).at(0,0,2), rbox(26,20,4,3).rot('x',38).at(0,0,38)]
Rk = R('x',38); cd = ext(rrect(24,15,1.8),.8,'a').rot('x',38).rot('z',6).at(3,-14,52)
hand = [limb((26,-34,52),(17,-22,51.4),4,3), rbox(9,10,3.4,1.6).rot('x',38).at(14.6,-17.6,49.6), limb((13,-19,51.6),(8,-15.4,53.8),1.3,1.1)]
gt = [box(-34,10,0,8,34,34), box(30,10,0,8,34,34), rbox(24,1.4,20,.4).at(-14,26,8), rbox(24,1.4,20,.4).at(18,26,8)]
A['r04_ccard'] = render(kd+[cd]+hand+gt, yaw=-18, pitch=24, lines=mv([rect(-10,-7,20,14,4.05),ct(0,0,4.06,4.4)],0,0,38,Rk)+mv([rect(-9.6,-5,6,8,.85),L('t',(-1,3.4,.85),(9,3.4,.85)),L('t',(-1,.8,.85),(6,.8,.85)),L('t',(-1,-4.4,.85),(9,-4.4,.85))],3,-14,52,R('z',6)@Rk))
# 커클랜드: 묶음 휴지, 생수 묶음, 견과 통, 올리브유 큰 병
def roll(x,y,z): return [tube(4.6,1.5,10).at(x,y,z)]
ks = [tube(4.6,1.4,10).at(4.6+i*9.3,4.6+j*9.3,k*10.1) for k in range(3) for i in range(4) for j in range(2)]
bt = lambda x,y: lathe([(2.9,0),(3,1),(3,10),(2.6,11),(3,12),(2.8,15),(1.2,18),(1.2,19.6)],18).at(x,y,0)
ks += [bt(48+i*6.2,-17+j*6.2) for i in range(5) for j in range(3)]
ks += [lathe([(8,0),(8.6,1),(8.6,17),(7.8,19)],36).at(52,14,0), cyl(8.8,4,'a').at(52,14,19), lathe([(5,0),(5.6,1),(5.6,22),(4,26),(1.8,30),(1.8,34)],28).at(71,14,0), cyl(2.3,3.4,'a').at(71,14,34)]
A['r04_kirk'] = render(ks, yaw=24, pitch=24, lines=[('',[(-.4,-.4,-.0),(37.6,-.4,0),(37.6,-.4,30.4),(-.4,-.4,30.4),(-.4,-.4,0)])]+[('t',[(44.8,-20.2,7),(76,-20.2,7),(76,-1.6,7)]),('t',[(44.8,-20.2,0),(76,-20.2,0)]),('t',[(44.8,-20.2,0),(44.8,-20.2,7)]),('t',[(76,-20.2,0),(76,-20.2,7)])]+[('t',[(52+8.65*cos(t),14+8.65*sin(t),z) for t in np.linspace(pi,2*pi,16)]) for z in (5,14)])
# 주유소: 넓은 지붕 아래 줄지어 선 주유기와 차
gs = [box(0,0,34,104,56,6), box(-.6,-.6,37,105.2,57.2,1.6,'a')]+[box(x,y,0,3.4,3.4,34) for x in (20,80) for y in (8,42)]+[box(x-5,y,0,14,8,1.4) for x in (18,78) for y in (22,)]
pu = lambda x,y: [box(x,y,1.4,6,4.4,15), box(x-.4,y-.4,16.4,6.8,5.2,2), limb((x+6.4,y+1,9),(x+7.4,y,13),.6,.5)]
gs += [box(14,4,0,16,46,1.2), box(74,4,0,16,46,1.2)]+pu(19,14)+pu(19,28)+pu(79,14)+pu(79,28); gl=[]
p1,S1=car(st,(12.5,49)); q = lambda v:(np.array(v)*.62)
for x,y in ((34,-4),(34,22)):
    p,S_=car(st,(12.5,49)); 
    for m in p: m.v=m.v*.62
    gs += [m.at(x,y+8,0) for m in p]; gl += mv([(c,[tuple(q(v)) for v in pp]) for c,pp in (pane(S_,2,3,.2),pane(S_,3,4),pane(S_,4,5))],x,y+8,0)
A['r04_gas'] = render(gs, yaw=24, pitch=11, lines=gl+[fr(x+1,10,4,4,y-.05) for x in (19,79) for y in (14,28)]+[('a',[(26.6,14,13),(29,11,8),(31,8,6),(35,5,7.4)])])
# ======================================================================= 홈디포
# 매장: 각목과 합판이 꽂힌 선반, 앞에 목재를 실은 평판 수레와 공구
hd_ = [box(x,0,0,2.4,4,60) for x in (0,38,76)]+[box(x,-15,z,2,16,2) for x in (.2,38.2,76.2) for z in (14,30,46)]+[box(0,-16,0,78.4,17,2)]
for z,n,w,t,c in ((16,3,4.4,3.4,''),(32,3,4.4,2.4,''),(48,1,14,1.5,'')): hd_ += [box(-6-(i*7+j*3)%5,-15+i*w*1.06,z+j*t*1.06,88+(i*5+j*4)%6,w,t,c) for i in range(n) for j in range(2 if n>1 else 3)]
hd_ += [box(4+i*9,-14,2,7.6,12,9) for i in range(8)]
fl = [box(14,-48,6,46,20,1.6,'a')]+[tube(2.4,1,1.6).rot('x',90).at(x,y,2.4) for x in (20,54) for y in (-45,-29)]+pipe([(58.6,-46,7),(63,-46,28),(63,-30,28),(58.6,-30,7)],.8,'a')+[box(6,-47+i*4.4,7.6+j*2.4,50,4,2.2) for i in range(3) for j in range(1)]+[cyl(4,7.6).at(50,-31.4,7.6), cyl(4,7.6).at(40,-31.4,7.6)]
A['r04_hdstore'] = render(hd_+fl+man(72,-38,0,1.75,'',((-1,-5.6,14),(3.6,-1,8)),-90), yaw=22, pitch=17, lines=[ct(x,-31.4,15.25,3.2) for x in (40,50)])
# SRS: 붐이 달린 트럭이 지붕널 묶음을 지붕 위로 올려요
trk = [P([(0,5),(0,14),(2,16),(5,25),(16,25),(16,5)],16,-8), box(16,-6,5,58,12,2.6), box(30,-9,7.6,44,18,2)]+[w for x in (9,50,62) for w in wheel(x,-9,4.6)+wheel(x,5,4.6)]+[box(46+i*14,-8+j*8.4,9.6,12.6,7.6,9-(i*3)) for i in range(2) for j in range(2)]
trk += [cyl(4,5).at(23,0,7.6), limb((23,0,12.6),(23,0,28),2.8,2.4), limb((23,0,28),(50,24,54),2.2,1.7,'a'), limb((50,24,54),(76,44,58),1.7,1.2,'a'), limb((24,1.4,16),(35,11,38),1.1,.8)]+pipe([(76,44,58),(76,44,54)],.4)
rf = [box(56,34,0,56,34,24), P([(-4,23),(28,42),(60,23),(57,23),(28,40),(-1,23)],40,31).at(56,0,0), P([(0,23),(28,40),(56,23)],33.6,34.2).at(56,0,0)]
rf = [box(50,34,0,60,34,22), M([(46,30,22),(114,30,22),(114,72,22),(46,72,22),(46,51,40),(114,51,40)],[[3,2,1,0],[0,1,5,4],[2,3,4,5],[0,4,3],[1,2,5]])]
bn = [box(-5,-3.4,0,10,6.8,1.6,'a' if k==2 else '').at(76,44,48.6+k*1.7) for k in range(3)]
sl = lambda x,u: (x,30+21*u,22+18*u+.15)
A['r04_srs'] = render(trk+rf+bn+man(96,44,33,1.05,'',((-4,-4,12),(2.6,-4,8)),0), yaw=22, pitch=20, lines=[('t',[sl(47,u),sl(113,u)]) for u in (.14,.28,.42,.56,.7,.84)]+[('t',[sl(50+i*6+(k%2)*3,k*.14),sl(50+i*6+(k%2)*3,(k+1)*.14)]) for k in range(4) for i in range(11)]+[('',flat([(1.6,-8.05,16.4),(4.8,-8.05,23.6),(11,-8.05,23.6),(11,-8.05,16.4)])),fr(56,5,9,12,33.95),fr(74,0,8,16,33.95),fr(92,5,12,12,33.95)])
MAP = {
 'WMT': {'슈퍼센터': 'r04_super', '월멕스 (멕시코 · 중미)': 'r04_walmex', '그레이트 밸류': 'r04_gv', '온라인 판매': 'r04_ecom', '매장 출발 배송 · 픽업': 'r04_pickup', '샘스클럽': 'r04_sams', '약국 · 건강': 'r04_pharm', '자동화 (심보틱)': 'r04_symb', '드론 배송': 'r04_drone', '온': 'r04_onn', '조달 (미국산 · 중국 · 인도)': 'r04_port'},
 'COST': {'창고형 매장': 'r04_cwh', '유료 회원권': 'r04_ccard', '커클랜드 시그니처': 'r04_kirk', '주유소 · 온라인 · 여행': 'r04_gas'},
 'HD': {'홈디포 매장': 'r04_hdstore', 'SRS · GMS': 'r04_srs'},
 'NKE': {'페가수스': 'r04_peg', '페가수스 플러스 2': 'r04_pegplus', '페가수스 프리미엄': 'r04_pegprem', '보메로 18': 'r04_vom18', '보메로 플러스': 'r04_vomplus', '보메로 프리미엄': 'r04_vomprem', '스트럭처 26': 'r04_struct', '알파플라이 4': 'r04_alpha', '에이펙스': 'r04_apex', '스우시플라이': 'r04_swfly',
  '에어 포스 1': 'r04_af1', '덩크': 'r04_dunk', '에어 조던 1': 'r04_aj1', 'P-6000 · V5 러너': 'r04_p6000', '케이틀린 원': 'r04_cait', '척 테일러 (컨버스)': 'r04_chuck',
  '축구 유니폼 · 축구화': 'r04_boot', '의류 — 스튜디오 플리스 · 나이키 프로': 'r04_wear', '나이키 마인드 · 하이퍼슬라이드': 'r04_slide', '러닝': 'r04_run', '농구': 'r04_hoop', '축구': 'r04_goal', '협력 공장': 'r04_factory', '직영 매장 · 앱': 'r04_store'},
}
