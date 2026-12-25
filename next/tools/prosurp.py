"""오늘 화면의 차례: 드문 일, 회사에 견줘 큰 일, 값이 크게 바뀐 정정이 위로. 규칙과 셈뿐이고, 왜 위인지 한마디를 같이 낸다.

놀라움 = KL(본 뒤 믿음 ‖ 보기 전 믿음). 그 회사가 그 일을 한 해에 몇 번 하나를 감마와 푸아송으로 본다 (Baldi, Itti 2010).
무게(W)는 거래소 공시 기준과 8-K 연구(Lerman, Livnat 2010)의 차례에서 온 시작값이고, 사용자 기록으로 맞춘 값이 아니다."""
import math

W = dict(reorg=3.2, fraud=3.0, mkt=2.6, own=2.6, merge=1.9, stop=1.9, red=1.8, law=1.3, loss=1.3, paid=1.2, cb=1.2, end=1.5, ma=1.0, sell=1.0, inv=1.0, con=.6, guar=.5, loan=.6, coco=.3, free=.6, buy=.6, give=.3, burn=.7, div=.3, unbuy=0, cbback=.1, refix=.1, pledge=.5, ceo=.8, etc=.6, plan=.6, perf=.5)


def psi(x):
    r = 0.
    while x < 8: r -= 1 / x; x += 1
    f = 1 / (x * x); return r + math.log(x) - .5 / x - f * (1 / 12 - f * (1 / 120 - f / 252))


def kl(a2, b2, a1, b1):
    """KL(Gamma(a2,b2) ‖ Gamma(a1,b1)), b 는 비율(rate)"""
    return (a2 - a1) * psi(a2) - math.lgamma(a2) + math.lgamma(a1) + a1 * (math.log(b2) - math.log(b1)) + a2 * (b1 - b2) / b2


def surprise(n, years, rate, m=1.0):
    """n: 지난 years 해 동안 이 회사의 같은 일 수, rate: 모든 회사의 한 해 평균, m: 평균을 몇 해치로 믿나. 한 건 더 봤을 때의 놀라움"""
    a, b = max(rate, .002) * m + n, m + years; return kl(a + 1, b, a, b)


def score(ty, sub, fix, off, n, years, rate, pct, chg, reads, big, note='', amt=None):
    """줄 하나의 차례 값과, 가장 크게 보탠 까닭 [이름, 수]"""
    s = min(surprise(n, years, rate), 4) * .5; z = min(pct or 0, 100); size = 1.25 * math.log1p(z / 10) * (min(1, amt / 2e9) if amt else 1) + (.6 * max(0, math.log10(amt / 5e10)) if amt else 0)   # 분모가 아주 작은 회사의 340% 같은 값은 100에서 자른다. 20억이 안 되는 금액은 비율이 커도 덜 치고, 500억부터는 금액 자체도 친다
    v = W.get(ty, .5) + s + size; why = []
    if note: v += note[1]; why.append((3, note[0], 0))
    if fix:
        g = abs(math.log(chg)) if chg else 0
        if off: v += 1.2; why.append((4, 'off', 0))
        elif g >= math.log(1.1): v += min(1.6 * g, 2.2) - .6; why.append((3 + g, 'up' if chg > 1 else 'dn', round((chg - 1) * 100)))
        else: v -= 2.2 + .5 * W.get(ty, .5) - min(1.2, .6 * size)   # 그대로 고친 것도 아주 큰 일이면 덜 내린다
    if sub: v -= .9
    if not fix or off:
        if big and big >= 5: v += .5; why.append((2.2, 'max', big))
        if n == 0 and years >= 3: why.append((1.6 + s, 'first', int(years + .02)))
        if z >= 10: why.append((1 + size, 'size', 0))
    why.sort(reverse=True); return round(v, 2), (list(why[0][1:]) if why else None)
