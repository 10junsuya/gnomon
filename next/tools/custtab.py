#!/usr/bin/env python3
"""3분기보고서 '사업의 내용'의 매출처 표에 이름이 적힌 고객 (AI 없음) → src/custtab.json   쓰기: python3 custtab.py <3분기보고서 폴더>
{종목: {no, r: [[이름, 상장사 코드, 억 원 또는 null, %, 어느 회사 표인지, 원문 줄, 회사 전체 매출에 견준 비중이면 1]]}}
주석의 '10% 고객'만 읽던 화면이 놓치던 이름 (모베이스전자의 현대자동차 35.1%, 기아 29.4%). 표 위의 글이나 머리에 매출처·고객이라고 적혀 있고, 올해 1~9월 칸이고, 이름이 상장사이거나 회사 이름 꼴인 줄만. facts 를 다시 만든 뒤에 돌린다"""
import glob, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import chainmore as CM, whose as WS  # noqa
FI = sys.argv[1] if len(sys.argv) > 1 else '/tmp/ai30/g/fil'
CAP = re.compile(r'매출 ?처|고객사? ?별|고객사|거래처 ?별|주요 ?(?:고객|거래처|납품처|판매처)|납품처|판매처'); NOT = re.compile(r'매입 ?처|매입|구매|외주|원재료|조달|수주|계약 ?(?:금액|잔)|도급 ?금액|취득 ?원가|장부 ?금액|감가 ?상각|특수 ?관계|배당|채권|미수|공사 ?명|발주|경쟁|점유율|신용 ?위험|연구|판매 ?가격|단가')
BADN = re.compile(r'^(?:기타|합 ?계|소 ?계|총 ?계|계|내수|수출|국내|해외|직수출|(?:한국|미국|중국|일본|유럽)(?![가-힣]{2})|제품|상품)|합계|소계|매출액|^\W*[A-Z]\W*(?:사|社|업체|고객)|고객 ?[A-Z\d]|기준|제 ?\d+ ?기|20\d\d|^주\)?|서비스$|제품$|부문$|사업부?$|품목|(?:용|류|품)$|(?:관급|건설|신축|보수|교체|설치|조성|정비)\S* ?공사$|계약|타워|빌딩|고객|자산|플랫폼$|스토아 상품|시설공사|알라바마')
Y1 = re.compile(r'2026|제 ?\d+ ?\(?당?\)? ?기 ?\(?(?:당 ?)?3 ?분기|당 ?(?:3 ?)?분?기|3 ?분기|누적'); Y0 = re.compile(r'20(?:1\d|2[0-5])|전 ?(?:분)?기')
num = lambda c: (lambda m: float(m[1].replace(',', '')) if m else None)(re.fullmatch(r'\(?([\d,]*\d(?:\.\d+)?)\)?', c.strip()))
pct = lambda c: (lambda m: float(m[1]) if m else None)(re.fullmatch(r'\(?(\d{1,3}(?:\.\d+)?) ?%?\)?', c.strip()))
def tables(L):
    i = 0
    while i < len(L):
        if '|' not in L[i]: i += 1; continue
        j = i
        while j < len(L) and '|' in L[j]: j += 1
        yield i, j; i = j
