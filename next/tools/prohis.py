#!/usr/bin/env python3
"""Pro 거래 상대: 언제부터 적힌 상대인가(보고서 15개), 재료마다 산 돈, 지금은 안 적힌 곳, 상대 회사가 적은 것.
모든 줄은 보고서에서 그대로 찾는다. 없으면 멈춘다. AI 없음."""
import gzip, json, os, re
HIST = '/tmp/hist/history-kr'; HERE = os.path.dirname(__file__); PER = [f'{y}.{m}' for y in (2023, 2024, 2025, 2026) for m in ('03', '06', '09', '12')][:15]
num = lambda s: float(re.sub(r'^(\d{1,3})\.(\d{3})$', r'\1\2', re.search(r'[\d,]+(?:\.\d+)?', s)[0]).replace(',', ''))   # 300.960 처럼 쉼표 대신 점을 찍은 줄이 있다
D = 'https://dart.fss.or.kr/dsaf001/main.do?rcpNo='
class Co:
    def __init__(s, c): s.d = json.load(gzip.open(f'{HIST}/{c}.json.gz')); s.x = {p: v[2].split('\n') for p, v in s.d.items()}; s.o = dict(rows={}, link={}, gone=[], them={}, add=[], got={})
    def row(s, k, t, pat, amt=None, names=(), side=0, scale=.01, cut=None, zero=0):
        """names: [보이는 이름, 찾는 말, 지금 화면에 있나]"""
        L = {}
        for p in PER:
            if p not in s.x: continue
            h = [l for l in s.x[p] if re.search(pat, l)]
            if cut: h = [m[0] for l in h for m in [re.search(cut, l)] if m]
            L[p] = ' ／ '.join(h[:120]) or ('-' if zero else '')
        assert L.get('2026.09'), (k, pat)
        a = {}
        if amt is not None:
            for p, l in L.items():
                if not l: continue
                try: a[p] = sum(num(z.split(' | ')[amt]) for z in l.split(' ／ ')) * scale
                except Exception: print('금액 못 읽음', k, p, l[:120])
        q = [None if p not in a else a[p] if p.endswith('03') else a[p] - a[z] if (z := f'{p[:4]}.{int(p[5:]) - 3:02d}') in a else None for p in PER]
        s.o['rows'][k] = dict(t=t, q=[None if v is None else round(v, 1) for v in q], no=[s.d[p][0] if p in s.d else None for p in PER])
        for n, r, now in names:
            f = [None if not L.get(p) else 1 if re.search(r, L[p]) else 0 for p in PER]
            if not any(f): raise SystemExit(f'이름 없음 {k} {n}')
            if now: assert f[-1] == 1, (k, n, f)
            else: assert f[-1] == 0, (k, n, f)
            last = max(i for i, v in enumerate(f) if v); lab = next(z for z in (L[PER[last]].split(' ／ ')) if re.search(r, z))
            if now: s.o['link'][f'{side}|{n}'] = [k, f]
            else: s.o['gone'].append(dict(side=side, n=n, k=k, f=f, no=s.d[PER[last]][0], per=PER[last], line=lab[:260]))
        print(k, 'q', s.o['rows'][k]['q']); [print('   ', n, ''.join('-' if v is None else str(v) for v in f_)) for n, f_ in [(a_, s.o['link'].get(f'{side}|{a_}', [0, None])[1] or next((g['f'] for g in s.o['gone'] if g['n'] == a_ and g['k'] == k), [])) for a_, _, _ in names]]
SEEN = {}
def biz(c):
    if c not in SEEN: SEEN[c] = json.load(gzip.open(f'/tmp/biz2/business-kr/{c}.json.gz'))
    return SEEN[c]
def them(c, *q):   # 상대 회사 사업보고서의 줄 그대로
    z = biz(c); [z['F'].index(x) for x in q]; return dict(src=f"{NAME[c]} {z['name'].replace('[기재정정]', '')}", url=D + z['no'], q=list(q))
