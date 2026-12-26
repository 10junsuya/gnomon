#!/usr/bin/env python3
"""사업보고서에서 고객을 규칙으로 읽어요 (AI 없음). 쓰기: python3 procust.py <보고서 폴더> <deal.json.gz> <나갈 파일.json.gz>
세 자리만 읽어요. ① '주요 매출처' 제목 아래 표  ② 머리 칸이 매출처인 표  ③ '주요 매출처는 A, B' 문장. 헷갈리면 버려요."""
import collections, gzip, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prochk
WHO = r'(?:매출 ?처|거래 ?처|고객 ?사?|판매 ?처|납품 ?처|수요 ?처|판매 ?회사)'
HEAD = re.compile(r'^[\W\d가-하ivx]{0,12}(?:국내외 ?|당사의? ?|연결회사의? ?|회사의? ?)?주요 ?' + WHO)
COL = re.compile(r'^(?:주요 ?)?(?:국내 ?|해외 ?)?' + WHO + r'(?: ?(?:명|명칭|현황|별))?(?:\([^)]*\))?$')
COL3 = re.compile(r'^(?:주요 ?)?(?:발주 ?처|발주자|발주 ?기관|발주 ?사|주문 ?처|주문자|수주 ?처|도급자|계약 ?상대방?|계약 ?처|선주|계약 ?기관)(?:명)?(?:\([^)]*\))?$')
COL2 = re.compile(r'^(?:회사 ?명|업체 ?명?|상호|기업 ?명|거래 ?상대방?|구 ?분|고객 ?구분|명 ?칭|계약 ?상대방?)(?:\([^)]*\))?$')
SHARE, AMT, WHAT = re.compile(r'비 ?중|비 ?율|점유|구성비|^%$|\(%\)'), re.compile(r'매출 ?액|금 ?액|매출$'), re.compile(r'품 ?목|제품|사업 ?부문|부문|품명|용도|내용|서비스')
TOT = re.compile(r'^(?:총|소|합|누)? ?계$|^합 ?계|^총 ?(?:매출|합)|^소 ?계|매출액|^전체|^total', re.I)
ANON = re.compile(r'^(?:매출처|거래처|고객사?|업체|회사)? ?[(\'"]?(?:[A-Z]{1,2}|[가나다라마바사아자차카타파하])[)\'"]? ?(?:사|社|고객사?|업체|기업|그룹|그룹사|거래처|매출처|은행|병원)?(?: ?\(.*\))?$|^\W*[A-Za-z]사$|[○●Oo◯]{2,}|\*{2,}|비공개|대외비|영업 ?비밀|^(?:고객사?|거래처|매출처|업체) ?[A-Z\d①-⑳]+$')
NOT = re.compile(r'^(?:기 ?타|그 ?외|내 ?수|수 ?출|국 ?내|해 ?외|직 ?접|직 ?판|직 ?영|온 ?라 ?인|오프라인|대리점|도매|소매|일반|개인|병.?의원|약국|도매상|관계회사|특수관계|계열|제품|상품|용역|기타매출|해당 ?사항|없음|미국|중국|일본|유럽|아시아|베트남|북미|한국|인도|대만|홍콩|독일|동남아|태국|터키|중동|기준일|단위|주요|당기|전기|비고|완성차|건설사|조선소|백화점|할인점|편의점|대형마트|마트|홈쇼핑|관공서|공공기관|정부|지자체|학교|병원|의원|제약사|은행|증권사|보험사|통신사|방송사|금융기관|소비자|유통|총판|에이전시|플랫폼|종합병원|발전사|대기업|중소기업|민간|공공|관급|사급|자체|도급)(?:$|[\s(,/·및]|등|업체|시장|거래|판매|매출|고객|부문|사업|향|권|회사)|시장$|부문$|업체$|업계$|^\W*$|^[\d,.%\-\s()△]+$|(?:지역|국가|소비자|이용자|사용자|환자|회원|가맹점|대리점|업체들?|회사들?|기관들?|제조사들?|고객들?|메이커|사업자)(?: ?등)?$|제\s?\d+\s?기|\d{4}년|^\d+위$|\d위|비중|브랜드|^[$￦\\]|^\d[\d,.]*(?:원|천|백만)|행사|^(?:LTD|INC|CO)\W*$|납품|소속|주요 ?고객')
CO = re.compile(r'\(주\)|㈜|주식회사|\(유\)|공사|공단|[A-Za-z]{2,}|(?:전자|자동차|건설|중공업|화학|제철|반도체|그룹|텔레콤|디스플레이|에너지|약품|제약|생명|카드|은행|증권|물산|산업|전기|이노텍|솔루션|모비스|위아|케미칼|바이오|시스템|엔지니어링|항공|해양|조선|정공|금속|스틸|모터스|통신|유플러스|네이버|카카오|쿠팡|마트|쇼핑|백화점|리테일|생활건강|푸드|식품|유통|상사|글로비스|로템|방위사업청|군|청|부|시|원|사|스|드|트|크|코|텍|온|닉스)$')
def clean(s):
    s = re.sub(r'((?:\(주\)|㈜))(?:에서|에게|으로|로|를|은|는|가|와|과) .*$', r'\1', s)   # '대한주정판매(주)에서 자체 탱크로리로 …': 회사 이름까지만
    s = re.sub(r'\s+', ' ', s).strip(' .·ㆍ-–※▶■□○●"\'“”‘’[]<>')
    s = re.sub(r'^.*(?:회사|업체|고객|기업|모회사|자회사)인 (?=\S)', '', s); s = re.sub(r'^(?:\(?\d{1,2}[).]|[①-⑳]|주\d?\))\s*', '', s); s = re.sub(r'\s*\(?(?:\*|주)\s?\d?\)+$|\s*\(\*+\d*\)', '', s)
    s = re.sub(r'\s*\((?:가나다순|한글순|알파벳 ?순|국내|수출|내수|\d+(?:\.\d+)? ?%)\)\s*로?$|\s사$', '', s); s = re.sub(r'\s*등 ?\d+ ?개 ?(?:사|처|곳|업체)$|\s?外.*$|\s외\s.*$|\s외 ?\([^)]*\)$', '', s)
    s = re.sub(r'\s*\((?:특수 ?관계(?:인|자)|계열 ?회사|관계 ?회사|종속 ?회사)\)', '', s)
    return re.sub(r'\s*(?:등(?: ?다수)?(?: ?(?:의|을|이|에|으로))?|외(?: ?다수)?(?: ?\d+ ?(?:개|곳|사|개사|개처))?|외 ?\d+.*|향|向)$', '', s).strip()
