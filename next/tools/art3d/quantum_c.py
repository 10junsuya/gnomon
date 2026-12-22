"""리게티 · 아이온큐 · 디웨이브 (quantum.py 에 없는 것만 새로)"""
from hlr import *
from famous import limb
from chips import L, rect, fr, sd, rack, fab
A = {}
cz = lambda x, y, z, r, c='t', n=24: (c, [(x+r*cos(t), y+r*sin(t), z) for t in np.linspace(0, 2*pi, n)])
cf = lambda x, y, z, r, c='t', n=20: (c, [(x+r*cos(t), y, z+r*sin(t)) for t in np.linspace(0, 2*pi, n)])
ball = lambda r, cls='': lathe([(r*sin(a), -r*cos(a)) for a in np.linspace(0, pi, 11)], 22, cls, 40)
plus = lambda a, b: [(-a, -b), (-b, -b), (-b, -a), (b, -a), (b, -b), (a, -b), (a, b), (b, b), (b, a), (-b, a), (-b, b), (-a, b)]
# ===== 리게티
# 조절식 연결부: 십자 큐비트 둘과 가운데 여닫는 고리
A['qccoup'] = render([box(-46, -24, 0, 92, 48, 3), ext(plus(15, 3.4), 2).at(-25, 0, 3), ext(plus(15, 3.4), 2).at(25, 0, 3), ext(rrect(14, 15, 2), 2.4, 'a').at(0, 0, 3)], yaw=-26, pitch=42,
  lines=[('a', [(x, y, 5.45) for x, y in rrect(8, 9, 1.4)+[rrect(8, 9, 1.4)[0]]])]+[L('a', (s*10, 0, 3.05), (s*7, 0, 3.05)) for s in (-1, 1)]+[('t', [(s*25+q[0]*1.28, q[1]*1.28, 3.05) for q in plus(15, 5)+[plus(15, 5)[0]]]) for s in (-1, 1)]+[L('', (s*25, -19, 3.05), (s*25, -24, 3.05), (s*25, -24, 0)) for s in (-1, 1)]+[L('a', (0, -7.5, 3.05), (0, -24, 3.05), (0, -24, 0))])
# 오류 해독: 바둑판 큐비트에서 걸린 자리와 이를 잇는 고침 길, 옆의 해독 장치
g = [box(-36, -26, 0, 56, 52, 2)]; gl = []
for i in range(5):
    for j in range(5):
        x, y = -30+i*11, -21+j*10.5; bad = (i, j) in ((1, 1), (2, 1), (3, 1), (3, 2), (3, 3)); g.append(cyl(2.7, 2.2, 'a' if bad else '', 20).at(x, y, 2))
        if i < 4: gl.append(L('t', (x+2.7, y, 2.05), (x+8.3, y, 2.05)))
        if j < 4: gl.append(L('t', (x, y+2.7, 2.05), (x, y+7.8, 2.05)))
