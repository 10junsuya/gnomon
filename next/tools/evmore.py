#!/usr/bin/env python3
"""공시 표의 칸에는 없고 본문 글에만 있는 것 → src/evmore.json. 읽는 말은 src/evmore.js
{asof, term: {접수번호: [달 수, 원문 조각]} 끝나는 날 칸이 빈 공급계약의 기간(한진중공업홀딩스 도시가스 240개월),
 gift: {접수번호: 원문} 돈을 내지 않고 받는 자기 주식(무상수증), own: {접수번호: [새 최대주주가 될 곳, 바뀌는 날, 계약이 깨졌다는 정정사유]}, suer: {접수번호: 소송을 낸 쪽}, say: {접수번호: 거래소 안내나 회사의 답에서 이 회사 이야기만},
 ext: {접수번호: 1 있던 보증과 대여의 기간만 늘림, 2 늘린 몫과 새 몫이 섞임, 3 있던 빚을 갈아타면서 새로 맺은 보증},
 gone: {접수번호: 1} 고친 글에 없어졌다고 적은 보증(세종메디칼), pref: {접수번호: 1} 보통주가 아닌 주식만 새로 파는 유상증자,
 am: {접수번호: [억 원, 원문 조각]} '그 밖의 경영사항' 본문에 적힌 금액}
python3 -B tools/evmore.py <events-doc-kr>   시험: node tools/test_evmore.mjs"""
import gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); PUB = H + '/../public/evx/'
NEAR = re.compile(r'계약 ?기간|공급 ?기간|공급 ?개시|상업 ?운전|계약 ?금액|운영 ?기간|거래 ?기간|유효 ?기간|종료일|계약일|체결일|준공')
def term(t):
    b = None
    for m in re.finditer(r'(?<![\d.,])(\d{1,3})\s*(개월|년)\s*(간|동안|이며|으로|이고|까지|입니다|이다|\)|,|간의|이 되는)?', t):
        n = int(m[1]) * (12 if m[2] == '년' else 1); z = t[max(0, m.start() - 70):m.end() + 40]
        if m[2] == '년' and (not m[3] or m[3] in ('까지', ',', ')') and not NEAR.search(t[max(0, m.start() - 25):m.start()]) or len(m[1]) > 2): continue
        if not 2 <= n <= 480 or not NEAR.search(z) or re.search(r'최근 ?\d|유예|하자|보증 ?기간|담보|연장(?! ?가능)|갱신|이내|평균|유보|비밀|통지', z[40:]): continue
        if b is None or n > b[0]: b = [n, re.sub(r'\s+', ' ', z).strip()[:140]]
    return b
def real(t, x, s, e):
    """계약 기간 칸보다 짧게 일한다고 적은 것: 이름의 '(2028~2031년도)'나 본문의 '총 4년간'. [달 수, 첫 해 또는 '', 원문] (엘앤에프 LFP: 칸은 2026년 11월부터, 공급은 2028년부터 네 해)"""
    m = re.search(r'(20[2-4]\d)\s*년?도?\s*[~∼–-]\s*(20[2-4]\d)\s*년', t or ''); box = (int(e[:4]) - int(s[:4])) * 12 + int(e[4:6]) - int(s[4:6]) + 1; y = f'{m[1]}' if m else ''; n = (int(m[2]) - int(m[1]) + 1) * 12 if m else 0; q = m[0] if m else ''
    k = re.search(r'(?:계약|공급|금액)[^.]{0,30}총\s*(\d{1,2})\s*년\s*(?:간|동안)[^.\n]{0,60}', x)
    if k and not re.search('최근|연장|유예|하자|보증', k[0]): n = n if n and n != int(k[1]) * 12 and n < box else int(k[1]) * 12; q = q or k[0][:80]
    return [n, y, re.sub(r'\s+', ' ', q)] if 12 <= n <= box - 6 else None