LAW = re.compile(r'\((?:주|유|재|사|합)\)|㈜|㈔|주식회사|유한회사|유한책임회사|(?:co\.?,? ?\.?)?(?:ltd|inc|corp|llc|gmbh|limited|corporation|company|plc|s\.?a\.?|n\.?v\.?|b\.?v\.?)\b\.?', re.I)
def norm(n):   # 같은 회사인지 견줄 때 쓰는 꼴
    n = re.sub(r'^\W*L ?& ?F\b', '엘앤에프', n)   # LF(패션)가 아니라 엘앤에프
    n = re.sub(r'\((?:[^)]*)\)', lambda m: '' if not LAW.fullmatch(m[0]) else ' ', n); n = LAW.sub(' ', n); n = re.sub(r'[\s.,&\'"_\-]', '', n).lower()
    for a, b in (('엘지', 'lg'), ('에스케이', 'sk'), ('케이티', 'kt'), ('씨제이', 'cj'), ('지에스', 'gs'), ('에이치디', 'hd'), ('포스코이앤씨', '포스코건설'), ('기아자동차', '기아'), ('현대차', '현대자동차')): n = re.sub('^' + a, b, n)
    return n
class Known:
    """실제로 있는 회사 이름인지: 상장사, 계약 공시의 상대, 법인 표시가 붙은 이름, 다른 회사 보고서 세 곳 이상에 회사 이름으로 나온 것"""
    def __init__(s, src, deals):
        s.co = {}; s.deal = collections.Counter(); s.law = collections.Counter()
        for f in os.listdir(src): s.co[norm(json.load(gzip.open(os.path.join(src, f), 'rt', encoding='utf-8'))['name'])] = f[:6]
        s.co.update({'모비스': s.co.get('현대모비스', ''), '글로비스': s.co.get('현대글로비스', '')})   # 자동차 부품 회사들이 줄여 부르는 이름. 코스닥의 '모비스'가 아니에요
        for l in json.load(gzip.open(deals)).values():
            for d in l:
                if d.get('who') and LAW.search(d['who']) and not re.search(r'[,외]', LAW.sub('', d['who'])): s.deal[norm(d['who'])] += 1
    def add(s, n):
        if LAW.search(n): s.law[norm(n)] += 1
    def why(s, n):
        k = norm(n)
        if len(k) < 2 or re.fullmatch(r'\d+', k): return ''
        if k in s.co: return 'co:' + s.co[k]
        if LAW.search(n): return 'law'
        if k in s.deal: return 'deal'
        if s.law[k] >= 1: return 'law2'
        if re.search(r'(?:공사|공단|청|시청|도청|교육청|거래소|연구원|연구소|진흥원|평가원|대학교|대학교병원)$', n) and len(k) >= 4 and re.match(r'(?:한국|국립|국방|방위|조달|서울|부산|대구|인천|광주|대전|울산|세종|경기|강원|충|전|경|제주|국토|인천|도로|LH|SH)', n): return 'gov'
        if re.fullmatch(r"[A-Z0-9][A-Za-z0-9 .&'\-]{2,40}", n) and re.search(r'[A-Z]', n) and not GEN.search(n) and (len(n) > 4 or n in OK3 or not n.isupper()) and len(re.sub(r'[^A-Za-z]', '', n)) >= 3 and not re.match(r'(?:OEM|ODM|END|User|Tier|Online|Offline|Agency|Local|Global|OTT|SI|IT|B2B|B2C|B2G|PC|TV|USA?|EU|CIS|UAE|Market|Total|Others?|ETC|App|Web|Direct|AS|NI)\b', n, re.I): return 'en'
        return ''
