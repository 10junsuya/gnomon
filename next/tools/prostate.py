#!/usr/bin/env python3
"""회사가 지금 놓인 처지: 회생, 부도, 파산, 채권단 관리, 상장폐지 심사, 거래정지, 관리종목, 감사인의 의견(의견거절, 한정), 계속기업 불확실성 → src/prostate.json
쓰는 곳은 src/prostate.js 의 stateOf(t) 하나다(개요 맨 위 한 줄, 대본, 질문이 같이 쓴다).
공시는 제목을 때 차례로 읽어 마지막 처지를 정한다. 자회사, 출자 법인, 보증 선 법인의 일은 넣지 않는다. 의견은 정기보고서의 '회계감사인의 감사의견' 표에서 가장 최근에 의견이 적힌 줄.
python3 prostate.py <보고서 글 폴더> <공시 목록 폴더(events-kr/list)>"""
import collections, datetime, glob, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); _s = open(H + '/../public/prokr.js', encoding='utf8').read(); P = json.loads(_s[_s.index('{'):_s.rindex('}') + 1])['co']
OTHER = re.compile(r'자회사|종속회사|출자법인|피보증|담보제공|회생담보권')
sq = lambda t: re.sub(r'\s+', '', re.sub(r'^(?:\[[^\]]*\])+', '', t.strip()))
# (갈래, 단계 규칙, 단계 이름, 끝났나). 위에서부터 첫 번째
RULE = [(g, re.compile(r), s, e) for g, r, s, e in [
    ('reorg', r'회생절차개시신청기각|회생절차개시신청사유해소|회생절차개시신청취하|개시신청취하', '신청이 받아들여지지 않았거나 거둬들임', 1), ('reorg', r'^회생절차종결결정', '종결', 1), ('reorg', r'^회생절차폐지결정', '폐지 결정', 0),
    ('reorg', r'^회생절차종결신청', '종결 신청', 0), ('reorg', r'^회생계획인가', '계획 인가', 0), ('reorg', r'^회생절차개시결정', '개시 결정', 0), ('reorg', r'^(?:주요사항보고서\()?회생절차개시신청', '개시 신청', 0),
    ('broke', r'^파산신청기각|파산신청.*취하|파산신청사유해소', '신청이 받아들여지지 않았거나 거둬들임', 1), ('broke', r'^파산선고', '선고', 0), ('broke', r'^파산신청', '신청', 0),
    ('dish', r'^(?:주요사항보고서\()?부도발생|1차부도발생|당좌거래정지', '발생', 0),
    ('miss', r'원리금미지급.*해소', '갚음', 1), ('miss', r'원리금미지급', '발생', 0),
    ('bank', r'채권은행등의관리절차(?:중단|해제|종료)', '끝남', 1), ('bank', r'^(?:주요사항보고서\()?채권은행등의관리절차개시(?!신청)', '시작', 0),
    ('list', r'상장유지결정|실질심사대상제외|심사대상제외결정|상장폐지사유해소\)?$|실질심사미해당|사유발생해소', '상장 유지', 1), ('list', r'미진행|지속안내', None, 0), ('list', r'상장폐지우려', '상장폐지 우려 안내', 0), ('list', r'정리매매보류', '상장폐지가 정해졌지만 정리매매는 멈춤', 0), ('list', r'정리매매', '상장폐지, 정리매매', 0), ('list', r'효력정지가처분', None, 0),
    ('list', r'상장폐지결정(?!.*이전상장)|상장폐지여부결정결과', '상장폐지 결정', 0), ('list', r'이의신청.*개선기간부여|개선기간부여|개선기간재부여', '개선기간', 0), ('list', r'개선기간종료', '개선기간이 끝나 다시 심사', 0), ('list', r'(?:상장폐지|상장유예).*이의신청', '상장폐지 통보에 이의신청', 0),
    ('list', r'상장적격성실질심사대상결정(?!기한)|실질심사대상결정\)', '실질심사 대상으로 결정', 0), ('list', r'실질심사.*(?:기한안내|사유발생|사유추가|관련안내)|상장폐지사유발생|상장폐지기준해당|형식적상장폐지ㆍ', '심사 사유가 생김', 0),
    ('mgmt', r'관리종목지정사유해소|관리종목해제', '해제', 1), ('mgmt', r'^내부결산시점관리종목지정|관리종목지정사유발생', '지정 사유가 생김', 0), ('warn', r'관리종목지정우려|관리종목지정사유추가우려', '우려 안내', 0)]]
