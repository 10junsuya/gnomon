#!/usr/bin/env python3
"""불성실공시법인 지정 예고와 지정: 어긴 내용, 정하는 마지막 날, 벌점, 제재금 → src/evlate.json. 읽는 말은 src/live.js 의 lateOf
{no: {접수번호: [pre 예고|set 지정, 유형, 내용, 정하는 마지막 날, 부과벌점, 1년 누계벌점, 제재금(원)]}, up: {종목: [[정하는 마지막 날, 접수번호, 예고한 날]]} 아직 정해지지 않은 예고,
 d90: {종목: [90거래일째 날(거래일 달력으로 센 것), 접수번호, 안내한 날, 채워야 하는 날 수, 이어서 채운 날 수, 관리종목이 된 날]} 주가 미달로 관리종목이 된 뒤 90거래일 안에 45거래일을 이어서 채워야 하는 곳}
python3 -B tools/evlate.py <events-doc-kr>    시험: --test"""
import glob, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__))
def cells(x, k):
    for l in x.split('\n'):
        c = [z.strip() for z in l.split('|')]
        if len(c) > 1 and re.search(k, re.sub(r'\s', '', c[-2] if len(c) > 2 else c[0])) or len(c) > 1 and re.search(k, re.sub(r'\s', '', c[0])) and '벌점' not in k: 
            if c[-1] and not re.search(k, re.sub(r'\s', '', c[-1])): return c[-1]
    return ''
def pts(x, k):
    for l in x.split('\n'):
        c = [re.sub(r'\s', '', z) for z in l.split('|')]
        if any(re.fullmatch(k, z) for z in c[:-1]) and re.fullmatch(r'[\d.]+', c[-1]): return float(c[-1])
    return None
def read(title, x):
    b = re.sub(r'\s', '', title)
    if '불성실공시법인지정' not in b or '미지정' in b: return None
    pre = '예고' in b; what = re.sub(r'\s+', ' ', cells(x, r'^(?:3\.)?(?:불성실공시)?내용$')).strip(' *-'); kind = cells(x, r'불성실공시유형$|^유형$'); day = re.search(r'결정 ?시한[^\d]{0,20}(20\d\d)[-.년 ]+(\d{1,2})[-.월 ]+(\d{1,2})', x); fine = cells(x, r'공시위반제재금')
    return ['pre' if pre else 'set', kind if len(kind) < 30 else '', what[:160], ''.join([day[1], day[2].zfill(2), day[3].zfill(2)]) if day and pre else '', None if pre else pts(x, r'(?:\d\.)?부과벌점'), pts(x, r'(?:\d\.)?(?:누계벌점.*|최근1년간누계벌점.*|최근1년간불성실공시법인부과벌점.*)'), int(re.sub(r'\D', '', fine) or 0) if not pre and len(re.sub(r'\D', '', fine)) < 12 else 0]
if '--test' in sys.argv:
    z = read('불성실공시법인지정예고 (공시번복)', '1. 내역 | 1. 내역\n불성실공시 유형 | 공시번복\n내용 | 유상증자 결정(일반공모) 철회\n2. 불성실공시법인지정여부 결정시한 | 2027-01-15\n3. 최근 1년간 불성실공시법인 부과벌점 | 0.0'); assert z == ['pre', '공시번복', '유상증자 결정(일반공모) 철회', '20270115', None, 0.0, 0], z
    z = read('불성실공시법인지정', '2. 불성실공시 유형 | 2. 불성실공시 유형 | 공시불이행 | 공시불이행\n3. 불성실공시 내용 | 3. 불성실공시 내용 | 지연공시 | 지연공시\n5. 부과벌점 현황 | 부과벌점 | 0 | 0\n5. 부과벌점 현황 | 누계벌점(환산적용벌점) | 3 | 3\n6. 공시위반제재금(원) | 6. 공시위반제재금(원) | 8,000,000 | 8,000,000'); assert z == ['set', '공시불이행', '지연공시', '', 0.0, 3.0, 8000000], z
    print('불성실공시 시험 2개 맞음'); sys.exit()
import datetime
SHUT = {'20261225', '20261231', '20270101', '20270208', '20270209', '20270301', '20270505', '20270513'}   # 거래소가 쉬는 날
def ahead(d, n):
    x = datetime.date(int(d[:4]), int(d[4:6]), int(d[6:]))
    while n > 0:
        x += datetime.timedelta(1); n -= x.weekday() < 5 and x.strftime('%Y%m%d') not in SHUT
    return x.strftime('%Y%m%d')
def low(x):
    a, b, e, s, d = (re.search(r, x) for r in (r'경과일수 ?: ?(\d+)일', r'지정된 후 (\d+)일 ?\(매매거래일', r'연속 ?충족일수 ?: ?(\d+)일', r'상태가 연속하여 (\d+)일 이상 계속되지', r'‘?(\d\d)\.(\d\d)\.(\d\d) ?자?로'))
    return (int(a[1]), int(b[1]), int(e[1]) if e else 0, int(s[1]), f'20{d[1]}{d[2]}{d[3]}' if d else '') if a and b and s else None
ST = json.load(open(H + '/../src/prostate.json', encoding='utf8'))['co']; Z9 = {}
ASOF = json.load(open(H + '/../src/live.json', encoding='utf8'))['asof']; N, U, bad = {}, {}, 0
for p in sorted(glob.glob(sys.argv[1] + '/*.json.gz')):
    t = os.path.basename(p)[:6]; f = f'{H}/../public/evx/{t}.js'
    A = json.load(gzip.open(p)); lv = ST.get(t, {}); on = {v[2] for v in (lv.get('list'), lv.get('mgmt'), lv.get('warn')) if v and not v[3]}
    for no, z in sorted(A.items()):
        q = low(z[2]) if z[0] >= '20260901' and '주가 미달에 따른 상장폐지' in z[1] else None
        if q and on and ahead(z[0], q[1] - q[0]) > ASOF: Z9[t] = [ahead(z[0], q[1] - q[0]), no, z[0], q[3], q[2], q[4]]
    D = {no: z for no, z in A.items() if '불성실공시법인' in z[1].replace(' ', '') and z[0] >= '20251001'}
    if not D or not os.path.exists(f): continue
    pass
    s = open(f, encoding='utf8').read(); I = {i['no']: i for i in json.JSONDecoder().raw_decode(s[s.index(']={') + 2:])[0]['i']}
    for no, z in D.items():
        r = read(z[1], z[2])
        if not r: continue
        if not r[2]: bad += 1
        N[no] = r
        if r[0] == 'pre' and r[3] > ASOF and no in I and not I[no].get('nx'): U.setdefault(t, []).append([r[3], no, I[no]['d']])
json.dump(dict(no=N, up=U, d90=Z9), open(H + '/../src/evlate.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print('불성실공시', len(N), '건, 내용을 못 읽음', bad, '정할 날이 남은 곳', len(U), '90거래일째가 남은 곳', len(Z9))
