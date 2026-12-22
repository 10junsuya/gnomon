"""컨스텔레이션 · 비스트라 · 코어위브 · 시놉시스"""
from hlr import *
from famous import limb
from chips import L, rect, fr, sd
A = {}
T = np.linspace(0, 2*pi, 25)
P = lambda pts, w, y=0, cls='', cr=28: ext(pts, w, cls, cr).rot('x', 90).at(0, y+w)   # xz 옆모습을 y 로 밀기
def tower(r, h, cls='', n=44):   # 가운데가 잘록한 냉각탑
    pr = [(r*(.56*(1+((z-.78)/.62)**2*.62)), z*h) for z in np.linspace(.06, 1, 14)]
    return lathe(pr+[(pr[-1][0]*.94, h), (pr[-1][0]*.9, h*.9)], n, cls, 40)
def dome(r, h, cls='', k=.55):   # 원자로 격납 건물
    return lathe([(r, 0), (r, h)]+[(r*cos(a), h+r*k*sin(a)) for a in np.linspace(0, pi/2, 9)[1:]], 40, cls, 30)
circ = lambda x, y, z, r, c='t', n=25: (c, [(x+r*cos(t), y+r*sin(t), z) for t in np.linspace(0, 2*pi, n)])
cfr = lambda x, y, z, r, c='t', n=25: (c, [(x+r*cos(t), y, z+r*sin(t)) for t in np.linspace(0, 2*pi, n)])
steam = lambda x, y, z, s=1, c='t': [(c, [(x+dx+s*2.2*sin(t*5+dx), y, z+s*t*13) for t in np.linspace(0, 1, 14)]) for dx in (-3*s, 3*s)]
# ===== 컨스텔레이션
# 바이런 · 브레이드우드: 원자로 하나에 증기발생기 네 대가 붙은 배관
lp = [lathe([(0, -3), (5, -1), (7, 3), (7, 22), (7.8, 22), (7.8, 25), (6.6, 28), (3, 31), (0, 31)], 40, 'a')]
for k in range(4):
    a = pi/4+k*pi/2; gx, gy = 25*cos(a), 25*sin(a)
    lp += [lathe([(0, 2), (3.4, 4), (4, 8), (4, 28), (6, 33), (6, 44), (4, 48), (0, 49)], 30).at(gx, gy), limb((7*cos(a), 7*sin(a), 18), (21.4*cos(a), 21.4*sin(a), 7), 1.5, 1.5)]
    b = a+pi/4.4; px, py = 20*cos(b), 20*sin(b)
    lp += [lathe([(0, 6), (3, 7), (3.4, 10), (3, 13), (1.6, 14), (2, 15), (2, 24), (0, 24)], 24).at(px, py), limb((px, py, 9), (7*cos(b), 7*sin(b), 16), 1.2, 1.2)]
A['maloop'] = render(lp, yaw=24, pitch=38)
# 리머릭: 냉각탑 두 개와 네모난 원자로 건물
li = [tower(17, 52).at(0, 0), tower(17, 52).at(40, 4), box(60, -14, 0, 26, 26, 24, 'a'), box(86, -16, 0, 34, 14, 13), box(66, 12, 0, 14, 10, 14), cyl(1.4, 40).at(90, 6)]
A['malimer'] = render(li, yaw=-14, pitch=14, lines=[L('t', (60, -14.05, z), (86, -14.05, z)) for z in (8, 16)]+[L('t', (89+i*4, -16.05, 2), (89+i*4, -16.05, 11)) for i in range(8)]+steam(0, 0, 53)+steam(40, 4, 53))
# 나인마일포인트: 호숫가, 냉각탑 하나와 높은 굴뚝, 물 들이는 곳
nm = [tower(15, 48).at(72, 20), lathe([(2.6, 0), (1.3, 62)], 24).at(38, 24), box(0, 0, 0, 24, 22, 22), box(28, 0, 0, 24, 14, 10), box(-24, 4, 0, 20, 18, 17), cyl(9, 20, 'a').at(12, 32), box(8, -18, -2, 12, 7, 5)]
A['manmp'] = render(nm, yaw=20, pitch=22, lines=[('', [(x, -14+2.6*sin(x*.11)+1.4*sin(x*.29), 0) for x in np.linspace(-34, 96, 70)])]+[('t', [(x, y+1.1*sin(x*.35), -.5) for x in np.linspace(x0, x0+26, 24)]) for x0, y in ((-28, -23), (6, -28), (44, -22), (66, -29))]+[L('t', (0, -.05, z), (24, -.05, z)) for z in (7, 14)]+[L('t', (30+i*4, -.05, 1), (30+i*4, -.05, 8)) for i in range(6)])
# 크레인: 강 가운데 섬, 냉각탑 넷 가운데 왼쪽 둘과 1호기만 다시
isl = [(-62, 0), (-50, -13), (-24, -19), (10, -20), (40, -17), (60, -9), (68, 0), (58, 11), (34, 17), (0, 19), (-34, 15), (-54, 9)]
cr = [ext(isl, 2.2, '', 50), dome(6.6, 15, 'a').at(-20, -6, 2.2), dome(6.6, 15).at(12, -6, 2.2), box(-34, 2, 2.2, 22, 8, 8), box(2, 2, 2.2, 22, 8, 8), tower(8.4, 24, 'a').at(-50, 0, 2.2), tower(8.4, 24, 'a').at(-37, -9.5, 2.2), tower(8.4, 24).at(34, -7, 2.2), tower(8.4, 24).at(49, 1, 2.2)]
A['macrane'] = render(cr, yaw=14, pitch=32, lines=steam(-50, 0, 27, .7, 'a')+steam(-37, -9.5, 27, .7, 'a')+[('t', [(x, y+.8*sin(x*.3), .1) for x in np.linspace(x0, x0+24, 20)]) for x0, y in ((-60, -25), (-20, -28), (30, -25))])
# 출력 올리기: 새 날개를 끼운 저압 터빈 회전자
rt = [cyl(3.4, 104, ax='x').at(-52), cyl(5.2, 60, ax='x').at(-30), lathe([(3.4, 0), (8, 0), (8, 4), (3.4, 4)], 40, ax='x').at(-52), lathe([(3.4, 0), (8, 0), (8, 4), (3.4, 4)], 40, ax='x').at(48)]
rl = []
for s in (-1, 1):
    for i, r in enumerate((9.5, 12.5, 16.5, 21.5)):
        x = s*(6+i*6.4); rt.append(lathe([(5, 0), (r*.56, 0), (r*.56, 2.6), (5, 2.6), (5, 0)], 44, ax='x').at(x-1.3)); c = 'a' if i == 3 else ''
        n = 30+i*4
        rl += [(c or 't', [(x-1, r*.56*cos(a), r*.56*sin(a)), (x+1.2, r*cos(a+.05), r*sin(a+.05))]) for a in np.arange(n)*2*pi/n]+[(c, ringx(x+1.2, r)), (c or 't', ringx(x-1, r))]