STOP = re.compile(r'상장폐지|실질심사|회생|파산|투자자보호|개선기간|감사의견|횡령')   # 영업정지와 관리종목 사유로 멈춘 것은 알린 뒤 저절로 풀리고 공시가 없다
# 회사가 스스로 낸 '상장폐지결정 효력정지 가처분' 공시. 신청했다는 것은 거래소가 이미 상장폐지를 결정했다는 뜻이다 (뉴인텍, 형지I&C)
COURT = re.compile(r'상장폐지(?:결정)?.{0,3}효력정지.{0,3}가처분')
def court(b): return None if not COURT.search(b) or '주주총회' in b else '상장폐지 결정의 효력이 멈춤' if '인용' in b else '상장폐지 결정에 낸 가처분이 끝남' if re.search('기각|각하|취하', b) else '상장폐지 결정에 가처분 신청'
MARKET = re.compile(r'기타시장안내|주권매매거래정지|내부결산시점|반기검토|투자유의안내|상장적격성')   # 거래소가 적은 것만. '상장폐지결정'은 해외 증권시장이나 이전 상장이고(삼성전자, 엘앤에프), 이의신청은 가처분에도 쓴다(가비아)
def read(E, now):
    """E [(날짜, 번호, 제목)] → {갈래: [단계, 날짜, 번호, 끝났나, 처음 날짜, 처음 번호, 제목]}"""
    S = {}; halt = None; sub = {}; bare = None
    for d, no, t in sorted(E):
        b = sq(t)
        core = re.sub(r'\(.*', '', re.sub(r'^주요사항보고서\(', '', b)); fix = '정정' in t.split(']')[0] and t.strip().startswith('[')
        if OTHER.search(b): sub[core] = 1; continue
        if fix and sub.get(core): continue   # 자회사 일을 고친 공시는 제목에서 '(자회사의 주요경영사항)'이 빠진다 (HDC)
        if not fix: sub.pop(core, None)
        m = re.match(r'주권매매거래정지(해제|기간변경)?(?:\((.*)\))?$', b)
        if m:
            if m[1] == '해제':
                if halt: halt = None; S['halt'] = ['풀림', d, no, 1, S['halt'][4], S['halt'][5], t]
            elif not m[2] and not m[1]: bare = [d, no]   # 까닭 없이 멈춤. 기간을 바꾸는 공시가 이어지면 오래 멈춘 것이다 (주가 미달 상장폐지)
            elif (m[2] and STOP.search(m[2]) and '우선주' not in m[2]) or not m[2] and (bare or halt):
                if bare and not halt: S['halt'] = ['정지', *bare, 0, *bare, t]; halt = 1; bare = None
                f = S['halt'] if halt else None; S['halt'] = ['정지', d, no, 0, f[4] if f else d, f[5] if f else no, t]; halt = 1
        w = court(b)
        if w and not MARKET.match(b):
            o = S.get('list'); live = o and not o[3]
            if not (w.endswith('신청') and live and o[0] in ('상장폐지가 정해졌지만 정리매매는 멈춤', '상장폐지 결정의 효력이 멈춤', w)) and not (live and o[0] == '상장폐지, 정리매매' and not w.endswith('멈춤')): S['list'] = [w, d, no, 0, o[4] if live else d, o[5] if live else no, t]
            continue
        for g, r, s, e in RULE:
            if not r.search(b) or g in ('list', 'mgmt', 'warn') and (not MARKET.match(b) or '우선주' in b): continue
            if s is None: break
            o = S.get(g); live = o and not o[3]
            if e and not o: break   # 시작을 못 본 일의 끝은 말하지 않는다
            if g == 'list' and live and s in ('심사 사유가 생김', '상장폐지 우려 안내') and o[0] != s and o[0] != '상장폐지 우려 안내': break   # 사유가 하나 더 붙은 것이지 앞 단계로 돌아간 것이 아니다
            if g == 'reorg' and live and s == '개시 신청' and o[0] != s: break
            if g in ('reorg', 'broke', 'dish', 'miss', 'bank') and live and o[0] == s: break   # 정정, 되풀이
            S[g] = [s, d, no, e, o[4] if live or e else d, o[5] if live or e else no, t]; break
    # 상장폐지 심사가 끝나지 않았는데 거래만 풀린 것은 그대로. 상장 유지로 끝났으면 지정 사유도 그 일로 본다
    old = (datetime.date(int(now[:4]), int(now[4:6]), int(now[6:])) - datetime.timedelta(days=365)).strftime('%Y%m%d')
    half = (datetime.date(int(now[:4]), int(now[4:6]), int(now[6:])) - datetime.timedelta(days=150)).strftime('%Y%m%d')
    return {g: v for g, v in S.items() if (v[1] >= old if v[3] or g in ('mgmt', 'dish', 'broke', 'miss') else v[1] >= half if g == 'warn' or g == 'list' and v[0] in ('심사 사유가 생김', '상장폐지 우려 안내') else True)}
