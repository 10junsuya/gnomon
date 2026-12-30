#!/usr/bin/env python3
"""회사 찾기가 쓰는 자료 → public/find.js (공시 사건, 가동률과 고객 비중과 계약), public/findp.js (매출 품목), public/findw.js (사업 내용의 말과 그 문장)
python3 profind.py <보고서 폴더> <공시 목록이 있는 git 폴더>
공시 목록은 제목만 본다. 고친 공시([기재정정] 등)와 거둬들인 것은 새 사건으로 세지 않는다. 24개월치만 넣는다."""
import sys, os, re, json, gzip, subprocess, collections
H = os.path.dirname(os.path.abspath(__file__)); PUB = H + '/../public/'; FROM = '20241223'
EV = [('cb', '전환사채권발행결정'), ('bw', '신주인수권부사채권발행결정'), ('eb', '교환사채권발행결정'), ('paid', '^유상증자결정'), ('both', '유무상증자결정'), ('free', '^무상증자결정'),
      ('buy', '자기주식취득결정|자기주식취득신탁계약체결결정'), ('burn', '주식소각결정'), ('sell', '자기주식처분결정'), ('red', '^감자결정'), ('merge', '회사합병결정'), ('split', '회사분할결정|회사분할합병결정|주식교환|주식의포괄적'),
      ('acq', '타법인주식및출자증권취득결정|타법인주식및출자증권양수결정|영업양수결정'), ('disp', '타법인주식및출자증권처분결정|타법인주식및출자증권양도결정|영업양도결정'), ('fac', '신규시설투자|유형자산취득결정|유형자산양수결정'), ('con', '단일판매공급계약체결'), ('end', '단일판매공급계약해지'),
      ('law', '소송등의제기|소송등의판결|소송등의신청|소송제기|경영권분쟁소송'), ('stop', '영업정지|생산중단|거래처와의거래중단'), ('own', '최대주주변경(?!을수반|수반)'), ('fraud', '횡령|배임'), ('mgmt', '관리종목지정|상장폐지(?!승인)|상장적격성실질심사'), ('late', '불성실공시법인지정(?!예고)'), ('reorg', '회생절차|파산신청|부도발생'),
      ('guar', '타인에대한채무보증결정'), ('div', '현금현물배당결정|현금배당결정'), ('ceo', '대표이사.*변경'), ('refix', '전환가액의조정'), ('halt', '주권매매거래정지(?!해제|기간)'), ('loan', '단기차입금증가'), ('tech', '기술이전|기술도입'), ('perf', '매출액또는손익구조')]
# 말 묶음: 회사마다 다르게 쓰는 말을 하나로. 첫 말이 이름
W = '''이차전지|2차전지|이차 전지|2차 전지|리튬이온전지|리튬이온 배터리
양극재|양극활물질|양극 활물질
음극재|음극활물질|실리콘 음극
분리막
전해액|전해질
동박|전지박|일렉포일
전고체|전고체 배터리|고체전해질
배터리 재활용|폐배터리|블랙매스
ESS|에너지저장장치|에너지 저장장치
HBM|고대역폭메모리|고대역폭 메모리
D램|DRAM
낸드|NAND
파운드리
반도체 설계|팹리스|Fabless
반도체 장비|반도체 제조용 장비|반도체 제조장비|반도체 검사장비
프로브카드|프로브 카드|Probe Card
테스트 소켓|테스트소켓|Test Socket
유리기판|글라스 기판|Glass Core|TGV
반도체 기판|패키지기판|패키지 기판|FC-BGA|FCBGA
인쇄회로기판|PCB
CXL
온디바이스 AI|온디바이스|On-device
NPU|AI 반도체
포토레지스트|감광액|Photoresist
특수가스
쿼츠|석영유리
실리콘카바이드|SiC|탄화규소
질화갈륨|GaN
OLED
마이크로 LED|마이크로LED|Micro LED
카메라모듈|카메라 모듈
폴더블|UTG|힌지
MLCC|적층세라믹
데이터센터|데이터 센터|IDC
액침냉각|액침 냉각|수랭식|수냉식
변압기
초고압 케이블|초고압케이블|해저케이블|해저 케이블
전력기기|배전반|차단기|개폐기
전기차 충전|전기차 충전기|충전인프라
전기차|EV용|BEV
자율주행|ADAS
라이다|LiDAR
수소|수소연료전지|연료전지
태양광
풍력
원자력|원전|SMR
핵융합
LNG
LNG 운반선|LNG운반선|LNG선
선박엔진|선박용 엔진|선박 엔진
조선기자재|조선 기자재
방위산업|방산
미사일|유도무기|유도탄
무인기|드론|UAV
위성|인공위성
우주발사체|발사체
항공기 부품|항공기부품|항공 부품
로봇
협동로봇
휴머노이드
감속기
스마트팩토리|스마트 팩토리|공장 자동화
머신비전|비전검사|비전 검사
3D 프린팅|3D프린팅|3D 프린터
인공지능|AI 솔루션|생성형 AI|딥러닝
클라우드
사이버보안|정보보안|보안 솔루션
블록체인|가상자산|암호화폐
간편결제|전자결제|PG
핀테크
메타버스|가상현실|VR
모바일게임|모바일 게임
웹툰|웹소설
드라마 제작|드라마제작|영상콘텐츠
음반|K-POP|K-Pop|케이팝
공연
비만치료제|비만 치료제|GLP-1
항암제|항암
항체약물접합체|ADC
세포치료제|세포 치료제|CAR-T|줄기세포
유전자치료제|유전자 치료제|mRNA|RNA
바이오시밀러
위탁개발생산|CDMO|CMO
보툴리눔|보툴리눔 톡신|보톡스
필러
임플란트
미용의료기기|미용 의료기기|피부미용|HIFU
체외진단|체외 진단|진단키트
혈당측정|혈당 측정|CGM
의료 AI|의료AI|영상판독
디지털 치료|디지털치료|디지털 헬스
백신
건강기능식품
화장품
화장품 ODM
마스크팩
라면
김|조미김
커피
주류|소주|맥주
사료
비료
종자
담배
대체육|식물성 단백
의류 OEM|의류 수출
스포츠웨어|아웃도어
신발
면세점|면세
편의점
홈쇼핑|T커머스
온라인몰|이커머스|e-커머스|전자상거래
렌탈|렌털
여행
카지노
항공화물|항공 화물
컨테이너선|컨테이너 운송
벌크선|벌크
택배
물류센터|풀필먼트
시멘트
레미콘
건설장비|건설기계|굴삭기|굴착기
철근
강관
스테인리스
알루미늄
구리|전기동
희토류|영구자석
리튬|수산화리튬
니켈
석유화학
윤활유|윤활기유
폐기물|폐기물 처리
탄소섬유
아라미드
수처리|수처리막|멤브레인
탄소포집|CCUS|CCS
바이오디젤|바이오연료|지속가능항공유|SAF
플라스틱 재활용|재활용 플라스틱|생분해
타이어
와이어링 하네스|와이어링하네스|와이어하네스
공조|히트펌프|칠러
엘리베이터|승강기
철도차량|전동차|고속철
스마트미터|AMI|원격검침
5G|기지국|중계기
광통신|광트랜시버|광모듈
저궤도 위성|저궤도|위성통신
CCTV|영상보안|영상 보안
전자담배
골프
반려동물|펫푸드|동물용의약품
교육|이러닝|에듀테크
부동산신탁|리츠
자산운용'''.split('\n')
W = [w.split('|') for w in W]
def rx(p): return re.escape(p) if not re.fullmatch(r'[A-Za-z0-9\-/]+', p) else r'(?<![A-Za-z0-9])' + re.escape(p) + r'(?![A-Za-z0-9])'
ONE = {'화장품 ODM': r'화장품[^|\n]{0,24}(?:ODM|OEM)|(?:ODM|OEM)[^|\n]{0,16}화장품', '김': r'조미김|마른김|김스낵|재래김|돌김', 'IDC': r'(?<![A-Za-z])IDC(?![A-Za-z])', '교육': r'교육사업|교육 사업|학원|학습지|교육서비스|교육 서비스', '위성': r'위성체|인공위성|위성시스템|위성 시스템|위성통신|초소형위성|초소형 위성', '공연': r'공연사업|공연기획|공연 기획|콘서트', '골프': r'골프장|골프클럽|골프용품|스크린골프|골프웨어|골프공', '신발': r'신발', '여행': r'여행사업|여행상품|여행 상품|패키지여행|여행알선', '구리': r'전기동|구리', '벌크': r'벌크선|벌크화물|벌크 화물', 'VR': r'(?<![A-Za-z])VR(?![A-Za-z])', '수소': r'수소연료|수소전기|수소충전|수소 충전|수소탱크|수소저장|수소 저장|수소차|수소생산|수소 생산|액화수소|수전해|그린수소', '백신': r'백신(?!\s?(?:프로그램|소프트))', '니켈': r'니켈'}
AMT = re.compile(r'\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)? ?%|\| *\d+\.\d+ *(?:\||$)'); CHAN = re.compile(r'판매 ?경로|판매 ?조직|대리점|직판|→|매출처|채널|할인점')
UTIL = re.compile(r'(?:^|> |, )(?:스팀|증기|전기|전력|용수|하역|운송|발전|폐수|열)(?: |$|,)|합계|소계'); TOT = re.compile(r'^(?:모두|합계|총계|전체|계)$')
def one(c):
    """매출이 큰 차례의 부문: [(적힌 줄, 비중)]"""
    p = PUB + f'one/{c}.js'
    if not os.path.exists(p): return []
    o = js(p); return [(q, s[1]) for q, s in zip(o.get('q') or [], o.get('s') or [])]