A['marotor'] = render(rt, yaw=-34, pitch=16, lines=rl)
# 캘버트클리프스: 만으로 떨어지는 절벽 위 둥근 격납 건물 둘
cf_ = [(x, -22+2.4*sin(x*.14)+1.6*sin(x*.4)) for x in np.linspace(-46, 46, 26)]
ca = [ext(cf_+[(46, 26), (-46, 26)], 16, '', 34), dome(9.5, 20, 'a', .32).at(-15, 2, 16), dome(9.5, 20, 'a', .32).at(15, 2, 16), box(-28, 13, 16, 56, 11, 13), box(-5, -4, 16, 10, 14, 11), box(-12, -34, -1, 24, 8, 5)]
A['macalv'] = render(ca, yaw=26, pitch=18, lines=[('t', [(x, y+.9*sin(x*.4), -1) for x in np.linspace(x0, x0+22, 20)]) for x0, y in ((-46, -36), (18, -38), (-10, -44))]+[('t', [(cf_[i][0], cf_[i][1]-.05, 15), (cf_[i][0]+.6, cf_[i][1]-.05, 5+3*(i % 3))]) for i in range(1, 25)]+[L('t', (-12+i*4, -34.05, 0), (-12+i*4, -34.05, 3.6)) for i in range(1, 6)])
# 가스 터빈 둘 + 배기열 보일러 둘 + 증기 터빈, 옆에 데이터센터
def hrsg(y): return [box(0, y, 0, 12, 10, 11), box(-7, y+2, 2, 7, 6, 6), box(-12, y+1.5, 12, 14, 7, 7), P([(12, 2), (12, 9), (18, 17), (18, 2)], 8, y+1), box(18, y+.5, 0, 22, 9, 20), cyl(2.6, 38).at(43.6, y+5)]
cc = hrsg(-16)+hrsg(4)+[box(4, 22, 0, 30, 14, 12), box(-46, -18, 0, 22, 54, 8, 'a')]+[box(48, 20, 0, 7, 22, 12)]
A['maccgt'] = render(cc, yaw=-24, pitch=26, lines=[circ(51.5, 23+i*5.4, 12.05, 2.2) for i in range(4)]+[rect(-43+j*9, -15+i*8, 6, 5, 8.05, 'a') for i in range(6) for j in range(2)]+[L('t', (18+i*5.5, y+.45, 0), (18+i*5.5, y+.45, 20)) for i in range(1, 4) for y in (-16, 4)]+[('a', [(34, 32, 9), (20, 40, 14), (-24, 34, 8)])][:0])
# 파인오크크릭: 남은 열을 안 쓰고 굴뚝으로 바로 보내는 단순 터빈 네 대
pk = []; pl = []
for i in range(4):
    y = i*17; c = 'a' if i == 0 else ''
    pk += [box(0, y, 3, 16, 7, 7), box(-10, y+.6, 2.6, 10, 5.8, 6), box(-4, y-.6, 14, 14, 8.2, 8), box(1, y+1, 10, 6, 5, 4), P([(16, 3.4), (16, 9.6), (22, 12), (22, 1)], 7, y), box(22, y-1, 0, 9, 9, 26, c), box(-12, y, 0, 34, 7, 2.6)]
    pl += [L('t', (-4+k*2.8, y-.65, 14.6), (-4+k*2.8, y-.65, 21.4)) for k in range(1, 5)]+[L('t', (22, y-1.05, z), (31, y-1.05, z)) for z in (9, 18)]
A['mapeak'] = render(pk, yaw=-36, pitch=24, lines=pl)
# 가이저스: 산비탈 증기 우물에서 꺾인 관이 모여 발전소로
gy = [P([(-60, -4), (-60, 26), (-44, 34), (-30, 24), (-14, 14), (6, 4), (50, 4), (50, -4)], 60, -30, '', 20)]
def hz(x): return float(np.interp(x, [-60, -44, -30, -14, 6, 50], [26, 34, 24, 14, 4, 4]))
gl = []
for y in (-20, -2, 16):
    pts = [(-34, y), (-22, y), (-22, y+4), (-10, y+4), (-10, y), (4, y)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]): gy.append(limb((x0, y0, hz(x0)+2.2), (x1, y1, hz(x1)+2.2), .9, .9))
    gy += [cyl(1.5, 7, 'a').at(-34, y, hz(-34)-1)]; gl += steam(-34, y, hz(-34)+7, .7, 'a')
gy += [limb((4, -20, 6.2), (4, 16, 6.2), 1.3, 1.3), box(12, -18, 4, 14, 20, 11), box(32, -24, 4, 9, 48, 9), limb((4, -8, 6.2), (12, -8, 8), 1.3, 1.3)]
gl += [circ(36.5, -20+i*8, 13.05, 3.1) for i in range(6)]+sum([steam(36.5, -20+i*16, 14, .6) for i in range(3)], [])
A['mageys'] = render(gy, yaw=38, pitch=28, lines=gl)
# 파스토리아: 배터리 컨테이너 줄과 기울어진 태양광 줄
pa = [box(i*9, j*16, 0, 6, 13, 7, 'a' if (i, j) == (0, 0) else '') for i in range(4) for j in range(2)]+[box(38, 4, 0, 6, 8, 6), box(38, 18, 0, 6, 8, 6)]
pn = [box(0, 0, 0, 44, .6, 9).rot('x', -56).at(54, y-4, 3) for y in range(-6, 40, 13)]+[cyl(.5, 5, n=10).at(x, y, 0) for y in range(-6, 40, 13) for x in (58, 76, 94)]
Rp = R('x', -56)
A['mapast'] = render(pa+pn, yaw=-28, pitch=32, lines=[L('t', (i*9+1.5*k, j*16-.05, 1), (i*9+1.5*k, j*16-.05, 6)) for i in range(4) for j in range(2) for k in (1, 2, 3)]+[L('t', *[tuple(Rp@np.array([x, -.1, z])+np.array([54, y-4, 3])) for z in (0, 9)]) for y in range(-6, 40, 13) for x in range(4, 44, 4)])
# 코노윙고: 수차 11대가 늘어선 강 댐
co = [P([(0, 0), (0, 22), (4, 22), (5, 18), (13, 0)], 62, 46), box(-2, 0, 0, 16, 46, 15), box(0, 0, 15, 5, 46, 8)]
cl_ = [('a', [(14.05, 2.4+i*4+1.5*cos(t), 3.4+1.5*sin(t)) for t in np.linspace(0, pi, 9)]+[(14.05, .9+i*4, 0), (14.05, 3.9+i*4, 0), (14.05, 3.9+i*4, 3.4)]) for i in range(11)]+[sd(1.4+i*4, 8, 2, 5, 14.05) for i in range(11)]+[sd(1.4+i*4, 17, 2, 4, 5.05) for i in range(11)]
co += [box(0, 46+i*6.1, 22, 4.4, 1.2, 5) for i in range(11)]+[box(-1, 46, 27, 6, 62, 1.4)]
cl_ += [('t', [(16+s*18+1.2*sin(s*9+y), y, 0) for s in np.linspace(0, 1, 16)]) for y in range(3, 108, 8)]
A['maconow'] = render(co, yaw=52, pitch=24, lines=cl_)
# 시간마다 맞추기: 24칸 원판, 바깥은 쓴 전기 안쪽은 짝지은 무탄소 발전
hr = [tube(34, 32.6, 1.4, n=72), tube(11, 9.6, 1.4, n=48)]; 
for k in range(24):
    a0, a1 = 2*pi*k/24+.03, 2*pi*(k+1)/24-.03; u = 5+4*sin((k-9)/24*2*pi)+2*(k in (18, 19, 20)); s = 6+5*max(0, cos((k-13)/24*2*pi))
    arc = lambda r0, r1: [(r0*cos(t), r0*sin(t)) for t in np.linspace(a0, a1, 4)]+[(r1*cos(t), r1*sin(t)) for t in np.linspace(a1, a0, 4)]
    hr += [ext(arc(23, 31), 2+u, '', 40), ext(arc(13, 21), 2+u, 'a' if k % 6 == 0 else '', 40)]
