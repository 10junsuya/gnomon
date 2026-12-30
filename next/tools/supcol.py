#!/usr/bin/env python3
"""원재료 표의 매입처 칸에 이름이 있는데 빈 줄을 채운다: 'CDMO 부재료 | Filter 등 | 382,326 | 머크주식회사 外' (삼성물산), '외주가공비 | 라이크라이온 주식회사 | 9,064' (그리티)
그 줄이 든 표의 머리줄에서 매입처(구입처, 공급처, 거래처…) 칸을 찾고, 줄의 그 칸에 적힌 것이 나라·결제 조건·없음 같은 말이 아니고 회사 이름의 꼴일 때만. 'A사'처럼 가린 이름은 s 가 아니라 ms 에
supfix.py 바로 뒤에 돌린다.  python3 -B tools/supcol.py <보고서 폴더> [--dry]"""
import collections, glob, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); PUB = H + '/../public'; dec = json.JSONDecoder().raw_decode; sq = lambda s: re.sub(r'\s+', '', s); cells = lambda l: [re.sub(r'\s+', ' ', z).strip() for z in l.split('|')]
LAW = r'(?:주식회사|유한회사|유한공사|㈜|\(주\)|\(유\)|\(株\))'; norm = lambda s: re.sub(rf'\s|{LAW}', '', s).lower()
HEAD = re.compile(r'(?:주요)?(?:원재료)?(?:매입처|매입선|매입거래처|구입처|구매처|공급처|공급선|공급업체|공급사|공급자|공급회사|조달처|조달원|거래처|매입업체|구매업체|외주처|구입업체|매입처명)(?:명|\(.*\))?'); NUMS = re.compile(r'[\d,.%()\-–\s△/$]*')
BAD = re.compile(r'^(?:국내 ?매입|.*별 ?상이|해외 ?업체|국내 ?업체|출판사.*|국내|수입|해외|국외|내수|수출|없음|해당 ?(?:사항)? ?없음|미해당|특이 ?사항.*|카자흐스탄|수입\(.*\)|항공기 연료|외주 ?가공비|발전자회사|지자체|PCB|Bushing|Various suppliers|Copper Recycler|Traders|(?:국내|해외|수입) ?:.*|기타.*|상동|자체.*|다수.*|현금.*|외상.*|어음.*|월말.*|선금.*|정기.*|원재료|부재료|부자재|상품|제품|외주|비고|〃|".*|직영.*|당사|본사|현지.*|여러.*|각.*|주요.*)$|업체$|경작인|Cleveland Cliffs|중개상|위판장|중매인|전지$|지배 ?회사|페인트|고철|석탄|철광석|합금|비철|생석회|원당|현물|유통 ?업체|공급사$|업체 ?다수|소매|및 ?해외|수입품|업체들|단위|기준|용$|제품$|제조$|생산|구매|매입|사용|포함|환율|개인|농가|현물|시장$|관계 ?(?:없|회사)|결제|조건|%|습니다|비공개|기재|생략|보안|비밀|특수관계|계열|단가|대리점|협력사|^(?:등|외)$')
LAND = re.compile(r'^(?:(?:국내|한국|대한민국|미국|중국|일본|독일|유럽|대만|베트남|인도(?:네시아)?|태국|호주|캐나다|브라질|프랑스|이탈리아|스위스|영국|싱가포르|말레이시아|스페인|벨기에|네덜란드|러시아|칠레|페루|필리핀|스웨덴|오스트리아|덴마크|핀란드|터키|튀르키예|이스라엘|아일랜드|노르웨이|남아공|홍콩|우크라이나|EU|USA|Japan|China|Germany|JAPAN|CHINA|KOREA|Korea|동남아|아시아|뉴질랜드|아르헨티나|멕시코|폴란드|체코|헝가리|사우디(?:아라비아)?|카타르|UAE|수입|내수) ?(?:등|외|산)?(?:[,/·ㆍ、및와과 ]+)?)+$'); MASK = re.compile(r'^(?:(?:[A-Z]{1,2}|[가나다라마바사아자차카타파하]) ?(?:사|社|업체|거래처)|(?:매입처|거래처|업체|공급사) ?[A-Z\d]{1,2}|[A-Z]|[A-Z]\*+|.*\*{2,}.*|\*+.*|[가-힣]+O{2,}|[A-Z]제약|[가-힣]{1,2}○+.*)(?: ?(?:등|외|外))?$')
TAIL = re.compile(r'\s*(?:外|(?<=[가-힣A-Za-z.)）\s])(?:등|외)(?: ?\d+ ?(?:개사?|곳|개 ?업체|사))?)\s*$')
def names(c, me):
    """칸 하나 → ([이름], 뒤에 더 있나, 가린 이름)"""
    c = re.sub(r'\((?:\*+\d*|주 ?\d+)\)|\((?:주주|해당 ?없음|국내|국외|해외)\)', '', c).strip(' ·-ㆍ'); c = re.sub(r'(?<=\(주\))(?=\(주\))|(?<=㈜)(?=㈜)', ', ', c); c = re.sub(r'^(㈜[가-힣A-Z]+|[가-힣A-Z]+㈜) (?=㈜[가-힣]|[가-힣A-Z]+㈜)', r'\1, ', c); more = bool(TAIL.search(c)); x = TAIL.sub('', c).strip()
    if not x or BAD.search(x) or LAND.match(x) or NUMS.fullmatch(x): return [], 0, ''
    P = [TAIL.sub('', p).strip(' ·-ㆍ') for p in re.split(r'\s*(?:,(?! ?(?:Ltd|LTD|Inc|INC|LLC|Co\b|CO\b|L\.|S\.|Limited|Corp))|/(?=\s*[가-힣(㈜])|、|;|\n)\s*', x)]; P = [p for p in P if p]
    if P and all(MASK.match(p) for p in P): return [], 0, x[:40]
    if any(BAD.search(p) or LAND.match(p) or MASK.match(p) or not 2 <= len(p) <= 60 or not re.search(r'[가-힣]{2}|[A-Za-z]{2}', p) or re.search(r'\d{3,}', p) for p in P): return [], 0, ''
    P = [p + ')' * (p.count('(') > p.count(')')) for p in P if norm(p) not in me]; return P, more, ''
