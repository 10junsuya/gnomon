#!/usr/bin/env python3
"""큰 고객의 1년 전 값이 정말 그 고객의 1년 전 값인지 원문 표의 머리줄로 확인한다 → tools/custprev.json   (tools/bigev.mjs 가 읽는다. 여기에 없는 고객에게는 1년 전 값을 말하지 않는다)
python3 tools/custprev.py [보고서 글 폴더:다른 폴더 …]
{종목: {no 접수번호, r: {고객 이름: [올해 숫자, 1년 전 숫자, 올해 원문 줄, 1년 전 원문 줄, 몫 %]}}}   숫자는 표에 적힌 단위 그대로
받아들이는 꼴은 둘뿐이다. ① 바로 위 머리줄에 '당분기 | 전분기' 가 나란히 있고 줄 이름이 그 고객 ② '당분기' 표와 '전분기' 표가 따로 있고 머리줄이나 줄 이름이 같은 자리. '2025년', '전기' 처럼 한 해 값인 칸은 쓰지 않는다."""
import glob, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); SRC = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/qkr/quarter-kr:/tmp/filings-kr').split(':')
norm = lambda s: re.sub(r'\s+', ' ', s or '').strip(); key = lambda s: re.sub(r'\(주\)|㈜|주식회사|\(\*?주?\d*\)|\(\*+\d*\)|[\s*]', '', s)
PRE = re.compile(r'^(주요|외부|단일)?(고객|거래처|매출처|회사)(사|명)?(매출)?(?=.)|(?<=^[A-Z가-하])(사|社|고객|거래처|회사)(매출액)?$|(?<=\)$)$'); base = key; key = lambda s: re.sub(r'[()]', '', PRE.sub('', base(s))) or base(s)
NUM = re.compile(r'\(?[\d,]+(\.\d+)?\)?\s*%?$')
def num(z):
    z = z.strip(); return float(re.sub(r'[,%()\s]', '', z)) if NUM.match(z) and re.search(r'\d', z) else None
cells = lambda l: [z.strip() for z in l.split('|')]
QP = re.compile(r'전\s*(3\s*)?분\s*기(?!\s*말)|전기\s*3\s*분기|\(전\)\s*기?\s*3?\s*분\s*기|2025년\s*(3분기|1\s*[~-]\s*9월|9월)|제\s*\d+\s*기\s*3분기\s*\(?전|2025[.년]\s*0?1[.월]\s*0?1일?.{0,8}2025[.년]\s*0?9')
QN = re.compile(r'당\s*(3\s*)?분\s*기|당기\s*3\s*분기|\(당\)\s*기?\s*3?\s*분\s*기|2026년\s*(3분기|1\s*[~-]\s*9월|9월)|2026[.년]\s*0?1[.월]\s*0?1일?.{0,8}2026[.년]\s*0?9')
isnum = lambda l: any((v := num(z)) is not None and v >= 1000 for z in cells(l)[1:])
def heads(L, i):
    """그 줄이 든 표의 머리줄들(가까운 것부터)"""
    out = []
    for j in range(i - 1, max(-1, i - 26), -1):
        l = L[j]
        if not l.strip(): continue
        if isnum(l): 
            if out and not QN.search(l): break
            continue
        out.append((j, l))
        if QN.search(l) or len(out) > 5: break
    return out