def read(text, CO, key, me, rev):
    st = [m.start() for m in re.finditer(r'(?m)^=== ', text)]; text = text[st[0] if st else 0:st[1] if len(st) > 1 else len(text)]; a, b = text.find('## II. '), text.find('## III. ')
    if not 0 <= a < b: return []
    L = [l.strip() for l in text[a:b].split('\n')]; out = []; cap0 = -99; sect = ''; unit = None
    for i, j in tables(L):
        pre = [l for l in L[max(0, i - 3):i] if '|' not in l]; pt = ' '.join(pre)[-170:]; hd = [[c.strip() for c in l.split('|')] for l in L[i:min(j, i + 5)]]; hd = [r for r in hd if not (len(r) <= 6 and re.search('단위|기준일', ' '.join(r)) and not re.search('매출 ?처|비율', ' '.join(r)))][:4] or hd[:1]
        ht = ' '.join(' '.join(c) for c in hd[:3] if not any(re.search(r'\d,\d{3}', x) for x in c)); m = re.search(r'단위 ?[:：]? ?(백만 ?원|천 ?원|억 ?원|원)', pt[-60:] + ' ' + ht + ' ' + ' '.join(L[i:min(j, i + 3)])[:300])
        if m: unit = CM.U[m[1].replace(' ', '')]
        elif pre: unit = None
        if j - i == 1 and '단위' in L[i]: L[i] = L[i].replace('|', ' '); continue   # 단위만 있는 줄: 다음 표의 머리
        S9 = ' '.join(l for l in L[max(0, i - 4):i])[-160:]; brand = re.search('상표|용도', ht) and not CAP.search(ht)
        if brand: continue
        if CAP.search(S9 + ' ' + ht) and not NOT.search(pt[-90:] + ht): cap0 = i
        elif not (0 < i - cap0 < 60 and len(pt) < 60 and not NOT.search(pt + ht) and re.match(r'(?:.{0,40})구 ?분 ?\| ?매출액 ?\| ?(?:비율|비중)', ' | '.join(hd[0]))): continue
        if re.search(r'3개월|연간', ht): continue
        nr = ' '.join(l[-90:] for l in L[max(0, i - 3):i] if '|' not in l) + ' ' + ' '.join(L[i:min(j, i + 2)]); lab = pt.strip()[-30:]
        if re.search(r'(?:^|[^당])전 ?(?:3 ?)?(?:분기|기|년)\s*(?:말|동기)?\s*[)\]]?\s*$', lab) or re.search(r'기준일? ?[:：]? ?\|? ?20(?:1\d|2[0-5])|\(?20(?:1\d|2[0-5])\.01\.01', nr) and '2026' not in nr: continue   # 1년 전 석 달의 표 (삼성E&A)
        if any(re.fullmatch(r'\W*전 ?(?:3 ?)?(?:분기|기|년)(?:말|동기)?\W*', z) for z in pre[-2:]): continue   # 표 위 줄이 '(전분기)' (DL이앤씨의 에쓰-오일 6,130억)
        Y = [('1' if Y1.search(c) and not re.search(r'20(?:1\d|2[0-5])', c) else '0') for r in hd[:3] for c in r if (Y1.search(c) or Y0.search(c)) and not re.search(r'\d,\d{3}', c) and '단위' not in c]
        if Y and Y[0] != '1': continue
        who = re.sub(r'^\W*[\d①-⑳가-하]*[.)]?\s*', '', next((l for l in reversed(pre) if l and '단위' not in l), ''))[-30:].strip(); who = who if 2 <= len(who) <= 18 and not re.search(r'매출|고객|거래처|현황|니다|기준', who) else ''
        HW = [(a, len(r)) for r in hd[:3] if not any(re.search(r'\d,\d{3}', x) for x in r) for a, x in enumerate(r) if len(x) < 24 and re.search(CAP.pattern + r'|거래처|매 출 처|^고객|업체명|발주처', x) and not re.search(r'비중|비율|금액|매출액', x)][:1]; gen = re.match(r'구 ?분$|회사|업체|거래|상호|기관', hd[0][0])
        if not HW and not gen: continue
        rank = bool(HW) and re.fullmatch(r'(?:No|순 ?위|순 ?번|번 ?호)\.?', hd[0][0], re.I) and not re.search('상품명|제품명|품목', ht)   # 순위를 매겨 이름을 늘어놓은 표(프럼파스트: 1 | 그린씨엠 | 6.5%)는 법인 표시가 없어도 이름이다
        for l in L[i:j]:
            c = [x.strip() for x in l.split('|')]; k = next((k for k, x in enumerate(c) if (num(x) is not None or rank and pct(x) is not None and '%' in x) and (k > 0)), None)
            if k is None or k > 4 or re.search('자산|부채|차입', l): continue
            N = [re.sub(r'\s*(?:\(\*?\d*\)|\[?주 ?\d+\)?\]?|\*+|등|외)$', '', x).strip() for x in c[:k]]; N = [x for x in N if x and x != '-' and 2 <= len(x) <= 40 and not BADN.search(x) and (key(x) in CO and len(key(x)) > 1 or CM.REAL.search(x) or rank and not re.search(r'\(수\)|^거래처|대리점|백화점|온라인|도매|소매|병원|약국|업체|직영|유통점|마트$|^\W*\d', x) and re.search(r'[가-힣]{2}|[A-Za-z]{3}', x)) and not re.search(r'[,·/]|및 ', re.sub(r'Co\., ?Ltd', '', x))]
            if len(N) != 1: continue
            n = N[0]; at = next(a for a, x in enumerate(c[:k]) if n in x); mny = int(bool(re.search(r'\s?(?:등|외)(?: ?\d+ ?개?(?:사|社|곳))?$', c[at])))
            if '' in c[at + 1:k]: continue   # 올해 칸이 비어 있고 지난해 숫자만 있는 줄 (스튜디오쏠쏠의 채널에이)
            if any(x == '-' for x in c[at + 1:k]) or len(re.findall(r'\(주\)|㈜|주식회사', n)) > 1 or n.count('(') != n.count(')'): continue   # 올해 칸이 '-'인 줄, 두 회사가 붙은 이름
            if HW and at not in (HW[0][0], HW[0][0] - (HW[0][1] - len(c))) or not HW and (at or re.fullmatch(r'[A-Z][A-Z &.]+', n) and key(n) not in CO): continue   # 매출처 칸에 있는 이름만
            v = num(c[k]); v = pct(c[k]) if v is None else v; p = None
            if '.' in c[k] and v <= 100 or '%' in c[k]: p, v = v, None
            else: p = next((pct(x) for x in c[k + 1:k + 2] if pct(x) is not None and ('%' in x or '.' in x or re.search('비율|비중|%', ht))), None)
            if v is not None and (not unit or v < 10): v = None
            a9 = round(v / unit, 2 if abs(v / unit) >= 1 else 4) if v is not None else None
            if p is None and a9 is None or p is not None and not 0 < p <= 100 or a9 is not None and rev and a9 > rev * 1.02 or key(n) == key(me): continue
            allr = int(bool(a9 and p and rev and abs(a9 / p * 100 / rev - 1) < .03)); out.append([n, CO.get(key(n), ''), a9, p, who, re.sub(r'\s+', ' ', l)[:200], allr, mny])
    S = {}
    for r in out: S.setdefault((key(r[0]), r[4]), r)
    return list(S.values())
