#!/usr/bin/env python3
"""공급망 탭의 빈칸 채우기 (AI 없음). 쓰기: python3 prochsay.py <사업보고서 폴더(corpus/kr)> <deal.json.gz> <나갈 파일.json.gz>
① top   3분기보고서 주석의 '매출의 10% 이상을 차지하는 고객'. 이름이 '고객 A'여도 금액과 비중을 적어요. 앞에서 읽은 1~9월 매출로 나눠 10% 안팎인지 맞을 때만 숫자를 쓰고, 아니면 문장만
② u, c  표로 못 읽은 매입처, 고객 이름. '주요 매입처' 소제목 아래나 '매입처는 A, B' 문장에 있고, 아는 회사일 때만
③ no    회사가 이름을 밝히지 않는다고 적은 문장"""
import collections, gzip, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import probig, prochk, prodiv, procost, promatch, prorel
import custsay, proago, rowfix
from procust import Known, clean, good, norm, pieces, LAW
FI = os.environ.get('FILINGS', '/tmp/filings-kr'); n_ = lambda s: re.sub(r'\s+', ' ', s).strip()
U = {'원': 1e-8, '천원': 1e-5, '백만원': 1e-2, '억원': 1.0}
def num(s):
    s = s.replace(' ', ''); m = re.fullmatch(r'(\d[\d,]*(?:\.\d+)?)(?:원|천원|백만원|억원)?', s); return float(m[1].replace(',', '')) if m else 0.0 if s in ('-', '－', '') else None
def unit(l):
    m = re.search(r'단위\s*[:：;]?\s*(백만원|천원|억원|원)', l.replace(' ', '')); return U[m[1]] if m else None
TEN = re.compile(r'(?:10 ?%|10 ?퍼센트|100분의 ?10) ?(?:을|를|의)? ?(?:이상|초과|상회|넘).{0,60}(?:고객|거래처|매출처|거래 ?상대방|유통사|곳|개사)|(?:10 ?%|10 ?퍼센트) ?(?:을|를)? ?(?:이상|초과)(?:을|를)? 차지하는 [^.|]{2,40}(?:으로부터의|에 대한) ?(?:영업 ?수익|매출)|(?:고객|거래처|매출처).{0,60}(?:10 ?%|10 ?퍼센트) ?(?:을|를|의)? ?(?:이상|초과|상회|넘)')
WHO_ = re.compile(r'고객|거래처|매출처|업체|회사|기업|그룹|^\W?[가-하A-Z]\W?$|^[A-Z]{1,2}\W?[사社]|[A-Z가-하] ?(?:사|社)$|은행|공사$|공단$|Ltd|Inc|Corp|Co\b', re.I); NOWHO = re.compile(r'자산|부채|매출$|수익$|이익|비용|부문|대한민국|한국$|중국$|미국$|베트남$|유럽$|일본$|아시아|기타|재화나|시점에|걸쳐|국가$|아프리카|아메리카|오세아니아|^국[내외]$|해외|^외국$|채권|관련 금액|사업부|지배기업$')
NONE = re.compile(r'(?:고객|거래처|매출처|거래 ?상대방).{0,30}(?:없|존재하지|해당 ?사항)|해당 ?사항 ?(?:이 ?)?없')
BADN = re.compile(r'^(?:합 ?계|소 ?계|계|기 ?타|총 ?.*|매출액?|수 ?익.*|비 ?율|비 ?중|구 ?분|부 ?문|고객 ?(?:유형|구분)|주요 ?고객.*합계|주요 ?고객(?:사|명)?|.*합계|당 ?분?기.*|전 ?분?기.*|3개월|누 ?적|누계|영업수익|외부 ?고객.*|.*부문|국내|해외|그 외.*|기업전체.*|\d.*)$')
def nine(P, Y='2026'):
    Q = P['Q']; ix = P['cols'].index('rev')
    def f(c):
        v = P['co'].get(c)
        if not v or v[4] != '12': return None
        r = dict(zip(Q[v[6]:], v[7])); q = [(r.get(f'{Y}Q{i}') or [None] * 9)[ix] for i in (1, 2, 3)]
        return None if None in q else sum(q)
    return f
REV_ = re.compile(r'\W*(?:[ⅠI1]\s*\.?\s*)?(?:영업수익|매출액|매출|수익 ?\(매출액\)|수익)\s*(?:\(.*\))?\s*')
def cum(L, kind, k=1):
    """그 보고서의 손익계산서에 적힌 1~9월 매출. 지난 분기를 다시 적은 회사(자회사가 빠지거나 사업을 접음)는 앞 보고서의 매출을 더한 것과 달라요"""
    a = next((i for i, l in enumerate(L) if re.match(r'## \d+\. ?' + ('연결 ?' if kind == '연결' else '') + r'재무제표\s*$', l)), None); u = None; acc = False
    for l in L[a + 1:] if a is not None else []:
        if re.match(r'## \d+\.', l): break
        if unit(l): u = unit(l); acc = False
        c = [n_(x) for x in l.split('|')]
        if '누적' in c and any(re.fullmatch('3 ?개월', x) for x in c): acc = True
        if u and len(c) > 2 and REV_.fullmatch(c[0]):
            v = [x for x in map(num, c[1:]) if x]; return v[k] * u if acc and len(v) in (2, 4) and k < len(v) else v[0] * u if k == 1 and v and not acc and len(v) <= 3 else None
FIXLOG = []   # rowfix 가 바꾼 것 (살펴보기용)
def cumfx(L, fx, i):
    """외화로 적는 회사의 올해 매출(그 외화로). cum 과 같은 길에서 단위만 외화로 봐요"""
    global unit
    u0 = unit; unit = lambda l: 1.0 if rowfix.unitat([l], 0) == fx else None
    con = any(re.match(r'## \d+\. ?연결 ?재무제표 ?주석', l) for l in L) and not any(re.match(r'## \d+\. ?재무제표 ?주석', l) for l in L[:i])   # 그 표가 연결 주석에 있으면 연결 매출로
    try: v = cum(L, '연결' if con else '별도')
    finally: unit = u0
    if v: return v
    for i, l in enumerate(L):   # 요약재무정보: 첫 칸이 올해 1월이나 7월부터 9월 30일까지인 표
        if re.match(r'\s*구 ?분\s*\|\s*2026 ?년[^|]{0,30}2026 ?년 ?0?9 ?월 ?30 ?일', l):
            for q in L[i + 1:i + 12]:
                c = [n_(x) for x in q.split('|')]
                if REV_.fullmatch(c[0]) and len(c) > 2 and num(c[1]): return num(c[1])
def pc(x): m = re.fullmatch(r'(\d{1,3}(?:\.\d+)?) ?%', x.strip()); return float(m[1]) if m else None
def inrow(L, i):
    """'고객사A | 당분기의 매출액의 10% 이상을 차지하는 … | 3,603,078,205': 설명 문장이 줄마다 되풀이되는 표. 올해 줄만"""
    u = next((unit(l) for l in L[max(0, i - 3):i][::-1] if unit(l)), None); out = []
    for l in L[i:i + 24]:
        c = [n_(x) for x in l.split('|')]; k = next((k for k, x in enumerate(c) if TEN.search(x)), None)
        if not u or not k or k + 2 != len(c) or not re.match('당', c[k]) or not num(c[-1]): break
        if not BADN.fullmatch(c[k - 1]): out.append((c[k - 1], num(c[-1]) * u, l[:260], None))
    return out if u else []
