#!/usr/bin/env python3
"""지금 벌어지고 있는 큰 일 표 하나: 공장 멈춤과 거래중단, 상장폐지 개선기간이 끝나는 날과 까닭, 판결의 결과 → src/nowbig.json. 읽는 말은 src/nowbig.js (개요, 질문, 대본, 제품이 같이 쓴다)
{asof, co: {종목: {stop: [{k 'make'생산 'sell'영업 'bid'공공 입찰 'deal'거래, w 어디, t 무엇, y 까닭 갈래, q 까닭 글, a 걸린 매출(억), p 매출의 %, own 1이면 %가 자회사 매출 기준, f 부터, e 까지, end 1 아주 그만둠, held 1 법원이 효력을 멈춰 둠, sub 자회사, no 접수번호, d 공시한 날, m 뒤에 할 일, re 다시 연 날, part 1이면 며칠씩 나눠 멈춤}],
            imp: {e 개선기간이 끝나는 날, no, q 원문, y [까닭, 원문]}, law: {접수번호: [결과 갈래, 낸 쪽이 이 회사면 1]}}}}
멈춤이 지금도인지는 읽는 쪽이 f, e, re, held 와 오늘 날짜로 정한다. 읽지 못한 날짜는 비운다. python3 -B tools/nowbig.py <보고서 폴더> <events-doc-kr> <events-kr>   시험: node tools/test_nowbig.mjs"""
import collections, datetime, glob, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import proevx as V
sq = lambda t: re.sub(r'\s+', '', t or ''); num, tidy, nil = V.num, V.tidy, V.nil
D1 = re.compile(r"(20\d\d)\s*[년.\-/]\s*0?(1[0-2]|[1-9])\s*[월.\-/]\s*0?(3[01]|[12]\d|[1-9])(?!\d)\s*일?"); iso = lambda m: f'{m[1]}{int(m[2]):02d}{int(m[3]):02d}'
days = lambda t: [iso(m) for m in D1.finditer(t or '')]
RNG = re.compile(D1.pattern + r'[^~∼\-–부]{0,12}(?:[~∼–\-]|부터)\s*(?:' + D1.pattern + r'|(?:0?(1[0-2]|[1-9])[월.\-/]\s*0?(3[01]|[12]\d|[1-9])일?))')
def span(t):
    m = RNG.search(t or '')
    if not m: return None
    a = f'{m[1]}{int(m[2]):02d}{int(m[3]):02d}'; b = f'{m[4]}{int(m[5]):02d}{int(m[6]):02d}' if m[4] else f'{m[1]}{int(m[7]):02d}{int(m[8]):02d}' if m[7] else ''
    return (a, b) if b > a else None
BID = re.compile(r'입찰 ?참가|부정당업자|국가를 ?당사자로|지방자치단체를 ?당사(?:자)?로|공공기관의 ?운영에 ?관한 ?법률')
WHY = [('fix', r'정기 ?보수|정기 ?유지 ?보수|정기 ?정비'), ('hack', r'사이버'), ('fire', r'화재'), ('strike', r'파업|단체교섭'), ('safe', r'안전 ?교육|안전 ?점검|안전 ?전검'), ('acc', r'중대 ?재해|산업안전보건법|작업 ?중지'), ('law', r'약사법|건설산업기본법|행정처분|영업정지 ?처분'), ('gmp', r'GMP|무균'), ('raw', r'수급 ?차질|원재료 ?수급'), ('tool', r'설비 ?교체'), ('move', r'이전|통합|집약'), ('loss', r'영업 ?손실|적자|수익성|업황|침체|한계 ?사업|악화|매출 ?감소|경쟁력'), ('old', r'노후')]
END = re.compile(r'종료|폐쇄|철수|사업 ?중단|영업 ?중단|상업 ?가동 ?중단|사업 ?정리')
VOID = re.compile(r'처분은? ?(?:취소 ?확정|취소되어)|처분[^.]{0,20}직권 ?취소|처분을? ?취소하는 판결이? ?확정')
def court(T):
    """법원이 처분의 효력을 멈춰 둔 문장. '받아들여지는 경우'처럼 아직 아닌 말은 세지 않고, 그 뒤에 소를 거둬들이거나 기각됐으면 빈다 (금호건설은 멈춘 날이 적혀 있어도 멈춰 둔 것이다)"""
    if re.search(r'집행 ?정지 ?(?:결정 ?)?취소|소 ?취하(?!하지)|소송(?:을|은)? ?취하|청구(?:를)? ?포기|제한 ?기간 ?재개|집행 ?정지[^.]{0,40}기각', T): return ''
    z9 = next((z.strip() for z in re.split(r'(?<=[가-힣)])\.\s*|\s-\s|(?<=[다함임음])-|<|>|\|', T) if re.search(r'집행 ?정지|효력', z) and re.search(r'인용|정지함|정지되|정지하(?:였|기로)|정지한다', z) and not re.search(r'경우|신청(?:을|하)? ?(?:제기|할|예정)|예정으로|기각', z)), '')
    return '' if z9 and '패소' in T[T.rfind(z9) + len(z9):] else z9   # 그 뒤에 진 판결이 나와 다시 막히는 것 (제이에스링크)
