#!/usr/bin/env python3
"""공시 원문 가운데 proevx.from_doc 이 못 읽은 꼴을 한 번 더 읽는다, 그리고 원문이 없는 공시의 '그 뒤'를 공시 목록에서 찾는다.
돌려주는 칸은 from_doc 과 같고, ln 이 더 있다: 화면의 한 줄에 그대로 쓸 문장({A}는 금액 자리). 금액을 적지 않은 공시는 '적지 않음'이라고 말한다. 짐작하지 않는다.
follow(out, L): out 의 공시마다 nx = [무엇, 날짜, 접수번호]. '풀림' 거래정지가 풀림, '지정'·'지정 안 함' 불성실공시법인, '끝냄' 증권 발행, '시작'·'안 받음' 회생. 어느 것인지 하나로 안 정해지면 안 단다.
시험: python3 -B tools/proevx2.py --test"""
import datetime, re, sys


def month(c):   # (2026.11월), 2026년 11월, ('26.11월) → '2026년 11월'. (2025년) → '2025년'
    c = re.sub(r"[\s()]", '', c); m = re.fullmatch(r"(?:20)?'?’?(\d\d)[.년\-/]*0?(1[0-2]|[1-9])월?", c) if '월' in c or re.fullmatch(r'20\d\d[.\-/]\d\d', c) else None
    if m: return f'20{m[1]}년 {m[2]}월'
    m = re.fullmatch(r'(20\d\d)(?:년|년도|년간|년연간|연간)?', c); return f'{m[1]}년' if m else ''


def eul(s):
    c = ord(re.sub(r'\([^)]*\)$|\W+$', '', s or ' ')[-1:] or ' '); return s + ('을' if 0xac00 <= c <= 0xd7a3 and (c - 0xac00) % 28 else '를')
def iga(s): return eul(s)[:-1] + ('이' if eul(s)[-1] == '을' else '가')