A['mahour'] = render(hr, yaw=20, pitch=44, lines=[L('t', (21*cos(a), 21*sin(a), 0), (23*cos(a), 23*sin(a), 0)) for a in (np.arange(24)+.5)*2*pi/24])
# ===== 비스트라
# 코만치피크: 저수지 물로 식혀 냉각탑이 없는 둥근 지붕 둘
lake = [(-52, -30), (-20, -27), (4, -31), (30, -26), (56, -29)]
cm = [dome(11, 24, 'a', .95).at(-20, 0), dome(11, 24, 'a', .95).at(22, 0), box(-9, -6, 0, 20, 12, 17), box(-34, 14, 0, 70, 13, 14), box(-32, -9, 0, 6, 8, 9), box(34, -9, 0, 6, 8, 9), box(-8, -29, -2, 18, 6, 5)]
A['macoman'] = render(cm, yaw=18, pitch=17, lines=[('', [(x, -28+1.8*sin(x*.13), 0) for x in np.linspace(-56, 58, 50)])]+[('t', [(x, y+.8*sin(x*.4), -.5) for x in np.linspace(x0, x0+20, 16)]) for x0, y in ((-50, -36), (-10, -40), (28, -36))]+[('t', ringz(z, 11.05, x)) for x in (-20, 22) for z in (8, 16)])
# 비버밸리: 원자로로 내려가는 17줄 연료 다발
fu = [box(-8.5, -8.5, 0, 17, 17, 4), box(-8.5, -8.5, 84, 17, 17, 3), box(-7, -7, 87, 14, 14, 3)]+[box(-8.8, -8.8, z, 17.6, 17.6, 2, 'a' if k == 2 else '') for k, z in enumerate((14, 31, 48, 65))]+[box(-8.2, -8.2, 4, 16.4, 16.4, 80)]+[limb((sx*5, sy*5, 90), (0, 0, 102), .5, .5) for sx in (-1, 1) for sy in (-1, 1)]+[cyl(2.4, 6).at(0, 0, 101)]
A['mafuel'] = render([m.rot('y', 62) for m in fu], yaw=-22, pitch=22, lines=[(c, [tuple(R('y', 62)@np.array(p)) for p in q]) for c, q in [L('t', (-8.2+i*1.17, -8.25, 4), (-8.2+i*1.17, -8.25, 84)) for i in range(1, 14)]+[L('t', (-8.25, -8.2+i*1.17, 4), (-8.25, -8.2+i*1.17, 84)) for i in range(1, 14)]])
# Xe-100: 공 모양 연료가 찬 원자로와 옆에 선 증기발생기, 앞에 연료 공
sph = lambda r, cls='', n=20: lathe([(r*sin(a), -r*cos(a)) for a in np.linspace(0, pi, 11)], n, cls, 40)
xe = [lathe([(0, 0), (8, 2), (10, 6), (10, 60), (11.4, 60), (11.4, 64), (9, 68), (0, 72)], 40), lathe([(0, -10), (6, -8), (8, -4), (8, 40), (10, 45), (10, 58), (6, 63), (0, 64)], 36).at(34, 0, 0), limb((10, 0, 14), (26, 0, 14), 3.4, 3.4), sph(9, 'a').at(64, -6, 6)]
A['maxe'] = render(xe, yaw=-14, pitch=14, lines=[('t', [(-6+2.1*(i+.5*(j % 2))+1*cos(t), -10.4, 20+j*1.9+1*sin(t)) for t in np.linspace(0, 2*pi, 9)]) for j in range(13) for i in range(6)]+[('a', [(-7.4, -10.3, 18), (7.4, -10.3, 18), (7.4, -10.3, 46), (-7.4, -10.3, 46), (-7.4, -10.3, 18)])]+[('t', [(64+5.6*cos(t), -15.2+1.2*abs(cos(t)), 6+5.6*sin(t)) for t in T]), ('t', [(64+2.8*cos(t), -15.4, 6+2.8*sin(t)) for t in T])])
# 페리: 원자로 속에서 물이 바로 끓는 통, 아래에서 제어봉이 올라감
ves = [lathe([(14, 0), (15, 0), (15, 58), (13, 66), (8, 70), (8, 68.8), (12, 65), (14, 58), (14, 0)], 48)]
hb = [(14.5*cos(t), 14.5*sin(t)) for t in np.linspace(0, pi, 20)]
vb = [ext(hb, 58), lathe([(14.5, 58), (13, 65), (8, 70), (0, 72)], 48), lathe([(0, -9), (8, -7), (13, -3), (14.5, 0)], 48)]
vb += [box(-9+i*3, -2.6, 12, 2.4, 2.4, 22, 'a' if i in (1, 4) else '') for i in range(6)]+[cyl(.7, 28, n=10).at(-7.8+i*3, -4.4, -26) for i in range(6)]+[cyl(1.2, 11, n=14).at(-9+i*3.6, -2, 42) for i in range(6)]+[cyl(1.5, 20, n=14).at(sx*12, -2, 8) for sx in (-1, 1)]+[limb((14, 0, 54), (30, 0, 54), 2, 2), limb((-14, 0, 38), (-30, 0, 38), 1.6, 1.6), box(-10, -4, 36, 20, 4, 1.4)]
A['maperry'] = render(vb, yaw=10, pitch=8, lines=[('t', [(x+.8*sin(z*.8+x), -4.5, z) for z in np.linspace(56, 66, 14)]) for x in (-6, -2, 2, 6)])
# 브라이언트 랜치: 컨테이너 발전기 줄, 데이터센터, 뒤에 펌프잭
gn = []; gl2 = []
for j in range(3):
    for i in range(5):
        x, y = i*13, j*13; gn += [box(x, y, 0, 10, 5, 5.6, 'a' if (i, j) == (0, 0) else ''), cyl(.8, 4, n=12).at(x+8, y+2.5, 5.6)]; gl2.append(circ(x+3, y+2.5, 5.65, 1.7))
gn += [box(72, -2, 0, 40, 36, 10)]+[box(75+i*9, 2+k*16, 10, 6, 11, 2.4) for i in range(4) for k in range(2)]
gn += [box(30, 52, 0, 20, 5, 1.6), limb((36, 54.5, 1.6), (42, 54.5, 18), .8, .8), limb((48, 54.5, 1.6), (42, 54.5, 18), .8, .8), box(28, 53.5, 18, 28, 2, 2.4), P([(26, 14), (30, 16), (30, 23), (26, 22)], 2, 53.5), limb((27.4, 54.5, 14), (27.4, 54.5, 0), .4, .4)]
A['mabryant'] = render(gn, yaw=-28, pitch=32, lines=gl2)
# 콜레토크리크: 석탄 보일러 벽 버너를 가스로 바꾸기 (앞벽을 연 단면)
bo = [box(0, 0, 8, 34, 26, 58), P([(0, 8), (12, -4), (22, -4), (34, 8)], 26, 0), box(34, 4, 44, 26, 18, 16), box(48, 4, 0, 18, 18, 44), box(66, 6, 0, 22, 14, 18)]
bu = [m.at(x, 0, z) for x in (8.5, 17, 25.5) for z in (18, 28, 38) for m in (lathe([(0, 0), (3, 0), (3, 3), (0, 3)], 24, 'a' if z == 18 else '').rot('x', 90),)]
A['macoleto'] = render(bo+bu+[limb((0, -5, 18), (30, -5, 18), .9, .9, )]+[limb((-14, -5, 18), (0, -5, 18), .9, .9)], yaw=-26, pitch=18, lines=[L('t', (x, -.05, 44), (x, -.05, 65)) for x in range(3, 34, 3)]+[L('t', (70+i*4, 5.95, 2), (70+i*4, 5.95, 16)) for i in range(5)])
# TXU: 집 벽 전력량계와 온도 조절기
mt = [box(-14, 0, -20, 28, 3, 44), cyl(11, 4, n=48).rot('x', 90).at(0, 0, 8), lathe([(10, 0), (10, 5), (8, 8), (0, 9)], 48).rot('x', 90).at(0, -4, 8), box(-9, -6, -16, 18, 6, 10), cyl(1.6, 24).at(-6, -3, -40), cyl(1.6, 22).at(6, -2, 24)]
mt += [lathe([(0, 0), (13, 0), (13, 3), (11, 5), (0, 5)], 56, 'a').rot('x', 90).at(44, 2, 2)]
A['matxu'] = render(mt, yaw=22, pitch=12, lines=[fr(-5, 10, 10, 5, -13.05)]+[L('t', (-4+i*2, -13.06, 11), (-4+i*2, -13.06, 14)) for i in range(5)]+[('t', [(44+9.4*cos(a), -3.05, 2+9.4*sin(a)), (44+10.6*cos(a), -3.05, 2+10.6*sin(a))]) for a in np.linspace(-pi*.2, pi*1.2, 30)]+[('a', [(44+8*cos(a), -3.05, 2+8*sin(a)) for a in np.linspace(pi*.3, pi*1.2, 20)]), L('', (41, -3.05, 0), (41, -3.05, 5)), L('', (45, -3.05, 0), (48, -3.05, 0), (48, -3.05, 5), (45, -3.05, 5), (45, -3.05, 0))])
# 집 배터리: 지붕 태양광, 차고 벽 배터리, 전력망으로 나가는 선
hs = [box(0, 0, 0, 44, 30, 18), P([(-2, 18), (22, 34), (46, 18)], 34, -2, '', 20), box(44, 4, 0, 22, 24, 13), box(66, 8, 3, 3, 9, 8, 'a'), cyl(.9, 40, n=12).at(96, 6, 0), box(95.4, -5, 35, 1.2, 22, 1.2)]
sl = [(c, [(x0+u*(46-22)/16*0, y, z) for u, y, z in q]) for c, q, x0 in []]
rf = lambda u, v: (24+u*20, 0+v*28, 32.7-u*13.4)
pv = []
for i in range(4):
    for j in range(5):
        a, b, c, d = i/4+.02, (i+1)/4-.02, j/5+.02, (j+1)/5-.02; pv.append(('t', [rf(a, c), rf(b, c), rf(b, d), rf(a, d), rf(a, c)]))
