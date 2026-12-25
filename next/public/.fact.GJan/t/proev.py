#!/usr/bin/env python3
"""Pro 공시 탭 자료. 공시 원문의 정해진 표에서 규칙으로 금액, 상대, 날짜를 뽑는다 (AI 없음).
갈래: ma 인수와 합병, fund 돈 모으기, hold 주주, biz 사업, risk 위험, perf 실적, noise 알림"""
import glob, gzip, json, os, re
LIST, DOC, ASOF = '/tmp/ev2/events-kr/list', '/tmp/evdoc/events-doc-kr', '20261223'
KIND = [('noise', r'기업설명회|실적공시예고|소유주식변동신고|주주명부|주주총회|감사보고서|지배구조보고서|지속가능경영|공정거래자율|시장안내|매매거래정지및정지해제'), ('ma', r'합병|타법인주식|영업양[수도]|회사분할|분할결정|주식교환|풍문또는보도'), ('fund', r'유상증자|전환사채|신주인수권|교환사채|조건부자본|단기차입금|담보제공|채무보증'),
        ('hold', r'자기주식|주식소각|배당결정|무상증자|신탁계약|기업가치제고'), ('biz', r'공급계약|시설투자|유형자산|장래사업|투자판단'), ('risk', r'소송|영업정지|감자|부도|회생|거래정지|불성실|횡령|벌금|중대재해|해지'), ('perf', r'실적|손익구조|수시공시의무')]
sq = lambda t: re.sub(r'\s|ㆍ|·', '', t)
def kind(t):
    if '채무보증' in t: return 'fund'
    return next((k for k, p in KIND if re.search(p, sq(t))), 'noise')
def rows(x):
    out = []
    for l in x.split('\n'):
        c = []
        for p in l.split(' | '):
            if not c or c[-1] != p.strip(): c.append(p.strip())
        out.append(c)
    return out
