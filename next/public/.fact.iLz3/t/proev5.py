#!/usr/bin/env python3
"""Pro 공시 자료, 업종이 다른 네 곳 (은행, 바이오, 게임, 조선). proev.py 의 규칙에 규칙을 더하고, 고친 공시를 처음 것에 저절로 묶는다 (AI 없음). proev.py 다음에 돌린다."""
import contextlib, io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()):
    import proev as P
from proev import rows, sq, day, won, LINK
SHIP = [('LNGC', 'LNG 운반선'), ('LNG 운반선', 'LNG 운반선'), ('VLCC', '초대형 유조선'), ('VLAC', '암모니아 운반선'), ('VLGC', 'LPG 운반선'), ('컨테이너선', '컨테이너선'), ('KDDX', '차기 구축함 KDDX'), ('FSRU', 'LNG 저장·재기화 설비'), ('해상풍력발전기', '해상풍력 설치선'), ('여수에코', '여수 LNG 발전소 공사'), ('잠수함', '잠수함'), ('FCS', '바다 가스전 제어 설비'), ('MCS', '한화에어로스페이스 공장 공사')]
base = lambda t: re.sub(r'^(기재정정|첨부추가|첨부정정)', '', re.sub(r'[\[\]]', '', sq(t))).replace('(기보유', '기보유').split('(')[0]
num = lambda s: float(re.sub(r'[^\d.]', '', s or '') or 0)
def cut(R):   # 고친 공시는 뒤쪽의 새 본문만 읽는다
    k = [i for i, r in enumerate(R) if r[0] in ('-', '') or r[0].startswith('## ')]; return R[k[-1]:] if k and '정정' in ' '.join(' '.join(r) for r in R[:4]) and len(R) - k[-1] > 6 else R