NO = re.compile(r'^(?:[-–—―\s.]*|해당 ?사항 ?(?:이 ?)?없음.*|해당 ?없음.*|미해당|없음|N/?A|예외사항 ?없음|비해당|X|x|특이사항 ?없음.*|적정.*|\(\*.*|주\d?\).{0,3})$')
_no = NO.match
class _N:   # 따옴표, 줄표를 붙이거나 '없슴'으로 적은 '해당사항 없음'도 없는 것이다 (무림P&P, 케이티알파)
    def match(s, x): z = re.sub(r'^[\s"\'“”‘’\-–－―·.(\[]+|[\s"\'“”‘’)\].]+$', '', x or '').replace('없슴', '없음'); return True if not z else _no(z) or re.match(r'(?:해당|특이|기재|별도)? ?(?:사항|사업|내용)?(?:이|은)? ?(?:없음|없습니다|없다)', z)
NO = _N()
def doubt(v, T):
    """'계속기업 관련 중요한 불확실성' 칸의 글이 정말 그 말인가. 칸이 밀려 다른 이야기가 들었거나 감사인의 책임을 옮긴 상투 문장이면 아니다. '해당, O, 주석 참조'처럼 짧으면 보고서의 다른 글에서도 확인한다"""
    z = re.sub(r'\s', '', v)
    if re.search('여부에대하여결론|존재하는지여부', z): return False
    if re.search('계속기업|존속|영업손실|순손실|결손|잠식|초과|재무구조|회생|유동성|기한이익', z): return True
    if re.fullmatch(r'[OoＯ○◯●✓Vv예]|해당(?:됨|함|사항있음)?|있음|존재(?:함)?|기재됨', z): return True
    return any('의견변형사유' not in l.replace(' ', '') and re.search(r'계속기업[^|]{0,80}(?:불확실|의문)|존속[^|]{0,40}의문', l) for l in T)
