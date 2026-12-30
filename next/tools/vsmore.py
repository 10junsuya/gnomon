#!/usr/bin/env python3
"""비교 화면의 견줄 회사 손질 (AI 없음) → src/vsmore.json   쓰기: python3 vsmore.py
drop {종목: [뺄 회사]}: 추천에 든 회사 가운데 석 달 매출이 30배(같은 업종은 50배) 넘게 크거나 작은 곳(원익큐브와 LG화학 202배), 사다 파는 회사와 만드는 회사
fill {종목: [회사]}: 추천이 비었을 때 같은 업종에서 매출(금융은 자산)이 가장 가까운 넷. 화면은 '같은 사업'이 아니라 '같은 업종에서 크기가 비슷한 곳'이라고 말한다
near {종목: [회사]}: 추천이 비었지만 하는 일이 가까운 곳(propeer 의 둘째 칸)이 있으면 그쪽을 먼저. 업종만 같고 하는 일이 다른 곳(진도와 디모아)보다 낫다
public/propeer.js 나 public/fact 를 다시 만든 뒤에 돌린다"""
import glob, json, math, os, re
H = os.path.dirname(os.path.abspath(__file__)); J = lambda f: (lambda s: json.JSONDecoder().raw_decode(s[s.index('{'):])[0])(open(f, encoding='utf8').read())
P = J(H + '/../public/prokr.js'); PE = J(H + '/../public/propeer.js')['co']; C = P['cols']; I = P['Q'].index('2026Q3'); co = P['co']
FIN = re.compile('은행|보험|증권|금융|투자·신탁|리츠'); F2 = re.compile('은행|보험|증권|투자·신탁|리츠'); NONEAR = {'137940', '405100', '205470', '064090'}   # 사업이 바뀌었거나(넥스트아이는 화장품) 읽어 보니 다른 일을 하는 짝
ONLY = {'029780', '033780'}   # 견줄 곳이 정말 없는 회사(카드, 담배)는 비워 둔다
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
    NM = {co[c][0]: c for c in co if co[c][7]}; DF = {}
    for l in open(H + '/vsdiff.txt', encoding='utf8'):   # 하는 일이 다른 짝 (손으로 고른 것)
        if l[0] != '#' and '|' in l: a, b = l.rstrip('\n').split('|'); DF[NM.get(a, a)] = {NM.get(x, x) for x in b.split(',')}
    W9 = json.load(open(H + '/vsweight.json', encoding='utf8')) if os.path.exists(H + '/vsweight.json') else {}; FW = W9.get('fin', {})
    for a, L9 in W9.get('bad', {}).items(): DF.setdefault(a, set()).update(x[0] for x in L9)   # 매출의 10%가 안 되는 사업으로 고른 짝 (tools/vsweight.py)
    K = kinds(); drop, fill, near = {}, {}, {}; n = [0, 0]; own = {}
    for t in co:
        if not co[t][7]: continue
        p = PE.get(t) or ['', '']; ai = p[0].split() or (p[4].split() if len(p) > 4 and isinstance(p[4], str) else []); s = size(t); bad = []; far = {}
        for c in ai:
            if c not in co: continue
            if c in DF.get(t, ()): bad.append(c); n[1] += 1; continue
            z = size(c); r = max(z / s, s / z) if s and z and s > 0 and z > 0 else 1; same = co[c][2] == co[t][2]
            if bool(F2.search(co[t][2])) != bool(F2.search(co[c][2])) and not re.search('지주', co[t][2] + co[c][2]): bad.append(c); n[1] += 1   # 리츠와 주유소
            elif r > (50 if same else 30 if p[0] else 10): bad.append(c); far[c] = (r, same); n[0] += 1
            elif t in K and c in K and not same and '도매·상사' in (co[t][2], co[c][2]) and (K[t] >= .8 and K[c] <= .2 or K[t] <= .2 and K[c] >= .8): bad.append(c); n[1] += 1
        if ai and all(c in bad for c in ai if c in co): bad = [c for c in bad if not (c in far and far[c][1] and far[c][0] <= 100)]   # 하나도 안 남으면 같은 업종은 100배까지 둔다
        if bad: drop[t] = bad
        if [c for c in ai if c in co and c not in bad] or t in ONLY: continue
        nr = [c for c in (p[1].split() if len(p) > 1 and not (len(p) > 3 and p[3]) else []) if c in co and co[c][7] and c not in bad and c not in DF.get(t, ()) and size(c) and s and s > 0 and max(size(c) / s, s / size(c)) <= 100][:4]
        if nr and t not in NONEAR and t not in FW: near[t] = nr
        L = [c for c in co if c != t and co[c][2] == co[t][2] and co[c][7] and size(c) and size(c) > 0 and c not in bad and not (t in K and c in K and abs(K[t] - K[c]) > .6)]
        if t in FW: s = g(t, 'rev'); size9 = lambda c: g(c, 'rev'); L = [c for c in co if c != t and co[c][7] and (c in FW or co[c][2] == '증권' and c not in ('204620', '377300')) and (size9(c) or 0) > 0 and c not in bad]   # 금융이 매출의 절반을 넘는 곳은 그런 곳과 증권사 가운데서
        hold = lambda c: bool(re.search('홀딩스|지주$', co[c][0]))
        if co[t][2] == '지주·투자' and t not in FW: L = [c for c in L if hold(c) == hold(t)] or L
        if not s or s <= 0: continue
        sz = size9 if t in FW else size; L = sorted((c for c in L if .1 <= sz(c) / s <= 10), key=lambda c: (abs(math.log(sz(c) / s)), c))[:4]
        if t in FW and len(L) < 2: L = sorted((c for c in co if c != t and co[c][7] and (c in FW or co[c][2] == '증권') and (size9(c) or 0) > 0 and c not in bad), key=lambda c: abs(math.log(size9(c) / s)))[:6]
        if len(L) >= 2: fill[t] = L
    # 제 모회사나 제 자회사와는 견주지 않는다: 매일홀딩스의 숫자에는 매일유업이 이미 들어 있다 (tools/parent.json)
    PA = {c: v[0] for c, v in json.load(open(H + '/parent.json')).items()}; k9 = 0
    for c, q in PA.items():
        for a, b in ((c, q), (q, c), *(((c, PA[q]), (PA[q], c)) if q in PA else ())):
            if b not in drop.setdefault(a, []): drop[a].append(b); k9 += 1
            for D9 in (fill, near):
                if isinstance(D9.get(a), list) and b in D9[a]: D9[a].remove(b)
    print('하는 일이 다른 짝', sum(c not in co for v in DF.values() for c in v), '개 이름 못 찾음, 뺀 짝', sum(map(len, DF.values())), '모르는 회사', [t for t in DF if t not in co])
    print('모회사와 자회사라 뺀 짝', k9)
    json.dump({'drop': drop, 'fill': fill, 'near': near}, open(H + '/../src/vsmore.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print('크기가 너무 달라 뺀 짝', n[0], ', 장사하는 법이 다른 짝', n[1], ', 손댄 회사', len(drop), ', 업종에서 채운 회사', len(fill), ', 하는 일이 가까운 곳이 있는 회사', len(near))
if __name__ == '__main__': main()