def more(title, x, code):
    R = rows(x); s = sq(title); R2 = cut(R) if '정정' in title else R
    def g(key, i=-1): return next((r[i] for r in R2 if any(key in c for c in r[:-1])), None)
    def raw(*ks): return [[r[0] if len(r) == 2 else r[0] + ', ' + ' '.join(r[1:-1]), r[-1]] for k in ks for r in [next((r for r in R2 if any(k in c for c in r[:-1]) and len(r[-1]) < 110), None)] if r]
    if '공급계약' in s:
        n = g('체결계약명') or g('세부내용') or ''; m = next(((a, b) for a, b in SHIP if a in n), None); q = re.search(r'(\d+)\s*(척|기)', n); a = g('계약금액(원)') or g('계약금액 총액(원)') or g('확정 계약금액'); c = g('계약상대')
        if not a or not num(a): return {}
        return dict(t=(m[1] if m else n or '선박') + (f' {q[1]}{q[2]}' if q else ''), gk=m[1] if m else n, amt=num(a), pct=num(g('매출액대비')), of='최근 매출', facts=[['상대', c], ['공사 기간', f"{g('시작일')} ~ {g('종료일')}"]], raw=raw('체결계약명', '계약금액(원)', '매출액대비', '계약상대', '종료일'), end=day(g('종료일')))
    if '투자판단' in s or '기타경영사항' in s or '기타주요경영' in s:
        h = g('제목') or g('제출사유') or ''; b = g('주요내용') or ''; d = {'t': h[:46]}
        if '라이선스' in h and '체결' in h:
            who = re.search(r'계약상대방\s*:\s*([^(※\-]+?)\s*[(\-]', b); u = re.search(r'최대 USD ([\d,]+)[^약]{0,6}약 ?(?:(\d+)조)? ?([\d,]+)억', b); up = re.search(r'계약금\(Upfront[^)]*\)\s*:?\s*USD ([\d,]+)', b)
            ko = next((b2 for a2, b2 in [('Novartis', '노바티스'), ('Biogen', '바이오젠'), ('Tesaro', 'GSK 자회사 테사로')] if a2 in b), '이름을 숨긴 곳')
            v = re.search(r'계약금: USD ([\d,]+) \(약 ([\d,]+)억원\).*마일스톤: USD ([\d,]+) \(약 ([\d,]+)억원\)', b)
            if v and not u: d.update(t=ko + '에 ALT-B4 권리 넘김', amt=(num(v[2]) + num(v[4])) * 1e8, most=1, facts=[['가장 많이 받을 때', f'{(num(v[1]) + num(v[3])) / 1e8:.2f}억 달러'], ['먼저 받는 돈', f'{num(v[1]) / 1e4:,.0f}만 달러'], ['조심할 점', '임상이나 허가에 실패하면 줄거나 못 받을 수 있다고 적었어요']], raw=[['계약금', f'USD {v[1]}'], ['마일스톤', f'USD {v[3]}']])
            if u: d.update(t=f"{ko}에 ALT-B4 권리 넘김", amt=(int(u[2] or 0) * 1e12 + num(u[3]) * 1e8), most=1, facts=[['가장 많이 받을 때', f"{num(u[1]) / 1e8:.2f}".rstrip('0').rstrip('.') + '억 달러'], *([['먼저 받는 돈', f'{num(up[1]) / 1e4:,.0f}만 달러']] if up else []), ['조심할 점', '임상이나 허가에 실패하면 줄거나 못 받을 수 있다고 적었어요']], raw=[['주요내용', u[0] + '원']])
        elif '마일스톤' in h:
            u = re.search(r'USD ([\d,]+)\(약 ([\d,]+)억', b)
            if u: d.update(t='MSD가 키트루다 주사 판매 단계 돈 지급', amt=num(u[2]) * 1e8, facts=[['달러로', f'{num(u[1]) / 1e4:,.0f}만 달러'], ['언제', '청구서를 낸 날부터 30일 안에 받을 예정'], ['돌려줄 의무', '없다고 적었어요']], raw=[['주요내용', u[0] + '원)']])
        return d
    if '소송' in s:
        a = num(g('청구금액(원)')); who = (g('원고') or '').split('(')[0].strip(); done = g('판결ㆍ결정내용')
        return dict(t=f"소송 {'끝남' if done and '취하' in done else '걸림'}, {who}", facts=[['무엇', g('청구내용') or done], ['사건', g('사건의 명칭')], *([['까닭', g('결정사유')]] if done else [])], raw=raw('사건의 명칭', '청구금액(원)', '자기자본대비', '관할법원'), **(dict(amt=a, pct=num(g('자기자본대비')), of='자기자본') if a else {}))
    if '벌금' in s: return dict(t=f"{g('자회사인', 1)} 과징금", amt=num(g('부과금액(원)')), pct=num(g('자기자본대비')), of=f"{g('자회사인', 1)} 자기자본", facts=[['누가 매겼나', g('부과기관')], ['까닭', g('부과사유')], ['조심할 점', '최종 확정된 금액이 아니라고 적었어요']], raw=raw('부과금액(원)', '자기자본대비', '부과기관'))
    if '자기주식취득신탁' in s:
        a = num(g('계약금액(원)') or g('계약금액')); return dict(t='자기 주식 사는 계약 ' + ('끝냄' if '해지' in s else '맺음'), facts=[['까닭', g('해지목적') or g('계약목적')]], raw=raw('계약금액', '해지목적', '계약목적'), **(dict(amt=a) if a else {}))
    if '자기주식취득' in s: return dict(t='자기 주식 사들임', amt=num(next((r[-1] for r in R2 if '취득예정금액' in r[0] and '보통' in ''.join(r)), '')), facts=[['까닭', g('취득목적')], ['기간', f"{next((r[-1] for r in R2 if '취득예상기간' in r[0] and '시작일' in r), '')} ~ {next((r[-1] for r in R2 if '취득예상기간' in r[0] and '종료일' in r), '')}"]], raw=raw('취득예정금액', '취득목적'), end=day(next((r[-1] for r in R2 if '취득예상기간' in r[0] and '종료일' in r), '')))
    if '유상증자' in s:
        use = [(re.sub(r' ?\(원\)', '', r[-2]), num(r[-1])) for r in R2 if '자금조달의 목적' in r[0] and num(r[-1])]; k = re.search(r'자회사인 \| ([^|\n]+)|종속회사인 \| ([^|\n]+)', x); return dict(t=((k[1] or k[2]).strip() + ' ' if k else '') + '새 주식 발행', amt=sum(v for _, v in use), facts=[['어디에 쓰나', ', '.join(f'{n} {won(str(v))} 원' for n, v in use)], ['누구에게', g('증자방식')]], raw=raw('증자방식', '1주당 액면가액'))
    if '무상증자' in s: return dict(t='무상증자', facts=[['새 주식', g('신주의 종류와 수') + '주']], raw=raw('신주의 종류와 수'))
    if '조건부자본증권' in s:
        a = num(g('권면(전자등록)총액 (원)') or g('권면(전자등록)총액')); return dict(t=('국민은행 ' if '자회사' in s else '') + '조건부 자본증권 발행', amt=a, facts=[['무엇', '은행이 어려워지면 갚지 않아도 되는 조건이 붙은 채권이에요. 자본으로 쳐 줘요'], ['이자율', f"연 {g('표면이자율')}%"]], raw=raw('권면(전자등록)총액', '표면이자율'))
    if '합병' in s: return dict(t='알테오젠바이오로직스 합병', facts=[['방법', g('합병방법')], ['까닭', g('합병목적')], ['비율', g('합병비율')]], raw=raw('합병비율', '합병기일'), end=day(g('합병기일')))
    if '시설투자' in s: return dict(t='바이오의약품 공장 신설', amt=num(g('투자금액(원)')), pct=num(g('자기자본대비')), of='자기자본', facts=[['까닭', g('투자목적')], ['기간', f"{g('시작일')} ~ {g('종료일')}"]], raw=raw('투자금액(원)', '자기자본대비', '종료일'), end=day(g('종료일')))
    if '유형자산' in s: return dict(t=g('취득물건명') + ' 사들임', amt=num(g('취득가액(원)')), pct=num(g('자산총액대비')), of='자산', facts=[['파는 쪽', g('거래상대')], ['까닭', g('취득목적')]], raw=raw('취득물건명', '취득가액(원)', '취득예정일자'), end=day(g('취득예정일자')))
    if '풍문' in s: return dict(t='해명: ' + (g('보도의 내용') or '')[:40], facts=[], raw=raw('보도의 내용', '보도의 매체'))
    if '중대재해' in s:
        k = re.search(r'종속회사인 \| ([^|\n]+)', x); return dict(t='중대재해 발생' + (f' ({k[1].strip()})' if k else ''), facts=[['어디서', g('발생 장소') or g('발생장소')], ['사망자', g('사망자 수')]], raw=raw('사망자 수'))
    if '채무보증' in s or '담보제공' in s: return dict(t=f"{(g('채무자') or '').split('(')[0].strip()} {'빚 보증' if '보증' in s else '빚에 담보 제공'}", amt=num(g('채무보증금액(원)') or g('담보설정금액(원)')), pct=num(g('자기자본대비')), of='자기자본', facts=[['누구에게', g('채권자')]], raw=raw('채무자', '채무보증금액(원)', '담보설정금액(원)', '자기자본대비'))
    return P.parse('', '', title, x)