def js(p): t = open(p, encoding='utf-8').read(); return json.loads(t[t.index(']=') + 2:].rstrip().rstrip(';'))
WD = lambda t: {w for w in re.findall(r'[가-힣]{2,}|[A-Za-z]{2,}', t) if w not in ('사업', '부문', '사업부문', '제품', '상품', '매출', '기타', '제조', '공장', '국내', '해외', '내수', '수출', '등')}
def rate(f, o, y):
    """회사 전체의 가동률: [올해, 작년, 줄 이름, 가장 낮은 줄, 가장 높은 줄]. 회사가 적은 전체 값이 있으면 그것, 없으면 단위가 같은 줄끼리 능력으로 무게를 둔 값.
    공장 하나의 가장 낮은 값을 회사 값으로 쓰지 않는다. 단위가 다른 묶음은 낮은 값과 높은 값을 같이 둔다"""
    M = [r for r in o.get('make') or [] if not UTIL.search(r['t']) and not r.get('gl')]; pv = str(o['y'] - 1)
    def rt(r, q):
        v = r['rate'].get(q)
        if v is None and not r.get('nr') and r['out'].get(q) is not None and r['cap'].get(q): v = r['out'][q] / r['cap'][q] * 100
        return v if v is not None and 1 <= v <= 160 else None
    def put(v, b, n, lo, hi): return [round(v, 1), round(b, 1) if b is not None else None, n[:24], round(lo, 1), round(hi, 1)]
    for r in M:
        if r.get('s') and TOT.match(r['t'].split(' > ')[-1].strip()) and rt(r, y) is not None and sum(1 for q in M if q.get('s') and rt(q, y) is not None) == 1: return put(rt(r, y), rt(r, pv), '회사 전체', rt(r, y), rt(r, y))
    A = [r for r in M if not r.get('s') and rt(r, y) is not None]
    if not A: return None
    S = one(f[:-3]); sq = lambda t: re.sub(r'\s', '', t); has = lambda q: any(w in sq(q) or w[:2] in sq(q.split(' | ')[0]) for r in M for w in WD(r['t']) | WD(sq(r['t'])))
    if S and S[0][1] >= 50 and not re.match(r'상품|내수|수출|국내|해외|제품|전사|재화', sq(S[0][0])) and not any('전사' in r['t'] for r in M) and not has(S[0][0]) and any(WD(q) & WD(r['t']) for q, _ in S[1:] for r in M): return None   # 가장 큰 사업의 공장이 자료에 없다
    G = {}
    for i, r in enumerate(A): G.setdefault((r['u'], 1) if r['cap'].get(y) else (r['u'], 'x', i), []).append(r)
    V = []
    for k, L in G.items():
        c = sum(r['cap'].get(y) or 0 for r in L); v = sum(rt(r, y) * (r['cap'].get(y) or 0) for r in L) / c if c else rt(L[0], y)
        P = [r for r in L if rt(r, pv) is not None and (r['cap'].get(pv) or not c)]; cp = sum(r['cap'].get(pv) or 0 for r in P); b = None if len(P) < len(L) else sum(rt(r, pv) * (r['cap'].get(pv) or 0) for r in P) / cp if cp else rt(P[0], pv)
        V.append((v, b, L))
    lo, hi = min(v for v, *_ in V), max(v for v, *_ in V); top = WD(S[0][0]) if S else set()
    v, b, L = max(V, key=lambda z: (any(top & WD(r['t']) for r in z[2]), len(z[2]))); n = L[0]['t'].split(' > ')[-1]
    return put(v, b, n if len(A) == 1 else f'공장 줄 {len(L)}개', lo, hi)
def eq25():
    """2025년 말 자본총계(억 원). src/prosek 이 쓰는 분기 자료와 같은 값"""
    s = open(PUB + 'prokr.js', encoding='utf-8').read(); P = json.loads(s[s.index('{'):s.rindex('}') + 1]); q = P['Q'].index('2025Q4'); e = P['cols'].index('eq'); o = {}
    for c, v in P['co'].items():
        i = q - v[6]
        if 0 <= i < len(v[7]) and v[7][i] and v[7][i][e] is not None: o[c] = v[7][i][e]
    return o