def renew(t):
    """새로 딴 계약이 아니라 있던 계약이 저절로 한 해 더 이어진 것 (CJ씨푸드 1,711억). 조항만 적은 것과 앞으로의 계획은 세지 않는다"""
    for m in re.finditer(r'자동 ?(?:으로 ?)?(?:연장|갱신)(?:에 ?따|되어|된|하는 ?건|됨|함)', t):
        if not re.search(r'경우|없으면|않으면|않는 ?한|통보|의사 ?표시|가능|조항|단위로', t[max(0, m.start() - 70):m.start()][-70:]) and not re.search(r'된다|될 ?수', t[m.start():m.end() + 6]): return 1
    return 0
WON = re.compile(r'(?:(\d[\d,.]*)\s*조\s*)?(?:(\d[\d,.]*)\s*억\s*)?(?:원|\(원\))|(\d{1,3}(?:,\d{3}){3,})\s*원?')
KEY = re.compile(r'(?:공사 ?예정 ?금액|낙찰 ?금액|공사 ?금액|계약 ?금액|출자 ?금액|투자 ?금액|발행 ?금액|전자등록 ?총액|거래 ?금액|매매 ?대금|금액)[^.]{0,30}')
def money(t):
    for k in KEY.finditer(t):
        z = t[k.start():k.start() + 90]
        for m in WON.finditer(z):
            if re.search(r'\$|\b[A-Z]{3} ?(?:\d|$)|전체|지급일정|최근|총 (?:공사|도급|계약)', z[:m.start()]): return None   # 달러 금액, 다른 회사 몫까지 더한 금액은 쓰지 않는다
            f = lambda x: float(x.replace(',', '').rstrip('.')) if x else 0
            v = int(m[3].replace(',', '')) / 1e8 if m[3] else f(m[1]) * 1e4 + f(m[2])
            if v >= 1: return [round(v, 1), re.sub(r'\s+', ' ', z)[:90]]
    return None
def cells(t): return [[c.strip() for c in l.split('|')] for l in t.split('\n') if '|' in l]
def buyer(t):
    """최대주주가 바뀌는 주식 계약: 새 최대주주가 될 곳, 바뀌는 날, 정정사유의 해제"""
    C = cells(t); i0 = max([k for k, l in enumerate(t.split('\n')) if re.search(r'1\. 계약 당사자', l)] or [0]); body = '\n'.join(t.split('\n')[i0:]); C2 = cells(body); w = d = r = ''
    for c in C2:
        if re.search(r'변경 ?예정 ?최대주주$', c[0]) and not w: w = next((z for z in c[1:] if len(re.findall('[가-힣A-Za-z]', z)) > 1 and not re.search('변경 ?예정', z)), '')
        if re.search(r'변경 ?예정 ?일자', ' '.join(c[:2])) and not d: m = re.search(r'(20\d\d)[-년. ]+(\d{1,2})[-월. ]+(\d{1,2})', ' '.join(c)); d = f'{m[1]}{int(m[2]):02d}{int(m[3]):02d}' if m else ''
    for c in C[:12]:
        if re.search('정정사유', c[0]) and re.search(r'해제|해지|무산|철회|종결 ?불발', ' '.join(c[1:])): r = c[1][:80]
    return [w[:40], d, r]
def suer(t):
    """소송을 낸 쪽. 이름을 가린 곳은 가린 그대로"""
    for c in cells(t):
        if re.search(r'^\d?\.? ?원고', c[0]):
            w = next((z for z in c[1:] if z and z != '-' and not re.search('원고|신청인', z)), ''); w = re.sub(r'\s+', ' ', w); return w if 1 < len(w) <= 60 else ''
    return ''
def pref(t):
    """보통주는 없고 기타주식(종류주식)만 새로 파는가"""
    a = b = 0
    for c in cells(t):
        if re.match(r'1\. ?신주의 종류와 수', c[0]) and len(c) > 2:
            n = re.sub(r'\D', '', c[2]); n = int(n) if n else 0
            if '보통' in c[1]: a = n
            elif re.search('기타|종류', c[1]): b = n
    return b if b and not a else 0
