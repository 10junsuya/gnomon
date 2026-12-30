#!/usr/bin/env python3
"""질문이 가리키는 공시에 이미 적힌 답 → src/asktold.json. 읽는 말은 src/asktold.js
{asof, no: {접수번호: {w 목적 (회사가 적은 말 그대로, 90자까지), W 1 목적을 길게 적음, d 돈을 내거나 받는 날, u [[쓸 곳, 억 원]], n 새 주식 ÷ 지금 주식 %, f 돈을 마련하는 법, r 한 해 이자 %, c 해지한 까닭, x 빌려준 돈이나 보증이 끝나는 날, z 1 갚거나 없어진 것, 거두어 끝난 소송, l 1 한도만 정함 2 만기를 늦춤, g 산 회사와의 사이, y 최대주주나 계약이 바뀐 까닭, q0 q1 바뀌기 전과 뒤 지분율, v 1 회사가 낸 사채의 평가손실 2 환율이나 원자재, s, e 계약이 시작하고 끝나는 날, j 소송 이름, p 소송을 낸 쪽}},
 etc: {종목: [[날, 접수번호, 갈래, 제목, 자회사]]}, fix: {종목: {접수번호 뒤 여섯 자리: 계약을 고쳐 낸 까닭}}, 7월 뒤 '투자판단 관련 주요경영사항' 가운데 회사의 돈이나 사업이 바뀌는 것 (갈래와 물음은 asktold.js 의 ETC)}
python3 -B tools/asktold.py <events-doc-kr 폴더>   시험: node tools/test_told.mjs"""
import gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); S = H + '/../src/'; PUB = H + '/../public/'
def num(s):
    s = re.sub(r'[^\d.]', '', s or ''); return float(s) if re.search(r'\d', s) else 0
def date(s):
    m = re.search(r'(20\d\d)\s*[-.년]\s*(\d{1,2})\s*[-.월]\s*(\d{1,2})', s or ''); return f'{m[1]}{int(m[2]):02d}{int(m[3]):02d}' if m else ''
def tidy(s):
    s = re.sub(r'\s+', ' ', s).strip(); s = re.sub(r'^(?:[-ㆍ·•○▶*※]|\(?\d{1,2}[).]|[가-하][).])\s*', '', s).strip(' .-,'); return s