def capital(src):
    """2025년 말 자본금(억 원) → tools/capital.json. 사업보고서의 자본금과 자본총계가 한 표에 같이 있고, 그 자본총계가 앱의 값과 맞는 곳만(단위와 연결, 별도가 여기서 가려진다)"""
    E = eq25(); O = {}; n = collections.Counter()
    def num(t):
        t = t.strip()
        if not re.search(r'\d', t) or not re.fullmatch(r'[(△▲\-−]*\s*[\d,]+(?:\.\d+)?\s*\)?', t): return None
        return (-1 if re.match(r'[(△▲\-−]', t) else 1) * float(re.sub(r'[^\d.]', '', t))
    for f in sorted(os.listdir(src)):
        c = f[:6]; e = E.get(c)
        if e is None: continue
        r = json.load(gzip.open(os.path.join(src, f), 'rt', encoding='utf-8'))['reports'].get('2025')
        if not r: continue
        cap = None; ok = None
        for i, l in enumerate(((r.get('mdna') or '') + '\n' + '\n'.join(map(str, (r.get('biz') or {}).values()))).split('\n')):
            z = l.split('|')
            if len(z) < 2: continue
            v = num(z[1]); k = re.sub(r'[\s\[\]ⅠⅡI1-9.()ㆍ·\-①주,]', '', z[0])
            if v is None: continue
            if k in ('자본금', '납입자본금'): cap = (i, v)
            if k in ('자본총계', '자본합계', '자본총액') and cap and i - cap[0] <= 16:
                ok = next((cap[1] / u for u in (1e8, 1e5, 1e2, 1) if abs(v / u - e) <= max(.02 * abs(e), .6)), None)
                if ok: break
        if ok and ok >= .01: O[c] = round(ok, 2)
        n['맞음' if ok else '못 맞춤'] += 1
    json.dump(O, open(H + '/capital.json', 'w', encoding='utf-8'), separators=(',', ':'), sort_keys=True); print('자본금', dict(n)); return O
def caps(F):
    """자본총계가 자본금의 몇 %인가(2025년 말). 100% 아래면 부분 자본잠식, 0 이하면 완전 자본잠식"""
    p = H + '/capital.json'; C = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}; E = eq25()
    for c, v in C.items():
        if c in E: F.setdefault(c, {})['capr'] = [round(E[c] / v * 100, 1), None, f'자본금 {v:,.0f}억 원']
    return F
def cap_only(src):
    p = PUB + 'find.js'; s = open(p, encoding='utf-8').read(); o = json.loads(s[s.index('=') + 1:].rstrip().rstrip(';')); capital(src); caps(o['f'])
    open(p + '.new', 'w', encoding='utf-8').write('window.PROFIND=' + json.dumps(o, ensure_ascii=False, separators=(',', ':')) + ';'); os.replace(p + '.new', p); print('자본금 비율', sum('capr' in v for v in o['f'].values()))
def facts():
    """fact 에서 가동률, 고객 비중, 계약, 투자"""
    F = {}; bc = H + '/bigcust.json'; BC = json.load(open(bc, encoding='utf-8')) if os.path.exists(bc) else {}   # 가장 큰 고객 한 곳의 몫 표: {종목코드: [매출에서 차지하는 %, 고객 이름]}. 있으면 이것을 먼저 쓴다
    for f in os.listdir(PUB + 'fact'):
        t = open(PUB + 'fact/' + f, encoding='utf-8').read(); o = json.loads(t[t.index(']=') + 2:]); x = {}; y = str(o['y'])
        w = rate(f, o, y)
        if w: x['rate'] = w
        p = [(q[1], e[0]) for e in o.get('cust') or [] for q in e[2] if q[1] is not None and 0 < q[1] <= 100 and q[3:4] == ['전체'] and not q[4]]   # 분모가 회사 전체이고 한 곳인 비중만
        if p: x['cust'] = [round(max(p)[0], 1), max(p)[1]]
        if f[:-3] in BC: x['cust'] = [round(BC[f[:-3]][0], 1), BC[f[:-3]][1]]
        L = [d for d in o.get('deal') or [] if d['live'] and d['a']]
        for k, kk in (('con', 'ord'), ('inv', 'inv')):
            s = [d['a'] for d in L if d['k'] == k]
            if s: x[kk] = [round(sum(s) / 1e8), len(s)]
        if x: F[f[:-3]] = x
    return caps(F)

def proofs(o):
    """이 회사의 고객 줄 가운데 지금도 말할 근거가 있는 것 → [(줄, 근거의 갈래)]. r 사업보고서의 표나 글, d 끝나지 않은 공급계약 공시, b 상대 회사의 보고서
    끝난 계약 공시만 있는 곳은 뺀다 (뷰노, 에이디테크놀로지, 광명전기의 삼성전자: 2021~2024년 계약)"""
    now = max([d.get('d') or '' for d in o.get('deal') or []] + ['20261223']); live = {d['no'] for d in o.get('deal') or [] if d['k'] == 'con' and d.get('live')}; gone = {d['no'] for d in o.get('deal') or [] if not d.get('live')}; out = []
    for e in o.get('cust') or []:
        k = 'r' if e[2] else 'd' if any((d[4] in live or d[3] and len(d[3]) == 8 and d[3] >= now) and d[4] not in gone for d in e[3]) else 'b' if e[4] else ''
        if k: out.append((e, k))
    return out
def buyers():
    """누구에게 파나: 보고서에 고객이나 매출처로 적힌 이름 → 파는 회사들. 이름이 같은 비상장은 두 곳 넘게 적은 것만"""
    B = collections.defaultdict(set)
    for f in os.listdir(PUB + 'fact'):
        t = open(PUB + 'fact/' + f, encoding='utf-8').read(); o = json.loads(t[t.index(']=') + 2:].rstrip().rstrip(';'))
        for e, _ in proofs(o):
            k = e[1] or re.sub(r'\(주\)|㈜|주식회사|\s', '', e[0])
            if k != f[:-3] and 2 <= len(k) <= 20: B[k].add(f[:-3])
    return {k: sorted(v) for k, v in sorted(B.items()) if len(v) > 1 or re.fullmatch(r'[0-9A-Z]{6}', k)}

SAMECO = {'POSCO': '포스코', 'HD현대오일뱅크': '현대오일뱅크', 'GSCaltex': 'GS칼텍스', '엘에스엠앤엠': 'LSMnM', '한화토탈에너지스': '한화토탈', '쌍용C&E': '쌍용씨앤이'}
def sellers():
    """매입처로 적힌 이름 → 그 이름을 적은 회사들. 상장사는 종목코드로 묶고, 비상장은 두 곳 넘게 적은 이름만"""
    B = collections.defaultdict(set)
    for f in os.listdir(PUB + 'fact'):
        for b in js(PUB + 'fact/' + f).get('buy') or []:
            for z in b.get('s') or []:
                k = z[1] if len(z) > 1 and z[1] else re.sub(r'\(주\)|㈜|주식회사|\(유\)|\s', '', z[0]); k = SAMECO.get(k, k)
                if k != f[:-3] and 2 <= len(k) <= 20: B[k].add(f[:-3])
    return {k: sorted(v) for k, v in sorted(B.items()) if len(v) > 1 or re.fullmatch(r'[0-9A-Z]{6}', k)}
