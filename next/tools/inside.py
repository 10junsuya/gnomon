#!/usr/bin/env python3
"""기타손익과 금융손익의 속: 어느 항목이 어느 묶음, 손익계산서의 어느 줄 안에 있나 → tools/inside.json(원문 줄까지)과 public/inside.js(화면용)
질문과 대본이 "그 안에서는", "여기에는"이라고 말할 때 이것만 본다. 여기에 없으면 어디 안에 있다고 말하지 않는다.
믿는 조건은 fxtab.py, proopw.py 와 같다: 손익계산서의 줄마다 주석 표를 더한 값이 이번 석 달과 1년 전 석 달 모두 맞을 때만. 환율은 fxtab.json 의 값을 그대로 쓴다.
{종목: {묶음: {t: [이번, 1년 전], ok: 1(속을 모두 읽음), i: [[이름, 이번, 1년 전, 줄 이름, 원문 글], …]}}}  억 원. 이익은 +, 손실은 −
python3 inside.py <보고서 원문 폴더>"""
import collections, gzip, itertools, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import proopw as O, fxtab as F
TH = [('fx', r'^환율$'), ('firm', r'확정계약'), ('retire', r'사채상환|사채의?상환'), ('land', r'투자부동산.*평가'), ('stake', r'(?:관계|종속|공동)기업.*(?:처분|매각)|지분.*처분'), ('sell', r'(?:유형|무형|사용권|고정|비유동|리스|투자부동산).*(?:처분|매각)|매각예정'), ('imp', r'손상(?!각)'), ('fsell', r'(?:금융|증권|투자자산|투자주식|출자금|채권).*(?:처분|매각)(?!.*매출채권)'), ('val', r'평가|파생|선물|선도|스왑|공정가치|거래일'), ('int', r'이자.*(?:비용|원가)$|^이자$'), ('got', r'이자.*수익$|이자수익')]
def theme(n):
    """항목의 갈래. 뜻이 같은 것끼리 더한다. 묶음 이름만 적힌 줄(기타수익, 금융비용)은 속이 아니라 '?'"""
    q = re.sub(r'\([^)]*\)|\s|^[ⅠⅡⅢⅣIVX\d.가-하]+\.', '', n)
    if re.fullmatch(r'(?:순|기타|금융|영업외|그밖의?|기타의?|잡)*(?:수익|비용|손익|이익|손실|원가)|.*(?:합계|소계)', q) and not re.fullmatch(r'잡(?:이익|손실|수익|비용)', q): return '?'
    if '매출채권' in q: return q
    # 공정가치나 파생이라는 이름이 붙어도 이자, 배당, 판 것, 거래해서 난 것은 값이 바뀐 것이 아니다 (서울도시가스: 공정가치 금융자산의 이자수익 38.9억을 평가이익에 더해 51억이라고 했다)
    if re.search(r'이자(?!율)', q): return 'got' if re.search(r'수익$|이익$', q) else 'int' if re.search(r'비용|원가', q) else q
    if re.fullmatch(r'잡(?:이익|손실|수익|비용|수입|손익)', q): return '잡'   # 잡손실만 읽고 잡이익을 빼던 것 (한국타이어 331억 이익 → 77억 손실이 아니라 19억 손실 → 63억 손실)
    if '배당' in q: return 'div'
    if re.search(r'공정가치|파생|선도|선물|스왑|옵션', q) and not re.search('평가', q):
        if re.search(r'파생|선도|선물|스왑|옵션', q): return 'dsell' if re.search(r'거래(?!일)|처분|정산|결제|청산', q) else 'dmix'
        if re.search(r'처분|매각|상환', q): return 'fsell'
        if re.search(r'이익|손실|손익', q): return 'fmix'
    return next((k for k, r in TH if re.search(r, q)), q)