def tbl(L, i):
    """'10% 이상을 차지하는 고객' 줄 아래의 표 → [(이름, 억원, 원문, 원문에 적힌 비중)]"""
    if '|' in L[i] and re.search(r'\|\s*[당전]분?기의? ', L[i]): return inrow(L, i)
    u = unit(L[i]); j = i + 1; H = []; out = []
    while j < len(L) and j < i + 5 and ('|' not in L[j] or unit(L[j]) and not any(num(c) for c in L[j].split('|'))):
        if L[j].startswith('#') or len(L[j]) > 90: return []
        u = unit(L[j]) or u; j += 1
    won_ = not u and not re.search(r'단 ?위', ' '.join(L[i:j + 3])) and re.search(r'\|\s*\d{1,3}(?:,\d{3}){3,}\s*(?:\||$)', ' \n'.join(L[j:j + 4])); u = u or (1e-8 if won_ else None)   # 단위를 빠뜨린 표: 백억을 넘는 자릿수면 원. 매출로 나눠 10% 안팎인지는 아래에서 봐요
    if not u: return []
    three = False; W = None
    for l in L[j:j + 24]:
        if '|' not in l: break
        c = ['-' if k and re.fullmatch(r'\((?:\*|주) ?\d*\)', n_(x)) else n_(x) for k, x in enumerate(l.split('|'))]; v = [num(x) for x in c]; ok = [x is not None or pc(y) is not None for x, y in zip(v, c)]; q = next((z for z in range(len(c)) if all(ok[z:])), len(c))
        if q and q < len(c) and any(x is not None and y for x, y in zip(v[:q], c)):   # 'A사 | 금액 | 13% | A사 | 금액 | 16%': 해마다 이름을 되풀이한 표는 첫 묶음만
            k = next(k for k, x in enumerate(ok) if x and c[k]); z = next((z for z in range(k, len(c)) if not ok[z]), len(c))
            if k != 1 or c[z] != c[0] and not any(re.match('전', x) for h in H for x in h[1:]): return []
            c, v, ok, q = c[:z], v[:z], ok[:z], k
        if q < len(c) and q and not any(v[q:]) and not any(pc(y) for y in c[q:]) and out: continue   # 올해도 지난해도 '-'
        if q == len(c) or q == 0 or not any(v[q:]) and not any(pc(y) for y in c[q:]):
            if out: break
            H.append(c); three |= any(re.search(r'3 ?개월', x) for x in c); u = unit(l) or u; continue
        nm = next((x for x in c[:q] if x and not BADN.fullmatch(x)), '')
        if re.match('전', c[0]) or re.match(r'기 ?타', nm): continue
        if not H or not any(re.search(r'당 ?(?:분|3분)?기|2026|제 ?\d+|누 ?적|매출|금액', x) for h in H for x in h): break
        N = list(zip(v[q:], c[q:])); W = W or len(N)
        if len(N) != W: break
        h = next((x for x in reversed(H) if any(re.search(r'비 ?[중율]|비 ?율|%|금 ?액|매출', y) for y in x)), []); h = h[-W:] if len(h) >= W else [''] * W   # 칸 이름은 오른쪽 끝부터 맞춰요
        P = [k for k in range(W) if re.search(r'비 ?중|비 ?율|%', h[k]) or N[k][1].endswith('%')]; A = [N[k][0] for k in range(W) if k not in P and not re.match(r'총 ?(?:매출|수익|영업)|전체|회사 ?(?:전체 ?)?매출', h[k])]
        if not A: break
        if three and W == 4 and P == [1, 3] and any(re.search('당', ' '.join(h)) and re.search('전', ' '.join(h)) for h in H): three = False   # 머리는 '3개월, 누적'인데 칸은 '올해 금액, 비중, 지난해 금액, 비중'
        a = A[1] if three and len(A) in (2, 4) else A[0]; k = P[1 if three and len(P) == len(A) and len(A) in (2, 4) else 0] if P else None; r = None if k is None else pc(N[k][1]) if N[k][1].endswith('%') else N[k][0]
        if NOWHO.search(nm): return []
        if re.search(r'10 ?%.*(?:수|개)$', nm): continue
        if nm and (WHO_.search(nm) or LAW.search(nm) or KN.why(clean(nm)) or good(nm) == -1): out.append((nm, (a or 0) * u, l[:260], r))
        elif nm: return []
    D = collections.Counter(z[0] for z in out)
    return [(f'{a} ({b[1].split(" | ")[0]})' if D[a] > 1 and n_(b[1].split('|')[0]) != a else a, *b) for a, *b in out] if len({(z[0], z[2].split('|')[0]) for z in out}) == len(out) else []
def xbrl(L, i, ti=False, now=False):
    """'주요 고객에 대한 정보'가 옆으로 누운 표: 이름은 위 줄, 금액은 '수익' 줄"""
    a = i if ti else max(0, i - 8); b = i + 7; u = None; per = '당분기' if now else ''; nm = []
    for j in range(a, min(b, len(L))):
        l = L[j]
        if l.startswith('## '): nm = []; per = ''; u = None
        m = re.match(r'\s*(당분기|전분기|당기|전기)', l)
        if m: per = m[1]; nm = []
        u = unit(l) or u; c = [n_(x) for x in l.split('|')]
        if c[0] == '' and len(c) > 1 and not re.search('3개월', l) and not any(num(x) for x in c): nm.append(c[1:])
        if per in ('당분기', '당기') and u and re.match(r'(?:주요 ?고객에 대한 ?)?(?:수익|매출액|영업수익)', c[0]) and nm:
            v = [num(x) for x in c[1:]]; h = next((h for h in reversed(nm) if len(h) == len(v)), None)
            if h and None not in v:
                O = [(x, y * u, l[:260], None) for x, y in zip(h, v) if not re.search(r'합계|^기타|부문$|10 ?%', x) and not NOWHO.search(x) and y]
                if O and len({z[0] for z in O}) == len(O): return O
    return []
def sent(l):
    """'… 거래처는 A이며, 매출액 782,128백만원(전분기: …)으로 총매출액의 34.27%' 문장만 잘라요"""
    m = TEN.search(l); a = max([x.end() for x in re.finditer(r'다\.\s*|\)\s*(?=당분기|당기|연결)|정보\s*(?=당)', l[:m.start()])] or [0]); a = a if m.start() - a < 160 else m.start(); z = re.search(r'다\.|음\.|함\.|\.\s|$', l[m.end():]); return n_(l[a:m.end() + z.end()])[:300]
LAST = [None]   # 지난해 1~9월 매출
def when(L):
    """12월에 끝나지 않는 회사: 화면이 '1~9월'과 '3분기보고서' 대신 말할 기간의 첫 달(m)과 보고서 이름(rp)"""
    q = re.search(r'(분기|반기|사업)보고서', L[0])[1]; D = {(int(y), int(k)) for y, k in re.findall(r'(20\d\d)[.년] ?(\d\d?)[.월] ?\d\d?[.일]? ?부터 ?2026[.년] ?0?9[.월] ?30', '\n'.join(L)) if (2025, 10) <= (int(y), int(k)) <= (2026, 7)}
    b = None if not D or (2026, 1) in D else min(D); return {**({'m': [*b]} if b else {}), **({'rp': q + '보고서'} if q != '분기' or b else {})}
def top(text, rev, kind='연결'):
    """연결 주석을 먼저 읽어요. 거기에 아무 말이 없을 때만 별도 주석을 읽고, 별도의 금액은 연결 매출로 나누지 않아요 (sep)"""
    L = text.split('\n'); st = [i for i, l in enumerate(L) if l.startswith('=== ')]; L = L[st[0] if st else 0:st[1] if len(st) > 1 else len(L)]; m = re.search(r'rcpNo=(\d{14})', L[0] if L else '')
    if not m or '보고서 (2026.09)' not in L[0]: return None
    z = probig.polish(top_(L, m, rev, kind), L, cum(L, kind) or rev)
    for x in (z or {}).get('r', []): x[0] = re.sub(r'\s*\(매출액?의 10%[^)]*\)$|(?<=[사社])\s*매출액?$', '', x[0])
    if z and 'r' in z and rev and not z.get('sep') and all(x[1] and x[2] for x in z['r']) and sum(x[2] for x in z['r']) > 101 >= sum(x[1] for x in z['r']) / rev * 100:   # 회사가 적은 비중을 더하면 100%를 넘는 곳(에이스토리): 매출로 다시 나눠요
        for x in z['r']: x[2] = round(x[1] / rev * 100, 1)
    if z: z.update(when(L))
    return z
def top_(L, m, rev, kind):
    two = next((i for i, l in enumerate(L) if re.match(r'## \d+\. ?재무제표 ?주석', l)), None); con = any(re.match(r'## \d+\. ?연결 ?재무제표 ?주석', l) for l in L)
    if rev: LAST[0] = cum(L, kind, 3); a = cum(L, kind); rev = a if a and abs(a / rev - 1) > .01 else rev
    else: rev = cum(L, kind) or rev   # 1~9월 매출이 앱 자료에 없는 회사(새로 상장, 6월·3월 결산)
    if kind != '연결' or not con or two is None: return byhand(L, m[1]) or best(top1(L, m[1], rev), lambda: probig.big(L, rev, cum(L, kind, 3)), m[1])
    own = cum(L, '별도'); o = byhand(L, m[1]) or best(top1(L[:two], m[1], rev), lambda: probig.big(L[:two], rev, cum(L, kind, 3), own), m[1])
    if o: return o
    o = own and rev and top1(L[two:], m[1], own); o = o if o and 'r' in o else top1(L[two:], m[1], None, rev); o = best(o, lambda: probig.big(L[two:], own, cum(L, '별도', 3)), m[1])
    return {**o, 'sep': 1} if o else None