NAME = {k: v[0] for k, v in json.loads(re.search(r'\{.*\}', open('/home/claude/pro-sian/prokr.js').read(), re.S)[0])['co'].items()}
OUT = {}
# ---- 삼성전기
e = Co('009150'); M = lambda k: rf'\| 원자재 \| {k}'
e.row('ccl', '기판의 동박 적층판', M('CCL'), 4, [('미쓰비시', 'MITSUBISHI', 1), ('레조낙', 'RESONAC', 1), ('LG화학', 'LG화학', 0), ('두산', 'DOOSAN', 0)])
e.row('chem', '기판 도금 약품', M('약품류'), 4, [('아토텍', 'ATOTECH', 1), ('미원화학', '미원화학', 1), ('NR G&C', 'NR G&C', 0), ('MEC', 'MEC', 0)])
e.row('paste', '콘덴서 금속 가루와 반죽', M('PASTE'), 4, [('쇼에이', 'SHOEI', 1), ('광보', 'GUANGBO', 1), ('KCM', 'KCM', 0)])
e.row('film', '콘덴서를 쌓을 때 쓰는 필름', M('FILM'), 4, [('도레이', 'TORAY', 1), ('코스모신소재', 'COSMO', 1)])
e.row('sens', '카메라용 이미지 센서', M('센서'), 4, [('삼성전자', '삼성전자', 1), ('소니', 'SONY', 1)])
e.row('act', '렌즈를 움직이는 구동장치', r'\| 원자재 \| (ACTUATOR|기타 반도체 \| [^|]* \| [^|]* \| [^|]* \| ACTRO)', 4, [('액트로', 'ACTRO', 1), ('해성옵틱스', 'HAESUNG', 1), ('옵트론텍', 'OPTRONTEC', 0), ('IM', r'\bIM\b', 0)])
e.row('cust', '보고서의 주요 고객 줄', r'^주요 ?고객 \| .*삼성전자|^(국 ?내|중국및 ?동남아|일 ?본|미 ?주|유 ?럽)[^|]* \| [^|]*수동소자[^|]* \| [^|]+ 등', None, [('삼성전자', '삼성전자', 1), ('TSMC', 'TSMC', 1), ('구글', 'Google|구글', 1), ('샤오미', 'Xiaomi', 1), ('테슬라', 'Tesla', 1), ('인텔', 'Intel', 1), ('소니', r'Sony', 1), ('신코', 'Shinko', 1), ('보쉬', 'Bosch', 1), ('콘티넨탈', 'Continental', 1), ('퓨처 일렉트로닉스', 'Future', 1), ('루트로닉', 'Rutronik', 1), ('애플', 'Apple', 0), ('앰코', '앰코', 0), ('델', 'Dell', 0), ('애브넷', r'(?i)avnet', 0)], side=1)
OUT['009150'] = e.o
# ---- 두산 전자BG
d = Co('000150'); J = r'- ?동박 ?:'
d.row('raw', '전자BG가 재료를 사는 데 쓴 돈', r'^㈜두산 전자BG \| ㈜두산 전자BG \| 원재료 등', 5)
d.row('foil', '구리 막', J, None, [('서킷포일', 'Circuit Foil', 1), ('코텍', 'Cotech', 1), ('미쓰이금속', 'Misui|Mitsui', 1), ('일진머티리얼즈', '일진머티리얼즈', 0), ('LS엠트론', 'LS엠트론', 0), ('JX금속', 'JX Metals', 0)], cut=r'- ?동박 ?:.*?(?=- ?G/F)')
d.row('glass', '유리 섬유 천', J, None, [('닛토보', 'Nitto Boseki', 1), ('타이완글라스', 'Taiwan Glass', 1), ('아사히카세이', 'Ashai Kasei', 1), ('바오텍', 'Baotek', 0), ('상하이그레이스', 'Shanghai Grace', 0)], cut=r'- ?G/F ?:.*?(?=- ?에폭시)')
d.row('resin', '에폭시 수지', J, None, [('국도화학', '국도화학', 1), ('코오롱인더스트리', '코오롱인더스트리', 1), ('일본화약', '일본화약', 1), ('다우케미칼', '다우케미칼', 0), ('UNO&COMPANY', 'UNO&COMPANY', 0)], cut=r'- ?에폭시 레진 ?:.*?(?=- ?(기타|상기))')
d.row('etc', '필름과 화학 재료', J, None, [('파미셀', '파미셀', 1), ('가네카', 'Kaneka', 1), ('어드마텍스', '어드마텍스', 1)], cut=r'- ?기타\(Film.*?(?=- ?상기)', zero=1)
for k in ('foil', 'glass', 'resin', 'etc'): d.o['rows'][k]['of'] = 'raw'
U = '사업보고서 (2025.12)'
d.o['add'].append(dict(t='동박 적층판을 사 가는 곳', s='상대 회사가 자기 보고서에 적은 것, 2025년', g=[['국내 기판 회사', [
  dict(n='대덕전자', t='353200', what='기판용 동박 적층판', amt='1,991억', two=1, note='동박 적층판(CCL)과 프리프레그를 LG화학 등과 함께 사 온 금액이에요. 두산 몫만 따로 적지는 않았어요.', them=them('353200', 'PCB제조/판매 | 원재료 | CCL | PCB제조 | 140,435 | 62.16% | ㈜엘지화학,㈜두산전자사업 外', 'PCB제조/판매 | 원재료 | PREPREG | PCB제조 | 58,707 | 25.98% | ㈜두산전자사업, ㈜엘지화학 外')),
  dict(n='이수페타시스', t='007660', what='층이 많은 기판용 재료', amt='3,125억', two=1, note='파나소닉, EMC와 함께 사 온 금액이에요. 두산 몫만 따로 적지는 않았어요.', them=them('007660', 'PCB사업 | 원재료 | THIN CORE | 회로형성 기본원자재 | 179,213 | 47.50% | PANASONIC, EMC, 두산전자', 'PCB사업 | 원재료 | PREPREG | 층간절연 및 접착 | 133,289 | 35.33% | PANASONIC, EMC, 두산전자')),
  dict(n='코리아써키트', t='007810', what='기판용 동박판', amt='1,468억', two=1, note='롯데 쪽 소재 회사, 제이너와 함께 사 온 금액이에요. 두산 몫만 따로 적지는 않았어요.', them=them('007810', 'PCB | 원재료 | 동박판 | PCB제조 | 124,291 | 20.90% | 두산전자, 롯데머터리얼외', '특수PCB | 원재료 | 동박판 | 특수PCB제조 | 22,540 | 3.79% | 두산전자, 제이너 외')),
  dict(n='디에이피', t='066900', what='스마트폰 기판의 바깥층 재료', amt='475억', two=1, note='다른 회사 것까지 합친 금액이에요.', them=them('066900', '원재료 | RCC 외 | PCB 외층 원판 외 | 47,508 | 48.19% | (주)두산전자 외')),
  dict(n='뉴프렉스', t='085670', what='휘는 기판용 동박 적층판', amt='', note='금액은 밝히지 않았어요.', them=them('085670', '당사는 두산전자, 이녹스 등으로 부터 FPCB의 주재료인 CCL(FPCB Base Film)과 CL(FPCB 절연용도)를 구입하고 있습니다.'))]]]))