def pieces(s):   # 괄호 밖 쉼표로 나눠요
    s = re.sub(r'(?<=LG화학)(?=LX ?MMA)', ', ', s)   # 칸 안의 줄바꿈이 사라져 붙은 이름(LX하우시스)
    out, d, b = [], 0, ''
    for i, ch in enumerate(s):
        d += ch in '([（'; d -= ch in ')]）'
        if d <= 0 and (ch in ',、/·ㆍ;' ) and not (ch == ',' and re.match(r'\s*(?:(?:Ltd|Inc|LTD|INC|Co|CO|LLC|Limited|Corp|GmbH)\b|S\.|L\.)', s[i + 1:])) and not (ch in '/·ㆍ' and re.search(r'[A-Za-z]$', b) and re.match(r'[A-Za-z]', s[i + 1:])): out.append(b); b = ''
        else: b += ch
    return out + [b]
def good(n):
    if n.startswith('대한주정판매'): return 1   # 소주 회사가 주정을 사 오는 곳. '판매'가 붙어 일반 말로 걸렸어요
    if n.endswith(' 주식회사') and len(n) > 12 and not NOT.search(n[:-5]): n = n[:-5]   # '한국베링거인겔하임동물약품 주식회사'의 '주식회사' 안에 '회사'가 있어 일반 말로 걸렸어요
    if not (2 <= len(n) <= 45) or TOT.search(n) or NOT.search(n): return 0
    if ANON.search(n): return -1
    if re.search(r'^(?:Technology|Co|Ltd|Inc|Corp|Company|Limited|International)\b|원청|^경우|^전량|^통해|[가-힣](?:은|는|에게|에서)$|^각 |장비$|etcher', n, re.I): return 0
    if n.count('(') != n.count(')') or n.count(',') > 1 or re.search(r'[가-힣](?:\(주\)|㈜)[가-힣A-Z(㈜]|(?:\bINC|LTD|LLC)[A-Z]{3}|[\'"“”‘’;:]|수요처|구역|[가-힣]{2,}(?:은|는|의|인|과|와) |^[^\w(㈜㈔]|채널$|순\)|\(주\) [가-힣]{5,}$|(?:도이체|LG에너지솔루션).{4,}', n.replace("KOHL'S", '').replace("LOWE'S", '').replace("L'O", '').replace("De'L", '')) or len(re.findall(r'\(주\)|㈜|주식회사', n)) > 1: return 0
    if re.search(r'(?:공사|공단|청)(?=(?:한국|서울|조달|국가)[가-힣]{2,})|^(?:현금|어음|전자결제|직매|일반 ?소비자)', n): return 0
    if re.search(r'습니다|있으며|하는|되는|위한|대한|통해|으로 |에서|로서|따라|및 ', re.sub(r'^((?:㈜|\(주\))?)대한(?!민국)(?=[가-힣]{2})', r'\1', n)) or n.count(' ') > 6: return 0
    return 1