DIF = {}   # 두 읽는 법이 엇갈려 바꾼 곳 (살펴보기용)
def best(o, f, no):
    """먼저 읽은 것(o)과 표를 넓게 읽는 probig 의 결과를 합쳐요. 둘이 같은 표를 읽었는데 줄이나 금액이 다르면 머리 줄까지 맞춰 보는 probig 쪽을 써요"""
    if o and 'r' in o and len(o['r']) == 1 and (o['r'][0][2] or 0) > 99 and re.fullmatch(r'(?:외부|주요|단일)? ?고객|공시 ?금액|10%.*', o['r'][0][0]): o = None   # 회사 매출 전부를 고객으로 읽은 것(에어부산, PI첨단소재)
    z = f()
    if o and 'r' in o:
        if z and 'r' in z and not z.get('sep') and all(r[1] is not None for r in z['r']) and any(a[3][:60] == b[3][:60] for a in o['r'] for b in z['r']) and sorted(r[1] or 0 for r in o['r']) != sorted(r[1] for r in z['r']) and not any((r[2] or 0) > 99 or r[0].startswith('10%를') or re.search(r'국내|해외', r[0]) for r in z['r']): DIF[no] = (o['r'], z['r']); return {'no': no, **z}
        return o
    return o or z and {'no': no, **z}
HAND = {}
def byhand(L, no):
    """규칙으로 못 읽는 꼴의 표는 원문을 보고 tools/큰고객-손.json 에 적어 뒀어요. 보고서 번호가 같고, 적은 줄이 원문에 그대로 있을 때만 써요"""
    if not HAND: p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '큰고객-손.json'); HAND.update(json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {'_': 0})
    v = HAND.get(no)
    if not v: return None
    J = n_(' '.join(L)); Q = [r[3] for r in v['r']] if 'r' in v else [v.get('say') or v['none']]
    return {'no': no, **{k: x for k, x in v.items() if k in ('r', 'say', 'none', 'sep')}} if all(n_(q) in J for q in Q) else None
LASTNO = re.compile(r'당 ?(?:3 ?)?분?기[^.]{0,80}(?:다음과 같|아래와 같|있)[^.]{0,12},? ?전 ?(?:3 ?)?분?기[^.]{0,80}(?:없|존재하지)')
def top1(L, no, rev, big=None):
    """rev 가 없으면(별도 주석) 원문에 비중이 적힌 것만 숫자로 써요"""
    o = {'no': no}; say = none = None; seen = 0
    for i, l in enumerate(L):
        if re.fullmatch(r'주요 ?고객에 대한 ?(?:공시|정보)', l.strip()): s = ''   # 10%라는 말 없이 표만 있는 곳. 비중이 10% 안팎인지는 아래에서 봐요
        elif not TEN.search(l) or re.search(r'신용 ?위험|채권 ?(?:금액|잔액)|회수', l[:200]) or re.search(r'매출채권', sent(l)): continue
        else: s = sent(l)
        if re.search(r'(?:당|2026).{0,60}(?:없|존재하지).{0,30}(?:전|2025)', s) and '|' not in s: none = none or s; continue   # 올해는 없고, 아래 표는 지난해 것
        for T in ((lambda: tbl(L, i)), (lambda: xbrl(L, i, not s or bool(LASTNO.search(s)), bool(LASTNO.search(s))))):
            R = T(); R = [z for z in R if z[1] > 0]
            if not R or not s and not all((WHO_.search(z[0]) or good(z[0]) == -1 or KN.why(clean(z[0]))) and not re.search(r'관련 고객|^(?:홍콩|대만|인도|독일|프랑스|스페인|발전|내수|수출|로컬수출)$|사업$', z[0]) for z in R): continue
            own = [z[3] for z in R]; f = 100 if all(own) and max(own) <= 1 else 1
            q = [a / rev * 100 for _, a, *_ in R] if rev and rev > 0 else None
            if q is None and not all(own):   # 별도 주석에 비중이 없으면 금액만. 회사가 10%를 넘는다고 적은 고객이에요
                if s and len(R) <= 6 and not rev and big and big * .03 < max(z[1] for z in R) and sum(z[1] for z in R) < big * 1.2: q = [None] * len(R)
                else: continue
            p = [z[3] * f if z[3] else b for z, b in zip(R, q or own)]   # 원문에 적힌 비중이 먼저
            if q and LAST[0]: p = [b if z[3] and abs(z[1] / LAST[0] * 100 - x) < .06 < 1 < abs(b - x) else x for z, x, b in zip(R, p, q)]   # 회사가 지난해 매출로 잘못 나눈 비중(젬백스)
            if q and any(a and b and not .4 < a / b < 2.5 for a, b in zip(p, q)): continue   # 칸을 잘못 짚었을 수 있어요
            if None in p or 9.4 <= max(p) <= 100.5 and sum(p) <= 104 and len(R) <= 15:
                o['r'] = [['10%를 넘는 고객 모두' if re.search(r'10 ?% ?(?:이상|초과)', n) else ('고객 ' if re.fullmatch(r'\W?[A-Z가-하]\W*(?:\(?\*?주?\d*\)?)?', n) else '') + re.sub(r'\s*\(?\*+\d*\)?$|\s*\(주 ?\d+\)$', '', re.sub(r'^주요 ?고객 ?매출 ?', '고객 ', n))[:40], round(a, 4), None if x is None else round(x, 1), t] for (n, a, t, _), x in zip(R, p)]; return o
        if LASTNO.search(s): seen = 1; continue   # '올해는 다음과 같으며, 지난해는 없습니다'
        if NONE.search(s) and '|' not in s and not (re.search('전 ?분?기', s) and not re.search('당|2026', s)): none = none or s
        elif re.search(r'[A-Z] ?사(?:와|로부터|에 대한|가|이)[^.]{0,30}발생', s) and '|' not in s: say = say or s
        elif re.search(r'\d{3}|\d(?:\.\d+)? ?%', s.replace('10%', '').replace('10 %', '')) and '|' not in s and not re.search(r'다음과 같', s): say = say or s
    if say: o['say'] = say
    elif none and not seen: o['none'] = none
    return o if len(o) > 1 else None
