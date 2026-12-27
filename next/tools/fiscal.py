#!/usr/bin/env python3
"""결산 달이 12월이 아닌 회사의 분기를 달력에 맞춘다.
받은 자료(data/kr/detail-*.json)의 분기 이름은 "보고서가 끝나는 달의 해 + 그 회사의 몇째 분기"예요. 6월 결산이면 2026Q1 = 2026년 7~9월, 2026Q3 = 2026년 1~3월.
게다가 4분기(한 해 − 아홉 달)와 현금흐름(누적 − 앞 누적)을 같은 "해" 안에서 빼서, 사업연도가 해를 넘는 회사는 다른 사업연도끼리 뺀 값이 들어 있어요.
python3 tools/fiscal.py <보고서 원문 폴더> [사업보고서 글 폴더]  → fy.json {종목코드: {m: 결산 달, off: 못 맞추는 까닭, now: 2026년 9월 말 보고서의 숫자, yr: {해: {칸: 한 해 값}}}}
결산 달은 보고서에 적힌 기간 날짜로 정해요(회사 목록의 결산 달이 틀린 곳이 있음). prokr.py 가 align 과 cal 을 부른다."""
import gzip, json, os, re, sys, glob
H = os.path.dirname(os.path.abspath(__file__)); PATH = H + '/fy.json'
IS = ['rev', 'cogs', 'gp', 'sga', 'op', 'ni']; FLOW = IS + ['cfo', 'capex']
HALF = '이 회사는 결산을 1년에 두 번이나 네 번 해서, 받은 자료만으로는 석 달씩 나눈 숫자를 만들 수 없어요. 그래서 매출과 이익을 비우고, 다른 회사와 견주지 않아요.'
HALF3 = '이 회사는 결산을 1년에 두 번이나 네 번 해요. 이번 석 달(7~9월)의 매출과 이익은 보고서에 적혀 있어 넣었어요. 앞 분기는 석 달씩 나눈 값이 받은 자료에 없어 비웠고, 1년 전과 견주지 않아요.'
load = lambda: json.load(open(PATH, encoding='utf8')) if os.path.exists(PATH) else {}
wrap = lambda e: (e - 1) % 12 + 1                       # 달 1~12
end = lambda m, n: wrap(m + 3 * n)                      # 결산 달이 m 인 회사의 n째 분기가 끝나는 달
idx = lambda q: int(q[:4]) * 4 + int(q[5]) - 1
name = lambda i: f'{i // 4}Q{i % 4 + 1}'
gap = lambda m: 4 - (m + 2) // 3                        # 달력 분기에 더하면 사업연도 분기: 6월 결산이면 2026Q2(달력) → 2026Q4(사업연도)
cal = lambda q, m: name(idx(q) - gap(m))                # 사업연도 분기 → 달력 분기 (끝나는 달이 든 분기)
fis = lambda q, m: name(idx(q) + gap(m))


def align(rows, cols, m):
    """받은 분기 {이름: [값…, 계산값표시]} → {사업연도 분기: {칸: 값}}. 다른 사업연도끼리 뺀 칸은 누적을 되살려 다시 빼고, 못 되살리면 비운다"""
    R = {(int(q[:4]), int(q[5])): r for q, r in rows.items()}; ix = {k: i for i, k in enumerate(cols)}; out = {}
    def cum(y, n, k):
        v = [R.get((y, i)) for i in range(1, n + 1)]; v = [r and r[ix[k]] for r in v]; return None if None in v else sum(v)
    for (y, n), r in R.items():
        o = dict(zip(cols, r)); mask = r[len(cols)] if len(r) > len(cols) else 0; e = end(m, n)
        y0 = y if n == 1 or end(m, n - 1) < e else y - 1   # 앞 분기가 끝난 해
        for k in FLOW:
            if n > 1 and y0 != y and (n == 4 or mask >> ix[k] & 1 or k in ('cfo', 'capex')):
                a, b = cum(y, n, k), cum(y0, n - 1, k); o[k] = None if None in (a, b) or k == 'capex' and a - b < 0 else a - b
        out[fis(f'{y}Q{(e + 2) // 3}', m)] = o
    return out


def fill(F, m, z):
    """2026년 9월 말 보고서와 사업보고서에 적힌 숫자로 빈칸을 채운다. F 는 사업연도 분기(원 단위). 돌려주는 것: 채운 칸 수"""
    n = 0; at = lambda q, k: (F.get(q) or {}).get(k); E = 1e8; cur = fis('2026Q3', m); now = z.get('now', {})
    for y, v in z.get('yr', {}).items():   # 한 해 − 앞 세 분기
        q4 = f'{fis(cal_of_year(y, m), m)[:4]}Q4'
        if q4 not in F: F[q4] = {}
        for k, a in v.items():
            p = [at(q4[:5] + str(i), k) for i in (1, 2, 3)]
            if at(q4, k) is None and None not in p: F[q4][k] = a * E - sum(p); n += 1
    if now:
        r = F.setdefault(cur, {}); fresh = not any(v is not None for v in r.values())
        for k, v in now.items():
            if r.get(k) is not None: continue
            if k in IS and z.get('full'):   # 9월 말이 결산: 한 해에서 앞 세 분기를 뺀다
                p = [at(cur[:5] + str(i), k) for i in (1, 2, 3)]
                if None in p: continue
                r[k] = v[0] * E - sum(p)
            elif k in ('cfo', 'capex'):   # 사업연도 첫날부터의 누적에서 앞 분기들을 뺀다
                p = [at(cur[:5] + str(i), k) for i in range(1, int(cur[5]))]
                if None in p or k == 'capex' and v[0] * E < sum(p): continue
                r[k] = v[0] * E - sum(p)
            else: r[k] = v[0] * E
            n += 1
    return n