def won(s):
    v = float(re.sub(r'[^\d.]', '', s) or 0) / 1e8; v = round(v) if v >= 1000 else v; jo, ok = int(v // 10000), round(v % 10000)
    return f'{jo}조 {ok:,}억' if jo and ok else f'{jo}조' if jo else f'{v:,.0f}억'
def day(s):
    m = re.findall(r'\d+', s or ''); return f'{m[0]}{int(m[1]):02d}{int(m[2]):02d}' if m and len(m) >= 3 and len(m[0]) == 4 else ''
LINK = lambda no: 'https://dart.fss.or.kr/dsaf001/main.do?rcpNo=' + no
NAME = [('Silicon Capacitor', '실리콘 캐패시터 공급', [0, 3]), ('및 Inductor', '콘덴서(MLCC)와 인덕터 공급', [0, 0]), ('MLCC', '콘덴서(MLCC) 공급', [0, 0]), ('패키지 기판', '반도체 기판 공급', [1, 0])]
def parse(no, dt, title, x):
    """돌려주는 것: t 무슨 일, amt 금액(원), pct 크기, of 무엇에 견준, facts, raw, dates"""
    R = rows(x); s = sq(title); cut = next((i for i, r in enumerate(R) if r[0] == '-' or r[0].startswith('## 타법인')), 0) if '기재정정' in title else 0; R2 = R[cut:]
    def g(key, last=True):
        for r in R2:
            for i, c in enumerate(r[:-1]):
                if key in c: return r[-1] if last else r[i + 1]
    def raw(*keys): return [[r[0] if len(r) == 2 else r[0] + ', ' + ' '.join(r[1:-1]), r[-1]] for k in keys for r in [next((r for r in R2 if any(k in c for c in r[:-1]) and len(r[-1]) < 90), None)] if r]
    if '공급계약' in s and '해지' not in s:
        n = g('체결계약명'); nm = next((a for a in NAME if a[0] in n), (n, n, None)); a = g('계약금액(원)')
        return dict(t=nm[1], amt=float(a.replace(',', '')), pct=float(g('매출액대비')), of='최근 매출', go=nm[2], facts=[['상대', '밝히지 않음. 회사는 "글로벌 대형기업"이라고만 적었어요' if '글로벌' in g('계약상대') else g('계약상대')], ['물건을 대는 기간', f"{g('시작일')} ~ {g('종료일')}"]] + ([['상대를 밝히는 때', f"{g('유보기한')}이 지난 다음 영업일"]] if len(g('유보기한')) > 3 else []), raw=raw('체결계약명', '계약금액(원)', '매출액대비', '계약상대'), end=day(g('종료일')))
    if '타법인주식' in s:
        n = re.sub(r'\(가칭\)|주식회사|\(주\)|\(.*?\)', '', g('회사명', False)).strip(); a = g('취득금액(원)') or g('양수금액(원)'); p = g('지분비율(%)'); d = g('취득예정일자') or g('양수예정일자'); c = next((r[-1] for r in R2 if len(r) > 2 and '거래상대방' in r[0] and '회사명' in r[1]), None)
        return dict(t=f'{n} 지분 {p}% 취득', amt=float(a.replace(',', '')), pct=float(g('자기자본대비')), of='자기자본', facts=[['하는 일', g('주요사업')], *([['파는 쪽', c]] if c else []), ['까닭', g('취득목적') or g('양수목적')], ['방법', g('취득방법') or '현금. 회사가 가진 돈과 빌린 돈']], raw=raw('회사명', '취득금액(원)', '양수금액(원)', '자기자본대비', '지분비율(%)', '예정일자'), end=day(d))
    if '시설투자' in s:
        return dict(t=g('투자대상'), amt=float(g('투자금액(원)').replace(',', '')), pct=float(g('자기자본대비')), of='자기자본', facts=[['까닭', g('투자목적')], ['기간', f"{g('시작일')} ~ {g('종료일')}"]], raw=raw('투자대상', '투자금액(원)', '자기자본대비', '종료일'), end=day(g('종료일')))
    if '유형자산' in s:
        sub = '종속회사' in title; return dict(t=('베트남 법인 ' if 'Vietnam' in x else '') + (g('취득목적') if sub else g('취득목적')), amt=float((g('취득금액(원)') or g('취득가액(원)')).replace(',', '')), pct=float(g('자산총액대비')), of='베트남 법인 자산' if sub else '자산', facts=[['무엇을', g('취득물건명')], ['끝날 예정', g('취득예정일자')]], raw=raw('취득물건명', '취득금액(원)', '취득가액(원)', '자산총액대비', '취득예정일자'), end=day(g('취득예정일자')))
    if '소각' in s:
        return dict(t='자기 주식 소각', amt=float(g('소각예정금액').replace(',', '')), facts=[['보통주', next(r[-1] for r in R2 if '소각할 주식의 종류' in r[0] and '보통' in r[1]) + '주'], ['소각 예정일', g('소각 예정일')], ['금액 기준', '회사가 예전에 산 값이에요']], raw=raw('소각예정금액', '소각 예정일'), end=day(g('소각 예정일')))
    if '배당결정' in s:
        return dict(t=f"배당, 보통주 한 주에 {next(r[-1] for r in R2 if '1주당 배당금' in r[0] and '보통' in r[1])}원", amt=float(g('배당금총액').replace(',', '')), facts=[['갈래', g('배당구분')], ['기준일', g('배당기준일')]], raw=raw('1주당 배당금', '배당금총액', '배당기준일'))
    if '장래사업' in s:
        a = g('예상투자금액'); return dict(t=('부산' if '부산' in x else '세종') + ' 중장기 투자 계획', amt=float(re.sub(r'\D', '', a)) * 1e12, facts=[['무엇에', g('목적')], ['기간', f"{g('시작일')} ~ {g('종료일')}"], ['조심할 점', '이사회 결정이 아니라 회사가 밝힌 계획이에요']], raw=raw('목적', '예상투자금액', '종료일'), plan=1)
    if '투자판단' in s and '증설' in title:
        m = re.search(r'투자금액: 약 ([\d,]+)원', x); p = re.search(r'자기자본 대비: ([\d.]+)%', x); return dict(t='동박 적층판 공장 증설', amt=float(m[1].replace(',', '')), pct=float(p[1]), of='자기자본', facts=[['어디', '국내와 중국 창수 법인'], ['기간', '2026-09-17 ~ 2028-12-31'], ['까닭', 'AI 데이터센터용 동박 적층판(CCL) 수요']], raw=[['투자금액', m[0].split(': ')[1]], ['자기자본 대비', p[1] + '%']], end='20281231')
    if '채무보증' in s:
        m = re.search(r'채무보증금액: 약 ([\d,]+)원', x); p = re.search(r'자기자본대비: ([\d.]+)%', x); return dict(t='중국 창수 법인 빚 보증', amt=float(m[1].replace(',', '')), pct=float(p[1]), of='자기자본', facts=[['까닭', '동박 적층판 증설 투자에 쓸 돈을 빌리는 것']], raw=[['채무보증금액', m[0].split(': ')[1]], ['자기자본대비', p[1] + '%']])
    if '담보제공' in s:
        n = re.sub(r'\(주\)', '', g('채무자')); return dict(t=f'{n} 빚에 담보 제공', amt=float(g('담보설정금액(원)').replace(',', '')), pct=float(g('자기자본대비')), of='자기자본', facts=[['누구에게', g('채권자')], ['맡기는 것', g('담보제공재산')]], raw=raw('채무자', '담보설정금액(원)', '자기자본대비', '담보제공재산'))
    if '자기주식처분' in s:
        return dict(t='자기 주식 처분', amt=float(next(r[-1] for r in R2 if '처분예정금액' in r[0] and '보통' in r[1]).replace(',', '')), facts=[['까닭', g('처분목적')], ['받는 사람', g('처분상대방')]], raw=raw('처분목적', '처분상대방'))
    if '중대재해' in s:
        return dict(t='중대재해 발생 (' + re.sub(r'\(주\)', '', g('종속회사인', False)) + ')', facts=[['어디서', g('발생 장소')], ['사망자', g('사망자 수') + '명'], ['회사가 적은 조치', g('조치사항')]], raw=raw('발생 장소', '사망자 수', '조치사항'))
    if '투자판단' in s and '채무보증 제공(포괄승인)' in x:
        return dict(t='하이액시엄 빚 보증 한도', amt=3873e8, pct=3.3, of='2024년 자기자본', facts=[['무엇', '미국 자회사가 한 해 동안 빌리는 돈을 보증하는 한도예요']], raw=[['총 채무보증예정 금액', '3,873억원'], ['자기자본 대비 비율', '3.3%']]) if '총 채무보증예정 금액 : 3,873억원' in x else {}
    return {}
PLAIN = [(r'기업가치제고', '기업가치 제고 계획'), (r'잠정.?실적', '잠정 실적'), (r'손익구조', '매출이나 이익이 크게 바뀜'), (r'자기주식처분', '자기 주식 처분'), (r'중대재해', '중대재해 발생 (종속회사)'), (r'담보제공', '다른 회사 빚에 담보 제공'), (r'풍문', '보도에 대한 해명'), (r'수시공시의무', '주주환원 정책 안내')]
def company(code):
    L = [r for f in glob.glob(LIST + '/[BI]-*.gz') for r in json.load(gzip.open(f)) if r[0] == code]; L.sort(key=lambda r: (r[1], r[2])); doc = json.load(gzip.open(f'{DOC}/{code}.json.gz')); items, noise = [], []
    for _, dt, no, title, _r in L:
        k = kind(title)
        if '투자판단' in title and '채무보증' in doc.get(no, ['', '', ''])[2][:400]: k = 'fund'
        if '수시공시' in title: k = 'hold'
        if k == 'noise' or no not in doc: noise.append([dt, title, no]); continue
        d = parse(no, dt, title, doc[no][2]); d.setdefault('t', next((b for a, b in PLAIN if re.search(a, sq(title))), title)); items.append(dict(k=k, d=dt, no=no, title=title, **d))
    return items, noise
def merge(items, first, later):   # 고친 공시를 처음 것에 묶는다
    a = next(i for i in items if i['no'] == first); b = next(i for i in items if i['no'] == later); items.remove(a); b['first'] = a['d']; return a, b
out = {}
it, nz = company('009150')
a, b = merge(it, '20260702800664', '20261105800383')
b.update(go=[1, 3], thread=[['20260702', '이사회 결정', LINK(a['no'])], ['20261105', '회사 이름 확정, 날짜 고침', LINK(b['no']), '취득 예정일을 9월 1일에서 11월 5일로 미뤘어요. 해외 기업결합 신고가 늦어진 탓이라고 적었어요. 자본금도 4,821억 원에서 482억 원으로 바로잡았어요.'], ['20261105', '출자금 내는 날', '', '이날 뒤에 끝났다는 공시는 따로 찾지 못했어요.']])
b['late'] = 1; next(i for i in it if '소각' in i['title'])['late'] = 1
b['facts'].append(['함께 세우는 곳', '동우화인켐 (일본 스미토모화학 자회사)']); b['facts'].append(['나중에 살 권리', '세운 지 5년 뒤 뜻이 맞지 않으면 삼성전기는 상대 지분을 평가액의 120%에 살 수 있고, 상대는 80%에 팔 수 있어요'])
con = [i for i in it if '공급계약' in i['title']]; inv = [i for i in it if re.search('시설투자|유형자산', i['title'])]
for i in inv: i['go'] = [1, 0]
S = [['biz', '올해 공시한 공급계약', won(str(sum(i['amt'] for i in con))), f"{len(con)}건, 대부분 2027년 물량. 2025년 매출의 {sum(i['amt'] for i in con) / 11314459238100 * 100:.0f}%", 'con'], ['biz', '이사회가 정한 공장 투자', won(str(sum(i['amt'] for i in inv))), '세종 2028년 5월, 베트남 2028년 4월까지', 'inv'], ['ma', '유리기판 합작사 글라셈', won(str(b['amt'])), '지분 66.2%', b['no']]]
out['009150'] = dict(items=it[::-1], noise=nz[::-1], sum=S)
it, nz = company('000150')
a, b = merge(it, '20260731000787', '20261215000229'); r = [i for i in it if '풍문' in i['title']]
for i in r: it.remove(i)
b['facts'].append(['남은 지분', '29.39%도 따로 협의할 예정이라고 적었어요']); b['facts'].append(['더 낼 수 있는 돈', '실트론 이익이 기준을 넘거나 품질 인증을 마치면 SK에 더 줘요'])
b['thread'] = [['20251002', '보도에 대한 첫 해명', '', '확정된 것이 없다고 했어요.'], ['20251217', '우선협상대상자가 됨', LINK(r[0]['no']), 'SK가 알려 왔다고 3월 16일 해명 공시에 적었어요.'], *[[i['d'], '다시 해명, 아직 미확정', LINK(i['no'])] for i in r], ['20260731', '이사회 결정과 계약', LINK(a['no']), '계약금 10%를 먼저 내고 나머지는 거래가 끝나는 날 내요.'], ['20261215', '빌릴 돈 1조 원 확정', LINK(b['no']), '산업은행, 우리은행 등에서 빌리고 두산에너빌리티 주식을 담보로 맡겨요. 5,000억은 3년, 5,000억은 5년이에요.'], ['20261215', '실트론 빚에도 담보 제공', LINK('20261215801120'), '주인이 바뀌면 미리 갚아야 하는 실트론의 빚을 새로 빌리는 데 써요.'], ['20270131', '끝날 예정', '', '관계기관 승인 같은 조건이 채워져야 해서 바뀔 수 있어요.']]
f = {i['no']: i for i in it}
S = [['ma', 'SK실트론 인수', won(str(b['amt'])), '자기자본의 18.8%, 2027년 1월 31일 끝날 예정', b['no']], ['biz', '동박 적층판 공장 증설', won('968400000000'), '자기자본의 7.92%, 2028년까지', '20260917800240'], ['biz', '새 사옥', won(str(f['20261126800446']['amt'])), '을지파이낸스센터, 2029년 4월', '20261126800446']]
f['20261126800446']['t'] = '새 사옥, 을지파이낸스센터 사들임'
out['000150'] = dict(items=it[::-1], noise=nz[::-1], sum=S)
for c in out.values():
    for i in c['items']: i['won'] = won(str(i['amt'])) if i.get('amt') else ''; i['url'] = LINK(i['no']); i['grp'] = 'con' if '공급계약' in i['title'] else 'inv' if re.search('시설투자|유형자산취득', sq(i['title'])) else ''
json.dump(out, open(os.path.join(os.path.dirname(__file__), '..', 'src', 'proev.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
for k, c in out.items():
    print(k, len(c['items']), '알림', len(c['noise']), c['sum'])
    for i in c['items']: print('  ', i['d'], i['k'], i['t'], i['won'], i.get('pct'), i.get('end'))