HU = re.compile(r'(?:매입 ?처|구입 ?처|구매 ?처|공급 ?처|공급 ?업체|공급 ?사|매입 ?거래처|조달 ?처|(?:매입|구입|구매) ?업체)'); HC = re.compile(r'(?:매출 ?처|고객 ?사?|거래 ?처|판매 ?처|납품 ?처|수요 ?처)')
HIDE = re.compile(r'(?:비밀|기밀|대외비|보안|영업적으로 ?보호|익명)|(?:매입처|구입처|구매처|공급처|매출처|고객사?|거래처|고객명|거래처명|상세 ?내용|정보|사항|내역|내용|명칭)[^.]{0,30}(?:기재|공시|공개|표기|표시)[^.]{0,8}(?:생략|않|아니|제외)|(?:기재|공시|공개|표기)(?:를|을)? ?생략')
def say(sec, H, K, me):
    """소제목 '주요 매입처' 아래 여덟 줄과, 한 줄 안의 문장. → (이름들 [(이름, 종목코드, 원문)], 밝히지 않는다는 문장)"""
    L = sec.split('\n'); N = collections.OrderedDict(); no = None; ok = lambda q: good(q) == 1 and K.why(q)[:2] in ('co', 'la', 'de') and norm(q) != norm(me) and not re.search(r'\S\(주\)\S|^\(주\) ?와|종속 ?기업', q)
    def put(q, l):
        q = clean(q); w = K.why(q)
        if ok(q) and not (w[:3] == 'co:' and not LAW.search(q) and len(norm(q)) < 3): N.setdefault(norm(q), (q, w[3:] if w[:3] == 'co:' else '', n_(l)[:260]))
    for i, l in enumerate(L):
        if '|' in l or not H.search(l): continue
        for s in re.split(r'(?<=다\.)\s*|(?<=음\.)\s*|(?<=함\.)\s*', l):   # 문장
            if not H.search(s): continue
            if HIDE.search(s) and re.search(r'기재|생략|않|유보|가명|익명|간소화|제한', s) and 12 <= len(s) and not re.search(r'보안(?:이|을)? ?(?:중요|및|세미나|문제|서비스)|고객사 보안', s) and not re.search(r'신용 ?위험|대손|소송|경쟁사.{0,20}(?:대비|보다)|비밀번호|보안 ?(?:솔루션|제품|사업|시장)|가동률', s) and (H is HU or re.search(r'매출 ?처|거래처|고객(?:사|명)', s) and not (re.search(r'수주', s) and not re.search(r'매출 ?처|고객명|거래처명|상대방', s))): no = no or n_(s)[:260]
            m = re.search(r'(?:주요 ?(?:[가-힣]{2,4} ?){0,2}|당사의|회사의|국내|해외) ?' + H.pattern + r'(?:로는|로서는|는|은|로|:|이며)?\s*[:：]?\s*(.{4,200}?)(?:등(?:이|으로|에|을|의|과|입|임|\s|$)|이 ?있|입니다|이며|이고|이다|$)', s)
            if m and not re.search(r'특수(?:한)? ?관계|독과점|경쟁', s[:m.end() + 30]):
                Q = [re.sub(r'^(?:와|과|및|또는|이 중|[A-Z]+(?:은|는)) ?(?=\(주\)|㈜)', '', clean(q)) for p in pieces(m[1]) for q in re.split(r'(?<=[가-힣A-Za-z)]) ?(?:와|과|및) (?:연결 ?)?(?:종속 ?회사 ?)?(?=[가-힣A-Z(㈜])', p)]
                Q = [re.sub(r'\s*\(?\d{1,3}(?:\.\d+)?\s*%\)?.*$|(?<=[가-힣]{2})(?:이며|이고|입니다)$|(?<=[가-힣]{2})(?<!디스플레)(?:로|이)$', '', q) for q in Q]
                for q in Q: put(q, s)
                if any(norm(q) in N for q in Q):   # 아는 회사와 나란히 적힌 이름
                    for q in Q:
                        if good(q) == 1 and 2 < len(q) <= 20 and ' ' not in q and not re.search(r'업체|회사|기업|시장|고객|제품|부품|판매|구매|[을를은는]$', q) and norm(q) != norm(me): N.setdefault(norm(q), (q, '', n_(s)[:260]))
        if len(l) <= 70 and re.search(r'주요 ?' + H.pattern, l) and not re.search(r'다\.|습니다', l):   # 소제목
            for q in L[i + 1:i + 14]:
                if re.match(r'\s*(?:##|[\[■□]|\(?[가-하\d]{1,2}[).]\s*\S{2,})', q) and '|' not in q and len(q) < 60: break
                if '|' in q:
                    c = [n_(x) for x in q.split('|')]
                    for x in c[:4] if H is HC else c:
                        if num(x) is None and len(x) < 90:
                            for y in pieces(x): put(y, q)
                elif HIDE.search(q) and not re.search(r'특수(?:한)? ?관계', q) and len(q) < 400: no = no or n_(re.split(r'(?<=다\.)\s*', q)[0])[:260]
                elif q.strip() and len(q) < 200:
                    for y in pieces(re.sub(r'\s*(?:등(?:이 있습니다|입니다|이|임)?\.?|입니다\.)$', '', q)): put(y, q)
    return list(N.values())[:12], no
from probuy import NOSUP, SUPNO, ORG
MASK = re.compile(r'(?:(?:국내|해외|외주 ?가공처|매입 ?처|거래처|구매처|공급처|업체) ?)?[A-Z가-하]\d? ?(?:사|社|업체|기업)|(?:매입 ?처|거래처|업체) ?[A-Z\d]|.*[*○●]+.*|[가-힣]O+|[A-Z]제약')
NOTN = re.compile(r'%|^낙농가|^본?국내$|^[A-Z]\d$|류$|^(?:원단|필름|LNG|LPG|암모니아|카타르|Fe-Si|원유|전력|연료|경유|항공유|도시가스|목장|낙농가|OPC|철스크랩)$|연료$|[a-zA-Z]기$|종속 ?회사|자회사|특수 ?관계')
U3B = {'030200': '자회사 지니뮤직이 파는 MD상품'}   # 자회사가 적은 매입 표: 회사 전체의 매입처로 읽히지 않게
def cols(sec, K, me):
    """머리에 '매입처' 칸이 있는 표에서 그 칸만. → (이름들, 이름을 A사, B사로 가려 적은 줄)"""
    L = prochk.join(sec); N = collections.OrderedDict(); mask = None; i = 0; hd = re.compile(r'^(?:주요 ?)?' + HU.pattern + r'(?: ?명)?(?: ?\([^)]*\))?$|^(?:업체|거래처) ?명$')
    while i < len(L):
        H = [n_(x) for x in L[i].split('|')]; a = next((k for k, x in enumerate(H) if hd.search(x) and not SUPNO.search(re.sub(r'\([^)]*여부\)', '', x))), None) if len(H) > 1 else None
        if a is None or re.search(r'매출|판매|공시지가|차입|임차', L[i]): i += 1; continue
        B_ = [len(q.split('|')) for q in L[i + 1:i + 30] if '|' in q]
        if re.match(r'비 ?고$', H[-1]) and a < len(H) - 1 and B_ and max(B_) == len(H) - 1: H = H[:-1]
        j = i + 1; near = ' '.join(L[max(0, i - 4):i]); ok = re.search(r'매입|구입|구매|원 ?재 ?료|공급', near + L[i])
        while j < len(L) and '|' in L[j] and j < i + 40:
            c = [n_(x) for x in L[j].split('|')]; W = len(H); C = [c[a]] if len(c) >= W else [c[len(c) - (W - a)]] if len(c) >= W - a and len(c) - (W - a) >= 0 else []
            if len(c) == W + 1: C = [c[a + 1]]
            T_ = [x for x in c[c.index(C[0]) + 1:] if not re.fullmatch(r'부|여|(?:해당 ?)?(?:없음|무)|국내|수입|국 내|수 입', x)] if C else []
            if len(T_) > 1 and all(x in ('-', '－', '−', '--') for x in T_) and any(re.search(r'20\d\d|제 ?\d+ ?기|매입 ?금?액', x) for x in H[a + 1:]): j += 1; continue   # 해마다의 금액이 모두 '-': 산 것이 없는 곳
            for x in C if ok else []:
                if not x or num(x) is not None or re.search(r'습니다|\d{3}', x) or SUPNO.search(x): continue
                x = re.sub(r'\((?:주주|계열사|관계사|특수관계자?)\)', '', re.sub(r'\(\*+\d*\)(?=\s*\S)', ', ', x))
                P = [clean(y) for p in pieces(x) for y in re.split(r'(?<=[가-힣)]) ?(?:및|와|과) (?=[가-힣A-Z(㈜])', p)]
                if any(MASK.fullmatch(y) for y in P): mask = mask or n_(L[j])[:260]; continue
                for y in P:
                    y = re.sub(r'^(.{3,})\1$', r'\1', y); w = K.why(y)
                    if NOTN.search(y): continue
                    if good(y) != 1 or norm(y) == norm(me) or NOSUP.search(y) or NOSUP.search(y.replace(' ', '')) or ORG.match(y) or re.search(r'^(?:기타|다수|개인|농가|국내|해외|수입|내수|원화|외화|상동)|매출$|업체|없음|관계', y) or len(y) < 2: continue
                    if w or re.search(r'(?:외|外|등)\s*(?:\d+ ?(?:개)?(?:사|社)?)?$', x) or len(P) > 1 or len(c) == W: N.setdefault(norm(y), (y, w[3:] if w[:3] == 'co:' else '', n_(L[j])[:260]))
            j += 1
        i = j
    return list(N.values())[:12], mask
