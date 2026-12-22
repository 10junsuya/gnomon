"""아날로그디바이스 · NXP 고쳐 쓰며 새로 넣은 항목"""
from hlr import *
from chips import L, rect, fr, sd
A = {}
T = np.linspace(0, 2*pi, 25)
cz = lambda x, y, z, r, c='t', a=0, b=2*pi, n=25: (c, [(x+r*cos(t), y+r*sin(t), z) for t in np.linspace(a, b, n)])
# 기준 전압 칩: 둥근 금속 통에 다리 여덟 개, 뚜껑을 들어 안의 칩과 데우는 선을 보여요
an = np.arange(8)*pi/4+pi/8
can = [lathe([(0, 0), (17, 0), (17, 2), (0, 2)], 60), box(-5, -5, 2, 10, 10, 1.4, 'a')]
can += [cyl(.8, 26, '', 12).at(10.6*cos(a), 10.6*sin(a), -26) for a in an]+[cyl(1.2, 1.6, '', 14).at(10.6*cos(a), 10.6*sin(a), 2) for a in an]
can += [lathe([(13.4, 0), (15.4, 0), (15.4, 1.2), (14, 1.8), (14, 17), (13, 18), (0, 18)], 60).at(0, 0, 25), box(16, -2, 0, 4, 4, 2).rot('z', -100)]
hz = []
for i in range(5): hz += [(-3.6 if i % 2 else 3.6, -3.6+i*1.8), (3.6 if i % 2 else -3.6, -3.6+i*1.8)]
A['fcref'] = render(can, yaw=-24, pitch=26, lines=[('a', [(x, y, 3.45) for x, y in hz])]+[('t', [(4.6*cos(a), 4.6*sin(a), 3.5), (7.6*cos(a), 7.6*sin(a), 5.6), (10.6*cos(a), 10.6*sin(a), 3.7)]) for a in an])
# 절연 칩: 떨어진 두 칩 사이를 겹친 코일 한 쌍씩이 이어요
iso = [box(0, 0, 0, 34, 44, 2), box(48, 0, 0, 34, 44, 2), box(6, 8, 2, 20, 28, 1.6), box(56, 8, 2, 20, 28, 1.6)]
iso += [lathe([(1.4, 0), (2.9, 0), (2.9, .7), (1.4, .7), (1.4, 0)], 32, 'a' if k else '').at(62, 12.2+j*6.6, 3.7+k*4.6) for j in range(4) for k in (0, 1)]
iso += [box(-9, 3+j*10.6, 0, 9, 4, 1.4) for j in range(4)]+[box(82, 3+j*10.6, 0, 9, 4, 1.4) for j in range(4)]
A['fciso'] = render(iso, yaw=-26, pitch=40, lines=[('a', [(23, 12.2+j*6.6, 3.65)]+[(23+36*u, 12.2+j*6.6, 3.65+5*u+6*sin(pi*u)) for u in np.linspace(.03, 1, 14)]) for j in range(4)]+[('t', [(41, y, 0), (41, y+3, 0)]) for y in np.arange(-6, 50, 5.6)])
# 정밀 변환기: 지진계. 기둥에 매단 추와 돌아가는 기록 원통
sm = [box(0, 0, 0, 84, 40, 4), box(4, 16, 4, 5, 8, 46), box(9, 18.6, 14, 34, 2.8, 2.8), lathe([(0, 0), (8, 0), (8, 11), (0, 11)], 44).at(34, 20, 10), lathe([(0, 0), (12, 0), (12, 32), (0, 32)], 56).rot('x', -90).at(66, 4, 21), box(62, 1, 4, 8, 3, 19), box(62, 36, 4, 8, 3, 19), box(42, 19.4, 20.4, 12, 1.2, 1.2, 'a')]
drum = lambda th, y: (66-12.05*cos(th), y, 21+12.05*sin(th))
A['fcprec'] = render(sm, yaw=-34, pitch=30, lines=[L('', (8, 20, 49), (34, 20, 21))]+[('a' if k == 3 else 't', [drum(th, 8+k*4+2*sin(th*22)*np.exp(-((th-1.1)/.4)**2)*(1 if k == 3 else .15)) for th in np.linspace(0, 2.6, 150)]) for k in range(7)])
# 구역 제어기: 차 한쪽 구석 상자 하나로 등, 바퀴, 문, 스피커 선이 모여요
def hose(pts, r=1, cls='', n=10):
    p = [np.array(q, float) for q in pts]; v = []; f = []; up = np.array([.13, .31, .94])
    for i, q in enumerate(p):
        d = p[min(i+1, len(p)-1)]-p[max(i-1, 0)]; d /= np.linalg.norm(d); a = np.cross(d, up); a /= np.linalg.norm(a); b = np.cross(d, a)
        v += [q+r*(a*cos(2*pi*k/n)+b*sin(2*pi*k/n)) for k in range(n)]
    for i in range(len(p)-1): f += [[i*n+k, (i+1)*n+k, (i+1)*n+(k+1) % n, i*n+(k+1) % n][::-1] for k in range(n)]
    return M(v, f+[list(range(n)), [(len(p)-1)*n+k for k in range(n)][::-1]], cls, 50)
