"""회사 상황 장부. python3 ledger.py <종목코드> ...  → ../out/<코드>.json
칸: move(평소와 다른 것) where(어디서) event(무슨 일) tie(맞물림과 어긋남) why(까닭 후보와 근거) unk(모르는 것) no(버린 연결)"""
import sys, os, json, re, statistics as st
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from tree import *
sys.path.insert(1, os.path.join(H, '..')); import prochk
import ev
LQ, PQ, YQ = '2026Q3', '2026Q2', '2025Q3'
_p = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../public/prokr.js')).read(); P = json.loads(_p[_p.index('{'):_p.rindex('}') + 1]); QS = P['Q']; C = P['cols']
won = lambda v: ('−' if v < 0 else '') + (f'{abs(v)/1e4:,.2f}조' if abs(v) >= 1e4 else f'{abs(v):,.0f}억' if abs(v) >= 10 or abs(v) < .05 else f'{abs(v):,.1f}억'); W = lambda v: won(v) + ' 원'
bat = lambda s: (ord(s[-1]) - 0xac00) % 28 if '가' <= s[-1] <= '힣' else (1 if re.search('[LMNRlmnr136780]$', s) else 0)
clean = lambda s: re.sub(r'^본사 소재지 국가$', '한국', re.sub(r'\s+', ' ', re.sub(r', 판관비|\((?:금융수익|금융원가|금융비용)\)|\s*\((?:주|\*)[^)]*\)|\(매출액\)|^(?:[ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩIVX]+|\d{1,2})\. ?', '', s)).strip())
iga = lambda s: s + ('이' if bat(re.sub(r'\W+$', '', s) or '가') else '가'); eun = lambda s: s + ('은' if bat(re.sub(r'\W+$', '', s) or '가') else '는')
FIN = re.compile('은행|보험|증권|금융|지주·투자')
def tab(c):
    if LQ[5] == '4': return taby(c)
    return tabq(c)
def taby(c):
    """네 분기를 더한 한 해 표 (잔액은 연말 값)"""
    T = tabq(c); o = {}
    for y in range(2021, 2027):
        A = [T.get(f'{y}Q{i}') for i in range(1, 5)]
        if None in A: continue
        q = {k: (None if any(a[k] is None for a in A) else sum(a[k] for a in A)) for k in ('rev', 'op', 'ni', 'cfo', 'capex', 'cogs', 'sga')}; q.update({k: A[3][k] for k in ('inv', 'ar', 'liab', 'eq', 'cash', 'debt')}); R = q['rev']; ok = R and R > 5
        q['opm'] = q['op'] / R * 100 if ok and q['op'] is not None else None; q['cr'] = q['cogs'] / R * 100 if ok and q['cogs'] is not None else None; q['sr'] = q['sga'] / R * 100 if ok and q['sga'] is not None else None; q['invd'] = q['inv'] / q['cogs'] * 365 if q['inv'] and q['cogs'] and q['cogs'] > 5 else None; q['ard'] = q['ar'] / R * 365 if ok and q['ar'] else None; o[f'{y}Q4'] = q
    return o
def tabq(c):
    r = P['co'][c]; o = {}
    for i, x in enumerate(r[7]):
        if not x: continue
        d = dict(zip(C, x)); q = {'rev': d['rev'], 'op': d['op'], 'ni': d['ni'], 'cfo': d['cfo'], 'capex': d['capex'], 'inv': d['inv'], 'ar': d['ar'], 'liab': d['liab'], 'eq': d['eq'], 'cogs': d['cogs'], 'sga': d['sga'], 'cash': d['cash']}
        R = d['rev']; ok = R and R > 5
        q['opm'] = d['op'] / R * 100 if ok and d['op'] is not None else None; q['cr'] = d['cogs'] / R * 100 if ok and d['cogs'] is not None else None; q['sr'] = d['sga'] / R * 100 if ok and d['sga'] is not None else None
        q['invd'] = d['inv'] / d['cogs'] * 91 if d['inv'] and d['cogs'] and d['cogs'] > 5 else None; q['ard'] = d['ar'] / R * 91 if ok and d['ar'] else None
        q['debt'] = d['liab'] / d['eq'] * 100 if d['eq'] and d['eq'] > 0 and d['liab'] is not None else None; o[QS[r[6] + i]] = q
    return o
BACK = lambda q, n: (lambda k: f'{k // 4}Q{k % 4 + 1}')(int(q[:4]) * 4 + int(q[5]) - 1 - n)
import math
def chg(T, k, q):
    """1년 전과 달라진 폭. 금액은 비율(로그), 비율과 날수는 차이"""
    a, b = T.get(q, {}).get(k), T.get(BACK(q, 4), {}).get(k)
    if a is None or b is None: return None
    if k in ('rev', 'capex', 'inv', 'ar', 'cogs', 'sga', 'cash'): return math.log(a / b) if a > 0 and b > 0 else None
    if k in ('op', 'ni', 'cfo'): s = [abs(T[x]['rev'] or T[x]['op'] or 0) for x in (q, BACK(q, 4)) if x in T]; z = max(s + [1]); return (a - b) / z
    return a - b
ALL = {}
def odd(c, k, q=None, T=None):
    """자기 흐름: 지난 1년 차들의 가운데 값과 벗어남. 업종: 같은 분기 같은 업종의 가운데 값을 뺀 것"""
    q = q or LQ; T = T or ALL.setdefault(c, tab(c)); x = chg(T, k, q)
    if x is None: return None
    h = [v for v in (chg(T, k, BACK(q, i)) for i in range(1, 16)) if v is not None]
    if len(h) < 6:
        return {'x': x, 'med': 0, 'z': None, 'pz': 0, 'n': len(h), 'pn': 0, 'rank': None}
    m = st.mean(h[:12]); sd = st.pstdev(h[:12]); key = (P['co'][c][2], k, q)   # 점이 열둘뿐이라 가운데 값과 MAD 보다 평균과 표준편차가 나았어요 (시험 3)
    if key not in PEER: PEER[key] = [v for v in (chg(ALL.setdefault(d, tab(d)), k, q) for d in P['co'] if P['co'][d][2] == key[0]) if v is not None]
    pe = PEER[key]; fl = {'rev': .03, 'inv': .05, 'ar': .05, 'capex': .3, 'op': .01, 'ni': .01, 'cfo': .03}.get(k, 1.); z = (x - m) / max(sd, fl); rank = sum(v < x for v in pe) / len(pe) if len(pe) >= 8 else None
    return {'x': x, 'med': m, 'z': z, 'pz': z, 'n': len(h[:12]), 'pn': len(pe), 'rank': rank}
PEER = {}
NAME = {'rev': '매출', 'op': '영업이익', 'opm': '영업이익률', 'ni': '순이익', 'cr': '매출원가율', 'sr': '판관비율', 'inv': '재고자산', 'invd': '재고 일수', 'ar': '매출채권', 'ard': '매출채권 일수', 'cfo': '영업현금흐름', 'capex': '설비투자', 'debt': '부채비율'}
CAT = [('파생상품과 확정계약', r'파생|확정계약|통화선도|위험회피|스왑|선물거래|통화옵션'), ('환율', r'외환차|외화환산|외환거래|외화거래|외환이익|외환손실|외화관련|외화자산|외화평가|순외환|해외사업환산|환율변동|환산(?:이익|손실|손익)'), ('이자', r'이자(?:수익|비용)'), ('자산을 다시 매긴 값', r'(?<!대)손상(?!각)|평가(?:이익|손실|손익)|RSU'), ('판 자산의 이익과 손실', r'처분|매각|제거'), ('지분법', r'지분법|관계.*기업')]
ONE = re.compile(r'(?<!대)손상(?!각)|처분|평가손실|환입|소송|충당부채|폐기|위약|과징금|벌과금|해지|보상|해고|퇴직위로|합의|재해|확정계약|잡손실|잡이익')
CAUSE = re.compile(r'(?:으)?로 인(?:해|한|하여)|에 따(?:라|른)|영향|효과|힘입어|때문|덕분|기인|(?:확대|증가|감소|상승|하락|호조|개선|부진|둔화|강화|인상|인하)(?: 등)?(?:으)?로 ')
DIR = re.compile(r'(상승|증가|확대|급증|급등|성장|올랐|늘어|개선)|(하락|감소|축소|급감|급락|줄어|악화)')
GEN = re.compile(r'^(?:기타|금융|영업외|순금융)+(?:영업외)?(?:수익|이익|비용|손실|원가|손익)$'); SUMS = tuple(k for k, _ in CAT if k != '지분법')   # 합이 '이익 − 손실'인 갈래
TAUT = lambda k: bool(re.search('순이익|순손익|순손실|차감전|계속영업|지배기업|총포괄', k.split('가운데')[-1]))   # 순이익을 순이익으로 푸는 줄은 답이 아니라서 뺀다
ON = {'글로 확인', '숫자로 확인', '계정으로 확인', '회사 말'}   # 켠 종류. 나머지는 '같은 때 난 일'(near)로 가고 까닭이라 부르지 않는다. 시험: s.md
OWN = [('rev', r'매출액|매출은|매출이|매출도|영업수익|여객 ?수익|화물 ?수익|보험수익|(?<!금융)(?<!평가)(?<!처분)수익은'), ('op', r'(?<!일반)(?<!기타)(?<!보험)영업이익(?!률)|(?<!기타)(?<!일반)영업손익')]
def sent(L, secs, a, b):
    """사업의 내용에서 (1) 회사가 제 실적이 움직인 까닭을 적은 문장, (2) 파는 값, (3) 사 오는 값. 앞일, 위험 설명, 시장 이야기는 빼요"""
    out = []; NOW = re.compile(NOWT); BAD = re.compile(r'전망|예상|예정|계획(?!대로)|할 수 있|될 수|가능성|목표|경우|노출되|바랍니다|추진하고|기대|것으로 보')
    OLD = re.compile(r'2025년(?:은|에는|도)? ?(?:2024|전년)|직전인|24년' if LQ[5] == '3' else r'2024년(?:은|에는|도)? ?(?:2023|전년)|직전인|23년|2026년')
    MK = re.compile(r'협회|시장 ?(?:규모|수요|점유|은|이|의)|방송시장|산업수요|한국 ?전체|업계|글로벌 [가-힣A-Z ]{0,14}(?:수요|판매|시장)|세계|경제|GDP|조선소|국내외|PMI|물가|수출실적|외국인')
    for i in range(a, b):
        s = L[i]
        if len(s) < 25 or s.count('|') > 6 or s.startswith('##'): continue
        sc = next((n for z, n in reversed(secs) if z < i + 1), ''); head = s.split(' | ')[0] if ' | ' in s and len(s.split(' | ')[0]) < 20 else ''
        for x in re.split(r'(?<=[다음함임])\.\s*|(?<=[함음승락가소락대화용\)])\s*- (?=[가-힣\d])|※|\s\| |(?=\(\d\) ?[가-힣])', s):
            x = re.sub(r'^(?:\(?[가-하\d]{1,2}[.)] ?)+', '', x.strip(' -|·'))
            if not 20 <= len(x) <= 420 or not NOW.search(x) or BAD.search(x + ' ' + head): continue
            hit = 0
            for k, p in OWN:   # 제 실적 + 방향 + 까닭 말
                m = re.search(p, x)
                if not m or MK.search(x[:m.start()][-60:]) or OLD.search(x) or re.search('적자|손실', x): continue
                if re.search('순이익|순손익|차감전|SGD|USD|십억원', x[:m.start()] + x[m.end():m.end() + 60]) and not re.search('영업이익|영업손익|매출', x[m.start():m.end()]) or re.search('순이익|순손익|차감전|매출총이익', x[:m.start()]) or re.match('.{0,40}(?:힘입어|따라|인해|으로) (?:매출총이익|비이자이익|당기순이익)', x[m.end():]) or re.match(r'(?:이|의|은)? ?(?:증가|감소|확대|축소|개선|하락|상승|증대) ?(?:등)?(?:으?로|에 따|에 힘|영향|및)', x[m.end():]): continue   # 그 낱말이 까닭 쪽에 있는 문장
                ds = [d for d in DIR.finditer(x) if d.start() > m.start() and re.match(r'\s?(?:하였|했|하며|하고|하여|한|된|되|시현|을 |세|함|$)', x[d.end():])]   # 풀이말로 쓰인 방향만
                if not ds or ds[0].start() - m.start() > 110: continue
                c = CAUSE.search(x[:ds[0].end() + 12]) or re.search('이는|기인|때문', x[ds[0].end():])   # 까닭은 그 풀이말 앞이나 '이는 …' 뒤
                if not c or not re.search(r'당사|당분기|당기|연결|부문|사업|법인|\d ?(?:억|조|백만)', x): continue
                am = max([float(z[1].replace(',', '')) * 1e4 + float((z[2] or '0').replace(',', '')) for z in re.finditer(r'(\d[\d,]*(?:\.\d+)?) ?조 ?(?:(\d[\d,]*) ?억)?', x)] + [float(z[1].replace(',', '')) for z in re.finditer(r'(?<!조 )(?<![\d,.])(\d[\d,]*(?:\.\d+)?) ?억', x)] + [0])
                pc = re.search(r'([\d.]+) ?%', x[m.start():ds[0].start() + 6]); out.append({'k': k, 'self': 1, 'g': 1 if ds[0][1] else -1, 'pc': float(pc[1]) if pc else None, 'l': i + 1, 't': x, 'h': head, 'sec': sc, 'am': am, 'seg': 1 if re.search(r'(?:부문|사업부|사업|자회사|㈜|\(주\)|종속회사)(?:은|는|의|이)? ?[^,.]{0,60}$', x[:m.start()]) and not re.search(r'연결 ?(?:기준 ?)?$|(?:으로|따라|힘입어|인해|영향에|에도|등으로) ?(?:\d{4}년 ?)?(?:당기 ?|연결 ?)?$', x[:m.start()]) else 0, 'whole': 1 if re.search(r'연결 ?(?:회사의? ?|실체의? ?)?(?:기준 ?)?(?:\d{4}년 ?)?(?:의 ?)?$', x[:m.start()]) else 0, 'ams': [float(z[1].replace(',', '')) * 1e4 + float((z[2] or '0').replace(',', '')) for z in re.finditer(r'(\d[\d,]*(?:\.\d+)?) ?조 ?(?:(\d[\d,]*) ?억)?', x)] + [float(z[1].replace(',', '')) for z in re.finditer(r'(?<!조 )(?<!조)(?<![\d,.])(\d[\d,]*(?:\.\d+)?) ?억', x)] + [float(z[1].replace(',', '')) * (.01 if z[2][0] == '백' else 10) for z in re.finditer(r'(\d[\d,]*(?:\.\d+)?) ?(백만 ?원|십억 ?원)', x)], 'lv': [float((z[1] or '0').replace(',', '')) * 1e4 + float((z[2] or '0').replace(',', '')) for z in re.finditer(r'(?:(\d[\d,]*(?:\.\d+)?) ?조 ?)?(?:(\d[\d,]*(?:\.\d+)?) ?억)? ?원?을? ?(?:기록|달성|시현|실현|이며|입니다)', x) if z[1] or z[2]], 'usd': 1 if re.search('달러|USD|SGD|유로|엔을|위안', x[m.start():]) else 0}); hit = 1
            if hit or MK.search(x) or OLD.search(x): continue
            pr = re.search(r'평균 ?판매 ?가격|평균 ?판매 ?단가|판매 ?가격|판매 ?단가|제품 ?가격|평균 ?단가|(?:LME|LBMA)[^가-힣]{0,12}?(?: 평균)?|가격\((?:LME|LBMA)\)', x); mt = re.search(r'원재료|원부자재|원자재|매입 ?(?:단가|가격)|구매 ?단가|스크랩|고철|유가|항공유|제련수수료|정광', x)
            m = mt if ('원재료' in sc or mt and not pr) else pr
            if not m or (m is pr and ('원재료' in sc or re.search('운임', x))) or (m is mt and '원재료' not in sc): continue
            ds = [d for d in DIR.finditer(x) if 0 <= d.start() - m.start() <= 95]
            ds = [d for d in ds if re.match(r'\s?(?:하였|했|하며|하고|되|함|세|한 |하$|$)', x[d.end():])] or ds   # 문장의 풀이말: '하락 및 … 상승하였' 이면 상승
            if not ds or re.search(r'재고', x[m.start():ds[0].start()]): continue
            pc = re.search(r'([\d.]+) ?%', x[max(m.start(), ds[0].start() - 26):ds[0].start() + 16]); yo = bool(re.search(r'전년|전기 ?대비|1년 전', x)); 
            if not yo: continue
            out.append({'k': 'mat' if m is mt else 'price', 'self': 0, 'g': 1 if ds[0][1] else -1, 'pc': float(pc[1]) if pc else None, 'l': i + 1, 't': x, 'h': head, 'sec': sc, 'lme': 'LME' in x or 'LBMA' in x})
    return out
