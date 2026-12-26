"""분기보고서 원문의 재무제표에서 바로 읽는다(원 단위, 반올림은 쓸 때 한 번). 연결이 있으면 연결만. read(코드) → dict
fs 'c' 연결 's' 별도(연결이 없는 회사) / is3 {rev,cogs,sga,op,ni:(석 달, 1년 전 석 달)} / sep (본사만의 석 달 매출, 1년 전) / cash (바로 쓸 돈, 지난해 말) / debt / liab / eq / grow 부채에서 가장 많이 는 줄 / wc 아홉 달 동안 현금을 가장 많이 묶은 줄
noord 받아 두는 주문이 없다고 적음 / lic 기술료·로열티 매출이 큼 / part 부문 이름이 붙은 수주 표 / newsub 올해 종속기업으로 편입한 회사"""
import os, re, sys; os.environ.setdefault('FILINGS', '/tmp/ai30/g/fil'); sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from kr import read as text, num, unit

fl = lambda s: re.sub(r'\s|\(주\d+[^)]*\)|\(\*\d*\)', '', s)
def parts(L):
    st = [i for i, l in enumerate(L) if l.startswith('=== ')]; a = st[0] if st else 0; b = st[1] if len(st) > 1 else len(L); L = L[a:b]; H = [i for i, l in enumerate(L) if l.startswith('## ')] + [len(L)]
    return [(L[H[k]][3:].strip(), L[H[k] + 1:H[k + 1]]) for k in range(len(H) - 1)]
def tab(ls):
    """[(이름, [숫자들 억 원])]"""
    u = None; O = []
    for l in ls:
        if unit(l) and '|' not in l or u is None and unit(l): u = unit(l)
        z = [x.strip() for x in l.split('|')]
        if len(z) < 2 or not z[0]: continue
        O.append((fl(z[0]), [None if x in ('', '-') else num(x) for x in z[1:]]))
    u = u or 1e-8; return [(n, [None if x is None else x * u for x in v]) for n, v in O]
RE = dict(rev=r'^(매출액?및기타수익|매출액?|영업수익|수익\(매출액\)|매출|수익|매출및지분법손익|I?[.]?매출액)(\(.*\))?$', cogs=r'^매출원가$', sga=r'^(판매비와(일반)?관리비|판매비및(일반)?관리비|판매관리비)$', op=r'^영업(이익|손실|손익)(\(.*\))?$', ni=r'^(연결)?(당|분)?기?(분기)?순(이익|손실|손익)(\(.*\))?$')
def income(ls):
    T = tab(ls); O = {}; three = any('3개월' in l for l in ls[:12])
    for n, v in T:
        n = re.sub(r'^[IVXⅠ-Ⅻ\d]+[.]', '', n)
        for k, p in RE.items():
            if k in O or not re.match(p, n): continue
            w = v
            if k == 'rev' and '기타수익' in n: O['revx'] = 1
            if three and len(w) >= 4: O[k] = (w[0], w[2])
            elif not three: O[k] = (w[0], w[1] if len(w) > 1 else None)
    return O, three
CASHY = re.compile(r'^(유동|단기)?(현금및현금성자산|현금및예치금|현금및단기예금)$|^(기타)?(유동|단기)?(의)?(당기손익|기타포괄손익)[^비]*금융(자산|상품)(\(유동\))?$|^(기타)?단기금융(상품|자산)$|^단기투자(자산|증권)$|^유동(상각후원가|기타포괄)[^비]*금융자산$|^단기예금$|^금융기관예치금$|^유동금융상품$')
DEBT = re.compile(r'차입금|사채|유동성장기부채|유동성장기차입|유동화|기업어음')
def below(ls):
    """영업이익과 순이익 사이의 줄 [(이름, 석 달, 1년 전, 순이익에 준 바뀜)]. 두 해 모두 줄을 더해 순이익이 될 때만"""
    T = tab(ls); three = any('3개월' in l for l in ls[:12]); X = []; on = False; op = ni = None
    if not three: return None
    for n, v in T:
        n = re.sub(r'^[IVXⅠ-Ⅻ\d]+[.]', '', n)
        if not on:
            if re.match(RE['op'], n) and len(v) >= 4 and v[0] is not None and v[2] is not None: on = True; op = (v[0], v[2])
            continue
        if len(v) < 4: continue
        if re.match(RE['ni'], n): ni = (v[0], v[2]); break
        if re.search('차감전|계속영업|세전', n) or re.search('귀속|주당', n): continue
        X.append((n, v[0] or 0, v[2] or 0))
    if not op or not ni or None in ni: return None
    def sgn(k):       # 줄마다 순이익에 준 몫. 비용은 양수로 적기도 음수로 적기도 한다
        a = [x[1 + k] for x in X]; cost = [bool(re.search('비용|원가|손실|손상|법인세', n)) and not re.search('수익|이익|손익', re.sub(r'\(.*?\)', '', n)) or bool(re.search('법인세', n)) for n, _, _ in X]
        for f in (lambda v, c: -v if c else v, lambda v, c: v):
            y = [f(v, c) for v, c in zip(a, cost)]
            if abs(op[k] + sum(y) - ni[k]) <= max(1, .01 * abs(ni[k])): return y
        for t in range(len(a)):      # 한 줄만 부호가 다른 때
            y = [(-v if c else v) * (-1 if i == t else 1) for i, (v, c) in enumerate(zip(a, cost))]
            if abs(op[k] + sum(y) - ni[k]) <= max(.5, .003 * abs(ni[k])): return y
        return None
    a, b = sgn(0), sgn(1)
    if a is None or b is None: return None
    return [[n, x, y, x - y] for (n, _, _), x, y in zip(X, a, b)]