def stop(i, doc, name):
    x = doc[2]; F = V.Form(V.split(x)[1]); t = sq(doc[1]); k = 'make' if '생산' in t else 'sell' if '영업정지' in t else 'deal'
    if '재해' in t: return None
    w = F.any('생산중단분야', '영업정지분야', '거래상대', '거래처명', '거래상대방'); c = F.any('생산중단내용', '영업정지내용', '거래중단내용', '중단된거래의내용'); q = F.any('생산중단사유', '영업정지사유', '중단사유', '거래중단사유')
    fr, to, per = F.any('생산중단일자', '영업정지일자', '중단일자', '거래중단일자'), F.any('생산재개예정일자', '영업재개예정일자', '거래재개예정일자'), F.any('중단예상기간', '영업정지기간', '거래중단예상기간'); m = F.any('향후대책')
    body = f'{c} {q}'
    if k in ('deal', 'sell') and BID.search(body): k = 'bid'
    a = F.n('생산중단분야의매출액(원)', ('생산중단내역', '생산중단분야의매출액(원)'), '영업정지금액(원)', '영업정지분야의매출액(원)', '해당거래처에대한매출액(원)', '당해거래처에대한매출액(원)', '거래중단금액(원)'); b = F.n('최근매출액(원)', '최근매출총액(원)', '최근사업연도매출액(원)'); p = num(F.any('매출액대비(%)', '매출총액대비(%)'))
    if a and b and p is not None and V.check(a, b, p) is False: a = p = None
    f = (days(fr) or [''])[0]; e = (days(to) or [''])[0]; r = span(per) or span(c) or span(fr); R9 = V.split(x)[1]; i9 = next((i for i, r in enumerate(R9) if '기타투자판단' in sq(r[0])), len(R9)); note = ' . '.join(r[-1] for r in R9[i9:i9 + 30])
    if r and not e: f, e = f or r[0], r[1]
    if e and f and e < f: e = ''
    y = next((n for n, r_ in WHY if re.search(r_, body)), '')
    T = f'{per}. {m}. {V.split(x)[2]}. {note}'; hs = court(T); held = bool(hs)
    if k in ('bid', 'sell') and VOID.search(T): return dict(void=1, k=k, sub=i.get('sub', ''), w=w, d=(i.get('fix') or [[i['d']]])[-1][0], f='x', held=0, t=c)   # 처분 자체가 없어짐 (GS건설)
    if f and not e and not held and (mo := re.search(r'(\d{1,2}) ?(?:개월|년)', c.split('확정')[0])): n = int(mo[1]) * (12 if '년' in mo[0] else 1); q9 = int(f[:4]) * 12 + int(f[4:6]) - 1 + n; e = f'{q9 // 12}{q9 % 12 + 1:02d}{f[6:]}'   # '판매업무정지 3개월'
    if k in ('bid', 'sell') and not e and not held and f and y in ('', 'law') and not END.search(c + ' ' + q) and f < '20260101': return None   # 언제까지인지 모르는 옛 처분
    if re.search(r'해산|설립 ?목적 ?달성', body): return None   # 할 일을 마친 특수목적법인
    part = y == 'strike' and not e and len(days(fr)) > 1; e = max(days(fr)) if part else e   # 부분 파업: 멈춘 날이 하나씩 적힌다 (현대자동차)
    o = dict(part=int(part), k=k, w=tidy(re.sub(rf'^(?:\(주\)|㈜|주식회사)?\s*{re.escape(name)}\s*(?:\(주\)|㈜|\s)\s*(?=\S)', '', w), 60), t=tidy(c, 90), y=y, q=tidy(q, 110), a=round(a / 1e8, 3) if a else None, p=p, b=b, f=f, e=e, end=int(k in ('make', 'sell') and not e and y not in ('acc', 'strike', 'safe', 'fix', 'hack', 'raw', 'law', 'fire') and bool(END.search(c + ' ' + q))), held=int(held), sub=i.get('sub', ''), no=i['no'], d=(i.get('fix') or [[i['d']]])[-1][0], m=tidy(m, 90))
    for h in i.get('fix') or []:   # 다시 여는 날을 고친 것: 앞에 적은 날과 고친 날 (한화오션 12월 29일 → 정하지 못함)
        for r in (h[2] if len(h) > 2 and h[2] else []):
            z = (days(r[1]) or [''])[0] if re.search('재개', r[0]) and len(r) > 2 else ''
            if z and z != ((days(r[2]) or [''])[0]): o['e0'], o['ed'] = z, h[0]
    return o