SUP3 = re.compile(r'(?:매 ?입|구 ?입|구 ?매|공 ?급|조 ?달) ?(?:처|선|업 ?체)|거래 ?처|공급 ?업체'); GEN3 = re.compile(r'^(?:국내|해외|수입|내수|기타|다수|없음|무|유|미해당|해당|관계회사|합작회사|개인|농가|중국|일본|미국|대만|독일|유럽|카타르|호주|각종|상기|직접|자체|현금|당월|선입금|종속|지배|여부|주주|건설회사|이동통신사|출판사|현지|지역|국가|스크랩상|필리핀)|업체$|조달$|결제|발행|이내$|수입상|공급사$|도매|대리점|전문|부품$|소재$|[가-힣]{2}종$|^(?:Glucose|Lactose)|\d{2}|기$')
def cols3(sec, K, me):
    """cols 가 못 읽은 표를 한 번 더: 머리가 두 줄이거나 칸 안에서 줄이 바뀐 표, '비고(주요 거래처)'. 오른쪽 끝에서 센 자리로 읽고, 그 칸의 절반 넘게 이름일 때만"""
    L = prochk.join(re.sub(r'((?:제? ?\d+ ?\(?[당전]*\)? ?기|20\d\d ?(?:년도?|연도)?)[^\n|]{0,8})\n(\([^|\n]{2,22}\))', r'\1 \2', sec)); i = 0
    while i < len(L):
        if '|' not in L[i]: i += 1; continue
        a = i
        while i < len(L) and '|' in L[i]: i += 1
        T = [[n_(x) for x in l.split('|')] for l in L[a:i]]; near = ' '.join(L[max(0, a - 3):a]); h = 0
        while len(T) > 2 and any(re.search(r'단 ?위|현재|기준', x) for x in T[0]) and not any(re.search(r'\d,\d{3}', x) for x in T[0]): T.pop(0); a += 1
        while h < min(4, len(T)) and not any(re.search(r'\d,\d{3}|\d %|\d\.\d', x) for x in T[h]): h += 1
        z = next(((r, k) for r in T[:max(h, 1)] for k, x in enumerate(r) if SUP3.search(x) and not re.search(r'특수|관계|수주|유형|건설중', re.sub(r'\(.*?\)', '', x)) and len(x) < 24), None)
        if not z or len(z[0]) < 2 or re.search(r'매출|판매|차입|임차|담보|채권', near[-60:] + ' '.join(z[0] + (T[1] if h > 1 else []))[:300]) or any('건설중' in x for r in T[:3] for x in r) or not re.search(r'매입|구입|구매|원 ?재 ?료|공급|조달', near + ' '.join(' '.join(r) for r in T[:3])): continue
        r0, k = z; W = max(len(r) for r in T); pr = len(r0) - 1 - k; N = collections.OrderedDict(); tot = hit = 0
        two = k == len(r0) - 1 and W > len(r0) and any(re.search(r'업체 ?명|이름|명칭', x) for r in T[1:3] for x in r)
        for q, r in enumerate(T[1:], a + 1):
            if len(r) <= pr or r is T[0] or any(SUP3.search(x) for x in r): continue
            pos = (k,) if len(r) == len(r0) else (len(r) - 1 - pr, k) if len(r) == W else (len(r) - 1 - pr,)
            x = r[pos[0]]
            if num(x) is not None or not x or x in ('-', '－'): continue
            if re.search(r'^(?:합|소|총) ?계|습니다', r[0]) or len(x) > 160: continue
            tot += 1; P = [clean(y) for p in pieces(re.sub(r'(?<=[가-힣A-Za-z])/(?=[가-힣A-Z㈜(])|(?<=[가-힣])(?=[A-Z][a-z]{2,} )', ', ', x)) for y in re.split(r'(?<=[가-힣)]) ?(?:및|와|과) (?=[가-힣A-Z(㈜])', p)]; ok = 0
            if any(MASK.fullmatch(y) for y in P): continue
            for y in P:
                y = re.sub(r'\((?:주주|계열사|관계사|특수관계자|없음|해당없음|국내|해외)\)$', '', y).strip(); w = K.why(y)
                if len(y) < 2 or good(y) != 1 or norm(y) == norm(me) or NOTN.search(y) or GEN3.search(y) or NOSUP.search(y.replace(' ', '')) or ORG.match(y) or any(y in c for c in r[:pos[0]]): continue
                sure = w or LAW.search(y) or re.search(r'(?:외|外|등)\s*(?:\d+ ?(?:개)?(?:사|社)?)?$', x) or len(P) > 1
                ok = 1
                if sure or pr == 0 or k < len(r0) - 1: N.setdefault(norm(y), (y, w[3:] if w[:3] == 'co:' else '', n_(L[q])[:260], bool(sure)))
            hit += ok
        S = [v for v in N.values()]
        if S and hit * 2 >= tot and sum(v[3] for v in S) * 2 >= len(S): return [v[:3] for v in S][:12]
    return []
def told(sec, K, me):
    """'매입액 중 52.20%에 해당하는 부분을 Allosource社에서 수입': 비율과 함께 글로 적은 매입처"""
    O = []
    for l in sec.split('\n'):
        if '|' in l: continue
        for m in re.finditer(r'(\d[\d.]*) ?%[^.|]{0,40}?(?:을|를) ?([A-Z][A-Za-z&. ]{2,30}|㈜ ?[가-힣]{2,15}|\(주\) ?[가-힣]{2,15}|[가-힣A-Za-z]{2,15}(?:㈜|\(주\)))(?: ?(?:社|사))?(?:에서|로부터|으로부터) ?(?:수입|매입|구매|구입|조달|공급)', l):
            y = clean(m[2].strip()); w = K.why(y)
            if good(y) == 1 and norm(y) != norm(me) and not GEN3.search(y): O.append([y, w[3:] if w[:3] == 'co:' else '', n_(l[max(0, m.start() - 60):m.end() + 30])[:260]])
        if O or not re.search(r'매입|구매|구입|조달|공급 ?받', l): continue
        for m in re.finditer(r'((?:[㈜(]?[가-힣A-Za-z&][가-힣A-Za-z&().㈜ ]{1,24}(?:, ?| 및 ?)){1,}[㈜(]?[가-힣A-Za-z&][가-힣A-Za-z&().㈜ ]{1,24}?) ?(?:등)?(?:의 ?[가-힣]{2,8})?(?:으로부터|로부터|에서|에게서) ?[^.|]{0,60}?(?:매입|구매|구입|조달|공급 ?받)', l):   # '한국철강(철근), 엘에스일렉트릭(변압기) … 등으로부터 매입'
            s = re.sub(r'^.*(?:당사는|회사는|주로|주요|원재료는|원자재는) ', '', m[1]); W = [re.sub(r'\((?!주\))[^)]*\)', '', q).strip() for q in re.split(r', ?| 및 ?', re.sub(r'\(([^)]*)\)', lambda z: z[0].replace(',', '·'), s))]; W = [clean(q) for q in W]; G = [q for q in W if q and good(q) == 1 and norm(q) != norm(me) and not GEN3.search(q) and K.why(q)[:2] in ('co', 'la', 'de')]
            if len(G) >= 2 and len(G) >= .6 * len(W): G = [q for q in W if q in G or q and good(q) == 1 and norm(q) != norm(me) and not GEN3.search(q)]; O += [[q, K.why(q)[3:] if K.why(q)[:3] == 'co:' else '', n_(l[max(0, m.start() - 20):m.end() + 60])[:260]] for q in G][:8]
        if O: continue
        for m in re.finditer(r'((?:\(주\)|㈜) ?[가-힣A-Za-z&]{2,14}|[가-힣A-Za-z&]{2,14}(?:\(주\)|㈜)|주식회사 [가-힣A-Za-z&]{2,14}|포스코|현대제철|동국제강|한국철강|고려아연|한국가스공사|SK에너지|GS칼텍스|S-OIL|LG화학|롯데케미칼) ?(?:등)? ?(?:의 ?[가-힣]{2,8})?(?:으로부터|로부터|에서|에게서) ?(?:주로 |전량 |대부분 |직접 |안정적으로 )?(?:원재료를 |원자재를 )?(?:매입|구매|구입|조달|공급 ?받)', l):   # '주요원재료는 HR Coil 등으로, (주)포스코 등에서 구매하고 있습니다'
            y = clean(re.sub(r'으$', '', m[1])); w = K.why(y); h = l[:m.start()]; W = []
            if '당사' in y or w[:3] != 'co:' and len(re.sub(r'[^가-힣]', '', y)) > 9 or good(y) != 1 or norm(y) == norm(me) or GEN3.search(y) or re.search(r'자회사|종속|계열|경쟁사|타사|않', l[max(0, m.start() - 30):m.end() + 14]): continue
            while len(W) < 4:   # 바로 앞에 나란히 적힌 이름: '현대제철, 포스코에서'
                k = re.search(r'((?:\(주\)|㈜)? ?[가-힣A-Za-z&]{2,14}(?:\(주\)|㈜)?) ?(?:,|와|과|및) ?$', h)
                if not k: break
                z = clean(k[1])
                if good(z) != 1 or K.why(z)[:2] not in ('co', 'la', 'de') or norm(z) == norm(me) or GEN3.search(z): break
                W.append(z); h = h[:k.start()]
            for q in [*W[::-1], y]:
                if not any(norm(q) == norm(o[0]) for o in O): O.append([q, K.why(q)[3:] if K.why(q)[:3] == 'co:' else '', n_(l[max(0, m.start() - 60):m.end() + 30])[:260]])
    return O[:8]
