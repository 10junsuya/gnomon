#!/usr/bin/env python3
"""Pro 공시 탭의 6년 기록. 2021년부터의 거래소공시와 주요사항보고서 원문 표에서 규칙으로 뽑는다 (AI 없음).
고친 공시는 원문에 적힌 '처음 낸 날'과 계약 이름으로 처음 것에 묶고, 정정전과 정정후를 그대로 옮긴다. proev.py, proev5.py 다음에 돌린다."""
import collections, contextlib, glob, gzip, io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
PEV = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'proev.json'); KEEP = open(PEV).read()
with contextlib.redirect_stdout(io.StringIO()):
    import proev5 as V
open(PEV, 'w').write(KEEP)   # proev 를 부르면 파일을 새로 써서 되돌린다
from proev import rows, sq, day, won
LIST, DOC, HERE = '/tmp/ev3/events-kr/list', '/tmp/evdoc3/events-doc-kr', os.path.dirname(os.path.abspath(__file__))
# 갈래: 이름 규칙 (위에서부터)
T = [('end', r'공급계약해지'), ('con', r'공급계약'), ('give', r'자기주식처분'), ('inv', r'신규시설투자|유형자산취득'), ('sell', r'(증권|주식|지분).*(처분|양도)결정|유형자산(처분|양도)|영업양도'), ('buy', r'자기주식취득'), ('burn', r'주식소각'), ('div', r'배당결정'), ('ma', r'타법인주식|영업양수|합병결정|분할|주식교환'),
     ('coco', r'조건부자본증권'), ('raise', r'유상증자결정|무상증자결정|전환사채권발행|신주인수권부사채권발행|교환사채권발행'), ('guar', r'채무보증|담보제공|금전대여'), ('law', r'소송|벌금|과징금'), ('halt', r'생산중단|영업정지|거래중단|중대재해'), ('etc', r'투자판단|기타경영사항|기타주요경영'), ('plan', r'장래사업|기업가치제고계획|수시공시의무|실적등에대한전망'), ('perf', r'잠정|손익구조')]
SKIP = r'신탁계약해지|배당을위한|자회사의주요경영사항.*배당|배당.*자회사|소각.*자회사|손익구조.*자회사|잠정.*자회사|자회사.*잠정|자회사.*합병등종료|발행결과|발행가액|청약결과'
KEY = dict(give=[], con=['계약금액(원)', '계약금액 총액(원)', '확정 계약금액'], end=['해지금액(원)'], inv=['투자금액(원)', '취득금액(원)', '취득가액(원)'], ma=['취득금액(원)', '양수금액(원)'], sell=['처분금액(원)', '양도금액(원)'], burn=['소각예정금액'], div=['배당금총액'], coco=['권면(전자등록)총액', '권면총액'], guar=['채무보증금액(원)', '담보설정금액(원)', '대여금액(원)'], law=['청구금액(원)', '부과금액(원)', '판결ㆍ결정금액(원)'])
DROP = r'배당기준일|ESG ?위원회|전자투표|지배구조헌장|아카데미|특허권|기업지배구조|양해각서.*안내'   # 판단에 쓸 일이 적은 알림
FIXV = {'20240807800403': 319999980300.0}   # KB금융: 새 본문은 31,999,980,300 인데 같은 공시의 정정표와 처음 공시는 3,200억. 본문에서 9가 하나 빠졌다
WHO = [('Intas', '인타스'), ('Sandoz', '산도즈'), ('Daiichi', '다이이찌산쿄'), ('MedImmune', '아스트라제네카 자회사 메드이뮨'), ('MSD', 'MSD')]
PCT = ['매출액대비(%)', '자기자본대비(%)', '자산총액대비(%)']
OF = {'매출액대비(%)': '최근 매출', '자기자본대비(%)': '자기자본', '자산총액대비(%)': '자산'}
num = lambda s: float(m[0].replace(',', '')) if (m := re.search(r'\d[\d,]*(?:\.\d+)?', s or '')) else 0
base = lambda t: re.sub(r'\(.*', '', re.sub(r'^(\[[^\]]*\])+', '', sq(t)))
clean = lambda s: re.sub(r'\s+', ' ', re.sub(r'주식회사|\(주\)|㈜', '', s or '')).strip(' -')
def split(x):
    """고친 공시면 (정정 표 줄, 새 본문 줄, 처음 낸 날들), 아니면 (없음, 본문, 없음)"""
    R = rows(x); h = next((i for i, r in enumerate(R) if '정정항목' in sq(r[0]) and any('정정전' in sq(c) for c in r)), None)
    o = [day(c) for r in R[:12] if '제출일' in r[0] for c in r[1:] if day(c)] + [day(m) for m in re.findall(r'(\d{4}년\s*\d+월\s*\d+일)', x[:1200])[:4]]
    if h is None: return [], R, o
    e = next((i for i in range(h + 1, len(R)) if R[i][0] in ('-', '') or R[i][0].startswith('## ') or (len(R[i]) == 1 and re.search(r'결정|체결|보고서|신고', R[i][0]) and len(R[i][0]) < 60)), len(R))
    return R[h + 1:e], R[e:] if len(R) - e > 5 else R[h + 1:], o