def extra(V, ty, title, x):
    _, R, why, first = V.split(x); F = V.Form(R); s = V.base(title); raw = []; d = {}; num, corp, day, tidy, won, nil = V.num, V.corp, V.day, V.tidy, V.won, V.nil
    sq = lambda t: re.sub(r'\s+', '', t or '')
    sub = re.search(r'(?:자회사|종속회사)인 \| ([^|\n]+)', x or '')
    def put(k, v, n=80):
        v = tidy(v, n)
        if v and not nil(v): raw.append([k, v])
    ln = ''; ym = lambda q: f'{q[:4]}년 {int(q[4:6])}월'
    if ty == 'etc' and '조회공시' in s:
        q, w = F.any('제목'), F.any('내용'); q = re.sub(r'(?:에 ?대한|관련)? ?조회 ?공시(?: ?요구)?(?:에 ?대한)?(?: ?답변)?$', '', q).strip(' -'); w = re.sub(r'\(공시책임자\).*|※ ?이 내용은.*', '', w).strip()
        d['t'] = '거래소 물음에 대한 답' + (f', {tidy(q, 70)}' if q else ''); put('회사의 답', w, 220); put('다시 알리는 날', F.any('재공시예정일', '재공시예정일자')); key = len(w) > 10
    elif ty == 'perf' and '잠정' in s:
        U = {'천원': 1e3, '백만원': 1e6, '억원': 1e8, '십억원': 1e9, '조원': 1e12, '원': 1}; u = U.get((re.search(r'단위\s*:?\s*(천원|백만원|십억원|억원|조원|원)', (x or '').replace('백만 원', '백만원').replace('억 원', '억원')) or [0, ''])[1]); n1 = lambda c: None if nil(c) else num(re.sub(r'%|^\((.*)\)$', r'\1', c.replace('△', '-')))
        P = {V.lab(r[0]): (day(r[1]), day(r[3])) for r in R if len(r) > 3 and re.match('당기실적|전기실적|전년동기실적', V.lab(r[0]))}
        def span(k):
            a, b = P.get(k, ('', '')); 
            if not a or not b: return ''
            n = int(b[:4]) * 12 + int(b[4:6]) - int(a[:4]) * 12 - int(a[4:6]) + 1
            return f'{a[:4]}년 {int(a[4:6])}월' if n == 1 else f'{a[:4]}년' if n == 12 and a[4:6] == '01' else f'{a[:4]}년 {(int(a[4:6]) + 2) // 3}분기' if n == 3 and int(a[4:6]) % 3 == 1 else ''
        h = next((r for r in R if len(r) in (7, 9) and V.lab(r[0]) == '구분' and re.search(r'\d\d', r[2])), None); per = span('당기실적'); hd = month(h[2]) if h else ''; got = []; back = ''
        if hd and per and hd != per: return None   # 표 머리와 실적 기간이 서로 다르게 적힌 것 (전기 칸을 안 고친 공시)
        per = per or hd
        for k, nm in (('매출액', '매출'), ('영업이익', '영업이익'), ('당기순이익', '순이익')):
            r = next((r for r in R if len(r) in (7, 9) and V.lab(r[0]) == k and V.lab(r[1]) == '당해실적'), None)
            if not (r and u and per): continue
            C = [('1년 전', r[2], r[5], r[6], r[6]), ('바로 앞', r[2], r[3], r[4], r[4])] if len(r) == 7 else [('1년 전', r[2], r[6], r[7], r[8]), ('바로 앞', r[2], r[3], r[4], r[5])]
            for w0, a, b, g, w in C:
                a, b, g = n1(a), n1(b), n1(g)
                if a is None or b is None or not b: continue
                if per.endswith('년') and w0 == '바로 앞': w0 = '1년 전'
                if b > 0 and a > 0 and g is not None and abs((a / b - 1) * 100 - g) <= max(.6, abs(g) * .02) or re.search('전환', w) and a * b < 0 and (a < 0) == ('적자' in w) or a < 0 and b < 0 and (re.search('적자 ?지속', w) or g is not None and abs(abs((a / b - 1) * 100) - abs(g)) <= max(.6, abs(g) * .02)):   # 두 해 모두 적자면 회사마다 부호를 달리 적는다 (위메이드 −500%)
                    if not back: back = w0
                    if w0 == back: put(nm, f'{V.eok(b * u)} → {V.eok(a * u)} 원'); got.append(nm)
                    break
        if not got and per:   # 달마다 내는 판매 대수, 판매량, 수주, 부문 매출: 매출액 칸은 비고 아래에 따로 표가 있다 (기아, 한국가스공사, GKL, 오리온, 지역난방공사, HD한국조선해양)
            STD = re.compile(r'매출액|영업이익|법인세비용|당기순이익|지배기업'); KU = r'대|천대|천톤|톤|백만원|억원|천원|원|백만불|억불|백만달러|천Gcal|GWh|MWh|명|건'
            hi = next((i for i, r in enumerate(R) if len(r) in (8, 9) and sq(r[0]).startswith('구분') and not re.search('누계|누적', ' '.join(r[:3])) and (re.search(KU, sq(r[0])[2:]) or re.search('월', r[2]) or i + 1 < len(R) and not sq(R[i + 1][0]).startswith('구분') and not STD.match(sq(R[i + 1][0])))), None)
            if hi is not None:
                un0 = next(iter(re.findall(KU, sq(R[hi][0])[2:])), ''); B = []; grp = ''; out_ = []
                for r in R[hi + 1:hi + 16]:
                    if re.match(r'구분|2\.', sq(r[0])): break
                    if len(r) not in (8, 9) or STD.match(sq(r[0])) and sq(r[1]) in ('당해실적', '누계실적'): continue
                    if all(nil(c) for c in r[2:]):
                        if B: break
                        grp = tidy(r[0], 16); continue
                    B.append(r)
                tot = next((r for r in B if re.fullmatch(r'총합?계|합계|계|전체', sq(r[0]))), None); T_ = [tot] if tot else [r for r in B if not r[0].strip().startswith('-')][:4]
                for r in T_:
                    a, b, g = n1(r[2]), n1(r[6]), n1(r[7]); w = re.search(r'\(([^()]*)\)\s*$', re.sub(r'\([^()]*판매\)$', '', r[0].strip())); un = next(iter(re.findall(KU, sq(w[1]))), '') if w else ''; nm = tidy(re.sub(r'\s*\([^()]*\)', '', r[0]), 20) if un else tidy(r[0], 20); acc = '누계' in r[0]; un = un or un0
                    if a is None or not b or not un or not (g is None or abs((a / b - 1) * 100 - g) <= max(.7, abs(g) * .02)): continue
                    if tot: nm = '판매 대수' if '대' in un else '판매량' if '톤' in un else '합계'
                    f_ = (lambda v: f'{V.eok(v * U[un])} 원') if un in U else (lambda v: f'{v:,.0f}{un}' if v == int(v) else f'{v:,}{un}'); out_.append(f"{nm}{'(올해 쌓인 것)' if acc else ''} {f_(b)} → {f_(a)}")
                if out_: put('이달', (f'{grp}: ' if grp else '') + ', '.join(out_) + ' (1년 전과 견줌)', 170); got.append('이달'); back = '1년 전'
        d['t'] = ('연결 ' if '연결' in s else '') + '잠정 실적' + (f', {per}' if per else ''); key = got
        if got: ln = f"{', '.join(f'{k} {v}' for k, v in raw)} ({back}과 견줌)"
    elif ty in ('sell', 'ma') and re.search('영업양[도수]결정', s):
        w = '양도' if ty == 'sell' else '양수'; a = F.n(f'{w}가액(원)', f'{w}가액'); b = tidy(F.any(f'{w}영업'), 60); who = corp(F.any(('거래상대방', '회사명(성명)'), '거래상대방', '양수법인(회사와의관계)', '양도법인(회사와의관계)', '양수법인', '양도법인')); who = re.sub(r'\((?:계열|종속|관계|자)회사\)$', '', who).strip()
        e = day(F.any((f'{w}예정일자', f'{w}기준일'), f'{w}예정일자', f'{w}기준일')); d.update(amt=a, t=b if re.search(f'{w}$', b) else f'{b} {w}', who=who, end=e); put('목적', F.any(f'{w}목적'), 120); put('무엇을', F.any(f'{w}영업주요내용'), 80); key = a and b
        ln = f"사업을 {{A}}에 {'넘기' if ty == 'sell' else '넘겨받'}기로 함" + (f", 상대 {who}" if who else '') + (f', {ym(e)}' if e else '')
    elif ty == 'guar' and '채무인수' in s:
        a, eq, p = F.n('채무인수금액(원)', ('채무인수내역', '채무인수금액(원)')), F.n('자기자본(원)'), num(F.any('자기자본대비(%)')); who = corp(F.any('원채무자')); e = day(F.any('채무인수일자')); d.update(amt=a, t='채무 인수', who=who, end=e)
        if V.check(a, eq, p): d.update(pct=p, of='자기자본')
        put('회사와의 관계', F.any('회사와의관계')); put('무슨 빚', F.any(('채무인수내역', '채무내용'), '채무내용'), 100); put('까닭', F.any('채무인수이유'), 120); key = a and who; ln = f'{who}의 빚 {{A}}을 떠안기로 함' + (f". {tidy(F.any('채무인수이유'), 80)}" if F.any('채무인수이유') else '')
    elif ty == 'guar' and '보증' in s:   # 금액 칸을 비워 둔 보증
        if F.n('채무보증금액(원)'): return None
        who, to = corp(F.side('채무자') or F.any('채무자')), corp(F.any('채권자')); e = day(F.any('종료일')); put('회사와의 관계', F.any('회사와의관계')); put('채권자', to); key = who; body = re.sub(r'\s+', '', x or '')
        if re.search(r'(?:종료(?!일)|해제|해지|해소|소멸|상환)', re.sub(r'\s', '', why or '')) or re.search(r'(?:보증|자금보충약정)(?:의무)?(?:이|가|은|는)?(?:전액|모두|조기)?(?:종료|해소|해제|소멸)되었', body):   # 금액을 '-'로 고친 것은 거의 다 보증이 끝났다는 알림이다 (31건을 읽음, 2026-12-27)
            m = re.search(r'채무보증금액\(?원?\)?\s*[:|]?\s*([\d,]{8,})', re.sub(r'\s*\n\s*', ' ', (x or '').split('타인에 대한 채무보증 결정\n1.')[0])); a = num(m[1]) if m else None; d.update(t='서 주던 보증이 끝남', who=who); put('끝난 보증', won(a) if a else ''); put('까닭', why, 120)
            ln = f"{who}에 서 주던 보증{f' {V.eok(a)} 원' if a else ''}이 끝남" + (f'. {tidy(why, 90)}' if why and not re.search('오류', why) else '')
        else: d.update(t='채무보증', who=who, end=e); put('금액', '공시에 적지 않음'); ln = f'{iga(who)} 할 일이나 갚을 돈에 보증을 섬. 금액은 공시에 적지 않음' + (f', {ym(e)}까지' if e else '')
    elif ty == 'cbback' and '매도' in s:
        b = F.n(('매도대상사채의만기전취득내역', '매도대상사채의권면(전자등록)금액(원)'), '매도대상사채의권면(전자등록)금액(원)'); g = F.any('매도목적'); no = next((num(r[i + 1]) for r in R for i, c in enumerate(r[:-1]) if V.lab(c) == '회차' and num(r[i + 1])), None)
        if F.n(('매도금액', '금액(원)')): return None
        d['t'] = (f'제{int(no)}회 ' if no else '') + ('신주인수권부사채' if '신주인수권' in s else '교환사채' if '교환사채' in s else '전환사채') + ' 되팔기'; put('사채의 액면', won(b)); put('매도 목적', g, 140); put('파는 값', '공시에 적지 않음'); key = b; ln = f'갖고 있던 사채 {{B}}어치를 다시 팔기로 함. 파는 값은 아직 적지 않음' + (f'. {tidy(g, 60)}' if g and not nil(g) else '')
        ln = ln.replace('{B}', V.eok(b or 0) + ' 원')
    elif ty == 'own' and '경영권변경' in s:
        side = lambda w: next((corp(r[i + 1]) for r in R for i, c in enumerate(r[:-1]) if V.lab(c) == w and V.lab(r[i + 1]) != w), ''); a, b, m = side('양도인'), side('양수인'), F.n('양수도대금(원)'); g = F.any('계약의목적물'); d.update(amt=m, t='경영권이 바뀌는 계약', who=b); put('넘기는 쪽', a); put('받는 쪽', b); put('무엇을', g, 120); put('계약한 날', F.any('계약일자'))
        key = a and b; ln = f'{iga(a)} {b}에 경영권을 넘기는 계약' + (', {A}' if m else '') + (f'. {tidy(g, 70)}' if g and not nil(g) else '')
    elif ty == 'ceo' and '대표이사' in s:
        a, b = F.any('변경전'), F.any('변경후'); g = F.any('변경사유'); d['t'] = '대표이사 변경'; put('바뀌기 전', a); put('바뀐 뒤', b); put('사유', g, 120); put('바뀐 날', F.any('변경일자')); key = a and g and nil(b or '-'); ln = f'{a} 대표가 물러남. 다음 대표는 아직 적지 않음. {tidy(g, 80)}'
    elif ty == 'plan' and '전망' in s:
        u = (re.search(r'단위\s*:?\s*(천원|백만원|십억원|억원|조원|원)', (x or '').replace('백만 원', '백만원').replace('억 원', '억원')) or [0, ''])[1]; M = {'천원': 1e3, '백만원': 1e6, '억원': 1e8, '십억원': 1e9, '조원': 1e12, '원': 1}.get(u)
        rw = lambda k: next((r for r in R if V.lab(r[0]) == k and len(r) > 2), None); st, en = next((r for r in R if len(r) > 3 and V.lab(r[1]) == '시작일'), None), next((r for r in R if len(r) > 3 and V.lab(r[1]) == '종료일'), None); got = []
        if not (M and st and en): return None
        for j in range(2, len(st), 2):
            a, b = day(st[j]), day(en[j]) if j < len(en) else ''
            if not a or not b: continue
            nm = f'{a[:4]}년' if a[4:] == '0101' and b[4:] == '1231' and a[:4] == b[:4] else ''
            v = [(k2, num(r[j])) for k, k2 in (('매출액', '매출'), ('영업이익', '영업이익')) for r in [rw(k)] if r and len(r) > j and not nil(r[j])]; v = [z for z in v if z[1]]
            if nm and v and not any(re.search('[~∼]|이상|내외', c[j]) for c in R if len(c) > j and V.lab(c[0]) in ('매출액', '영업이익')): got.append(f"{nm} {', '.join(f'{k} {V.eok(q * M)} 원' for k, q in v)}")
        d['t'] = ('연결 ' if '연결' in s else '') + '실적 전망'; [put(z.split(' ', 1)[0], z.split(' ', 1)[1]) for z in got[:4]]; key = got; ln = '회사가 내다본 숫자: ' + '. '.join(got[:2])
    else: return None
    if not key: return None
    if sub: d['sub'] = corp(sub[1])
    if ln and len(ln) < 235: d['ln'] = ln
    d.update(raw=raw[:8], src='doc2', bd=day(F.any('이사회결의일(결정일)', '이사회결의일'))); return d