# 우리말과 영어로 섞어 적는 외국 회사 이름(국내 상장사가 아닌 고객). 앞이 화면에 적는 이름
ABROAD = [('테슬라', r'테슬라|(?<![A-Za-z])Tesla'), ('애플', r'애플(?!리)|(?<![A-Za-z])Apple'), ('아마존', r'아마존|(?<![A-Za-z])Amazon'), ('구글', r'구글|(?<![A-Za-z])Google'), ('마이크로소프트', r'마이크로소프트|Microsoft'), ('메타', r'메타 ?플랫폼|Meta Platforms|Facebook'), ('엔비디아', r'엔비디아|NVIDIA'), ('인텔', r'인텔(?!리)|(?<![A-Za-z])Intel(?![A-Za-z])'), ('마이크론', r'마이크론|(?<![A-Za-z])Micron(?![A-Za-z])'), ('퀄컴', r'퀄컴|Qualcomm'), ('TSMC', r'(?<![A-Za-z])TSMC(?![A-Za-z])'), ('BOE', r'(?<![A-Za-z])BOE(?![A-Za-z])'), ('소니', r'소니(?![가-힣])|(?<![A-Za-z])Sony'), ('샤오미', r'샤오미|Xiaomi'), ('화웨이', r'화웨이|Huawei'),
          ('GM', r'(?<![A-Za-z])GM(?![A-Za-z])|(?<![A-Za-z])GMDAT|General ?Motors|제너럴 ?모터스|지엠'), ('포드', r'포드(?![가-힣])|(?<![A-Za-z])Ford(?![A-Za-z])'), ('폭스바겐', r'폭스바겐|Volkswagen'), ('BMW', r'(?<![A-Za-z])BMW(?![A-Za-z])'), ('벤츠', r'벤츠|Mercedes|Daimler|다임러'), ('스텔란티스', r'스텔란티스|Stellantis|크라이슬러|Chrysler'), ('도요타', r'[도토]요타|Toyota'), ('혼다', r'혼다|(?<![A-Za-z])Honda'), ('닛산', r'닛산|Nissan'), ('르노', r'르노|Renault'), ('볼보', r'볼보|Volvo'), ('리비안', r'리비안|Rivian'), ('보쉬', r'보쉬|(?<![A-Za-z])Bosch'), ('콘티넨탈', r'콘티넨[탈털]|(?<![A-Za-z])Continental'),
          ('보잉', r'보잉|(?<![A-Za-z])Boeing'), ('에어버스', r'에어버스|Airbus'), ('록히드마틴', r'록히드|Lockheed'), ('GE', r'(?<![A-Za-z])GE(?![A-Za-z])|General ?Electric'), ('지멘스', r'지멘스|Siemens'), ('나이키', r'나이키|(?<![A-Za-z])Nike'), ('아디다스', r'아디다스|Adidas'), ('갭', r'(?<![A-Za-z])GAP(?![A-Za-z])'), ('월마트', r'월마트|Wal-?mart'), ('타겟', r'(?<![A-Za-z])Target(?![A-Za-z])'), ('코스트코', r'코스트코|Costco'), ('이케아', r'이케아|(?<![A-Za-z])IKEA'), ('로레알', r"로레알|L'?Or[eé]al"), ('유니클로', r'유니클로|UNIQLO|Fast ?Retailing'), ('화이자', r'화이자|Pfizer'), ('노바티스', r'노바티스|Novartis'), ('머크', r'머크(?![가-힣])|(?<![A-Za-z])Merck|(?<![A-Za-z])MSD(?![A-Za-z])'), ('아스트라제네카', r'아스트라제네카|Astra ?Zeneca'), ('CATL', r'(?<![A-Za-z])CATL(?![A-Za-z])'), ('아람코', r'아람코|Aramco'),
          ('쿠팡', r'쿠팡'), ('SK온', r'SK ?온(?![가-힣])|(?<![A-Za-z])SK ?On(?![A-Za-z])|에스케이온'), ('LS전선', r'LS ?전선|엘에스전선'), ('한국수력원자력', r'한국수력원자력|한수원'), ('한국토지주택공사', r'한국토지주택공사|LH공사|(?<![A-Za-z])LH(?![A-Za-z])')]
def abroad(cu):
    """고객 이름에 외국 회사나 큰 비상장사가 있으면 한 이름으로 묶는다. 한 곳만 적었어도 넣는다"""
    R = [(n, re.compile(p, re.I)) for n, p in ABROAD]; B = collections.defaultdict(set)
    for f in os.listdir(PUB + 'fact'):
        for e, _ in proofs(js(PUB + 'fact/' + f)):
            if e[1]: continue
            for n, p in R:
                if p.search(e[0]): B[n].add(f[:-3])
    for n, v in B.items(): cu[n] = sorted(v)
    return cu
# 큰 고객 표(top)와 글(tc)의 이름을 상장사와 잇기. 공급망 화면이 큰 고객으로 보이는 곳이 '삼성전자에 납품하는 곳'에서 빠지지 않게
KIN9 = re.compile(r'^(?:(?:와|과|및)?그?(?:종속|계열|자회사|관계).*|(?:등|외)(?:\d.*|다수)?|(?:[가-힣]{0,6}(?:조선소|공장|사업장|캠퍼스|법인|지점|본사)))$')
AKA9 = {'삼성에스디아이': '삼성sdi', 'kai': '한국항공우주', '한국항공우주산업': '한국항공우주', '에이치에스효성첨단소재': 'hs효성첨단소재', 'samsungelectronics': '삼성전자', 'skhynix': 'sk하이닉스', 'lgenergysolution': 'lg에너지솔루션', 'lgdisplay': 'lg디스플레이', 'lgelectronics': 'lg전자', 'samsungsdi': '삼성sdi', 'hyundaimotor': '현대자동차', 'hyundaimobis': '현대모비스'}
def linker(co):
    """이름 → 종목코드들. 이름이 통째로 같거나, 뒤에 '와 그 종속기업', '거제조선소'만 붙은 것. '현대기아차'는 두 회사. '삼성그룹'처럼 묶음만 적은 것은 어느 회사인지 몰라 잇지 않는다"""
    from procust import norm
    by = {}; [by.setdefault(norm(v[0]), []).append(c) for c, v in co.items()]; by = {k: v[0] for k, v in by.items() if len(v) == 1 and len(k) > 1}; S = sorted(by, key=len, reverse=True)
    def f(n):
        k = norm(n); k = AKA9.get(k, k)
        if re.fullmatch(r'현대[ㆍ·/및와과]?기아(?:자동)?차?(?:그룹)?', k): return [by[x] for x in ('현대자동차', '기아') if x in by]
        if k == '현대자동차그룹': return [by['현대자동차']]
        if k in by: return [by[k]]
        for z in S:
            if k.startswith(z) and len(z) > 2 and KIN9.match(k[len(z):]): return [by[z]]
        return []
    return f