def balance(ls):
    T = tab(ls); O = {}; sec = ''; cash = [0, 0]; debt = [0, 0]; G = []; dn = []; cn = []; cur = {}
    for n, v in T:
        n = re.sub(r'^[IVXⅠ-Ⅻ\d]+[.]', '', n); v = (v + [None, None])[:2]
        if re.fullmatch('유동자산|유동부채|비유동자산|비유동부채|자본|부채|자산', n): sec = n
        if re.fullmatch('부채총계|부채총액|부채합계', n): O['liab'] = tuple(v)
        if re.fullmatch('자본총계|자본총액|자본합계', n): O['eq'] = tuple(v)
        if re.fullmatch('유동부채', n): O['cl'] = tuple(v)
        if re.fullmatch('유동자산', n): O['ca'] = tuple(v)
        if re.search('총계|합계|^유동부채$|^비유동부채$|^유동자산$|^비유동자산$', n): continue
        if sec == '유동자산':
            if CASHY.match(n) and not re.search('대여|파생|비유동|사용제한', n): cash = [cash[i] + (v[i] or 0) for i in (0, 1)]; cn.append(n)
            elif re.search('금융(자산|상품)|예금|예치|투자(자산|증권)', n) and not re.search('파생|리스|비유동|비금융', n) and v[0]: O['murk'] = O.get('murk', 0) + v[0]
            for k, p in (('ar', '매출채권'), ('inv', '재고자산')):
                if re.search(p, n) and k not in cur and v[0]: cur[k] = tuple(v); O[k] = tuple(v); O[k + 'n'] = n
        if sec == '유동부채' and DEBT.search(n) and not re.search('파생|비유동|매입채무', n): debt = [debt[i] + (v[i] or 0) for i in (0, 1)]; dn.append(n)
        if sec in ('유동부채', '비유동부채') and (v[0] or v[1]): G.append((n, v[0] or 0, v[1] or 0))
    if cn and '현금' in ''.join(cn): O['cash'] = tuple(cash)
    if 'cl' in O: O['debt'] = tuple(debt); O['dn'] = dn
    M = {}      # 유동과 비유동에 나뉜 같은 빚을 합친다
    for n, a, b in G:
        k = re.sub('^유동성?|^비유동|^단기|^장기|의유동성대체부분|\\(.*?\\)', '', n); k = '차입금' if re.search('차입금|장기부채', k) else '전환사채' if '전환사채' in k and '파생' not in k else '파생상품부채' if '파생' in k else '회사채' if re.search('사채', k) else '계약부채' if re.search('계약부채|선수금', k) else '매입채무' if '매입채무' in k else k
        x = M.setdefault(k, [0, 0]); x[0] += a; x[1] += b
    O['grow'] = sorted(([k, a, b] for k, (a, b) in M.items()), key=lambda x: -(x[1] - x[2]))[:3]; return O
WC = [('매출채권', r'매출채권|외상매출'), ('재고', '재고자산'), ('계약자산(일은 했지만 아직 청구하지 못한 돈)', r'계약자산|미청구공사'), ('미리 준 돈(선급금)', '선급금'), ('갚아 준 외상값(매입채무)', '매입채무'), ('미리 받은 돈이 줄어든 것(계약부채)', '계약부채|선수금|초과청구'), ('빌려주고 나눠 받는 돈(금융리스채권)', '금융리스채권')]
def drain(P, fs):
    """아홉 달 현금흐름에서 현금을 가장 많이 묶은 줄. 한 줄이 분명할 때만"""
    for t, ls in P:
        if not re.search('현금흐름', t) or (fs == 'c') != ('연결' in t): continue
        R = {}
        for n, v in tab(ls):
            if not v or v[0] is None or re.search('손상|평가|처분|이자|대체|상각|환입|비유동|장기', n): continue
            for k, p in WC:
                if re.search(p, n) and not (k == '매출채권' and '매입' in n): R.setdefault(k, {}).setdefault(n, v[0])
        X = sorted((sum(x.values()), k) for k, x in R.items() if len(x) <= 3)
        if len(R) >= 2 and X and X[0][0] < 0: return [X[0][1], -X[0][0], sum(-a for a, _ in X if a < 0)]
    return None