A['qcdecode'] = render(g+[box(32, -17, 0, 24, 34, 13), box(37, -10, 13, 14, 18, 1.8, 'a')], yaw=-26, pitch=42, lines=gl+[L('a', (-19, -10.5, 4.25), (3, -10.5, 4.25), (3, 10.5, 4.25))]+[L('', (20, y, 1), (32, y, 4)) for y in (-6, 0, 6)]+[L('t', (32+3+i*4, -17.05, 3), (32+3+i*4, -17.05, 10)) for i in range(5)])
# 하루 20시간 줄 서는 클라우드: 냉각 통 하나로 들어가는 작업 카드
q = [cyl(15, 34, n=48).at(-30, 0, 6), cyl(18, 3, n=48).at(-30, 0, 40), cyl(18, 3, n=48).at(-30, 0, 3)]+[limb((-30+20*cos(a), 20*sin(a), 0), (-30+20*cos(a), 20*sin(a), 44), 1, 1) for a in (.6, 2.2, 3.9, 5.5)]
q += [box(4+i*14, -9, 6, 1.6, 18, 24, 'a' if i == 0 else '') for i in range(4)]
A['qcqueue'] = render(q, yaw=38, pitch=20, lines=[sd(-6, 22, 12, 4, 5.65+i*14, 'a' if i == 0 else 't') for i in range(4)]+[L('a' if i == 0 else 't', (5.65+i*14, -6, 18-k*3), (5.65+i*14, 6-k*2, 18-k*3)) for i in range(4) for k in range(3)]+[L('a', (3, 0, 18), (-10, 0, 18)), L('a', (-7, -2.4, 18), (-11, 0, 18), (-7, 2.4, 18))])
# ===== 아이온큐
# 빛으로 잇기: 이온 장치 두 대와 가운데 빛 기억 장치
m = [box(-52, -12, 0, 24, 24, 26), box(28, -12, 0, 24, 24, 26), box(-10, -9, 0, 20, 18, 6), ext([(-5, -5), (5, -5), (7, 0), (5, 5), (-5, 5), (-7, 0)], 4, 'a').at(0, 0, 6)]
arc = lambda s, k: ('', [(s*(28-21*u), k, 13+9*sin(pi*u)-4*u) for u in np.linspace(0, 1, 18)])
A['qcmem'] = render(m, yaw=-22, pitch=26, lines=[arc(s, 0) for s in (-1, 1)]+[cf(s*(28-21*u), 0, 13+9*sin(pi*u)-4*u, 1.7, 'a', 12) for s in (-1, 1) for u in (.3, .62)]+[fr(x+3, 4, 18, 18, -12.05) for x in (-52, 28)]+[cf(x+12, -12.05, 13, 5.6, '') for x in (-52, 28)]+[cf(x+7.5+i*3, -12.05, 13, .9, 'a', 10) for x in (-52, 28) for i in range(4)])
# 위성 레이저 통신: 두 축으로 고개를 돌리는 망원경
t = [box(-20, -16, 0, 40, 32, 5), cyl(12, 5, n=44).at(0, 0, 5), box(-17, -5, 10, 5, 10, 25), box(12, -5, 10, 5, 10, 25)]
t += [m_.rot('x', 72).at(0, 0, 29) for m_ in (tube(11, 9.4, 24, n=44).at(0, 0, -9), cyl(9.3, 1, 'a', 44).at(0, 0, 12), cyl(3, 2, n=20).at(0, 0, 13.2))]+[cyl(2.6, 32, n=20, ax='x').at(-16, 0, 29)]
e = lambda s, r: (r*s, -15*sin(radians(72)), 29+15*cos(radians(72)))
A['qclaser'] = render(t, yaw=-52, pitch=16, lines=[L('a', (x, -15, 34+z), (x, -62, 48+z)) for x, z in ((-5, 0), (5, 0))]+[cz(x, y, 5.05, 1.2, 't', 10) for x in (-17, 17) for y in (-13, 13)]+[cz(0, 0, 10.05, 10, 't', 40)])
# 중력 재기: 배에 실은 상자와 떨어지는 원자
hull = loft([(-46, [(-1, 12), (1, 12), (1, 13), (-1, 13)]), (-28, [(-9, 2), (9, 2), (12, 14), (-12, 14)]), (34, [(-10, 0), (10, 0), (13, 14), (-13, 14)]), (40, [(-9, 3), (9, 3), (12, 14), (-12, 14)])]).rot('z', 90)
A['qcgrav'] = render([hull, box(-38, -8, 14, 14, 16, 13), box(-36, -7, 27, 9, 14, 6), box(-12, -7, 14, 18, 14, 22, 'a')], yaw=-28, pitch=20, lines=[fr(-36+i*4, 20, 2.6, 3, -8.05) for i in range(3)]+[L('a', (-3, -7.05, 33), (-3, -7.05, 17))]+[cf(-3, -7.06, z, .9, 'a', 10) for z in (32, 28.6, 23.6, 17.4)]+[('t', [(-50+i, -22-4*j, 1+1.4*sin(i*.5+j)) for i in range(0, 104, 2)]) for j in range(2)]+[('t', [(-46+92*u, -30, -12-5*np.exp(-((u-.55)/.16)**2)*-1.8) for u in np.linspace(0, 1, 50)])])
# 엘리시티: 병원 바닥을 유리 벽으로 나눠 한 방에서 멈춘 침입
r = [box(-44, -30, 0, 88, 60, 2)]+[box(-44, y, 2, 88, 1, 9) for y in (-30, 29)]+[box(x, -30, 2, 1, 60, 9) for x in (-44, -15, 14, 43)]+[box(-44, -.5, 2, 88, 1, 9)]
dv = [box(-35, -20, 2, 11, 8, 7, 'a'), rbox(9, 9, 5, 1).at(0, -15, 2), cyl(4, 8, n=24).at(29, -15, 2), box(-34, 10, 2, 9, 9, 6), box(-6, 10, 2, 14, 7, 3), box(25, 9, 2, 8, 10, 9)]
A['qcseg'] = render(r+dv, yaw=-28, pitch=50, lines=[cz(-29.5, -16, 2.05, k, 'a') for k in (9, 11.6)]+[L('t', (4.5, -15, 3), (13.5, -15, 3)), L('t', (15.5, -15, 3), (25, -15, 3))])
# ===== 디웨이브
# 기지국 묶기: 육각 칸과 안테나 탑, 한 묶음을 노랗게
hx = lambda x, y, s, c, z=.05: (c, [(x+s*cos(pi/6+k*pi/3), y+s*sin(pi/6+k*pi/3), z) for k in range(7)])
cs = [(i*20.8+(j % 2)*10.4-31, j*18-18) for j in range(3) for i in range(4 if j != 1 else 3)]
gp = (1, 2, 5); tw = []
for k, (x, y) in enumerate(cs): tw += [limb((x, y, 0), (x, y, 13), 1, .7, 'a' if k in gp else '')]+[box(x-2.6+d*2.2, y-.6, 10.4, 1, 1.2, 4, 'a' if k in gp else '') for d in (0, 1, 2)]
A['qccell'] = render(tw+[rbox(4.4, 8, 1, 1).at(-10, -24, 0)], yaw=-16, pitch=42, lines=[hx(x, y, 11.6 if k not in gp else 11, 'a' if k in gp else 't') for k, (x, y) in enumerate(cs)])
# 정비 순서: 공정 장비 넷 위로 지나는 웨이퍼 통, 한 대만 멈춤
f = [box(-50+i*27, -10, 0, 20, 24, 20) for i in range(4)]+[box(-47+i*27, -16, 0, 14, 6, 7, 'a' if i == 2 else '') for i in range(4)]+[box(-54, -15, 42, 112, 1.6, 2), box(-54, -8, 42, 112, 1.6, 2)]
f += [box(x, -16, 32, 9, 10, 8) for x in (-44, -31, 24, 44)]+[limb((23, 2, 20), (23, 2, 27), 2.2, 2.2, 'a')]
A['qcfabq'] = render(f, yaw=-22, pitch=18, lines=[fr(-47+i*27, 10, 14, 7, -10.05, 'a' if i == 2 else 't') for i in range(4)]+[L('t', (x+2+k*1.7, -16.05, 33), (x+2+k*1.7, -16.05, 38.6)) for x in (-44, -31, 24, 44) for k in range(4)]+[L('a', (9, -10.06, 11), (19, -10.06, 16)), L('a', (9, -10.06, 16), (19, -10.06, 11))])
# 차가운 칩 위 조종: 큐비트 칩과 조종 칩을 포갠 단면, 바깥 선은 몇 가닥
st = [box(-34, -20, 0, 68, 40, 3), box(-24, -15, 8, 48, 30, 3, 'a')]+[cyl(1.3, 5, n=14).at(-20+i*8, -11+j*11, 3) for i in range(6) for j in range(3)]+[box(-24, -15, 28, 48, 30, 3)]
A['qccryoc'] = render(st, yaw=-30, pitch=26, lines=[c for i in range(5) for j in range(3) for c in (cz(-18+i*9, -9+j*9, 31.05, 2.6, '', 18), cz(-18+i*9, -9+j*9, 31.05, 1.2, 't', 12))]+[L('t', (x, y, 11), (x, y, 28)) for x in (-24, 24) for y in (-15,)]+[L('t', (24, 15, 11), (24, 15, 28))]+[L('', (-34, y, 1.5), (-56, y, 1.5)) for y in (-8, 0, 8)])
# 스트라이드: 트럭에 짐을 나눠 싣는 답 (변수 많은 문제)
tk = []
for k, y in enumerate((-24, 0, 24)):
    tk += [box(-30, y-7, 4, 44, 14, 1.6), box(17, y-6.5, 3, 10, 13, 13), box(27, y-6.5, 3, 5, 13, 6)]+[cyl(3.2, 2, n=20).rot('x', 90).at(x, y-6, 3.2) for x in (-23, -15, 21)]
    x = -29
    for w, h in ((9, 10), (13, 7), (7, 12), (11, 9)) if k == 0 else ((14, 8), (8, 12), (18, 6)) if k == 1 else ((7, 7), (16, 11), (17, 8)): tk.append(box(x, y-6, 5.6, w-.8, 12, h, 'a' if (k, w) in ((0, 13), (1, 8), (2, 16)) else '')); x += w
