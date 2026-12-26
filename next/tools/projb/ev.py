"""공시 사건을 시기, 크기, 상대로 정리해요. 공시한 날이 아니라 '숫자에 닿는 때'를 셈해요."""
import json, gzip, subprocess, re, datetime, os
G = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); QS, QE = '20260701', '20260930'; YS, YE = '20250701', '20250930'
def git(b, p):
    r = subprocess.run(['git', '-C', G, 'show', f'origin/{b}:{p}'], capture_output=True).stdout
    return json.loads(gzip.decompress(r)) if r else {}
D = lambda s: datetime.date(int(s[:4]), int(s[4:6]), int(s[6:])); days = lambda a, b: (D(b) - D(a)).days
def dt(s): m = re.search(r'(20\d\d)\D{1,3}(\d{1,2})\D{1,3}(\d{1,2})', s or ''); return f'{m[1]}{int(m[2]):02d}{int(m[3]):02d}' if m else ''
def nm(s): s = re.sub(r'[,원]', '', (s or '').strip().split(' ')[0]); return float(s) if re.fullmatch(r'-?\d+(\.\d+)?', s) else None
def fields(t):
    F = []; 
    for l in t.split('\n'):
        c = [x.strip() for x in l.split(' | ')]
        if len(c) > 1:
            u = [c[0]]; [u.append(x) for x in c[1:] if x != u[-1]]; F.append((u, l))
    return F
def lastkey(F, p, ok=lambda v: True):
    for u, l in F:
        if len(u) > 1 and re.search(p, u[-2]) and ok(u[-1]): return u[-1], l
    return '', ''
def get(F, *pat, last=True):
    for u, l in F:
        s = ' '.join(u[:-1])
        if all(re.search(p, s) for p in pat): return u[-1], l
    return '', ''
KIND = [('order', '단일판매.?공급계약체결'), ('cancel', '단일판매.?공급계약해지'), ('fac', '신규시설투자|유형자산취득|유형자산양수'), ('halt', '생산중단|영업정지|거래처와의거래중단'), ('acq', '타법인주식및출자증권(?:취득|양수)결정|영업양수'), ('disp', '타법인주식및출자증권(?:처분|양도)결정|영업양도|유형자산(?:처분|양도)'),
        ('note', '투자판단관련주요경영사항'), ('acc', '중대재해발생'), ('fine', '벌금등의부과|과징금'), ('merge', '회사합병결정|회사분할'), ('debt', '단기차입금증가|전환사채권발행|교환사채권발행|신주인수권부사채'), ('cap', '유상증자결정'), ('law', '소송등의')]