BAN = re.compile(r'(?<!판)매수(?!차익)|(?<!판)매도(?!가능|청구)|목표가|저평가')
GOOD = re.compile(r'요청|설계 ?변경|단가|옵션|지연|사정|물량|수량|허가|업무 ?범위|공사 ?범위|범위 ?(?:증가|변경|확대)|사양|협의|품목|환율|물가|생산 ?(?:계획|일정)|시공|수정 ?주문|취득|인하|연장 ?계약|자동 ?연장')
USE = [('시설자금', '시설'), ('영업양수자금', '영업양수'), ('운영자금', '운영'), ('채무상환자금', '빚'), ('타법인증권취득자금', '타법인'), ('기타자금', '기타')]
def read(ti, t):
    o = {}; L = [[c.strip() for c in l.split('|')] for l in t.split('\n') if '|' in l]
    for c in L:
        h = re.sub(r'\s', '', c[0]); k = re.sub(r'^\d+\.', '', h); last = c[-1]; mid = re.sub(r'\s', '', c[1]) if len(c) > 2 else ''
        if re.match(r'\d+\.', h) and re.match(r'(취득|양수|양도|처분|투자|차입|대여|금전대여|담보제공|계약|합병)목적$', k) or k == '금전대여목적':
            z = tidy(last)
            if 1 < len(z) <= 90 and not re.fullmatch(r'[-–]|해당 ?사항 ?없음', z): o['w'] = z
            elif len(z) > 90: o['w'] = ''; o['W'] = 1
        if re.match(r'(취득|처분)예정일자$|납입일$', k) or mid in ('양수기준일', '양도기준일'):
            if date(last): o['d'] = date(last)
        if k == '자금조달의목적':
            for n, s in USE:
                if mid.startswith(n) and num(last) > 0: o.setdefault('u', {})[s] = round(num(last) / 1e8, 3)
        if k == '신주의종류와수' and num(last) > 0: o.setdefault('_n', {})[mid[:2]] = num(last)
        if k == '증자전발행주식총수(주)' and num(last) > 0: o.setdefault('_b', {})[mid[:2]] = num(last)
        if k == '사채의이율' and mid.startswith('표면') and re.search(r'\d', last): o['r'] = num(last)
        if re.search(r'주요해지사유|해지주요사유', k): o['c'] = tidy(last) if 1 < len(tidy(last)) <= 80 else ''
        if k == '회사와의관계' or mid in ('회사와관계', '회사와의관계'): o['g'] = last if 1 < len(last) <= 12 else o.get('g', '')
        if '회사와 관계' in c or '회사와의관계' in [re.sub(r'\s', '', x) for x in c[:-1]]: o['g'] = last if 1 < len(last) <= 12 else ''
        if re.search('보증|담보|대여', ti) and any(re.sub(r'[\s()-]', '', x) == '회사와의관계' for x in c[:-1]) and 1 < len(last) <= 16: o['g'] = last
        if k == '변경사유': o['y'] = tidy(last)[:200] if len(tidy(last)) <= 60 else ''
        if k == '변경내용' and '소유비율' in ''.join(c[1:-1]) and mid in ('변경전', '변경후') and re.search(r'\d', last): o['q0' if mid == '변경전' else 'q1'] = num(last)
        if k in ('파생상품거래계약의종류및내용', '손실발생주요원인'): o['v'] = 1 if re.search('전환사채|신주인수권|교환사채|전환권|상환권|전환우선주|콜옵션|풋옵션', last) else o.get('v') or (2 if re.search('환율|원자재|통화|선물|이자율|금리', last) else 0)
        if '변경예정일자' in h and date(last): o['d'] = date(last)
        if k == '정정사유' and '공급계약' in ti: z = tidy(last); o['y'] = z if GOOD.search(z) and 4 < len(z) <= 70 else ''
        if k == '계약기간' and mid in ('시작일', '종료일') and date(last): o['s' if mid == '시작일' else 'e'] = date(last)
        if k == '사건의명칭': o['j'] = tidy(c[2] if len(c) > 2 and re.sub(r'\s', '', c[1]).endswith('명칭') else c[1])[:60]
        if k == '원고ㆍ신청인': o['p'] = tidy(last)[:60]
        if re.search(r'(대여|채무보증|담보제공)기간$', k) or k in ('금전대여내역', '채무보증내역', '담보제공내역') and re.search('기간', mid):
            if any('종료일' in re.sub(r'\s', '', x) for x in c[1:-1]) and date(last): o['x'] = date(last)
    if re.search('보증|담보|대여', ti) and re.search(r'정정사유 ?\|[^\n]*연장', t): o['h'] = 1   # 고쳐 낸 날에 기간을 늘린 것
    if re.search('보증|담보|채무인수', ti):   # 다 짓지 못할 때만 떠안는 약속
        b = re.sub(r'\s+', ' ', re.split(r'\n[^\n]{0,6}(?:채무자의 요약|\[?채무자별)', t)[0])
        if re.search(r'책임준공[^.|]{0,60}(?:미이행|불이행|미준수|미충족|이행하지 ?(?:못|않|아니))', b): o['b'] = 1
    if '단기차입금' in ti:   # 한도만 정한 것(1), 있던 빚의 만기를 늦추거나 갈아탄 것(2)
        b = re.sub(r'\s+', ' ', t); w = o.get('w', '')
        if re.search(r'한도', w) or re.search(r'실제 ?차입 ?(?:금)?액이? ?아닌|차입 ?한도 ?(?:설정|약정)|약정에 따른 한도|한도 ?총액|한도 ?약정 ?금액|한도 ?(?:대출|증액|설정)', b): o['l'] = 1
        elif re.search(r'만기 ?연장|기간 ?연장|대환|차환|기존 ?(?:장기 ?|단기 ?)?차입금(?:의)? ?(?:만기|상환|대체)', w) or re.search(r'신규 ?차입[^.]{0,24}아니|기한 ?연장\)|만기 ?연장에 관한|만기도래로 인해 연장하는 건', b): o['l'] = 2
    if re.search('정정', ti) and re.search('보증|담보|대여', ti):   # 갚아서 끝난 빌려준 돈, 없어진 보증
        r = next((re.split(r'\|', l)[-1] for l in t.split('\n') if re.match(r'\d\. ?정정사유', l)), '')
        if re.search(r'상환|종료|해소|해지', r) and re.search(r'전액 ?(?:조기 ?)?상환|(?:의무|책임)[가는은]? ?(?:전액 ?)?(?:해소|소멸|종료)|담보 ?해소|해소된 것', t) and not re.search('잔액 정정|한도', r): o['z'] = 1
    if '_n' in o and '_b' in o: o['n'] = round(sum(o['_n'].values()) / sum(o['_b'].values()) * 100, 1)
    o.pop('_n', 0); o.pop('_b', 0)
    for k in ('w', 'y', 'f', 'c'):   # 사고팔라는 말로 읽힐 낱말이 든 글은 옮기지 않는다 (tools/askev/test.mjs 의 규칙)
        if o.get(k) and BAN.search(o[k]): o[k] = ''; o.update({'W': 1} if k == 'w' else {})
    if 'u' in o: o['u'] = sorted(o['u'].items(), key=lambda z: -z[1])
    m = re.findall(r'자금 ?(?:의 ?)?조달 ?(?:방법|방안|계획)?\s*[:：]\s*([^|\n]{2,60})', t)
    if m and '자금조달의목적' not in re.sub(r'\s', '', t): o['f'] = re.split(r'(?:\s*[-※]\s| \d\)|\. |\d\. )', tidy(m[-1]))[0].strip()[:44]
    return {k: v for k, v in o.items() if v not in ('', None) and not (k == 'v' and not v)}
