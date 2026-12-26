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
        for g, r, s, e in RULE:
            if not r.search(b) or g in ('list', 'mgmt', 'warn') and (not MARKET.match(b) or '우선주' in b): continue
            if s is None: break
            o = S.get(g); live = o and not o[3]
            if e and not o: break   # 시작을 못 본 일의 끝은 말하지 않는다
            if g == 'list' and live and s in ('심사 사유가 생김', '상장폐지 우려 안내') and o[0] != s and o[0] != '상장폐지 우려 안내': break   # 사유가 하나 더 붙은 것이지 앞 단계로 돌아간 것이 아니다
            if g == 'reorg' and live and s == '개시 신청' and o[0] != s: break
            if g in ('reorg', 'broke', 'dish', 'miss') and live and o[0] == s: break   # 정정, 되풀이
            S[g] = [s, d, no, e, o[4] if live or e else d, o[5] if live or e else no, t]; break
    # 상장폐지 심사가 끝나지 않았는데 거래만 풀린 것은 그대로. 상장 유지로 끝났으면 지정 사유도 그 일로 본다
    old = (datetime.date(int(now[:4]), int(now[4:6]), int(now[6:])) - datetime.timedelta(days=365)).strftime('%Y%m%d')
    half = (datetime.date(int(now[:4]), int(now[4:6]), int(now[6:])) - datetime.timedelta(days=150)).strftime('%Y%m%d')
    return {g: v for g, v in S.items() if (v[1] >= old if v[3] or g in ('mgmt', 'dish', 'broke', 'miss') else v[1] >= half if g == 'warn' or g == 'list' and v[0] in ('심사 사유가 생김', '상장폐지 우려 안내') else True)}
NO = re.compile(r'^(?:[-–—―\s.]*|해당 ?사항 ?(?:이 ?)?없음.*|해당 ?없음.*|미해당|없음|N/?A|예외사항 ?없음|비해당|X|x|특이사항 ?없음.*|적정.*|\(\*.*|주\d?\).{0,3})$')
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
def main(src, ev):
    E = collections.defaultdict(list); now = ''
    for f in sorted(glob.glob(ev + '/*')):
        if re.search(r'(\d{6})\.json', f)[1] < '202401': continue
        for r in json.load(gzip.open(f, 'rt')): now = max(now, r[1]); E[r[0]].append((r[1], r[2], r[3]))
    out = {}; n = collections.Counter()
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
            if op and op[0] != '적정': o['audit'] = [*op[:4], d, no, h[0].strip(), op[4], op[5]]
            if gc: o['gc'] = [*gc[:3], d, no, h[0].strip(), gc[3], gc[4]]
        if o: out[c] = o; n.update(o.keys())
    json.dump({'asof': now, 'co': out}, open(H + '/../src/prostate.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print(len(out), '곳', dict(n), '까지', now, os.path.getsize(H + '/../src/prostate.json') // 1024, 'KB')
if __name__ == '__main__': main(*sys.argv[1:3])