def stops(I, docs, name, L, rev):
    G = collections.OrderedDict(); lo = '20250101'
    for i in sorted(I, key=lambda i: ((i.get('fix') or [[i['d']]])[-1][0], i['no'])):
        if i['ty'] != 'stop' or '중대재해' in i['t']: continue
        d = docs.get(i['no'])
        if i.get('off'):
            G = collections.OrderedDict((k, v) for k, v in G.items() if k[0] != 'bid') if '거래' in i['t'] else G; continue
        if not d or not d[2]: continue
        o = stop(i, d, name)
        if not o or o['d'] < lo or not (o['f'] or o['held']): continue
        if o.get('void'): G = collections.OrderedDict((k, v) for k, v in G.items() if not (v['k'] == o['k'] and v['sub'] == o['sub'])); continue
        un = [j for j in I if j['ty'] == 'stop' and j.get('u') and j.get('old') and j['d'] > o['d'] and sq(j['t']) == '생산중단' and not j.get('sub') and o['k'] == 'make' and not o['sub'] and j['d'] <= f"{int(o['d'][:6]) + (89 if o['d'][4:6] == '12' else 1)}{o['d'][6:]}"]
        if un: o['un'] = max(j['d'] for j in un)   # 그 뒤에 또 고쳤는데 본문이 없는 것
        key = ('bid', o['sub']) if o['k'] == 'bid' else (o['k'], o['sub'], re.sub(r'\W|주식회사|주\b', '', o['w'])[:14] or o['t'][:14]); G[key] = o
    out = [o for o in G.values()]; re_ = [r for r in L if re.match(r'생산재개|영업재개', sq(r[3]))]; op = [o for o in out if o['k'] == 'make' and o['f'] and not o['sub']]
    for r in re_:   # 다시 열었다는 공시: 그때 멈춰 있던 곳이 하나일 때만 짝을 짓는다
        c = [o for o in op if o['f'] <= r[1] and not o.get('re')]
        if len(c) == 1 and '자회사' not in r[3]: c[0]['re'] = r[1]
    for o in out:
        b = o.pop('b')
        if o['sub'] and b and rev and not .8 < b / 1e8 / rev < 1.25: o['own'] = 1
        for k in [k for k in o if o[k] in ('', None, 0)]: o.pop(k)
    return sorted(out, key=lambda o: o['d'], reverse=True)[:6]