NOETC = re.compile(r'배당 ?기준일|결산배당|보도에 대한|물음에 대한|조회공시|시황변동|월간|국책|정관|설명회|재공시|주주총회|기부|출연 결정|선임|게시|병합|주식 ?분할|명의개서|상호|본점|재평가|월별|잠정|자기사채|안내$|지속가능|TNFD|위원회 개최|보상위|이행 현황|사외이사|주주소통|주주영향|주주보호|제출 지연|사모펀드|투자조합|펀드.{0,4}결성|주주요청|교부 예고|의무보유|해소자료|회비|경영지배인|관계인집회|경영개선계획|계약금액 변경')
ETC = [('mile', r'마일스톤|경상기술료'), ('lost', r'지위 ?상실|협상 ?결렬|(?:계약|지위|합작투자계약|가계약|통상실시권 계약|기술이전 계약|라이선스 계약|개발업체).{0,24}(?:해지|종료|반환)(?!.*중재)|조달 취소'), ('stop', r'사업 중단|생산 중단|미추진'), ('due', r'기한이익|만기일.{0,14}도과|재산보전|금지명령|사채권자집회 결의|ARS'), ('right', r'우선매수권'), ('fill', r'자금보충|채무보증 제공'),
  ('out', r'기술 ?수출|기술 ?이전|파트너십 계약|유럽 라이선스|권리 양도|상업화 계약'), ('into', r'기술 ?도입|도입계약|License-?in|Licensing-?in|독점적 라이선스 취득|양수 결정'), ('crl', r'보완요구|반려(?!처분)|불승인'),
  ('buy', r'지분 인수 계약|인수 ?예정자|투자계약 체결|장외매수|인수 관련 우선협상'), ('join', r'합작법인|출자 ?결정|설립 및 출자|Fund|투자결정|사업재편계획.*(?:총괄계약|주주간계약)'), ('sell', r'(?:사업부문|지분|경영권|주식).{0,14}(?:양도|매각)(?!.*가처분)|유형자산 ?처분'), ('hold', r'최대주주.{0,8}보유주식 ?(?:가압류|압류)(?!.*(?:취소|이의))'), ('bigcon', r'기본계약|LOA|LOI|의향서|확약서|공급 ?계약|우선협상대상(?:업체|자) ?선정'), ('coco', r'후순위채|채무증권')]