def mdk(y, m, d): return f'{int(m)}월 {int(d)}일'
def mark(title, t):
    """거래소 안내의 규정 풀이 뒤에 있는 이 회사 이야기만 한 문장으로. 규정부터 옮기면 정작 며칠째인지가 잘렸다"""
    x = re.sub(r'\s+', ' ', t); D = r"['‘’]?(\d\d)\.(\d{1,2})\.(\d{1,2})"
    m = re.search(D + r' ?현재 (종가|시가총액) ?([\d,.]+억? ?원) 미만인 상태가 연속하여 (\d+) ?매매거래일', x); n = re.search(D + r'부터 (\d+) ?매매거래일 지속될 경우 관리종목(으로 지정될 수|(?:으로)? ?지정 ?사유가 추가될 수)', x)
    if m and n and '우선주' not in title: return f"{'주가' if m[4] == '종가' else '시가총액'}가 {m[5].replace('억원', '억 원')}에 못 미친 날이 {mdk(*m.group(1, 2, 3))}까지 {m[6]}거래일 이어졌어요. {mdk(*n.group(1, 2, 3))}부터 {n[4]}거래일 더 이어지면 {'관리종목이 될 수 있어요' if '될 수' in n[5] and '추가' not in n[5] else '관리종목으로 지정할 까닭이 하나 더 늘 수 있어요'}".replace('주가가 ', '주가가 ').replace('시가총액가', '시가총액이')
    k = re.search(r'20(\d\d)\. ?(\d{1,2})\. ?(\d{1,2})\.? ?현재 동사 보통주권의 (상장시가총액|시가총액|종가|주가)[이가] ?([\d,]+억? ?원)[에을] ?미달하는 상태가 (\d+)일 ?\(매매거래일 ?기준\) ?간 ?계속', x); j = re.search(r'상태가 (\d+)일 ?\(매매거래일 ?기준\) ?간 ?계속되는 경우', x)
    if k: return f"{'주가가' if k[4] in ('종가', '주가') else '시가총액이'} {k[5].replace('억원', '억 원')}에 못 미친 날이 {mdk(*k.group(1, 2, 3))}까지 {k[6]}거래일 이어졌어요" + (f'. {j[1]}거래일이 되면 관리종목이 돼요' if j else '')
    a = re.search(D + r'[^가-힣]{0,3}자로 (종가|시가총액)가? ?이? ?([\d,.]+억? ?원) 미달', x) or re.search(D + r'자로 (종가|시가총액)[^.]{0,6}([\d,.]+억? ?원) 미(?:달|만)', x); b = re.search(D + r'\(정규장 종료후\) 현재', x); c = re.search(r'경과일수 ?: ?(\d+)일', x); d = re.search(r'이상 ?연속 ?충족일수 ?: ?(\d+)일 ?\(해제요건 ?: ?연속하여 (\d+)일', x)
    ten = re.search(r'미만인 일수가 (\d+)일 ?연속', x)
    if a and b and c and d and '우선주' not in title: return (f"{mdk(*a.group(1, 2, 3))} 관리종목이 된 뒤 {mdk(*b.group(1, 2, 3))}까지 {c[1]}거래일이 지났어요. {'주가' if a[4] == '종가' else '시가총액'}가 {a[5].replace('억원', '억 원')}을 이어서 넘긴 날은 {d[1]}일이에요. {d[2]}일을 이어서 넘겨야 관리종목에서 벗어나고, 못 넘기면 상장폐지가 될 수 있어요" + (f". 기준에 못 미친 날이 {ten[1]}일 이어져도 상장폐지가 될 수 있어요" if ten else '')).replace('시가총액가', '시가총액이')
    return ''
