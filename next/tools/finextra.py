#!/usr/bin/env python3
"""재무 표에서 말없이 비던 줄의 까닭과 원문 값 (AI 없음). 3분기보고서의 재무제표만 읽는다
cap: '유형자산의 취득' 한 줄이 없는 회사의 1~9월 취득 줄(토지, 기계장치, 건설중인자산 …)을 더한 값 [올해, 1년 전, [[이름, 올해, 1년 전]]]
sga: 판매비와관리비를 한 줄로 안 적은 회사의 석 달 [더한 값, [[이름, 값]]]. 매출총이익에서 빼면 영업이익이 될 때만
lease: 1년 안에 갚을 리스부채(유동리스부채) 금액. 억 원"""
import gzip, os, re, sys
import prosale as S
U = S.U; sp = lambda s: re.sub(r'\s|\((?:주|\*)[^)]*\)|^[\WⅠ-Ⅻ\dIVX.]*(?=[가-힣])', '', s or '')
TAN = re.compile(r'(?:토지|건물|구축물|기계|차량|공구|기구|비품|집기|시설|건설중인자산|유형자산|설비|선박|항공기|금형|입목|동식물|임차개량|미착)'); NOTC = re.compile(r'무형|사용권|투자부동산|선급|처분|감소|매각|보조금|미지급|종속|사업|영업권|리스|금융|매각예정|회원권|관련')
def secs(s, key):
    m = re.search(rf'(?ms)^## {key}\. [^\n]*\n(.*?)(?=^## |\Z)', s); return m[1] if m else ''
def find(s, con, word):
    for n in range(1, 7):
        m = re.search(rf'(?ms)^## {2 if con else 4}-{n}\. ([^\n]*)\n(.*?)(?=^## |\Z)', s)
        if m and word in re.sub(r'\s', '', m[1]): return m[2]
    return ''
def rows(t):
    u = S.UN.search(t[:900].replace(' ', '')); u = U.get(u[1]) if u else None
    if not u or re.search(r'USD|달러', t[:600]): return [], None
    R = []
    for l in t.split('\n'):
        c = [x.strip() for x in l.split('|')]
        if len(c) > 1: R.append((sp(c[0]), [(S.num(x) or [None])[0] if x else None for x in c[1:]], c[0]))
    return R, u
def cap(s, con):
    R, u = rows(find(s, con, '현금흐름')); inv = False; O = []
    for n, v, raw in R:
        if re.match(r'투자활동', n): inv = True; continue
        if re.match(r'재무활동', n): inv = False
        v = [x for x in v if x is not None]
        if inv and re.search(r'취득|증가|지출|구입|매입', n) and TAN.search(n) and (not NOTC.search(n) or re.match(r'(?:투자활동으로분류된)?유형자산(?:(?:및|과|,|·)투자부동산)?(?:의)?(?:취득|증가)$', n)) and len(v) >= 2: O.append([re.sub(r'^투자활동으로분류된|(?:의)?(?:취득|증가|지출|구입|매입)$', '', n), round(abs(v[0]) * u, 2), round(abs(v[1]) * u, 2)])
    O = [r for r in O if r[1] or r[2]]; return [round(sum(r[1] for r in O), 1), round(sum(r[2] for r in O), 1), O] if O and len({r[0] for r in O}) == len(O) else None
def sga(s, con, op):
    R, u = rows(find(s, con, '손익')); O = []; gp = ov = None
    for n, v, raw in R:
        v = [x for x in v if x is not None]
        if len(v) < 4: continue
        if re.match(r'매출총(?:이익|손익|손실)', n): gp = v[0]; O = []
        elif re.match(r'영업(?:이익|손익|손실)', n): ov = v[0]; break
        elif gp is not None and re.search(r'비$|비용$|상각비|손상|환입', n): O.append([n, round(v[0] * u, 2)])
    if gp is None or ov is None or not 1 < len(O) < 12: return None
    k = sum(r[1] for r in O); return [round(k, 1), O] if abs(gp * u - k - ov * u) < max(.05, abs(gp * u) * .001) else None
def lease(s, con):
    R, u = rows(find(s, con, '재무상태')); on = False; t = 0
    for n, v, raw in R:
        if re.match(r'유동부채', n) and len(n) < 7: on = True; continue
        if re.match(r'비유동부채', n): break
        if on and re.search(r'리스부채', n) and '차입' not in n and v and v[0]: t += v[0] * (u or 0)
    return round(t, 1) if t > 0 else 0
def read(IN, C, cols, i3):
    O = {'cap': {}, 'sga': {}, 'lease': {}}; K = {k: j for j, k in enumerate(cols)}
    for c, v in C.items():
        f = f'{IN}/{c}.txt.gz'; r = v[7][i3 - v[6]] if 0 <= i3 - v[6] < len(v[7]) else None
        if not r or not os.path.exists(f): continue
        s = gzip.open(f, 'rt', errors='replace').read(); j = s.find('\n=== ', 10); s = s[:j] if j > 0 else s; con = v[3] == '연결' and bool(re.search(r'(?m)^## 2-\d+\. ', s))   # 자회사가 없어져 이번에는 연결 재무제표를 안 낸 회사(대성에너지)는 4-
        if r[K['capex']] is None:
            z = cap(s, con)
            if z: O['cap'][c] = z
        if r[K['sga']] is None and r[K['gp']] is not None:
            z = sga(s, con, r[K['op']])
            if z: O['sga'][c] = z
        z = lease(s, con)
        if z: O['lease'][c] = z
    return O