def events(c, frm='20250701', to='20261231'):
    p = os.path.join(os.environ.get('EVDOC', ''), f'{c}.json.gz'); E = (json.load(gzip.open(p)) if os.path.exists(p) else {}) if os.environ.get('EVDOC') else git('data-events-doc-kr', f'events-doc-kr/{c}.json.gz'); out = []   # EVDOC: 새로 받은 공시 원문 폴더
    for no, (d, title, body) in sorted(E.items()):
        t = re.sub(r'\s|ㆍ|·', '', title); fix = '정정' in t[:8]; k = next((k for k, p in KIND if re.search(p, t)), None)
        if not k or not frm <= d <= to: continue
        body = body if isinstance(body, str) else json.dumps(body, ensure_ascii=False); j = body.rfind('\n-\n') if fix else -1; F = fields(body[j:] if j > 0 else body); e = {'no': no, 'd': d, 'k': k, 'title': re.sub(r'\s+', ' ', title).strip(), 'fix': fix, 'src': {}}
        def put(key, val, line):
            if val not in ('', None): e[key] = val; e['src'][key] = line[:260]
        if k in ('order', 'cancel'):
            v, l = get(F, '계약명|체결계약명'); put('n', v, l); 
            v, l = get(F, r'계약금액\(원\)|계약금액 ?총액|해지금액|계약금액'); put('amt', nm(v), l)
            v, l = get(F, '매출액 ?대비'); put('pct', nm(v), l); v, l = get(F, '계약상대'); put('who', v, l)
            v, l = get(F, '계약기간', '시작일'); put('a', dt(v), l); v, l = get(F, '계약기간', '종료일'); put('b', dt(v), l)
            if k == 'cancel': v, l = get(F, '해지일자'); put('a', dt(v), l); v, l = get(F, '해지 주요사유'); put('why', v[:120], l)
        elif k == 'fac':
            v, l = get(F, '투자대상|취득물건명'); put('n', v, l); v, l = get(F, '투자금액|취득금액'); put('amt', nm(v), l); v, l = get(F, '투자기간', '시작일'); put('a', dt(v), l); v, l = get(F, '투자기간', '종료일|완료'); put('b', dt(v), l); v, l = get(F, '투자목적|취득목적'); put('why', v[:120], l)
        elif k == 'halt':
            v, l = get(F, '분야|거래처|거래중단 ?내용'); put('n', v[:80], l); v, l = get(F, '매출액 ?대비'); put('pct', nm(v), l); v, l = get(F, '분야의 매출액|거래금액|생산중단.*매출액'); put('amt', nm(v), l); v, l = get(F, '중단일자|중단일'); put('a', dt(v), l); v, l = get(F, '재개예정'); put('b', dt(v), l); v, l = get(F, '사유'); put('why', v[:120], l)
        elif k in ('acq', 'disp'):
            v, l = get(F, '회사명'); put('n', v, l); v, l = get(F, '(취득|처분)금액'); put('amt', nm(v), l); v, l = lastkey(F, '지분비율', lambda v: (nm(v) or 999) <= 100); put('own', nm(v), l); v, l = get(F, '예정일자|예정일'); put('a', dt(v), l); v, l = get(F, '(취득|처분)목적'); put('why', v[:120], l)
        elif k == 'note':
            v, l = get(F, '제목'); put('n', v[:140], l); v, l = get(F, '사실발생'); put('a', dt(v), l)
            tx = ' '.join(u[-1] for u, _ in F); got = bool(re.search('수령', e.get('n', '')))
            m = (re.search(r'(?:마일스톤|기술료|대금|선급금)[^0-9]{0,40}(?:USD|\$|미화)?\s*\$?[\d,.]+[^()]{0,12}\((?:약|KRW)?\s*([\d,.]+)\s*(억|원|,000원)?', tx) if got else re.search(r'선급금[^마]{0,40}?[\d,]+ ?\(약 ([\d,.]+) ?(억)', tx))
            if m: a = float(m[1].replace(',', '').rstrip('.') or 0); a = a * 1e8 if m[2] == '억' or a < 1e6 else a; i = tx.find(m[0]); e['amt'] = a; e['src']['amt'] = tx[max(0, i - 20):i + 170]
            e['got'] = got; e['lic'] = bool(re.search('라이선스|라이센스', e.get('n', '')))
        elif k in ('acc', 'fine', 'law', 'merge', 'debt', 'cap'):
            for key, p in (('n', '재해|처분내용|사건의 명칭|부과내역|합병상대|자금조달|차입목적'), ('a', '발생일|결정일|합병기일')): v, l = get(F, p); put(key, dt(v) if key == 'a' else v[:120], l)
            v, l = get(F, '부과금액|벌금|차입금액|권면'); put('amt', nm(v), l)
        if fix:
            m = re.search(r'정정관련 공시서류제출일[^\n]*?(20\d\d-\d\d-\d\d)', body); e['of'] = dt(m[1]) if m else ''; i = body.find('정정항목')
            if i > 0: e['chg'] = [l for l in body[i:].split('\n')[1:4] if l.count('|') >= 2][:2]
        if re.search('종속회사|자회사', t): m = re.search(r'(?:종속|자)회사인 \| ([^|\n]+?)(?: \||\n)', body); e['sub'] = m[1].strip() if m else ''
        out.append(e)
    # 정정은 처음 것에 이어 붙여 마지막 값만 살려요. 처음 것이 무엇이었는지는 hist 로 남겨요
    keep = []; key = lambda e: re.sub(r'\W', '', e.get('n', ''))[:24]
    for e in out:
        p = next((x for x in reversed(keep) if x['k'] == e['k'] and ((e.get('of') and e['of'] in [x['d']] + [h[1] for h in x['hist']]) and (key(x)[:8] == key(e)[:8] or not key(e)) or (e['fix'] and key(e) and key(x) == key(e)))), None) if e['fix'] else None
        if p: h = p['hist'] + [[p['no'], p['d'], p.get('amt'), p.get('b')]]; d0 = p['d0']; p.clear(); p.update(e); p['hist'], p['d0'] = h, d0
        else: e['hist'] = []; e['d0'] = e['d'] if not e['fix'] else (e.get('of') or e['d']); keep.append(e)
    return keep