MASK = re.compile(r'^\W*[A-Z]{1,2}\W*(?:사|社|기관|공사|업체|고객사?|은행|그룹|병원|대학교?)$|^(?:고객사?|거래처|매출처) ?[A-Z\d]$')
def masked(text, rev):
    """이름을 가린 '주요 매출처' 표('M기관 | 1,767 | 5.35'). 합계 줄이 회사의 1~9월 매출과 같고, 첫 묶음이 올해이고, 금액 ÷ 매출이 적힌 비중과 맞을 때만 (유라클)"""
    a, b = text.find('## II. '), text.find('## III. '); L = [l.strip() for l in text[a:b].split('\n')] if 0 <= a < b else []
    for i, j in tables(L):
        hd = [l for l in L[i:min(j, i + 3)] if not re.search(r'\d,\d{3}', l)]; pre = ' '.join(l for l in L[max(0, i - 3):i] if '|' not in l)
        if not hd or not CAP.search(pre[-90:] + ' '.join(hd)) or NOT.search(pre[-90:] + ' '.join(hd)): continue
        Y = [c for l in hd for c in l.split('|') if re.search(r'20\d\d|기', c) and re.search(r'\d', c)]
        if not Y or not re.search(r'2026|3 ?분기', Y[0]): continue
        R = [[c.strip() for c in l.split('|')] for l in L[i:j]]; T = next((num(r[1]) for r in R if len(r) > 2 and re.match(r'합 ?계|계$|총', r[0]) and num(r[1])), None); u = next((u for u in CM.U.values() if T and rev and abs(T / u / rev - 1) < .01), None)
        if not u: continue
        o = [[r[0], '', round(num(r[1]) / u, 2 if num(r[1]) / u >= 1 else 4), pct(r[2]), '', ' | '.join(r)[:200], 1, 0] for r in R if len(r) > 2 and MASK.match(r[0]) and num(r[1]) and pct(r[2]) and abs(num(r[1]) / T * 100 - pct(r[2])) < .06]
        if o: return o[:6]
    return []