def find(L, i, name):
    c = cells(L[i]); v = [(j, num(z)) for j, z in enumerate(c) if num(z) is not None]; hs = heads(L, i); hd = next(((j, l) for j, l in hs if QN.search(l)), None)
    if not v or not hd: return None
    b = cells(hd[1]); a = next((j for j, z in enumerate(b) if QN.search(z)), None); p = next((j for j, z in enumerate(b) if QP.search(z)), None); mine = any(key(z) and key(z) == key(name) for z in c)
    if a is not None and p is not None and p > a:
        if not mine: return None                                                    # 줄 이름이 그 고객이 아니면 옆 칸은 다른 고객일 수 있다
        raw = [j for j, z in v if not c[j].endswith('%')]; pc = any(re.search(r'%|비율|비중|비 중', z) for _, l in hs for z in cells(l)) or any(c[j].endswith('%') for j, _ in v); d = dict(v)
        if len(v) == 2 and len(raw) == 2: return d[v[0][0]], d[v[1][0]], L[i]
        if len(v) == 4 and pc and d[v[1][0]] <= 100 and d[v[3][0]] <= 100: return d[v[0][0]], d[v[2][0]], L[i]
        return None
    if QP.search(hd[1]): return None
    # 따로 있는 전분기 표
    k = next((j for j in range(i + 1, min(len(L), i + 40)) if QP.search(L[j]) and not QN.search(L[j]) and len(L[j]) < 60 and not isnum(L[j])), None)
    if k is None: return None
    if mine:
        w = next((L[j] for j in range(k + 1, min(len(L), k + 25)) if any(key(z) and key(z) == key(name) for z in cells(L[j])) and isnum(L[j])), None)
        if not w: return None
        x = [num(z) for z in cells(w) if num(z) is not None]; return (v[0][1], x[0], w) if len(x) == len(v) else None
    side = next((cells(l) for j, l in hs if j > hd[0] and any(key(z) and key(z) == key(name) for z in cells(l))), None)
    if not side: return None
    n = next(j for j, z in enumerate(side) if key(z) == key(name)); lab = c[0]
    for j in range(k + 1, min(len(L), k + 12)):
        if any(key(z) == key(name) for z in cells(L[j])) and not isnum(L[j]):
            m = next(z for z, y in enumerate(cells(L[j])) if key(y) == key(name)); w = next((cells(L[q]) for q in range(j + 1, min(len(L), j + 6)) if cells(L[q])[0] == lab), None)
            if w and len(c) - len(side) == len(w) - len(cells(L[j])):
                o = len(c) - len(side); x, y = num(c[n + o]) if n + o < len(c) else None, num(w[m + o]) if m + o < len(w) else None
                return (x, y, ' | '.join(w)) if x and y is not None else None
            return None
if __name__ == '__main__':
    P = {}; R, T = {}, dict(회사=0, 고객=0, 확인=0)
    for d in SRC:
        for f in glob.glob(d + '/*.txt.gz'): P.setdefault(os.path.basename(f)[:-7], []).append(f)
    try: s = open(H + '/../public/whyq.js').read(); WQ = json.loads(s[s.index('{'):])['co']
    except (OSError, ValueError): WQ = {}
    for f in sorted(glob.glob(H + '/../public/fact/*.js')):
        t = os.path.basename(f)[:-3]; s = open(f).read(); i = s.find('"top":{'); top = json.JSONDecoder().raw_decode(s[i + 6:])[0].get('r') if i > 0 else None
        rows = [(r[0], r[3], r[2]) for r in top or [] if len(r) > 3 and r[3]] or [(z[0], z[5], z[2]) for z in WQ.get(t, {}).get('c', [])]
        if not rows: continue
        T['회사'] += 1; L = None
        for g in P.get(t, []):
            x = gzip.open(g, 'rt', errors='ignore').read().split('\n')
            if '2026.09' in x[0]: L = x; break
        if not L: continue
        end = next((i for i, l in enumerate(L) if i and l.startswith('=== ')), len(L)); N = {}
        for i, l in enumerate(L[:end]):
            if '|' in l and len(l) < 400: N.setdefault(norm(l), []).append(i)
        o = {}
        for name, q, pc in rows:
            T['고객'] += 1
            for i in N.get(norm(q), [])[:3]:
                z = find(L, i, name)
                if z: o[name] = [z[0], z[1], norm(q)[:160], norm(z[2])[:160], pc]; T['확인'] += 1; break
        if o: R[t] = {'no': re.search(r'rcpNo=(\d{14})', L[0])[1], 'r': o}
    json.dump(R, open(H + '/custprev.json', 'w'), ensure_ascii=False, separators=(',', ':')); print(T, len(R))