def one(t, con, B, FT):
    IS = O.isrows(t, con); L = t.split('\n'); T_ = None; out = {}
    for nm, now, was, lines in B['b']:
        if nm in ('법인세', '중단영업'): continue
        out[nm] = {'t': [now, was], 'un': None, 'i': []}   # un: 속을 못 읽은 줄 가운데 가장 큰 금액. None 이면 묶음을 통째로 못 읽음
        V = [(n, IS[re.sub(r'\s', '', n)]) for n in lines if re.sub(r'\s', '', n) in IS]
        if not V or len(V) != len(lines) or len(V) > 6: continue
        sg = next((z for z in itertools.product((1, -1), repeat=len(V)) if all(abs(sum(q * v[1][j] for q, v in zip(z, V)) - (now, was)[j]) <= .05 for j in (0, 1))), None)
        if not sg: continue
        it, ok, un = [], 1, 0; eq = nm == '지분법과 관계기업'
        for s_, (n, (a, b)) in zip(sg, V):
            if max(abs(a), abs(b)) < .3: continue
            if T_ is None: T_ = F.tabs(L, O)
            z9 = F.straight(L, a, b, 1); hit = [[O.clean(q[0]) or q[0], q[1], q[2], q[3] + 1, L[q[3]][:160], *([L[q[4]][:160]] if q[4] != q[3] else [])] for q in z9 if not O.TOT.match(O.clean(q[0]))] if z9 else O.deep(T_, a, b, L)
            if hit and any(re.search(r'귀속|총 ?포괄|당기순|분기순|주당', q[0]) for q in hit): hit = None
            if hit and not O.wrong(hit, s_, L): it += [[q[0], round(s_ * q[1], 2), round(s_ * q[2], 2), n, *q[4:]] for q in hit if max(abs(q[1]), abs(q[2])) >= .05]
            elif eq or F.isfx(n) or F.CANT.match(re.sub(r'\s', '', n)): it.append([n, round(s_ * a, 2), round(s_ * b, 2), n, f'손익계산서 | {n}'])
            else: ok = 0; un = max(un, abs(a), abs(b))
        fx = (FT.get('g') or {}).get(nm)
        if fx: it = [x for x in it if not F.isfx(x[0])] + [['환율', fx[0], fx[1], '', *[q[3] for q in fx[2][:4]]]]
        elif 'all' not in FT and any(F.isfx(x[0]) for x in it): un = max([un] + [abs(v) for x in it if F.isfx(x[0]) for v in x[1:3]]); it = [x for x in it if not F.isfx(x[0])]; ok = 0
        out[nm] = {'t': [now, was], 'un': round(un, 2), **({'ok': 1} if ok else {}), 'i': sorted(it, key=lambda x: -max(abs(x[1]), abs(x[1] - x[2])))}
    return out
def main(FL):
    b = open(H + '/../public/below.js', encoding='utf8').read(); BL = json.JSONDecoder().raw_decode(b[b.index('{', b.index('=')):])[0]['co']; s = open(H + '/../public/prokr.js', encoding='utf8').read(); P = json.JSONDecoder().raw_decode(s[s.index('{'):])[0]['co']; FX = F.load(); out = {}; st = collections.Counter()
    for c, B in BL.items():
        f = f'{FL}/{c}.txt.gz'
        if not B.get('b') or c not in P or not os.path.exists(f): continue
        z = one(F.SP.sub(lambda m: m[0].replace(' ', ''), gzip.open(f, 'rt', errors='replace').read()), P[c][3] == '연결', B, FX.get(c, {})); st['회사'] += 1; st['묶음'] += len(z); st['모두 읽은 묶음'] += sum('ok' in g for g in z.values())
        if z: out[c] = z
    json.dump(out, open(H + '/inside.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    small = {}
    for c, v in out.items():
        for g, z in v.items():
            if g == '지분법과 관계기업': continue
            T, ok = {}, z.get('ok', 0)
            for x in z['i']:
                k = theme(x[0]); ok = 0 if k == '?' else ok
                if k != '?': q = T.setdefault(k, [k, 0, 0]); q[1] += x[1]; q[2] += x[2]
            m = max(abs(z['t'][0]), abs(z['t'][0] - z['t'][1])); I = sorted(([k, round(a, 2), round(b, 2)] for k, a, b in T.values() if max(abs(a), abs(b), abs(a - b)) >= max(.3, .08 * m)), key=lambda x: -max(abs(x[1]), abs(x[1] - x[2])))[:9]
            if I: small.setdefault(c, {})[g] = [*z['t'], ok, I]
    open(H + '/../public/inside.js', 'w', encoding='utf8').write('window.INSIDE=' + json.dumps({'q': '2026Q3', 'co': small}, ensure_ascii=False, separators=(',', ':')) + ';'); print('속을 읽은 것', dict(st))
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else '/tmp/qkr/all')