A['qcstride'] = render(tk, yaw=-34, pitch=36)
# 미사일 막기: 날아오는 것과 막는 것을 짝짓기
def dart(p, d, s, c=''):
    p, d = np.array(p, float), np.array(d, float); d /= np.linalg.norm(d); return [limb(p, p+d*9*s, 1.2*s, 1.2*s, c), limb(p+d*9*s, p+d*13*s, 1.2*s, .15, c)]
a_ = [((-46, 0, 62), (1, 0, -.55)), ((-40, 0, 46), (1, 0, -.4)), ((-48, 0, 30), (1, 0, -.12))]; b_ = [(36, 0, 8), (47, 0, 8), (58, 0, 8)]
ms = sum([dart(p, d, 1.1, 'a') for p, d in a_], [])+[box(26, -9, 0, 42, 18, 4)]+[m_ for p in b_ for m_ in dart((p[0]-3, 0, 6), (-.55, 0, 1), 1.1)]
hit = [(-4, 0, 44), (-2, 0, 32), (0, 0, 24)]
A['qcmis'] = render(ms+[limb((x-1, 0, 3.6), (x-4, 0, 9), 2.4, 2.4) for x, _, _ in b_], yaw=-14, pitch=12, lines=[('a', [(a_[i][0][0]+15, 0, a_[i][0][2]+15*a_[i][1][2]), (hit[i][0]-2.6, 0, hit[i][2]+.8)]) for i in range(3)]+[('t', [((1-u)**2*(b_[i][0]-11)+2*u*(1-u)*(b_[i][0]-24)+u*u*(hit[i][0]+2), 0, (1-u)**2*21+2*u*(1-u)*(hit[i][2]+4)+u*u*hit[i][2]) for u in np.linspace(0, 1, 16)]) for i in range(3)]+[cf(*h, 2.6, '', 16) for h in hit]+[L('t', (-52, 0, 0), (26, 0, 0))])
MAP = {}
