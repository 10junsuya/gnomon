"""과징금 표 하나. 개요(bigitem.py → P.big), 질문과 대본(whyq.py → WHYQ.f)이 같이 쓴다. 면제되거나 취소된 것은 넣지 않는다. 시험: python3 tools/finetab.py --test
fine(줄들, 처음, 끝, 회사 이름) → [억 원, '올해' 또는 '올해 1~9월', 원문 줄] 또는 None. pay(…, 억 원) → [몇 번, 끝나는 날] 또는 None"""
import re, sys
UN = {'원': 1e8, '천원': 1e5, '백만원': 1e2, '억원': 1.0}
r2 = lambda v: round(v, 2)
num = lambda z: float(re.sub(r'[,\s]', '', z))
FINE = re.compile(r'과징금[^.|]{0,44}?(?<![\d,.])([\d,]+(?:\.\d+)?)\s*(천원|백만\s?원|억\s?원|원)')
PAYN = re.compile(r'(?:총 ?)?(\d+)회에? ?(?:걸쳐|분납|분할)|(\d+)번에 나눠')
def pay(t, a, b, v):
    """그 과징금을 몇 번에 나눠 내고 언제 끝나나. 같은 금액이 적힌 줄에서만 [번, 끝나는 날]"""
    s = {f'{round(v * 100):,}백만', f'{round(v * 1e5):,}천원', f'{round(v * 1e8):,}'}
    for l in t[a:b]:
        if '과징금' in l and any(z in l for z in s) and (m := PAYN.search(l)):
            d = re.findall(r'(20\d\d)년 ?(\d+)월 ?(\d+)일까지', l); return [int(m[1] or m[2]), '%s%02d%02d' % (d[-1][0], int(d[-1][1]), int(d[-1][2])) if d else '']
    return None
def fine(t, a, b, nm):
    for l in t[a:b]:                                                       # 공시로 낸 것: 2026.10.27 | 벌금등의부과 | 부과 종류: 과징금 … 부과 금액: 234,141,000,000
        if '과징금' in l and re.match(r'\s*2026', l) and re.search(r'벌금 ?등의? ?부과', l) and (m := re.search(r'부과 ?금액\s*:?\s*(\d{1,3}(?:,\d{3})+)', l)): return [r2(num(m[1]) / 1e8), '올해', re.sub(r'\s+', ' ', l).strip()[:220]]
    for l in t[a:b]:                                                       # 주석: "당분기 중 … 과징금 … 58,065,000천원"
        if '과징금' in l and re.search(r'당분기|당기', l) and re.search(r'부과받|부과된|납부|인식|계상', l) and not re.search(r'환급|환입|취소되|승소|전기 중|전분기 중|예상되는|추정하여|면제', l):
            for c in l.split('|'):
                if re.search(r'당분기|당기 ?중', c) and (m := FINE.search(c)) and not re.search(r'20(1\d|2[0-5])년', c[max(0, m.start() - 160):m.end()]): return [r2(num(m[1]) / UN[re.sub(r'\s', '', m[2])]), '올해 1~9월', re.sub(r'\s+', ' ', c).strip()[:220]]
    best = None
    for l in t[a:b]:                                                       # 제재 현황 표: 2026.06 | 공정거래위원회 | 회사 | 과징금 부과 | 57,473백만원
        if '과징금' in l and re.match(r'\s*(20)?26[.년\-/]', l) and nm[:2] in l and not re.search(r'면제|취소|유예|환급', l):
            m = next((x for c in l.split('|') if (x := re.fullmatch(r'\s*(?:약 ?)?([\d,]+(?:\.\d+)?)\s*(천원|백만\s?원|억\s?원|원)\s*(?:부과)?\s*', c))), None) or re.search(r'과징금[^\d|]{0,14}([\d,]+(?:\.\d+)?)\s*(천원|백만\s?원|억\s?원|원)', l)
            if m:
                v = r2(num(m[1]) / UN[re.sub(r'\s', '', m[2])])
                if best is None or v > best[0]: best = [v, '올해', re.sub(r'\s+', ' ', l).strip()[:220]]
    return best

if __name__ == '__main__' and '--test' in sys.argv:
    han = ['2026.06.12 | 공정거래위원회 | 한솔제지 | 과징금 | 1,425.8억원 | 부당한 공동행위 | 2026.06.12 과징금 납부 면제 | 재발방지', '2026.08.12 | 공정거래위원회 | 한솔제지 | 과징금 | 5.56억원 | 부당한 공동행위 | 과징금 납부 | 재발방지']
    assert fine(han, 0, 2, '한솔제지')[0] == 5.56 and fine(han[:1], 0, 1, '한솔제지') is None
    dae = ['2026.10.27 | 벌금등의부과(정정공시) | 1. 부과 종류: 과징금2. 부과 금액: 234,141,000,0003. 부과 기관: 공정거래위원회', '공정거래위원회가 부과한 과징금 234,141백만원은 총 6회에 걸쳐 2028년 10월 31일까지 나눠 낸다']
    assert fine(dae, 0, 2, '대상')[0] == 2341.41 and pay(dae, 0, 2, 2341.41) == [6, '20281031'], pay(dae, 0, 2, 2341.41)
    print('과징금 시험 통과')