KM = collections.defaultdict(dict)   # 고객 → {파는 회사: 근거의 갈래}. bigs 가 채우고 find.js 의 ck 로 나간다
ckof = lambda cu: {k: ''.join(KM[k].get(c, 'r') for c in a) for k, a in cu.items()}   # cu 와 같은 차례의 글자
def bigs(cu):
    """큰 고객 표와 글, 공급계약의 상대를 cu 에 더하고, 몫을 적은 것은 cs 에 [매출의 %, 적힌 이름, 접수번호, 별도 1, 기간]. 자회사에 판 것은 뺀다"""
    P = open(PUB + 'prokr.js', encoding='utf-8').read(); co = json.loads(re.sub(r';?\s*$', '', P.split('window.PROKR=', 1)[1].split('\n')[0]))['co']; f9 = linker(co); B = {k: set(v) for k, v in cu.items()}; cs = collections.defaultdict(dict); KM.clear(); CT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../src/custtab.json'), encoding='utf-8'))['r']; n = collections.Counter(); bare = lambda s: re.sub(r'\(주\)|㈜|주식회사|\s', '', s)
    for f in sorted(os.listdir(PUB + 'fact')):
        c = f[:-3]; d = js(PUB + 'fact/' + f); T = d.get('top') or {}; L = []
        if c not in co: continue
        nm = {z[0]: z for z in T.get('nm') or []}; per = f"{T['m'][0]}년 {int(T['m'][1])}월~2026년 9월" if T.get('m') else '2026년 1~9월'
        for i, r in enumerate(T.get('r') or []):
            if len(r) > 4 and r[4] == 1: continue
            a = nm.get(i); L.append((a[1] if a else r[0], [a[2]] if a and a[2] else [] if a else f9(r[0]), r[2], T.get('no'), int(bool(T.get('sep'))), per, '큰 고객 표'))
        for r in (d.get('tc') or {}).get('r') or []: L.append((r[0], [r[1]] if r[1] else f9(r[0]), None if r[5] or r[4] else r[2], d['tc'].get('no'), 0, r[3] or '', '글'))
        for e, kd in proofs(d):
            if len(e) > 5 and e[5] == 1: continue
            p = next((q[1] for q in e[2] if q[1] is not None and 0 < q[1] <= 100 and q[3:4] == ['전체'] and not (q[4:5] or [0])[0]), None); L.append((e[0], [e[1]] if e[1] else f9(e[0]), p, d.get('rc') or '', 0, f"{d.get('y')}년", {'r': '사업보고서', 'd': '계약', 'b': '상대'}[kd]))
        for x in d.get('deal') or []:
            if x['k'] == 'con' and x.get('live') and x.get('w') and not x.get('sub'):
                for w in re.split(r' ?, ?| 및 (?!그)| ?/ ?', x['w']): L.append((w, f9(w), None, x['no'], 0, '', '계약'))
        for r in (CT.get(c) or {}).get('r') or []:   # 분기보고서의 매출처 표 (custtab.py)
            L.append((r[0], [r[1]] if r[1] else f9(r[0]), r[3] if r[6] and not r[4] else None, CT[c]['no'], 0, '2026년 1~9월', '매출처 표'))
        for name, K, p, no, sep, per, src in L:
            for k in K or ([bare(name)] if bare(name) in cu else []):
                if k == c: continue
                if c not in B.setdefault(k, set()): B[k].add(c); n[src] += 1
                KD = {'큰 고객 표': 't', '글': 't', '매출처 표': 's', '사업보고서': 'r', '계약': 'd', '상대': 'b'}[src]; KM[k][c] = KD if 'tsrdb'.index(KD) < 'tsrdb'.index(KM[k].get(c, 'b')) else KM[k].get(c, KD)
                if p is not None and 0 < p <= 100.5 and c not in cs[k]: cs[k][c] = [round(p, 1), name[:40], no or '', sep, per]
    print('큰 고객으로 더한 줄', dict(n), '몫이 있는 줄', sum(map(len, cs.values()))); return {k: sorted(v) for k, v in sorted(B.items()) if v}, {k: v for k, v in sorted(cs.items()) if v}
def cu_only():
    """고객 줄만 새로"""
    p = PUB + 'find.js'; s = open(p, encoding='utf-8').read(); o = json.loads(s[s.index('=') + 1:].rstrip().rstrip(';')); o['cu'], o['cs'] = bigs(abroad(buyers())); o['ck'] = ckof(o['cu']); open(p + '.new', 'w', encoding='utf-8').write('window.PROFIND=' + json.dumps(o, ensure_ascii=False, separators=(',', ':')) + ';'); os.replace(p + '.new', p)
def same9(t, m):
    """돈육, 비육돈, 생돈은 돼지고기, 육계와 도계육은 닭고기. 같은 것을 다른 말로 적은 회사도 함께 찾게 뒤에 붙여요. 사료, 백신, 돼지고기가 아닌 '포크'(부품)는 빼요"""
    if re.search(r'사료|백신|양돈용|양계용|기자재|비료|약$', t): return m
    a = [w for p, w in ((r'돈육|돈지육|비육돈|생돈|육돈|돼지|양돈|하이포크|선진포크|포크빌', '돼지고기 돈육 양돈'), (r'육계|생계|도계|토종닭|통닭|닭고기|삼계', '닭고기'), (r'한우|우육|쇠고기|소고기', '소고기')) if re.search(p, t)]
    return ' '.join(x for x in [m, *a] if x)
def goods():
    """매출 품목: 회사마다 [이름, 매출에서 차지하는 %, 같은 줄의 다른 말]. '우유 만드는 회사'처럼 사전에 없는 제품을 찾는 데 쓴다"""
    o = {}; bad = re.compile(r'^(?:[\d,.()%\s\-–△+~]*|내 ?수|수 ?출|합 ?계|소 ?계|제품|상품|제품상품|제품 및 ?상품|기타|용역|매출액?|국내|해외|천원|백만원|원|수익|계|총계|외 ?부|기타매출|-)$')
    for f in os.listdir(PUB + 'fact'):
        d = js(PUB + 'fact/' + f); L = []; seen = set()
        for x in (d.get('sold') or {}).get('r') or []:
            nm = [z.strip() for z in [*(x[0] or '').split(','), x[1] or ''] if z and not bad.match(z.strip())]; more = [z.strip() for z in re.split(r' \| | // ', x[6] if len(x) > 6 and x[6] else '') if not bad.match(z.strip()) and not re.search(r'\d{3}', z)]
            t = nm[-1] if nm else ''; m = ' '.join(dict.fromkeys(z for z in nm[:-1] + more if z != t))[:90]
            m = same9(t + ' ' + m, m)
            if t or m: L.append([t[:40], round(x[4], 1) if isinstance(x[4], (int, float)) else None, m]); seen.add(t)
        for x in d.get('make') or []:
            t = ' '.join(z.strip() for z in x['t'].split('>') if not bad.match(z.strip()))[:60]
            if t and t not in seen: L.append([t, None, same9(t, '')]); seen.add(t)
        if L: o[f[:-3]] = L[:24]
    return o
def putgoods():
    """매출 품목은 회사 찾기 화면에서만 쓰므로 따로 둔다: public/findp.js"""
    o = goods(); open(PUB + 'findp.js.new', 'w', encoding='utf-8').write('window.PROFINDP=' + json.dumps(o, ensure_ascii=False, separators=(',', ':')) + ';'); os.replace(PUB + 'findp.js.new', PUB + 'findp.js'); print('매출 품목', len(o))
def dates(E):
    """합병과 분할: 회사가 적은 기일을 여섯째 칸에. '앞둔'을 가리는 데 쓴다"""
    n = 0
    for c in E:
        if not (E[c].get('merge') or E[c].get('split')) or not os.path.exists(PUB + 'evx/' + c + '.js'): continue
        D = {}
        for e in js(PUB + 'evx/' + c + '.js')['i']:
            if e.get('end') and re.fullmatch(r'\d{8}', str(e['end'])):
                for no in [e['no'], e.get('no0'), *[x[1] for x in e.get('fix') or []]]: D[no] = str(e['end'])
        for k in ('merge', 'split'):
            for z in E[c].get(k, []):
                if z[1] in D: z[2:] = [z[2] if len(z) > 2 else 0, None, None, D[z[1]]]; n += 1
    print('합병과 분할의 기일', n)