def buys(P):
    """올해 분기보고서의 재료 표에서 [(품목 칸들, 올해 몫 %)]. 머리의 첫 비율 칸만"""
    ls = next((ls for t, ls in P if re.search('원재료 및 생산', t)), None); O = []
    if not ls: return O
    for l in ls:
        if O and re.search('가격 ?변동|생산 ?능력|생산실적', l): break
        z = [x.strip() for x in l.split('|')]; m = [x for x in z if re.fullmatch(r'[\d.]+ ?%', x)]
        if len(z) >= 3 and m: O.append([[x for x in z if re.search('[가-힣A-Za-z]', x)], float(m[0].rstrip(' %'))])
    return O[:60]
def change(L):
    """연결대상회사의 변동내용. (새로 연결된 회사와 까닭, 설립은 뺌) 와 올해의 흡수합병 줄"""
    i = next((i for i, l in enumerate(L) if '연결대상' in l and '변동' in l and '|' not in l), None); N = []
    if i is not None:
        on = False
        for l in L[i + 1:i + 40]:
            z = [x.strip() for x in l.split('|')]
            if z[0].replace(' ', '').startswith('신규연결'): on = True; z = z[1:]
            elif z[0].replace(' ', '').startswith('연결제외') or len(z) < 2 and on: break
            if on and len(z) >= 2 and len(z[-2]) > 1 and z[-2] != '-': N.append(z[-2:])
    N = [z for z in N if not re.search('설립|분할', z[1])]; M = [l.strip()[:260] for l in L if '흡수합병' in l and re.search(r'(2026|2025) ?[년.\-/] ?(0?[1-9]|1[0-2])', l) and re.search(r'당사|지배기업|회사는', l) and not re.search(r'202[0-4] ?년[^.]{0,60}흡수합병', l)][:3]
    return N[:6], M
WORD = '광고 콘텐츠 공연 음반 온라인 매장 개봉 가입자 운임 게임 구독 유지보수 구축 광고주 수강 작품 노선 가맹'.split()
def nine(P, con):
    """현금흐름표의 1~9월 누적 [올해, 1년 전]: 영업에서 들어온 현금, 유형자산 취득"""
    ls = next((ls for t, ls in P if '현금흐름표' in t and ('연결' in t) == con and any('|' in l for l in ls)), None); O = {}
    for n, v in tab(ls or []):
        n = re.sub(r'^[IVXⅠ-Ⅻ\d]+[.]', '', n); v = (v + [None, None])[:2]
        if 'cfo9' not in O and re.match('영업활동', n) and '현금' in n and v[0] is not None: O['cfo9'] = v
        if 'capex9' not in O and re.match('유형자산의?(취득|증가)', n) and v[0] is not None: O['capex9'] = [abs(v[0]), abs(v[1] or 0)]
    return O