def answer(t):
    """주가가 크게 움직인 까닭을 물은 데 대한 답: 규정을 옮긴 앞머리를 빼고, 검토 중이라고 적은 일만"""
    x = re.sub(r'\s+', ' ', t); L = list(re.finditer(r'(?:진행|검토|추진) ?중인 ?사항(?: ?또는 ?(?:검토|진행) ?중인 ?사항)?\s*[\]\)■:>-]*\s*(?=[-\d·■]|\S)', x)); L = [m for m in L if not re.match(r'외에|에 ?대|이 |은 |의 |을 |및 |으로|\.', x[m.end():m.end() + 4])]
    if L:
        z = x[L[-1].end():]; z = re.sub(r'^(?:[-·\s]|\d[.)])+', '', z); z = re.split(r'(?<=[다함음임])\.? (?=- |\d[.)]|■|\[|향후|상기|당사는 상기|※|\(주|추후|이와 관련|현재까지 (?=구체|확정)|현재 (?=구체|확정)|\(공시책임자)|(?:당사는 )?추후 |\(공시책임자', z)[0].strip(' .-')
        if 15 < len(z) <= 190 and re.search('[다함음임]$', z) and '규정 제' not in z: return f'회사가 검토하고 있다고 답한 일: {z}'
    if re.search(r'(?:중요한 ?(?:공시)?(?:사항|정보)[은는이가]? ?(?:없|존재하지)|공시할 중요한 정보는 없|확정된 공시규정상 중요한 공시사항이 없)', x) and not re.search(r'(?:아래|다음)[^.]{0,30}(?:사항|내용) ?(?:을 ?제외|외에)', x): return '회사의 답: 따로 알릴 중요한 일은 없다고 함'
    return ''
def ext(t, ti=''):
    """보증이나 대여가 새것인가, 있던 것을 늘린 것인가. 1 기간만 늘림, 2 늘린 몫과 새 몫이 섞임, 3 있던 빚을 갈아타면서 새로 맺음, 0 새것이거나 적지 않음 (영원무역 SCOTT, 서진시스템, KH바텍, DL이앤씨)"""
    e = n = r = 0; lend = '대여' in ti; x0 = re.split(r'\n[^\n]{0,4}(?:채무자의 요약|상대회사의 요약|채무자별|\[?채무자에 관한|※ ?관련 ?공시|구분 \| 거래)', t)[0]
    if re.search(r'(?:대여기간|대여금|보증기간|담보제공|채무보증)? ?연장\)', x0[:200]): e = 1
    for x in re.split(r'(?<=[다음임건]\.)\s|(?<=[다음임건]) (?=\d\)|- )|\n|\|', x0):
        x = re.sub(r'\s+', ' ', x).strip()
        if re.search(r'될 ?수|수 ?있|위임|경우|시에는|연장 ?시|필요 ?시|자동 ?연장|연장 ?예정|연장이 가능|상환 ?또는 ?만기 ?연장|조기상환', x) and not re.search('연장(?:하는|에 ?따른|의) ?건', x): continue
        if re.search(r'(?:기존|이미|기 ?공시|공시한|만기|기간|기한|여신|대출|차입금?|채무|보증|담보|약정|대여금?|종료일)[^.]{0,60}(?:연장|갱신|재약정)|연장 ?공시|재연장|^\(?연장\)?$', x): e = 1
        if re.search(r'신규 ?(?:대여|채무보증|차입|보증|담보|자금|구매|대출|약정)|\[신규|\(신규\)|^신규$|신규 ?\d|추가 ?대여|증액', x) and not re.search(r'신규[^.]{0,20}(?:아닌|아니|없|않)|추가[^.]{0,14}(?:없|않)|증액 ?없이|신규 ?(?:사업|시설|법인|수주|설비)|신규 ?대출을 하면|상환 후, ?신규|연장에 ?따른 ?신규|이사회 ?결의\s*\d?|이율|총 ?잔액|감액', x): n = 1
        if re.search(r'대환|차환|리파이낸싱|Refinancing|상환 후, ?신규 차입|(?:본|이번) 채무보증으로 대체', x): r = 1
    if e: return 2 if n else 1
    return 3 if r and not lend else 0