def more(t, con):
    """9월 말 보고서의 재무상태표와 현금흐름표에서 filing 이 못 읽은 줄: {칸: [올해, 앞 해]} (억 원)"""
    import prosrc as S; import prioryear as Y; p = '2' if con else '4'; o = {}
    a = re.split(r'(?m)^=== (.*?) ===$', t); b = next((a[i + 1] for i in range(1, len(a), 2) if '2026.09' in a[i]), ''); X = list(re.finditer(r'(?m)^## (.*)$', b)); L = {**S.BS, 'cash': ('현금및현금성자산',)}
    for i, x in enumerate(X):
        m = re.match(rf'{p}-\d+\. .*(재무상태표|현금흐름표)', x[1])
        if not m: continue
        s = b[x.end():X[i + 1].start() if i + 1 < len(X) else len(b)]; u = re.search(r'단위\s*[:：]?\s*([가-힣]+)', s); sc = Y.U.get(u[1] if u else '원')
        if sc is None: continue
        for l in s.split('\n')[:220]:
            c = [z.strip() for z in l.split(' | ')]; n = re.sub(r'^\(\d+\)', '', S.name(c[0])).replace('유동재고', '재고'); v = [Y.num(z) for z in c[1:]]
            if not v or v[0] is None: continue
            if m[1] == '재무상태표':
                for k, N in L.items():
                    if n in N and k not in o: o[k] = [round(z * sc, 2) if z is not None else None for z in v[:2]]
            elif S.CFO.match(n) and 'cfo' not in o: o['cfo'] = [round(v[0] * sc, 2)]
            elif n in S.CX and 'capex' not in o: o['capex'] = [round(abs(v[0]) * sc, 2)]
    return o


def once(z, cols):
    """못 맞추는 회사: 2026년 9월 말 잔액만 한 줄로. 석 달 손익은 보고서에 7~9월 석 달 칸이 있을 때만(롯데리츠). 돌려주는 것: {칸: 원}"""
    return {k: (z['now'][k][0] * 1e8 if k in z.get('now', {}) else None) for k in cols}
cal_of_year = lambda y, m: f'{y}Q{(m + 2) // 3}'


