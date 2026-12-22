"""퀀티넘 · 자나두 · 인플렉션 · 퀀텀컴퓨팅 (quantum.py 에 없는 것만 새로)"""
from hlr import *
from famous import limb
from chips import L, rect, fr, sd
A = {}
T = np.linspace(0, 2*pi, 25)
cz = lambda x, y, z, r, c='t', n=24: (c, [(x+r*cos(t), y+r*sin(t), z) for t in np.linspace(0, 2*pi, n)])
cy_ = lambda x, y, z, r, c='t', n=24: (c, [(x+r*cos(t), y, z+r*sin(t)) for t in np.linspace(0, 2*pi, n)])
sph = lambda r, cls='': lathe([(r*sin(a), -r*cos(a)) for a in np.linspace(0, pi, 11)], 22, cls, 40)
def coil(R0, h, n, z0=0, cls='t'): return (cls, [(R0*cos(t), R0*sin(t), z0+h*t/(2*pi*n)) for t in np.linspace(0, 2*pi*n, 24*n)])
# ===== 퀀티넘
# 이온 길 칩: 십자 교차로와 그 위에 뜬 이온
tr = [box(-40, -30, 0, 80, 60, 2), box(-40, -30, 2, 36, 26, 1.6), box(4, -30, 2, 36, 26, 1.6), box(-40, 4, 2, 36, 26, 1.6), box(4, 4, 2, 36, 26, 1.6)]
tr += [sph(1.9, 'a').at(x, 0, 7) for x in (-32, -26, -15, 13, 19, 32)]+[sph(1.9, 'a').at(0, y, 7) for y in (-22, 16)]
seg = [L('t', (s*(8+i*5), y, 3.65), (s*(8+i*5), y+w*8, 3.65)) for s in (-1, 1) for i in range(7) for y, w in ((-4, -1), (4, 1))]+[L('t', (s*4, y*(8+i*5), 3.65), (s*12, y*(8+i*5), 3.65)) for s in (-1, 1) for y in (-1, 1) for i in range(5)]
A['qbtrap'] = render(tr, yaw=-28, pitch=36, lines=seg+[L('', (s*40, y*12, 3.65), (s*12, y*12, 3.65), (s*12, y*30, 3.65)) for s in (-1, 1) for y in (-1, 1)])
# H2: 경주 트랙 모양 이온 길
def oval(a, r, z, c, n=20): return (c, [(a+r*cos(t), r*sin(t), z) for t in np.linspace(-pi/2, pi/2, n)]+[(-a+r*cos(t), r*sin(t), z) for t in np.linspace(pi/2, 3*pi/2, n)]+[(a, -r, z)])
A['qbh2'] = render([box(-46, -28, 0, 92, 56, 2.4), box(-38, -21, 2.4, 76, 42, 1.4)]+[sph(1.7, 'a').at(-18+i*5.2, s*14, 6.4) for i in range(8) for s in (-1, 1)], yaw=-24, pitch=42, lines=[oval(21, r, 3.85, c) for r, c in ((17, ''), (15.3, 't'), (12.7, 't'), (11, ''))]+[L('t', (-20+i*5, s*17, 3.85), (-20+i*5, s*20.6, 3.85)) for i in range(9) for s in (-1, 1)]+[L('t', (-43+i*6, s*25, 2.45), (-40+i*6, s*25, 2.45)) for i in range(15) for s in (-1, 1)])
# GPU 해독: 이온 칩이 든 진공 통과 GPU 판
def gpu(x, y):
    p = [box(x, y, 0, 46, 40, 2), box(x+12, y+9, 2, 22, 22, 1.6, 'a')]+[box(x+4+(i//3)*34, y+6+(i % 3)*10, 2, 5, 8, 2.4) for i in range(6)]
    return p, [rect(x+15, y+12, 16, 16, 3.65)]+[L('t', (x+2+i*3.4, y+38.4, 2.05), (x+2+i*3.4, y+36.4, 2.05)) for i in range(13)]+[L('t', (x+15+i*4, y+12, 3.66), (x+15+i*4, y+28, 3.66)) for i in range(1, 4)]
g, gl = gpu(26, -20)
va = [cyl(17, 5, n=48).at(-22, 0, 0), cyl(14, 14, n=48).at(-22, 0, 5), cyl(17, 3, n=48).at(-22, 0, 19), cyl(8, 1.4, 'a').at(-22, 0, 22)]+[tube(4, 2.6, 4).rot('x', 90).at(-22, -13.4, 12)]+[cyl(1, 1.2, n=10).at(-22+14.8*cos(a), 14.8*sin(a), 22) for a in np.arange(12)*pi/6]
A['qbgpu'] = render(va+g, yaw=-24, pitch=32, lines=gl+[('', [(-6+32*u, -4+k*4, 9*(1-u)**2+2+8*u*(1-u)) for u in np.linspace(0, 1, 16)]) for k in (0, 2)]+[('a', [(-6+32*u, 0, 9*(1-u)**2+2+8*u*(1-u)) for u in np.linspace(0, 1, 16)])])
# 구피 · 티켓: 긴 회로가 짧은 회로로
def circ(x0, w, z0, gates, cx, c=''):
    o = [L('t', (x0, -.05, z0+i*8), (x0+w, -.05, z0+i*8)) for i in range(4)]
    o += [fr(x0+x-2.4, z0+q*8-2.4, 4.8, 4.8, -.07, c) for x, q in gates]
    for x, a, b in cx: o += [L(c, (x0+x, -.06, z0+a*8), (x0+x, -.06, z0+b*8)), cy_(x0+x, -.08, z0+a*8, 1.1, c, 10), cy_(x0+x, -.08, z0+b*8, 2, c, 14)]
    return o
A['qbguppy'] = render([box(-2, 0, 38, 92, 3, 34), box(22, 0, 0, 44, 3, 32)], yaw=16, pitch=12, lines=circ(3, 82, 43, [(6, 0), (6, 3), (22, 1), (38, 2), (54, 0), (54, 3), (72, 1)], [(14, 0, 1), (14, 3, 2), (30, 1, 2), (46, 0, 1), (46, 3, 2), (63, 1, 2), (78, 0, 3)])+circ(26, 36, 4, [(6, 1), (28, 2)], [(13, 0, 1), (20, 3, 2)], 'a')+[L('', (0, -.05, 38), (22, -.05, 32)), L('', (88, -.05, 38), (66, -.05, 32))])
# 인퀀토: 벤젠 고리와 위아래 전자 구름
ri = lambda r, z=0: [(r*cos(pi/6+k*pi/3), r*sin(pi/6+k*pi/3), z) for k in range(6)]
C, H_ = ri(16), ri(27)
mo = [sph(3.8).at(*c) for c in C]+[sph(2.5).at(*h) for h in H_]+[limb(C[k], C[(k+1) % 6], 1, 1) for k in range(6)]+[limb(C[k], H_[k], .8, .8) for k in range(6)]
A['qbinq'] = render(mo+[tube(20, 11, 3, 'a', 48).at(0, 0, 9)], yaw=14, pitch=30, lines=[('a', [(q*cos(t), q*sin(t), -10) for t in T]) for q in (11, 20)]+[cz(0, 0, 12.05, 15.5, 'a', 40)])
# 퀀텀 오리진: 난수 열쇠가 들어가는 라우터
ro = [rbox(64, 38, 9, 4).at(0, 0, 0)]+[limb((x, 17, 8), (x*1.12, 21, 38), 1.5, 1.2) for x in (-26, -9, 9, 26)]+[box(-9, -9, 9, 18, 18, 2.6, 'a')]
A['qborigin'] = render(ro, yaw=-24, pitch=28, lines=[fr(-26+i*8, 2.6, 6, 4, -19.05) for i in range(4)]+[cy_(12+i*5, -19.05, 4.6, 1) for i in range(4)]+[L('t', (-6.6+j*3.6+(i*j % 2), -6.4+i*2.1, 11.65), (-6.6+j*3.6+(i*j % 2)+(1.2 if (i+j) % 3 else 2.4), -6.4+i*2.1, 11.65)) for i in range(7) for j in range(4)]+[L('t', (-28+i*3.6, 6, 9.05), (-28+i*3.6, 14, 9.05)) for i in range(5)]+[L('t', (14+i*3.6, 6, 9.05), (14+i*3.6, 14, 9.05)) for i in range(5)])
# ===== 자나두
# 보레알리스: 크기가 다른 광섬유 고리 셋을 차례로 지나는 빛
lo = [box(-48, -16, 0, 96, 32, 2.4)]; ll = []
for x, r, n in ((-30, 7, 1), (-6, 10, 2), (24, 14, 6)):
    h = 1.6*n; lo += [tube(r, r-1.6, h, n=48).at(x, 2, 6), box(x-2.6, -13, 2.4, 5.2, 5.2, 4)]+[cyl(.8, 4, n=8).at(x+(r-.8)*cos(a), 2+(r-.8)*sin(a), 2.4) for a in (.5, 2.6, 4.7)]
    ll += [cz(x, 2, 6+k*1.6, r+.05, 't', 40) for k in range(1, n)]
ll += [('a', [(-60, -10.4, 5), (48, -10.4, 5)])]+[('a', [(-60+i*5+2*u, -10.4, 5+3.4*np.exp(-((u-.5)/.18)**2)) for u in np.linspace(0, 1, 12)]) for i in range(3)]
A['qbloop'] = render(lo+[box(48, -15, 0, 10, 9, 10)], yaw=-22, pitch=34, lines=ll)
# 초전도 실선 감지기: 구불구불한 선과 위에서 내려오는 광섬유
me = [(-11, -11, 3.05)]
for i in range(12):
    y = -11+i*2; me += [(11 if i % 2 == 0 else -11, y, 3.05), (11 if i % 2 == 0 else -11, y+2, 3.05)]
A['qbsnspd'] = render([box(-26, -22, 0, 52, 44, 3), box(-25, -20, 3, 9, 40, .6), box(16, -20, 3, 9, 40, .6), cyl(3.4, 16, n=30).at(0, 0, 15), cyl(1.6, 14, n=20).at(0, 0, 31)], yaw=-30, pitch=34, lines=[('', me[:-1]), cz(0, 0, 3.1, 13.5, 't', 40), L('', (-11, -11, 3.05), (-16, -11, 3.05)), L('', (-11, 11, 3.05), (-16, 11, 3.05)), L('a', (0, 0, 15), (0, 0, 3.2)), cz(0, 0, 3.12, 3.4, 'a')])
# ===== 인플렉션
# 양자 코어: 공기를 뺀 유리 상자와 레이저, 가운데 원자
ce = [cyl(12, 3, n=44), cyl(8, 9, n=40).at(0, 0, 3), cyl(12, 3, n=44).at(0, 0, 12)]
gl_ = lambda a, b, h: [L('', *[(x, y, z) for x, y in ((-a, -b), (a, -b), (a, b), (-a, b), (-a, -b))]) for z in h]
A['qbcell'] = render(ce+[box(-54, -4, 25, 22, 8, 9), box(32, -4, 25, 22, 8, 9)], yaw=-24, pitch=20, lines=gl_(8, 8, (15, 45))+gl_(6.8, 6.8, (16, 44))+[L('', (x, y, 15), (x, y, 45)) for x in (-8, 8) for y in (-8, 8)]+[L('a', (-32, 0, 29.5), (32, 0, 29.5)), L('a', (0, 0, 60), (0, 0, 15))]+[(c, [(x+.9*cos(t), 0, z+.9*sin(t)) for t in np.linspace(0, 2*pi, 10)]) for x in (-4, -1.4, 1.4, 4) for z in (26, 28.6, 31.2, 33.8) for c in ('a',)])
# 관성 센서: 세 방향으로 직각인 관과 갈라졌다 모이는 원자
ine = [rbox(26, 26, 26, 3)]+[tube(7, 5.4, 20).rot('y', 90).at(13, 0, 13), tube(7, 5.4, 20).rot('x', 90).at(0, -13, 13), tube(7, 5.4, 16).at(0, 0, 26), tube(9, 5.4, 2.4).rot('y', 90).at(33, 0, 13), tube(9, 5.4, 2.4).rot('x', 90).at(0, -33, 13), tube(9, 5.4, 2.4).at(0, 0, 42), box(-20, -20, -5, 40, 40, 5)]
A['qbinert'] = render(ine, yaw=-36, pitch=26, lines=[L('a', (35.6, 0, 13), (56, 0, 13)), L('a', (0, -35.6, 13), (0, -56, 13)), L('a', (0, 0, 44.6), (0, 0, 60))]+[L('a', (56, 0, 13), (52, 0, 15.6)), L('a', (56, 0, 13), (52, 0, 10.4)), L('a', (0, -56, 13), (0, -52, 15.6)), L('a', (0, -56, 13), (0, -52, 10.4)), L('a', (0, 0, 60), (-2.6, 0, 56)), L('a', (0, 0, 60), (2.6, 0, 56))]+[cz(x, y, .05, 1.2, 't', 10) for x in (-17, 17) for y in (-17, 17)])
# ===== 퀀텀컴퓨팅
# 빛 진동계: 삼각대 위 광학 머리와 떨리는 판
vb = [box(-16, -8, 34, 30, 16, 14), lathe([(5, 0), (6.4, 0), (6.4, 9), (5, 9), (5, 0)], 36, ax='x').at(14, 0, 41), cyl(3, 5).at(0, 0, 29)]+[limb((0, 0, 30), (18*cos(a), 18*sin(a), 0), 1.2, .9) for a in (.6, 2.7, 4.7)]
wob = [('a' if k == 1 else 't', [(66+(k-1)*3*sin(pi*z/40), -13, 21+z) for z in np.linspace(0, 40, 24)]) for k in (0, 1, 2)]
A['qbvib'] = render(vb+[box(64, -13, 21, 2, 26, 40), box(58, -15, 17, 14, 30, 4)], yaw=-28, pitch=16, lines=wob+[L('a', (23, 0, 41), (64, 0, 41)), fr(-13, 37, 16, 8, -8.05), ('t', [(-13+16*u, -8.06, 41+3*sin(u*6*pi)*np.exp(-2*u)) for u in np.linspace(0, 1, 50)])])
# 라이다: 창이 난 상자에서 나간 빛 점들이 나무에 닿음
rng = [(62-11.3*cos(b)*cos(c), 11.3*sin(c)*cos(b), 27+10.8*sin(b)) for b in (-.7, -.35, 0, .35, .7) for c in (-.55, -.95, -1.35, -1.75)]
ld = [rbox(26, 26, 20, 3).at(0, 0, 4), box(12.4, -10, 8, 1.4, 20, 12, 'a'), box(-8, -8, 0, 16, 16, 4), limb((62, 0, 0), (62, 0, 17), 2, 1.5), sph(11).sc(1, 1, .95).at(62, 0, 27)]
A['qblidar'] = render(ld, yaw=38, pitch=20, lines=[('t', [(14, 0, 14), p]) for p in rng[::3]]+[cy_(x, y, z, .8, 'a', 8) for x, y, z in rng]+[L('t', (-8, -13.05, 8+i*3), (8, -13.05, 8+i*3)) for i in range(5)]+[cz(62, 0, 0, 9, 't', 24)])
# 누크립트: 가운데 얽힌 빛 상자에서 양쪽 감지기로
en = [box(-17, -11, 0, 34, 22, 12), box(-62, -9, 0, 20, 18, 10), box(42, -9, 0, 20, 18, 10)]
A['qbent'] = render(en, yaw=-14, pitch=30, lines=[cy_(-8+i*8, -11.05, 6, 2, 't', 14) for i in range(3)]+[rect(-13, -7, 26, 14, 12.05)]+[('', [(s*(17+25*u), 0, 6-5*sin(pi*u)) for u in np.linspace(0, 1, 20)]) for s in (-1, 1)]+[('a', [(s*(17+25*u)+1.5*cos(t), 0, 6-5*sin(pi*u)+1.5*sin(t)) for t in np.linspace(0, 2*pi, 12)]) for s in (-1, 1) for u in (.3, .7)]+[fr(x+3, 3, 9, 4.4, -9.05, 'a') for x in (-62, 42)]+[cy_(x+16, -9.05, 5, 1.4, 't', 12) for x in (-62, 42)]+[('a', [(20*cos(t)*.42, 7*sin(t)*cos(t), 12.06) for t in np.linspace(0, 2*pi, 50)])])
# 에뮤코어: 커다란 회로 칩과 방열판이 있는 작은 보드
em = [box(0, 0, 0, 74, 46, 1.6), box(25, 12, 1.6, 22, 22, 2)]+[box(26+i*3.4, 12.6, 3.6, 1.4, 20.8, 6) for i in range(6)]+[box(4, -1, 1.6, 10, 9, 7), box(17, -1, 1.6, 10, 5, 5), box(30, -1, 1.6, 7, 6, 4), box(56, 14, 1.6, 7, 14, 1.6, 'a'), box(65, 14, 1.6, 7, 14, 1.6, 'a')]+[cyl(.8, 5, n=8).at(4+i*3, 43, 1.6) for i in range(20)]
A['qbemu'] = render(em, yaw=-30, pitch=34, lines=[L('t', (47, 15+i*3, 1.65), (56, 15+i*3, 1.65)) for i in range(5)]+[L('t', (26+i*4, 34, 1.65), (22+i*6, 41, 1.65)) for i in range(6)]+[rect(6, 14, 12, 12, 1.65), rect(8, 16, 8, 8, 1.65)]+[cz(x, y, 1.65, 1.4, 't', 10) for x in (3, 71) for y in (11, 39)])
MAP = {}