bez = lambda a, b, c, d, n=16: [tuple((1-t)**3*np.array(a)+3*(1-t)**2*t*np.array(b)+3*(1-t)*t*t*np.array(c)+t**3*np.array(d)) for t in np.linspace(0, 1, n)]
zn = [box(-20, -14, 0, 40, 28, 7), box(-16, -10, 7, 32, 20, 1.6), rbox(12, 12, 1.6, .8, 'a').at(0, 0, 8.6)]+[box(-17+i*12, -18, 1.4, 9, 4, 4.4) for i in range(3)]+[box(20, -8, 1.4, 4, 16, 4.4)]
zn += [rbox(20, 9, 8, 3.4).rot('x', 90).at(-46, -30, 8), tube(9, 5.4, 6).rot('x', 90).at(-10, -42, 9), cyl(4.6, 4).rot('x', 90).at(-10, -43, 9), box(18, -52, 0, 15, 8, 18), lathe([(0, 0), (9, 0), (9, 7), (8.4, 8.4), (7, 8.4), (2.4, 5), (0, 5)], 36).rot('x', 90).at(50, -32, 9)]
zn += [hose(bez((-12.5, -18, 3.4), (-14, -30, 3), (-30, -14, 3), (-42, -30, 6)), .8), hose(bez((-.5, -18, 3.4), (0, -28, 3), (-8, -28, 4), (-9, -42, 9)), .8), hose(bez((11.5, -18, 3.4), (12, -34, 2), (24, -34, 2), (25, -44, 6)), .8), hose(bez((24, -5, 3.6), (34, -5, 4), (48, -14, 4), (50, -32, 9)), .8), hose(bez((24, 4, 3.6), (40, 4, 3), (44, 10, 3), (62, 10, 3)), 1.2, 'a')]
A['fczone'] = render(zn, yaw=-16, pitch=38, lines=[rect(-3.6, -3.6, 7.2, 7.2, 10.25)])
# 차 안 통신 칩: 두 줄 전선에 여러 칩이 매달리고, 앞은 출렁이는 신호, 뒤는 다듬어진 네모 신호
bus = [hose([(-6, 0, z), (96, 0, z)], .8) for z in (0, 4)]
for i in range(4):
    x = 6+i*25; c = 'a' if i == 2 else ''
    bus += [box(x-3, -14, -1.4, 16, 9, 4, c)]+[box(x-1.6+k*3.4, -5, -.6, 1.8, 2, .8) for k in range(4)]+[box(x-1.6+k*3.4, -16, -.6, 1.8, 2, .8) for k in range(4)]+[limb_ for limb_ in (hose([(x+2, -3, 0), (x+2, -1, 0)], .4), hose([(x+6, -3, 0), (x+6, -1.4, 2), (x+6, 0, 4)], .4))]
def sig(x0, ring, c):
    p = []
    for k in range(3):
        for (a, v) in ((0, 1), (7, 0)):
            p += [(x0+k*14+a+u, 0, 14+(v*11 if v else 0)+(1 if v else -1)*ring*4.4*np.exp(-u*.42)*cos(u*3.1)*(u > 0)) for u in np.linspace(0, 6.9, 32)]
    return (c, p)
A['fccan'] = render(bus, yaw=-20, pitch=26, lines=[sig(-4, 1, 't'), sig(52, 0, 'a')])
MAP = {}