WHOLE = re.compile(r'^(?:-|전체?항목|.*전체항목|(?:유상증자|무상증자|(?:전환사채|교환사채|신주인수권부사채)권?발행|영업양[수도]|회사합병|회사분할(?:합병)?|자기주식\S{0,8}|타법인주식및출자증권\S{0,6}|유형자산양[수도])(?:결정|철회)|\[?.*철회에관한사항\]?|.*계약해제.*)$')
STRONG = re.compile(r'(?:증자|발행|합병|분할|양수|양도|매도|취득|처분)(?:결정)?(?:을|를|의)?(?:철회|취소)')
def quit_(ty, title, x):
    """주요사항보고서의 정정표는 '항목 | 정정사유 | 정정 전 | 정정 후'라 사유가 줄마다 있다. 결정을 통째로 거둬들였으면 그 사유, 아니면 '' (시선AI: 취소한 되사기 10억 5,094만 원을 그대로 보였다)"""
    sq = lambda t: re.sub(r'\s+', '', t or ''); L = (x or '').split('\n')
    if ty in ('law', 'stop', 'reorg', 'con'): return ''
    # 거래소 양식: 정정표에서 금액이나 주식 수가 숫자에서 '-'로 바뀌었고 정정사유나 그 줄이 해제, 철회, 취소, 미체결이라고 하면 통째로 없던 일이 된 것 (솔루스첨단소재 룩셈부르크 매각)
    if ty != 'guar':
        w = next((l.split(' | ')[-1].strip() for l in L[:14] if re.match(r'\W*\d*\.?\s*정정 ?사유', l)), ''); Z = [[c.strip() for c in l.split(' | ')] for l in L[:60]]; e = next((k for k, l in enumerate(L) if k > 8 and l.strip() in ('-', '') or l.startswith('## 주요사항보고서')), 60)
        four = any(re.match(r'항목\|정정사유\|정정전', sq(l)) for l in L[:60]); gone_ = [r for r in Z[:e] if (len(r) == 4 if four else len(r) >= 3) and r[-1] == '-' and re.search(r'\d{1,3}(?:,\d{3}){2,}', r[-2]) and re.search(r'금액|주식수|총액|가액|주식\(주\)', sq(' '.join(r[:-2])))]
        for z in [w] + [' '.join(r[1:-2]) for r in gone_]:
            if gone_ and re.search(r'해제|철회|취소|미체결|무산|해지', z) and not re.search(r'일부[^.]{0,6}(?:해제|해지|철회|취소)|유보|감액', z): return re.sub(r'\s+', ' ', z).strip()
    h = next((k for k, l in enumerate(L) if re.match(r'항목\|정정사유\|정정전\|정정후', sq(l))), None)
    for l in L[h + 1:h + 12] if h is not None else []:
        r = [c.strip() for c in l.split(' | ')]
        if len(r) < 3 or l.startswith('##'): break
        a, w = sq(r[0]), sq(r[1])
        if re.search(r'일부[^.]{0,6}(?:해제|해지|철회|취소)|감액', w): continue
        if WHOLE.match(a) and re.search(r'철회|(?:계약|합의)(?:의)?해[제지]|해제합의|결정을취소|발행취소|불이행[^|]*해제', w) or STRONG.search(w) and re.search(r'(?:철회|취소)(?:에|함|$|결정)', w): return re.sub(r'\s+', ' ', r[1])
    return ''