num = lambda s: float(re.sub(r'[^\d.]', '', s)) if re.fullmatch(r'\s*약?\s*\d{1,3}(?:\.\d+)?\s*%?\s*(?:내외|수준)?\s*', s) else None
BADROW = re.compile(r'원재료|원료|매입처|경쟁|MOU|업무 ?협약|임차|임대|양수|양도|매수|매각|협력|공동 ?(?:판매|연구)|국고|보조금|해지|투자회사|차입|유통 ?계약|판매 ?계약|라이선스|기술 ?이전')
def table(rows, i0, need, sec=''):
    """표 하나. need = 제목이 이미 '주요 매출처'라고 밝힘"""
    hd = []
    for r in rows[:3]:
        if sum(bool(re.search(r'\d{2,}', c)) and not re.search(r'\d{4}|제\s?\d+|\d분기|\d+월', c) for c in r) >= 1 and hd: break
        hd.append(r)
    if len(hd) > 1 and any(COL.match(x) for x in rows[0]) and not any(COL.match(x) or SHARE.search(x) or AMT.search(x) or re.search(r'20\d\d|\d ?기|^\W*(?:당기|전기)|구 ?분', x) for r in hd[1:] for x in r): hd = hd[:1]   # 숫자가 하나도 없는 표는 첫 줄만 머리
    W = max(len(r) for r in rows); H = [' '.join(dict.fromkeys(r[j] for r in hd if j < len(r))) for j in range(W)]
    each = [[r[j] for r in hd if j < len(r)] for j in range(W)]
    c = [j for j in range(W) if any(COL.match(x) for x in each[j])]
    if not c and need: c = [j for j in range(W) if any(COL2.match(x) for x in each[j])][-1:]
    if not c and sec.startswith('4.') and re.search(r'수주|도급|잔고|잔액|공사|납기|기성', ' '.join(H)) and not re.search(r'기술|라이선스|차입|임대', ' '.join(H)): c = [j for j in range(W) if any(COL3.match(x) for x in each[j])]
    if len(c) > 1 and len({H[j] for j in c}) == 1 or len(c) > 1 and sum(bool(COL.match(re.sub(r'^.*(?:기|년)\S* ', '', H[j]))) for j in c) == len(c): c = c[:1]   # 해마다 되풀이되는 칸은 가장 최근만
    if not c: return []
    sh = [j for j in range(W) if SHARE.search(H[j]) and not prochk.CHG.search(H[j])]; am = [j for j in range(W) if AMT.search(H[j]) and j not in sh]; wh = [j for j in range(W) if WHAT.search(H[j]) and j not in c]
    if any(re.search(r'매입|원재료|구매|지급', h) for h in H): return []
    out = []
    for k, r in enumerate(rows[len(hd):] if len(hd) < len(rows) else []):
        if len(r) != W or BADROW.search(' '.join(r)): continue
        for j in c:
            P = pieces(r[j]) if j < len(r) else []; P = [clean(p) for p in P]; G = [(p, good(p)) for p in P if p]
            real = [p for p, g in G if g == 1]
            one = len([1 for p, g in G if g]) == 1
            s = next((num(r[x]) for x in sh if num(r[x]) is not None), None) if one and len(c) == 1 else None
            if s is None and one and len(c) == 1 and need and not sh and not any(prochk.CHG.search(x) for x in H):
                v = [num(x) for x in r if x.strip().endswith('%')]; s = v[0] if v else None
            w = next((r[x] for x in wh if r[x] and not re.fullmatch(r'[\d,.\-%\s]*', r[x])), '')
            for p, g in G:
                if g: out.append({'n': p if g == 1 else '', 'w': w[:60], 's': s if s and 0 < s <= 100 and not wh else None, 'l': i0 + len(hd) + k, 'k': 't', 'm': int(prochk.many(r[j]))})
    return out
