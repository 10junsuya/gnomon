#!/usr/bin/env python3
"""비교 화면의 견줄 회사 손질 (AI 없음) → src/vsmore.json   쓰기: python3 vsmore.py
drop {종목: [뺄 회사]}: 추천에 든 회사 가운데 석 달 매출이 30배(같은 업종은 50배) 넘게 크거나 작은 곳(원익큐브와 LG화학 202배), 사다 파는 회사와 만드는 회사
fill {종목: [회사]}: 추천이 비었을 때 같은 업종에서 매출(금융은 자산)이 가장 가까운 넷. 화면은 '같은 사업'이 아니라 '같은 업종에서 크기가 비슷한 곳'이라고 말한다
public/propeer.js 나 public/fact 를 다시 만든 뒤에 돌린다"""
import glob, json, math, os, re
H = os.path.dirname(os.path.abspath(__file__)); J = lambda f: (lambda s: json.JSONDecoder().raw_decode(s[s.index('{'):])[0])(open(f, encoding='utf8').read())
P = J(H + '/../public/prokr.js'); PE = J(H + '/../public/propeer.js')['co']; C = P['cols']; I = P['Q'].index('2026Q3'); co = P['co']
FIN = re.compile('은행|보험|증권|금융|투자·신탁|리츠'); F2 = re.compile('은행|보험|증권|투자·신탁|리츠'); ONLY = {'029780', '033780'}   # 견줄 곳이 정말 없는 회사(카드, 담배)는 비워 둔다
def g(t, k):
    v = co[t]; j = I - v[6]; return v[7][j][C.index(k)] if v[7] and 0 <= j < len(v[7]) and v[7][j] else None
def size(t): return g(t, 'assets') if FIN.search(co[t][2]) else g(t, 'rev')
def kinds():
    """상품(사다 파는 것)의 몫. 갈래를 적은 표만"""
    O = {}
    for f in glob.glob(H + '/../public/fact/*.js'):
        s = open(f, encoding='utf8').read(); m = re.search(r'\]\s*=\s*\{', s)
        if not m: continue
        d = json.JSONDecoder().raw_decode(s[m.end() - 1:])[0]; R = (d.get('now') or d.get('sold') or {}).get('r') or []; K = [(re.sub(r'\s', '', f'{r[2]} {r[1]} {r[0]}' if not r[2] else r[2]), r[4]) for r in R if r[4] and r[4] > 0]
        a = sum(p for k, p in K if '상품' in k and '제품' not in k); b = sum(p for k, p in K if '제품' in k and '상품' not in k)
        if a + b > 60: O[os.path.basename(f)[:-3]] = a / (a + b)
    return O
def main():
    K = kinds(); drop, fill = {}, {}; n = [0, 0]; own = {}
    for t in co:
        if not co[t][7]: continue
        p = PE.get(t) or ['', '']; ai = p[0].split() or (p[4].split() if len(p) > 4 and isinstance(p[4], str) else []); s = size(t); bad = []; far = {}
        for c in ai:
            if c not in co: continue
            z = size(c); r = max(z / s, s / z) if s and z and s > 0 and z > 0 else 1; same = co[c][2] == co[t][2]
            if bool(F2.search(co[t][2])) != bool(F2.search(co[c][2])) and not re.search('지주', co[t][2] + co[c][2]): bad.append(c); n[1] += 1   # 리츠와 주유소
            elif r > (50 if same else 30): bad.append(c); far[c] = (r, same); n[0] += 1
            elif t in K and c in K and not same and '도매·상사' in (co[t][2], co[c][2]) and (K[t] >= .8 and K[c] <= .2 or K[t] <= .2 and K[c] >= .8): bad.append(c); n[1] += 1
        if ai and all(c in bad for c in ai if c in co): bad = [c for c in bad if not (c in far and far[c][1] and far[c][0] <= 100)]   # 하나도 안 남으면 같은 업종은 100배까지 둔다
        if bad: drop[t] = bad
        if [c for c in ai if c in co and c not in bad] or t in ONLY: continue
        L = [c for c in co if c != t and co[c][2] == co[t][2] and co[c][7] and size(c) and size(c) > 0 and c not in bad and not (t in K and c in K and abs(K[t] - K[c]) > .6)]
        hold = lambda c: bool(re.search('홀딩스|지주$', co[c][0]))
        if co[t][2] == '지주·투자': L = [c for c in L if hold(c) == hold(t)] or L
        if not s or s <= 0: continue
        L = sorted((c for c in L if .1 <= size(c) / s <= 10), key=lambda c: (abs(math.log(size(c) / s)), c))[:4]
        if len(L) >= 2: fill[t] = L
    json.dump({'drop': drop, 'fill': fill}, open(H + '/../src/vsmore.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print('크기가 너무 달라 뺀 짝', n[0], ', 장사하는 법이 다른 짝', n[1], ', 손댄 회사', len(drop), ', 업종에서 채운 회사', len(fill))
if __name__ == '__main__': main()