PLANT = re.compile(r'공장|(?:생산|제조) ?(?:시설|설비|라인|동|기지|거점|센터)[^/]{0,24}(?:신설|신축|증설|증축|확장|확충|확대|건설|구축|조성|확보)|증설|증축|제조 ?시설|(?<![A-Za-z])Fab(?![A-Za-z])|팹 |M\d+ ?건설|생산 ?기반 ?확보|GMP ?(?:수준의 )?[^/]{0,12}시설')
NOTP = re.compile(r'항공기|선박|(?:컨테이너|벌크|유조|운반)선|VLCC|VLGC|CBM|\d척|호텔|데이터 ?센터|물류센터')
def parts(E):
    """시설투자와 부동산 취득 가운데 공장만(plant), 분할만(spin), 주식교환과 이전만(swap). 공시 제목과 회사가 적은 구분, 목적, 물건 이름으로 가른다.
    내용을 못 읽은 시설투자는 공장이라고도 아니라고도 하지 않고 번호를 px 에 남긴다. 돌려줌: {회사: [[날짜, 번호, 자회사]]}"""
    n = collections.Counter(); px = {}
    for c in E:
        for k in ('plant', 'spin', 'swap'): E[c].pop(k, None)
        if not (E[c].get('fac') or E[c].get('split')): continue
        I = {}
        if os.path.exists(PUB + 'evx/' + c + '.js'):
            for e in js(PUB + 'evx/' + c + '.js')['i']:
                for no in [e['no'], e.get('no0'), *[x[1] for x in e.get('fix') or []]]:
                    if no and (no not in I or I[no].get('u')): I[no] = e
        for z in E[c].get('fac') or []:
            e = I.get(z[1]); t = ' / '.join([e.get('t') or '', *[str(x[1]) for x in e.get('raw') or [] if len(x) == 2 and re.search('구분|목적|무엇|물건', str(x[0]))]]) if e else ''
            if not e or e.get('u') and not PLANT.search(t): px.setdefault(c, []).append(z[:3]); n['모름'] += 1
            elif PLANT.search(re.sub('공장 ?자동화', '', t)) and not NOTP.search(e.get('t') or ''): E[c].setdefault('plant', []).append(list(z)); n['공장'] += 1
            elif re.search(r'생산|수요|CAPA|설비|시설 ?투자', t, re.I) and not re.search('임대|사옥|부동산|항공기|엔진|선박|건조|GPU|호텔|연구|건물|토지|데이터|장비|개발|예식장|운영|소각', t) and not NOTP.search(t): px.setdefault(c, []).append(z[:3]); n['공장인지 안 적힘'] += 1
            else: n['공장 아님'] += 1
        for z in E[c].get('split') or []:
            t = (I.get(z[1]) or {}).get('t') or ''; k = 'swap' if re.search('교환|이전', t) else 'spin' if '분할' in t else None; n[k or '못 가름'] += 1
            if k: E[c].setdefault(k, []).append(list(z))
    trials(E); print('가른 공시', dict(n)); return px
def trials(E, last=None):
    """임상시험: 결과(tres)와 계획 신청, 승인(trial). '투자 판단 관련 주요 경영사항' 의 괄호 속 제목으로만 가른다"""
    n = collections.Counter()
    for f in os.listdir(PUB + 'evx'):
        c = f[:-3]
        for k in ('clin', 'trial', 'tres'): E.get(c, {}).pop(k, None)
        for e in js(PUB + 'evx/' + f)['i']:
            t = e.get('t') or ''
            if e['d'] < FROM or e['ty'] != 'etc' or '임상' not in t or re.search('원료|위탁|위수탁|공급|검체', t): continue
            k = 'tres' if re.search('결과|종료|완료|중단|탑라인|톱라인', t) else 'trial' if re.search('신청|승인|계획|개시', t) else None
            if k:
                for kk in (k, 'clin'): E.setdefault(c, {}).setdefault(kk, []).append([e['d'], e['no']] + ([1] if e.get('sub') else []))
                n[k] += 1
        for k in ('clin', 'trial', 'tres'):
            if k in E.get(c, {}): E[c][k].sort(reverse=True); E[c][k] = E[c][k][:12]
    print('임상', dict(n))
SIDES = ('cbuy', 'fine', 'sued', 'suer', 'lawpat', 'lend', 'coll', 'wdpaid', 'wdcb', 'wdmg', 'ware', 'techo', 'techi', 'stopb', 'stopp', 'stopc', 'dflt', 'capx', 'land', 'spinp', 'spini')
def sides(E, last):
    """방향이 있는 공시: 누가 걸고 누가 당했나, 빌려준 쪽인가, 사 온 쪽인가. 제목과 회사가 적은 원고 이름으로만 가른다. 모르는 것은 어느 쪽에도 넣지 않는다"""
    n = collections.Counter(); NM = {c: re.sub(r'\(주\)|㈜|주식회사|\s', '', v[0]) for c, v in js2(PUB + 'prokr.js')['co'].items()}
    for c in E:
        for k in SIDES: E[c].pop(k, None)
    for f in os.listdir(PUB + 'evx'):
        c = f[:-3]
        for e in js(PUB + 'evx/' + f)['i']:
            t = e.get('t') or ''; y = e['ty']; K = []; raw = ' '.join(str(x[1]) for x in e.get('raw') or [])
            if not FROM <= e['d'] <= last: continue
            wd = re.search('철회|미발행|취소 ?결정', t)
            if y == 'cbback' and not re.search('재매각|철회', t): K.append('cbuy')
            if re.match('벌금', t): K.append('fine')
            if y == 'law' and not re.match('벌금', t):
                if '특허' in t + raw: K.append('lawpat')
                w = re.sub(r'\(주\)|㈜|주식회사|\s', '', e.get('who') or '')
                if w and NM.get(c): K.append('suer' if NM[c] in w else 'sued')
            if y == 'guar' and re.match('금전 ?대여', t): K.append('lend')
            if y == 'guar' and '담보' in t: K.append('coll')
            if wd and y == 'paid': K.append('wdpaid')
            if wd and y == 'cb': K.append('wdcb')
            if wd and y == 'merge' and '합병' in t: K.append('wdmg')
            if y == 'inv' and re.search('물류|창고', t) and not wd and not re.search('자동화 ?(?:설비|시스템)$', t): K.append('ware')
            if y == 'inv' and not wd: K.append('land' if re.search('유형 ?자산|토지|건물|부동산|빌딩|부지|사옥|대지', t) and not re.search('시설 ?투자|신축|증축|설비|건설', t) else 'capx')
            if y == 'merge' and '회사 분할' in t and not wd and '합병' not in t: K += (['spinp'] if '물적' in t + raw else ['spini'] if '인적' in t + raw else [])
            if y == 'stop' and '취소된' not in t: K.append('stopb') if t.startswith('영업정지') else K.append('stopp') if t.startswith('생산중단') else K.append('stopc') if t.startswith('거래처') else None
            if y == 'reorg' and '원리금' in t: K.append('dflt')
            if y == 'etc' and re.search('기술 ?(?:이전|수출|도입)|라이[선센]스', t) and re.search('계약', t) and not re.search('해지|종료|변경|반환|양해각서', t): K.append('techi' if re.search('도입|확보|연구개발을 위한|라이[선센]스 ?인', t) else 'techo')
            for k in K: E.setdefault(c, {}).setdefault(k, []).append([e['d'], e['no']] + ([1] if e.get('sub') else []) if k not in ('capx', 'land', 'ware', 'lend', 'coll', 'cbuy', 'fine') else [e['d'], e['no'], 1 if e.get('sub') else 0, round(e['amt'] / 1e8, 1) if e.get('amt') else None, e.get('pct') if k in ('capx', 'land') else None]); n[k] += 1
    for c in E:
        for k in SIDES:
            if k in E[c]: E[c][k] = sorted({z[1]: z for z in E[c][k]}.values(), reverse=True)[:12]
    print('방향을 가른 공시', dict(n), {k: sum(k in v for v in E.values()) for k in SIDES})
