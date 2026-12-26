"""3분기보고서 주석의 특수관계자 거래에서 '매입' 칸 (AI 없음). 매입처 이름을 못 읽은 회사에만 써요.
이름이 줄에 있고 매입이 칸인 표, 이름이 칸에 있고 매입이 줄인 표 둘을 읽어요. 칸 수가 머리와 꼭 맞을 때만"""
import re
from probig import unit, n_, NOW, OLD
from procost import num
GO = re.compile(r'특수 ?관계자|지배 ?기업|관계 ?기업'); BUYC = re.compile(r'^(?:(?:원재료|재고자산|상품|제품|재화|기타)(?: ?등)?(?:의|및| )? ?)?(?:매 ?입|구매)(?: ?등| ?거래| ?및 ?비용| ?비용)?(?:,? ?특수 ?관계자 ?거래)?$|^재화의 매입.{0,16}$|^매입 ?\(.{1,14}\)$')
NOTN = re.compile(r'비 ?용$|수 ?익$|주요 ?주|대표 ?이사|기계장치|합 ?계|소 ?계|^계$|^기 ?타|특수 ?관계|관계 ?기업|종속 ?기업|지배 ?기업|공동 ?기업|대규모|계열|^구 ?분|^회사|주주|임직원|개인|경영진|^\W*$|거래|매출|매입|채권|채무|그 ?밖|투자자|능력|영향력|^당|^전'); FIRM = re.compile(r'㈜|\(주\)|주식회사|[A-Za-z]{3,}|[가-힣]{2,}')
tidy = lambda s: re.sub(r'\s*\(?(?:\*|주) ?\d*[,\d]*\)?\)?$|\s*\(\*.*\)$', '', s).strip()
def read(L, cost=None):
    O = {}; i = 0
    while i < len(L):
        l = L[i]
        if '|' not in l: i += 1; continue
        a = i
        while i < len(L) and '|' in L[i]: i += 1
        pre = ' '.join(x[-120:] for x in L[max(0, a - 6):a]); head = next((x for x in reversed(L[max(0, a - 160):a]) if x.startswith('## ')), '')
        if not re.search(r'특수 ?관계', pre + head): continue
        if re.search(r'채권|채무|잔액|자금 ?거래|지급보증|담보|보상', L[a - 1][-60:]) and not re.search(r'매입', L[a - 1][-60:]): continue
        r = table(L[a:i], unit(' '.join(L[max(0, a - 2):a])[-80:]), next((x.strip() for x in reversed(L[max(0, a - 3):a]) if not re.match(r'^\W*단 ?위', x.strip())), ''))
        hd = next((re.sub(r'\s', '', x) for x in L[a:i] if any(BUYC.match(tidy(n_(y))) for y in x.split('|'))), None)
        if r == [] and hd: break   # 올해 표에 산 것이 없으면 다음 (지난해나 별도) 표를 읽지 않아요
        for n, v, q in r or []:
            if n not in O or v > O[n][0]: O[n] = (v, q)
        if r: break   # 가장 먼저 나온 (올해) 표 하나만
    R = sorted(([n, round(v, 2), q] for n, (v, q) in O.items() if v >= .5), key=lambda r: -r[1])[:8]
    if not R or cost and sum(r[1] for r in R) > cost * 1.05: return []
    return R