def affs(text):
    """3분기보고서 특수관계자 표에서 '관계기업', '공동기업'이라고 적힌 이름(norm)"""
    L = text.split('\n'); e = next((i for i, l in enumerate(L[1:], 1) if l.startswith('=== ')), len(L)); O = set(); on = False
    for i, l in enumerate(L[:e]):
        if '|' not in l: on = False; continue
        c = [n_(x) for x in l.split('|')]
        if re.fullmatch(r'(?:관계 ?기업|공동 ?기업|관계 ?기업 ?및 ?공동 ?기업)의 ?명칭', c[0]):   # 이름이 가로로 놓인 표
            O |= {norm(x) for x in c[1:] if 4 <= len(norm(x)) <= 40 and not re.search(r'합 ?계|관계 ?기업|공동 ?기업', x)}; continue
        if re.fullmatch(r'(?:관계 ?기업|공동 ?기업)(?: ?및 ?(?:관계|공동) ?기업| ?등)?(?:\(.*\))?', c[0]): on = bool(re.search(r'특수 ?관계', ' '.join(L[max(0, i - 40):i + 1])))
        elif len(c) > 2 and re.search(r'기업|회사|주주|관계|임직원|경영진|기 ?타|합 ?계', c[0]) and not LAW.search(c[0]): on = False
        if on:
            for x in c[:3]:
                for y in re.split(r', ?(?!Ltd|Inc|LTD|LLC)', x):
                    y = re.sub(r'\s*\((?:\*|주)[^)]*\)$', '', y)
                    if LAW.search(y) and 4 <= len(norm(y)) <= 40: O.add(norm(y))
    return sorted(O)
def subs(text):
    """3분기보고서의 종속기업 표에 있는 회사 이름(norm). 가진 몫이 반을 넘는 줄만"""
    L = text.split('\n'); e = next((i for i, l in enumerate(L[1:], 1) if l.startswith('=== ')), len(L)); O = set(); i = next((i for i, l in enumerate(L[:e]) if re.match(r'## \d+\. ?(?:연결 ?)?재무제표 ?주석', l)), e)
    while i < e:
        if re.search(r'종속 ?(?:기업|회사)[^|]{0,30}(?:현황|내역|개요|정보|공시|세부|같습니다|다음)', L[i][-120:]) and not re.search(r'투자|참조|상세표|지배기업', L[i][-60:]):
            j = i + 1; k = 0
            while j < e and k < 60 and not L[j].startswith('## '):
                if '|' in L[j]:
                    k += 1; c = [n_(x) for x in L[j].split('|')]; P = [float(m[1]) * (100 if '%' not in x and float(m[1]) <= 1 and '.' in x else 1) for x in c[1:] for m in [re.fullmatch(r'(\d{1,3}\.\d+|100|\d{1,3}(?= ?%)) ?%?', x)] if m]
                    if any(50 < p <= 100 for p in P) and not re.search(r'특수 ?관계|주주|계열|지배기업|최상위', L[j]) and not any(0 < p < 50 and not p.is_integer() for p in P) and not re.match(r'20\d\d', c[0]):
                        for x in c[:3]:
                            x = re.sub(r'\s*\((?:\*|주)[^)]*\)$', '', x)
                            if LAW.search(x) and len(norm(x)) >= 4: O.add(norm(x))
                elif len(L[j].strip()) > 60 and k > 3: break
                j += 1
            i = j; continue
        i += 1
    return sorted(O)[:200]
ASK = os.path.join(os.path.dirname(os.environ.get('PROKR') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '../public/prokr.js')), 'ask')
def divide(text, rev, kind, ask=''):
    """부문별 매출: 주석 표의 합이 회사 매출과 맞는 것 먼저, 없으면 예상 질문이 읽은 것"""
    F = text.split('\n'); st = [i for i, l in enumerate(F) if l.startswith('=== ')]; L = F[st[0] if st else 0:st[1] if len(st) > 1 else len(F)]; m = re.search(r'(분기|반기|사업)보고서 \(2026\.09\).*rcpNo=(\d{14})', L[0] if L else '')
    if not m: return None
    two = next((i for i, l in enumerate(L) if re.match(r'## \d+\. ?재무제표 ?주석', l)), None); con = any(re.match(r'## \d+\. ?연결 ?재무제표 ?주석', l) for l in L); rev = cum(L, kind) or rev
    r = prodiv.read(L[:two] if kind == '연결' and con and two else L, rev); z = {'r': r} if r else None
    if not z and ask and os.path.exists(ask): z = prodiv.fromask(json.loads(open(ask, encoding='utf-8').read().split(']=', 1)[1].rstrip().rstrip(';')), F, rev)
    return z and {'no': m[2], 't': round(rev, 1), **z, **when(L)}
def spend(text, P, c):
    """매입처를 못 읽은 회사에 대신 보여 줄 것: 비용의 성격별 분류에서 큰 다섯(cost), 특수관계자에게서 산 것(rel)"""
    F = text.split('\n'); st = [i for i, l in enumerate(F) if l.startswith('=== ')]; L = F[st[0] if st else 0:st[1] if len(st) > 1 else len(F)]; m = re.search(r'(분기|반기|사업)보고서 \(2026\.09\).*rcpNo=(\d{14})', L[0] if L else ''); v = P['co'].get(c)
    if not m or not v: return {}
    two = next((i for i, l in enumerate(L) if re.match(r'## \d+\. ?재무제표 ?주석', l)), None); con = any(re.match(r'## \d+\. ?연결 ?재무제표 ?주석', l) for l in L); a = next((i for i, l in enumerate(L) if re.match(r'## \d+\. ?(?:연결 ?)?재무제표 ?주석', l)), None)
    if a is None: return {}
    N = L[a:two] if v[3] == '연결' and con and two else L[a:]; r = dict(zip(P['Q'][v[6]:], v[7])); q = [r.get(f'2026Q{i}') for i in (1, 2, 3)]; ok = v[4] == '12' and None not in q
    g = lambda *K: sum(s * x[P['cols'].index(k)] for x in q for k, s in K) if ok and all(x[P['cols'].index(k)] is not None for x in q for k, _ in K) else None
    cost = g(('rev', 1), ('op', -1)); z = procost.read(N, cost, None, g(('sga', 1))) or procost.income(L); w = when(L); R = prorel.read(N, cost)
    if z and not z.get('by'):   # 제목에 말이 없어도 판관비 주석인 것: 합이 판관비와 같거나 줄마다 판관비라고 적힘 (한국금융지주 급여 9,462억은 비용 모두가 아니라 판관비의 57.6%)
        sg = g(('sga', 1))
        if sg and abs(z['t'] / sg - 1) < .01 or sum(bool(re.search('판관비|판매비와 ?관리비', x[2])) for x in z['r']) * 2 > len(z['r']): z['by'] = 'sga'
    if z and z.get('by') == 'sga' and re.search('은행|증권|보험|금융|카드|캐피탈', v[2]):   # 금융사: 판관비보다 큰 이자비용이 따로 있으면 먼저 말해요
        y = next((x for x in (procost.income(L) or {}).get('r', []) if re.match(r'이자 ?비용', x[0])), None)
        if not y:   # 영업비용 합이 안 맞는 손익계산서: '3개월 | 누적 | 3개월 | 누적'의 이자비용 줄 하나만
            i9 = next((i for i, l in enumerate(L) if re.match(r'## \d+-\d+\. ?(?:연결 ?)?(?:포괄 ?)?손익 ?계산서', l)), None); S9 = L[i9:i9 + 90] if i9 is not None else []; u9 = next((unit(l) for l in S9 if unit(l)), None); l9 = next((l for l in S9 if re.match(r'\W*(?:\d+[.)])?\s*이자 ?비용', l)), ''); v9 = [num(x) for x in l9.split('|')[1:] if num(x) is not None]
            if u9 and len(v9) == 4 and any('누적' in l and '3개월' in l for l in S9): y = ['이자비용', round(abs(v9[1]) * u9, 2), l9.strip()[:260]]
        if y and y[1] > .2 * z['t']: z['int'] = y
    return {**({'cost': {'no': m[2], **z, **w}} if z else {}), **({'rel': {'no': m[2], 'r': R, **w}} if R else {})}