def combos(L, tabs, secs):
    """사업결합 주석: 취득한 날, 상대, 넘겨받은 재고와 채권. 같은 지배 아래의 합병은 빼요"""
    out = []; S = [(a, s) for a, s in secs if '사업결합' in s and '(연결)' in s]
    for a, s in S:
        b = next((x for x, _ in secs if x > a), len(L)); tx = ' '.join(L[a:b])
        if '동일지배' in tx: out.append({'n': '', 'd': '', 'same': 1, 'l': a + 2, 'q': L[a + 2][:240]}); continue
        r = next((i for i in range(a, b) if L[i].startswith(('취득일 |', '기준일자 |'))), None)
        if r is not None:
            ds = [ev.dt(x) for x in L[r].split('|')[1:]]; nr = next((i for i in range(a, b) if L[i].startswith(('피취득자에 대한 명칭', '피취득자의 명칭'))), None); ns = [x.strip() for x in L[nr].split('|')[1:]] if nr else next(([y.strip() for y in L[i].split('|') if y.strip()] for i in range(r - 1, a, -1) if L[i].startswith('|') and '단위' not in L[i] and len([y for y in L[i].split('|') if y.strip()]) == len([d for d in ds if d])), [''] * len(ds))
            for j, d in enumerate(ds):
                if not d: continue
                o = {'n': ns[j] if j < len(ns) else '', 'd': d, 'l': r + 1, 'q': L[r][:240], 'it': {}}
                u = next((UNIT.get(re.sub(r'\s', '', m[1])) for i in range(a, b) for m in [re.search(r'\(단위 ?: ?([^)]+)\)', L[i])] if m), 1e-5)
                for i in range(a, b):
                    c = [x.strip() for x in L[i].split('|')]; v = [num(x) if x else None for x in c[-len(ds):]] if len(c) > len(ds) else []
                    lab = c[len(c) - len(ds) - 1] if v else ''
                    for key, p in (('inv', '재고자산'), ('ar', '매출채권'), ('gw', '영업권'), ('pay', '이전대가 합계|총 ?이전대가'), ('rev', '취득일 이후.*(?:수익|매출)')):
                        if re.search(p, lab) and v[j] and key not in o['it']: o['it'][key] = [v[j] * u, i + 1]
                out.append(o)
        else:
            for m in re.finditer(r'(20\d\d)년 ?(\d{1,2})월 ?(\d{1,2})일에 (.{2,60}?)[을를] ?취득', tx):
                i = next(i for i in range(a, b) if m[0] in L[i]); o = {'n': m[4].strip(), 'd': f'{m[1]}{int(m[2]):02d}{int(m[3]):02d}', 'l': i + 1, 'q': m[0], 'it': {}}
                for k in range(a, b):
                    c = [x.strip() for x in L[k].split('|')]; v = next((num(x) for x in c if num(x)), None)
                    if v and len(c) > 1:
                        for key, p in (('ar', '^매출채권'), ('inv', '^재고자산'), ('gw', '영업권$'), ('pay', '^총 ?이전대가')):
                            if re.search(p, c[0]) and key not in o['it']: o['it'][key] = [v * 1e-5, k + 1]
                out.append(o) if not any(z['d'] == o['d'] for z in out) else 0
    for z in out: z['n'] = '' if re.search(r'사업결합.{0,4}합계', z['n']) else z['n']   # 표의 합계 칸은 회사 이름이 아니에요
    N = [z for z in out if not z.get('same')]
    for j, z in enumerate(N):
        a = next((a for a, s in reversed(S) if a <= z['l']), 0); b = next((x for x, _ in secs if x > a), len(L)); z['biz'] = prochk.bizbuy(z['n'], L[a:b], j, len({y['n'] for y in N}) == 1)   # 회사를 산 것과 사업만 넘겨받은 것
    seen = set(); return [z for z in out if not ((z['n'], z['d']) in seen or seen.add((z['n'], z['d'])))]
def told(x, k):
    """그 숫자의 까닭이 문장 안에 있는가. '이로 인해'만 있거나, 매출의 까닭 뒤에 영업이익 숫자만 붙은 문장은 받지 않아요"""
    c = lambda s: bool(CAUSE.search(re.sub(r'이로 인(?:해|하여)|이에 따(?:라|른)|이러한 결과로?', '', s))) or bool(re.search(r'주요인|기인|덕', s))
    a, b = re.search(r'(?:매출(?:액)?|영업수익)[은이도]', x), re.search(r'영업이익[은이도]', x)
    if not a or not b: return c(x)
    if a.start() < b.start(): head, one, two = x[:a.start()], x[a.start():b.start()], x[b.start():]; return c(head) or c(one if k == 'rev' else two) or k == 'op' and bool(re.search('비용|원가|관리비|[가-힣]비 ', one)) and c(one)
    head, two, one = x[:b.start()], x[b.start():a.start()], x[a.start():]; return c(head) or c(one if k == 'rev' else two)
def twins(L, a, b):
    """'이번 A(전분기: B)' 꼴 문장. 재고 평가 환입, 손상처럼 표에 없는 숫자가 여기 있어요"""
    out = []; p = re.compile(r'([가-힣A-Za-z·\s]{3,60}?)\s*([\d,]+)\s?(천원|백만원|억원)\s?\((?:전분기|전기)\s?:\s?([\d,]+)\s?(천원|백만원|억원)?\)')
    for i in range(a, b):
        for m in p.finditer(L[i]):
            u = UNIT[m[3]]; x, y = num(m[2]) * u, num(m[4]) * UNIT[m[5] or m[3]]
            if abs(x - y) >= 1: out.append({'n': re.sub(r'^.*?(?:은|는|의|한|중|및) (?=\S+ ?\S*$)', '', m[1].strip())[-34:].strip(), 'x': x, 'y': y, 'l': i + 1, 'q': m[0]})
    return out

def shown(nd, i):
    """표에 적힌 뜻 그대로의 값: 비용을 괄호로 적은 회사는 부호를 돌려요"""
    v = nd.v[i]; return None if v is None else -v if nd.sign > 0 and re.search(r'비용|원가|손실(?!충당)|판매비|관리비', nd.name) and '손익' not in nd.name and '이익' not in nd.name else v
def leafs(line):
    """손익 한 줄을 가장 잘게 나눈 주석 줄로 (석 달 자료만). 못 나누면 그 줄 하나"""
    ax = next((a for a in line.ax if a.per == '3' and a.how == '줄'), None)
    if not ax: return [(line, line)] if not line.kids else [z for k in line.kids for z in leafs(k)]
    out = []
    for c in ax.kids:
        a2 = next((a for a in c.ax if a.per == '3' and a.how == '줄'), None); out += [(z, line) for z in a2.kids] if a2 else [(c, line)]
    return out
def find(nd, pat):
    if re.search(pat, clean(nd.name).replace(' ', '')): return nd
    for k in nd.kids:
        r = find(k, pat)
        if r: return r
def plain(t):
    """'0억 원으로 바뀌어', 회계 표의 붙여 쓴 이름을 읽히는 말로"""
    t = re.sub(r'(?:세후 ?)?중단(?:된)? ?영업(?:부문)?(?: ?(?:당기|분기)?순)?(?:이익|손익|손실)(?:\((?:손실|이익|손익)\))?', '접은 사업의 손익', t); Z = r'(?<![\d.,])0억 원'
    t = re.sub(rf'^(.+?)[은는] ((?:이익 |손실 )?[−\d.,조억]+ 원)에서 (?:이익 |손실 )?{Z}으로 바뀌어', lambda m: f'{eun(m[1])} 1년 전 {m[2]}이었는데 이번에는 거의 없어', t)
    t = re.sub(rf'^(.+?)[은는] (?:이익 |손실 )?{Z}에서 ((?:이익 |손실 )?[−\d.,조억]+ 원)으로 바뀌어', lambda m: f'{eun(m[1])} 1년 전에는 거의 없었는데 이번에 {m[2]}이 되어', t)
    t = re.sub(rf'1년 전 ((?:이익|손실) [\d.,조억]+ 원)에서 이번 (?:이익|손실) {Z}으로 바뀌어', r'1년 전 \1이었는데 이번에는 거의 없어', t)
    t = re.sub(rf'^(.+?) {Z}의 속을 나눈 표를 분기보고서 주석에서 찾지 못했어요\. 1년 전에는 (.+?)이었어요\.', lambda m: f'{eun(m[1])} 이번에는 거의 없고 1년 전에는 {m[2]}이었어요. 그 속을 나눈 표는 분기보고서 주석에서 찾지 못했어요.', t)
    return re.sub(rf'→ {Z}', '→ 거의 없음', re.sub(rf'{Z} →', '거의 없음 →', t))