def etc(t, X, asof):
    out = {}
    for i in X:
        if i['ty'] != 'etc' or i['d'] < '20260701' or i.get('off') or NOETC.search(i['t']) or '재개발' in i['t'] or '재건축' in i['t'] or '주택' in i['t']: continue
        k = next((k for k, r in ETC if re.search(r, i['t'], re.I)), None)
        if k and not (BAN.search(i['t']) and k != 'right') and (k not in out or out[k][0] < i['d']): out[k] = [i['d'], i['no'], k, tidy(re.sub(r'\s*(?:의 ?건|件)$', '', re.sub(r'…$', '', re.sub(r'^투자 ?판단 ?관련 ?주요 ?경영사항 ?\((.+)\)$', r'\1', i['t'])))).replace('\xad', '-'), i.get('sub') or '']
    F = lambda z: {w[:4] for w in re.findall(r'[가-힣A-Za-z0-9]{3,}', z) if not re.match(r'우선협상|대상자|관련|지위|상실|선정|계약|해지|체결|사업|인한|취소|종료', w)}
    if 'lost' in out:   # 딴 뒤에 잃은 일은 잃은 것만 말한다
        for k in ('bigcon', 'buy', 'out'):
            if k in out and out[k][0] <= out['lost'][0] and F(out[k][3]) & F(out['lost'][3]): del out[k]
    if 'hold' in out and any(i['ty'] == 'etc' and i['d'] >= out['hold'][0] and re.search(r'최대주주.*압류.*취소', i['t']) for i in X): del out['hold']
    return sorted(out.values(), reverse=True)
def case(t):
    m = re.search(r'사건번호\s*\|\s*([^|\n]+)', t); return set(re.findall(r'20\d\d[가-힣]{1,3}\d+', m[1])) if m else set()
def gone(D, no):
    # 같은 사건을 낸 쪽이 모두 거두어 끝났다고 뒤에 알렸나
    c = case(D[no][2]); return any(k >= no and '소송등' in d[1] and case(d[2]) & c and re.search(r'결정사유 \|[^\n]*(?:신청|소)(?:을|를)? ?(?:전부 ?)?취하|신청 ?취하하여 종결|신청을 전부 취하', d[2]) for k, d in D.items()) if c else False
