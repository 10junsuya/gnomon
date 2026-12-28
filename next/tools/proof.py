#!/usr/bin/env python3
"""순이익을 '가장 크게' 바꾼 것을 말해도 되는지의 증거 → 상황 장부(public/jb)의 niw 에 th 와 un 을 넣는다. src/nicname.js 가 읽는다. inside.py 다음에 돌린다
th: [[갈래, 보고서의 이름, 이번, 1년 전, 묶음, [원문 글…]]]  기타손익, 금융손익, 지분법 묶음을 주석 표로 나눈 것을 뜻이 같은 것끼리 모두 더한 값(평가이익과 평가손실, 두 묶음의 환율). 억 원, 이익은 +
(proof 와 proopw 를 다시 돌리면 inrow.py 가 넣은 n1 과 inr 이 지워진다. 꼭 화면 글을 뽑아 inrow.py 를 다시 돌릴 것)
un: 속을 끝내 못 읽은 손익계산서 줄이나 뜻 모를 줄 가운데 가장 큰 금액. 말하려는 항목이 이것보다 넉넉히 클 때만 '가장 크게'라고 한다. 묶음을 통째로 못 읽었으면 1e9
믿는 바탕: 주석 표를 더한 값이 손익계산서의 줄과 이번, 1년 전 모두 맞은 것만 (inside.py)
python3 proof.py [회사코드 …]"""
import collections, glob, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import inside as I
BIG = 1e9
def themes(v):
    """inside.json 한 회사 → (갈래 표, 못 읽은 것의 크기)"""
    T, un = {}, 0
    for g, z in v.items():
        un = max(un, BIG if z.get('un') is None else z['un']); got = [0, 0]
        for x in z['i']:
            k = I.theme(x[0]); got[0] += x[1]; got[1] += x[2]
            if k == '?' or re.fullmatch(r'기타|그밖의?.*|기타의?(?:금융|영업외)?(?:수익|비용|손익|이익|손실)', re.sub(r'\([^)]*\)|\s', '', x[0])): un = max(un, abs(x[1]), abs(x[2])); continue
            if g == '지분법과 관계기업' and k not in ('stake', 'imp') and '지분법' in x[0]: k = 'eq'
            q = T.setdefault(k, [k, {}, 0, 0, collections.Counter(), []]); q[1][x[0]] = q[1].get(x[0], 0) + abs(x[1] - x[2]); q[2] += x[1]; q[3] += x[2]; q[4][g] += abs(x[1] - x[2]); q[5] += [(abs(x[1] - x[2]), w) for w in x[4:]]
        if z.get('ok') and any(abs(got[j] - z['t'][j]) > max(.5, .02 * abs(z['t'][j])) for j in (0, 1)): un = max(un, *(abs(got[j] - z['t'][j]) for j in (0, 1)))   # 읽은 줄을 더한 값이 묶음과 안 맞는 만큼은 모르는 것
    # 이익 줄과 손실 줄이 짝이면 하나로 더한다 (지분법이익 90억과 지분법손실 −118억, 금융보증수익과 금융보증비용)
    ST = collections.defaultdict(list)
    for k in T:
        m = re.match(r'(.{2,}?)(?:이익|손실|수익|비용|차익|차손)(?:\([^)]*\))?$', re.sub(r'\s|\(계약\)', '', k))
        if m and m[1] not in ('이자', '수수료', '임대', '금융', '기타', '영업외'): ST[m[1]].append(k)
    for s, K in ST.items():
        if len(K) < 2: continue
        z = [('eq' if s == '지분법' else s + '손익'), {('지분법손익' if s == '지분법' else s + '손익'): 1, '': 0}, 0, 0, collections.Counter(), []]
        for k in K: q = T.pop(k); z[2] += q[2]; z[3] += q[3]; z[4] += q[4]; z[5] += q[5]
        o = T.get(z[0])
        if o: o[2] += z[2]; o[3] += z[3]; o[4] += z[4]; o[5] += z[5]; o[1][''] = 0
        else: T[z[0]] = z
    L = [[k, max(n, key=n.get), round(a, 2), round(b, 2), (g.most_common(1) or [['기타손익']])[0][0], [w for _, w in sorted(q, key=lambda z: -z[0])][:4], *([1] if len(n) > 1 else [])] for k, n, a, b, g, q in T.values()]
    return sorted(L, key=lambda x: -abs(x[2] - x[3])), round(un, 2)
def main(only):
    D = json.load(open(H + '/inside.json')); st = collections.Counter()
    for f in sorted(glob.glob(os.environ.get('JBOUT', H + '/../public/jb') + '/*.js')):
        c = os.path.basename(f)[:-3]; s = open(f, encoding='utf8').read()
        if only and c not in only or ']={' not in s: continue
        i = s.index(']={') + 2; J, e = json.JSONDecoder().raw_decode(s[i:]); N = J.get('niw')
        if not N: continue
        st['순이익 묶음'] += 1; L, un = themes(D.get(c, {})); have = set(D.get(c, {})); lack = [abs(z) for g in N['g'] if g[0] not in ('법인세', '중단영업') and g[0] not in have for z in g[1:3]]
        T = abs(sum(g[1] - g[2] for g in N['g'])); N['th'] = [x for x in L if abs(x[2] - x[3]) >= max(.5, .05 * T)][:8]; N['un'] = BIG if lack and max(lack) > .3 else un; st['모두 읽음'] += N['un'] < BIG
        n = s[:i] + json.dumps(J, ensure_ascii=False, separators=(',', ':')) + s[i + e:]
        if n != s: open(f, 'w', encoding='utf8').write(n)
    print('증거', dict(st))
if __name__ == '__main__': main(sys.argv[1:])