def main(FL, BK):
    sys.path.insert(0, H); import prioryear as Y
    ix = json.load(open(H + '/../../data/kr/index.json'))['co']; out = {}; st = {'기간 다름': []}
    raw = {}; cols = None
    for g in sorted(glob.glob(H + '/../../data/kr/detail-*.json')):
        d = json.load(open(g)); cols = d.get('cols') or cols
        for c, v in d.get('co', d).items():
            if isinstance(v, dict) and 'q' in v: raw[c] = v
    for c, i in ix.items():
        if c not in raw or i['m'] == '기타': continue
        f = f'{FL}/{c}.txt.gz'; t = gzip.open(f, 'rt', errors='replace').read() if os.path.exists(f) else ''; m = int(i['fy']); z = {}
        h = re.search(r'제 ?\d+ ?기 ?(1분기|반기|3분기)? ?(20\d\d)\.(\d\d)\.\d\d 부터 (20\d\d)\.(\d\d)\.\d\d 까지', t)
        q = sorted(r[0] for r in raw[c]['q'])[-8:]
        if h:
            k, y0, m0, y1, m1 = h[1], *map(int, h.groups()[1:]); long = {None: 0, '1분기': 3, '반기': 6, '3분기': 9}[k]; span = (y1 - y0) * 12 + m1 - m0 + 1
            if k and span == long: m = wrap(m0 - 1)
            elif not k and span == 12: m = m1
        if '리츠' in i['n'] and (m != 12 or i['fy'] != '12'): z['off'] = HALF
        elif m != 12 and len({x[5] for x in q}) < 4: z['off'] = HALF
        if m == 12 and 'off' not in z: continue
        if str(m) != str(int(i['fy'])): st['기간 다름'].append((c, i['n'], i['fy'], m))
        z['m'] = m
        if t:
            R, no = Y.filing(t.replace(' | 반기보고서', ''), raw[c].get('fs') == '연결'); v = {k: [x for x in a if x is not None] for k, a in R.get('Q3', {}).items()}; z['no'] = no.get('Q3')
            for k, a in more(t, raw[c].get('fs') == '연결').items(): v.setdefault(k, a)   # (1)현금및현금성자산처럼 번호가 붙은 줄, 매출채권및기타채권, 누적 현금흐름
            z['now'] = {k: a[:4] for k, a in v.items() if a}
            if h and not h[1] and span == 12: z['full'] = 1
            if z.get('off') and h and (h[1] or span == 3) and (int(h[4]), int(h[5])) == (2026, 9) and any(k in IS for k in z['now']): z['off'] = HALF3
            if z.get('off') and h and not h[1] and span != 3: z['now'] = {k: a for k, a in z['now'].items() if k not in IS}   # 여섯 달치 손익은 석 달 칸에 넣지 않는다
        if 'off' not in z and os.path.exists(f'{BK}/{c}.json.gz'):   # 해를 넘는 사업연도: 마지막 한 해 값은 사업보고서 글에서. 앞 해 칸이 우리 값과 같은 표만 믿는다
            F = align({r[0]: r[1:] for r in raw[c]['q']}, cols, m); full = lambda y, k: (lambda v: None if None in v else sum(v) / 1e8)([(F.get(f'{y}Q{j}') or {}).get(k) for j in (1, 2, 3, 4)])
            for y, r in json.load(gzip.open(f'{BK}/{c}.json.gz'))['reports'].items():
                fy = fis(cal_of_year(y, m), m)[:4]
                S0 = {k: full(int(fy) - 1, k) for k in IS}
                if any(full(fy, k) is None for k in ('rev', 'op', 'ni')) and any(S0.values()) and r.get('mdna'):
                    a = last(Y, r['mdna'], S0)
                    if a: z.setdefault('yr', {})[y] = a
        if 'off' not in z and t and not z.get('yr'):   # 사업보고서 글이 없으면, 9월 말 보고서의 요약재무정보에 적힌 지난 두 해. 앞 해가 우리 네 분기의 합과 같을 때만 (신영증권)
            F = align({r[0]: r[1:] for r in raw[c]['q']}, cols, m); y = cal(fis('2026Q3', m)[:4] + 'Q4', m)[:4]; y = str(int(y) - (0 if z.get('full') else 1)); fy = fis(cal_of_year(y, m), m)[:4]
            full = lambda y, k: (lambda v: None if None in v else sum(v) / 1e8)([(F.get(f'{y}Q{j}') or {}).get(k) for j in (1, 2, 3, 4)])
            if any(full(fy, k) is None for k in ('rev', 'op', 'ni')) and (a := digest(Y, t, {k: full(int(fy) - 1, k) for k in IS})): z['yr'] = {y: a}
        out[c] = z
    json.dump(out, open(PATH, 'w'), ensure_ascii=False, separators=(',', ':')); print('결산 달이 12월이 아닌 곳', len(out), '못 맞추는 곳', sum('off' in z for z in out.values()), '한 해 값을 읽은 곳', sum('yr' in z for z in out.values()), '목록의 결산 달과 다른 곳', st['기간 다름'])


def digest(Y, t, S0):
    """요약재무정보 표의 마지막 두 칸(지난해, 그 앞 해)에서 지난해 값. 그 앞 해가 우리 값과 둘 넘게 같을 때만"""
    m = re.search(r'(?ms)^## [^\n]*요약 ?재무정보[^\n]*\n(.*?)(?=^## )', t); out = {}
    for T in Y.tables(m[1]) if m else []:
        R = {}
        for l in T:
            p = [x.strip() for x in l.split(' | ')]; n = Y.name(p[0]); k = next((k for k in IS if Y.PAT[k].match(n)), None)
            if k and k not in R and len(p) > 3 and None not in [Y.num(x) for x in p[-2:]]: R[k] = [Y.num(x) for x in p[-2:]]
        for sc in Y.U.values():
            hit = [k for k in R if S0.get(k) is not None and abs(S0[k]) > 3 and Y.near(R[k][1] * sc, S0[k], .002, .06)]
            if len(hit) >= 2: [out.setdefault(k, round(R[k][0] * sc, 2)) for k in hit]
    return out


def last(Y, m, S0):
    """사업보고서 글의 표에서 올해 칸. 같은 표의 앞 해 칸이 우리 앞 해 값과 둘 넘게 같을 때만"""
    out = {}
    for t in Y.tables(m):
        R = {}
        for l in t:
            p = [x.strip() for x in l.split(' | ')]; n = Y.name(p[0]); k = next((k for k in IS if Y.PAT[k].match(n)), None)
            if k and k not in R and len(p) > 2 and None not in [Y.num(x) for x in p[1:3]]: R[k] = [Y.num(x) for x in p[1:3]]
        for sc in Y.U.values():
            hit = [k for k in R if S0.get(k) is not None and abs(S0[k]) > 3 and Y.near(R[k][1] * sc, S0[k], .002, .06)]
            if len(hit) >= 2:
                for k in hit: out.setdefault(k, round(R[k][0] * sc, 2))
    if {'rev', 'cogs', 'gp'} <= set(out) and abs(out['rev'] - out['cogs'] - out['gp']) > max(1, .005 * abs(out['rev'])): [out.pop(k) for k in ('cogs', 'gp')]
    return out


if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else '/tmp/qkr/quarter-kr', sys.argv[2] if len(sys.argv) > 2 else '/tmp/ai-j13/corpus/kr')