def state(t):
    """거래소 안내, 사채 미지급, 주식 병합에 적힌 사실을 습니다체 문장으로. 묻는 말이 이것을 되묻지 않게 앞에 붙인다. 지난 기한은 [날, 문장]으로 두어 화면에서 가른다"""
    x = re.sub(r'\s+', ' ', t); o = []; md = lambda y, m, d: f"{'' if int(y) % 100 == 26 else f'20{int(y) % 100}년 '}{int(m)}월 {int(d)}일"; ymd = lambda y, m, d: f'20{int(y) % 100}{int(m):02d}{int(d):02d}'
    m = re.search(r"['‘’]?(?:20)?(\d\d)\. ?(\d{1,2})\. ?(\d{1,2})\.? ?현재 (?:동사 보통주(?:식|권)의 )?(종가|시가총액)[이가]? ?([\d,]+억? ?원) 미(?:만|달)인 상태가 (?:연속하여 )?(\d+) ?(?:일|매매거래일)", x)
    if m: o.append(f"{'주가가' if m[4] == '종가' else '시가총액이'} {m[5].replace('억원', '억 원').replace(' 원', ' 원')}에 못 미친 날이 {md(*m.group(1, 2, 3))}까지 {m[6]}거래일 이어졌습니다. 30거래일이 되면 관리종목이 {'될 수 있습니다' if '될 수' in x else '됩니다'}.")
    v = re.search(r"기준거래량 : ([\d,]+)주.*?\('?(\d\d)\.(\d{1,2})\.(\d{1,2})\) 총 거래량 : ([\d,]+)주", x)
    if v: o.append(f'이번 분기 거래량은 {md(*v.group(2, 3, 4))}까지 {v[5]}주이고, 기준은 {v[1]}주입니다.')
    for r, f in ((r"\('?(\d\d)\.(\d{1,2})\.(\d{1,2}) ?限[^)]*\) ?이내에 실질심사 대상 여부", '거래소는 {}까지 심사 대상인지를 정합니다.'), (r"\('?(\d\d)\.(\d{1,2})\.(\d{1,2}) ?限[^)]*\) ?이내에 (?:코스닥시장위원회|상장공시위원회|기업심사위원회)를 개최", '거래소는 {}까지 위원회를 열어 상장폐지나 개선기간을 정합니다.'), (r"\('?(\d\d)\.(\d{1,2})\.(\d{1,2}) ?限[^)]*\) ?이내,? 개선계획", '회사는 {}까지 고친 내용을 적은 서류를 거래소에 내야 합니다.')):
        if z := re.search(r, x): o.append([ymd(*z.groups()), f.format(md(*z.groups()))])
    if '원리금 미지급' in x and (z := re.search(r'합계\(원\) \| ([\d,]{7,})', x)): v = int(z[1].replace(',', '')) / 1e8; o.append(f"못 갚은 원금과 이자는 {f'{round(v):,}' if v >= 10 else f'{v:.1f}'.replace('.0', '')}억 원입니다.")
    if z := re.search(r'3\. 주식병합목적 \|(?: 3\. 주식병합목적 \|)* ([^|]{4,60}?) \|', x):
        if not BAN.search(z[1]): o.append(f'공시에는 목적을 ‘{tidy(z[1])}’{"이라고" if (ord(tidy(z[1])[-1]) - 0xac00) % 28 else "라고"} 적었습니다.')
    return o
def whyfix(d):
    # 고쳐 낸 까닭이 '계약기간 변경' 같은 되풀이가 아닐 때만
    for l in d[2].split('\n'):
        c = [x.strip() for x in l.split('|')]
        if re.match(r'\d\. ?정정사유$', c[0]) and len(c) > 1: z = tidy(c[-1]); return z if GOOD.search(z) and not BAN.search(z) and 4 < len(z) <= 70 and not re.search('유보|오기|누락|상호', z) else ''
    return ''
def missall(ST):
    """사채를 갚지 못했다는 공시가 고쳐졌거나 여러 번이면 고친 금액과 뒤에 알린 금액을 함께 (하나기술: 75억 → 140억, 뒤에 네 번 더)"""
    W = lambda v: f"{round(v / 1e8):,}" if v >= 1e9 else f"{v / 1e8:.1f}".replace('.0', '')
    for f in sorted(os.listdir(PUB + 'evx')):
        x = open(PUB + 'evx/' + f, encoding='utf8').read()
        if '원리금 미지급' not in x: continue
        L = sorted((i for i in json.JSONDecoder().raw_decode(x[x.index(']=') + 2:])[0]['i'] if '원리금 미지급' in i['t'] and i.get('amt') and not i.get('off')), key=lambda i: i['no'])
        for n, i in enumerate(L):
            k = i.get('no0') if i.get('no0') in ST else i['no']
            if k not in ST: continue
            more = L[n + 1:]; d = more[-1]['d'] if more else ''
            ST[k] = [o for o in ST[k] if not (isinstance(o, str) and o.startswith('못 갚은 원금과'))] + [f"못 갚은 원금과 이자는 {W(i['amt'])}억 원입니다." + (f" 그 뒤 {int(d[4:6])}월 {int(d[6:])}일까지 {len(more)}번 더 알렸고, 금액은 차례로 {', '.join(W(z['amt']) + '억' for z in more)} 원입니다." if more else '')]