BOOK = os.environ.get('CORPUS') or '/tmp/ai-j13/corpus/kr'
def old(t):
    p = f'{BOOK}/{t}.json.gz'
    if not os.path.exists(p): return ''
    R = json.load(gzip.open(p))['reports']; return '\n'.join(R[max(R)]['biz'].values()) if R else ''
def main(d, dry):
    s = open(PUB + '/prokr.js', encoding='utf8').read(); CO = dec(s[s.index('{'):])[0]['co']; CODE = {}; n = m = k9 = 0; S = set(); M = set()
    for t, c in CO.items(): CODE.setdefault(norm(c[0]), t)
    for f in sorted(glob.glob(PUB + '/fact/*.js')):
        t = os.path.basename(f)[:-3]; x = open(f, encoding='utf8').read(); a = x.index(']=') + 2; F, e = dec(x[a:]); Bq = (F.get('bq') or {}).get('r') or []; By = F.get('buy') or []
        if not Bq + By or not os.path.exists(f'{d}/{t}.txt.gz'): continue
        T = gzip.open(f'{d}/{t}.txt.gz', 'rt', errors='ignore').read(); cut = T.find('\n=== ', 9); W = (T if cut < 0 else T[:cut], T[cut:] if cut >= 0 else old(t)); me = {norm(CO[t][0])} if t in CO else set(); did = 0
        for B, w in ((Bq, W[0]), (By, W[1])):
            L = w.split('\n'); ix = {}
            for i, l in enumerate(L):
                if '|' in l: ix.setdefault(sq(l), []).append(i)
            def col(i):
                """i 줄이 든 표에서 매입처 칸: ('h', 머리 칸 번호, 머리 칸 수) 또는 ('r', 뒤에서 몇째)"""
                a = i; e9 = i
                while a > 0 and i - a < 40 and ('|' in L[a - 1] or len(L[a - 1]) <= 12): a -= 1
                while e9 + 1 < len(L) and e9 - i < 40 and '|' in L[e9 + 1]: e9 += 1
                if a in memo: return memo[a]
                R = [cells(L[j]) for j in range(a, e9 + 1) if '|' in L[j]]; hb = None
                for h in R:
                    k = next((k for k, z in enumerate(h) if HEAD.fullmatch(re.sub(r'\s|비고', '', z).strip('()') if re.search(r'비 ?고', z) else sq(z))), None)
                    if k is not None: memo[a] = ('h', k, len(h)); return memo[a]
                    if hb is None: hb = next(((k, len(h)) for k, z in enumerate(h) if re.fullmatch(r'비고(?:\(.*\))?|업체명?|회사명', sq(z)) and k >= len(h) - 2 and len(h) > 3), None)
                # 머리가 '비고'이거나 이름이 없는 칸: 이미 읽은 매입처가 두 줄 넘게 그 자리에 있거나, 그 칸이 거의 다 회사 이름일 때만
                own = {norm(z[0]) for b in B for z in b.get('s') or []}; P = collections.Counter(len(h) - k for h in R for k, z in enumerate(h) if any(o and len(o) > 1 and o in norm(z) for o in own)); q = P.most_common(1)
                if q and q[0][1] >= 2 and q[0][1] >= .7 * sum(P.values()): memo[a] = ('r', q[0][0], 0); return memo[a]
                if hb:
                    r9 = hb[1] - hb[0]; C = [h[-r9] for h in R if len(h) >= r9 and any(NUMS.fullmatch(z) and re.search(r'\d', z) for z in h)]; C = [c for c in C if c and not re.fullmatch(r'[-–\s]*|.*없음.*', c)]; G = [c for c in C if names(c, me)[0]]
                    if len(G) >= 2 and len(G) >= .8 * len(C) and sum(bool(re.search(LAW + r'|Ltd|Inc', c)) or any(norm(x) in CODE for x in names(c, me)[0]) for c in G) >= max(1, .3 * len(G)): memo[a] = ('r', r9, 0); return memo[a]
                memo[a] = None
            memo = {}
            for b in B:
                if isinstance(b.get('mk'), str): del b['mk']; did = 1
                if b.get('s') or b.get('own'): continue
                for i in ix.get(sq(b['q'])) or []:
                    r = cells(L[i]); z = col(i)
                    if not z: continue
                    if z[0] == 'r': c = r[-z[1]] if len(r) >= z[1] else ''
                    else:
                        k, h = z[1:]
                        if len(r) > h + 6: continue
                        c = r[k] if len(r) == h else (r[k - (h - len(r))] if k - (h - len(r)) >= 0 else '') if len(r) < h else r[k] if k <= 2 else r[k - h]   # 머리의 해 칸이 둘째 줄에서 갈라진 표: 앞쪽 칸은 앞에서, 뒤쪽 칸은 뒤에서 센다
                    if not c or sq(c) in sq(str(b.get('i') or '')) or sq(c) == sq(str(b.get('g') or '')) or sq(c) == sq(str(b.get('use') or '')): continue
                    N, more, mk = names(c, me)
                    if N:
                        b['s'] = [[p, CODE.get(norm(p), '')] for p in N]; n += 1; did = 1; S.add(t)
                        if more: b['m'] = 1
                        if dry: print('이름', t, CO.get(t, ['?'])[0], '|', b['i'], '→', N, '←', b['q'][:120])
                    elif mk:
                        b['ms'] = mk; m += 1; did = 1; M.add(t)
                        if dry: print('가림', t, mk)
                    break
        # 지난해 사업보고서에만 있는 것처럼 보이던 매입처 가운데 3분기보고서의 원재료 자리에도 이름이 있는 곳
        UN = {norm(z[0]) for b in Bq for z in b.get('s') or []}; m3 = re.search(r'\n## 3\. [^\n]*원재료.*?(?=\n## 4\.)', W[0], re.S); s3 = norm(m3[0]) if m3 else ''; F.pop('w9', None)
        if UN and s3 and (w9 := [z for z in dict.fromkeys(z[0] for b in By for z in b.get('s') or []) if norm(z) not in UN and len(norm(z)) > 1 and norm(z) in s3]): F['w9'] = w9; did = 1; k9 += 1
        if did and not dry: open(f, 'w', encoding='utf8').write(x[:a] + json.dumps(F, ensure_ascii=False, separators=(',', ':')) + x[a + e:])
    print('매입처 칸에서 새로 읽은 줄', n, len(S), '곳 | 가린 이름', m, '줄', len(M), '곳 | 지난해 매입처의 이름이 올해 보고서에도 있는 회사', k9)
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else '/tmp/qkr/all', '--dry' in sys.argv)