def table(T, u, last):
    last = re.sub(r'^\W*(?:\d+\)|[가-하]\.|①|②)?\s*', '', last)
    if OLD.search(last[:12]) and not NOW.search(last): return None
    DS = 0; H = []; C = None; N = None; out = []; names = None
    for l in T:
        t = l.strip(); u2 = unit(t); c = [n_(x) for x in l.split('|')]
        if len(c) > 3 and re.search(r'(?:기술|설명|비 ?고)$', c[-1]) and not any(num(x) for x in c): DS = len(c)   # 맨 끝이 글로 설명하는 칸
        if DS and (c[-1] == '' or num(c[-1]) is None): c = c[:-1]
        if re.match(r'^\W*(?:(?:[가-하]\.|\d+[).])\s*)?전 ?(?:3 ?)?(?:분 ?|반 ?)?기\W*(?:\||$)', t):
            if out or names: break
            return None
        if u2 and not any((num(x) or 0) > 999 for x in c):
            if C or names: break   # 단위 줄이 또 나오면 지난해 표예요
            u = u2; H = []; continue
        if re.match(r'^\W*(?:(?:[가-하]\.|\d+[).])\s*)?당 ?(?:3 ?)?(?:분 ?|반 ?)?기\W*\|?\s*$', t): H = []; continue
        V = [num(x) for x in c]; b = next((q for q in range(1, len(c)) if all(v is not None for v in V[q:]) and any(c[q:])), None)
        if b is None or not any((v or 0) for v in V[b:]) and any(re.search('[가-힣A-Za-z]', x) for x in c[1:]):
            if out: break
            H.append(c); continue
        if C is None and names is None:
            H = [[tidy(y) for y in x] for x in H]; h = [x for x in H if any(BUYC.match(y) for y in x)]
            if h:
                h = h[-1]; k = [q for q in range(len(h)) if BUYC.match(h[q])]; k = [q for q in k if not h[q].startswith('기타')] or k; sub = H[H.index(h) + 1:]
                up = ' | '.join(H[H.index(h) - 1]) if H.index(h) else ''
                if len(k) == 2 and not sub and re.search(r'당 ?(?:분|반)?기.*\|.*전 ?(?:분|반)?기', up) and len(h) % 2 == 0: C = ('col', len(h) - k[0])   # 당분기, 전분기가 나란히
                elif len(k) == 1 and sub and len([y for y in sub[-1] if y]) > len(h) - k[0] and not any(re.search(r'당 ?(?:분|반)?기|개월|누 ?적', y) for x in sub for y in x):   # 매입 아래에 원재료, 기타가 나뉜 표
                    q0 = [y for y in sub[-1] if y]; tops = [y for y in h if y and not re.search(r'구 ?분|회사|특수|관계|성격|이름|명$|내용', y)]
                    if len(tops) < 2 or len(q0) % len(tops): return None
                    w = len(q0) // len(tops); j = tops.index(h[k[0]]) * w; z = [e for e in range(j, j + w) if re.search(r'원 ?재 ?료|매 ?입|상품|재고|재화|제품', q0[e]) and not re.search(r'유형|고정 ?자산|무형|사용권|취득|매출|판매', q0[e])]
                    if len(z) != 1: return None
                    C = ('sub', len(q0) - z[0])
                elif len(k) != 1 or any(re.search(r'당 ?(?:분|반)?기|개월|누 ?적', y) for x in sub for y in x): 
                    per = sub[-1] if sub else None   # 매입 아래에 당분기, 전분기
                    q0 = [y for y in (per or []) if y]
                    tops = [y for y in h if y and not re.search(r'구 ?분|회사|특수|관계|성격|이름|명$|내용', y)]
                    if len(k) == 1 and q0 and tops and len(q0) % len(tops) == 0 and h[k[0]] in tops:
                        w = len(q0) // len(tops); g = q0[tops.index(h[k[0]]) * w:][:w]; z = [e for e, y in enumerate(g) if NOW.search(y)] or list(range(w)); z2 = [e for e in z if re.search(r'누', g[e])] or z
                        if len(z2) == 1: C = ('sub', len(q0) - (tops.index(h[k[0]]) * w + z2[0]))
                    if C is None: return None
                else: C = ('col', len(h) - k[0])
            else: names = True
        if C:
            q = len(c) - C[1]
            if q < b: continue
            v = V[q]; lab = [tidy(x) for x in c[:b] if x]
            if not lab or not v or v <= 0: continue
            nm = lab[-1]
            if NOTN.search(nm) or not FIRM.search(nm) or len(nm) > 60: continue
            out.append((nm, v, l.strip()[:260]))
        elif names:
            lab = [x for x in c[:b] if x]
            if not lab or not BUYC.match(tidy(lab[-1])): continue
            N = len(c) - b; hn = next((x for x in reversed(H) if len([y for y in x if y]) == N and not any(re.search(r'개월|누 ?적|당 ?분?기|전 ?분?기', y) for y in x)), None)
            if not hn: return None
            hn = [tidy(y) for y in hn if y]; out += [(n, v, l.strip()[:260]) for n, v in zip(hn, V[b:]) if v and v > 0 and not NOTN.search(n) and len(n) <= 60]; break
    return [(n, v * u, q) for n, v, q in out] if u else None
