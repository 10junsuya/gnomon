#!/usr/bin/env python3
"""공급망 화면에 덧붙이는 것 (AI 없음) → src/chainmore.json   쓰기: python3 chainmore.py <3분기보고서 폴더>
nm  {종목: {접수번호, r: [[고객 차례, 이름, 상장사 코드, 원문 줄]]}}: 주석은 '고객1'로 가렸는데 같은 보고서의 '주요 매출처' 표에는 이름이 있는 곳. 금액이 같고(단위 반올림까지) 비중도 같을 때만 (삼성E&A 삼성전자 34.8%)
rel {종목: {no, r: [[이름, 억 원, 원문 줄]]}}: 매입처 이름을 읽은 회사가 특수관계자에게서 올해 산 돈. 매출의 1%와 10억을 넘는 것만 (미원에스씨 동남합성 494억)
say {종목: {no, q}}: 10% 고객 표에 이름이 모두 가려졌는데 같은 보고서의 글에 주요 고객 이름이 있는 문장. 어느 줄인지는 잇지 않는다 (이에스티, 에이팩트)
top {종목: {no, r, y, none}}: 프로그램이 못 읽은 10% 고객을 손으로 읽은 것(chaintop.json). 원문 줄에서 값을 다시 뽑고, 줄이 없으면 싣지 않는다
facts(public/fact)를 다시 만든 뒤에 돌린다. 화면은 접수번호가 같을 때만 쓴다"""
import glob, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import prochsay, rowfix  # noqa
FI = sys.argv[1] if len(sys.argv) > 1 else '/tmp/qkr/all'
MK = re.compile(r'고객|거래처|거래선|매출처|^\W*[A-Z가-하]\W*$|^[A-Z가-하]\W{0,2}\d?\W*(?:사|社|기업|업체|회사|그룹|고객)|단일|주요|외부|^10%|비공개|기타|비밀|익명|^\W*[A-Z]\W')
REAL = re.compile(r'㈜|\(주\)|주식회사|\(유\)|Ltd|LTD|Inc|INC|Corp|CORP|Co\.|CO\.|COMPANY|LLC|GmbH|^[A-Z][A-Z&. ]{3,}$|^(?:삼성|현대|기아|LG|엘지|SK|에스케이|한화|포스코|두산|롯데|세메스|케이지|한국|방위사업청|NextEra|에이치디|HD|STX)|공사$|조합$|청$')   # 회사 이름 꼴일 때만 (휴대폰액세서리, 풍력 베어링은 제품)
HD = re.compile(r'(?:주요|주된) ?(?:매출|판매|거래|고객)|매출 ?처|판매 ?처|고객 ?사?(?:명|별)|거래처(?:명|별)?|고객사')
U = {'원': 1e8, '천원': 1e5, '백만원': 100, '억원': 1}
def names(L, T):
    """→ [[차례, 이름, 줄]]"""
    out, had = [], {z[0] for z in T.get('nm') or []}
    st = [i for i, l in enumerate(L) if l.startswith('=== ')]; L = L[st[0] if st else 0:st[1] if len(st) > 1 else len(L)]
    for i, r in enumerate(T['r']):
        if i in had or not r[1] or r[1] < 5 or not MK.search(r[0]): continue
        G = {}
        for li, l in enumerate(L):
            if '|' not in l: continue
            C = [c.strip() for c in l.split('|')]
            for j, c in enumerate(C[1:], 1):
                if not re.fullmatch(r'[\d,]{3,}', c): continue
                v = int(c.replace(',', ''))
                if v < 100 or not any(abs(v / d / r[1] - 1) < max(.0002, .55 / v, .055 / r[1]) for d in U.values()): continue
                H9 = [x for x in C[:j] if re.search('[가-힣A-Za-z]{2}', x) and not re.search(r'\d{3}', x)]
                H9 = [h for h in H9 if REAL.search(h) and not MK.search(h) and not re.search(r'^(?:한국|미국|중국|SK|LG)$|20\d\d|제 ?\d+ ?기|특수 ?관계|합 ?계|부문$|^(?:PO|USD|OEM|ODM|EUR|BMS)$', h)]   # 회사 이름 꼴인 칸만
                if not H9: continue
                k = li
                while k > 0 and '|' in L[k - 1] and li - k < 25: k -= 1
                cx = ' '.join(L[max(0, k - 2):k + 3])[-420:]
                if not HD.search(cx) or re.search('특수 ?관계|배당|지배기업|수주 ?잔|계약 ?금액|계약 ?잔|완성 ?공사|도급', cx + l) or any(re.fullmatch(r'[\d,]{3,}', x) for x in C[:j]) or re.search(r'20\\d\\d년 ?연간', cx): continue
                p = [float(x.rstrip('% ')) for x in C[j + 1:j + 2] if re.fullmatch(r'\d{1,3}(?:\.\d+)?\s*%?', x)]
                if p and r[2] and abs(p[0] - r[2]) > .6 or not p and v < 5000: continue
                G.setdefault(re.sub(r'\s*\(\*\d*\)|\*+$', '', H9[-1]).strip(), re.sub(r'\s+', ' ', l).strip()[:260])
        if len(G) == 1: n, q = next(iter(G.items())); out.append([i, n, q])
    N = [o[1] for o in out]; return [o for o in out if N.count(o[1]) == 1]