PH = re.compile(r'(?:주요|주된|대형|상위|거래처별|고객별|매출처별|매출처|고객에 ?대한|주 ?고객).{0,14}(?:고객|매 ?출 ?처|거래 ?처|판매 ?처|정보|매출|현황)|(?:고객|매 ?출 ?처|거래 ?처)별 ?매출'); PC_ = re.compile(r'(\d{1,3}(?:\.\d+)?) ?%?')
PNO = re.compile(r'채권|채무|매입|미수|신용|위험|수주|잔액|담보|특수 ?관계|계약 ?자산|대손|약정|선수|경로|수량|건수|계약일|계약기간|품질|인증')
PNN = re.compile(r'자사몰|스토어|쿠팡|채권|예금|현금|금액|미수|차입|대여|자산|부채|채무|감가|비용|손실|이익|이행|대한민국|^(?:미국|북미|유럽|아시아|일본|중국|영국|국내|해외|독일)|매출액?$|용기|온라인|오프라인|유통사|식당|정육|개인|금융권|가맹점|제조|제작|용역|상기|수출|내수|설비|제품|매출할인|합산|시재|지급보증')
def plain(text, rev, kind='연결'):
    """'10%'라는 말 없이 거래처, 금액, 비율만 적은 주요 고객 표(창해에탄올 주석, 리파인 '주요매출처'). 금액을 1~9월 매출로 나눈 값이 적힌 비율과 맞을 때만 써요"""
    L = text.split('\n'); st = [i for i, l in enumerate(L) if l.startswith('=== ')]; L = L[st[0] if st else 0:st[1] if len(st) > 1 else len(L)]; m = re.search(r'rcpNo=(\d{14})', L[0] if L else '')
    if not m or '보고서 (2026.09)' not in L[0]: return None
    B = [(v, k) for v, k in ((cum(L, kind) or rev, 0), (cum(L, '별도') if kind == '연결' else None, 1)) if v and v > 0]; best_ = None
    for i, l in enumerate(L):
        if '|' in l or len(l) > 220 or not PH.search(l) or PNO.search(l[-90:]): continue
        u = None; j = i + 1
        while j < min(len(L), i + 5) and (L[j].count('|') < 2 or unit(L[j]) and not re.search(r'고객|거래처|매출처', L[j].replace(' ', ''))): u = unit(L[j]) or u; j += 1
        u = u or unit(l); H = [n_(x) for x in L[j].split('|')] if j < len(L) and L[j].count('|') >= 1 else []; h2 = L[j] + (' ' + L[j + 1] if H and j + 1 < len(L) and not re.search(r'\d,\d{3}', L[j + 1]) else '')
        ni = next((k for k, x in enumerate(H) if re.fullmatch(r'(?:주요 ?)?(?:고 ?객(?: ?[사명])?|거 ?래 ?처(?: ?명)?|매 ?출 ?처(?: ?명)?|판 ?매 ?처|업 ?체 ?명?|회 ?사 ?명?|고객사 ?명|구 ?분|상 ?호)', x)), None)
        if ni is None or not u or PNO.search(h2) or not re.search(r'고객|거래처|매출처|판매처', (h2 + l).replace(' ', '')) or not re.search(r'금 ?액|매 ?출 ?액|비 ?[율중]|당|2026|제 ?\d+ ?기', h2) or re.match(r'전|2025|제 ?\d+ ?\(?전', next((x for x in H[ni + 1:] if re.match(r'전|당|20\d\d', x)), '')): continue
        R = []; bad = 0; w = 0
        for l2 in L[j + 1:j + 26]:
            if '|' not in l2: break
            c = [n_(x) for x in l2.split('|')]; v = [k for k, x in enumerate(c) if num(x) is not None and re.search(r'\d', x) and k > 0]
            if not v: continue
            a = num(c[v[0]]); nm = c[v[0] - 1]; p = next((pc(x) if '%' in x else float(PC_.fullmatch(x)[1]) for x in c[v[0] + 1:v[0] + 3] if PC_.fullmatch(x) and float(PC_.fullmatch(x)[1]) <= 100 and ('.' in x or '%' in x)), None)
            if re.fullmatch(r'(?:합|총|소|누)? ?계|합 ?계.*|총 ?매출.*|매출 ?총?액|기 ?타.*|그 ?[외밖].*|외 ?\d+.*|나머지.*', nm): continue
            if PNN.search(nm) and not re.search(r'㈜|\(주\)|주식회사|Ltd|Inc|고객|[A-Z] ?사', nm): bad += 2; continue
            if BADN.fullmatch(nm) or not re.search(r'[가-힣A-Za-z]', nm) or len(nm) > 40 or re.search(r'매출$|수익$|부문$|사업$', nm): bad += 1; continue
            R.append((nm, a * u, l2[:260], p))
        if not R or bad > len(R) or len({x[0] for x in R}) < len(R): continue
        for v, sep in B:
            P_ = [a / v * 100 for _, a, *_ in R]; Z = [abs(b - x[3]) for b, x in zip(P_, R) if x[3] is not None]
            if Z and max(Z) <= 1.3 and max(P_) >= 9.4 and sum(P_) <= 101 or not Z and re.search(r'누 ?적', h2) is None and '3개월' not in h2 and 9.4 <= max(P_) and sum(P_) <= 100.5 and '주석' in next((x for x in reversed(L[:i]) if x.startswith('## ')), ''):
                z = {'no': m[1], 'r': sorted([[('고객 ' if re.fullmatch(r'\W?[A-Z가-하]\W*', n) else '') + re.sub(r'\s*\(?\*+\d*\)?$|\s*\(주 ?\d+\)$', '', n), round(a, 4), round(x if x is not None else b, 1), t] for (n, a, t, x), b in zip(R, P_)], key=lambda r: -r[1])[:12], **({'sep': 1} if sep else {})}
                if not best_ or z['r'][0][2] > best_['r'][0][2] + .5 and bool(best_.get('sep')) >= sep: best_ = z
                break
    if best_: best_.update(when(L))
    return best_
BASE = lambda s: norm(re.sub(r'(?:와|과|및)? ?그 ?(?:종속|계열|자회사).*$|(?:와|과) ?(?:종속|계열).*$', '', s))
def kinof(text, names):
    """고객 이름 → 1 자회사(지분 절반 넘음), 2 관계기업. 3분기보고서의 지분율 표에서 그 이름이 첫 두 칸에 있는 줄만 봐요"""
    W = {BASE(x) for x in names if len(BASE(x)) >= 3 and good(clean(x)) != -1 and not re.fullmatch(r'대한민국|한국|미국|중국|일본|베트남|인도|정부', BASE(x))}; O = {}
    if not W: return O
    L = text.split('\n'); e = next((i for i, l in enumerate(L[1:], 1) if l.startswith('=== ')), len(L)); cut = lambda x: norm(re.sub(r'\s*\((?:\*|주)[^)]*\)$', '', x))
    for i, l in enumerate(L[:e]):
        if '|' not in l: continue
        c = [n_(x) for x in l.split('|')]; w = next((cut(x) for x in c[:2] if len(x) < 60 and cut(x) in W), None)
        P_ = [float(m[1]) for x in c[1:] for m in [re.fullmatch(r'(\d{1,3}\.\d+|100) ?%?', x)] if m]
        if not w or not P_ or P_[0] <= 0 or any(re.fullmatch(r'[\d,]+ ?주', x) for x in c): continue
        a = i
        while a > 0 and '|' in L[a - 1] and i - a < 90: a -= 1
        x = ' '.join(L[a:min(i, a + 3)]) + ' ' + ' '.join(z[-140:] for z in [z for z in L[max(0, a - 5):a] if z.strip()][-3:])
        if not re.search('지분|소유|투자비율', x) or re.search(r'주주|최상위|매출처|매출액|의결권|단순투자|최초취득', x): continue
        sub, aff = re.search('종속|연결 ?대상', x), re.search('관계 ?기업|공동 ?기업|관계회사', x + ' ' + c[0])
        k = 1 if sub and not (aff and P_[0] <= 50) else 2 if aff and P_[0] <= 50 else 0
        if k and O.get(w) != 1: O[w] = k
    return O