DAY = re.compile(r"(20\d\d)\s?[년.]\s?0?(\d{1,2})\s?[월.]\s?0?(\d{1,2})\s?일?")
def named(L):
    """보고서 글에 적힌 관리종목 지정: [날짜, 줄, 글]. 지정은 거래소가 바로 해서 공시 목록에 없다. 해제됐다고 적혀 있으면 None"""
    best = None
    for i, l in enumerate(L):
        for m in re.finditer(r'관리종목 ?(?:으로|에)? ?(?:지정(?:되었|됐|된 상태|되어 있|된 바|됨에|이 되었|됨)|지정 ?중)', l):
            a = l[max(0, m.start() - 260):m.start()]; b = l[m.end():m.end() + 260]; q = re.split(r'(?<=다)\.', a)[-1]
            if re.search(r'(?:종속|관계|자)회사인|최대주주인|관계회사|피투자|동사는|주식회사 [가-힣]+(?:은|는)', q) or not re.search('당사|회사|지배기업|연결실체|보통주|주권', a) or re.search(r'관리종목(?:에서|이| 지정이?) ?(?:해제|해소|탈피)(?!를| ?되지| ?요건| ?여부|하기)|지정 ?사유가? ?해소됨', b): continue
            D = [f'{x[1]}{int(x[2]):02d}{int(x[3]):02d}' for x in DAY.finditer(q)] or [f'{x[1]}{int(x[2]):02d}{int(x[3]):02d}' for x in DAY.finditer(b[:60])]
            if D and D[-1] >= '20250701' and (best is None or D[-1] > best[0]): best = [D[-1], i + 1, l[max(0, m.start() - 200):m.end() + 60].strip()]
    return best
WHO = re.compile(r'거래소|공시위원회|시장위원회|기업심사위원회|채무자가?')
def delist(L):
    """보고서 글에 적힌 상장폐지 결정: [단계, 날짜, 줄, 글]. 공시 목록에는 결정이 '기타시장안내' 같은 제목으로만 있거나 아예 없다 (KC그린홀딩스, 에이엔피). 결정한 날을 쓰고, 그 날이 없으면 효력정지 가처분을 신청한 날"""
    best = None; stop = None
    for i, l in enumerate(L):
        if '상장폐지' not in l or l.count(' | ') > 5 and not re.search('가처분', l): continue
        for x in re.split(r'(?<=다)\.|(?<=\))\. ', l):
            if '상장폐지' not in x or re.search(r'자회사|종속회사|관계회사|투자회사|우선주|이전 ?상장|다른 상장법인|유사 ?(?:사건|한)|신탁|수익증권|해외|나스닥|룩셈부르크|싱가포르|결정할 예정|결정될 예정|여부(?:를|가) ?결정|(?:될|할) 수 있', x): continue
            D = [(m.start(), f'{m[1]}{int(m[2]):02d}{int(m[3]):02d}') for m in DAY.finditer(x)]
            if not D: continue
            m = re.search(r'상장 ?폐지(?:를|로|하기로|를 하기로|기준에? ?해당(?:한다고|된다고|하는 것으로))? ?(?:최종 ?)?(?:결정|의결|심의)(?:을 ?|를 ?)?(?:하였|했|되었|됐|하고|하였으며|통보|받은|한다고)|상장 ?폐지 ?(?:를|하기로) ?결정|한 상장폐지 ?결정의', x)
            m2 = re.search(r'(?:당사|지배기업|지배회사|회사)(?:는|은)[^|]{0,40}상장 ?폐지 ?결정을 ?(?:받|통보)', x)
            if m2 and not re.search('이의신청', x): m = m2 if not m else m
            if m and (WHO.search(x) or m2):
                a = [d for p, d in D if p < (x.find('상장폐지', m.start()) if m is m2 else m.start())]
                if a and a[-1] >= '20250701' and (best is None or a[-1] > best[1]): best = ['상장폐지 결정', a[-1], i + 1, x.strip()]
            elif re.search(r'상장 ?폐지 ?결정.{0,40}효력 ?정지 ?가처분.{0,20}(?:신청|제기|제출)', x) and not re.search('승인의 건|금지 가처분', x):
                d = D[-1][1] if len(D) == 1 else D[0][1]
                if d >= '20250701' and (stop is None or d > stop[1]): stop = ['상장폐지 결정', d, i + 1, x.strip()]
    b = best or stop
    if stop and best and stop[1] > best[1] and (int(stop[1][:4]) * 12 + int(stop[1][4:6])) - (int(best[1][:4]) * 12 + int(best[1][4:6])) > 3: b = stop
    if not b: return None
    # 정리매매를 멈췄다고 그 뒤에 적었으면
    t = ' '.join(L[max(0, b[2] - 3):b[2] + 4]); after = t[t.find(b[3][:40]):][:900]
    if any('가처분' in l and '상장폐지' in l and not re.search(r'다른 상장법인|유사 ?(?:사건|한)|관리종목 ?지정', l) and re.search(r'(?:상장폐지|신청)[^.]{0,60}(?:인용하였|인용되|인용함|인용 결정)', l) for l in L): b[0] = '상장폐지 결정의 효력이 멈춤'
    elif b is stop: b[0] = '상장폐지 결정에 가처분 신청'
    if b[0] != '상장폐지 결정의 효력이 멈춤' and re.search(r'(?:정리매매|상장폐지) ?절차[^.]{0,60}(?:보류|유예|멈)', after): b[0] = '상장폐지가 정해졌지만 정리매매는 멈춤'
    return b