def said(P):
    """글로만 적힌 10% 고객(custsaid.txt)을 표 꼴로: {no, r: [[이름, 억 원, %, 글]], y}. 적은 숫자와 이름이 보고서의 한 문단에 모두 있을 때만 (인화정공 H사 등 562억)"""
    Z, O = {}, {}
    for l in open(H + '/custsaid.txt', encoding='utf8'):
        c = l.rstrip('\n').split('|')
        if l[0] != '#' and len(c) == 6: Z.setdefault(c[0], []).append(c)
    UU = {**U, '억원': 1}; f1 = lambda v, u: round(float(v.replace(',', '')) / UU[u], 4)
    for t, R in Z.items():
        f = f'{FI}/{t}.txt.gz'
        if not os.path.exists(f) or not any(r[3] or r[4] for r in R): continue
        T = gzip.open(f, 'rt', encoding='utf8', errors='replace').read(); L = T.split('\n'); no = re.search(r'rcpNo=(\d{14})', L[0]); need = [x for r in R for x in (r[3], r[4], r[5]) if x]
        if '2026.09' not in L[0]: continue
        q = next((l for l in L if all(x in l for x in need)), None)
        if not q: print('글에 없음', t, need[:3]); continue
        i = q.find(need[0]); q = re.sub(r'\s+', ' ', q[max(0, i - 170):i + 230]).strip(); w9 = 1 if len(R) < 2 else 0
        O[t] = {'no': no[1], 'sd': 1, 'r': [[r[2], f1(r[3], r[1]) if r[3] else None, float(r[4]) if r[4] else None, q] for r in R], 'y': [[i, f1(r[5], r[1]), None, q] for i, r in enumerate(R) if r[5]]}
    return O
SAY = re.compile(r'(?:주요|핵심|주된) ?(?:고객사?|거래처|매출처|판매처|납품처)(?:들)?(?:는|은|로는|으로는|로|인)[,:]? ?(?:국내(?:의|외)? ?|해외 ?|글로벌 ?)?([^.|]{3,140}?)(?: ?등| ?이며| ?입니다| ?이고| ?이 있| ?가 있| ?에 )')
def says(L, real):
    st = [i for i, l in enumerate(L) if l.startswith('=== ')]
    for l in L[st[0] if st else 0:st[1] if len(st) > 1 else len(L)]:
        if '|' in l: continue
        m = SAY.search(l)
        if not m or re.search('원재료|원부자재|매입|자회사|설립|경쟁', l[max(0, m.start() - 60):m.end() + 40]): continue
        W = [w.strip() for w in re.split(r',| 및 |과 |와 |·|/', re.sub(r'\([^)]*\)', '', m[1]))]; K = [w for w in W if real(w)]
        if K and len(K) * 3 >= len(W):
            a = max(l.rfind('다.', 0, m.start()) + 2, l.rfind(') ', 0, m.start()) + 1, 0) if '다.' in l[:m.start()] else max(0, m.start() - 60); b = l.find('다.', m.end() - 3); q = re.sub(r'\s+', ' ', l[a:b + 2 if b > 0 else m.end() + 60]).strip(); return q if len(q) < 260 else q[:240] + '…'
    return ''