def chg(rs):
    out = []
    for r in rs:
        if len(r) < 3: continue
        f, a, b = re.sub(r'^[\d\-.\s가-하]{0,3}[.)]\s*', '', r[0]).strip(' -'), r[-2].strip(), r[-1].strip()
        a, b, f = [re.sub(r'^[①-⑳]\s*', '', z) for z in (a, b, f)]
        if a == b or max(len(a), len(b)) > 70 or re.search('기타 투자|관련공시|참석|사유', f): continue
        out.append([f[:40], a, b])
    return out[:6]
def read(code, ty, title, x, R):
    g = lambda *ks: next((r[-1] for k in ks for r in R if any(sq(k) in sq(c) for c in r[:-1]) and r[-1] not in ('-', '')), '')
    n = lambda *ks: next((num(r[-1]) for k in ks for r in R if any(sq(k) in sq(c) for c in r[:-1]) and num(r[-1])), 0)
    s = sq(title); d = {}; sub = re.search(r'(?:자회사|종속회사)인 \| ([^|\n]+)', x); sub = clean(re.sub(r'\(.*?\)', '', sub[1])) if sub else ''
    if ty in KEY: d['amt'] = n(*KEY[ty])
    for k in PCT:
        if 0 < n(k) < 1000: d['pct'], d['of'] = n(k), OF[k]; break
    if ty in ('con', 'end'):
        nm = g('해지계약명') if ty == 'end' else g('체결계약명', '세부내용'); m = next((b for a, b in V.SHIP if a in nm), None); q = re.search(r'(\d+)\s*(척|기)', nm)
        d.update(nm=nm, t=(m + (f' {q[1]}{q[2]}' if q else '') if m else clean(nm)), who=clean(g('계약상대')), s=day(g('시작일')), end=day(g('종료일')))
        if ty == 'end': d.update(t=d['t'] + ', 계약 해지', end='')
    elif ty == 'inv': d.update(t=clean(g('투자대상', '취득물건명')), who=clean(g('거래상대')), end=day(g('종료일', '취득예정일자', '등기예정일자')))
    elif ty in ('ma', 'sell'):
        k = '합병' if '합병' in s else '분할' if '분할' in s else '주식교환' if '교환' in s else ''
        nm = clean(next((r[2] for r in R if len(r) > 2 and '발행회사' in r[0] and '회사명' in r[1]), '') or g('회사명')); own = '분할합병' if '분할합병' in s else k
        d.update(t=f"{sub + ' ' if sub else ''}{own}" if k else f"{re.sub(r' ?[(].*?[)]', '', nm)} 지분 {'처분' if ty == 'sell' else '취득'}", end=day(g('취득예정일자', '양수예정일자', '처분예정일자', '양도예정일자', '합병기일', '분할합병기일', '분할기일')))
        if not k and '타법인' not in s and '주식' not in s: d['t'] = clean(g('양도영업', '양수영업', '처분물건명') or title)
    elif ty == 'buy':
        d.update(t='자기 주식 사는 신탁 계약' if '신탁' in s else '자기 주식 사들임', amt=n('계약금액(원)', '계약금액') if '신탁' in s else sum(num(r[-1]) for r in R if '취득예정금액' in sq(r[0])))
    elif ty == 'burn': d.update(t='자기 주식 소각', end=day(g('소각 예정일')))
    elif ty == 'div': p = next((r[-1] for r in R if '1주당 배당금' in r[0] and '보통' in ''.join(r)), ''); d.update(t=f'배당, 보통주 한 주에 {p}원')
    elif ty == 'raise':
        a = sum(num(r[-1]) for r in R if '자금조달의 목적' in r[0] or '자금조달의목적' in sq(r[0])); d.update(amt=a or n('권면(전자등록)총액', '권면총액'), t=(sub + ' ' if sub else '') + ('전환사채 발행' if '전환사채' in s else '무상증자' if '무상증자' in s else '새 주식 발행'), end=day(g('납입일')))
    elif ty == 'coco': d.update(t='조건부 자본증권 발행', end='')
    elif ty == 'guar': w = clean(re.sub(r'\(.*?\)', '', g('채무자', '대여 상대'))); d.update(t=w + {'채무': ' 빚 보증', '담보': ' 빚에 담보 제공', '금전': '에 돈 빌려줌'}[re.search('채무보증|담보제공|금전대여', s)[0][:2]], end=day(g('종료일')))
    elif ty == 'law':
        w = clean(re.sub(r'\(.*?\)', '', g('원고'))); d.update(t='과징금' if '벌금' in s else ('소송 판결' if '판결' in s else '소송 걸림') + ', ' + clean(next((c for r in R if '사건의 명칭' in r[0] for c in r[1:] if '사건의 명칭' not in c), ''))[:44])
        if d.get('of') != '자기자본': d.pop('pct', 0)
    elif ty == 'halt': d.update(t=clean({'생산': g('생산중단분야') + ' 생산 멈춤', '영업': g('영업정지 분야') + ' 영업 멈춤', '거래': g('거래상대') + ' 입찰 제한', '중대': '중대재해 발생'}[re.search('생산중단|영업정지|거래중단|중대재해', s)[0][:2]]), end=day(g('생산재개예정일자')))
    elif ty == 'give': d.update(t='자기 주식 처분', amt=sum(num(r[-1]) for r in R if '처분예정금액' in sq(r[0])), who=clean(g('처분상대방')))
    elif ty == 'etc' and code == '196170' and re.search('라이[선센]스|마일스톤|기술료', title + g('제목')):
        b = g('주요내용'); h = title + g('제목'); w = next((k for a, k in WHO if a in b[:900]), ''); M = lambda q: float(m[1].replace(',', '')) * (1e8 if '억' in m[0] else 1) if (m := re.search(q, b)) else 0
        if re.search('마일스톤.*수령', h): ty = 'recv'; d.update(t=(w + '에게 ' if w else '이름을 숨긴 곳에게 ') + '기술료 받음', amt=M(r'KRW ?([\d,]+)원') or M(r'약 ?([\d,.]+)억원'))
        elif '해지' in h: d.update(t=w + '와 맺은 ALT-B4 계약을 끝냄')
        elif '변경계약' in h: ty = 'lic'; d.update(t=w + '와 계약을 고침, 고치는 값', amt=M(r'signing fee.{0,80}?\(([\d,.]+)억원'))
        else:
            a = M(r'계약금\)?:? ?U?S?\$ ?[\d,]+ ?\(([\d,.]+)(?:억)?원'); c = M(r'마일스톤[^:]*: ?(?:최대 )?U?S?\$ ?[\d,]+ ?\(([\d,.]+)(?:억)?원'); both = M(r'계약금 및 마일스톤 : USD [\d,]+\(([\d,]+)억원'); ty = 'lic'; d.update(t=w + ('와 다른 효소를 같이 개발' if '공동개발' in h else '에 ALT-B4 권리 넘김'), amt=both or (a + c if a and c else 0), most=1, up=a)
    elif ty == 'etc': d.update(t=clean(g('제목', '제출사유'))[:60] or re.sub(r'^[^(]*\(|\)$', '', title)[:60])
    elif ty == 'plan': d.update(t='기업가치 제고 계획' if '기업가치' in s else '회사가 밝힌 올해 목표' if '전망' in s else '주주환원 정책 안내' if '수시' in s else clean(g('장래계획 사항', '목적'))[:50] or '앞으로의 사업 계획')
    elif ty == 'perf': d.update(t='매출이나 이익이 크게 바뀜' if '손익구조' in s else '잠정 실적')
    if sub: d['sub'] = sub
    d['ty'] = ty
    raw = []
    for k in [*KEY.get(ty, []), *PCT, '계약상대', '종료일', '취득예정일자', '양수예정일자', '소각 예정일', '취득예정금액', '처분예정금액', '1주당 배당금', '판결ㆍ결정내용', '청구내용', '생산중단사유', '중단사유']:
        q = next((r for r in R if any(sq(k) in sq(c) for c in r[:-1]) and r[-1] not in ('-', '') and len(r[-1]) < 90), None)
        if q: u = list(dict.fromkeys(q[:-1])); v = [' '.join(u)[:44], q[-1]]; raw += [v] if v not in raw else []
    d['raw'] = raw[:7]
    if ty == 'halt' and '중대재해' in s: d.pop('pct', 0)
    return {k: v for k, v in d.items() if v not in ('', 0, None, [])}