def kin(text, names, key, pn):
    """고객 이름 가운데 최대주주(본인)와 계열회사 상세표에 든 곳 → {이름 열쇠: ['p', 지분 %] 또는 ['g']}"""
    W = {key(n) for n in names if len(key(n)) > 1}; O = {}; L = text.split('\n')
    if not W: return O
    for l in L:
        if '|' not in l: continue
        c = [x.strip() for x in l.split('|')]
        if len(c) >= 6 and re.search(r'^(?:최대 ?주주|본인|최대 ?주주 ?\(?본인\)?)', c[1]) and re.search('보통|의결권', c[2]) and key(c[0]) in W:
            p = [float(z) for z in c[3:] if re.fullmatch(r'\d{1,2}(?:\.\d+)?|100(?:\.0+)?', z)]; O.setdefault(key(c[0]), ['g'] if any(v[0] == 'p' for v in O.values()) else ['p', p[-1] if p else None])
    for i, l in enumerate(L):
        if not re.match(r'## \d+\. ?계열회사 현황\(상세\)', l): continue
        for z in L[i + 1:i + 900]:
            if z.startswith('## '): break
            c = [x.strip() for x in z.split('|')]
            if len(c) > 1 and re.fullmatch(r'\d{6}-?\d{7}|\d{3}-\d\d-\d{5}|-', c[-1]) and key(c[-2]) in W and key(c[-2]) != pn: O.setdefault(key(c[-2]), ['g'])
    return O
def fixed():
    """custkin.txt: {종목: {이름 열쇠: None(뺌) 또는 ['m', 꼬리표, 설명]}}"""
    O = {}
    for l in open(H + '/custkin.txt', encoding='utf8'):
        c = l.rstrip('\n').split('|')
        if l[0] != '#' and len(c) > 3: O.setdefault(c[0], {})[c[1]] = None if c[2] == '-' else ['m', c[3], c[4]]
    return O