def fair(a, nd):
    """부문으로 나눈 줄을 말해도 되는가. 한 부문이 거의 전부(90% 위)면 아무것도 설명하지 못하고, 부문 합이 회사 전체보다 크면 부문끼리 판 것이 든 숫자라 전체와 견줘 읽을 수 없어요"""
    i = 0 if a.per == '3' else 2; v = [z.v[i] for z in a.kids if not re.search('제거|조정', z.name) and z.v[i] is not None]; t = sum(abs(x) for x in v); T = nd.v[i] if len(nd.v) > i else None
    return bool(t) and max(map(abs, v)) < .9 * t and (T is None or sum(v) <= max(T * 1.02, T + 1) or T <= 0)
def cols(line, kids, nd, j):
    """원문 줄의 칸마다 붙일 이름. 그 줄의 숫자와 이 부문의 숫자가 같을 때만 이름을 붙여요"""
    c = [num(x) if x.strip() else None for x in line.split('|')[1:]]; V = [(clean(z.name), z.v[j]) for z in kids if len(z.v) > j and z.v[j] is not None] + ([('회사 전체', nd.v[j])] if len(nd.v) > j and nd.v[j] is not None else [])
    best = max(((u, sum(any(x is not None and abs(x * u - v) <= max(.006, abs(v) * 1e-6) for _, v in V) for x in c)) for u in (1e-8, 1e-5, 1e-2, 1)), key=lambda z: z[1])[0]
    return [next((n for n, v in V if x is not None and v and abs(x * best - v) <= max(.006, abs(v) * 1e-6)), '') for x in c]
def period(year=None):
    """석 달(분기보고서) 또는 한 해(사업보고서). 사건의 때도 같이 바꿔요"""
    global LQ, YQ, PW, P1W, SAME, NOWT
    if year: LQ, YQ, PW, P1W, SAME = f'{year}Q4', f'{year - 1}Q4', '한 해', '한 해', '1년 전 한 해'; ev.QS, ev.QE, ev.YS, ev.YE, ev.OLD = f'{year}0101', f'{year}1231', f'{year - 1}0101', f'{year - 1}1231', f'{year}0101'; NOWT = rf'{year}년|당기|전년|전기 ?대비|전년보다'
    else: LQ, YQ, PW, P1W, SAME = '2026Q3', '2025Q3', '이번 석 달', '석 달', '1년 전 석 달'; ev.QS, ev.QE, ev.YS, ev.YE, ev.OLD = '20260701', '20260930', '20250701', '20250930', '20250701'; NOWT = r'2026년(?! ?(?:4분기|연간|상반기|1분기|2분기|1~6월))|당분기|3분기|당기|1~9월|9월 ?말|전년 ?(?:동기|동 ?기간|대비|도|의)|전년보다|전기 ?대비'
    ALL.clear(); PEER.clear()