OLD = '20250701'
def net(e):
    """계약 하나를 기간에 고르게 나눴을 때 (이번 기간 몫 − 견주는 기간 몫), 억"""
    a, b, amt = e.get('a'), e.get('b'), (e.get('amt') or 0) / 1e8
    if not a or not b or days(a, b) < 1: return None
    part = lambda s, t: amt * max(0, days(max(a, s), min(b, t)) + 1) / (days(a, b) + 1); return part(QS, QE) - part(YS, YE)
def reach(e):
    """이 일이 이번 석 달 숫자에 닿는가. → (상태, 까닭, 이번 석 달 몫을 고르게 나눈 값(억))"""
    k, a, b, amt = e['k'], e.get('a', ''), e.get('b', ''), (e.get('amt') or 0) / 1e8
    if k == 'order':
        if not a: return '모름', '언제 시작하는지 공시에 없음', None
        if a > QE: return '아님', f'{a[:4]}년 {int(a[4:6])}월에 시작하는 계약', None
        if b and b < QS: return '아님', f'{b[:4]}년 {int(b[4:6])}월에 끝난 계약', None
        if not b or days(a, b) < 1: return '모름', '언제 끝나는지 공시에 없음', None
        part = lambda s, t: amt * max(0, days(max(a, s), min(b, t)) + 1) / (days(a, b) + 1); n, p = part(QS, QE), part(YS, YE)
        if p > n * .8: return '아님', '1년 전 같은 석 달에도 있던 계약', None
        return '가능', '계약 금액을 기간에 고르게 나눠 셈한 값. 실제로 얼마가 잡혔는지는 공시에 없음', n - p
    if k == 'cancel': return ('닿음', '해지한 날이 견주는 기간 안', None) if YE < (a or e['d']) <= QE else ('아님', '견주는 기간 밖의 해지', None)
    if k == 'halt':
        if not a or a > QE: return '아님', '이번 석 달 뒤에 멈춤', None
        if b and b < QS: return '아님', '이번 석 달 전에 다시 돌림', None
        return '닿음', '멈춘 날이 이번 석 달과 겹침', None
    if k in ('acq', 'disp'):
        if (a or e['d']) > QE: return '아님', '이번 석 달이 끝난 뒤의 거래', None
        if k == 'acq' and e.get('own') is not None and e['own'] < 50: return '아님', f"지분 {e['own']:g}%라 매출과 영업이익에 합쳐지지 않음", None
        if k == 'disp' and e.get('own') != 0: return '모름', '판 뒤에도 지분이 남아 있어 매출에서 빠지는지 공시만으로 알 수 없음', None
        if not a: return '모름', '거래가 끝난 날이 공시에 없음', None
        return ('닿음', '견주는 기간 안의 거래', None) if a > YE else ('아님', '1년 전에도 이미 끝난 거래', None)
    if k == 'fac': return ('아님', '아직 짓는 중이라 매출에는 닿지 않음', None) if not b or b > QE else ('닿음', '다 지은 시설', None)
    if k == 'note':
        d = a or e['d']
        if e.get('got'): return ('닿음', '받기로 정해진 날이 이번 석 달 안', amt or None) if QS <= d <= QE else ('아님', '받은 때가 1년 전 석 달' if YS <= d <= YE else '받은 때가 이번 석 달이 아님', -amt if YS <= d <= YE and amt else None)
        if e.get('lic'): return ('닿음' if amt else '모름', '계약한 날이 이번 석 달 안' if amt else '계약금이 얼마인지 공시에 없음', amt or None) if QS <= d <= QE else ('아님', '계약한 때가 이번 석 달이 아님', None)
        return '모름', '숫자에 닿는지 알 수 없음', None
    d = a or e['d']; return ('모름', '금액이나 닿는 줄을 알 수 없음', None) if YE < d <= QE else ('아님', '견주는 기간 밖', None)
if __name__ == '__main__':
    import sys
    for c in sys.argv[1:]:
        print('\n==', c)
        for e in events(c): print(e['d'], e['k'], (e.get('n') or '')[:44], '|', f"{(e.get('amt') or 0)/1e8:,.0f}억", e.get('a'), e.get('b'), e.get('own', ''), '| 정정' + str(len(e['hist'])) if e['hist'] else '', '→', reach(e))
