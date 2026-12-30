#!/usr/bin/env python3
"""1년 넘게 남은 빚(비유동부채 안의 차입금과 사채): 재무상태표에서 → src/longdebt.json. 개요의 '빚과 현금'(src/over2.js owes)이 읽는다. 1년 안에 갚을 빚은 debttab.py
{종목: [9월 말 합, 지난 결산 말 합, [[이름, 9월 말, 지난 결산 말]…], 1이면 '적어도'(속을 모르는 장기금융부채가 더 있음)]} (억 원)
믿는 조건: 비유동부채 줄을 나무로 세워 맨 위 줄의 합이 비유동부채와 맞을 때만. 리스부채, 상환전환우선주, 파생상품, 보증금은 넣지 않는다
python3 -B tools/longdebt.py <보고서 폴더>    시험: --test"""
import collections, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import debttab as T
END = re.compile(r'(?:총)?유동(?:성)?(?:자산|부채)|부채(?:총계|합계|와)|자산(?:총계|합계)|자본|(?:총)?부채$|(?:지배|소유주)'); VAG = re.compile(r'(?!.*(?:파생|비금융|매입|보증|리스|기타))(?:장기|비유동)(?:성)?금융부채|비유동기타금융부채')
LONG = lambda n: bool(re.search(r'차입|사채|기업어음|장기부채|유동화채무|전환권조정|상환할증금|신주인수권조정|할인발행차금', n))
def block(R, tot):
    I = [i for i, r in enumerate(R) if re.fullmatch(r'(?:총)?비유동(?:성)?부채(?:합계|총계|계|소계)?(?:\[.*)?', r[0])]; vals = [R[i][1] for i in I if R[i][1] is not None and abs(R[i][1] - tot) <= max(2, abs(tot) * .01)]
    if not vals: return None
    for i in I:
        j = i + 1
        while j < len(R) and not END.match(R[j][0]) and not re.match('(?:총)?비유동(?:성)?부채', R[j][0]): j += 1
        for e in (j, *range(j - 1, max(i + 1, j - 4), -1)):
            if len([r for r in R[i + 1:e] if r[1]]) >= 1 and (z := T.tree(R[i + 1:e], vals[0])): return z
        j = i - 1
        while j >= 0 and not END.match(R[j][0]): j -= 1
        if i - j > 1 and (z := T.tree(R[j + 1:i], vals[0])): return z
    return None
def read(b, con, tot):
    for m in T.sheets(b, con):
        for off in (0, 1):
            R, u = T.table(m, off)
            if not R or not u or tot <= 0: continue
            L = block(R, tot / u)
            if L is None: continue
            D, Q = T.pick(L, LONG, T.NOT, VAG); f = [[r[0], round(r[1] * u, 2), round((r[2] or 0) * u, 2)] for r in D if r[1] or r[2]]; q = sum(r[1] or 0 for r in Q) * u
            # '장기금융부채' 한 줄뿐이면 그 이름 그대로
            if not f and len([r for r in Q if r[1]]) == 1 and re.match('장기금융부채', next(r for r in Q if r[1])[0]): r = next(r for r in Q if r[1]); f = [[r[0], round(r[1] * u, 2), round((r[2] or 0) * u, 2)]]; q = 0
            a = sum(x[1] for x in f); a1 = sum(x[2] for x in f)
            if a < -.01 or a > tot * 1.0001 + .1: return None
            return [round(a, 2), round(a1, 2), f, int(q > max(1, .03 * a))]
    return None
def test():
    b = '## 2-1. 연결 재무상태표\n(단위 : 백만원)\n' + '\n'.join(f'{n} | {a} | {c}' for n, a, c in [('자산', '', ''), ('유동자산', 100000, 90000), ('현금및현금성자산', 100000, 90000), ('부채', '', ''), ('유동부채', 20000, 10000), ('단기차입금', 15000, 8000), ('매입채무', 5000, 2000), ('비유동부채', 40000, 30000), ('장기차입금', 30000, 20000), ('전환사채', 5000, 5000), ('리스부채', 5000, 5000), ('부채총계', 60000, 40000), ('자본', '', ''), ('자본금', 1, 1), ('자본총계', 40000, 50000)] + [('줄', 0, 0)] * 9)
    z = read(b, True, 400); ok = z == [350.0, 250.0, [['장기차입금', 300.0, 200.0], ['전환사채', 50.0, 50.0]], 0]; print('시험', '통과' if ok else f'떨어짐 {z}'); return ok
def main(IN):
    s = open(H + '/../public/prokr.js', encoding='utf8').read(); P = json.JSONDecoder().raw_decode(s[s.index('{'):])[0]; K = P['cols']; i3 = P['Q'].index('2026Q3'); out = {}; st = collections.Counter()
    for t, v in P['co'].items():
        f = f'{IN}/{t}.txt.gz'; r = v[7][i3 - v[6]] if v[7] and 0 <= i3 - v[6] < len(v[7]) else None
        if not r or not os.path.exists(f) or T.SKIP.search(v[2]): continue
        li, cl = r[K.index('liab')], r[K.index('cl')]
        if li is None or cl is None: st['부채 칸이 빔'] += 1; continue
        if li - cl < .5: out[t] = [0, 0, [], 0]; st['비유동부채 없음'] += 1; continue
        z = read(T.body(gzip.open(f, 'rt', errors='replace').read())[1], v[3] == '연결', li - cl); st['읽음' if z else '못 읽음'] += 1
        if z: out[t] = z; st['장기 빚 있음'] += z[0] > .5
    json.dump(out, open(H + '/../src/longdebt.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print('1년 넘게 남은 빚', dict(st))
if __name__ == '__main__': sys.exit(not test()) if '--test' in sys.argv else main(sys.argv[1])