def audit(L):
    """[의견, 어느 기, 감사인, 사유, 줄, 글], [계속기업 불확실성을 적은 줄]"""
    for i, l in enumerate(L):
        h = [re.sub(r'\s', '', z) for z in l.split(' | ')]
        if not (h[0] == '사업연도' and len(h) > 3 and any('의견' in z for z in h) and not any('유형' in z for z in h)): continue
        k = next(j for j, z in enumerate(h) if '의견' in z); g = next((j for j, z in enumerate(h) if '계속기업' in z), None); w = next((j for j, z in enumerate(h) if '변형' in z), None); a = next((j for j, z in enumerate(h) if '감사인' in z), None)
        per = ''; op = gc = None
        for j in range(i + 1, min(i + 14, len(L))):
            c = [z.strip() for z in L[j].split(' | ')]
            if len(c) < 3: break
            if re.match(r'제? ?\d+ ?기|\(?당|\d{4}년|.*반기|.*분기', c[0]) and not re.search('감사보고서|검토보고서', c[0]): per = c[0]; full = c
            elif len(c) == len(h) - 1: full = [per] + c
            else: full = c if len(c) == len(h) else [per] + c
            if len(full) <= k: continue
            v = re.sub(r'\s', '', full[k])
            if NO.match(v) and not v.startswith('적정'): continue
            x = '의견거절' if '거절' in v else '부적정' if v.startswith('부적정') else '한정' if v.startswith('한정') else '적정' if v.startswith('적정') else None
            if not x: continue
            if op is None: op = [x, re.sub(r'\s+', ' ', per), full[a] if a is not None and a < len(full) else '', full[w][:140] if w is not None and w < len(full) and not NO.match(full[w]) else '', j + 1, L[j][:300]]; same = per
            elif per != same: break
            elif op[0] == '적정' and x != '적정': op[0] = x; op[3] = full[w][:140] if w is not None and w < len(full) else ''; op[4] = j + 1; op[5] = L[j][:300]
            if g is not None and gc is None and g < len(full) and len(full) == len(h) and not NO.match(full[g]): gc = [re.sub(r'\s+', ' ', per), full[a] if a is not None else '', full[g][:140], j + 1, L[j][:300]]
        if op: return op, gc
    return None, None