PL = P.PLAIN + [(r'전환가액', '전환우선주 바꾸는 값 고침'), (r'증권발행결과', '새 주식 발행 마침'), (r'영업실적등에대한전망', '회사가 밝힌 올해 목표'), (r'대표이사', '대표이사 바뀜'), (r'기타안내|기타경영', '기타 안내')]
NOISE = r'손익구조.*자회사|배당결정.*자회사|(타법인|유상증자|합병).*종속회사|자회사의주요경영사항.*(실적|손익)|실적.*자회사|기타안내사항|증권발행결과|해외증권거래소|권리락|매매거래정지|기타경영사항'
def company(code):
    import glob, gzip
    L = sorted([r for f in glob.glob(P.LIST + '/[BI]-*.gz') for r in json.load(gzip.open(f)) if r[0] == code], key=lambda r: (r[1], r[2])); doc = json.load(gzip.open(f'{P.DOC}/{code}.json.gz')); it, nz, bad = [], [], []
    for _, dt, no, title, _r in L:
        k = P.kind(title); s = sq(title); x = doc.get(no, ['', '', ''])[2]
        if k == 'noise' and '투자판단' in s: k = 'biz'
        if re.search('풍문', s): k = 'biz'
        if '수시공시' in s: k = 'hold'
        if '투자판단' in s and '보증' in x[:300]: k = 'fund'
        if k == 'noise' or not x or (re.search(NOISE, s) and '이전상장' not in s): nz.append([dt, title, no]); continue
        try: d = more(title, x, code)
        except Exception as e: d = {}; bad.append((no, s[:30], repr(e)[:60]))
        d = {a: b for a, b in d.items() if b not in (None, '', 0)}; d['facts'] = [f for f in d.get('facts', []) if f[1] and f[1] not in ('-', ' ~ ')]; d.setdefault('t', next((b for a, b in PL if re.search(a, s)), s))
        if k == 'biz' and '자기주식' in s: k = 'hold'
        i = dict(k=k, d=dt, no=no, title=title, **d)
        if '정정' in title or '첨부추가' in s:   # 처음 낸 것 찾기: 같은 이름, 적힌 제출일
            o = [day(z) for z in re.findall(r'(?:제출일|최초 제출|보고서\)?)[^\d]{0,30}(\d{4}\D{1,3}\d{1,2}\D{1,3}\d{1,2})', x[:900])] + [day(m) for m in re.findall(r'(\d{4}년 \d+월 \d+일) \|', x[:1500])]
            p = next((j for j in reversed(it) if base(j['title']) == base(title) and (j['d'] in o or any(q[0] in o for q in j.get('hist', [])) or (not o and j['t'] == i['t']))), None)
            if p: i['hist'] = p.get('hist', [[p['d'], p['no']]]) + [[dt, no]]; it.remove(p); i.update({'old': p['old']} if p.get('old') else {})
            else: i['old'] = min(o) if o else 1
        it.append(i)
    for i in it:
        if len(i.get('hist', [])) > 1: h = i['hist']; i['thread'] = [[d, '처음 공시' if n == 0 else '고친 공시', LINK(no)] for n, (d, no) in enumerate(h)] + ([[i['end'], '끝날 예정', '']] if i.get('end') and i['end'] > h[-1][0] else [])
        elif i.get('old') and i['old'] != 1: i['facts'].append(['처음 낸 날', f"{i['old'][:4]}년에 낸 공시를 고친 거예요"])
        i['won'] = ('최대 ' if i.pop('most', 0) else '') + won(str(i['amt'])) if i.get('amt') else ''; i['url'] = LINK(i['no']); i['grp'] = 'con' if '공급계약' in i['title'] and not i.get('old') else 'inv' if re.search('시설투자|유형자산취득', sq(i['title'])) else ''
        i.pop('hist', 0)
    return it, nz, bad