OUT['000150'] = d.o
# ---- 한화오션
h = Co('042660')
h.row('steel', '재료를 사는 데 쓴 돈', r'^(상선|해양[^|]*|EP[^|]*|E&I|플랜트|기타|선박[^|]*) \| (원재료|상품)[^|]* \| .*(POSCO|포스코)', None, [('포스코', 'POSCO', 1), ('현대제철', '현대제철', 1), ('동국제강', '동국제강', 1), ('HD현대중공업', '현대중공', 1), ('한화엔진', 'HSD엔진|한화엔진', 1), ('두산에너빌리티', '두산중공업|두산에너', 1)])
T = {}
for p in PER:   # 합계 줄: 백만 원, 괄호는 몫
    if p in h.x: l = next(l for l in h.x[p] if re.search(r'^합 ?계 \| - \| - \| - \| [\d,]+ ?\(100', l)); T[p] = num(l.split(' | ')[4]) * .01
h.o['rows']['steel']['q'] = [None if p not in T else round(T[p], 1) if p.endswith('03') else round(T[p] - T[z], 1) if (z := f'{p[:4]}.{int(p[5:]) - 3:02d}') in T else None for p in PER]; print(h.o['rows']['steel']['q'])
h.row('cust', '사업마다 대표로 적은 고객', r'^(상선|해양|EP|E&I|플랜트)[^|]* \| (한화오션|대우조선해양)[^|]* \| ', None, [('마란가스', '(?i)maran gas', 1), ('방위사업청', '방위사업청', 1), ('페트로브라스', '(?i)petroleo', 1), ('미쓰이 OSK', r'Mitsui O\.S\.K', 0), ('조디악 해운', 'Zodiac', 0), ('노스오일컴퍼니', '(?i)north oil', 0), ('셰브론 호주', 'Chevron', 0), ('통영에코파워', '통영에코파워', 0), ('한화솔루션', '한화솔루션', 0)], side=1)
h.o['hush'] = ['1|페트로브라스']   # 표에는 2026년에 나왔지만 2023년 보고서부터 공사 상대로 적혀 있다
Z = lambda n, c, what, amt, note, *q: dict(n=n, t=c, what=what, amt=amt, note=note, them=them(c, *q))
h.o['them']['0|한화엔진'] = dict(amt='5,052억', note='한화엔진이 2025년에 한화오션에 판 금액이에요. 한화엔진 매출의 36.8%예요. 2024년 4월에 같은 한화 그룹이 됐어요.', **them('082740', '한화오션㈜ | 505,182 | 36.8 | -'))
h.o['add'].append(dict(into=0, g=[['상대 보고서에 적힌 곳, 2025년', [
  Z('현대스틸산업', '000720', '신안 해상풍력 하부 구조물과 설치', '6,116억', '현대건설 자회사예요. 두 공사의 계약 금액을 더했어요. 2027년 9월까지예요.', '국내 | 신안우이 OWF Project 중 FOU Supply | 한화오션(주) | 2025-11-24 | 2027-09-30 | 318,500 | 33,514 | 284,986', '국내 | 신안우이 해상풍력발전 하부구조물 운송 및 설치 공사 | 한화오션(주) | 2025-07-31 | 2027-09-30 | 293,079 | 27,178 | 265,901'),
  Z('동성케미컬', '102260', 'LNG선의 차가움을 지키는 단열재', '894억', '2024년 2월부터 2027년 12월까지의 계약 금액이에요.', 'LNG운반선의 초저온 보냉자재 공급계약 1. 계약금액 : 89,401,288,000원 2. 계약기간 : 2024-02-29~2027-12-31 3. 계약상대방 : 한화오션(주)'),
  Z('오리엔탈정공', '014940', '배에 다는 크레인과 구조물', '172억', '2025년에 판 금액이에요. 이 회사 매출의 8.3%예요.', '한화오션 | 17,175 | 8.3% | 15,444 | 7.4% | 11.2%'),
  Z('원일티엔아이', '136150', '잠수함의 수소 저장 장치 등', '114억', '2025년에 판 금액이에요. 이 회사 매출의 38.6%로 가장 큰 고객이에요.', '한화오션㈜ | 11,436,826 | 38.62% | 포스코이앤씨 | 20,325,628 | 48.18% | 한화오션(주) | 15,806,630 | 37.48%'),
  Z('HLB', '028300', '구명정 등 배에 싣는 설비', '33억', '2025년에 판 금액이에요. 이 회사 매출의 3.95%예요.', '한화오션(주) | 3,321,620 | 3.95 | -'),
  Z('KS인더스트리', '101000', '배에 다는 크레인 등', '23억', '2025년에 판 금액이에요. 한 해 전에는 11억 원이었어요.', '한화오션(주)/구.대우조선해양 | 2,269 | 1,120 | 102.59%')]]]))