A['mahome'] = render(hs, yaw=38, pitch=24, lines=pv+[fr(6, 0, 8, 12, -.05), fr(22, 7, 12, 7, -.05), ('a', [(69, 12, 7)]+[(69+27*t, 12-6*t, 7+28*t-10*sin(pi*t)) for t in np.linspace(0, 1, 16)])])
# 배기열 보일러를 열어 본 모습: 물관 다발이 겹겹이
hg = [box(0, 0, 0, 74, 30, 2), P([(-26, 10), (-26, 20), (0, 38), (0, 0)], 26, 2), box(0, 28, 2, 74, 2, 36), cyl(6, 56).at(82, 15, 0), box(0, 0, 38, 74, 30, 2)]
for i, x in enumerate((6, 16, 26, 38, 50, 62)):
    hg += [cyl(1.2, 34, 'a' if i == 0 else '', 14).at(x+k*4.4-2, 6+k*4, 3) for k in range(2)]
hg += [cyl(4, 26, n=30).rot('x', -90).at(x, 2, 45) for x in (14, 40, 62)]
A['mahrsg'] = render(hg, yaw=-24, pitch=14)
# 마틴레이크: 보일러 셋과 굴뚝 셋, 석탄 컨베이어와 더미
co_ = []
for i in range(3): co_ += [box(i*26, 0, 0, 18, 18, 34), box(i*26+2, 18, 0, 14, 14, 16), lathe([(3.4, 0), (2, 72)], 28, 'a' if i == 0 else '').at(i*26+9, 42, 0)]
co_ += [box(-2, -14, 0, 74, 12, 16), lathe([(16, 0), (0, 13)], 40).at(-42, -14, 0), lathe([(12, 0), (0, 10)], 36).at(-32, 10, 0), limb((-36, -4, 8), (0, 8, 30), 1.5, 1.5), limb((-20, 1.3, 0), (-20, 1.3, 18), .5, .5)]
A['macoal'] = render(co_, yaw=-22, pitch=18, lines=[L('t', (i*26, -.05, 24), (i*26+18, -.05, 24)) for i in range(3)]+[L('t', (4+i*8, -14.05, 3), (4+i*8, -14.05, 13)) for i in range(9)])
# 모스랜딩: 두 굴뚝과 불난 배터리가 있던 긴 건물, 앞 항구
ms = [lathe([(5, 0), (3, 78)], 30).at(8, 24), lathe([(5, 0), (3, 78)], 30).at(28, 24), box(-10, 0, 0, 66, 16, 20, 'a'), box(60, 2, 0, 26, 20, 12)]+[box(62+i*6, -16, 0, 4, 9, 4.4) for i in range(4)]
A['mamoss'] = render(ms, yaw=20, pitch=16, lines=[fr(-7+i*8, 4, 5, 11, -.05) for i in range(8)]+[('a', [(20+dx+2.4*sin(t*6+dx), 6, 20+t*16) for t in np.linspace(0, 1, 16)]) for dx in (-6, 0, 6)]+[('t', [(x, y+sin(x*.4), 0) for x in np.linspace(x0, x0+22, 18)]) for x0, y in ((-20, -20), (14, -25), (-6, -31))])
# 풀라스키: 해를 따라 도는 태양광 줄과 뒤에 남은 옛 발전소 변전소
st_ = []; sl_ = []
Rt = R('y', 28)
for j in range(4):
    st_ += [box(-10, -36, 0, 20, 72, .7, 'a' if j == 0 else '').rot('y', 28).at(j*30, 0, 9), cyl(.9, 76, n=12).rot('x', 90).at(j*30, 38, 8.2)]+[cyl(.7, 8, n=10).at(j*30, y, 0) for y in (-30, 0, 30)]
    sl_ += [L('t', *[tuple(Rt@np.array([x, y, .75])+np.array([j*30, 0, 9])) for x in (-10, 10)]) for y in range(-30, 36, 6)]
st_ += [box(24+i*14, 58, 0, 9, 8, 10) for i in range(3)]+[limb((x, 74, 0), (x+4, 74, 34), .6, .6) for x in (20, 78)]+[limb((x+8, 74, 0), (x+4, 74, 34), .6, .6) for x in (20, 78)]
A['masolar'] = render(st_, yaw=-32, pitch=28, lines=sl_+[('t', [(24+58*u, 74, z-6*sin(pi*u)) for u in np.linspace(0, 1, 16)]) for z in (33, 27)])
# ===== 코어위브
# 베라 루빈: 물관과 전기 막대 아래 줄지어 선 랙 여섯
rk = []; rl_ = []
for i in range(6):
    x = i*13; rk.append(box(x, 0, 0, 12, 22, 44, 'a' if i == 2 else '')); c = 'a' if i == 2 else 't'
    rl_ += [L(c, (x+1.4, -.05, z), (x+10.6, -.05, z)) for z in list(range(4, 17, 3))+list(range(28, 41, 3))]+[fr(x+1.4, 18, 9.2, 8, -.05, c)]+[L(c, (x+1.4, -.05, z), (x+10.6, -.05, z)) for z in (20, 22, 24)]
    rk += [cyl(.8, 8, n=12).at(x+3, 5, 44), cyl(.8, 8, n=12).at(x+9, 5, 44)]
rk += [cyl(1.8, 82, n=20, ax='x').at(-2, 5, 53), cyl(1.8, 82, n=20, ax='x').at(-2, 11, 53), box(-2, 17, 52, 82, 3, 2)]
A['marubin'] = render(rk, yaw=-32, pitch=16, lines=rl_)
# GB300: 랙 뒤쪽, 물관 두 줄과 판을 잇는 구리선 다발
gb = [box(0, 0, 0, 40, 6, 74), cyl(1.8, 70, n=20).at(5, -3, 2), cyl(1.8, 70, n=20).at(35, -3, 2)]
gbl = []
for i in range(11):
    z = 6+i*6; gb += [box(9, -1.4, z, 22, 1.4, 2.4, 'a' if 4 <= i <= 6 else '')]+([limb((6, -3, z+1), (9.5, -1, z+1), .5, .5), limb((34, -3, z+1), (30.5, -1, z+1), .5, .5)] if i % 2 == 0 else [])