period_year = None
class B:
    def __init__(s, c, path=None, year=None):
        s.yr = year; period(year)
        s.c = c; s.path = path; s.L, s.tabs, s.secs, s.u, s.IS, s.K, s.root, s.co, s.prs = load(c, s.path)
        m = re.match(r'=== (.+?) \| 접수 (\d+) \| (\S+)', s.L[0]); s.no = m[3].split('=')[1]; s.r = P['co'][c]; s.nm = s.r[0]; s.ind = s.r[2]; s.fin = bool(FIN.search(s.ind)); s.S = []; s.id = 0
        s.J = {'v': 1, 'per': '한 해' if s.yr else '석 달', 'code': c, 'name': s.nm, 'ind': s.ind, 'q': LQ, 'cmp': YQ, 'fs': '연결' if any('연결' in n and n.startswith('2-') for _, n in s.secs) else '별도', 'doc': {'R': {'no': s.no, 't': m[1], 'd': m[2]}}, 'move': [], 'where': [], 'event': [], 'tie': [], 'why': [], 'near': [], 'unk': [], 'no': []}
    def sec(s, l): return next((n for a, n in reversed(s.secs) if a < l), '')
    def src(s, l, doc='R', q=None): return {'doc': doc, 'l': l, 'sec': re.sub(r'\s*\(연결\)', '', s.sec(l)) if doc == 'R' else '', 'q': (q if q is not None else s.L[l - 1]).strip()[:300]}
    def add(s, box, **o):
        s.id += 1; o = {**o, **({'say': plain(o['say'])} if o.get('say') else {})}; o = {'id': f'{box[0]}{s.id}', **{a: b for a, b in o.items() if b not in (None, [], '')}}; s.J[box].append(o); return o
    def moves(s):
        T = dict(ALL.setdefault(s.c, tab(s.c))); T[LQ], T[YQ] = dict(T.get(LQ, {})), dict(T.get(YQ, {})); s.T = T; q, y = T[LQ], T[YQ]; R = []; old = dict(y); s.redo = []
        # 회사가 1년 전 숫자를 고쳐 적었으면(다시 셈함, 접은 사업을 뺌) 고친 숫자로 견줘요
        for k, p in (('rev', '^(?:매출(?:액)?(?:(?: ?및 ?| ?과 ?)기타 ?(?:영업 ?)?수익)?|영업수익|수익(?:\\(매출액\\))?)$'), ('cogs', '^매출원가$'), ('op', '^영업이익|^영업손'), ('ni', '^(?:분기|당기|연결|반기)*순(?:이익|손익|손실)')):
            r = next((x for x in (s.IS if k != 'ni' else s.IS[::-1]) if re.search(p, clean(x['n']).replace(' ', '')) and x['p3'] is not None and x['c3'] is not None), None)
            if not r: continue
            for d_, c_ in ((q, 'c3'), (y, 'p3')):
                v = r[c_] * s.u * (-1 if k == 'cogs' and r[c_] < 0 else 1)
                if d_.get(k) is None or abs(v - d_[k]) > .05:
                    if d_ is y and old.get(k) is not None and abs(v - old[k]) > max(5, abs(old[k]) * .01): s.redo.append((k, old[k], v, r['l']))
                    d_[k] = v
        for d_ in (q, y):
            if s.redo and d_.get('rev') and d_['rev'] > 5:
                if d_.get('op') is not None: d_['opm'] = d_['op'] / d_['rev'] * 100
                if d_.get('cogs') is not None: d_['cr'] = d_['cogs'] / d_['rev'] * 100
                if d_.get('ar'): d_['ard'] = d_['ar'] / d_['rev'] * 91
                if d_.get('inv') and d_.get('cogs') and d_['cogs'] > 5: d_['invd'] = d_['inv'] / d_['cogs'] * 91
        ks = ('op', 'ni') if s.fin else ('rev', 'op', 'opm', 'ni', 'cr', 'cfo', 'capex', 'debt') if len(s.redo) > 1 else ('rev', 'op', 'opm', 'ni', 'cr', 'sr', 'invd', 'ard', 'cfo', 'capex', 'debt', 'inv', 'ar')
        for k in ks:
            if k == 'invd' and (q.get('invd') or 0) > 900: continue
            o = odd(s.c, k, T=T); 
            if o is None: continue
            R.append((k, o))
        s.J['head'] = {k: [round(q[k], 2), round(y[k], 2)] for k in ('rev', 'op', 'ni') if q.get(k) is not None and y.get(k) is not None and not (k == 'rev' and s.fin)}   # 이번, 1년 전(고쳐 적은 값이 있으면 그것)
        s.od = dict(R); top = sorted(R, key=lambda x: -abs(x[1]['pz'])); fam = {'opm': 'op', 'cr': 'op', 'sr': 'op', 'invd': 'inv', 'ard': 'ar'}; seen = set(); n = 0
        for k, o in top:
            f = fam.get(k, k)
            if f in seen or n >= 5: continue
            if abs(o['z'] or 0) < 1.3 and k not in ('op', 'ni', 'rev'): continue
            seen.add(f); n += 1; pct = k in ('opm', 'cr', 'sr', 'debt'); u = '%' if pct else '일' if k in ('invd', 'ard') else '억'
            v, w = q[k], y[k]; f1 = lambda v: f'{v:,.1f}%'.replace('-', '−') if pct else f'{v:,.0f}일' if u == '일' else W(v)
            pe = o['rank']; big = abs(o['z'] or 0) >= 2; w_ = '' if o['z'] is None else '평소 1년 사이에 움직이던 폭보다 크게' if big else '평소 움직이던 폭의 끝쯤으로' if abs(o['z'] or 0) >= 1.3 else '평소 움직이던 폭 안에서'
            pt = '' if pe is None else f" 같은 업종 {o['pn']}곳 가운데 {'많이 늘어난' if pe > .5 else '많이 줄어든'} 쪽에서 {max(1, round((1 - pe if pe > .5 else pe) * 100))}% 안이에요." if (pe > .85 or pe < .15) else f" 같은 업종 {o['pn']}곳의 가운데쯤이에요." if .35 < pe < .65 else ''
            pt = pt.replace('많이 늘어난', '많이 늘거나 오른').replace('많이 줄어든', '많이 줄거나 내린')
            if k in ('rev', 'inv', 'ar') and o['med'] * o['x'] < 0 and abs(o['med']) > .08: w_ = f"그동안 1년마다 보통 {abs(math.exp(o['med']) - 1) * 100:.0f}% {'늘던' if o['med'] > 0 else '줄던'} 것과 달리"
            r = next((x for x in s.IS[::-1 if k == 'ni' else 1] if x['c3'] is not None and x['p3'] is not None and abs(x['c3'] * s.u - v) <= max(1, abs(v) * 2e-3) and abs(x['p3'] * s.u - w) <= max(1, abs(w) * 2e-3)), None) if k in ('rev', 'op', 'ni') else None
            s.add('move', k=k, t=NAME[k], cur=round(v, 2), prev=round(w, 2), u=u, z=None if o['z'] is None else round(o['z'], 1), n=o['n'], rank=None if pe is None else round(pe, 2), odd=2 if big else 1 if abs(o['z'] or 0) >= 1.3 else 0, say=f"{eun(NAME[k])} 1년 전 {f1(w)}에서 {f1(v)}{'으로' if u == '억' else '로'} {w_ + ' ' if w_ else ''}{'늘었' if v > w else '줄었'}어요.".replace('률은', '률은').replace('늘었어요', '올랐어요' if pct else '늘었어요').replace('줄었어요', '내렸어요' if pct else '줄었어요') + pt, src=[s.src(r['l'])] if r else [{'doc': 'F', 'q': f"{NAME[k]} {LQ} {f1(v)}, {YQ} {f1(w)}"}])
        for k, o_, v, l in s.redo:
            if k != 'cogs': s.add('move', k=k, t='고쳐 적은 1년 전 숫자', cur=round(v, 1), prev=o_, u='억', odd=2, say=f"회사가 1년 전 {NAME[k]}{'을' if bat(NAME[k]) else '를'} {W(o_)}에서 {W(v)}으로 고쳐 적었어요. 이 장부는 고친 숫자로 견줘요." + (f" 고친 숫자로 견주면 {abs(s.T[LQ][k] / v - 1) * 100:.1f}% {'늘었' if s.T[LQ][k] > v else '줄었'}어요." if v > 0 and (s.T.get(LQ, {}).get(k) or 0) > 0 else ''), src=[s.src(l), {'doc': 'F', 'q': f'그때 보고서: {NAME[k]} {YQ} {o_:,.1f}억 원'}])
    def cats(s):
        """순이익까지의 길에 있는 줄을 갈래로 모아요: 영업이익, 환율, 파생, 이자, 다시 매긴 값, 세금 … 합은 순이익 변화와 같아요"""
        s.op = find(s.root, r'^영업이익|^영업손'); s.pre = find(s.root, '차감전|세전'); G = {}
        def put(k, d, cur, prev, line, leaf): g = G.setdefault(k, {'d': 0, 'cur': 0, 'prev': 0, 'it': []}); g['d'] += d; g['cur'] += cur; g['prev'] += prev; g['it'].append((d, leaf, line))
        def walk(nd):
            if nd is s.op: put('영업이익', nd.d(0), nd.v[0], nd.v[1], nd, nd); return
            if nd.kids and not nd.ax: [walk(k) for k in nd.kids]; return
            if nd.kids and not any(a.per == '3' and a.how == '줄' for a in nd.ax): [walk(k) for k in nd.kids]; return
            if nd.d(0) is None: return
            for z, line in leafs(nd):
                n = clean(z.name); k = '세금' if '법인세' in nd.name and '차감' not in nd.name else next((k for k, p in CAT if re.search(p, n.replace(' ', ''))), None) or (clean(nd.name) if z is line else f'{clean(nd.name)} 가운데 {n}'); d = z.d(0)
                put(k, d, z.sign * (z.v[0] or 0), z.sign * (z.v[1] or 0), line, z)
        walk(s.root); s.G = G; s.tot = s.root.d(0)
        # 속을 못 나눈 '기타수익' 같은 큰 줄이 남아 있으면 외환차익 같은 반대쪽이 그 안에 들어 있을 수 있어요. 그때는 갈래의 합을 말하지 않아요
        rest = [t for g in G.values() for t in g['it'] if t[1] is t[2] and GEN.search(re.sub(r'\([^)]*\)', '', clean(t[1].name)).replace(' ', ''))]; amt = sum(abs(v or 0) for t in rest for v in t[1].v[:2])
        s.half = {k: rest for k, g in G.items() if k in SUMS and amt >= .15 * abs(g['d'])}
        s.bal = abs(sum(g['d'] for g in G.values()) - (s.tot or 0)) <= max(2, abs(s.tot or 0) * .003)
    def hint(s, nd):
        """속을 안 나눈 줄: 현금흐름 주석의 1~9월 조정 항목 가운데 크게 달라진 것을 실마리로만"""
        out = {}; bad = '수익|이익|환입' if re.search('비용|손실|원가', nd.name) else '비용|손실|차손|손상'
        for x in s.cfx():
            if re.search(bad + '|취득', x[9]) or not re.search('환산|손상|평가|처분|충당|파생|재해|폐기', x[9]): continue
            d = abs(x[0]) - abs(x[1])
            if abs(d) >= .15 * abs(nd.d(0) or 0) and abs(d) > 5: out[clean(x[9])] = (d, x[0], x[1])
        T_ = sorted(out.items(), key=lambda z: -abs(z[1][0]))[:3]
        return ' 다만 1~9월 현금흐름 주석에는 ' + ', '.join(f"{re.sub(' ?(?:에 대한)? ?조정$', '', n)} {W(abs(b))} → {W(abs(a))}" for n, (d, a, b) in T_) + '이 적혀 있어요.' if T_ else ''
    def cfx(s):
        out = []
        for t, q in s.prs:
            if t.unit and re.search('현금흐름|영업(?:활동|으로부터|에서)|현금창출|창출', t.sec) and not t.per.endswith('말'):
                Q = {}
                for n, v, k, p in rows(q): Q.setdefault(n, v)
                out += [(v[-1] * t.unit, (Q.get(n) or [0])[-1] * t.unit if (Q.get(n) or [0])[-1] is not None else 0, 0, 0, 0, 0, 0, 0, 0, n) for n, v, k, p in rows(t) if v[-1] is not None]
        return out
    def calc(s, *its):
        """묶음마다 [[이름, 이번, 1년 전, 부호, 이번 줄, 1년 전 줄], …]"""
        return [[[clean(z.name), round(z.v[0] or 0, 2), round(z.v[1] or 0, 2), z.sign, z.src[1], (z.src[2] if z.src[0] == 'NT' and len(z.src) > 2 else z.src[1])] for _, z, *_ in it] for it in its]
    def leafsrc(s, z, line):
        out = [s.src(z.src[1])] if z.src[0] == 'NT' and z.src[1] else [s.src(line.src[1])]
        if z.src[0] == 'NT' and len(z.src) > 2 and z.src[2]: out.append(s.src(z.src[2]))
        return out
    def where(s):
        tot = s.tot; base = max(abs(tot or 0), abs(s.op.d(0) or 0) if s.op else 0, 1); 
        for k, g in sorted(s.G.items(), key=lambda x: -abs(x[1]['d'])):
            if abs(g['d']) < .1 * base or len(s.J['where']) >= 6: continue
            if TAUT(k) and '중단영업' not in k.split('가운데')[-1]: s.taut = 1; continue
            if k in s.half:
                z, line = max(g['it'], key=lambda x: abs(x[0]))[1:]; ln = ', '.join(dict.fromkeys(clean(t[1].name) for t in s.half[k]))
                if k in ('자산을 다시 매긴 값', '판 자산의 이익과 손실') and abs(z.d(0)) >= .1 * base: g = {'d': z.d(0), 'cur': z.sign * (z.v[0] or 0), 'prev': z.sign * (z.v[1] or 0), 'it': [(z.d(0), z, line)]}; k = clean(z.name)
                else: s.add('unk', of='ni', t='half', say=f"{eun({'환율': '환율에서 생긴 이익과 손실', '이자': '이자로 받고 낸 돈'}.get(k, k))} 순이익에 얼마나 닿았는지 말하지 못해요. {ln}의 속을 나눈 표를 읽지 못해 한쪽만 알기 때문이에요.", need='보고서 주석에서 나머지 줄을 볼 것', src=[z for t in sorted(g['it'], key=lambda x: -abs(x[0]))[:2] for z in s.leafsrc(t[1], t[2])]); continue
            it = sorted(g['it'], key=lambda x: -abs(x[0]))[:4]; d = g['d']
            net = len(g['it']) > 1; name = {'환율': '환율에서 생긴 이익과 손실', '이자': '이자로 받고 낸 돈', '판 자산의 이익과 손실': '자산을 팔아 생긴 이익과 손실', '지분법': '관계회사에서 가져온 이익'}.get(k, re.sub('^.*(?:차감전|순이익|순손익)\\S* 가운데 ', '', k))
            f = lambda v: ('이익 ' if v >= 0 else '손실 ') + W(abs(v)); tail = f"{'순이익을' if k != '영업이익' else '순이익을'} {W(abs(d))} {'늘렸' if d > 0 else '줄였'}어요"
            say = f"{eun(name)} {W(g['prev'])}에서 {W(g['cur'])}{'이' if True else ''} 되어 {tail}." if k == '영업이익' else f"{eun('법인세')} {W(-g['prev'])}에서 {W(-g['cur'])}이 되어 {tail}." if k == '세금' else (f"{eun(name)} 모두 더하면 1년 전 {f(g['prev'])}에서 이번 {f(g['cur'])}{'으로' if True else ''} 바뀌어 {tail}." if net else f"{eun(name)} 1년 전 {f(g['prev'])}에서 이번 {f(g['cur'])}으로 바뀌어 {tail}." if k in ('환율', '이자', '지분법') + SUMS else f"{eun(name)} {W(shown(it[0][1], 1) or 0)}에서 {W(shown(it[0][1], 0) or 0)}으로 바뀌어 {tail}.")
            x = s.add('where', of='ni', k=k, cur=round(g['cur'], 2), prev=round(g['prev'], 2), d=round(d, 1), per='석달', chk=['합계 맞음'] if s.bal else ['합계 일부'], say=say, calc=s.calc(g['it']), src=[z for t in it for z in s.leafsrc(t[1], t[2])][:6])
            only = [t for t in g['it'] if t[1] is t[2] and t[1] is not s.op and k not in ('세금',)]
            if only and abs(only[0][0]) >= .15 * base and k != '영업이익': s.add('unk', of='ni', t='split', say=f"{clean(only[0][1].name)} {W(shown(only[0][1], 0) or 0)}의 속을 나눈 표를 분기보고서 주석에서 찾지 못했어요. 1년 전에는 {W(shown(only[0][1], 1) or 0)}이었어요." + s.hint(only[0][1]), need='회사에 물어볼 것', src=[s.src(only[0][1].src[1])])
        if getattr(s, 'taut', 0): s.add('unk', of='ni', t='split', say='영업이익과 순이익 사이에서 어느 줄이 움직였는지 이 보고서의 표로는 풀지 못했어요.', need='손익계산서 원문을 볼 것', src=[s.src(s.root.src[1])])
        # 영업이익: 비용의 성격, 부문
        op = s.op; dop = op.d(0) if op else None
        if op and dop is not None:
            rev = find(s.root, r'^매출(?:액)?(?:(?: ?및 ?| ?과 ?)기타 ?(?:영업 ?)?수익)?$|^영업수익$|^수익(?:\(매출액\))?$'); s.rev = rev
            if rev and s.co:
                ax = s.co.ax[0]; K = sorted(ax.kids, key=lambda z: -abs(z.d(0) or 0)); dc = s.co.d(0); dr = rev.d(0)
                if dr is not None and ax.per == '3':
                    use = [z for z in K if abs(z.d(0)) >= .15 * max(abs(dc), abs(dop))][:3]
                    if use: s.add('where', of='op', k='비용의 성격', d=round(dc, 1), per='석달', chk=['합계 맞음'], say=f"매출은 {W(abs(dr))} {'늘고' if dr > 0 else '줄고'} 영업비용은 {W(abs(dc))} {'늘었' if dc < 0 else '줄었'}어요. 비용에서 가장 크게 움직인 것은 " + ', '.join(f"{clean(z.name)}({'+' if z.d(0) < 0 else '−'}{W(abs(z.d(0)))})" for z in use) + '예요.', it=[[clean(z.name), round(z.v[0], 1), round(z.v[1], 1)] for z in use], src=[s.src(rev.src[1])] + [s.src(l) for z in use for l in z.src[1:] if l] + [s.src(l) for l in s.co.of], calc=[[[clean(r['n']), round(abs(r['c3']) * s.u, 2), round(abs(r['p3']) * s.u, 2), 1, r['l'], r['l']] for r in s.IS if r['l'] in s.co.of]])
            elif rev:
                for z in (k for k in s.op.kids): pass
            for nd, lab in ((rev, 'rev'), (op, 'op')):
                if not nd: continue
                C_ = [a for a in nd.ax if a.how == '칸'] + [a for k in nd.ax for z in k.kids if lab == 'rev' or re.match('(?:계속)?영업(?:이익|손익|손실)', clean(z.name).replace(' ', '')) for a in z.ax if a.how == '칸'] + [a for a in nd.ax if a.how == '줄' and len(a.kids) > 1]
                C_ = [a for a in C_ if not re.search('이전하는 재화|기간에 걸쳐|고객과의 계약|기타 원천', ' '.join(z.name for z in a.kids)) and not any(re.search(r'^(?:영업비용|영업수익|수익|비용|매출액|매출원가|비이자수익|총매출액|영업손익)$|외부고객|\(비용\)|비용$|관련손익', clean(z.name)) for z in a.kids)]; C1 = [a for a in C_ if not all(re.search('제품|상품|용역', z.name) and '부문' not in z.name for z in a.kids if abs(z.d(0 if a.per == '3' else 2) or 0) > 1)]; C_ = C1 or C_; C_.sort(key=lambda a: (a.per != '3', a.how != '칸'))
                if not C_: 
                    if lab == 'rev' and not s.fin: s.add('unk', of='rev', t='seg', say='매출을 부문이나 지역으로 나눠 1년 전과 견줄 수 있는 표를 찾지 못했어요.', src=[s.src(nd.src[1])])
                    continue
                a = next((a for a in C_ if fair(a, nd)), None)
                if not a: continue
                i = 0 if a.per == '3' else 2; K = sorted((z for z in a.kids if not re.search('제거|조정', z.name)), key=lambda z: -abs(z.d(i) or 0)); td = a.d(i); use = [z for z in K if abs(z.d(i) or 0) >= .2 * max(abs(td or 0), abs(K[0].d(i) or 0))][:3]
                if not use: continue
                per = '석 달' if i == 0 else '1~9월'; w = {'rev': '매출', 'op': '영업이익'}[lab]; 
                up = [z for z in use if z.d(i) > 0]; dn = [z for z in use if z.d(i) < 0]; fm = lambda Z: ', '.join(f"{clean(z.name)} {W(z.v[i + 1])} → {W(z.v[i])}" for z in Z)
                x = s.add('where', of=lab, k='부문', d=round(td, 1), per='석달' if i == 0 else '누적', chk=['두 숫자 같음', '합계 맞음'], say=(f"석 달 {w}{'을' if bat(w) else '를'} 나눠 보면 " if i == 0 else f"석 달이 아니라 1~9월을 모두 더한 {w}{'을' if bat(w) else '를'} 나눠 보면 ") + '. '.join(t for t in ((f"늘어난 곳은 {fm(up)}" if up else ''), (f"줄어든 곳은 {fm(dn)}" if dn else '')) if t) + '이에요.', it=[[clean(z.name), round(z.v[i], 2), round(z.v[i + 1], 2)] for z in K[:8]], src=[{**s.src(use[0].src[j + 1]), 'c': cols(s.L[use[0].src[j + 1] - 1], a.kids, nd, i + j)} for j in ((0, 1) if use[0].src[2] else (0,))])
                s.S.append((lab, i, use, x))
                q3 = nd.d(0)
                if i == 2 and q3 is not None and td * q3 < 0 and abs(q3) > .05 * abs(nd.v[1] or 1): s.add('unk', of=lab, t='q3seg', say=f"이번 석 달 {eun(w)} {W(abs(q3))} {'늘었' if q3 > 0 else '줄었'}는데 1~9월은 {W(abs(td))} {'늘었' if td > 0 else '줄었'}어요. 부문 표는 1~9월 것만 있어서, 석 달 사이에 어느 부문이 방향을 바꿨는지 이 보고서만으로는 몰라요.", need='반기보고서의 1~6월 부문 숫자를 빼면 알 수 있어요', src=[s.src(nd.src[1]), s.src(use[0].src[1])])
                elif i == 2 and lab == 'op': pass
    def cash(s, u, R):
        """가진 돈과 1년 안에 갚을 빌린 돈 (유동자산과 유동부채 안의 줄만)"""
        if s.fin: return
        nm_ = lambda x: re.sub(r'^\W*(?:(?:[IVX]+|\d+|[가-하]|[ⅠⅡⅢⅣⅤ])[.)])?|\s|\(주[^)]*\)', '', x[0]); val = lambda x, i: (lambda v: v[i] if len(v) > i else None)([z for z in x[1] if z is not None])
        def block(w):
            """'유동자산'(또는 '유동부채') 합계와 값이 맞는 줄 묶음. 합계가 앞에 오는 표와 뒤에 오는 표가 있어 둘 다 맞춰 봐요"""
            t = next((i for i, x in enumerate(R) if re.fullmatch(f'(?:총)?유동{w}(?:합계|총계)?', nm_(x)) and val(x, 0)), None)
            if t is None: return []
            for step in (1, -1):
                acc, out, i = 0, [], t + step
                while 0 <= i < len(R) and len(out) < 40:
                    acc += val(R[i], 0) or 0; out.append(R[i]); i += step
                    if abs(acc - val(R[t], 0)) <= max(2, 1e-7 * abs(acc)) and len(out) > 1: return out[::step]
            return []
        A_, L_ = block('자산'), block('부채')
        C = [x for x in A_ if re.match('현금|단기|기타금융자산|기타유동금융|유동금융|기타단기금융|유동당기손익|당기손익|상각후원가|유동상각후', nm_(x)) and val(x, 0)]
        D = [x for x in L_ if re.search('차입|사채|단기금융부채', nm_(x)) and not re.search('리스|매입|파생', nm_(x)) and (val(x, 0) or val(x, 1))]
        if not C or not D or not nm_(C[0]).startswith('현금'): return
        c0, d0, d1 = sum(val(x, 0) for x in C) * u, sum(val(x, 0) for x in D) * u, sum(val(x, 1) or 0 for x in D) * u
        if d0 > 30 and c0 < .5 * d0: s.add('tie', k='clash', of='liq', say=f"현금과 단기 금융자산은 {W(c0)}인데 1년 안에 갚을 차입금과 사채는 {W(d0)}이에요. 작년 말에는 {W(d1)}이었어요.", calc=[[[clean(x[0])[:30], round(val(x, 0) * u, 2), round((val(x, 1) or 0) * u, 2), 1, x[2], x[2]] for x in w] for w in (D, C)], src=[s.src(x[2]) for x in D[:3] + C[:3]])
    def cust(s):
        """매출의 10%가 넘는 고객. 비중이 적혀 있거나 3개월과 누적이 나뉜 표만 읽어요"""
        if s.fin: return
        a = next((x for x, n in s.secs if n.startswith('III.')), 0); b = next((x for x, n in s.secs if re.match(r'4\. ?재무제표', n) and x > a), len(s.L)); rv = getattr(s, 'rev', None); best = None
        for i in range(a, b):
            if not (re.search(r'10 ?% ?(?:이상|초과|를)|100분의 ?10', s.L[i]) and '고객' in s.L[i] or '주요 고객에 대한 공시' in s.L[i]) or re.search('없습니다|아닙니다|존재하지 않', s.L[i]): continue
            W_ = s.L[i + 1:i + 14]; u_ = next((k for k, w in enumerate(W_) if '단위' in w), None)
            if any('누적' in w.replace(' ', '') for w in W_[:5]):   # 회사 | 3개월 | 누적 | …
                h = next(k for k, w in enumerate(W_) if '누적' in w.replace(' ', '')); col = [c.strip().replace(' ', '') for c in W_[h].split('|')]; mu = re.search('백만원|천원|원', W_[u_] if u_ is not None else ''); un = {'백만원': .01, '천원': 1e-5, '원': 1e-8}[mu[0]] if mu else None
                for k in range(h + 1, len(W_)):
                    c = [z.strip() for z in W_[k].split('|')]
                    if len(c) < 3 or W_[k].startswith('##'): break
                    v = [num(z) for z in c[1:]]; n = c[0]
                    if re.search('합 ?계|^계$|총|외부고객으로부터', n) or v[0] is None or not n: continue
                    j = next((q for q, z in enumerate(col) if z == '누적' or '누적' in z), 1); j = j if len(col) == len(v) else j - 1
                    if un and rv and rv.v[2] and j < len(v) and v[j]: p = v[j] * un / rv.v[2]; best = max(best or (0,), (p, n, i + 1 + k + 1, v[j] * un))
            else:
                q = next((k for k, w in enumerate(W_) if re.search('수익에 대한 비율|^비율|^비중|매출비중', w)), None); e = next((k for k, w in enumerate(W_) if w.startswith('전분기') or w.startswith('전기')), 99)
                if q is not None and q < e:
                    v = [num(z.strip().rstrip('%')) for z in W_[q].split('|')[1:]]; nn = [z.strip() for z in W_[q - 2].split('|')[1:]]
                    for z, n in zip(v, nn):
                        if z and n and not re.search('합계|고객$', n): best = max(best or (0,), (z if z <= 1 else z / 100, n, i + 1 + q + 1, None))
        if best and not re.search(r'^(?:주요 ?)?(?:고객|거래처|매출처|외부고객)?사?\s*[\(]?[A-Z0-9]{1,2}[\)]?\s*(?:사|고객|社|회사|업체)?$|㈜|\(주\)|주식회사|Inc|Ltd|LTD|CORP|Corp|전자$|반도체$', best[1]): best = None
        if best and .3 <= best[0] <= 1: s.add('tie', k='note', of='rev', say=f"{'1~9월 ' if best[3] else ''}매출의 {best[0] * 100:.0f}%가 한 고객({best[1][:30]})에서 나왔어요.{'' if best[3] else ' 보고서에 적힌 비율이에요.'}" if not s.yr else f"한 해 매출의 {best[0] * 100:.0f}%가 한 고객({best[1][:30]})에서 나왔어요.", src=[s.src(best[2])] + ([s.src(rv.src[1])] if best[3] else []))
    def bs(s):
        """재고와 외상: 작년 말과 견준 속"""
        r = stmt(s.L, s.secs, r'^2-1\. 연결 재무상태표') or stmt(s.L, s.secs, r'^4-1\. 재무상태표')
        s.bal2 = {}
        if not r: return
        u, H, R, ln = r; prs = [(t, q) for t, q in s.prs if t.per.endswith('말')]
        s.cash(u, R)
        for k, p in (('inv', '^재고자산'), ('ar', '^매출채권')):
            x = next((x for x in R if re.search(p, clean(x[0]).replace(' ', '')) and len([v for v in x[1] if v is not None]) >= 2), None)
            if not x: continue
            v = [z for z in x[1] if z is not None]; z = {'n': x[0], 'l': x[2], 'c3': None, 'p3': None, 'c9': v[0], 'p9': v[1]}; h = link([z], u, prs); nd = N(clean(x[0]), V(z, u), 1, ('IS', x[2])); s.bal2[k] = nd
            if h: notes(nd, h)
            if nd.ax and k in s.od and abs(s.od[k]['z'] or 0) >= 1.5 or nd.ax and s.od.get(k + 'd') and abs(s.od[k + 'd']['z'] or 0) >= 2:
                a = nd.ax[0]; K = sorted((c for c in a.kids if clean(c.name) and not re.search('충당|취득원가|총장부|손상차손누계|평가 ?전', c.name) and not (abs((c.v[2] or 0) - nd.v[2]) < .02 * nd.v[2] and abs((c.v[3] or 0) - nd.v[3]) < .02 * nd.v[3])), key=lambda c: -abs(c.d(2) or 0))[:3]
                K = [c for c in K if abs(c.d(2) or 0) >= .15 * abs(K[0].d(2) or 0)]
                if K and abs(K[0].d(2)) > max(.02 * nd.v[2], .4 * abs(nd.d(2) or 0)): s.add('where', of=k, k='속', d=round(nd.d(2), 1), per='작년 말보다', chk=['두 숫자 같음', '합계 맞음'], say=f"{eun('매출채권과 기타채권' if k == 'ar' and re.search('기타', x[0]) else NAME[k])} 작년 말 {W(nd.v[3])}에서 {W(nd.v[2])}{'이' if True else ''} 됐어요. 크게 움직인 것은 " + ', '.join(f"{clean(c.name)} {W(c.v[3])} → {W(c.v[2])}" for c in K) + '이에요.', it=[[clean(c.name), round(c.v[2], 1), round(c.v[3], 1)] for c in K], src=[s.src(x[2])] + [s.src(c.src[1]) for c in K if c.src[1]])
    def fincat(s):
        """은행과 보험의 영업이익: 외환과 파생은 여러 줄에 흩어져 있으니 모아서, 나머지는 표의 큰 줄로"""
        op = s.op; G = {}
        if not op: return
        def big(nd):
            for k in nd.kids:
                if (isH(k.name) or k.name.replace(' ', '') in ('보험손익', '투자손익')) and k.kids: big(k)
                else: G.setdefault(clean(k.name), []).append((k.d(0) or 0, k, k))
        big(op); FX = {}
        for name, v in list(G.items()):
            for d, k, _ in v:
                for z, line in leafs(k):
                    n = clean(z.name).replace(' ', ''); c = next((c for c, p in CAT[:2] if re.search(p, n)), None)
                    if c and abs(z.d(0) or 0) > 1: FX.setdefault(c, []).append((z.d(0), z, line, name))
        td = op.d(0) or 0; it = sorted(((sum(x[0] for x in v), n, v) for n, v in G.items()), key=lambda x: -abs(x[0])); base = max(abs(td), .05 * abs(op.v[0] or 0))
        for d, n, v in [x for x in it if abs(x[0]) >= .15 * base][:6]:
            k = v[0][1]; sub = sorted((z for z, l in leafs(k) if z is not k), key=lambda z: -abs(z.d(0) or 0))[:2]; a, b = (W(k.v[1]), W(k.v[0])) if k.sign < 0 else (W(k.sign * k.v[1]), W(k.sign * k.v[0]))   # 비용은 원문에 적힌 그대로(늘면 +). 뒤집어 적으면 '비용이 −1,251억'이 된다 (코리안리)
            s.add('where', of='op', k=n, d=round(d, 1), cur=round(k.sign * k.v[0], 1), prev=round(k.sign * k.v[1], 1), per='석달', chk=['등식'], say=f"{eun(n)} {a}에서 {b}으로 바뀌어 영업이익을 {W(abs(d))} {'늘렸' if d > 0 else '줄였'}어요.", src=[s.src(k.src[1])] + [s.src(z.src[1]) for z in sub if z.src[0] == 'NT' and z.src[1]])
        if len(FX) > 1:
            tot = {c: sum(x[0] for x in v) for c, v in FX.items()}; inn = {x[3] for v in FX.values() for x in v}; gross = sum(abs(x[0]) for v in FX.values() for x in v)
            if gross > base and not any(z is l and re.search('^기타', clean(z.name)) and abs(z.d(0) or 0) > .15 * gross for v in G.values() for _, k, _ in v for z, l in leafs(k)):
                net = sum(tot.values()); a = ', '.join(f"{c}에서 {sg(t)}" for c, t in tot.items())
                s.add('tie', k='fit' if abs(net) < .5 * gross else 'note', of='op', say=f"외환과 파생상품은 {len(inn)}개 줄에 나뉘어 적혀 있어요. 모으면 {a}, 합쳐서 {sg(net)}이에요. 한 줄만 보면 영업이익이 크게 움직인 것처럼 보여요.", calc=s.calc(*FX.values()), src=[s.src(x[1].src[1]) for v in FX.values() for x in sorted(v, key=lambda x: -abs(x[0]))[:3] if x[1].src[1]])
    def ties(s):
        q, y = s.T.get(LQ, {}), s.T.get(YQ, {}); g = lambda k: (q[k] / y[k] - 1) * 100 if q.get(k) and y.get(k) and y[k] > 0 and q[k] > 0 else None; F = lambda *k: [{'doc': 'F', 'q': f"{NAME.get(x) or {'cogs': '매출원가'}.get(x, x)} {LQ} {q[x]:,.1f}억 원, {YQ} {y[x]:,.1f}억 원"} for x in k]; mv = lambda v: '늘었' if v > 0 else '줄었'; mk = lambda v: '늘고' if v > 0 else '줄고'
        G = sorted(((k, v) for k, v in s.G.items() if k != '영업이익' and not (TAUT(k) and '중단영업' not in k)), key=lambda x: -abs(x[1]['d'])); od = s.op.d(0) if s.op else None; tot = s.tot or 0
        if od is not None and od * tot < 0 and abs(od) > 5:
            S = [x for x in G if x[1]['d'] * tot > 0][:2]; S = [x for x in S if abs(x[1]['d']) >= .15 * abs(S[0][1]['d'])]
            if S and not any(k in s.half for k, _ in G[:3]) and abs(od) >= .03 * abs(s.op.v[1] or 1) and abs(tot) >= .03 * abs(s.root.v[1] or 1): s.add('tie', k='clash', of='ni', say=f"영업이익은 {W(abs(od))} {mv(od)}는데 순이익은 {W(abs(tot))} {mv(tot)}어요. 방향을 바꾼 것은 " + ', '.join(f"{k}({sg(v['d'])})" for k, v in S) + '이에요.', calc=s.calc(*[v['it'] for _, v in S]), src=[s.src(s.op.src[1]), s.src(s.root.src[1])])
        a, b = s.G.get('환율'), s.G.get('파생상품과 확정계약'); top = lambda it, n=2: [s.src(z.src[1]) for _, z, _ in sorted(it, key=lambda x: -abs(x[0]))[:n] if z.src[1]]
        if a and b and not s.half.keys() & {'환율', '파생상품과 확정계약'} and a['d'] * b['d'] < 0 and min(abs(a['d']), abs(b['d'])) > .1 * max(abs(tot), abs(od or 0), 1): s.add('tie', k='fit', of='ni', say=f"환율({sg(a['d'])})과 파생상품({sg(b['d'])})이 반대로 움직여 서로 지웠어요. 둘을 합치면 {sg(a['d'] + b['d'])}이에요.", calc=s.calc(a['it'], b['it']), src=top(a['it']) + top(b['it']))
        if b:
            fc = [t for t in b['it'] if '확정계약' in t[1].name]; dv = [t for t in b['it'] if '확정계약' not in t[1].name]; f1, d1 = sum(t[0] for t in fc), sum(t[0] for t in dv)
            if '파생상품과 확정계약' not in s.half and f1 * d1 < 0 and min(abs(f1), abs(d1)) > .1 * max(abs(tot), 1): s.add('tie', k='fit', of='ni', say=f"환율을 묶어 둔 파생상품({sg(d1)})과 그 짝인 확정계약 평가({sg(f1)})가 반대로 움직였어요. 한쪽만 보면 큰 이익이나 손실처럼 보여요.", calc=s.calc(dv, fc), src=top(fc, 1) + top(dv, 1))
        if s.fin: return
        gr, gi, ga, gc = g('rev'), g('inv'), g('ar'), g('cogs')
        if s.co and s.co.ax and s.co.ax[0].per == '3' and gr is not None:
            m = next((z for z in s.co.ax[0].kids if MAT.search(z.name.replace(' ', ''))), None)
            if m and m.v[1] and abs(m.v[1]) > .1 * abs(s.co.v[1]):
                gm = (m.v[0] / m.v[1] - 1) * 100
                if abs(gm - gr) >= 12: s.add('tie', k='clash' if gm > gr and (100 + gm) / (100 + gr) >= 1.1 else 'note', of='op', say=f"매출은 {abs(gr):.0f}% {mv(gr)}{'는데' if gm > gr or gr * gm < 0 or gr > 0 else '고'} {eun(clean(m.name))} {abs(gm):.0f}% {mv(gm)}어요. {('재료에 든 돈이 매출보다 빨리 늘었어요.' if gm > 0 else '재료에 든 돈이 매출만큼 줄지 않았어요.') if gm > gr else '재료에 든 돈이 매출만큼 늘지 않았어요.' if gr > 0 else '재료에 든 돈이 매출보다 더 크게 줄었어요.'}", src=[s.src(m.src[1])] + F('rev'))
        if gi is not None and gc is not None and abs(gi - gc) >= 20 and q['inv'] > .05 * q['cogs']: s.add('tie', k='clash' if gi > gc and (100 + gi) / (100 + gc) >= 1.15 else 'note', of='inv', say=f"재고는 {abs(gi):.0f}% {mk(gi)} 매출원가는 {f'{abs(gc):.0f}% {mv(gc)}어요' if abs(gc) >= .5 else '거의 그대로예요'}.", src=F('inv', 'cogs'))
        if ga is not None and gr is not None and min(y['ar'], y['rev']) >= 10 and abs(ga - gr) >= 20: s.add('tie', k='clash' if ga > gr and (100 + ga) / (100 + gr) >= 1.15 else 'note', of='ar', say=f"매출채권은 {abs(ga):.0f}% {mk(ga)} 매출은 {f'{abs(gr):.0f}% {mv(gr)}어요' if abs(gr) >= .5 else '거의 그대로예요'}.", src=F('ar', 'rev'))
        for t, qq in s.prs:
            if not t.per.endswith('말') or not t.unit: continue
            a_, b_ = next(((v, k) for n, v, k, p in rows(t) if clean(n) == '계약자산' and v and v[-1]), None), next(((v, k) for n, v, k, p in rows(qq) if clean(n) == '계약자산' and v and v[-1]), None)
            if a_ and b_:
                x1, x0 = a_[0][-1] * t.unit, b_[0][-1] * t.unit
                if abs(x1 - x0) >= .25 * abs(q['rev'] or 1): s.add('tie', k='note', of='rev', say=f"매출로 잡았지만 아직 돈을 청구하지 않은 몫(계약자산)이 작년 말 {W(x0)}에서 {W(x1)}으로 {mv(x1 - x0)}어요. 이번 석 달 매출은 {W(q['rev'])}이에요.", src=[s.src(a_[1]), s.src(b_[1])] + F('rev'))
                break
        S4 = lambda k: (lambda v: None if None in v else sum(v))([s.T.get(BACK(LQ, i), {}).get(k) for i in range(4)]); o4, c4 = (q.get('op'), q.get('cfo')) if s.yr else (None if 'op' in (P.get('re', {}).get(s.c, {}).get('h', []) + P.get('re', {}).get(s.c, {}).get('l', [])) else S4('op'), S4('cfo'))
        if o4 and c4 is not None and o4 > 50 and c4 < o4 * .4: s.add('tie', k='clash', of='cfo', say=f"{'한 해' if s.yr else '최근 1년'} 영업이익은 {W(o4)}인데 영업으로 들어온 현금은 {W(c4)}이에요.", src=[{'doc': 'F', 'q': f'{BACK(LQ, 3)}~{LQ} 합: 영업이익 {W(o4)}, 영업현금흐름 {W(c4)}'}])
    def pack(s):
        s.EV = ev.events(s.c, '20210101', ev.QE if s.yr else '20261231'); a = next((x for x, n in s.secs if n.startswith('II.')), 0); b = next((x for x, n in s.secs if n.startswith('III.')), len(s.L)); s.TX = sent(s.L, s.secs, a, b) + [x for z, n in s.secs if re.match(r'IV\. .*경영진단|IV\. 이사', n) and s.yr for x in sent(s.L, s.secs, z, next((y for y, m in s.secs if y > z and re.match(r'(?:V|VI)\. ', m)), len(s.L)))][:60]; s.CB = combos(s.L, s.tabs, s.secs); s.ab = (a, b)
        n1 = next((x for x, n in s.secs if ('연결재무제표 주석' if s.J['fs'] == '연결' else '5. 재무제표 주석') in n), b); n2 = next((x for x, n in s.secs if x > n1 and re.match(r'4\. ?재무제표', n)), len(s.L)); s.TW = twins(s.L, n1, n2)
    def owns(s, nm):
        """그 자회사가 연결에 들어가나: 종속기업을 적은 주석에 이름이 있는가"""
        def sm(t):
            t = re.sub(r'주식회사|㈜|\(주\)|\s', '', t)
            for a, b in (('에이치디', 'HD'), ('에스케이', 'SK'), ('엘에스', 'LS'), ('엘지', 'LG'), ('지에스', 'GS'), ('씨제이', 'CJ'), ('디엘', 'DL'), ('케이티', 'KT'), ('케이비', 'KB'), ('에이치엘', 'HL'), ('에이치디씨', 'HDC')): t = t.replace(a, b)
            return t
        k = sm(nm)
        if not hasattr(s, 'subs'): s.subs = sm(' '.join(l for i, l in enumerate(s.L) if re.search('종속|일반|개요|연결대상|연결실체', s.secat(i)) and not re.search('관계기업|공동기업', s.secat(i))))
        return len(k) < 2 or k in s.subs
    def secat(s, i):
        if not hasattr(s, 'sa'):
            s.sa = []; j = 0
            for x in range(len(s.L)):
                while j + 1 < len(s.secs) and s.secs[j + 1][0] <= x: j += 1
                s.sa.append(s.secs[j][1])
        return s.sa[i]
    def evsrc(s, e, keys=()):
        s.J['doc'][e['no']] = {'no': e['no'], 't': e['title'], 'd': e['d']}
        return [{'doc': e['no'], 'q': e['src'][k]} for k in keys if k in e['src']] or [{'doc': e['no'], 'q': e['title']}]
    def cand(s, of, t, grade, pro, con=None, size=None, base=None, src=None, miss=None, calc=None, fit=None, span=None): return s.add('why' if grade in ON and (fit is None or fit == 1) else 'near', kind='acct' if grade == '계정으로 확인' else 'cause', calc=calc, fit=fit, span=span, of=of, t=t, grade=grade, pro=pro, con=con, amt=None if size is None else round(size, 1), share=round(size / base, 2) if size is not None and base else None, miss=miss, src=src)
    def why(s):
        rv = getattr(s, 'rev', None) or find(s.root, r'^매출(?:액)?(?:(?: ?및 ?| ?과 ?)기타 ?(?:영업 ?)?수익)?$|^영업수익$'); dr = rv.d(0) if rv else None; do = s.op.d(0) if s.op else None; q, y = s.T.get(LQ, {}), s.T.get(YQ, {}); cand = s.cand
        # 1) 인수: 주석의 취득일과 넘겨받은 것
        for z in s.CB:
            if z.get('same'): s.add('no', t='같은 지배 아래 계열사끼리의 합병', say='연결 숫자에는 처음부터 들어 있던 회사들이라 늘거나 줄지 않아요.', src=[s.src(z['l'], q=z['q'])]); continue
            nz = re.sub(r'(?:,? ?\b(?:Inc|LLC|Ltd|Co)\b\.?)+', '', z['n'].split(' 및 ')[0].split(', N')[0]).strip(' ,.') or z['n'][:30] or '이름을 적지 않은 회사'; day = f"{z['d'][:4]}년 {int(z['d'][4:6])}월"; bz = z.get('biz'); got_ = (f'{day}에 넘겨받은 {nz}' if prochk.BIZN.search(nz) else f'{day}에 {nz}에서 넘겨받은 사업') if bz else f'{day}에 산 {nz}'; when_ = '넘겨받은 때가' if bz else '산 때가'; it_ = '이 사업이' if bz else '이 회사가'
            if not re.search(r'㈜|\(주\)|주식회사|[A-Za-z]{3}|유한|법인|홀딩스|그룹|사업|공사|투자|시스템|테크', z['n']): continue
            part = ev.days(ev.YS, z['d']) / (ev.days(ev.YS, ev.YE) + 1) if ev.YS < z['d'] <= ev.YE else 0
            if part >= .25 and dr is not None and dr > 0:
                s.cand('rev', got_, '크기와 때가 맞음' if part > .5 else '때만 맞음', [f"1년 전에는 {'넘겨받은' if bz else '산'} 날부터 끝까지 {ev.days(z['d'], ev.YE) + 1}일치만 들어 있었고, 이번에는 처음부터 끝까지 들어 있어요."], None, miss=f'{it_} 보탠 매출이 얼마인지 나눈 숫자는 찾지 못했어요.', src=[s.src(z['l'], q=z['q'])]); continue
            if z['d'] > ev.QE or z['d'] <= ev.YE:
                s.add('no', t=f'{nz} 인수', say=f"{day}에 {'사업을 넘겨받았어요' if bz else '샀어요'}. {'이번 석 달 뒤의 일이에요.' if z['d'] > ev.QE else '1년 전 석 달에도 이미 들어 있었어요.' if z['d'] <= ev.YS else '1년 전 석 달의 일부에도 들어 있었어요.'}", src=[s.src(z['l'], q=z['q'])]); continue
            key = max(re.findall(r'[A-Za-z가-힣]{3,}', nz) or [''], key=len); a, b = s.ab; men = [i + 1 for i in range(a, b) if key.lower() in s.L[i].lower()] if len(key) >= 4 else []
            many = len({y['d'] + y['n'] for y in s.CB if not y.get('same') and ev.YE < y['d'] <= ev.QE}) > 1
            sgm = [w for lab, i, use, x in s.S if lab == 'rev' for w in use if w.v[i + 1] is not None and w.v[i] > 0 and w.v[i + 1] < .2 * w.v[i]]
            if dr and dr > 0:
                both = []
                if sgm: w = sgm[0]; word = re.findall(r'[가-힣]{2,}', clean(w.name)); both = [l for l in men if any(k in s.L[l - 1] for k in word)]
                if sgm and (both or not many):
                    i = 0 if w.per == '3' else 2; rest = dr - w.d(0) if i == 0 else None; ln = both[0] if both else None; snip = None
                    if ln: L_ = s.L[ln - 1]; p = L_.lower().find(key.lower()); snip = L_[max(0, p - 90):p + 170]
                    cand('rev', got_, '글로 확인' if both else '크기와 때가 맞음', [f'{when_} 견주는 1년 사이예요.', f"{re.sub(' ?매출(?:액)?$', '', clean(w.name))} 매출이 {W(w.v[i + 1])}에서 {W(w.v[i])}으로 새로 생기다시피 했어요."] + (['사업 설명이 이 회사를 그 부문과 함께 적었어요.'] if both else []), [f"{clean(w.name)} 몫을 빼면 나머지 매출은 {W(-rest)} 줄었어요."] if rest is not None and rest < 0 else None, w.d(i), abs(dr) if i == 0 else None, src=[s.src(z['l'], q=z['q']), s.src(w.src[1])] + ([s.src(ln, q=snip)] if ln else []))
                else: cand('rev', got_, '때만 맞음', [f'{when_} 견주는 1년 사이예요.'], None, miss=f'{it_} 보탠 매출이 얼마인지 보고서에 없어요.', src=[s.src(z['l'], q=z['q'])])
            for k in ('inv', 'ar'):
                it = z.get('it', {}).get(k)
                if not (it and q.get(k) and y.get(k) and it[0] > 0): continue
                d = q[k] - y[k]; t = NAME[k]
                if d <= .03 * q[k] or it[0] < .08 * d: continue
                if k == 'ar' and re.search('기타 ?채권|기타 ?수취|미수', s.L[it[1] - 1].split(' | ')[0]): s.add('no', t=f'{nz}에서 넘겨받은 매출채권', say='주석이 매출채권과 기타채권을 한 줄에 적어서, 매출채권만 얼마인지 몰라요.', src=[s.src(it[1])]); continue
                cand(k, (f'{day}에 {nz}의 사업과 함께 넘겨받은 {t}' if bz else f'{day}에 산 {nz}에서 넘겨받은 {t}'), '숫자로 확인', [f"{'' if bz else '산 날 '}넘겨받은 {iga(t)} {W(it[0])}이에요. 1년 사이 늘어난 {W(d)}과 견주면 {it[0] / d * 100:.0f}% 크기예요." if it[0] <= d else f"{'' if bz else '산 날 '}넘겨받은 {iga(t)} {W(it[0])}으로, 1년 사이 늘어난 {W(d)}보다 커요."], None, it[0], d, miss=f"{'넘겨받은' if bz else '산'} 뒤에 얼마나 팔리거나 받았는지는 몰라요.", src=[s.src(z['l'], q=z['q']), s.src(it[1])] + [{'doc': 'F', 'q': f"{NAME[k]} {LQ} {q[k]:,.1f}억 원, {YQ} {y[k]:,.1f}억 원"}])
        # 2) 공시 사건: 닿는 때, 방향, 크기
        T = []; LB = {'order': '공급계약', 'cancel': '계약 해지', 'fac': '시설투자', 'halt': '생산이나 거래 중단', 'acq': '지분 인수', 'disp': '지분이나 자산 매각', 'note': '주요 경영사항', 'acc': '중대재해', 'fine': '벌금', 'merge': '합병이나 분할', 'debt': '돈 빌림', 'cap': '유상증자', 'law': '소송'}
        for e in s.EV:
            if e['d'] < ev.OLD: continue
            if e.get('sub') and not s.owns(e['sub']): e['k0'] = e['k']; e['skip'] = 1
            st_, r, m = ev.reach(e) if not e.get('skip') else ('아님', '연결에 들어가는 회사인지 주석에서 확인되지 않은 자회사의 일', None); n = (e.get('n') or '').strip(' -') or '이름을 밝히지 않은 ' + LB[e['k']]; e['nn'] = n; lb_ = '영업 양수' if e['k'] == 'acq' and '영업양수' in e['title'].replace(' ', '') else LB[e['k']]; amt = e.get('amt')
            x = s.add('event', d=e['d'], k=e['k'], t=n[:90], lab=lb_, amt=round(amt / 1e8, 1) if amt else None, who=e.get('who'), a=e.get('a'), b=e.get('b'), sub=e.get('sub'), hit={'닿음': 1, '가능': 1, '모름': 0, '아님': -1}[st_], how=r, fix=[{'no': h[0], 'd': h[1], 'amt': round(h[2] / 1e8, 1) if h[2] else None, 'end': h[3]} for h in e['hist']], chg=e.get('chg'), src=s.evsrc(e, [k for k in ('n', 'amt', 'a', 'b', 'own', 'why') if k in e['src']][:4])); T.append((e, st_, r, m, x))
            if st_ == '아님' and ev.YE < e['d'] <= ev.QE: s.add('no', t=f"{lb_} {n[:60]}", say=r + '.', ev=x['id'], src=x['src'][:2])
        od = [(e, m, x) for e, a, r, m, x in T if e['k'] == 'order' and a == '가능' and m and m > 0]; ship = [z for z in od if re.search(r'(?:운반|컨테이너|탱커|여객|원유|벌크)\S*선|LNGC|VLAC|VLCC|LPGC|선박(?!엔진)|DWT|해양생산|FPSO|시추|FSRU|척(?:\W|$)|PCTC|FLNG', z[0]['nn'])]; od = [z for z in od if z not in ship]
        if ship: s.add('no', t=f'1년 사이 시작한 배 계약 {len(ship)}건', say='배는 짓는 만큼 매출이 잡혀서, 계약한 지 1년이 안 된 배를 기간에 고르게 나눠 셈할 수 없어요.', src=[x['src'][0] for _, _, x in ship[:3]])
        if od and dr is not None:
            gone = sum(min(0, ev.net(e) or 0) for e in s.EV if e['k'] == 'order' and not e.get('skip') and (not e.get('sub') or s.owns(e['sub'])) and not any(e is z[0] for z in ship)); tot = sum(m for _, m, _ in od) + gone; big = sorted(od, key=lambda z: -z[1])[:3]; names = ', '.join(f"{e['nn'][:40]}({W(m)})" for e, m, _ in big)
            if dr > 0 and tot >= .05 * dr: cand('rev', f"1년 사이 시작한 큰 계약 {len(od)}건", '크기와 때가 맞음', [f"가운데 큰 것은 {', '.join(dict.fromkeys(e['nn'][:40] for e, m, x in big))}이에요."], miss='이번 석 달 매출로 얼마가 잡혔는지는 공시에 없어요.', src=[z for e, m, x in big for z in x['src'][:4]])
            elif dr < 0: s.add('no', t=f"1년 사이 시작한 큰 계약 {len(od)}건", say=f"매출을 늘릴 일인데 이번 석 달 매출은 {W(-dr)} 줄었어요. 방향이 반대예요.", src=[x['src'][0] for _, _, x in big])
        for e, a, r, m, x in T:
            n = e['nn'][:80]; dd = e.get('a') or e['d']; day = f"{dd[:4]}년 {int(dd[4:6])}월 {int(dd[6:])}일"
            if a != '닿음': continue
            if e['k'] == 'note' and dr is not None:
                if dr > 0 and (m is None or m >= .05 * dr): cand('rev', n, '크기와 때가 맞음' if m else '때만 맞음', [f"{day}, 이번 석 달 안이에요."] + ([f"금액 {W(m)}은 매출이 늘어난 {W(dr)}의 {m / dr * 100:.0f}%예요."] if m else []), None, m, dr if m else None, miss='이 돈이 이번 석 달 매출로 잡혔는지는 보고서에 이름으로 적혀 있지 않아요.', src=x['src'] + [s.src(rv.src[1])])
            elif e['k'] == 'halt':
                amt = (e.get('amt') or 0) / 1e8 / (1 if s.yr else 4); dn = dr is not None and dr < 0
                if dn or do is not None and do < 0: cand('rev' if dn else 'op', f"{day}부터 멈춘 {n}", '크기와 때가 맞음' if amt and dn and amt >= .05 * abs(dr) else '때만 맞음', ['멈춘 때가 이번 석 달과 겹쳐요.' + (f" 다시 돌린 날은 {e['b'][:4]}년 {int(e['b'][4:6])}월 {int(e['b'][6:])}일로 적혀 있어요." if e.get('b') else '')] + ([f"그 분야의 한 해 매출{'은' if s.yr else '을 넷으로 나누면'} {W(amt)}이에요. 석 달 내내 다 멈췄다면 줄어들 수 있는 가장 큰 값이에요."] if amt else []), ['일부만 멈췄을 수 있어요.'] if '부분' in str(e['src']) else None, -amt if amt else None, dr if amt and dn else None, miss=None if e.get('b') else '다시 돌린 날과 실제로 줄어든 매출이 공시에 없어요.', src=x['src'])
                else: s.add('no', t=f'{n} 중단', say='매출과 영업이익이 줄지 않았어요. 방향이 반대예요.', src=x['src'][:2])
            elif e['k'] == 'cancel':
                if dr is not None and dr < 0: cand('rev', f"{day}에 해지된 {n}", '때만 맞음', ['해지한 날이 견주는 1년 사이예요.'], None, miss='이 계약에서 1년 전 석 달에 매출이 얼마 잡혔는지 몰라요.', src=x['src'])
                else: s.add('no', t=f'{n} 해지', say='매출이 줄지 않았어요. 방향이 반대예요.' if dr else '이 회사 숫자에 닿는 줄을 찾지 못했어요.', src=x['src'][:2])
            elif e['k'] == 'fac': s.add('no', t=f'{n} 완공', say='다 지었지만 여기서 나온 매출이 얼마인지 보고서에 없어요.', src=x['src'][:2])
            elif e['k'] == 'acq' and re.search('가칭|신설', n): s.add('no', t=n, say='새로 세우는 회사라 이번 석 달 매출에 보탠 것이 거의 없어요.', src=x['src'][:2])
            elif e['k'] == 'acq' and not s.CB and dr and dr > 0: bz = '영업양수' in e['title'].replace(' ', ''); cand('rev', f'{day}에 {n}에서 넘겨받은 사업' if bz else f'{day}에 산 {n}', '때만 맞음', [('넘겨받은' if bz else '산') + ' 때가 견주는 1년 사이예요.'], None, miss=('이 사업이' if bz else '이 회사가') + ' 보탠 매출이 보고서에 없어요.', src=x['src'])
            if e['k'] == 'halt' and a == '닿음' and not e.get('b'): s.add('unk', of='rev', t='halt', say=f"{n[:50]}을 언제 다시 돌렸는지 공시에 없어요.", src=x['src'][:1])
        # 3) 회사가 스스로 적은 말
        cap = lambda x: (x['h'] + ': ' if x['h'] else '') + x['t'][:170] + ('…' if len(x['t']) > 170 else '')
        for lab, dv, nm_ in (('rev', dr, '매출'), ('op', do, '영업이익')):
            if dv is None: continue
            U = {(x['t'][-50:]): x for x in s.TX if x['self'] and x['k'] == lab and told(x['t'], lab) and not re.match(r'\S{1,10}(?: ?사업)? ?부문[은의이]', x['t']) and x['am'] <= 1.05 * max([abs(z) for z in (s.op if lab == 'op' and '매출' not in x['t'] else rv or s.op).v if z is not None] + [0])}; U = list(U.values()); up = 1 if dv > 0 else -1; pro = sorted((x for x in U if x['g'] == up), key=lambda x: -x['am']); con = sorted((x for x in U if x['g'] == -up), key=lambda x: -x['am'])
            tn = s.op if lab == 'op' else rv or s.op; vs = [z for z in tn.v if z]; own = [abs(z) for z in vs + [tn.v[i] - tn.v[i + 1] for i in range(0, len(tn.v) - 1, 2) if tn.v[i] is not None and tn.v[i + 1] is not None]]
            for x in U: x['fit'] = 1 if any(abs(z - o) <= .005 * o + 1 for z in x['ams'] for o in (list(map(abs, vs)) if z in x['lv'] else own)) and not x['usd'] else -1 if x['ams'] or x['usd'] or x['seg'] else 0   # 글에 적힌 금액이 이 회사 숫자와 맞는가: 1 맞음, -1 다름(부문, 자회사, 별도), 0 금액이 없음
            for x in U: hit = lambda a: any(abs(z - abs(a)) <= .005 * abs(a) + 1 for z in x['ams'] if a); x['n9'] = bool(re.search('누계|누적|1~9월|9개월', x['t'])) or not s.yr and len(tn.v) > 2 and hit(tn.v[2]) and not hit(tn.v[0])
            ft = max([x['fit'] for x in pro] or [0]); ft = -1 if ft == 0 and any(x['fit'] < 0 for x in pro) else ft; pro, con = ([x for x in w if x['fit'] == 1 or ft < 1 and x['fit'] <= 0] for w in (pro, con))
            if pro:
                cand(lab, f"회사가 적은 {nm_}의 까닭{' (부문이나 자회사, 또는 다른 기준)' if ft < 0 else ''}", '회사 말', [cap(x) for x in pro[:3]], [cap(x) for x in con[:2]], fit=ft, span='1~9월' if not s.yr and pro[0].get('n9') else None, miss={1: '회사가 스스로 한 설명이에요. 얼마나 움직였는지 나눈 숫자는 없어요.', 0: '글에 금액이 없어 회사 전체 이야기인지 숫자로 확인하지 못했어요.', -1: '글에 적힌 금액이 회사 전체 숫자와 달라요. 부문이나 자회사, 별도 기준 이야기일 수 있어요.'}[ft], src=[s.src(x['l'], q=x['t'][:260]) for x in pro[:3] + con[:2]])
        if dr is not None and not s.fin and abs(dr) >= .03 * abs(rv.v[1] or 1):
            up = 1 if dr > 0 else -1; U = list({(x['g'], x['pc'], x['h'], x['t'][-24:]): x for x in s.TX if x['k'] == 'price' and (not x['lme'] or re.search('비철|금속|철강', s.ind))}.values()); pro = [x for x in U if x['g'] == up]; con = [x for x in U if x['g'] == -up]
            if pro and len(pro) >= len(con): cand('rev', '파는 값이 오른 것' if up > 0 else '파는 값이 내린 것', '회사 말, 숫자 없음', [cap(x) for x in pro[:4]], [cap(x) for x in con[:2]], miss='값과 양이 매출을 각각 얼마 움직였는지 나눈 숫자는 보고서에 없어요.', src=[s.src(x['l'], q=x['t'][:260]) for x in pro[:4] + con[:2]])
        mat = sorted((x for x in s.TX if x['k'] == 'mat' and x['g'] > 0), key=lambda x: (x['pc'] is None, x['l']))
        if s.co and s.co.ax and s.co.ax[0].per == '3' and do is not None and mat:
            m = next((z for z in sorted(s.co.ax[0].kids, key=lambda z: -abs(z.d(0) or 0)) if MAT.search(z.name.replace(' ', ''))), None)
            if m and m.d(0) < 0 and abs(m.d(0)) >= .2 * abs(do): cand('op', f'{clean(m.name)}의 값이 오른 것', '회사 말과 숫자가 맞음', [f"{iga(clean(m.name))} {W(m.v[1])}에서 {W(m.v[0])}으로 늘었어요."] + [cap(x) for x in mat[:2]], [cap(x) for x in s.TX if x['k'] == 'mat' and x['g'] < 0][:1], m.d(0), None, miss='값이 올라 는 몫과 많이 써서 는 몫은 나뉘어 있지 않아요.', src=[s.src(m.src[1])] + [s.src(l) for l in m.src[2:] if l] + [s.src(x['l'], q=x['t'][:260]) for x in mat[:2]])
        # 4) 표 밖 문장의 두 숫자: 재고 평가 환입 등
        do9 = s.op.d(0 if s.yr else 2) if s.op else None; w9 = '한 해' if s.yr else '1~9월'
        for z in {(round(z['x'], 1), round(z['y'], 1)): z for z in s.TW}.values():
            if not re.search('평가충당금|평가손실|손상|환입|충당부채|보상', z['n']) or not do9: continue
            d = (1 if '환입' in z['n'] else -1) * (z['x'] - z['y'])
            if d * do9 > 0 and abs(d) >= .15 * abs(do9): cand('op', re.sub(r'(?<=[실액입])[은는이가]$', '', re.sub(r'^(?:회사는|.*?에는) ', '', z['n'])), '숫자로 확인', [f"{w9}에 {W(z['x'])}, 1년 전에는 {W(z['y'])}이었어요. {w9} 영업이익이 {'줄어든' if do9 < 0 else '늘어난'} {W(abs(do9))}{'과 견주면 ' + format(abs(d / do9) * 100, '.0f') + '% 크기예요.' if abs(d / do9) <= 2 else '보다 훨씬 커요. 다른 것이 반대로 움직였어요.'}"], None, d, do9, miss=None if s.yr else '이번 석 달만의 금액은 따로 없어요.', src=[s.src(z['l'], q=z['q']), s.src(s.op.src[1])])
        # 5) 환율과 한 번뿐일 수 있는 것 (영업 밖)
        base = max(abs(s.tot or 0), abs(do or 0) * .5, 1); f, dv = s.G.get('환율'), s.G.get('파생상품과 확정계약')
        if '파생상품과 확정계약' in s.half: dv = None
        if f and '환율' not in s.half and abs(f['d']) >= .15 * base: cand('ni', '환율', '계정으로 확인', [f"외화로 받을 돈과 줄 돈을 다시 셈한 이익과 손실이 {W(f['prev'])}에서 {W(f['cur'])}으로 바뀌었어요."], ['파생상품이 반대로 움직여 일부를 지웠어요.'] if dv and dv['d'] * f['d'] < 0 and abs(dv['d']) > .1 * abs(f['d']) else None, f['d'], s.tot, calc=s.calc(f['it']), miss='어느 나라 돈 때문인지, 매출과 원가에 준 영향은 얼마인지는 이 숫자에 없어요.', src=[s.src(z.src[1]) for _, z, _ in sorted(f['it'], key=lambda x: -abs(x[0]))[:3] if z.src[1]])
        for d, k, z, line in sorted(((d, k, z, line) for k, g in s.G.items() for d, z, line in g['it']), key=lambda t: -abs(t[0])):
                if sum(x.get('kind') == 'acct' for x in s.J['why']) >= 4: break
                n = clean(z.name).replace(' ', '')
                if k in ('환율', '세금', '영업이익', '이자') or not ONE.search(n) or abs(d) < .15 * base or re.search('파생|확정계약|스왑|선도|외화|외환', n): continue
                v1, v0 = (shown(z, 1) or 0), (shown(z, 0) or 0); v1, v0 = (abs(v1), abs(v0)) if v1 <= 0 and v0 <= 0 else (v1, v0)
                cand('ni', clean(z.name), '계정으로 확인', [f"{W(v1)}에서 {W(v0)}으로 바뀌었어요. {'마이너스는 그 석 달에 합계를 줄여 적었다는 뜻이에요. ' if min(v0, v1) <= -.05 else ''}{'1년 전에는 거의 없던 것이에요.' if abs(z.v[1] or 0) < .1 * abs(z.v[0]) else '이번에는 거의 없어요.' if abs(z.v[0]) < .1 * abs(z.v[1] or 0) else '1년 전에도 있던 줄이라 한 번뿐이라고 보기는 어려워요.'}"], None, d, s.tot, miss='무엇 때문에 생겼는지는 표에 없어요.', src=s.leafsrc(z, line)).update(cur=round(v0, 2), prev=round(v1, 2))
        s.J['why'].sort(key=lambda x: (RK.get(x['grade'], 9), -abs(x.get('amt') or 0)))
        for lab, dv, t in (('rev', dr, '매출'), ('op', do, '영업이익')):
            if s.fin and lab == 'rev' or dv is None: continue
            if lab == 'op' and dr is not None and do * dr > 0 and any(x['of'] == 'rev' and x['grade'] != '때만 맞음' for x in s.J['why']): continue
            if not any(x['of'] == lab and x['grade'] != '때만 맞음' for x in s.J['why']): s.add('unk', of=lab, t='why', say=f"{iga(t)} {'는' if dv > 0 else '준'} 까닭을 보고서의 글이나 공시에서 찾지 못했어요. 어디서 움직였는지까지만 알 수 있어요.", need='회사에 물어볼 것')
    def words(s):
        """한 해 자료면 말도 한 해로. 원문을 옮긴 글(src, q)은 건드리지 않아요"""
        if not s.yr: return
        R_ = (('이번 석 달', '이번 해'), ('1년 전 같은 석 달', '1년 전'), ('1년 전 석 달', '1년 전 한 해'), ('석 달', '한 해'), ('석달', '한 해'), ('누적', '한 해'), ('1~9월', '한 해'), ('한 해 한 해', '한 해'), ('이번 해 매출', '이번 해 매출')); f = lambda t: [t := t.replace(a, b) for a, b in R_][-1] if isinstance(t, str) else t
        for box in ('move', 'where', 'event', 'tie', 'why', 'near', 'unk', 'no'):
            for x in s.J[box]:
                for k in ('say', 'miss', 'how', 'per', 'need'):
                    if k in x: x[k] = f(x[k])
                for k in ('pro', 'con'):
                    if k in x: x[k] = [z if any(z[-40:] in y['q'] or y['q'][-40:] in z for y in x.get('src', [])) else f(z) for z in x[k]]
    def run(s):
        if any(re.search(r'\(단위[^)]*(?:USD|달러|EUR|JPY|CNY)', x) for x in s.L[max(0, s.IS[0]['l'] - 14):s.IS[0]['l']]): s.J['fail'] = '원화가 아닌 돈으로 적은 보고서'; return s.J
        if not s.root.kids or s.root.d(0) is None: s.J['fail'] = '손익 등식을 풀지 못했어요'; s.moves(); s.J['log'] = {'sum': False}; return s.J
        s.moves(); s.cats(); s.where(); s.fincat() if s.fin else None; s.bs(); s.pack(); s.ties(); s.cust(); s.why()
        s.words(); sn = set(); s.J['where'] = [{**x, 'say': re.sub(r'^([^.]*?(?:비용|원가|관리비|손실|상각비|기부금|전입액)[은는] )−(\S+ 원에서 )−(?=\S+ 원)', r'\1\2', x['say'])} for x in s.J['where']]; s.J['event'] = [e for e in s.J['event'] if (k_ := (e.get('d'), e.get('k'), e.get('lab'), e.get('amt'), e.get('who'), e.get('t'))) not in sn and not sn.add(k_)]; s.J['log'] = {'tables': len(s.tabs), 'pairs': len(s.prs), 'sum': bool(s.bal), 'sent': len(s.TX), 'ev': len(s.EV)}; return s.J