def main():
    s = open(H + '/../public/prokr.js', encoding='utf8').read(); P = json.JSONDecoder().raw_decode(s[s.index('{'):])[0]; K = P['cols'].index('rev'); q3 = P['Q'].index('2026Q3')
    key = lambda n: re.sub(r'\(주\)|㈜|주식회사|\(.*?\)|[\s.,]', '', n).lower().replace('에스케이', 'sk').replace('엘지', 'lg').replace('에이치디', 'hd').replace('기아자동차', '기아').replace('현대차', '현대자동차'); CO = {}
    for c, v in P['co'].items(): CO[key(v[0])] = '' if key(v[0]) in CO else c
    O = {}; new = 0; RL = {}; FK = fixed(); CMJ = json.load(open(H + '/../src/chainmore.json', encoding='utf8'))
    for f in sorted(glob.glob(H + '/../public/fact/*.js')):
        t = os.path.basename(f)[:-3]; g = f'{FI}/{t}.txt.gz'
        if not os.path.exists(g) or t not in P['co']: continue
        text = gzip.open(g, 'rt', encoding='utf8', errors='replace').read(); v = P['co'][t]; R = [v[7][j][K] if 0 <= j < len(v[7]) and v[7][j] else None for j in range(q3 - 2 - v[6], q3 + 1 - v[6])]; z = read(text, CO, key, v[0], sum(R) if None not in R else 0)
        if not z and None not in R: z = masked(text, sum(R))
        if '2026.09' not in text[:300] or P['co'][t][4] != '12': z = []
        x = open(f, encoding='utf8').read(); d = json.JSONDecoder().raw_decode(x[re.search(r'\]\s*=\s*\{', x).end() - 1:])[0]; had = json.dumps([d.get(k) for k in ('top', 'cust', 'tc', 'kc')], ensure_ascii=False); hk = key(had)
        nm9 = [r[0] for r in (d.get('top') or {}).get('r') or (CMJ['top'].get(t) or {}).get('r') or []] + [r[1] for r in (CMJ['nm'].get(t) or {}).get('r') or []] + [r[1] for r in (d.get('top') or {}).get('nm') or []] + [c[0] for c in d.get('cust') or []] + [c[0] for c in (d.get('tc') or {}).get('r') or []] + [r[0] for r in z]; k = kin(text, nm9, key, key(v[0]))
        for n9, z9 in FK.get(t, {}).items():
            if n9 in k and z9: k[n9] = z9
            if not z9: k.pop(n9, None)
        if k: RL[t] = k
        if z and P['co'][t][3] == '연결':   # 자회사를 뺀 표에 적힌 연결 자회사는 이 회사 밖의 고객이 아니다 (하이트진로홀딩스의 하이트진로, LS의 LS전선)
            KK = WS.kin(text); z = [r for r in z if r[6] or not (lambda v: v and v[0] == 'S' and v[2] >= 4 and not v[3])(KK.get(WS.key(r[0]))) or R[0] and None not in R and r[2] and r[3] and abs(r[2] / r[3] * 100 / sum(R) - 1) < .03]
        if not z: continue
        O[t] = {'no': re.search(r'rcpNo=(\d{14})', text[:400])[1], 'r': z}; new += any(key(r[0]) not in hk for r in z)
    # 글로만 적은 주요 매출처('주요 매출처는 애터미㈜를 비롯하여', 콜마비앤에이치). 화면의 다른 자료에 그 이름이 없을 때만
    SAID = re.compile(r'주요 ?(?:매출 ?처|고객사?|거래처|판매처|납품처)(?:는|은|로는|로)[ :]*((?:당사의 )?[^.|\n]{2,70}?)(?:를|을) ?비롯[^.\n]{0,60}'); CS = json.load(open(H + '/../src/chainmore.json', encoding='utf8')); nsaid = 0
    for f in sorted(glob.glob(FI + '/*.txt.gz')):
        c = os.path.basename(f)[:-7]; x = gzip.open(f, 'rt', errors='replace').read().split('\n== ')[0]; p = H + f'/../public/fact/{c}.js'
        if '비롯' not in x: continue
        fx = open(p, encoding='utf8').read() if os.path.exists(p) else ''; hadt = re.sub(r'\s', '', fx + json.dumps(O.get(c, {}).get('r', []), ensure_ascii=False)); L = []
        for m in SAID.finditer(x):
            for n in re.split(r', | 및 |와 (?=[A-Z가-힣])', re.sub(r'^.{0,24}(?:사|업체|회사)인 ', '', m[1].strip())):
                n = re.sub(r' ?등.*$', '', n).strip(); b = re.sub(r'㈜|\(주\)|주식회사|\s', '', n)
                if re.search(r'㈜|\(주\)|주식회사', n) and 2 <= len(b) <= 20 and b not in hadt and b not in [z[2] for z in L]: L.append([n, re.sub(r'\s+', ' ', m[0]).strip()[:140], b])
        if L: O.setdefault(c, {'no': (re.search(r'rcpNo=(\d{14})', x) or ['', ''])[1], 'r': []})['s'] = [z[:2] for z in L[:4]]; nsaid += 1
    print('글로만 적은 매출처', nsaid, '곳')
    json.dump({'r': O, 'kin': RL}, open(os.environ.get('OUT', H + '/../src/custtab.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print('고객이 최대주주', sum(any(z[0] == 'p' for z in k.values()) for k in RL.values()), '곳, 같은 그룹', sum(any(z[0] == 'g' for z in k.values()) for k in RL.values()), '곳');  print('매출처 표에 이름이 있는 회사', len(O), '줄', sum(len(z['r']) for z in O.values()), '화면에 없던 이름이 있는 회사', new)
if __name__ == '__main__': main()