def stopped(L, end):
    """코스피는 까닭 있는 거래정지를 공시 목록에 따로 싣지 않는다('매매거래정지및정지해제(중요내용공시)'는 30분 멈춤뿐). 그래서 3분기보고서에 회사가 적은 말에서 읽는다: [날짜 또는 '', 줄, 글]. 병합·분할·감자만으로 멈춘 것, 풀렸다고 적은 것, 끝난 기간, 남의 주식은 뺀다"""
    G = re.compile(r'거래[가를는은이의 ]{0,3}(?:계속 )?(?:정지|중지)|정지 ?(?:상태|중)'); DT = re.compile(r'(20\d\d)[년.\-] ?(\d{1,2})[월.\-] ?(\d{1,2})일?'); best = None; off = ''
    for i, l in enumerate(L):
        if '정지' not in l and '중지' not in l or '거래' not in l: continue
        for z in re.split(r'(?<=[다음임함])\.\s*|\s\|\s|※|\s(?=\* )|(?<=\))(?=[가-힣])', l):
            if not re.search(r'정지|중지', z) or not re.search(r'매매|주권|주식|거래', z) or len(z) > 520: continue
            D = [f'{a}{int(b):02d}{int(c):02d}' for a, b, c in DT.findall(z)]
            if re.search(r'(?:정지|중지)[가는은를]? ?(?:가 )?(?:해제|풀|종료)|거래[가를는]? ?(?:재개|가 재개)', z): off = max([off, *[d for d in D if d <= end]]); continue
            if not re.search(r'거래[가를는은이의 ]{0,3}(?:계속 |가 )?(?:정지|중지)', z): continue
            if re.search(r'병합|액면|분할|합병', z) and not re.search('실질심사|상장폐지|의견거절|의견 ?거절|개선기간|회생', z): continue
            if re.search(r'예정|경우|될 수|우려|가능성|때에는|하여야|정지일의|신탁|파생|담보|[~∼] ?20\d\d[년.\- ]+\d{1,2}[월.\- ]+\d{1,2}일? ?\)? ?(?:까지)?된', z) and not re.search(r'(?:지속|상태|중으로|정지 ?중)', z): continue
            if re.search(r'보유 ?(?:중인|하고 있는|한)[^.]{0,30}주식|의 주식은 발행사', z): continue
            if re.search(r'(?:지분증권|투자주식|피투자|종목명|관계기업|종속기업)', z) and not re.search('당사|회사의|지배기업', z): continue
            if re.search(r'부터[^.]{0,70}(?:정지|중지)|(?:정지|중지)(?:된|가|는)? ?(?:지속|상태|중)|자로[^.]{0,60}정지 ?되|정지 ?되(?:었|어 ?있)', z):
                p = re.search(r'(20\d\d)[년.\-] ?(\d{1,2})[월.\-] ?(\d{1,2})일? ?(?:부터|자로|이후|부)?[^0-9]{0,60}(?:정지|중지)', z); d = f'{p[1]}{int(p[2]):02d}{int(p[3]):02d}' if p else ''
                if d and not '20210101' <= d <= end: continue
                if best is None or d > best[0]: best = [d, i + 1, re.sub(r'\s+', ' ', z).strip()[:300]]
    return best if best and not (off and off >= (best[0] or off)) else off or None