# 원문을 읽고 바로잡은 것
EXT = {'20261105900930': 1, '20261216900756': 1, '20261209900643': 1, '20261130901108': 1, '20260929900718': 3, '20260930900806': 2, '20261210900442': 0, '20261210900441': 0, '20260706800692': 1, '20261102900718': 1, '20261006900265': 0, '20261029800461': 0, '20261029800467': 0, '20260812900726': 0, '20260904800510': 0, '20260904800542': 0, '20260812800576': 0, '20261218900890': 0,
  '20260814803529': 3, '20260929800539': 2, '20261218900564': 0, '20260910900409': 1, '20260812800966': 2, '20260903900284': 0, '20261215801600': 0, '20261125900786': 1, '20261216900756': 1}
def gone(t):
    """고쳐 낸 글이 이 보증이 없어졌다고 하나. 앞으로 없어질 것, 다른 보증이 없어진 것, 금액이나 기간만 고친 것은 아니다 (롯데에너지머티리얼즈, 아난티, 다산네트웍스)"""
    h = re.split(r'\n[^\n]{0,4}1\. (?:채무자|원채무자|상대)', t)[0]; r = next((l for l in h.split('\n') if re.match(r'\d\. ?정정사유', l)), '')
    if re.search('확정|증액|연장|변경 ?계약', r) and not re.search('해소|해지|상환|소멸', r): return False
    return any(re.search(r'해소 ?완료|해소되|해소됨|전액 ?상환|보증 ?해지|책임 ?소멸', x) and not re.search(r'해지 ?시|완료 ?시|예정(?!이었)|해소되는 ?(?:날|때|시점)|될 ?경우|되는 ?경우', x) for x in re.split(r'(?<=[다음임]\.)\s|\n|\|', h))
def gam(t):
    """자본준비금을 줄여 만든 돈으로 주는 배당(감액배당)인가. 1 그렇다, 2 일부만. 다른 배당 이야기를 옮긴 것은 아니다"""
    for x in re.split(r'(?<=[다음임]\.)\s?|\n|\|', re.sub(r'[ \t]+', ' ', t)):
        if not re.search(r'자본 ?준비금|주식발행초과금|감자차익', x) or not re.search(r'재원|비과세|과세 ?(?:대상|소득)|감액 ?배당', x) or re.search(r'하지 ?않은 ?배당|예정인 경우|별도 ?공시|결산배당\(감액배당\)', x): continue
        return 2 if re.search(r'과세 ?대상 ?배당금? ?(?:액|총액)? ?:', t) or re.search(r'중 ?[\d,.]+ ?원[은이을]|총액의 ?\d+ ?%|(?:총액|배당금)[^.]{0,8} 중 |일부는|와 [^.]{0,14}이익잉여금을 재원|과 [^.]{0,24}이익잉여금을 재원', x) else 1
    return 0
def lim(t, w):
    """단기차입금 증가: 1 빌린 돈이 아니라 빌릴 수 있는 한도, 2 한도가 일부 섞임, 0 그 밖 (SK증권 4,000억)"""
    if re.search(r'한도', w) and not re.search(r'보증 ?한도', w): return 1
    r = 0
    for x in re.split(r'(?<=[다음임]\.)\s|\n|\||(?<=[다음임]) ?- |- (?=상기)', re.sub(r'당좌 ?차월 ?(?:등 ?)?한도', '', t)):
        if '한도' not in x or re.search(r'보증 ?한도|차입 ?전|잔액 ?및|반납|해지', x): continue
        if re.search(r'포함|일부', x) and re.search(r'차입', x): r = r or 2
        elif re.search(r'실제 ?차입 ?(?:금)?액[이과]? ?(?:아닌|상이)|실제 ?차입[^.]{0,14}(?:아닌|아니)|(?:발행|차입|약정) ?한도(?:\(잔액 기준\))?(?:를|의|에)? ?(?:승인|증가|증액|내부 승인|반영|설정)|차입금액(?:\(원\))?[은는] ?[^.]{0,10}한도|약정에 따른 한도|환산한 한도 ?총액|한도 ?설정 ?금액', x): r = 1
    return r