def js2(p): t = open(p, encoding='utf-8').read(); return json.loads(t[t.index('{'):].rstrip().rstrip(';'))
def raws():
    """사 오는 재료: 회사가 매입 표에 적은 이름만. 파는 물건(findp)과 섞지 않는다. 표의 비고에 적힌 재료 이름도 넣는다"""
    o = {}; bad = re.compile(r'^(?:기타|원재료|원료|부재료|상품|제품|재료|외주.*|합계|소계|계|매입|국내|수입|[\W\d]*)$')
    for f in os.listdir(PUB + 'fact'):
        L = []
        for b in js(PUB + 'fact/' + f).get('buy') or []:
            q = (b.get('q') or '').split(' | '); m = q[-1].strip() if len(q) > 4 and not re.search(r'\d{3}|%|\(주\)|㈜|^-?$', q[-1]) and not any(z[0] in q[-1] for z in b.get('s') or []) else ''
            for t in (b.get('i') or '', b.get('k') or '', m):
                t = re.sub(r'\s+', ' ', t).strip()[:48]
                if t and not bad.match(re.sub(r'\s*\((?:국내|수입|내수|해외)\)$', '', t)) and [t, b.get('p')] not in L and all(z[0] != t for z in L): L.append([t, round(b['p'], 1) if isinstance(b.get('p'), (int, float)) and 0 < b['p'] <= 100 and t == re.sub(r'\s+', ' ', b.get('i') or '').strip()[:48] else None])
        if L: o[f[:-3]] = L[:40]
    print('사 오는 재료', len(o), sum(map(len, o.values()))); return o
def split_only():
    """공시 목록과 숫자는 그대로 두고 가른 것만 새로"""
    p = PUB + 'find.js'; s = open(p, encoding='utf-8').read(); o = json.loads(s[s.index('=') + 1:].rstrip().rstrip(';')); o['px'] = parts(o['ev']); sides(o['ev'], o['asof']); o['rm'] = raws()
    open(p + '.new', 'w', encoding='utf-8').write('window.PROFIND=' + json.dumps(o, ensure_ascii=False, separators=(',', ':')) + ';'); os.replace(p + '.new', p)
def main(src, repo):
    sq = lambda t: re.sub(r'\(.*?\)|[\s·ㆍ,.]', '', t); G = lambda *a: subprocess.run(['git', '-C', repo, *a], capture_output=True, check=True).stdout
    E = collections.defaultdict(lambda: collections.defaultdict(list)); un = collections.Counter(); last = ''; R = [(k, re.compile(p)) for k, p in EV]; seen = set()
    fold = os.path.isdir(repo + '/events-kr/list')   # 풀어 둔 공시 폴더면 git 없이 읽는다
    for f in (sorted('list/' + z for z in os.listdir(repo + '/events-kr/list')) if fold else G('ls-tree', '-r', '--name-only', 'origin/data-events-kr').decode().split()):
        m = re.search(r'list/([A-Z])-(\d{6})', f)
        if not m or m[2] < FROM[:6]: continue
        for c, d, no, t, *_ in (json.load(gzip.open(f'{repo}/events-kr/{f}')) if fold else json.loads(gzip.decompress(G('show', f'origin/data-events-kr:{f}')))):
            if d < FROM or no in seen: continue
            seen.add(no); last = max(last, d)
            if re.match(r'\s*\[(?!첨부추가)', t) or '철회' in t: continue
            sub = int(bool(re.search(r'(?<!투)자회사|종속회사', t))); z = sq(t); z = re.sub(r'^주요사항보고서', '', z) or sq(t.replace('주요사항보고서', '').strip('() '))
            if t.startswith('주요사항보고서'): z = re.sub(r'[\s()·ㆍ]', '', t.replace('주요사항보고서', ''))
            k = next((k for k, p in R if p.search(z)), None)
            if k: E[c][k].append([d, no] + ([1] if sub else []))
            elif not re.search('기업설명회|소유주식|주주총회|감사보고서|주주명부|기준가|안내공시|보고서|풍문|주식명의|추가상장|변경상장', z): un[z[:24]] += 1
    for c in E:
        for k in E[c]: E[c][k].sort(reverse=True); E[c][k] = E[c][k][:12]
    putgoods(); F = facts(); reorgs(E); amounts(E, last); dates(E); px = parts(E); sides(E, last)
    cu, cs = bigs(abroad(buyers())); out = {'asof': last, 'ev': E, 'f': F, 'cu': cu, 'ck': ckof(cu), 'cs': cs, 'su': sellers(), 'px': px, 'rm': raws()}; s = 'window.PROFIND=' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';'; open(PUB + 'find.js', 'w', encoding='utf-8').write(s)
    print('사건', len(E), {k: sum(k in v for v in E.values()) for k, _ in EV}, f'{len(s) / 1e6:.1f}MB', last); print('못 넣은 제목', un.most_common(25)); print('사실', {k: sum(k in v for v in F.values()) for k in ('rate', 'cust', 'ord', 'inv')})
    P = [re.compile('|'.join(ONE.get(p) or rx(p) for p in w)) for w in W]; ALL = re.compile('|'.join(f'(?:{p.pattern})' for p in P)); IX = [{} for _ in W]
    for f in sorted(os.listdir(src)):
        c = f[:6]; x = json.load(gzip.open(os.path.join(src, f), 'rt', encoding='utf-8')); ys = [k for k, r in x['reports'].items() if r.get('biz')]
        if not ys: continue
        r = x['reports'][max(ys)]; B = [(k[:1], t) for k, t in r['biz'].items() if k[:1] in '1234']; full = '\n'.join(t for _, t in B)
        if not ALL.search(full): continue
        BD = {}
        for k_, t_ in B: BD.setdefault(k_, t_)
        B = list(BD.items())
        for i, p in enumerate(P):
            hit = [(k, m) for k, t in B for m in p.finditer(t)]
            if not hit: continue
            pr = [h for h in hit if h[0] in '24']; top = []
            for h in pr:   # 제품이나 매출 표에서 금액이나 비중이 같이 적힌 줄
                t = BD[h[0]]; a = t.rfind('\n', 0, h[1].start()) + 1; b = t.find('\n', h[1].end()); ln = t[a:b if b > 0 else len(t)]
                if ln.count(' | ') >= 2 and len(ln) < 420 and AMT.search(ln) and not CHAN.search(ln): top.append(h)
            k, m = (top or pr or hit)[0]; t = BD[k]; a = max(t.rfind('\n', 0, m.start()), t.rfind('. ', 0, m.start()) + 1, t.rfind('다.', 0, m.start()) + 1); b = min([z for z in (t.find('\n', m.end()), t.find('다.', m.end()) + 2 if t.find('다.', m.end()) > 0 else -1) if z > 0] or [len(t)])
            q = re.sub(r'\s+', ' ', t[a + 1:b]).strip(' .'); j = q.find(m[0])
            if len(q) > 130: s0 = max(0, j - 50); q = ('… ' if s0 else '') + q[s0:s0 + 125].strip() + ' …'
            IX[i][c] = [3 if top or len(pr) >= 8 else 2 if pr else 1, len(hit), q]
    import protheme; Z = protheme.build(src, {'w': [list(w) for w in W], 'x': IX})   # 주요 테마는 손으로 고른 표로
    s = 'window.PROFINDW=' + json.dumps(Z, ensure_ascii=False, separators=(',', ':')) + ';'; open(PUB + 'findw.js', 'w', encoding='utf-8').write(s); print('말', len(W), f'{len(s.encode()) / 1e6:.1f}MB'); print([(w[0], sum(v[0] == 3 for v in x.values()), len(x)) for w, x in zip(W, IX)])