NOTE = {'071670': r'주요 고객사인 현대모비스의 SZ1e차종 옵티컬 모듈 양산 중단에 따라[^.\n|]{0,160}'}   # 큰 고객의 일이 끝났다는 문장 (모든 분기보고서에서 고객과 양산·공급 중단이 한 문장에 있는 곳을 찾아 손으로 고름)
def notes():
    O = {}
    for t, p in NOTE.items():
        f = f'{FI}/{t}.txt.gz'
        if not os.path.exists(f): continue
        s = gzip.open(f, 'rt', encoding='utf8', errors='replace').read(); m = re.search(p, s); n = re.search(r'rcpNo=(\d{14})', s[:400])
        if m: O[t] = {'q': re.sub(r'\s+', ' ', m[0]).strip() + '.', 'no': n and n[1]}
    return O
def hand(P, k2):
    D = json.load(open(H + '/chaintop.json', encoding='utf8')); O = {}; num = lambda c: float(re.sub(r'[^\d.]', '', c)) if re.search(r'\d', c) else None
    for t, z in D.items():
        f = f'{FI}/{t}.txt.gz'
        if t == '_' or not os.path.exists(f): continue
        L = gzip.open(f, 'rt', encoding='utf8', errors='replace').read().split('\n'); no = re.search(r'rcpNo=(\d{14})', L[0]); o = {'no': no and no[1], 'r': [], 'y': [], **{k: z[k] for k in ('m', 'rp') if z.get(k)}}; bad = 0
        if '2026.09' not in L[0]: continue
        if z.get('none'):
            l = next((l for l in L if z['none'] in l), None)
            if l: i = l.index(z['none']); a = max(l.rfind('다.', 0, i) + 2, 0) if '다.' in l[:i] else max(0, i - 60); O[t] = {'no': o['no'], 'none': re.sub(r'\s+', ' ', re.match(r'.*?다\.|.*', l[max(a, 0):i + 200], re.S)[0] if '다.' in l[a:i + 200] else l[a:i + 90]).strip()}
            continue
        for i, x in enumerate(z.get('r') or z['raw']):
            rx = x[1] if 'r' in z else x[4]; l = next((l for l in L if (re.match if 'r' in z else re.search)(rx, re.sub(r'\s+', ' ', l).strip())), None)
            if not l: bad = 1; break
            l = re.sub(r'\s+', ' ', l).strip()
            if 'r' in z:
                c = l.split(' | ')[1:]; g = lambda j: None if j is None or j >= len(c) else num(c[j]); a, p, y = g(x[2]), g(x[3]), g(x[4]); a = a and round(a / z['u'], 4); y = y and round(y / z['u'], 4)
            else: m = re.search(rx, l); a, p, y = x[1:4]; l = l[max(0, m.start() - 60):m.end() + 160]
            o['r'].append([x[0], a, p, l[:300]])
            if y: o['y'].append([i, y, None, l[:300]])
        if not bad: O[t] = o
    return O