def main(src, deals, dst):
    t = open(os.environ.get('PROKR') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '../public/prokr.js'), encoding='utf-8').read(); P = json.loads(re.sub(r';?\s*$', '', t.split('window.PROKR=', 1)[1].split('\n')[0])); R9 = nine(P); R8 = nine(P, '2025'); K = Known(src, deals); globals()['KN'] = K; CN = {k: [e['n'] for e in v.values()] for k, v in json.load(gzip.open('cust.json.gz', 'rt', encoding='utf-8'))['cust'].items()} if os.path.exists('cust.json.gz') else {}; O = {}; n = collections.Counter()
    for f in sorted(os.listdir(src)):
        c = f[:6]; x = json.load(gzip.open(os.path.join(src, f), 'rt', encoding='utf-8')); o = {}; ys = [k for k, r in x['reports'].items() if r.get('biz')]; q = f'{FI}/{c}.txt.gz'
        if os.path.exists(q):
            t0 = gzip.open(q, 'rt', encoding='utf-8').read(); z = top(t0, R9(c), (P['co'].get(c) or [0] * 4)[3])
            if not z:
                z2 = plain(t0, R9(c), (P['co'].get(c) or [0] * 4)[3])
                if z2: n['10%라는 말 없는 고객 표'] += 1; z = z2
            if z and 'r' in z:   # 앞 해 칸을 올해로 읽은 것, 외화를 원으로 적은 것 (rowfix.py)
                L8 = t0.split('\n'); s8 = [i for i, l in enumerate(L8) if l.startswith('=== ')]; L8 = L8[s8[0] if s8 else 0:s8[1] if len(s8) > 1 else len(L8)]
                z, f8 = rowfix.top(L8, z, cumfx)
                for q8 in f8: n['다시 맞춘 큰 고객: ' + q8[0]] += 1; FIXLOG.append([c, 'top', *q8])
            v = divide(t0, R9(c), (P['co'].get(c) or [0] * 4)[3], f'{ASK}/{c}.js')
            w = spend(t0, P, c)
            for k9 in w: o[k9] = w[k9]; n[{'cost': '많이 쓴 돈', 'rel': '특수관계자 매입'}[k9]] += 1
            u = subs(t0)
            if u: o['subs'] = u
            u = affs(t0)
            if u: o['affs'] = u
            if v: o['div'] = v; n['부문 매출'] += 1
            if z and 'r' in z:   # 1년 전 값과, 표나 글에 적힌 진짜 이름 (proago.py)
                L9 = t0.split('\n'); s9 = [i for i, l in enumerate(L9) if l.startswith('=== ')]; L9 = L9[s9[0] if s9 else 0:s9[1] if len(s9) > 1 else len(L9)]
                y9 = {} if z.get('fx') else proago.ago(L9, z['r'], None if z.get('sep') else R8(c))
                if y9 and not z.get('fx'): z['y'] = [[i, *v[:3]] for i, v in sorted(y9.items())]; n['고객의 1년 전 값'] += len(y9)
                for i, (w9, q9) in proago.names(L9, z['r']).items(): z['r'][i][0] = w9; z['r'][i][3] = (z['r'][i][3][:200] + (' / ' + q9 if q9 else ''))[:420]; n['원문에서 찾은 고객 이름'] += 1
            if z and 'r' in z and not z.get('fx'):   # 가린 고객과 금액이 똑같은 특수관계자
                nm = [[i, q_, K.co.get(norm(q_), ''), l_] for i, q_, l_ in promatch.find(t0, z['r'], x['name'])]
                if nm: z['nm'] = nm; n['가린 고객을 이은 회사'] += 1
            if z: o['top'] = z; n['10% 고객 숫자' if 'r' in z else '10% 고객 문장' if 'say' in z else '10% 고객 없음']  += 1
        if ys:
            for t, s in x['reports'][max(ys)]['biz'].items():
                for k, a, H in (('u', '3.', HU), ('c', '4.', HC)):
                    if not t.startswith(a): continue
                    N, no = say(s, H, K, x['name'])
                    if k == 'u':
                        N2, mk = cols(s, K, x['name']); N = N2 or N
                        if not N: N = cols3(s, K, x['name']) or told(s, K, x['name']); n['u 세 번째 읽는 법'] += bool(N)
                        if mk and not N: o['mku'] = mk; n['u 가림'] += 1
                    if N: o[k] = [list(v) for v in N]; n[k + ' 이름'] += 1
                    if no: o['no' + k] = no; n[k + ' 안 밝힘'] += 1
        T1 = x['reports'][max(ys)]['biz'] if ys else {}; J_ = lambda *a: '\n'.join(s for p in a for t, s in T1.items() if t.startswith(p)); Y1 = max(ys) if ys else '2025'   # 표가 아니라 글로 적은 몫 (custsay.py): 3분기보고서에 있으면 그것, 없으면 사업보고서
        t1 = ''; no1 = None
        if os.path.exists(q): L9 = t0.split('\n'); s9 = [i for i, l in enumerate(L9) if l.startswith('=== ')]; t1 = '\n'.join(L9[s9[0] if s9 else 0:s9[1] if len(s9) > 1 else len(L9)]); no1 = re.search(r'rcpNo=(\d{14})', t1[:400])
        for k, a, b in (('tc', ('4.', '2.', '1.'), False), ('tu', ('3.',), True)):
            R1 = custsay.told(t1, K, x['name'], q3=True, buy=b) if no1 and '보고서 (2026.09)' in t1[:200] else []; s1 = 'q'
            if not R1: R1 = custsay.told(J_(*a), K, x['name'], str(Y1)[:4], buy=b); s1 = 'r'
            if R1: o[k] = {'s': s1, **({'no': no1[1], **when(t1.split('\n'))} if s1 == 'q' else {}), 'r': [[r['n'], r['c'], r['p'], r['d'], r['b'], r['m'], r['w'], r['q'][:460]] for r in R1[:12]]}; n[{'tc': '글로 적은 고객의 몫', 'tu': '글로 적은 매입처'}[k]] += 1
        if no1 and '보고서 (2026.09)' in t1[:200]:   # 받아 둔 사업보고서 글은 장마다 6,000자쯤에서 잘려요. 거기서 매입처를 못 읽은 회사는 3분기보고서의 매입처 표에서
            a3 = re.search(r'^## II\. ?사업의 내용', t1, re.M); b3 = re.search(r'^## III\.', t1, re.M); s3 = '\n'.join(p.split('\n', 1)[1] for p in re.split(r'^## ', t1[a3.end():b3.start()], flags=re.M) if p.startswith('3.') and '\n' in p) if a3 and b3 and b3.start() > a3.end() else ''
            R3 = [v for v in (cols(s3, K, x['name'])[0] or cols3(s3, K, x['name'])) if K.why(v[0])[:2] in ('co', 'la', 'de')] if s3 else []
            w3 = '표'
            if not R3 and s3: R3 = custsay.bought(s3, K, x['name']); w3 = '글'
            if R3: o['u3'] = {'s': 'q', 'no': no1[1], **when(t1.split('\n')), 'r': [[a, b, None, '', U3B.get(c, ''), 0, w3, c9] for a, b, c9 in R3[:12]]}; n['3분기보고서의 매입처 표'] += 1
        if os.path.exists(q):   # 고객으로 나온 이름이 이 회사의 자회사나 관계기업인지 지분율 표에서 한 번 더
            for w9, k9 in kinof(t0, [r[0] for r in (o.get('top') or {}).get('r', [])] + [r[0] for r in o.get('c', [])] + CN.get(c, [])).items():
                s9 = o.setdefault('subs' if k9 == 1 else 'affs', [])
                if w9 not in s9 and not (k9 == 2 and w9 in (o.get('subs') or [])): s9.append(w9); n['지분율 표로 안 자회사' if k9 == 1 else '지분율 표로 안 관계기업'] += 1
        if o: O[c] = o
    if os.environ.get('FIXLOG'): json.dump(FIXLOG, open(os.environ['FIXLOG'], 'w'), ensure_ascii=False)
    json.dump(O, gzip.open(dst, 'wt', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); print(dict(n))
if __name__ == '__main__': main(*sys.argv[1:4])