def near(a, b):   # 이사회 날과 공시 날이 며칠 다를 때
    import datetime as D
    f = lambda z: D.date(int(z[:4]), int(z[4:6]), int(z[6:]))
    try: return abs((f(str(a)) - f(str(b))).days) <= 3
    except ValueError: return False
def company(code, cur):
    L = sorted([r for f in glob.glob(LIST + '/[BI]-*.gz') for r in json.load(gzip.open(f)) if r[0] == code], key=lambda r: (r[1], r[2])); doc = json.load(gzip.open(f'{DOC}/{code}.json.gz')); it, lost, other = [], [], collections.Counter()
    for _, dt, no, title, *_ in L:
        s = sq(title); ty = next((a for a, p in T if re.search(p, s)), None)
        if re.search(SKIP, s) or not ty or (ty == 'raise' and '종속' in s) or '계획예고' in s: other[base(title)] += 1; continue
        x = doc.get(no, ['', '', ''])[2]
        if len(x) < 100: lost.append((dt, no, title)); continue
        fix, R, o = split(x); d = read(code, ty, title, x, R); i = {**dict(d=dt, no=no, title=title), **d}; ty = i['ty']
        if ty == 'etc' and re.search(DROP, i.get('t', '') + title): other['알림'] += 1; continue
        if no in FIXV: i['amt'] = FIXV[no]
        if '정정' in title[:12] or '첨부' in title[:8]:
            c = [j for j in it if j['ty'] == ty and base(j['title']) == base(title) and any(near(z, y) for y in o for z in [j['d'], j.get('old') or '', *[h[0] for h in j.get('fix', [])]])]
            if ty == 'con': c = [j for j in c if sq(j.get('nm', '')) == sq(i.get('nm', '')) or j.get('end') == i.get('end') or re.search('계약명|체결계약', str(fix))]   # 이름이 다르면 이름을 고쳤다고 적힌 때만 같은 계약
            ex = lambda j: 20 if j['d'] in o else 10 if any(h[0] in o for h in j.get('fix', [])) else 0
            sc = lambda j: ex(j) + (bool(i.get('nm')) and j.get('nm') == i.get('nm')) * 30 + (j.get('t') == i.get('t')) * 2 + (j.get('end') == i.get('end')) * 3 + (j.get('amt') == i.get('amt')) * 3 + (j.get('who') == i.get('who')) + (j.get('sub') == i.get('sub')) * 2
            if c:
                j = max(c, key=sc); keep = dict(d=j['d'], no0=j.get('no0', j['no']), fix=j.get('fix', []) + [[dt, no, chg(fix)]], old=j.get('old', ''), a0=j.get('a0', j.get('amt')), e0=j.get('e0', j.get('end'))); it.remove(j); i = {**j, **i, **keep}
            else: i['old'] = (min(o) if o else '') or 1; i['fix'] = [[dt, no, chg(fix)]]
        it.append(i)
    for i in it:
        c = cur.get(i['no'])
        if c and i['ty'] not in ('buy', 'burn', 'div', 'give', 'raise', 'coco'): i['t'] = c['t']; i['amt'] = c.get('amt') or i.get('amt')
        if c and '권리 넘김' in c['t']: i['ty'] = 'lic'; i['most'] = 1
        if c and '판매 단계 돈' in c['t']: i['ty'] = 'recv'; i['t'] = 'MSD에게 기술료 받음, 키트루다 판매 단계'
        i['won'] = won(str(i['amt'])) if (i.get('amt') or 0) >= 1e8 else ''
        if not i['won']: i.pop('amt', 0)
        i['t'] = re.sub(r'(\d+척) \1', r'\1', i.get('t', '')).replace('AMMONIA', '암모니아')
        i.pop('nm', 0); [i.pop(k) for k in list(i) if i[k] in ('', None, [])]
        if i.get('a0') == i.get('amt'): i.pop('a0', 0)
        if i.get('e0') == i.get('end'): i.pop('e0', 0)
        i['title'] = re.sub(r'^(\[[^\]]*\])+', '', i['title'])
        if (e := [x for h in i.get('fix', []) for x in h[2] if re.search('종료일|예정일자?$', x[0])]) and e[-1][2] in ('-', '미정', '- -'): i.pop('end', 0)
        if i.get('old') and (i['old'] == 1 or near(i['old'], i['d'])): i.pop('old') if i['old'] != 1 else None
    for i in it:
        if i.get('old') or (i['ty'] in ('ma', 'sell', 'raise') and i.get('sub')): i['x'] = 1   # 해마다 합계에서 빼는 것
    have = {i['no'] for i in it} | {h[1] for i in it for h in i.get('fix', [])}   # 규칙이 놓친 2026년 것은 손으로 확인한 자료에서 채운다
    it += [dict(ty='etc', d=c['d'], no=c['no'], title=c['title'], t=c['t']) for c in cur.values() if c['no'] not in have]
    seen = {}   # 같은 합병을 모회사 이름과 종속회사 이름으로 두 번 낸 것은 하나로
    for i in list(it):
        if i['ty'] == 'ma' and re.search('합병|분할|교환', i['t']):
            k = (i['d'], re.sub(r'^.*(?=분할|합병|주식교환)', '', i['t'])); j = seen.get(k)
            if j: a, b = (i, j) if len(i.get('fix', [])) >= len(j.get('fix', [])) else (j, i); it.remove(b); a.update({x: y for x, y in b.items() if x not in a}); seen[k] = a
            else: seen[k] = i
    it.sort(key=lambda i: (i['d'], i['no']), reverse=True); return it, lost, other
if __name__ == '__main__':
    pe = json.loads(KEEP); out = {}
    for code in ['009150', '105560', '196170', '259960', '042660', '000150']:
        it, lost, other = company(code, {i['no']: i for i in pe[code]['items']}); out[code] = it
        print('=====', code, len(it), '못 받은 글', lost, '뺀 것', other.most_common(12))
        for i in it:
            if len(sys.argv) > 1 and sys.argv[1] in (code, 'all'): print(i['d'], i['ty'], i.get('sub', '')[:10], '|', i.get('t'), '|', i.get('won', ''), i.get('pct', ''), i.get('of', ''), i.get('end', ''), i.get('who', '')[:24], '옛것' + str(i['old']) if i.get('old') else '', [[f[0], f[2]] for f in i.get('fix', [])] or '')
    json.dump(out, open(HERE + '/../src/prohev.json', 'w'), ensure_ascii=False, separators=(',', ':'))
