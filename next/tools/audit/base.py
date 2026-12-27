#!/usr/bin/env python3
"""온 회사 감사기들이 같이 쓰는 것: 재무 자료 열기, 잠정실적 공시의 값, 3분기보고서 손익계산서, 요약재무정보. 읽기만 하고 아무것도 바꾸지 않아요.
원문 자리는 환경변수로: FILINGS(보고서 글), EVSRC(공시 폴더), OUT(걸린 목록을 적을 곳, 기본 /tmp/ai30/w51)"""
import gzip, glob, json, os, re, sys, collections, pickle
H = os.path.dirname(os.path.abspath(__file__)); N = os.path.normpath(H + '/../..'); sys.path.insert(0, N + '/tools')
FIL = os.environ.get('FILINGS', '/tmp/ai30/g/fil'); EV = os.environ.get('EVSRC', '/tmp/evk/src'); OUT = os.environ.get('OUT', '/tmp/ai30/w51')
IS = ('rev', 'cogs', 'gp', 'sga', 'op', 'ni')
def js(p): s = open(p, encoding='utf8').read(); i = s.index('{'); return json.JSONDecoder().raw_decode(s, i)[0]
def prokr(): return js(os.environ.get('PROKR', N + '/public/prokr.js'))
class Fin:
    def __init__(s, P=None):
        s.P = P or prokr(); s.C = {k: i for i, k in enumerate(s.P['cols'])}; s.Q = s.P['Q']; s.co = s.P['co']
    def row(s, t, q): v = s.co[t]; i = s.Q.index(q) - v[6]; return v[7][i] if 0 <= i < len(v[7]) else None
    def g(s, t, q, k): r = s.row(t, q); return None if not r else r[s.C[k]]
    def was(s, t, q, k): w = s.P['was'].get(t); return w['v'][s.C[k]] if w and w['q'] == q else None
FINW = ('은행', '증권', '보험', '금융', '투자', '신탁', '지주', '리츠', '부동산')
def num(z):
    z = z.strip(); t = re.sub(r'[,\s()△▲−-]', '', z); return (-1 if re.match(r'[(△▲−-]', z) else 1) * float(t) if re.fullmatch(r'\d+(\.\d+)?', t) else None
U = {'원': 1e-8, '천원': 1e-5, '백만원': 1e-2, '억원': 1, '십억원': 10, '조원': 1e4}
def docs(t):
    try: return json.load(gzip.open(f'{EV}/events-doc-kr/{t}.json.gz'))
    except (OSError, EOFError): return {}
def prelim(t, D=None):
    """영업(잠정)실적 공시: {분기: {연결|별도: {칸: [값, 접수번호, 어느 칸, 단위의 폭]}}}. 자회사 것은 빼요. 같은 분기는 그 분기를 '당기실적'으로 적은 공시를 먼저, 다음 그것을 전기·전년동기로 적은 공시"""
    o = {}
    for no, (d, ti, b) in sorted((docs(t) if D is None else D).items()):
        if '(잠정)실적' not in ti or '자회사' in ti: continue
        con = '연결' if '연결재무제표' in ti else '별도'; per = {}; 
        for a, y1, m1, y2, m2 in re.findall(r'(당기실적|전기실적|전년동기실적) \| (\d{4})-(\d\d)-\d\d \| ~ \| (\d{4})-(\d\d)-\d\d', b):
            if (int(y2) - int(y1)) * 12 + int(m2) - int(m1) == 2 and int(m2) % 3 == 0: per[a] = f'{y2}Q{int(m2) // 3}'
        m = re.search(r'단위\s*[:：]?\s*(십억|억|백만|천|조)?\s*원', b); u = U.get(((m[1] or '') + '원') if m else '')
        if not per or not u or b.count('단위') > 40: continue
        k0 = None
        for l in b.split('\n'):
            c = [x.strip() for x in l.split('|')]
            if len(c) >= 7 and c[1] == '누계실적' and k0 and '당기실적' in per and num(c[2]) is not None: o.setdefault(per['당기실적'], {}).setdefault(con, {}).setdefault('cum', {})[k0] = num(c[2]) * u
            if len(c) < 7 or c[1] != '당해실적': continue
            k0 = None; n = re.sub(r'\s|\(.*', '', c[0]); k = 'rev' if re.fullmatch('매출액|영업수익', n) else 'op' if n == '영업이익' else 'ni' if n == '당기순이익' else None
            if not k: continue
            k0 = k; v = c[2:]; z = {'당기실적': v[0], '전기실적': v[1], '전년동기실적': v[-3] if len(v) in (7, 8) else None}
            for a, x in z.items():
                x = num(x) if x else None
                if a in per and x is not None:
                    e = o.setdefault(per[a], {}).setdefault(con, {}); dp = len(re.sub(r'.*\.', '', re.sub(r'[^\d.]', '', v[0]))) if '.' in v[0] else 0; new = [x * u, no, a, u * 10 ** -dp]
                    if k not in e or (a == '당기실적') >= (e[k][2] == '당기실적'): e[k] = new
    return o
def text(t):
    try: return gzip.open(f'{FIL}/{t}.txt.gz', 'rt', errors='ignore').read()
    except (OSError, EOFError): return ''
def sect(x, pat):
    m = re.search(rf'(?ms)^## {pat}[^\n]*\n(.*?)(?=^## |^=== |\Z)', x); return m[1] if m else ''
def unit(s): m = re.search(r'단위\s*[:：]?\s*(십억|억|백만|천)?\s*원', s); return U[(m[1] or '') + '원'] if m else None
def income(x, con):
    """손익계산서의 줄 [[이름, [석 달, 누적, 1년 전 석 달, 1년 전 누적]]] 억 원"""
    s = sect(x, rf"{'2' if con else '4'}-\d+\. [^\n]*손익계산서"); u = unit(s) or 1e-8; o = []
    if not s or '3개월' not in s[:1500]: return []
    for l in s.split('\n'):
        c = [z.strip() for z in l.split('|')]
        if len(c) >= 5 and c[0]: v = [0 if z in ('', '-') else num(z) for z in c[1:5]]; None in v or o.append([c[0], [z * u for z in v]])
    return o
def summary(x, con):
    """요약재무정보: {칸: [올해 1~9월, 2025년, 2024년]} 억 원"""
    s = sect(x, r'\d+\. 요약재무정보'); p = [m.start() for m in re.finditer(r'별도|개별', s)]; cut = next((i for i in p if re.search(r'(?m)^[^|\n]*$', s[s.rfind('\n', 0, i) + 1:s.find('\n', i)] or '')), None)
    if cut: s = s[:cut] if con else s[cut:]
    elif not con and '연결' in s[:200]: return {}
    import prioryear as Y; u, o = None, {}
    for l in s.split('\n'):
        if '단위' in l: u = unit(l) or u
        c = [z.strip() for z in l.split('|')]
        if len(c) >= 4 and u:
            for k in ('rev', 'op', 'ni'):
                if k not in o and Y.PAT[k].match(Y.name(c[0])): v = [num(z) for z in c[1:4]]; None in v or o.update({k: [z * u for z in v]})
    return o
def dump(name, rows):
    os.makedirs(OUT, exist_ok=True); json.dump(rows, open(f'{OUT}/{name}.json', 'w'), ensure_ascii=False, indent=0)