SENT = re.compile(r'(?:주요 ?' + WHO + r'(?:에 ?대한 ?정보)?(?:로는|로서는|으로는|는|은|로|으로|에는)|매출액?의 ?(?:약 ?)?10 ?% ?이상을? ?차지하는 ?(?:주요 ?|단일 ?)?(?:외부 ?)?고객(?:사)?(?:은|으로는|는)) ?[:]?(.{2,260}?)(?:등(?:이|의|을|으로|에|과|,| )|이며|입니다|이 있|가 있|있습니다|에 납품|에 공급|을 차지|를 차지|되고|$)')
VETO = re.compile(r'경쟁|매입|원재료|구매|조달|없습니다|생략|기재하지|해당 ?사항|목표|예정|계획|추진|전망|노력|기대|과거|종료|중단|까지 공급|공급받|납품받|로부터|에서 공급|예를 들|예상|가능성|협의|제안|사례|최종|벤더|1차 ?(?:납품 ?업체|협력)|이관|임차|개발 ?중|연구 ?중|독자|유일|비롯해 ?경쟁')
GIVE = re.compile(r'(?:에게|에|향으로|向으로)\s(?:[^|]{0,28}?)(?:납품|공급|판매)(?:하고|하며|하여 오고|해 ?오고|합니다|되고 있|되며)')
GEN = re.compile(r'\b(?:public|enterprise|education|business|cell|storage|set-?top|box|intelligence|solution|service|system|platform|cloud|data|software|hardware|network|mobile|online|vendor|iptv|ip|ott|dvr|pvr|lcd|led|oled|dram|nand|foundry|fabless|superlight|spatial|toxin|antigen|lps|display|panel|module|sensor|pcb|smt|cable|battery|osat|brand|global|retail|wholesale|finance|medical)\b', re.I)
OK3 = set('BOE GAP SKT LGD SKB TEL UMC NXP TPV TCL AES ITW IBK KCC KGM ING ASE DHL UPS IBM HPE GSK MSD BMW BYD KLA LGE SEC SDI SDC SHI HHI KAI ZTE NEC NTT AMD BAE CATL JCET CNH GE GM HP LG SK KT'.split())
def list_after(t, i, k):
    t = re.sub(r'(?:매출 ?)?비중은|입니다|이고|이며', ' ', t); t = re.sub(r'^\s*(?:국내|해외|국내외|국내에서는|현재|글로벌)[의는]?\s+', '', t); out = []; tail = []
    for p in pieces(re.sub(r'(?<=[가-힣A-Za-z)])(?:와|과) (?=[가-힣A-Z(㈜])| 및 ', ', ', t)):
        s = re.search(r'(\d{1,2}(?:\.\d+)?) ?%', p); q = clean(re.sub(r'\(?(?:약 ?)?\d{1,3}(?:\.\d+)? ?%.*', '', p)); g = good(q)
        if g == 1 and len(q) < 40: out.append({'n': q, 'w': '', 's': float(s[1]) if s else None, 'l': i, 'k': k}); tail.append(p[:s.start()] if s else '')
    if len(out) > 1 and sum(z['s'] is not None for z in out) == 1 and out[-1]['s'] is not None and re.search(r'(?:로|으로|등이?|합계|합산|총|모두|에서|까지|의) ?(?:약 ?|각각 ?)?\(?$', tail[-1].strip()): out[-1]['s'] = None; out[-1]['joint'] = 1   # A, B, C 로 40.88%: 여러 곳을 합친 비중
    return out
A1 = re.compile(r'(?:주요 ?(?:국내 ?|해외 ?|외부 ?)?' + WHO + r'|고객사)(?:에 ?대한 ?정보)?(?:로는|로서는|으로는|는|은|에는|인)[ :]|매출액?의 ?(?:약 ?)?10 ?% ?이상을? ?차지하는 ?(?:주요 ?|단일 ?)?(?:외부 ?)?고객(?:사)?(?:은|으로는|는) ')
END = re.compile(r'(?<=[가-힣A-Za-z)%])\s?등(?:이|의|을|으로|에|과|,|\s|$)|이며|입니다|(?:이|가) 있|있습니다|에 납품|에 공급|(?:을|를) 차지|되고|구성|(?:은|는) (?=\d|매|전)|$')
def sentence(l, i):
    out = []
    for z in re.split(r'(?<=다)\.\s*|(?<=음)\.\s*|\s- |\s?[①-⑳•▶■□○●◆※]\s?', l):
        if len(z) < 8 or VETO.search(z) or prochk.collab(z): continue
        at = l.find(z)
        for m in A1.finditer(z):
            if re.search(r'거래 ?처|수요 ?처', m[0]) and re.search(r'원재료|원료|매입|구입|지급|지불|사용료|수입|펄프|외주|조달', l[max(0, at + m.start() - 260):at + m.end() + 160]): continue
            if re.search(r'확보|다변화|발굴', z[m.end():m.end() + 12]): continue
            t = z[m.end():m.end() + 300]; e = END.search(t, 2); out += list_after(t[:e.start()] if e else t, i, 's')
        for m in GIVE.finditer(z):   # 삼성전자, LG전자에 공급하고 있습니다: 바로 앞 이름들
            t = re.sub(r'\s*(?:등|및)?\s*(?:국내외?|해외|글로벌|유수|주요|다수|여러|완성차|대기업|대형|전문|반도체|디스플레이|자동차|조선|제조|업체들?|회사들?|기업들?|고객사?들?|메이커|의|OEM|\s)*$', '', z[max(0, m.start() - 220):m.start()])
            P = pieces(re.sub(r'(?<=[가-힣A-Za-z)])(?:와|과) (?=[가-힣A-Z(㈜])| 및 ', ', ', t))
            for n, p in enumerate(reversed(P)):
                w = clean(p).split(' ')
                if len(w) > 1 and re.search(r'[A-Za-z]', w[-1]) and re.search(r'[A-Za-z]', w[-2]): break
                if len(w) > 1: out.append({'n': '', 'cut': [' '.join(w[x:]) for x in reversed(range(len(w)))], 'w': '', 's': None, 'l': i, 'k': 'g'}); break
                q = clean(p)
                if good(q) != 1: break
                out.append({'n': q, 'w': '', 's': None, 'l': i, 'k': 'g'})
    return out