def reorgs(E):
    """회생, 파산, 부도: 출자한 곳이나 보증 선 곳의 일은 남의 일로 적고([2] = 1), 신청이 기각됐거나 거둬들인 것은 뺀다(항고해서 다시 신청한 것은 남는다)"""
    n = collections.Counter()
    for c in list(E):
        L = E[c].get('reorg'); f = PUB + 'evx/' + c + '.js'
        if not L or not os.path.exists(f): continue
        I = js(f)['i']; T = {}; back = 0
        for e in I:
            for no in [e['no'], *[x[1] for x in e.get('fix') or []]]: T[no] = (T.get(no) or '') + ' ' + re.sub(r'\s', '', e.get('t') or '')
            if e['ty'] == 'reorg' and any(re.search('회생.*취하', str(z[1])) and len(str(z[1])) < 60 for z in e.get('raw') or []): back = max(back, int(e['no'][:8]))
        for z in L:
            if re.search('출자|피보증|담보제공|자회사|종속회사', T.get(z[1], '')) and not (len(z) > 2 and z[2]): z[2:3] = [1]; n['남의 일'] += 1
        for kind in ('회생', '파산'):
            own = sorted((z for z in L if not (len(z) > 2 and z[2]) and kind in T.get(z[1], '')), key=lambda z: z[:2])
            if not own: continue
            end = re.search('기각|취하|사유해소', T[own[-1][1]]) and '항고' not in T[own[-1][1]]
            if end or kind == '회생' and back >= int(own[-1][0]): L[:] = [z for z in L if z not in own]; n[kind + ' 기각이나 취하'] += 1
        if not L: del E[c]['reorg']
    print('회생과 파산에서 거른 것', dict(n))
def amounts(E, last):
    """공시마다 회사가 적은 금액(억 원)과 매출이나 자기자본에 견준 비율을 붙인다: [날짜, 번호, 자회사, 금액, 비율]. 읽지 못한 공시는 비워 둔다. 중대재해 발생도 넣는다"""
    n = collections.Counter(); g = collections.Counter()
    for c in os.listdir(PUB + 'evx'):
        o = js(PUB + 'evx/' + c); c = c[:-3]; A = {}
        for e in o['i']:
            if e.get('amt') or e.get('pct') is not None:
                for no in [e['no'], *[x[1] for x in e.get('fix') or []]]: A[no] = (round(e['amt'] / 1e8, 1) if e.get('amt') else None, e.get('pct'), e.get('of'))
            t = e.get('t') or ''; kk = 'acci' if t == '중대재해 발생' else 'ctrl' if re.search('경영권 ?분쟁', t) and '제기' in t else 'pat' if re.search(r'특허권? ?취득', t) else 'join' if re.match('주식 병합( 결정$|,|$)', t) else 'spl' if re.match('주식 분할( 결정$|,|$)', t) else 'vup' if t.startswith('기업가치 제고 계획') and '이행현황' not in t else 'ppes' if re.match(r'유형자산 (?:처분|양도) 결정', t) or e['ty'] == 'sell' and e.get('of') == '자산' else 'mdiv' if re.search(r'\((?:중간|분기)배당\)', t) else None   # 제목 묶음에 없는 사건
            if kk and FROM <= e['d'] <= last and not any(z[1] == e['no'] for z in E.get(c, {}).get(kk, [])): E.setdefault(c, {}).setdefault(kk, []).append([e['d'], e['no']] + ([1] if e.get('sub') else []))
        for k, L in E.get(c, {}).items():
            if k in ('acci', 'ctrl', 'pat', 'join', 'spl', 'vup', 'ppes', 'mdiv'): L.sort(reverse=True); continue
            for i, z in enumerate(L):
                n[k] += 1; a = A.get(z[1])
                if a and k in AMTS: g[k] += 1; L[i] = [z[0], z[1], z[2] if len(z) > 2 else 0, a[0], a[1] if k in PCTS and (k not in ('con', 'end') or '매출' in (a[2] or '매출')) else None]
    print('금액을 읽은 공시', {k: f'{g[k]}/{n[k]}' for k in AMTS})
AMTS = ('cb', 'bw', 'eb', 'paid', 'both', 'buy', 'sell', 'acq', 'disp', 'fac', 'con', 'end', 'guar', 'law'); PCTS = ('con', 'end', 'fac', 'acq', 'disp')
def again():
    """공시 목록은 그대로 두고 fact 에서 온 숫자만 새로"""
    p = PUB + 'find.js'; s = open(p, encoding='utf-8').read(); o = json.loads(s[s.index('=') + 1:].rstrip().rstrip(';')); a = o['f']; o['f'] = b = facts(); o['cu'], o['cs'] = bigs(abroad(buyers())); o['ck'] = ckof(o['cu']); o['su'] = sellers(); putgoods(); reorgs(o['ev']); amounts(o['ev'], o['asof']); dates(o['ev']); o['px'] = parts(o['ev']); sides(o['ev'], o['asof']); o['rm'] = raws()
    if len(b) < len(a) * .9: raise SystemExit(f'회사가 너무 줄었어요: {len(a)} -> {len(b)}')
    open(p + '.new', 'w', encoding='utf-8').write('window.PROFIND=' + json.dumps(o, ensure_ascii=False, separators=(',', ':')) + ';'); os.replace(p + '.new', p); print('회사 찾기의 사실', {k: (sum(k in v for v in a.values()), sum(k in v for v in b.values())) for k in ('rate', 'cust', 'ord', 'inv')})
if __name__ == '__main__': cu_only() if sys.argv[1:] == ['--cu'] else split_only() if sys.argv[1:] == ['--split'] else cap_only(sys.argv[2]) if sys.argv[1:2] == ['--cap'] else again() if sys.argv[1:] == ['--fact'] else main(sys.argv[1], sys.argv[2])