EV = json.load(open(f'{HERE}/../src/proev.json'))['042660']['items']; A = {}
for i in EV:
    if i.get('grp') != 'con': continue
    w = dict(i['facts']).get('상대', ''); m = re.match(r'(.+?) 지역 선주', w)
    if m: A.setdefault(m[1], []).append(i)
won = lambda v: (lambda a: f"{a // 10000}조 {a % 10000:,}억" if a >= 10000 else f'{a:,}억')(round(v / 1e8))
h.o['add'].append(dict(into=1, g=[['이름을 숨긴 선주, 올해 공시', [dict(n=f'{k} 지역 선주', t=None, what=f'계약 {len(v)}건', amt=won(sum(x['amt'] for x in v)), note='회사가 지역만 밝혔어요. 여러 곳일 수 있어요.', evs=[[x['no'], x['d'], x['t'], x['won']] for x in v]) for k, v in sorted(A.items(), key=lambda z: -sum(x['amt'] for x in z[1]))]]]))
h.o['add'].append(dict(into=1, g=[['올해 공시에 이름이 나온 곳', [dict(n='오션윈드파워1', t=None, what='해상풍력 설치선 1척', amt='7,687억', note='한화오션이 지분을 가진 회사예요. 2026년 2월 6일 공시예요.', no='20260206800258')]]]))
OUT['042660'] = h.o
# ---- 크래프톤
k = Co('259960'); G = r"^(PLAYERUNKNOWN|PUBG|Subnautica|inZOI|DARK|The Callisto|MIMESIS|Dinkum)[^|]* \| [^|]+ \| |게임서비스를 제공하고 있습니다\. 구분 \| 계약상대방"
k.row('plat', '게임과 계약 상대를 적은 표', G, None, [('텐센트', 'Tencent', 1), ('프록시마 베타', 'Proxima', 1), ('카카오게임즈', '카카오게임즈', 1), ('밸브 (스팀)', 'Valve', 1), ('구글', 'Google', 1), ('애플', 'Apple', 1), ('마이크로소프트', 'Microsoft', 1), ('소니', 'Sony', 1), ('삼성전자', '삼성전자', 1), ('에픽게임즈', 'Epic', 0)])
ap = "PLAYERUNKNOWN'S BATTLEGROUNDS (Mobile) | Apple | 한국,일본,인도"; assert ap in k.x['2026.09']
k.o['add'].append(dict(into=0, g=[['앱 장터와 놀이 기기', [dict(n='애플', t=None, what='배틀그라운드 모바일, 한국과 일본과 인도', amt='', note='', raw=[['4. 매출, 주요 플랫폼과 퍼블리싱 계약', ap.split(' | ')[0], ap.split(' | ')[1:], 0]])]]]))
OUT['259960'] = k.o
# ---- 알테오젠: 계약마다 맺은 날과 이미 받은 돈
a = Co('196170'); x = a.x['2026.09']; W = {'Sanofi': '사노피', 'MSD': 'MSD', 'Intas': '인타스', 'Sandoz': '산도스', 'Daiichi': '다이이찌산쿄', 'MedImmune Ltd': '아스트라제네카 (영국 자회사)', 'MedImmune, LLC': '아스트라제네카 (미국 자회사)', 'Tesaro': 'GSK (자회사 테사로)', 'Biogen': '바이오젠', '비공개': '이름을 숨긴 곳', 'Novartis': '노바티스', 'Qilu': '치루제약', 'Cristalia': '크리스탈리아'}
KO = [('Upfront payment\\) - 1차분', '계약금 1차'), ('2차분 US\\$8', '계약금 2차'), ('Upfront', '계약금'), ('Signing fee', '계약을 고치며 받은 돈'), ('임상1상 개시', '임상 1상 시작'), ('임상3상 개시', '임상 3상 시작'), ('FDA', '미국 허가'), ('EMA', '유럽 허가'), ('판매 마일스톤', '판매가 목표를 넘음'), ('1차분', '단계 1차'), ('2차분', '단계 2차'), ('개발 마일스톤', '개발 단계')]
who = None
for l in x:
    if l.startswith('①계약상대방 | '): who = next((v for s_, v in W.items() if l[len('①계약상대방 | '):].startswith(s_)), None)
    m = re.match(r'⑥수취금액 \| (.*)', l)
    if m and who:
        t = m[1]; T_ = []
        for z in re.finditer(r'(?:^|[-,.]|\))\s*((?:(?!US\$|비공개).){0,70}?)\s*:?\s*(US\$[\d,]+|비공개) ?\((\d{4})\.\s?(\d{1,2}) 수취\)', t):
            lab = next((b for a_, b in KO if re.search(a_, z[0])), None); assert lab, z[0]
            T_.append([f'{z[3]}.{int(z[4]):02d}', lab, None if '비공개' in z[2] else num(z[2]) / 1e4])   # 만 달러
        s = sum(v[2] for v in T_ if v[2]); a.o['got'][f"{1 if who in ('치루제약', '크리스탈리아') else 0}|{who}"] = dict(a=T_, sum=s, raw=t[:700]); print(who, s, T_)
        who = None
lines = [l for l in x if re.match(r'ALT-B4 등\(재조합 히알루로니다제\) \| .* \| \d{4}\.\d\d\.\d\d \| ', l)]
for l in lines:
    c = l.split(' | '); n = next(v for s_, v in W.items() if c[1].startswith(s_)); a.o['got'].setdefault(f'0|{n}', dict(a=[], sum=0, raw=''))['on'] = c[3]
OUT['196170'] = a.o
OUT['PER'] = PER
json.dump(OUT, open(f'{HERE}/../src/prohis.json', 'w'), ensure_ascii=False, separators=(',', ':'))