if __name__ == '__main__':
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'proev.json'); out = json.load(open(p)); W = lambda v: won(str(v))
    for code in ['105560', '196170', '259960', '042660']:
        it, nz, bad = company(code); out[code] = dict(items=it[::-1], noise=nz[::-1], sum=[]); print('==', code, len(it), len(nz), bad)
        for i in it[::-1]: print(i['d'], i['k'], i['grp'], '|', i['t'], '|', i['won'], i.get('pct', ''), i.get('end', ''), '고침' + str(len(i['thread'])) if i.get('thread') else '', '옛것' if i.get('old') else '')
        F = {i['no']: i for i in it}
        if code == '105560':
            b = [i for i in it if i['t'] == '자기 주식 소각' and not i.get('old')]; F['20260423800583']['t'] = '전에 사 둔 자기 주식 소각'; b = [i for i in it if '소각' in i['t'] and not i.get('old')]
            t = [i for i in b if i.get('end') == '20261223']; f = [i for i in it if '조건부' in i['t'] and '국민은행' not in i['t']]
            S = [['hold', '올해 없애기로 한 자기 주식', W(sum(i['amt'] for i in b)), f"{len(b)}건. {W(sum(i['amt'] for i in t))} 원어치는 12월 23일이 소각 예정일", 'burn'], ['risk', 'KB증권 과징금', F['20261111800534']['won'], '국고채 입찰 담합 혐의. 확정된 금액은 아니에요', '20261111800534'], ['fund', '지주가 찍은 조건부 자본증권', W(sum(i['amt'] for i in f)), f'{len(f)}번에 나눠', 'coco']]
            for i in b: i['grp'] = 'burn'
            for i in f: i['grp'] = 'coco'
        if code == '196170':
            l = [i for i in it if '권리 넘김' in i['t']]; n = [i for i in it if i['t'] == '새 주식 발행']; m = [i for i in it if '판매 단계' in i['t']]
            for i in l: i['grp'] = 'lic'
            for i in m: i['grp'] = 'mile'
            S = [['biz', '올해 새로 맺은 기술 계약', '최대 ' + W(sum(i['amt'] for i in l)), f'{len(l)}건. 임상과 허가가 모두 잘돼야 다 받아요', 'lic'], ['biz', 'MSD에서 받을 판매 단계 돈', W(sum(i['amt'] for i in m)), '8월과 11월에 공시', 'mile'], ['biz', '첫 상업용 공장', F['20260821900238']['won'], '자기자본의 55.7%, 2028년 9월까지', '20260821900238']]
            g = next(i for i in it if '합병' in i['t']); g['facts'] = [['누구를', '자회사 알테오젠바이오로직스를 흡수해요'], ['비율', '알테오젠 1 : 바이오로직스 0.1679581'], ['합병하는 날', '2027년 2월 16일']]; g['raw'] = [['4. 합병비율', '1 : 0.1679581'], ['10. 합병일정, 합병기일', '2027년 02월 16일']]; g['thread'] = [['20261006', '이사회 결정', LINK('20261006000420')], ['20261112', '일정을 고침', LINK('20261112000210')], ['20261207', '다른 회계법인의 평가를 더함', LINK('20261207000423'), '금융감독원이 10월 29일 증권신고서를 고치라고 해서 평가를 한 번 더 받았어요.'], ['20270216', '합병하는 날', '']]
        if code == '259960':
            b = [i for i in it if i['t'] == '자기 주식 소각']; F['20260630800855'].update(t='일본 ADK 지분 100% 취득, 값 고침'); F['20260630800855']['facts'] = [['무엇', '일본 광고 회사 ADK를 거느린 회사를 산 거래예요. 2025년 10월에 돈을 냈어요'], ['고친 것', '값을 마지막으로 맞추는 기한을 9개월에서 15개월로 늘렸어요']]; F['20260630800855'].pop('thread', 0)
            F['20261201800559']['t'] = 'AI용 GPU와 설비 사들임'; F['20260701800253'].update(t='언노운월즈 전 주주 소송, 합의로 끝남')
            for i in b: i['grp'] = 'burn'
            S = [['ma', 'AI 데이터센터 회사 세움', F['20261201800529']['won'], '크래프톤그리드 100%. 2027년 1월 29일 출자 예정', '20261201800529'], ['biz', 'AI용 GPU', F['20261201800559']['won'], '자산의 2.94%, 2027년 6월까지', '20261201800559'], ['hold', '올해 없앤 자기 주식', W(sum(i['amt'] for i in b)), f'{len(b)}번에 나눠', 'burn']]
        if code == '042660':
            def tie(ns, t, th, **k):
                a = [F[n] for n in ns]; last = a[-1]
                for i in a[:-1]: it.remove(i)
                last.update(t=t, thread=th, **k)
            tie(['20260909800003', '20261125800748'], '태국 호위함 사업, 취소됨', [['20260908', '우선협상대상자로 뽑힘', LINK('20260909800003'), '6,833억 원짜리 사업이었어요.'], ['20261125', '태국 해군이 사업을 취소', LINK('20261125800748')]])
            w = sorted([i['no'] for i in it if i['t'].startswith('해명: 서남권')]); tie(w, '서남권 해상풍력 1단지, 참여하지 않기로', [['20260710', '보도에 대한 첫 해명, 미확정', LINK(w[0])], *[[F[n]['d'], '다시 해명, 미확정', LINK(n)] for n in w[1:-1]], ['20261125', '참여하지 않기로 최종 결정', LINK(w[-1])]], facts=[])
            tie(['20260702800015', '20260731800216'], '차기 구축함 KDDX 설계와 첫 배', [['20260701', '우선협상대상업체로 뽑힘', LINK('20260702800015')], ['20260731', '계약', LINK('20260731800216')], ['20320630', '끝날 예정', '']])
            F['20260903800001']['t'] = '러시아 배 계약 해지를 둘러싼 새 중재'; F['20260127800009']['t'] = '캐나다 철강사 앨고마와 양해각서'; F['20260204800624']['t'] = '미국 계열사 빚 보증을 나눠 짐'
            F['20260903800001']['facts'] = [['누가', 'LLC "Arctic LNG 2"'], *F['20260903800001']['facts']]
            c = [i for i in it if i['grp'] == 'con']; ow = next(i for i in c if 'Ocean Wind Power' in str(i['facts'])); print('자기 계열 계약', ow['t'], ow['won'])
            S = [['biz', '올해 새로 공시한 계약', W(sum(i['amt'] for i in c)), f'{len(c)}건. 계열사에서 받은 {ow["won"]} 원짜리 1건 포함', 'con'], ['biz', 'LNG 운반선 10척', F['20261209800092']['won'], '최근 매출의 25.2%, 2031년 5월까지', '20261209800092'], ['risk', '러시아 쪽이 건 중재', F['20260903800001']['won'], '자기자본의 22.2%', '20260903800001']]
        for i in it: i.pop('old', 0)
        out[code]['items'] = it[::-1]; out[code]['sum'] = S; print(S)
    json.dump(out, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