gbl = [('t', [(13+k*4.6, -1.8-1.2*sin(pi*t), 5+66*t) for t in np.linspace(0, 1, 20)]) for k in range(4)]
A['magb300'] = render(gb, yaw=-30, pitch=12, lines=gbl)
# 인피니밴드: 세 층으로 갈라지는 스위치 나무
ib = []; il = []
for i in range(3): ib.append(box(20+i*24, 0, 60, 14, 9, 4, 'a'))
for i in range(6): ib.append(box(4+i*15, 0, 32, 11, 9, 4))
for i in range(12): ib.append(box(1+i*7.7, 0, 0, 5, 9, 12))
for i in range(3):
    for j in range(6): il.append(('a' if i == 1 else 't', [(27+i*24, 4, 60), (9.5+j*15, 4, 36)]))
for j in range(6):
    for k in range(4):
        q = (j//2)*4+k; il.append(('t', [(9.5+j*15, 4, 32), (3.5+q*7.7, 4, 12)]))
A['maib'] = render(ib, yaw=-16, pitch=16, lines=il+[L('t', (1.8+i*7.7, -.05, z), (5.2+i*7.7, -.05, z)) for i in range(12) for z in (3, 6, 9)])
# 맨 서버 위에 바로 올린 작업: 왼쪽은 층이 하나 더, 오른쪽은 바로
def slab(x, z, h, c=''): return ext(rrect(40, 30, 3), h, c).at(x, 0, z)
kk = [slab(0, 0, 8), slab(0, 14, 4), slab(54, 0, 8)]+[box(-17+i*12, -12+j*13, 24, 9, 10, 8) for i in range(3) for j in range(2)]+[box(37+i*12, -12+j*13, 10, 9, 10, 14, 'a') for i in range(3) for j in range(2)]
A['macks'] = render(kk, yaw=-26, pitch=28, lines=[L('t', (-15+i*3, -15.05, 2.5), (-15+i*3, -15.05, 5.5)) for i in range(11)]+[L('t', (39+i*3, -15.05, 2.5), (39+i*3, -15.05, 5.5)) for i in range(11)]+[L('t', (x, -12, 8.1), (x, -12, 14)) for x in (-14, 14)]+[L('t', (x, -12, 18.1), (x, -12, 24)) for x in (-14, 14)])
# 성크: 줄 선 작업이 서버 칸의 빈 시간에 들어맞음
su = [box(0, 0, 0, 92, 50, 1.4)]
for r, js in enumerate(([(4, 40), (47, 20), (70, 18)], [(4, 40), (47, 41)], [(4, 40), (47, 12), (62, 26)], [(4, 20), (27, 34), (64, 24)], [(4, 12), (19, 26), (48, 40)])):
    for k, (x, w) in enumerate(js): su.append(box(x, 3+r*9.4, 1.4, w, 7, 3+(k == 0 and r < 3)*3, 'a' if k == 0 and r < 3 else ''))
su += [box(-22, 6+i*13, 0, 14, 9, 5) for i in range(3)]
A['masunk'] = render(su, yaw=-20, pitch=44, lines=[('t', [(-7, 10.5+i*13, 2), (-1, 10.5+i*13, 2)]) for i in range(3)]+[L('a', (45.4, -2, 1.45), (45.4, 52, 1.45))])
# 미션 컨트롤: 판 벽에서 이상한 하나를 빼고 새것을 끼움
mc = []
for i in range(6):
    for j in range(7):
        if (i, j) != (3, 3): mc.append(box(i*14, 0, j*8, 13, 16, 7))
mc += [box(42, -26, 24, 13, 16, 7, 'a'), box(84, 0, -3, 2, 16, 60), box(-3, 0, -3, 2, 16, 60), box(-3, 0, -5, 89, 16, 2), box(62, -34, -5, 13, 16, 7)]
mcl = [L('t', (i*14+2, -.05, j*8+3.5), (i*14+7, -.05, j*8+3.5)) for i in range(6) for j in range(7) if (i, j) != (3, 3)]+[('a', [(48.5+1.8*cos(t), -26.05, 27.5+1.8*sin(t)) for t in T])]+[('a', [(68, -34, 3), (68, -30, 12), (60, -20, 22)])]
A['mamission'] = render(mc, yaw=-26, pitch=20, lines=mcl)
# 로타: 큰 저장통에서 GPU 서버마다 붙은 작은 저장소로
lo = [lathe([(15, 0), (15, 9), (15, 9.01)], 48).at(0, 0, z) for z in (0, 11, 22)]
for i in range(4):
    x = 40+(i % 2)*26; y = -14+(i//2)*26; lo += [box(x, y, 0, 20, 18, 8), cyl(5, 6, 'a', 28).at(x+10, y+9, 8)]
A['malota'] = render(lo, yaw=-24, pitch=32, lines=[('a', [(12+u*(x+10-12), u*(y+9), 32+14*sin(pi*u)-u*18) for u in np.linspace(0, 1, 20)]) for x, y in ((40, -14), (66, -14), (40, 12), (66, 12))]+[L('t', (40+(i % 2)*26+2+k*4, -14+(i//2)*26-.05, 2), (40+(i % 2)*26+2+k*4, -14+(i//2)*26-.05, 6)) for i in range(4) for k in range(5)])
# 웨이츠 앤 바이어시스: 훈련마다 다른 손실 곡선과 설정값을 잇는 줄
wb = [box(0, 0, 0, 96, 2, 60)]
wl = [L('', (6, -.05, 54), (6, -.05, 8), (50, -.05, 8))]
for k, (a, b, w) in enumerate(((44, .10, 3), (40, .06, 9), (46, .16, 1), (38, .035, 14), (43, .08, 6))):
    wl.append(('a' if k == 2 else 't', [(6+x, -.05, 10+w+(a-w-4)*np.exp(-b*x)+.8*sin(x*1.7+k)*np.exp(-.03*x)) for x in np.linspace(0, 42, 50)]))
ax_ = (58, 69, 80, 91); wl += [L('', (x, -.05, 8), (x, -.05, 54)) for x in ax_]
for k, h in enumerate(((14, 40, 22, 30), (30, 16, 44, 18), (46, 34, 36, 50), (22, 48, 14, 24), (38, 24, 28, 12))): wl.append(('a' if k == 2 else 't', [(x, -.06, z) for x, z in zip(ax_, h)]))
A['mawandb'] = render(wb, yaw=20, pitch=12, lines=wl)
# 포지: 가르치기 → 답 내기 → 채점 → 고치기, 네 자리를 도는 고리
fg = [ext(rrect(20, 20, 3), 5).at(30*cos(a), 30*sin(a), 0) for a in np.arange(4)*pi/2]
fg += [box(30-6+i*4.4, -5, 5, 3, 10, 4+i*3) for i in range(3)]+[lathe([(0, 0), (6, 0), (6, 3), (0, 9)], 6).at(0, 30, 5)]+[box(-37, -6+i*4.6, 5, 14, 3, 2.4) for i in range(3)]+[sph(5, 'a').at(0, -30, 11)]
A['maforge'] = render(fg, yaw=22, pitch=38, lines=[('a', [(30*cos(a), 30*sin(a), .1) for a in np.linspace(k*pi/2+.42, k*pi/2+1.12, 12)]+[(30*cos(k*pi/2+1.0)-3*(-1 if False else 1)*cos(k*pi/2+1.0), 30*sin(k*pi/2+1.0)-3*sin(k*pi/2+1.0), .1)]) for k in range(4)])
# 엘렌데일: 벌판 위 길쭉한 건물 셋과 바깥 공기 식힘 장치, 풍차
el = []; ell = []
for j in range(3):
    y = j*28; el += [box(0, y, 0, 74, 14, 8, 'a' if j == 0 else '')]+[box(3+i*9, y+14.6, 0, 7, 5, 5) for i in range(8)]; ell += [circ(6.5+i*9, y+17.1, 5.05, 1.9) for i in range(8)]+[L('t', (4+i*7, y-.05, 1), (4+i*7, y-.05, 6)) for i in range(10)]
for x, y in ((100, 60), (118, 30)):
    el.append(lathe([(1.2, 0), (.7, 34)], 14).at(x, y)); ell += [('', [(x, y-1, 34), (x+15*sin(a), y-1, 34+15*cos(a))]) for a in (0.3, 0.3+2*pi/3, 0.3+4*pi/3)]
A['maellen'] = render(el, yaw=-26, pitch=26, lines=ell)
# 랭커스터: 짓는 중인 철골 건물과 기중기, 옆 변전소
la = [box(0, 0, 0, 40, 34, 16, 'a')]
for x in range(46, 87, 10):
    for y in (0, 34): la.append(box(x, y-.6, 0, 1.2, 1.2, 20))
    la.append(box(x, 0, 19, 1.2, 34, 1.6))
la += [box(46, y, 19, 41, 1.2, 1.6) for y in (0, 11, 23, 33.4)]+[box(97, 14, 0, 2.4, 2.4, 52), box(66, 14.4, 50, 52, 1.8, 2), box(112, 13.6, 46, 6, 3.4, 4)]+[box(6+i*12, -14, 0, 8, 7, 7) for i in range(3)]
A['malanc'] = render(la, yaw=-24, pitch=22, lines=[L('t', (72, 15.3, 50), (72, 15.3, 28)), L('t', (98, 15, 60), (70, 15, 52)), L('t', (98, 15, 60), (116, 15, 52)), L('t', (98, 15, 52), (98, 15, 60))]+[L('t', (3+i*5, -.05, 2), (3+i*5, -.05, 13)) for i in range(8)]+[('t', [(8+i*12+k*2, -10.5, 7), (8+i*12+k*2, -10.5, 10)]) for i in range(3) for k in range(3)])
# 인디언타운: 물을 증발시키지 않는 V자 공기 냉각기 줄
ind = []; indl = []
for j in range(3):
    y = j*24; ind += [box(0, y, 0, 90, 14, 4)]
    for i in range(6): ind.append(P([(i*15+7, 4), (i*15+1, 17), (i*15+14, 17), (i*15+8, 4)], 14, y, 'a' if (i, j) == (0, 0) else ''))
    for i in range(6): indl += [circ(i*15+7.5, y+3.8+k*6.4, 17.05, 2.8) for k in range(2)]
ind += [cyl(1.6, 70, n=16).rot('x', -90).at(96, -4, 3), cyl(1.6, 70, n=16).rot('x', -90).at(101, -4, 3)]
A['maindian'] = render(ind, yaw=-32, pitch=30, lines=indl)
# ===== 시놉시스
# 퓨전 컴파일러: 칩 바닥에 덩어리를 놓고 꺾어지는 배선으로 잇기
bl_ = [(4, 4, 26, 18), (34, 4, 16, 18), (54, 4, 26, 30), (4, 26, 16, 30), (24, 26, 26, 14), (24, 44, 12, 12), (40, 44, 40, 12)]
fs = [box(0, 0, 0, 84, 60, 2)]+[box(x, y, 2, w, d, 2.6, 'a' if k == 4 else '') for k, (x, y, w, d) in enumerate(bl_)]
fl = []
for k, (x, y, w, d) in enumerate(bl_): fl += [L('t', (x+1.4, y+q, 4.65), (x+w-1.4, y+q, 4.65)) for q in np.arange(2, d-1, 2.4)]
rt_ = [((17, 13), (30, 13), (30, 31)), ((42, 13), (42, 29)), ((67, 19), (46, 19), (46, 33)), ((12, 41), (21, 41), (21, 34), (30, 34)), ((30, 50), (30, 38)), ((60, 50), (60, 37), (47, 37))]
fl += [('a', [(x, y, 8) for x, y in p]) for p in rt_]+[L('a', (*p[k], 4.7), (*p[k], 8)) for p in rt_ for k in (0, -1)]
A['mafusion'] = render(fs, yaw=-32, pitch=42, lines=fl)
# 프라임타임: 플립플롭 사이 게이트를 지나는 길, 아래 눈금에서 늦은 길 하나
gate = lambda x, z, c='': P([(0, -4), (0, 4), (5, 4)]+[(5+4*sin(a), 4*cos(a)) for a in np.linspace(0, pi, 10)][1:-1]+[(5, -4)], 3, 0, c).at(x, 0, z)
pt = [box(0, 0, 0, 12, 4, 50), box(86, 0, 0, 12, 4, 50)]; pl_ = []
for r, (z, xs) in enumerate(((42, (30, 56)), (26, (24, 42, 60)), (9, (20, 34, 48, 62, 74)))):
    c = 'a' if r == 2 else ''; pt += [gate(x, z, c) for x in xs]; q = [12]+[v for x in xs for v in (x, x+9)]+[86]
    pl_ += [L(c, (q[i], 1.5, z), (q[i+1], 1.5, z)) for i in range(0, len(q), 2)]
pl_ += [fr(2, z-3, 5, 6, -.05) for z in (42, 26, 9)]+[fr(91, z-3, 5, 6, -.05) for z in (42, 26, 9)]+[L('t', (6, 1, -8), (92, 1, -8))]+[L('t', (6+i*8.6, 1, -8), (6+i*8.6, 1, -6 if i % 5 else -4)) for i in range(11)]+[L('', (75, 1, -11), (75, 1, -3)), L('a', (86, 1, -11), (86, 1, -3)), L('a', (75, 1, -10), (86, 1, -10))]
A['matiming'] = render(pt, yaw=-16, pitch=16, lines=pl_)
# 프라임심: 트랜지스터 기둥 하나와 그 위로 뽑은 전류 곡선
hsx = [box(0, 0, 0, 56, 26, 5)]+[box(0, 9, 7+i*5, 56, 8, 2.6) for i in range(3)]+[box(20, 3, 5, 16, 20, 19, 'a'), box(0, 5, 5, 9, 16, 18), box(47, 5, 5, 9, 16, 18), cyl(1.6, 9, n=16).at(4.5, 13, 23), cyl(1.6, 9, n=16).at(28, 13, 24), cyl(1.6, 9, n=16).at(51.5, 13, 23)]
hx_ = [L('', (70, 0, 4), (70, 0, 46)), L('', (70, 0, 4), (116, 0, 4))]+[('a' if k == 3 else 't', [(70+u*44, 0, 4+(8+k*9)*(1-np.exp(-u*(7-k)))+u*2) for u in np.linspace(0, 1, 30)]) for k in range(4)]
A['mahspice'] = render(hsx, yaw=-24, pitch=20, lines=hx_)
# 3DIC: 층층이 벌려 본 칩 묶음
td = [box(0, 0, 0, 80, 56, 3), box(5, 5, 12, 70, 46, 2.4)]
for x in (10, 44): td += [box(x, 14, 24, 26, 28, 2.4, 'a' if x == 10 else ''), box(x+3, 17, 34, 20, 22, 2.4)]
tl = [L('t', (x+4+i*6, 14+j*13, 24), (x+4+i*6, 14+j*13, 14.4)) for x in (10, 44) for i in range(4) for j in (0,)]+[L('t', (x+5+i*5, 17, 34), (x+5+i*5, 17, 26.4)) for x in (10, 44) for i in range(4)]+[L('t', (8+i*8, 5, 12), (8+i*8, 5, 3)) for i in range(9)]+[('t', [(x+13+r*cos(t), 28+r*.9*sin(t), 36.45) for t in T]) for x in (10, 44) for r in (3, 6, 8.6)]
A['ma3dic'] = render(td, yaw=-34, pitch=26, lines=tl)
# 프로테우스: 비뚤게 고친 마스크를 지난 빛이 웨이퍼에는 바르게
def blob(x, y, w, d, z, e): 
    p = []
    for a in np.linspace(0, 2*pi, 60):
        c, q = cos(a), sin(a); r = 1/max(abs(c)/(w/2), abs(q)/(d/2)); r *= 1+e*cos(4*a+pi)*.5+e*.35*cos(9*a); p.append((x+r*c, y+r*q, z))
    return p
mk = [box(-26, -20, 40, 52, 40, 3), lathe([(24, 0), (24, 1.6), (0, 1.6)], 60)]
ml = [('a', blob(x, y, w, d, 43.05, -.32)) for x, y, w, d in ((-13, 0, 10, 26), (4, 8, 16, 9), (8, -9, 22, 9))]
ml += [('', [(x-w/2, y-d/2, 1.65), (x+w/2, y-d/2, 1.65), (x+w/2, y+d/2, 1.65), (x-w/2, y+d/2, 1.65), (x-w/2, y-d/2, 1.65)]) for x, y, w, d in ((-7, 0, 5, 14), (2, 4, 8, 5), (4, -5, 11, 5))]
ml += [('t', [(sx*26, sy*20, 40), (sx*12, sy*10, 1.7)]) for sx in (-1, 1) for sy in (-1, 1)]
A['mamask'] = render(mk, yaw=-26, pitch=34, lines=ml)
# 칩 건강 관리: 칩 곳곳의 센서와 거기서 올라온 온도 막대
sm = [box(0, 0, 0, 70, 70, 3), box(8, 8, 3, 54, 54, 2.4)]; h_ = (6, 9, 14, 8, 11, 26, 17, 7, 10, 18, 12, 6, 7, 9, 8, 5)
sm += [cyl(1.8, h_[k], 'a' if h_[k] > 20 else '', 18).at(15+(k % 4)*13.4, 15+(k//4)*13.4, 5.4) for k in range(16)]
A['maslm'] = render(sm, yaw=-28, pitch=34, lines=[rect(11+(k % 4)*13.4, 11+(k//4)*13.4, 8, 8, 5.45) for k in range(16)]+[L('t', (4+i*6, 0, -.0), (4+i*6, -4, 0)) for i in range(11)]+[L('t', (0, 4+i*6, 0), (-4, 4+i*6, 0)) for i in range(11)])
# GPT-시놉시스: 가운데 두뇌가 도구 여섯을 돌리고 결과가 되돌아옴
gp = [sph(9, 'a', 28).at(0, 0, 12)]
for k in range(6):
    a = k*pi/3+.3; x, y = 38*cos(a), 30*sin(a); gp += [box(x-7, y-6, 0, 14, 12, 3)]
    gp += [[box(x-4, y-3, 3, 8, 6, 5)], [cyl(4, 5, n=24).at(x, y, 3)], [box(x-5+i*4, y-3, 3, 2.4, 6, 3+i*2.4) for i in range(3)], [lathe([(5, 0), (0, 8)], 4).at(x, y, 3)], [box(x-5, y-4, 3+i*2.6, 10, 8, 1.4) for i in range(3)], [tube(5, 3, 3, n=28).at(x, y, 3)]][k]
A['magpt'] = render(gp, yaw=12, pitch=36, lines=[('t', [(9*cos(k*pi/3+.3)+u*(27*cos(k*pi/3+.3)), 8*sin(k*pi/3+.3)+u*17*sin(k*pi/3+.3), 12-u*8+7*sin(pi*u)*s) for u in np.linspace(0, 1, 16)]) for k in range(6) for s in (-.1, 1)])
# DSO.ai: 수많은 배치 후보 가운데 앞줄로 다가가는 길
rng = np.random.default_rng(3); ds = [box(0, 0, 0, 84, 62, 1.4)]; dl = []
for k in range(34):
    v = pi/2*(k+.5)/34; r = 30+rng.uniform(4, 34); ds.append(cyl(1.5, 2.2, n=14).at(80-r*cos(v)*1.1, 58-r*sin(v)*.8, 1.4))
pp = [(8, 8), (19, 13), (24, 25), (36, 27), (43, 38), (53, 41)]
for k, (x, y) in enumerate(pp): ds.append(cyl(2.6, 4+k*3.4, 'a', 20).at(x, y, 1.4))
dl = [('a', [(x, y, 5.6+k*3.4) for k, (x, y) in enumerate(pp)]), ('', [(80-28*cos(v)*1.1, 58-28*sin(v)*.8, 1.45) for v in np.linspace(.12, pi/2-.05, 24)])]
A['madso'] = render(ds, yaw=-24, pitch=36, lines=dl+[L('t', (i*12, 0, 1.45), (i*12, 62, 1.45)) for i in range(1, 7)]+[L('t', (0, i*12, 1.45), (84, i*12, 1.45)) for i in range(1, 6)])
# 제부-200: 앞문을 연 장비, 판마다 검증 칩이 줄지어 있고 옆으로 케이블 다발
zb = [box(0, 0, 0, 50, 34, 4), box(0, 0, 70, 50, 34, 4), box(0, 0, 4, 3, 34, 66), box(47, 0, 4, 3, 34, 66), box(3, 32, 4, 44, 2, 66)]+[box(6+i*5.2, 2, 8, 2, 28, 56, 'a' if i == 3 else '') for i in range(8)]+[P([(0, 0), (2, 0), (2, 74), (0, 74)], 36, -36, '').at(50, 0, 0)]
A['mazebu'] = render(zb, yaw=-22, pitch=16, lines=[('t', [(7+i*5.2, 1.9, 60-k*3), (7+i*5.2-2+0*k, -8-k*2, 40-k*5), (5+i*5.2, -4, 6)]) for i in range(8) for k in range(1)]+[L('t', (49.95, -33, 10+i*8), (49.95, -4, 10+i*8)) for i in range(7)])
# 햅스-200: 책상 위 상자, 위로 난 소켓과 구부러진 케이블로 이은 딸림 판
hp = [box(0, 0, 0, 62, 44, 12)]+[box(6+i*14, 6, 12, 10, 4, 4) for i in range(4)]+[box(6+i*14, 34, 12, 10, 4, 4) for i in range(4)]+[box(20, 15, 12, 22, 14, 3, 'a')]+[box(24+i*3.4, 16, 15, 1.2, 12, 5) for i in range(5)]+[box(76, 4, 0, 26, 18, 1.6), box(82, 8, 1.6, 9, 9, 2), box(95, 7, 1.6, 5, 5, 4), box(76, 32, 0, 22, 16, 1.6), cyl(4, 5, n=26).at(87, 40, 1.6)]
A['mahaps'] = render(hp, yaw=-24, pitch=32, lines=[('', [(53+dx+u*(28), 8+u*4, 16+16*sin(pi*u)-u*14) for u in np.linspace(0, 1, 18)]) for dx in (-3, 0, 3)]+[('', [(53+dx+u*28, 36+u*4, 16+14*sin(pi*u)-u*14) for u in np.linspace(0, 1, 18)]) for dx in (-3, 0, 3)]+[L('t', (4+i*4, -.05, 3), (4+i*4, -.05, 9)) for i in range(14)])
# VCS · 버디: 시간 따라 오르내리는 신호와 거슬러 찾은 틀린 자리
vc = [box(0, 0, 0, 100, 2, 60), box(0, -1, 0, 16, 1, 60)]
def dig(bits, z, c): 
    q = []; w = 80/len(bits)
    for i, b in enumerate(bits): q += [(18+i*w, -.05, z+b*5), (18+(i+1)*w, -.05, z+b*5)]
    return (c, q)
vl = [dig([0, 1]*10, 50, 't'), dig([0, 0, 1, 1, 1, 0, 0, 1, 0, 0], 41, ''), dig([1, 0, 0, 1, 0, 1, 1, 0], 32, ''), dig([0, 1, 1, 0, 0, 0, 1, 1, 1, 0, 1, 0], 14, ''), dig([0, 0, 0, 1, 0, 0], 5, 'a')]
vl += [('', [(18+i*16+a, -.05, 23+b) for a, b in ((0, 2.5), (1.6, 5), (14.4, 5), (16, 2.5), (14.4, 0), (1.6, 0), (0, 2.5))]) for i in range(5)]+[('a', [(58, -.07, 12), (48, -.07, 12), (48, -.07, 30), (38, -.07, 30), (38, -.07, 48), (30, -.07, 48)]), L('a', (58, -.07, 2), (58, -.07, 57))]+[L('t', (3, -1.05, z+2.5), (13, -1.05, z+2.5)) for z in (50, 41, 32, 23, 14, 5)]
A['mavcs'] = render(vc, yaw=-18, pitch=14, lines=vl)
# 플루언트: 날개 단면을 감싸 흐르는 공기
mu = complex(-.09, .1); Rj = abs(1-mu); al_ = radians(7); Gm = 4*pi*Rj*sin(al_+np.arcsin(mu.imag/Rj))
jk = lambda z: z+1/z
vel = lambda z: np.conj(np.exp(-1j*al_)-np.exp(1j*al_)*Rj**2/(z-mu)**2+1j*Gm/(2*pi)/(z-mu))
af = [jk(mu+Rj*np.exp(1j*t)) for t in np.linspace(0, 2*pi, 49)[:-1]]
wing = P([(w.real*20, w.imag*20) for w in af], 34, 0, '', 20)
fw = []
for k, y0 in enumerate(np.linspace(-1.75, 1.05, 10)):
    z = complex(-2.7, y0); pts = []
    for _ in range(420):
        w = jk(z); pts.append((w.real*20, -.4, w.imag*20))
        if z.real > 3.1: break
        v = vel(z); z2 = z+v/abs(v)*.008; v = vel(z2); z = z+v/abs(v)*.016
        if abs(z-mu) < Rj*1.004: z = mu+(z-mu)/abs(z-mu)*Rj*1.004
    fw.append(('a' if k in (5, 6) else 't', pts[::4]))
A['mafluent'] = render([wing], yaw=-14, pitch=10, lines=fw)
# HFSS: 패치 안테나와 그 위로 퍼지는 전파 모양
hf_ = [box(-26, -26, 0, 52, 52, 2), box(-10, -10, 2, 20, 20, .8, 'a'), box(-1, -26, 2, 2, 16, .6)]
rad = lambda th: 44*abs(cos(th))**1.6
hl = []
for ph in np.arange(12)*pi/12: hl.append(('t', [(rad(th)*sin(th)*cos(ph), rad(th)*sin(th)*sin(ph), 6+rad(th)*cos(th)) for th in np.linspace(-pi/2, pi/2, 50)]))
for th in (.2, .4, .62, .85, 1.1): hl.append(('t' if th != .4 else 'a', ringz(6+rad(th)*cos(th), rad(th)*sin(th), n=48)))
A['mahfss'] = render(hf_, yaw=-28, pitch=18, lines=hl)
# LS-DYNA: 벽에 부딪혀 주름지는 네모 관, 그물눈
sec = []
for i in range(41):
    t = i/40; x = 8+t*78; am = 5.2*np.exp(-t*4.2)*abs(sin(t*pi*9)) if t < .62 else 0; w = 9+am; d = 9-am*.45; xx = x if t > .5 else 8+(t/.5)**1.5*39; sec.append((xx, [(-w, -d), (w, -d), (w, d), (-w, d)]))
dy = [loft(sec, '', 24), box(-2, -24, -20, 6, 48, 42, 'a')]
A['madyna'] = render(dy, yaw=36, pitch=24, lines=[('t', [(x, p[0][0]+(p[1][0]-p[0][0])*k/5, p[2][1]+.05) for x, p in sec]) for k in range(1, 5)]+[('t', [(x, p[0][0]-.05, p[0][1]+(p[3][1]-p[0][1])*k/4) for x, p in sec]) for k in range(1, 4)]+[('t', [(x, p[1][0]+.05, p[0][1]+(p[3][1]-p[0][1])*k/4) for x, p in sec]) for k in range(1, 4)])
# 레드호크: 칩 위 전압 지도, 바쁜 자리가 푹 꺼짐
zf = lambda x, y: 24-15*np.exp(-((x-26)**2+(y-34)**2)/110)-8*np.exp(-((x-52)**2+(y-18)**2)/70)
rh = [box(0, 0, 0, 72, 56, 3)]+[box(6+i*13, -2, -2, 5, 60, 2) for i in range(5)]
rn = [('a' if abs(x-26) < 7 else 't', [(x, y, zf(x, y)) for y in np.linspace(0, 56, 34)]) for x in np.linspace(0, 72, 19)]+[('a' if abs(y-34) < 6 else 't', [(x, y, zf(x, y)) for x in np.linspace(0, 72, 40)]) for y in np.linspace(0, 56, 15)]
A['maredhawk'] = render(rh, yaw=-30, pitch=36, lines=rn+[L('t', (x, 0, 3), (x, 0, 24)) for x in (0, 72)])
# 연결 회로 설계도: 칩 가장자리 빈자리에 끼우는 블록
ic = [box(0, 0, 0, 70, 70, 3), box(18, 18, 3, 34, 34, 4)]+[box(4+i*16, 58, 3, 13, 9, 3) for i in range(4)]+[box(58, 6+i*15, 3, 9, 12, 3) for i in range(3)]+[box(4, 6+i*15, 3, 9, 12, 3) for i in range(3)]+[box(20, 3, 3, 13, 9, 3), box(38, -6, 20, 13, 9, 3, 'a')]
A['maipblk'] = render(ic, yaw=-30, pitch=36, lines=[rect(38, 3, 13, 9, 3.05, 'a')]+[L('a', (38+dx, -6+dy, 20), (38+dx, 3+dy, 3.1)) for dx in (0, 13) for dy in (0,)]+[L('t', (20+i*4, 18.6, 7.05), (20+i*4, 51.4, 7.05)) for i in range(1, 8)]+[L('t', (40+i*3, -6.05, 21), (40+i*3, -6.05, 22.4)) for i in range(4)]+[L('t', (6+i*16+k*3, 60, 6.05), (6+i*16+k*3, 65, 6.05)) for i in range(4) for k in range(4)])
# 셀: 핀 기둥 위에 문이 가로지르는 작은 저장 칸
ce = [box(0, 0, 0, 70, 46, 4)]+[box(0, y, 4, 70, 3, 7) for y in (4, 15, 28, 39)]+[box(x, y, 4, 5, d, 12, c) for x, y, d, c in ((10, 0, 21, ''), (32, 0, 46, 'a'), (54, 25, 21, ''))]+[box(x, 1.5, 16, 7, 43, 2.4) for x in (21, 43)]+[cyl(1.5, 5, n=16).at(x+3.5, y+1.5, 11) for x in (21, 43) for y in (4, 39)]
A['macell'] = render(ce, yaw=-32, pitch=32)
MAP = {}
