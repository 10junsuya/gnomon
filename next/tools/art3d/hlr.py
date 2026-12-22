"""입체 모형을 가려진 선까지 계산해서 선 그림(SVG path)으로 바꿔요. 부품: 상자, 밀어낸 판, 돌려 깎은 몸통.
좌표는 x 오른쪽, y 뒤쪽, z 위쪽. 선 종류: '' 보통, 't' 가는 선, 'a' 강조색."""
import numpy as np, ctypes as _ct, hashlib as _hs, os as _os, pathlib as _pl, pickle as _pk, subprocess as _sp, tempfile as _tf
from math import cos, sin, pi, radians
# 가려진 점 찾기는 C 로 계산하고(없으면 numpy), 한 번 그린 그림은 모양이 같으면 다시 계산하지 않아요
_DIR = _pl.Path(_tf.gettempdir())/'art3d-cache'; _DIR.mkdir(exist_ok=True)
_SRC = r"""void vis(const double*q,long n,const double*T,long m,double eps,unsigned char*out){const double g=1e-4;
#define NB 64
for(long i=0;i<n;i++){double X=q[3*i],Y=q[3*i+1],Z=q[3*i+2]-eps;out[i]=1;for(long j=0;j<m;j++){const double*t=T+14*j;if(X<t[10]||X>t[11]||Y<t[12]||Y>t[13])continue;
double dx=X-t[6],dy=Y-t[7],u=((t[4]-t[7])*dx+(t[6]-t[3])*dy)/t[9],v=((t[7]-t[1])*dx+(t[0]-t[6])*dy)/t[9],w=1-u-v;if(u>g&&v>g&&w>g&&u*t[2]+v*t[5]+w*t[8]<Z){out[i]=0;break;}}}}"""
def _lib():
    so = _DIR/('vis-'+_hs.sha1(_SRC.encode()).hexdigest()[:10]+'.so')
    try:
        if not so.exists():
            c = _DIR/f'vis{_os.getpid()}.c'; c.write_text(_SRC); tmp = str(so)+str(_os.getpid()); _sp.run(['gcc', '-O3', '-shared', '-fPIC', '-o', tmp, str(c)], check=True, capture_output=True); _os.replace(tmp, so); c.unlink()
        f = _ct.CDLL(str(so)).vis; f.argtypes = [_ct.c_void_p, _ct.c_long, _ct.c_void_p, _ct.c_long, _ct.c_double, _ct.c_void_p]; f.restype = None; return f
    except Exception: return None
_VIS = _lib()
def R(ax, deg):
    c, s = cos(radians(deg)), sin(radians(deg)); return np.array({'x': [[1,0,0],[0,c,-s],[0,s,c]], 'y': [[c,0,s],[0,1,0],[-s,0,c]], 'z': [[c,-s,0],[s,c,0],[0,0,1]]}[ax], float)
class M:
    """삼각형 묶음 하나 (부품)"""
    def __init__(s, v, f, cls='', crease=28): s.v = np.array(v, float); s.f = [list(x) for x in f]; s.cls = cls; s.crease = crease
    def rot(s, ax, d, o=(0,0,0)): o = np.array(o, float); s.v = (s.v-o) @ R(ax, d).T + o; return s
    def at(s, x=0, y=0, z=0): s.v = s.v + np.array([x,y,z], float); return s
    def sc(s, x=1, y=1, z=1): s.v = s.v*np.array([x,y,z], float); return s if x*y*z > 0 else M(s.v, [f[::-1] for f in s.f], s.cls, s.crease)
    def cp(s): return M(s.v.copy(), s.f, s.cls, s.crease)
def ext(poly, h, cls='', crease=28, top=None):
    """xy 평면의 다각형을 z 로 h 만큼 밀어내요. top: 윗면 다각형(점 수 같음)"""
    p = [tuple(q) for q in poly]; a = sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))
    t = [tuple(q) for q in (top or poly)]
    if a < 0: p = p[::-1]; t = t[::-1]
    n = len(p); return M([(x,y,0) for x,y in p]+[(x,y,h) for x,y in t], [list(range(n))[::-1], list(range(n,2*n))]+[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)], cls, crease)
def box(x, y, z, w, d, h, cls=''): return ext([(x,y),(x+w,y),(x+w,y+d),(x,y+d)], h, cls).at(z=z)
def rrect(w, d, r, n=5): return [(sx*(w/2-r)+r*cos(a), sy*(d/2-r)+r*sin(a)) for sx,sy,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)) for a in [radians(a0+90*k/n) for k in range(n+1)]]
def rbox(w, d, h, r=2, cls=''): return ext(rrect(w,d,r), h, cls)
def lathe(prof, n=40, cls='', crease=28, ax='z'):
    """(반지름, 높이) 옆모습을 z 축 둘레로 돌려요. ax='x' 면 x 축으로 눕혀요"""
    v, f, m = [], [], len(prof)
    for r, z in prof: v += [(max(r,1e-3)*cos(2*pi*k/n), max(r,1e-3)*sin(2*pi*k/n), z) for k in range(n)]
    for i in range(m-1):
        for k in range(n): f.append([i*n+k, i*n+(k+1)%n, (i+1)*n+(k+1)%n, (i+1)*n+k])
    closed = tuple(prof[0]) == tuple(prof[-1])   # 고리는 막지 않아요
    if prof[0][0] > .01 and not closed: f.append(list(range(n))[::-1])
    if prof[-1][0] > .01 and not closed: f.append([(m-1)*n+k for k in range(n)])
    o = M(v, f, cls, crease); return o.rot('y', 90) if ax == 'x' else o