def read(text, sec=''):
    L = [re.sub(r'[ \t]+', ' ', x.strip()) for x in text.split('\n')]; out = []; i = 0; head = -99
    while i < len(L):
        if '|' not in L[i]:
            if HEAD.match(L[i]) and len(L[i]) < 45 and not re.search(r'관리|발굴|전략|매입', L[i]): head = i
            elif re.match(r'^[(\[]?(?:[가-하]|\d{1,2}|[①-⑳])[).\]]', L[i]) and len(L[i]) < 60 and not re.search(WHO, L[i]): head = -99
            out += sentence(L[i], i); i += 1; continue
        j = i
        while j < len(L) and '|' in L[j]: j += 1
        rows = [[c.strip() for c in x.split('|')] for x in L[i:j]]; a = 0
        while a < len(rows) and re.search(r'기준일|단위', ' '.join(rows[a])): a += 1
        if len(rows) - a >= 2 and not sec.startswith(('3.', '5.', '6.')):
            W = collections.Counter(map(len, rows[a:])).most_common(1)[0][0]; ok = [(x, r) for x, r in enumerate(rows) if x >= a and len(r) == W]
            if len(ok) >= 2 and W > 1:
                o = table([r for _, r in ok], 0, head > -1 and i - head < 14, sec)
                for z in o: z['l'] = i + ok[z['l']][0]
                out += o
        i = j
    seen, res = set(), []
    for z in out:
        k = (z['n'] or str(z.get('cut', '')), z['w'], z['s'])
        if k in seen and k[0]: continue
        seen.add(k); res.append(z)
    first = {}
    for z in res:
        if z['n'] and z['s'] is not None and first.setdefault(z['n'], z['s']) != z['s']: z['s'] = None
    return res, L
BUY = re.compile(r'^(?:주요 ?)?(?:원재료 ?)?(?:매입 ?처|구입 ?처|구매 ?처|조달 ?처|공급 ?처|공급 ?업체|매입 ?거래처|공급 ?사|공급 ?선)(?:명)?(?:\([^)]*\))?$')
def buys(text):   # 이 회사가 사 오는 곳 (상대 회사에게는 이 회사가 고객이에요)
    out = []; L = [re.sub(r'[ \t]+', ' ', x.strip()) for x in text.split('\n')]; i = 0
    while i < len(L):
        if '|' not in L[i]: i += 1; continue
        j = i
        while j < len(L) and '|' in L[j]: j += 1
        R = [(k, [c.strip() for c in L[k].split('|')]) for k in range(i, j)]; col = None
        for k, r in R:
            h = [x for x, c in enumerate(r) if BUY.match(c)]
            if h: col = (h[0], len(r)); continue
            if col and len(r) == col[1]:
                for p in pieces(r[col[0]]):
                    p = clean(p)
                    if good(p) == 1: out.append({'n': p, 'l': k, 'q': L[k][:260], 'w': next((c for c in r[:col[0]][::-1] if c and not re.fullmatch(r'[\d,.%\- ]+', c)), '')[:60]})
        i = j
    return out