def follow(out, L):
    sq = lambda t: re.sub(r'\s+', '', re.sub(r'^(?:\[[^\]]*\])+', '', t.strip())); D = lambda d: datetime.date(int(d[:4]), int(d[4:6]), int(d[6:])); gap = lambda a, b: (D(b) - D(a)).days
    T = sorted((r[1], r[2], sq(r[3])) for r in L if not r[3].strip().startswith('[')); iss = sorted((i['d'], i['no']) for i in out if i['ty'] in ('paid', 'cb', 'free'))
    for i in out:
        d, no, t, b = i['d'], i['no'], i['t'], None; after = [z for z in T if (z[0], z[1]) > (d, no)]
        if i['ty'] == 'mkt' and re.match('주식 (?:매매)?거래 ?정지', t):
            for z in after:
                if re.match(r'주권매매거래정지해제', z[2]): b = ['풀림', z[0], z[1]]; break
                if re.match(r'주권매매거래정지(?:\(|$)', z[2]) or gap(d, z[0]) > 1100: break
        elif i['ty'] == 'mkt' and '지정 예고' in t and '불성실' in t:
            z = next((z for z in after if re.match('불성실공시법인(?:미지정|지정(?!예고))', z[2])), None)
            if z and gap(d, z[0]) <= 120 and not any(re.match('불성실공시법인지정예고', y[2]) for y in after if y[:2] < z[:2]): b = ['지정 안 함' if '미지정' in z[2] else '지정', z[0], z[1]]
        elif i.get('u') and i['ty'] in ('paid', 'cb') and not i.get('off') and not i.get('sub'):
            z = next((z for z in after if re.match('증권발행결과|유상증자또는주식관련사채등의발행결과', z[2])), None); q = z and (re.search(r'\((?!자율공시)([^)]*)', z[2]) or ['', ''])[1]; kind = 'cb' if re.search('CB|BW|EB|사채|회차', q or '') else 'paid' if re.search('배정|공모|유상|증자', q or '') else ''
            if z and gap(d, z[0]) <= 400 and not any((d, no) < y < z[:2] for y in iss) and not any(y < (d, no) and gap(y[0], d) < 200 for y in iss) and kind in ('', i['ty']): b = ['끝냄', z[0], z[1]]
        elif i['ty'] == 'reorg' and re.match('회생절차 개시 ?신청', t):
            z = next((z for z in after if re.match(r'회생절차개시결정|회생절차개시신청(?:기각|취하)', z[2]) and '자회사' not in z[2]), None)
            if z and gap(d, z[0]) <= 400: b = ['시작' if '결정' in z[2] else '안 받음', z[0], z[1]]
        if b: i['nx'] = b