def wide(L):
    """회사 이름이 가로로 놓이고 그 아래 '3개월 | 누적'이 되풀이되는 특수관계자 거래표 (미원에스씨). 칸 수가 꼭 맞을 때만, 연결(없으면 별도) 당분기 표 하나만"""
    st = [i for i, l in enumerate(L) if l.startswith('=== ')]; L = L[st[0] if st else 0:st[1] if len(st) > 1 else len(L)]; two = next((i for i, l in enumerate(L) if re.match(r'## \d+\. ?재무제표 ?주석', l)), len(L)) if any(re.match(r'## \d+\. ?연결 ?재무제표 ?주석', l) for l in L) else len(L)
    C = lambda l: [x.strip() for x in l.split('|')]
    for i in range(1, two - 2):
        p = [x for x in C(L[i]) if x]
        if len(p) < 6 or p[::2] != ['3개월'] * (len(p) // 2) or p[1::2] != ['누적'] * (len(p) // 2): continue
        N = [x for x in C(L[i - 1]) if x]; n = len(p) // 2; pre = ' '.join(L[max(0, i - 8):i])
        if len(N) != n or sum(bool(prochsay.LAW.search(x)) for x in N) < 2 or not re.search('특수 ?관계', pre) or '전분기' in pre[-900:] and pre.rfind('전분기') > pre.rfind('당분기'): continue
        u = next((U[m[1].replace(' ', '')] for l in reversed(L[max(0, i - 8):i]) for m in [re.search(r'단위 ?: ?(백만원|천 ?원|억원|원)', l)] if m), None); O, W = {}, {}
        if not u: continue
        for l in L[i + 1:i + 25]:
            if '|' not in l or re.search('전분기', l[:12]): break
            c = C(l)
            if not re.match(r'(?:원재료|재고자산|상품|제품|재화)?(?:의|및| )*(?:매 ?입|구매)', c[0]) or re.search('유형|부동산|자산의 구입|비용', c[0]) or len(c) < 2 * n + 1: continue
            v = c[-2 * n:]
            for k in range(n):
                if re.fullmatch(r'[\d,]+', v[2 * k + 1]): O[k] = O.get(k, 0) + int(v[2 * k + 1].replace(',', '')) / u; W.setdefault(k, []).append(f'{c[0]} | {N[k]} | 3개월 {v[2 * k]} | 누적 {v[2 * k + 1]}')
        return [[N[k], round(a, 2), ' // '.join(W[k])[:260]] for k, a in sorted(O.items(), key=lambda z: -z[1]) if a > 0 and not re.search('합 ?계', N[k])]
    return []
def main():
    s = open(H + '/../public/prokr.js', encoding='utf8').read(); P = json.JSONDecoder().raw_decode(s[s.index('{'):])[0]; K = P['cols'].index('rev'); q3 = P['Q'].index('2026Q3')
    key = lambda n: re.sub(r'\(주\)|㈜|주식회사|\(.*?\)|[\s.,]', '', n).lower().replace('에스케이', 'sk').replace('엘지', 'lg').replace('에이치디', 'hd'); CO = {}
    for c, v in P['co'].items(): CO[key(v[0])] = '' if key(v[0]) in CO else c
    nm, rel, say = {}, {}, {}; real = lambda w: key(w) in CO and len(key(w)) > 2 or bool(REAL.search(w))
    for f in sorted(glob.glob(H + '/../public/fact/*.js')):
        t = os.path.basename(f)[:-3]; x = open(f, encoding='utf8').read(); m = re.search(r'\]\s*=\s*\{', x); g = f'{FI}/{t}.txt.gz'
        if not m or not os.path.exists(g) or t not in P['co']: continue
        d = json.JSONDecoder().raw_decode(x[m.end() - 1:])[0]; T = d.get('top'); has = bool(any(b.get('s') for b in d.get('buy') or []) or d.get('xu') or d.get('tu'))
        if not (T and T.get('r')) and not has: continue
        text = gzip.open(g, 'rt', encoding='utf8', errors='replace').read()
        if T and T.get('r'):
            z = names(text.split('\n'), T)
            if all(MK.search(r[0]) for r in T['r']) and len(z) < len(T['r']) and not T.get('nm') and not d.get('cust') and not d.get('tc'):
                q = says(text.split('\n'), real)
                if q: say[t] = {'no': T['no'], 'q': q}
            if z: nm[t] = {'no': T['no'], 'r': [[i, n, CO.get(key(n), ''), q] for i, n, q in z]}
        if has:
            w = prochsay.spend(text, P, t).get('rel'); w2 = [] if w else wide(text.split('\n')); w = w or w2 and {'no': re.search(r'rcpNo=(\d{14})', text[:400])[1], 'r': w2}; v = P['co'][t]; R = [v[7][j][K] if 0 <= j < len(v[7]) and v[7][j] else None for j in range(q3 - 2 - v[6], q3 + 1 - v[6])]; rv = sum(R) if None not in R else 0
            z = [r for r in (w or {}).get('r', []) if r[1] >= max(10, rv * .01)]
            if z: rel[t] = {**w, 'r': z}
    json.dump({'nm': nm, 'rel': rel, 'say': say, 'note': notes(), 'top': (hd := {**(json.load(open(H + '/cust9.json')) if os.path.exists(H + '/cust9.json') else {}), **said(P), **hand(P, K)})}, open(H + '/../src/chainmore.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print('이름을 찾은 가린 고객', sum(len(z['r']) for z in nm.values()), '줄', len(nm), '곳, 특수관계자 매입', sum(len(z['r']) for z in rel.values()), '줄', len(rel), '곳, 글에 적힌 큰 고객', len(say), '곳, 손으로 읽은 큰 고객', len(hd), '곳')
if __name__ == '__main__': main()