def main(dc):
    s = open(PUB + 'bigev.js', encoding='utf8').read(); B = {'co': json.JSONDecoder().raw_decode(s[s.index('.co=') + 4:])[0]}; A = json.load(open(S + 'bigafter.json', encoding='utf8')); W = {}
    for t, v in B['co'].items(): W.setdefault(t, set()).update(e['no'] for e in v.get('e', []) if e.get('no'))
    for t, v in A['co'].items(): W.setdefault(t, set()).update(e[3] for e in v.get('ev', []))
    ET, FX = {}, {}
    for f in sorted(os.listdir(PUB + 'ask')):   # v:late, v:amt, v:slow 질문은 접수번호의 뒤 여섯 자리만 들고 있다
        t = f[:-3]; x = open(PUB + 'ask/' + f, encoding='utf8').read(); x = json.JSONDecoder().raw_decode(x[x.index(']=') + 2:])[0]; K = [re.sub(r'\D', '', q['id']) for q in x.get('q') or [] if re.match(r'v:(late|amt|slow)\d', q['id'])]
        if not K or not os.path.exists(f'{dc}/{t}.json.gz'): continue
        D = json.loads(gzip.open(f'{dc}/{t}.json.gz').read())
        for k in K:
            L = sorted(n for n in D if n.endswith(k)); z = whyfix(D[L[-1]]) if L else ''
            if z: FX.setdefault(t, {})[k] = z
    for f in sorted(os.listdir(PUB + 'evx')):
        x = open(PUB + 'evx/' + f, encoding='utf8').read(); x = json.JSONDecoder().raw_decode(x[x.index(']=') + 2:])[0]
        if z := etc(f[:-3], x['i'], A['asof']): ET[f[:-3]] = z
    O = {}
    for t, N in sorted(W.items()):
        p = f'{dc}/{t}.json.gz'
        if not os.path.exists(p): continue
        D = json.loads(gzip.open(p).read())
        for no in sorted(N):
            if no not in D: continue
            o = read(D[no][1], D[no][2])
            if '소송등' in D[no][1] and gone(D, no): o['z'] = 1
            if o: O[no] = o
    ST, PS = {}, json.load(open(S + 'prostate.json', encoding='utf8'))['co']; SAY = json.load(open(S + 'evmore.json', encoding='utf8'))['say']
    for t, v in PS.items():
        N = {str(z) for k in v.values() if isinstance(k, list) for z in k if re.fullmatch(r'20\d{12}', str(z))}
        if not N or not os.path.exists(f'{dc}/{t}.json.gz'): continue
        D = json.loads(gzip.open(f'{dc}/{t}.json.gz').read())
        for no in N & set(D):
            if not re.search('분기보고서|반기보고서|사업보고서', D[no][1]) and (o := state(D[no][2])) and not (no in SAY and isinstance(o[0], str) and '거래일' in o[0]): ST[no] = o
    missall(ST)
    json.dump({'st': ST, 'asof': A['asof'], 'no': O, 'etc': ET, 'fix': FX}, open(S + 'asktold.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    from collections import Counter
    print('고친 까닭', sum(map(len, FX.values())), '경영사항', len(ET), Counter(z[2] for v in ET.values() for z in v));  print(len(O), Counter(k for o in O.values() for k in o))
if __name__ == '__main__': main(sys.argv[1].rstrip('/'))