def main(src, ev):
    E = collections.defaultdict(list); now = ''
    for f in sorted(glob.glob(ev + '/*')):
        if re.search(r'(\d{6})\.json', f)[1] < '202401': continue
        for r in json.load(gzip.open(f, 'rt')): now = max(now, r[1]); E[r[0]].append((r[1], r[2], r[3]))
    out = {}; n = collections.Counter(); CON = {}
    for f in glob.glob(H + '/../public/evx/*.js'):   # 주식 병합: [상태, 정한 날, 번호, 끝났나, 앞 주식 수, 뒤 주식 수, 새 주식이 다시 거래된 날이나 상장할 날, 제목]
        s = open(f, encoding='utf8').read(); c = os.path.basename(f)[:-3]
        if '병합' not in s: continue
        for i in json.JSONDecoder().raw_decode(s[s.index(']=') + 2:])[0]['i']:
            if i['ty'] != 'etc' or not re.match('주식 ?병합', i['t']) or i.get('off') or i['d'] < str(int(now[:4])) + '0101' or c in CON: continue
            r = dict(z[:2] for z in i.get('raw', []) if len(z) > 1); w = re.findall(r'[\d,]{5,}', r.get('주식 수', '')); e = re.sub(r'\D', '', r.get('새 주식 상장', ''))
            back = next((d for d, no, t in sorted(E.get(c, [])) if d > i['d'] and re.search('거래정지해제', sq(t)) and re.search('병합.*변경상장', sq(t))), ''); no_ = any(d > i['d'] and re.search('병합', t) and re.search('부결|철회|취소', t) for d, _, t in E.get(c, []))
            if len(w) == 2 and not no_ and (back or e > now): CON[c] = ['합침' if back else '예정', i['d'], i['no'], 1, w[0], w[1], back or e, i['t']]
    for f in glob.glob(H + '/../public/evx/*.js'):   # 신청을 거둬들인 것은 제목이 아니라 '사유' 칸에 적힌다 (광명전기)
        s = open(f, encoding='utf8').read()
        if '취하' not in s: continue
        for i in json.JSONDecoder().raw_decode(s[s.index(']=') + 2:])[0]['i']:
            if i['ty'] == 'reorg' and any(re.search('회생.*취하', str(z[1])) and len(str(z[1])) < 60 for z in i.get('raw') or []): E[os.path.basename(f)[:-3]].append((i['d'], i['no'], '회생절차개시신청취하'))
    for c in P:
        S = read(E.get(c, []), now); o = {g: [*v[:6], re.sub(r'\s+', ' ', v[6]).strip()] for g, v in S.items()}; p = f'{src}/{c}.txt.gz'
        if os.path.exists(p):
            L = gzip.open(p, 'rt', encoding='utf8', errors='replace').read().split('\n'); h = L[0].strip('= ').split(' | '); no = (re.search(r'rcpNo=(\d{14})', L[0]) or ['', ''])[1]; d = (re.search(r'접수 (\d{8})', L[0]) or ['', ''])[1]; op, gc = audit(L)
            k = named(L)
            if k and not (o.get('mgmt') and o['mgmt'][3]): o['mgmt'] = ['지정', k[0], no, 0, k[0], no, k[2][:260], k[1]]
            z = o.get('list') and not o['list'][3] and '정해' not in o['list'][0] and '결정' != o['list'][0][-2:] and '정리매매' not in o['list'][0] and delist(L)   # 심사 중이라고 알고 있는데 보고서에는 그 뒤에 상장폐지를 결정했다고 적은 곳
            if z and z[1] > o['list'][1]: o['list'] = [z[0], z[1], no, 0, *o['list'][4:6], z[3][:300], z[2]]
            if op and op[0] != '적정': o['audit'] = [*op[:4], d, no, h[0].strip(), op[4], op[5]]
            if gc and doubt(gc[2], L): o['gc'] = [*gc[:3], d, no, h[0].strip(), gc[3], gc[4]]
        if P[c][1] == '코스피' and not ('halt' in o and not o['halt'][3]):
            hot = any(k in o and not o[k][3] for k in ('list', 'reorg')) or o.get('audit', [''])[0] == '의견거절'
            z = os.path.exists(p) and hot and stopped(L, d)
            if isinstance(z, str): z = None if o.get('halt') else o.__setitem__('halt', ['풀림', z, no, 1, z, no, '보고서에 적힌 거래정지 해제']) 
            if z and not (o.get('list') and o['list'][3] and o['list'][1] > (z[0] or d)): o['halt'] = ['정지', z[0] or d, no, 0, z[0], no, z[2], z[1]]
            elif 'halt' not in o and o.get('list') and not o['list'][3] and '우려' not in o['list'][0]: o['blind'] = 1   # 멈췄는지 이 자료로는 모른다
        if c in CON: o['cons'] = CON[c]
        if o: out[c] = o; n.update(o.keys())
    json.dump({'asof': now, 'co': out}, open(H + '/../src/prostate.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print(len(out), '곳', dict(n), '까지', now, os.path.getsize(H + '/../src/prostate.json') // 1024, 'KB')
if __name__ == '__main__': main(*sys.argv[1:3])