# ── 개선기간 ──
DP = D1.pattern
IMP = [re.compile(DP + r'\)? ?(?:일자)?까지(?:의|인|로)? ?.{0,40}?개선 ?기간'), re.compile(r'개선 ?기간[^.|]{0,90}?' + DP + r'\)? ?까지'), re.compile(r'개선 ?기간 ?종료일[은는이: ]{0,3}' + DP), re.compile(r'개선 ?기간 ?부여 ?\(? ?~ ?' + DP), re.compile(r'개선 ?기간[^.|]{0,40}[~∼] ?' + DP)]
CAUSE = [(r'감사(?:인의 ?감사)?의견이? ?(?:은|이|을)?[^.|]{0,40}?의견 ?거절|감사의견 ?(?:이 ?)?거절|의견 ?거절', '감사인의 의견거절'), (r'감사범위 ?제한으로 ?인한 ?한정', '감사 범위 제한에 따른 한정 의견'), (r'횡령|배임', '횡령이나 배임'), (r'자본 ?잠식', '자본잠식'), (r'회생 ?절차', '회생절차'), (r'공시[^.|]{0,20}벌점|불성실 ?공시|공시 ?규정 ?위반', '공시 규정 위반'), (r'매출액[^.|]{0,24}(?:미달|미만)', '기준에 못 미친 매출'), (r'시가총액[^.|]{0,24}(?:미달|미만)', '기준에 못 미친 시가총액')]
def improve(L, no, st, asof, extra):
    """보고서와 거래소 안내에 적힌, 지금 받고 있는 개선기간의 끝. 여러 번 받았으면 가장 늦은 것"""
    best = None
    for src, nn in [(L, no)] + extra:
        for i, l in enumerate(src):
            if '개선' not in l: continue
            for r in IMP:
                for m in r.finditer(l):
                    e = iso([m[0], *m.groups()[:3]])
                    if e >= asof and (not best or e > best[0]): best = [e, nn, re.sub(r'\s+', ' ', l[max(0, m.start() - 130):m.end() + 60]).strip(), ' . '.join(z for z in src[max(0, i - 8):i] if ' | ' not in z and len(z) > 20)[-1100:] + ' . ' + l[max(0, m.start() - 1100):m.start()]]
    if not best or best[0] <= st[1] or int(best[0][:4]) > int(asof[:4]) + 2: return None
    # 까닭: 개선기간 바로 앞 글에서, '상장폐지 사유'나 '실질심사 사유' 문장에 적힌 것만
    S = re.split(r'(?<=다)\.|\||(?<=\.)\s', best[3])[::-1]; y = None
    for s in S:
        if '별도로' not in s and re.search(r'상장 ?폐지|상장 ?적격성|실질 ?심사|거래 ?정지|의견 ?거절', s) and (c := next((c for c in CAUSE if re.search(c[0], s)), None)) and re.search(r'인하여|인한|인해|사유|해당|따라|에 의|공시', s): y = [c[1], re.sub(r'\s+', ' ', s).strip()[:220]]; break
    if not y:   # 개선기간 글 앞에 까닭이 없으면(삼부토건, KC코트렐) 보고서의 '의견거절로 상장폐지 사유가 생겼다', '의견거절로 거래가 멈췄다'는 문장에서
        for l in L:
            for s in re.split(r'(?<=다)\.|\|', l):
                if re.search(r"의견 ?거절(?:이|로|을|에|'|\s|표명|[^.]{0,12})[^.]{0,90}(?:상장 ?폐지 ?사유|거래 ?정지|시장 ?조치)", s) and not re.search(r'해소|해제|예방|배임', s) and len(s) < 600: y = ['감사인의 의견거절', re.sub(r'\s+', ' ', s).strip()[:220]]; break
            if y: break
    return dict(e=best[0], no=best[1], q=best[2][:300], **({'y': y} if y else {}))