SHORT = set('기아 대상 풍산 농심 오뚜기 효성 포스코 삼양사 세방 대한전선 심텍 이녹스 한화 두산'.split())   # 두세 글자 이름은 다른 회사와 겹칠 수 있어서 아는 것만
REV = lambda c, y: None
DESC = re.compile(r'소재(?=[\s글제원바배의다]|$|\S{0,8}(?:업체|기업|선주|선사))|업체|관련|비공개|비밀|미공개|유보|기재|공시|고객사|발주처|발주자|거래처|경영상|(?:선주사?|선사|제약사|제조사|의료기관|금융기관|건설사|통신사|운영사|개발사|유통사|완성차)$|^(?:국내|해외|미국|유럽|북미|중남미|남미|중국|일본|중동|아시아|아프리카|오세아니아|글로벌|동남아|대만|인도|독일|러시아).{0,20}(?:기업|회사|지역|그룹|법인|정부|업|파트너|사)$|^\W*$|^[A-Z] ?(?:사|社)|상대방|계약 ?상|당사|해당|^개인|에이전트$')
def dealwho(s):
    """공급계약 공시의 '계약상대' 칸 → (이름, 조달청 뒤의 실제 기관). 공시가 상대라고 적은 칸이라 이름 모양을 따로 따지지 않고, '국내 반도체 기업'처럼 이름을 가린 말만 빼요"""
    s = re.sub(r'\s+',' ',s or '').strip()
    m = re.match(r'조달청\s*[(（\[]?\s*(?:(?:실 ?)?수요 ?(?:기관|처)\s*[:：]?\s*)?([^)\]）]{2,40})',s)
    if m and len(s)>5: return '조달청',m[1].strip()
    m = re.search(r'(?:도급인|시행자|수탁자|발주자)\s*[:：]\s*([^:：]{3,40})$',s); s=m[1] if m else s
    s = re.sub(r'\s*\((?:이하|구|舊)[^)]*\)','',s); w = clean(s).rstrip(' ,.;') if not re.search(r'(?:Ltd|Inc|Co|Corp|LTD|INC|CO)\.[\s,;]*$',s) else re.sub(r'[\s,;]+$','',s)
    if not 2<=len(w)<=90 or DESC.search(re.sub(r'\([^)]*\)','',w)) or not re.search(r'[가-힣A-Za-z]{2}',w): return '',''
    return w,''