sg = lambda t: ('+' if t >= 0 else '−') + W(abs(t))
MAT = re.compile('원재료|연료|원부자재|재고자산매입|상품매입')
RK = {'글로 확인': 0, '숫자로 확인': 1, '계정으로 확인': 1, '회사 말과 숫자가 맞음': 1, '크기와 때가 맞음': 2, '회사 말': 3, '회사 말, 숫자 없음': 4, '때만 맞음': 6}
def text(J):
    """사람이 읽는 한 장"""
    o = [f"# {J['name']} ({J['code']}, {J['ind']}) {J['q'][:4]}년{' 3분기' if J['q'][5] == '3' else ' 한 해'}", f"원문: {J['doc']['R']['t']} {J['doc']['R']['no']}"]; sr = lambda x: ' [' + '; '.join((f"{z['sec'][:18]} {z['l']}줄" if z.get('l') else ('재무' if z['doc'] == 'F' else '공시 ' + z['doc'])) for z in x.get('src', [])[:4]) + ']'
    o.append('\n## 평소와 다른 것'); o += ['- ' + x['say'] + sr(x) for x in J['move']]; o.append('\n## 어디서 움직였나'); o += [f"- ({x['per']}) " + x['say'] + sr(x) for x in J['where']]
    o.append('\n## 맞물림과 어긋남'); o += [f"- {'어긋남' if x['k'] == 'clash' else '맞물림' if x['k'] == 'fit' else '알아 둘 것'}: " + x['say'] + sr(x) for x in J['tie']]
    o.append('\n## 까닭 후보')
    for x in J['why']: o.append(f"- [{NAME.get(x['of'], x['of'])}] {x['t']} ({x['grade']})" + sr(x)); o += [f"  + {p}" for p in x['pro']] + [f"  − {p}" for p in x.get('con', [])] + ([f"  ? {x['miss']}"] if x.get('miss') else [])
    if J['near']: o.append('\n## 같은 때 난 일 (까닭인지는 알 수 없음)'); o += [f"- {x['t']}. {x['pro'][0]}{' ' + x['miss'] if x.get('miss') else ''}" + sr(x) for x in J['near'][:6]]
    o.append('\n## 아직 모르는 것'); o += ['- ' + x['say'] + (f" → {x['need']}" if x.get('need') else '') for x in J['unk']]
    o.append('\n## 까닭으로 보지 않은 것'); o += [f"- {x['t']}: {x['say']}" for x in J['no']]
    o.append(f"\n## 그동안 난 일 {len(J['event'])}건"); o += [f"- {x['d']} {x['lab']} {x['t'][:60]} {W(x['amt']) if x.get('amt') else ''} {'●' if x['hit'] > 0 else '○' if x['hit'] == 0 else '×'} {x['how']}{' (고친 공시 ' + str(len(x['fix'])) + '번)' if x.get('fix') else ''}" for x in J['event']]
    return '\n'.join(o)