# ── 판결 ──
def verdict(x, name):
    """주문을 읽어 [갈래, 낸 쪽이 이 회사인가]. 갈래: back 거둬들임, out 각하, no 받아들이지 않음, part 일부만, yes 받아들임, keep 앞 판결 그대로(항소, 상고, 항고 기각), turn 앞 판결을 뒤집음, settle 화해나 조정, seize 채권 압류와 추심, xpay 서로 낸 소송에서 이 회사가 물어 줌, xget 거꾸로. 셋째는 이 회사가 물 돈(억, 이자 빼고). 모르면 None"""
    F = V.Form(V.split(x)[1]); who = F.any('원고(신청인)', '원고', '신청인', '원고(소제기ㆍ신청인)', '원고(소제기신청인)', '원고(소제기·신청인)'); w = F.any('판결결정내용', '판결ㆍ결정내용', '판결·결정내용', '결정ㆍ판결내용', '결정판결내용', '결정·판결내용', '주문'); c = re.split(r'\[ ?별지', w)[0]; s = re.sub(r'\s+', '', c)
    s = re.sub(r'(?:소송|신청|항소|조정|중재)(?:총)?비용(?:및조정비용)?.*?(?:부담한다|부담하라)', '', s); s = s.split('주문]')[-1]; t = sq(' '.join(x.split('\n')[:3])); n = re.sub(r'\W|주식회사', '', name); a = re.sub(r'\W|주식회사', '', re.split(r'피고|채무자|피신청인', who)[0]); mine = int(len(n) > 1 and (a.startswith(n) or a.startswith('원고' + n)))
    if not s: return None
    plain = re.sub(r'\W|주식회사', '', w); m = re.search(rf'피고{re.escape(n)}은?는?원고[^.]{{0,14}}?에게((?:\d+조)?(?:\d+억)?(?:\d+만)?\d*)원', plain) if len(n) > 1 else None; owe = None
    if m: q = re.fullmatch(r'(?:(\d+)조)?(?:(\d+)억)?(?:(\d+)만)?(\d*)', m[1]); owe = round((int(q[1] or 0) * 1e12 + int(q[2] or 0) * 1e8 + int(q[3] or 0) * 1e4 + int(q[4] or 0)) / 1e8, 3) or None
    if '압류한다' in s and '추심' in s: return ['seize', int(bool(re.search(rf'채권자(?:주식회사)?{re.escape(n)}', re.sub(r'\W|주식회사', '', w))) or mine)]
    if '합의금' in s and re.search('소취하|dismissal', s): return ['settle', mine]
    if re.search('화해권고|조정을갈음|조정에갈음', sq(x[:900]) + s) or re.search(r'지급한다|지급하되', s) and re.search(r'(?:청구|신청)를?을?(?:모두|각)?포기한다', s): return ['back', mine] if re.fullmatch(r'\D{0,3}\d?\.?원고들?은피고들?에대한이사건청구를각?포기한다\.?\d?\.?', s) else ['settle', mine]
    lose = re.search(r'(?:청구|신청|소|항소|상고|항고)[^.]{0,30}(?:기각|각하)', s); give = re.search(r'지급하라|취소한다|파기|허용하여야|허용하라|허용한다|정지한다|아니된다|안된다|금지한다|허가한다|선임한다|무효임을확인|무효로한다|확인한다|인도하라|이행하라|제출하라|추심할수|압류한다|인낙|상정하여야|인가한다', s); back = '취하' in s
    if '반소' in s:   # 서로 낸 소송: 누가 누구에게 물어 주라고 했는지까지만
        R0 = V.split(x)[1]; hd = next((sq(' '.join(r[1:])) for r in R0 if '원고' in sq(r[0])), '') + s; side = '원고' if mine else '피고' if n and re.search(rf'피고(?:\(반소원고\)|[:：]|\(반소원고,)?(?:㈜|주식회사|\(주\))?{re.escape(n)}', hd) or n and n not in a else ''
        g = re.search(r'(원고|피고)\(반소(?:피고|원고)[^)]*\)[은는][^.]{0,400}?에게[^.]{0,400}?지급하라', re.sub(r'(?<=\d)\.(?=\d)', '', s)); both = re.search(r'항소를모두기각', s)
        if both: return ['keep', mine]
        if not g or not side: return None
        return ['xpay' if g[1] == side else 'xget', mine]
    if re.search(r'(?:가압류|가처분)결정을?취소한다', s) and re.search('신청을(?:모두)?기각', s): return ['no', 0]
    if '나머지' in s and lose and re.search(r'하여야한다|인정하|인정되|일부인용', s): give = True
    if back and not lose and not give: k = 'back'
    elif re.search(r'(?:제?1심판결|원심|원심판결|원심결정|제1심결정)[^.]{0,60}(?:취소한다|취소하|파기)', s): k = 'turn'
    elif re.search(r'(?:항소|상고|재?항고)(?:인)?(?:들)?(?:의)?[^.]{0,16}(?:를|을|장을)?(?:모두|전부)?(?:기각|각하)', s) and not give: k = 'keep'
    elif lose and give: k = 'part'
    elif give: k = 'yes'
    elif re.search('기각', s): k = 'no'
    elif re.search('각하', s): k = 'out'
    else: return None
    return [k, mine] + ([owe] if owe and k in ('yes', 'part') and not mine else [])