def main(dc):
    SP = {}; RN = {}; T, G, A, O, S, F, U, N, R, J, LM, asof = {}, {}, {}, {}, {}, {}, {}, {}, {}, {}, {}, ''
    for f in sorted(os.listdir(PUB)):
        c = f[:-3]; s = open(PUB + f, encoding='utf8').read(); X = json.JSONDecoder().raw_decode(s[s.index(']=') + 2:])[0]; asof = max(asof, X['d']); p = f'{dc}/{c}.json.gz'
        L = [i for i in X['i'] if i['ty'] in ('loan', 'con', 'buy', 'etc', 'own', 'law', 'paid', 'guar', 'mkt', 'div')]
        if not L or not os.path.exists(p): continue
        D = json.loads(gzip.open(p).read())
        for i in L:
            t = (D.get(i['no']) or ['', '', ''])[2]
            if not t: continue
            if i['ty'] == 'loan' and (b := lim(t, ' '.join(x[1] for x in i.get('raw') or [] if x[0] in ('차입 목적', '차입 형태')))): LM[i['no']] = b
            if i['ty'] == 'con' and not i.get('end') and (b := term(t)): T[i['no']] = b
            if i['ty'] == 'con' and re.fullmatch(r'20\d{6}', i.get('end') or '') and (b := real(i['t'], t, i.get('s') or i['d'], i['end'])): SP[i['no']] = b
            if i['ty'] == 'buy' and (m := re.search(r'취득방법[^\n]{0,60}무상 ?(?:수증|취득|증여)|무상 ?수증[^\n]{0,60}', t)): G[i['no']] = re.sub(r'\s+', ' ', m[0])[:100]
            if i['ty'] == 'etc' and re.search('최대주주의? ?변경을 ?수반하는 ?주식(?: ?및 ?경영권)? ?(?:매매|양수도|양도)', i['t']) and (m := re.search(r'(?:매수인|양수인|매수자) ?\d?\)? ?[:：은] ?([^\n,|]{2,40}?)(?= ?(?:\(|나\.|[-–·②2]|주식 ?수|이하|$|\n| 외|3\)|3\.))', t)): O[i['no']] = [m[1].strip(' -'), '', ''] if len(re.findall('[가-힣A-Za-z]', m[1])) > 1 else ['', '', '']
            if i['ty'] == 'etc' and (b := money(t)): A[i['no']] = b[:1]
            if i['ty'] == 'mkt' and i['d'] >= '20260101' and (b := mark(i['t'], t)) or i['ty'] == 'etc' and '시황변동' in i['t'] + D[i['no']][1] and (b := answer(t)): N[i['no']] = b
            if i['ty'] == 'own' and re.search('양수도', D[i['no']][1]) and any(z := buyer(t)): O[i['no']] = z
            if i['ty'] == 'law' and i['d'] >= '20260101' and not i['t'].startswith('벌금') and (b := suer(t)): S[i['no']] = b
            if i['ty'] == 'guar' and i['no'] >= '20260101' and (b := EXT.get(i['no'], ext(t, D[i['no']][1]))): R[i['no']] = b
            if i['ty'] == 'guar' and '정정' in D[i['no']][1] and gone(t): U[i['no']] = 1
            if i['ty'] == 'div' and i['d'] >= '20250101' and (b := gam(t)): J[i['no']] = b
            if i['ty'] == 'paid' and pref(t): F[i['no']] = 1
            if i['ty'] == 'con' and i['no'] >= '20250101' and renew(t): RN[i['no']] = 1
    json.dump({'asof': asof, 'term': T, 'gift': G, 'am': A, 'own': O, 'suer': S, 'pref': F, 'gone': U, 'say': N, 'ext': R, 'gam': J, 'lim': LM, 'span': SP, 'ren': RN}, open(H + '/../src/evmore.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print(asof, '기간', len(T), '무상', len(G), '본문 금액', len(A), '새 최대주주', len(O), '소송을 낸 쪽', len(S), '우선주', len(F), '없어진 보증', len(U), '거래소 안내와 답', len(N), '기간을 늘린 보증', len(R), '감액배당', len(J), '빌릴 한도', len(LM))
if __name__ == '__main__': main(sys.argv[1].rstrip('/'))