def read(c):
    L = text(c).split('\n'); P = parts(L); con = any(re.match(r'2-\d+\.? 연결.*재무상태표', t) or '연결' in t and '재무상태표' in t for t, _ in P); O = dict(fs='c' if con else 's')
    IS = [(t, ls) for t, ls in P if re.search('손익계산서', t) and any('|' in l for l in ls)]; me = [x for x in IS if ('연결' in x[0]) == con]; O['three'] = False
    for t, ls in me:
        r, th = income(ls)
        O['revx'] = r.pop('revx', 0) or O.get('revx', 0)
        if 'op' in r or 'rev' in r: O['is3'] = {k: list(v) for k, v in {**O.get('is3', {}), **r}.items()}; O['three'] = th
        if 'op' in r and 'below' not in O: O['below'] = below(ls)
    if con:
        for t, ls in [x for x in IS if '연결' not in x[0]]:
            r, th = income(ls); r.pop('revx', 0)
            if r.get('cogs') and r.get('rev') and th: O['sepc'] = [list(r['rev']), list(r['cogs'])]
            if r.get('rev') and th: O['sep'] = list(r['rev']); O['sepop'] = list(r.get('op') or [])
    B = next((ls for t, ls in P if '재무상태표' in t and ('연결' in t) == con and any('|' in l for l in ls)), None)
    if B: O['bs'] = balance(B)
    O['chg'], O['merge'] = change([l for t, ls in P for l in ls]); O.update(nine(P, con)); BZ = [l.strip() for t, ls in P if re.search('사업의 개요', t) for l in ls if len(l.strip()) > 30 and '|' not in l]; O['biz'] = ' '.join(BZ)[:420]
    W0 = ' '.join(l for t, ls in P if re.search('사업의 개요|주요 제품|매출 및 수주|기타 참고', t) for l in ls); O['words'] = [w for w in WORD if w in W0]; W1 = W0 + ' '.join(l for t, ls in P if '원재료 및 생산' in t for l in ls); m = re.search(r'[^.|]{0,40}(외주 ?생산|위탁 ?생산을? ?(통해|하고)|생산 ?설비[가는를]? ?(없|보유하고 있지)|공장을? ?(보유하고 있지|가지고 있지)|OEM ?방식으로 ?(생산|매입|공급받))[^.|]{0,40}', W1); O['outs'] = m[0].strip() if m else ''
    m = re.search(r'[^|]{0,60}10 ?%[^|]{0,80}(고객|거래처)[^|]{0,60}?(\d+|두|세|네) ?(개|곳|개사|개처)[^|]{0,60}', ' '.join(l for t, ls in P for l in ls if '10%' in l or '10 %' in l)); O['multi'] = m[0].strip() if m else ''
    il = next((ls for t, ls in P if '손익계산서' in t and ('연결' in t) == con and any('|' in l for l in ls)), []); O['isl'] = [l.strip()[:150] for l in il if '|' in l and re.match(r'^[IVXⅠ-Ⅻ\d. ]*(매출|영업수익|수익|판매|영업이익|영업손|금융|기타|지분|관계|법인세|중단|당기|분기|연결)', l.strip())][:16]
    top = []                          # 영업이익보다 위에 투자한 회사의 이익 몫이 들어 있나
    for n, v in tab(il):
        if re.match(RE['op'], re.sub(r'^[IVXⅠ-Ⅻ\d]+[.]', '', n)): break
        if re.search('지분법|관계기업|공동기업|투자이익', n) and v and v[0]: top.append(n)
    O['eqin'] = top; O['bsl'] = [l.strip()[:120] for t, ls in P if '재무상태표' in t and ('연결' in t) == con for l in ls if re.search('현금및현금성|차입금|사채|장기부채|단기금융|유동.*금융자산|부채총계|매출채권|재고자산|계약부채', l) and '|' in l][:14]
    fs = [l for t, ls in P for l in ls if l.count('|') >= 3 and re.search(r'\| ?(투자 ?증권업?|증권업|증권 ?중개업|금융투자업|저축은행업?|여신전문금융업|여신전문업|할부금융업?|보험업|손해보험업?|생명보험업?|대부업) ?(\||$)', l) and any(50 < float(x) <= 100 for x in re.findall(r'(\d{2,3}(?:\.\d+)?) ?%', l))]; O['finsub'] = fs[0].strip()[:120] if fs else ''
    O['price'] = any(re.search('가격 ?변동|가격 ?추이', l) for t, ls in P if re.search('주요 제품|주요 서비스|매출', t) for l in ls); O['buy'] = buys(P)
    O['wc'] = drain(P, O['fs']); S = [l for t, ls in P if '수주상황' in t or '매출 및 수주' in t for l in ls]; J = ' '.join(l for l in S if '수주' in l and '수주잔고 |' not in l)
    O['noord'] = bool(re.search(r'단납기|수주를 ?기반으로.{0,14}(않|아니)|수주(상황|잔고|내역|현황)?[^|.]{0,34}(해당 ?사항|해당)[^|.]{0,8}없|수주 ?(생산|산업|활동)[^.|]{0,16}(않|아니)|수주잔고[^.|]{0,20}없', J)); O['part'] = bool(re.search(r'\[[^\]]*(부문|사업)[^\]]*\]|(부문|사업부)\s*[:)]', ' '.join(l for l in S if '|' not in l or '[' in l)))
    tt = tab(S); q = sum(max([x for x in v if x is not None] or [0], key=abs) if False else (next((x for x in v if x is not None), 0)) for n, v in tt if re.search('기술이전|로열티|기술료|마일스톤|라이선스', n)); O['licw'] = sum(bool(re.search('기술이전|로열티|기술료|마일스톤', l)) for l in S)
    N = [l for l in P and [l for t, ls in P for l in ls] if re.search(r'종속(기업|회사)(으로|에)? ?(편입|추가|분류)|연결(범위|대상)[^.|]{0,12}(포함|편입|추가)|지배력을 ?(획득|취득)', l) and re.search(r'당기|당분기|2026년', l) and len(l) < 900]; O['newsub'] = N[0][:300] if N else ''; return O
if __name__ == '__main__':
    import json
    for c in sys.argv[1:]: print(c, json.dumps(read(c), ensure_ascii=False)[:1800])
