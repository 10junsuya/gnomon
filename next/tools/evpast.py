#!/usr/bin/env python3
"""거래소 안내에 적힌 기한이 이미 지났으면 앞일처럼 말하지 않는다. src/evmore.json 의 say 와 src/mktdate.json 의 no 를 고쳐 쓴다 (evmore.py, mktdate.py 뒤에). AI 없음
그 뒤에 나온 공시(관리종목이 된 날이 적힌 안내, 사유 추가, 같은 안내, 심사의 결과)를 목록에서 찾아 붙이고, 없으면 확인하지 못했다고 한다. 앞일인 것은 언제까지인지 날을 적는다
python3 -B tools/evpast.py <공시 폴더(events-kr 와 events-doc-kr)>   시험: python3 -B tools/evpast.py --test"""
import datetime, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import proevx as V
D_ = datetime.date; sq = lambda t: re.sub(r'\s+', '', t or '')
OFF = {'20260101', '20260216', '20260217', '20260218', '20260302', '20260501', '20260505', '20260525', '20260603', '20260817', '20260924', '20260925', '20261005', '20261009', '20261225', '20261231', '20270101', '20270208', '20270209', '20270301', '20270505', '20270513', '20270816', '20270914', '20270915', '20270916', '20271004', '20271011', '20271227', '20271231'}   # 거래소가 쉬는 날
s8 = lambda d: d.strftime('%Y%m%d'); p8 = lambda s: D_(int(s[:4]), int(s[4:6]), int(s[6:]))
def ahead(a, n):
    """a 부터 (a 를 첫날로) n 번째 거래일"""
    d = p8(a)
    while True:
        if d.weekday() < 5 and s8(d) not in OFF:
            n -= 1
            if n <= 0: return s8(d)
        d += datetime.timedelta(1)
md = lambda d, a: (f'{d[:4]}년 ' if d[:4] != a[:4] else '') + f'{int(d[4:6])}월 {int(d[6:])}일'
def y8(m, d, no): y = int(no[:4]); z = f'{y}{int(m):02d}{int(d):02d}'; return f'{y - 1}{z[4:]}' if z > no[:8] and int(z[4:6]) - int(no[4:6]) > 6 else z
T1 = re.compile(r'^(.*?이어졌어요)\. (\d+)월 (\d+)일부터 (\d+)거래일 더 이어지면 (관리종목이 될 수 있어요|관리종목으로 지정할 까닭이 하나 더 늘 수 있어요)$')
T2 = re.compile(r'^(.*?(\d+)월 (\d+)일까지 (\d+)거래일 이어졌어요)\. (\d+)거래일이 되면 관리종목이 돼요$')
def warn(s, no, asof, later):
    """later(까닭 말) → 그 뒤의 일 문장"""
    m = T1.match(s); n = m or T2.match(s)
    if not n: return s
    if m: e = ahead(y8(m[2], m[3], no), int(m[4])); w = '관리종목이 되는' if '될 수' in m[5] and '까닭' not in m[5] else '관리종목인 까닭이 하나 더 느는'
    else:
        a = y8(n[2], n[3], no); e = ahead(s8(p8(a) + datetime.timedelta(1)), int(n[5]) - int(n[4])) if int(n[5]) > int(n[4]) else a; w = '관리종목이 되는'
    if e >= asof: return s if m else s   # 아직 앞일
    return f'{n[1]}. {md(e, asof)}까지 이어졌으면 {w} 안내였어요. {later("주가" if "주가" in n[1] else "시가총액")}'
def test():
    f = lambda k: '그 뒤는 몰라요'; a = '주가가 1,000원에 못 미친 날이 11월 18일까지 25거래일 이어졌어요. 11월 19일부터 5거래일 더 이어지면 관리종목이 될 수 있어요'; r = warn(a, '20261118900001', '20261230', f)
    ok = '11월 25일까지 이어졌으면' in r and warn(a, '20261118900001', '20261124', f) == a and ahead('20261224', 2) == '20261228' and y8('12', '30', '20270104900001') == '20261230'; print('시험', '통과' if ok else f'떨어짐 {r}'); return ok
def main(src):
    by, _ = V.load(src + '/events-kr', src + '/events-doc-kr'); W = {r[2]: c for c, L in by.items() for r in L}; n = [0, 0, 0]
    PE, PM = H + '/../src/evmore.json', H + '/../src/mktdate.json'; E = json.load(open(PE, encoding='utf8')); M = json.load(open(PM, encoding='utf8')); asof = M['asof']; bodies = {}
    def after(no, pat): return sorted((r[1], r[2], r[3]) for r in by.get(W.get(no), []) if r[2] > no and r[1] <= asof and re.search(pat, sq(r[3])))
    def later(no):
        def g(kind):
            c = W.get(no); L = after(no, '상장폐지우려|관리종목지정사유추가|관리종목지정우려|관리종목')
            for d, x, t in L:
                if '상장폐지우려' in sq(t):
                    b = bodies.setdefault(c, V.docs(src + '/events-doc-kr', c)).get(x, ['', '', ''])[2]; m = re.search(r"['‘’]?(\d\d)\.(\d{1,2})\.(\d{1,2})\s?자로[^.]{0,90}관리종목으로 지정", b)
                    if m and f'20{m[1]}{int(m[2]):02d}{int(m[3]):02d}' >= no[:8]: return f'그 뒤 {md(f"20{m[1]}{int(m[2]):02d}{int(m[3]):02d}", asof)}에 관리종목이 됐어요'
            u = [z for z in L if '우려' in sq(z[2]) and kind in z[2]]
            if u: return f'그 뒤 {md(u[-1][0], asof)}에 {"관리종목인 까닭이 더 늘 수 있다는" if "추가" in u[-1][2] else "같은"} 안내가 또 나왔어요'
            return '그 뒤 어떻게 됐는지는 받아 둔 공시에서 확인하지 못했어요'
        return g
    for no, s in list(E['say'].items()):
        r = warn(s, no, asof, later(no)); n[0] += r != s; E['say'][no] = r
    for no, s in list(M['no'].items()):
        m = re.search(r' ?(?:(\d{4})년 )?(\d+)월 (\d+)일까지 심사 위원회를 열어요\.$', s)
        if not m: continue
        e = f'{m[1]}{int(m[2]):02d}{int(m[3]):02d}' if m[1] else y8(m[2], m[3], no)
        if e >= asof: continue
        L = after(no, '상장폐지|실질심사|개선기간|심사위원회|정리매매'); L = [z for z in L if not re.search('대상결정|거래정지기간', sq(z[2])) and z[0] > no[:8]]
        t = re.sub(r'\s+', ' ', re.sub(r'^기타 ?시장 ?안내\s*\(?|\)\s*$', '', L[0][2])).strip() if L else ''
        M['no'][no] = f'{s[:m.start()]} {md(e, asof)}까지 심사 위원회를 열기로 했었어요. ' + (f'그 뒤 {md(L[0][0], asof)}에 ‘{t}’ 공시가 나왔어요.' if L and len(t) <= 40 else f'그 뒤 {md(L[0][0], asof)}에 심사에 대한 공시가 나왔어요.' if L else '결과를 알리는 공시는 받아 둔 목록에 아직 없어요.'); n[1] += 1
    for p, o in ((PE, E), (PM, M)): json.dump(o, open(p, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print('기한이 지난 안내: 관리종목 우려', n[0], '심사', n[1])
if __name__ == '__main__': sys.exit(not test()) if '--test' in sys.argv else main(sys.argv[1].rstrip('/'))