def cyl(r, h, cls='', n=36, ax='z'): return lathe([(r,0),(r,h)], n, cls, ax=ax)
def tube(ro, ri, h, cls='', n=36, ax='z'): return lathe([(ri,0),(ro,0),(ro,h),(ri,h),(ri,0)], n, cls, ax=ax) if ri else cyl(ro,h,cls,n,ax)
def render(parts, yaw=35, pitch=24, w=120, h=80, pad=4, lines=(), step=.35):
    parts, lines = list(parts), [(c, [tuple(map(float, q)) for q in p]) for c, p in lines]; hh = _hs.sha1(repr((yaw, pitch, w, h, pad, step, lines)).encode())
    for m in parts: hh.update(np.asarray(m.v, float).tobytes()); hh.update(repr((m.f, m.cls, m.crease)).encode())
    f = _DIR/('one-'+hh.hexdigest()[:24])
    if f.exists(): return f.read_text()
    o = _render(parts, yaw, pitch, w, h, pad, lines, step); tmp = _DIR/(f.name+str(_os.getpid())); tmp.write_text(o); _os.replace(tmp, f); return o
def _render(parts, yaw, pitch, w, h, pad, lines, step):
    """lines: [(cls, [(x,y,z)...])] 표면에 덧그리는 선"""
    V = R('x', 90-pitch).T if False else None
    a, e = radians(yaw), radians(pitch)
    right = np.array([cos(a), sin(a), 0]); fwd = np.array([-sin(a)*cos(e), cos(a)*cos(e), -sin(e)]); up = np.cross(right, fwd)
    B = np.stack([right, up, fwd])
    P = [m.v @ B.T for m in parts]; L = [(c, np.array(p, float) @ B.T) for c, p in lines]
    al = np.concatenate(P+[l for _, l in L]); lo, hi = al[:,:2].min(0), al[:,:2].max(0); k = min((w-2*pad)/(hi-lo)[0], (h-2*pad)/(hi-lo)[1]); mid = (lo+hi)/2
    def scr(p): q = p.copy(); q[:,0] = (p[:,0]-mid[0])*k+w/2; q[:,1] = h/2-(p[:,1]-mid[1])*k; q[:,2] = p[:,2]*k; return q
    P = [scr(p) for p in P]; L = [(c, scr(p)) for c, p in L]
    T = np.concatenate([np.array([[p[f[0]],p[f[i]],p[f[i+1]]] for f in m.f for i in range(1,len(f)-1)]) for m, p in zip(parts, P)])
    a0, b0, c0 = T[:,0], T[:,1], T[:,2]; den = (b0[:,1]-c0[:,1])*(a0[:,0]-c0[:,0])+(c0[:,0]-b0[:,0])*(a0[:,1]-c0[:,1]); ok = np.abs(den) > 1e-7; a0,b0,c0,den = a0[ok],b0[ok],c0[ok],den[ok]
    X3, Y3 = np.stack([a0[:,0], b0[:,0], c0[:,0]]), np.stack([a0[:,1], b0[:,1], c0[:,1]])
    TT = np.ascontiguousarray(np.column_stack([a0, b0, c0, den, X3.min(0), X3.max(0), Y3.min(0), Y3.max(0)]))
    def vis(q, eps=.22):
        if _VIS: q = np.ascontiguousarray(q, float); o = np.zeros(len(q), np.uint8); _VIS(q.ctypes.data, len(q), TT.ctypes.data, len(TT), eps, o.ctypes.data); return o.astype(bool)
        out = np.ones(len(q), bool)
        for i in range(0, len(q), 400):
            x = q[i:i+400,None,:]; u = ((b0[:,1]-c0[:,1])*(x[:,:,0]-c0[:,0])+(c0[:,0]-b0[:,0])*(x[:,:,1]-c0[:,1]))/den; v = ((c0[:,1]-a0[:,1])*(x[:,:,0]-c0[:,0])+(a0[:,0]-c0[:,0])*(x[:,:,1]-c0[:,1]))/den; t = 1-u-v
            z = u*a0[:,2]+v*b0[:,2]+t*c0[:,2]; g = 1e-4; out[i:i+400] = ~((u>g)&(v>g)&(t>g)&(z < x[:,:,2]-eps)).any(1)
        return out
    segs = []
    for m, p in zip(parts, P):
        nr = []
        for f in m.f:
            q = p[f]; nn = np.zeros(3)
            for i in range(len(f)): nn += np.cross(q[i], q[(i+1)%len(f)])
            nr.append(nn/(np.linalg.norm(nn)+1e-12))
        E = {}
        for i, f in enumerate(m.f):
            for j in range(len(f)): x, y = f[j], f[(j+1)%len(f)]; E.setdefault((min(x,y),max(x,y)), []).append(i)
        cc = cos(radians(m.crease)); ch = {}
        for (x, y), fs in E.items():
            if np.linalg.norm(p[x]-p[y]) < 1e-3: continue
            if len(fs) == 2:
                n1, n2 = nr[fs[0]], nr[fs[1]]; s1, s2 = n1[2], n2[2]
                sil = (s1 > 1e-6) != (s2 > 1e-6); cr = n1@n2 < cc
                if not (sil or cr): continue
                kind = m.cls or ('' if sil else 't')
            else: kind = m.cls
            segs.append((kind, p[x], p[y]))
    for c, p in L: segs += [(c, p[i], p[i+1]) for i in range(len(p)-1)]
    runs = {}
    for c, x, y in segs:
        n = max(2, int(np.linalg.norm((y-x)[:2])/step)+2); t = np.linspace(0, 1, n)[:,None]; q = x+(y-x)*t; mm = vis((q[:-1]+q[1:])/2); i = 0
        while i < n-1:
            if mm[i]:
                j = i
                while j < n-1 and mm[j]: j += 1
                runs.setdefault(c, []).append((q[i][:2], q[j][:2])); i = j
            else: i += 1
    out = []
    for c, rs in runs.items():   # 이어지는 토막을 한 선으로
        key = lambda p: (round(p[0]*8), round(p[1]*8)); adj = {}; seen = set(); uniq = []
        for r in rs:
            q = tuple(sorted((key(r[0]), key(r[1]))))
            if q in seen or np.linalg.norm(r[0]-r[1]) < .12: continue
            seen.add(q); uniq.append(r)
        for i, r in enumerate(uniq):
            for e2 in (0,1): adj.setdefault(key(r[e2]), []).append((i, e2))
        used = set(); d = []
        for i, r in enumerate(uniq):
            if i in used: continue
            used.add(i); ch2 = [r[0], r[1]]
            for endi in (1, 0):
                while True:
                    tip = ch2[-1] if endi else ch2[0]; nx = [(j, e2) for j, e2 in adj[key(tip)] if j not in used]
                    if not nx: break
                    pv = ch2[-2] if endi else ch2[1]; dr = (tip-pv)/(np.linalg.norm(tip-pv)+1e-9)
                    best = max(nx, key=lambda je: float(((uniq[je[0]][1-je[1]]-uniq[je[0]][je[1]])/(np.linalg.norm(uniq[je[0]][1]-uniq[je[0]][0])+1e-9))@dr)); j, e2 = best; used.add(j); q = uniq[j][1-e2]
                    ch2 = ch2+[q] if endi else [q]+ch2
            s = [ch2[0]]                     # 곧은 데는 점을 줄여요
            for a1, b1 in zip(ch2[1:-1], ch2[2:]):
                u1, u2 = a1-s[-1], b1-a1
                if abs(u1[0]*u2[1]-u1[1]*u2[0]) > .01*(np.linalg.norm(u1)*np.linalg.norm(u2))+1e-9: s.append(a1)
            s.append(ch2[-1]); d.append('M'+'L'.join(f'{q[0]:.1f} {q[1]:.1f}' for q in s))
        if d: out.append(f'<path{" class=%s" % chr(34)+c+chr(34) if c else ""} d="{"".join(d)}"/>')
    return ''.join(sorted(out))
def loft(secs, cls='', crease=28):
    """x 를 따라 바뀌는 단면(점 수가 같은 y,z 다각형)을 이어요. secs: [(x, [(y,z)...])]"""
    n = len(secs[0][1]); v = [(x,y,z) for x, p in secs for y, z in p]; f = [[i*n+k, i*n+(k+1)%n, (i+1)*n+(k+1)%n, (i+1)*n+k] for i in range(len(secs)-1) for k in range(n)]
    f += [list(range(n))[::-1], [(len(secs)-1)*n+k for k in range(n)]]; return M(v, f, cls, crease)
def flat(p3, off=(0,0,0)): return [tuple(np.array(q, float)+np.array(off, float)) for q in list(p3)+[p3[0]]]
def ringx(x, r, y=0, z=0, n=36): return [(x, y+r*cos(2*pi*i/n), z+r*sin(2*pi*i/n)) for i in range(n+1)]
def ringz(z, r, x=0, y=0, n=36): return [(x+r*cos(2*pi*i/n), y+r*sin(2*pi*i/n), z) for i in range(n+1)]