def test():
    L = [['1', '20260101', '1', '주권매매거래정지 (감자)'], ['1', '20260110', '2', '주권매매거래정지해제 (감자 주권 변경상장)'], ['1', '20260201', '3', '불성실공시법인지정예고'], ['1', '20260220', '4', '불성실공시법인미지정'], ['1', '20260301', '5', '유상증자결정'], ['1', '20260302', '6', '전환사채권발행결정'], ['1', '20260401', '7', '증권발행결과(자율공시)'], ['1', '20261015', '8', '유상증자결정'], ['1', '20261101', '9', '증권발행결과(자율공시)(제3자배정유상증자)']]
    O = [dict(d=a[1], no=a[2], ty=y, t=t, u=1) for a, y, t in ((L[0], 'mkt', '주식 매매거래 정지 (감자)'), (L[2], 'mkt', '불성실공시법인 지정 예고'), (L[4], 'paid', '유상증자 결정'), (L[5], 'cb', '전환사채권 발행 결정'), (L[7], 'paid', '유상증자 결정'))]
    follow(O, L); got = [o.get('nx', [''])[0] for o in O]; ok = got == ['풀림', '지정 안 함', '', '', '끝냄'] and month('(2026.11월)') == '2026년 11월' and month('(2025년)') == '2025년' and month("('26.3Q)") == ''
    T9 = [('유상증자 결정 | 유상증자 결정 철회', 1), ('전체 항목 | 사채권자(매도자)의 조기상환청구권(PutOption) 행사 취소에 따른 철회', 1), ('2. 양도내역 | 주식매매계약일부 해제 합의', 0), ('7. 취득 결정일 | 사채권자와의 협의에 따른 조기상환청구권(Put Option) 행사 취소 및 만기전 사채 취득 결정', 0), ('3. 양수목적 | 기존 사옥 신축 계획 철회로필지분할 등기 이후, 매각 예정', 0), ('18. 기타 투자판단과 관련한 중요사항 | 회사 합병 결정 철회에 따른 관련 모든 사항 철회', 1), ('16. 향후 회사구조개편에 관한 계획 | 두산로보틱스, 두산밥캣 포괄적 주식교환 철회에 따른 내용 정정', 0)]
    ok = ok and all(bool(quit_('paid', '', f'항 목 | 정정사유 | 정 정 전 | 정 정 후\n{a} | - | -')) == bool(b) for a, b in T9)
    ok = ok and quit_('sell', '', '정정신고\n3. 정정사유 | 주식매매계약 해제에 따른 정정\n정정항목 | 정정전 | 정정후\n2. 처분내역 - 처분금액(원) | 278,401,986,690 | -') and not quit_('sell', '', '정정신고\n3. 정정사유 | 일정 변경\n정정항목 | 정정전 | 정정후\n2. 처분내역 - 처분금액(원) | 278,401,986,690 | -')
    print('시험', '통과' if ok else f'떨어짐 {got}'); return ok
if __name__ == '__main__' and '--test' in sys.argv: sys.exit(not test())