def main(src, deals, dst):
    global REV
    if REV('', '') is None: REV = prochk.revenue(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.environ.get('PROKR', '../public/prokr.js')))
    K = Known(src, deals); O = {}; B = []; DL = json.load(gzip.open(deals)); n = collections.Counter()
    for f in sorted(os.listdir(src)):
        x = json.load(gzip.open(os.path.join(src, f), 'rt', encoding='utf-8')); ys = [k for k, r in x['reports'].items() if r.get('biz')]
        if not ys: continue
        y = max(ys); a = []
        for t, s in x['reports'][y]['biz'].items():
            if t.startswith('3.'): B += [dict(z, buyer=f[:6], bn=x['name'], sec=t, no=x['reports'][y].get('no')) for z in buys(s)]
            r, L = read(s, t)
            for z in r:
                z['sec'] = t; z['q'] = L[z['l']][:260]; z['f'] = L[z['l']]
                if z['n'] and z['s'] is not None:
                    z['b'], z['bw'] = prochk.base(L, z['l'], z['s'], REV(f[:6], y[:4]), z['n'])
                    if z['b'] == 'x': z['s'] = None
                a.append(z)
        n['회사'] += 1; n['고객 있는 회사'] += any(z['n'] for z in a); n['이름 가린 회사'] += bool(a) and not any(z['n'] for z in a); n['줄'] += sum(bool(z['n']) for z in a); n['비중 있는 줄'] += sum(bool(z['n']) and z['s'] is not None for z in a)
        if a: O[f[:6]] = {'name': x['name'], 'year': y, 'no': x['reports'][y].get('no'), 'c': a}
    for v in O.values():
        for z in v['c']:
            if z['n']: K.add(z['n'])
    n = collections.Counter()
    for c, v in O.items():
        for z in v['c']:
            if 'cut' in z:
                if len(z['cut']) > 1 and re.match(r'(?:HD|SK|LG|GS|CJ|KB|HL|DB|LS|KG|한국|롯데|현대|삼성|한화|포스코|두산|\(주\)|㈜|주식회사) ', z['cut'][1]): z['cut'][:2] = z['cut'][1::-1]   # 앞말이 붙은 이름은 뒤에서부터 아는 회사 이름을 찾아요
                z['n'] = next((q for q in z.pop('cut') if good(q) == 1 and K.why(q)[:2] in ('co', 'la', 'de', 'go') and not (LAW.search(q) and re.search(r'[은는을를이가]\s', q))), ''); z['why'] = K.why(z['n']) if z['n'] else ''
            else: z['why'] = K.why(z['n']) if z['n'] else 'anon'
            if z['k'] == 'g' and z['why'] == 'en': z['why'] = ''
            if z['n'] and (norm(z['n']) == norm(v['name']) or z['why'] == 'co:' + c): z['why'] = 'self'
        A = [z for z in v['c'] if z['why'] not in ('', 'self', 'anon')]; n['회사'] += bool(A); n['줄'] += len(A); n['비중'] += sum(z['s'] is not None for z in A)
        for z in v['c']: n['까닭 ' + z['why'][:3]] += 1
    for v in O.values():   # 긴 문단이면 그 이름이 있는 문장부터
        for z in v['c']:
            t = z.pop('f', ''); i = t.find(z['n'][:12]) if z['n'] else -1
            if z['k'] != 't' and len(t) > 240 and i > 0:
                b = max([m.end() for m in re.finditer(r'다\.\s*|음\.\s*', t[:i])] or [0]); b = b if i - b < 200 else i - 120; z['q'] = ('…' if b else '') + t[b:b + 300].strip() + ('…' if b + 300 < len(t) else '')
    # 세 자료 겹치기: 사업보고서(r), 계약 공시(d), 상대 회사가 적은 사 오는 곳(b)
    M = collections.defaultdict(dict); nm = {c: v['name'] for c, v in O.items()}
    def put(c, name, code, src, d):
        k = 'co:' + code if code else norm(name)
        if code == c or not k: return
        e = M[c].setdefault(k, {'n': name, 'c': code, 'r': [], 'd': [], 'b': []})
        if len(name) < len(e['n']) and src == 'r': e['n'] = name
        e[src].append(d)
    for c, v in O.items():
        for z in v['c']:
            if z['why'] not in ('', 'self', 'anon'): put(c, z['n'], K.co.get(norm(z['n']), ''), 'r', [z['w'], z['s'], z['sec'], z['q'], z.get('b', '') if z['s'] is not None else '', z.get('m', 0) if z['s'] is not None else 0])
    for c, l in DL.items():
        for d in l:
            w, g_ = dealwho(d.get('who'))
            if d['kind'] != 'order' or d.get('cut') or not w: continue
            if not ((d.get('end') or '') >= '20250101' or (not d.get('end') and d['date'] >= '20240101')): continue
            put(c, w, K.co.get(norm(w), ''), 'd', [d['name'][:60] + (f' ({g_})' if g_ else ''), d['amt'], d['date'], d.get('end') or '', d['no']])
    if len(sys.argv) > 4:   # probuy.py가 읽은 사 오는 곳
        P = json.load(gzip.open(sys.argv[4])); B = [{'n': q, 'buyer': c, 'bn': v['name'], 'w': z['i'], 'sec': '3. 원재료 및 생산설비', 'q': z['q'], 'no': v['no']} for c, v in P.items() for z in v['b'] for q in z['s']]
    for z in B:
        s = K.co.get(norm(z['n']))
        if s and not LAW.search(z['n']) and re.fullmatch(r'[가-힣]{2,3}', norm(z['n'])) and norm(z['n']) not in SHORT: n['짧은 이름이라 뺌'] += 1; continue
        if s: put(s, z['bn'], z['buyer'], 'b', [z['w'], z['sec'], z['q'], z['no']])
    A = [e for v in M.values() for e in v.values()]; two = [e for e in A if sum(bool(e[k]) for k in 'rdb') >= 2]
    n['겹친 뒤 회사'] = len(M); n['겹친 뒤 고객'] = len(A); n['상장사 고객'] = sum(bool(e['c']) for e in A)
    for k, t in (('r', '보고서'), ('d', '계약'), ('b', '상대 보고서')): n[t] = sum(bool(e[k]) for e in A); n['회사 ' + t] = sum(any(e[k] for e in v.values()) for v in M.values())
    n['두 곳 이상'] = len(two)
    json.dump({'raw': O, 'cust': M, 'buys': B}, gzip.open(dst, 'wt', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); print(dict(n))
if __name__ == '__main__': main(*sys.argv[1:4])