def main(src, dc, ev):
    s = open(H + '/../public/prokr.js', encoding='utf8').read(); P = json.JSONDecoder().raw_decode(s[s.index('{'):])[0]; j = P['cols'].index('rev'); st = json.load(open(H + '/../src/prostate.json', encoding='utf8'))['co']; by, _ = V.load(ev, dc); O = {}; n = collections.Counter(); asof = ''
    for c, v in P['co'].items():
        f = H + f'/../public/evx/{c}.js'
        if not os.path.exists(f): continue
        t = open(f, encoding='utf8').read(); X = json.JSONDecoder().raw_decode(t[t.index(']=') + 2:])[0]; asof = max(asof, X['d']); I = X['i']; o = {}; docs = None
        rv = [(v[7][P['Q'].index(f'2025Q{q}') - v[6]] or [None] * 9)[j] if 0 <= P['Q'].index(f'2025Q{q}') - v[6] < len(v[7]) else None for q in (1, 2, 3, 4)]; rv = sum(rv) if None not in rv else None
        if any(i['ty'] in ('stop', 'law') for i in I) or (st.get(c, {}).get('list') or [''])[0] == '개선기간': docs = V.docs(dc, c)
        if docs and (z := stops(I, docs, v[0], by.get(c, []), rv)): o['stop'] = z; n['멈춤'] += len(z)
        L9 = st.get(c, {}).get('list')
        if L9 and L9[0] == '개선기간' and not L9[3]:
            p = f'{src}/{c}.txt.gz'; L = gzip.open(p, 'rt', encoding='utf8', errors='replace').read().split('\n') if os.path.exists(p) else []; no = (re.search(r'rcpNo=(\d{14})', L[0]) or ['', ''])[1] if L else ''
            z = improve(L, no, L9, X['d'], [(d[2].split('\n'), k) for k, d in (docs or {}).items() if '개선기간' in sq(d[2]) and d[0] >= L9[1][:6]]); n['개선기간 중'] += 1
            if z: o['imp'] = z; n['끝 날짜'] += 1; n['까닭'] += 'y' in z
        W = {}
        for i in I:
            if i['ty'] == 'law' and i['t'].startswith('판결') and docs and docs.get(i['no'], ['', '', ''])[2]:
                n['판결 원문'] += 1; z = verdict(docs[i['no']][2], v[0])
                if z: W[i['no']] = z; n['판결 읽음'] += 1
        if W: o['law'] = W
        if o: O[c] = o
    json.dump({'asof': asof, 'co': O}, open(H + '/../src/nowbig.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print(len(O), '곳', dict(n), asof, os.path.getsize(H + '/../src/nowbig.json') // 1024, 'KB')
if __name__ == '__main__': main(*sys.argv[1:4])
