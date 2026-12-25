#!/usr/bin/env python3
"""보고서 글이 지난해와 어디가 달라졌나 (규칙만).

순서: 문장 나누기(붙은 문장, 번호, 표 빼기) → 숫자와 부르는 말을 지운 꼴로 똑같은 문장 빼기(자리가 옮겨도 같음)
 → 글자 세 개 묶음으로 닮은 짝 찾기(한 문장이 둘로 나뉘거나 합쳐진 것 포함) → 바뀐 낱말만 뽑기 → 종류와 차례 매기기.
여러 회사가 똑같이 쓰는 문장은 정형 문구로 보고 뺀다(df).
쓰는 법: python3 prodiff.py <회사 글 폴더 corpus/kr> <kr_textdiff.json 또는 -> <나올 폴더 public/txd>
"""
import collections, difflib, glob, gzip, json, math, os, re, sys

NO = r'(?:\(?\d{1,2}[.)](?!\d)|\([가-하]\)|[가-하][.)](?=\s)|[①-⑳]|[■□▶●○◆◇※•▷]|\(?\*\d*\)|주\s?\d*\)|[ⅠⅡⅢⅣⅤⅥ][.\s]|[-–])'
HEAD = re.compile(r'^\s*(?:' + NO + r'\s*)+')
END = r'(?<=[다요음임함됨])\.(?=[^\s.)\]]|\s|$)'
CUTS = re.compile(END + r'|(?<=[다요음임함됨다])\s+(?=' + NO + r')|(?<=[.\])다])(?=[①-⑳■□▶●○◆◇※▷])|(?<=[다음임함됨]\.)(?=\()|(?<=[가-힣])(?=보고기간말|당기말 현재)')
WHO = re.compile(r'당사와\s?그\s?종속기업|당사와\s?그\s?종속회사|연결실체|연결회사|연결기업|지배기업|지배회사|당사|회사|당행|당그룹')
NUM = re.compile(r'(?:제\s?)?[△▲(]?[+\-−]?\d[\d,.]*\)?\s?(?:%p|%|퍼센트|조|억|만|천|백만|천만)?\s?(?:달러|불|원|USD|KRW|기|년|월|일|분기|배|건|명|톤|대|개|호|세대)?')
sq = lambda s: re.sub(r'[\s·ㆍ,.\'"‘’“”()\[\]\-–:;/]', '', s)
mask = lambda s: sq(NUM.sub('', WHO.sub('회사', s)))


def sentences(text):
    out = []
    for line in (text or '').split('\n'):
        if ' | ' in line or line.startswith('|'): continue                       # 표는 해마다 바뀌는 숫자라 뺀다
        for s in CUTS.split(re.sub(r'\s+', ' ', line)):
            s = HEAD.sub('', s or '').strip(' .·-※*:')
            if 18 <= len(s) <= 600 and len(re.findall('[가-힣]', s)) >= 10 and (re.search(r'[다요음임함됨중]$|[다음]\)$', s) or len(s) >= 40): out.append(s)
    return out


grams = lambda k: {k[i:i + 3] for i in range(len(k) - 2)}
STOP = set('있습니다 있으며 있는 하고 하는 하여 및 또한 등 등의 등을 이러한 이에 따라 따른 위해 위한 통해 통한 대한 대해 관련 그리고 그러나 다만 특히 한편 이를 이는 것으로 것입니다 됩니다 합니다 하였습니다 되었습니다 있고 되고 더욱 보다 지속 지속적으로 지속적인 적극 매우 수 바 중 약 총 각 전 당 기준 경우 의 를 을 이 가 은 는 에 로 으로 와 과 도 현재 당기 전기 당기말 전기말 보고기간말 전년 금년 올해 작년 지난해 대비 동기 회사 기록 시현 감소 증가 감소하였습니다 증가하였습니다 상승 하락 개선 확대 강화 추진 예정 계획 전망 예상 수준 영향 요인 결과 기인 기인합니다 비해 전년도 백만원 말에 주요 주로 당사 당사는 연결실체 연결회사'.split())
JOSA = re.compile(r'(에서는|에게서|으로는|으로써|으로서|에서|에게|으로|까지|부터|보다|처럼|이나|이며|이고|이라|라는|와의|과의|에는|에도|만을|들이|들을|들의|의|를|을|이|가|은|는|에|로|와|과|도|만|나)$')
stem = lambda w: (lambda z: JOSA.sub('', z) if len(z) > 2 else z)(re.sub(r'^[^\w가-힣]+|[^\w가-힣%]+$', '', w))
VERB = re.compile(r'(니다|하고|되고|하며|되며|으며|이며|면서|하기|되기|하여|되어|하였|되었|있어|지만|었으|였으|하는|되는|했던|된|인한|였음|았음|었음|있음|없음|되지|하지|았지|었지)$')
words = lambda s: [w for w in (stem(x) for x in re.split(r'[\s,·ㆍ/()\[\]‘’“”"\']+', s)) if len(w) > 1 and w not in STOP and not VERB.search(w)]
TOPIC = [('소송·제재', r'소송|제재|과징금|제소|(?<!무역)(?<!무역 )(?<!국제적 )(?<!국제 )분쟁|영업정지|리콜|벌금'), ('고객·계약', r'고객사|거래처|수주|공급계약|계약을|납품|발주'), ('투자·생산', r'증설|신설|준공|착공|공장|양산|가동률|설비투자|CAPEX|캐파|생산능력|(생산|제조|조립) ?라인'),
         ('사고팔기', r'인수(?!인)|합병|매각|분할|지분을? 취득|철수|청산|중단사업|사업을 중단'), ('새 제품·기술', r'신제품|출시|개발|임상|허가|승인|특허|신약|차세대|AI|HBM'), ('규제', r'규제|법령|인증'), ('자금·위험', r'차입|유동성|만기|자본잠식|계속기업|손상|환율|유상증자|전환사채|충당'), ('시장·경쟁', r'경쟁|점유율|시장|수요|공급과잉|관세|원재료')]
topic = lambda s: next((t for t, r in TOPIC if re.search(r, s)), '')
REFER = re.compile(r'참고하시기|참고 부탁|의견서를 제출|참조하|참조$|참고$|다음과 같습니다|아래와 같습니다|예측정보|주의사항|작성\s?시점|유의하시기|면밀히 검토|주석\s?\d+')
ACCT = re.compile(r'기업회계기준|공정가치|회수가능|현금창출단위|추정치|할인율\s?(가정|추정|산정)|기대신용손실|민감도|위험회피회계|신용위험|유동성위험|외화위험|환위험에|환산|비교정보|회계정책|재무제표를? 작성|전환가격|행사청구|변동이익|상계권리|지배력을 (획득|상실|갖)|영구현금흐름|가중평균하여 산출|당초의 시가|시행령 제|공급자금융약정|미이행계약|기준서 제|최대\s?노출')
FIN = re.compile(r'^(매출|영업|당기|순이익|순손실|자산|부채|자본|유동|비유동|현금|투자활동|재무활동|영업활동|법인세|이익|손실|금융|기타|총액|총계|잉여|차입금|비율|전환|흑자|적자|실적|시현|기준|연결|별도|유입|유출|순유|합계|잔액|수익|비용|원가|판매비|관리비|증감|주식발행|미처분|이자|계정|과목|구성)')
NONE = re.compile(r'(사항|사건|자산|담보|사업|내역|거래)[은는이가]? ?없(습니다|음)|제외한 금액|기준으로 작성')
NEG = re.compile(r'않|없|못|중단|취소|철회|종료|해지'); DONE = re.compile(r'(완료|준공|출시|취득|체결|개시|시작|인수|매각)(하였|했|되었|됐)'); PLAN = re.compile(r'예정|계획|목표|추진')


def diff(old, new, df=None, ncap=(False, False), rare=None):
    """old, new: 문장 목록. 돌려주는 것: [종류, 앞 문장, 뒤 문장, 바뀐 낱말, 주제, 값] 과 셈"""
    df = df or {}; mo, mn = [mask(s) for s in old], [mask(s) for s in new]; n = collections.Counter()
    co, cn = collections.defaultdict(list), collections.defaultdict(list)
    for i, k in enumerate(mo): co[k].append(i)
    for j, k in enumerate(mn): cn[k].append(j)
    uo, un = set(), set(); last = [0, 0]
    for k in co:                                                                  # 1. 똑같은 꼴 (자리를 안 봄: 옮긴 문장도 같은 문장)
        if k in cn:
            uo |= set(co[k]); un |= set(cn[k]); a, b = old[co[k][0]], new[cn[k][0]]; last = [max(last[0], co[k][-1]), max(last[1], cn[k][-1])]
            n['숫자만' if NUM.findall(a) != NUM.findall(b) else '같음'] += 1
    O, N = [i for i in range(len(old)) if i not in uo], [j for j in range(len(new)) if j not in un]; go, gn = {i: grams(mo[i]) for i in O}, {j: grams(mn[j]) for j in N}
    to, tn = ' '.join(map(sq, old)), ' '.join(map(sq, new)); fresh = lambda w, t: sq(w) not in t; idf = lambda w: min(rare.get(w, 7.2), 7.2) if rare else 3.0
    whole_o, whole_n = set().union(*map(grams, mo)) if mo else set(), set().union(*map(grams, mn)) if mn else set()
    idx = collections.defaultdict(list)
    for i in O:
        for g in go[i]: idx[g].append(i)
    cand = []
    for j in N:
        c = collections.Counter(i for g in gn[j] for i in idx.get(g, ()))
        for i, h in c.most_common(6):
            d = 2 * h / max(1, len(go[i]) + len(gn[j])); inc = h / max(1, min(len(go[i]), len(gn[j])))
            cand.append((d + .02 * (1 - abs(i / max(1, len(old)) - j / max(1, len(new)))), i, j, d, inc))
    cand.sort(reverse=True); po, pn = {}, {}
    for _, i, j, d, inc in cand:                                                  # 2. 닮은 짝
        if d >= .5 and i not in po and j not in pn: po[i] = j; pn[j] = i
    out = []; near = lambda g, w: len(g & w) / max(1, len(g))

    def dull(t, w):                                                               # 뜻이 적은 문장: 다른 데를 보라는 말, 회계 정형 문구, 결과 숫자만 옮긴 문장
        if REFER.search(t) and len(t) < 160 or re.search(r'해당 ?사항이? ?없|현재는? 없음$', t) and len(t) < 90: return '정형'
        if ACCT.search(t) and not re.search(r'손상차손|손상검사|영업손실|체결|소송|계약을', t): return '정형'
        return '결과 숫자만' if len(NUM.findall(t)) >= 2 and sum(not FIN.search(x) for x in w) < 2 and not re.search('인하여|인해|때문|기인|따른|따라|영향', t) else ''

    def add(kind, a, b, ws, extra=0):
        if (z := dull(b or a, [x[1:] for x in ws])): n[z] += 1; return
        t = b or a; extra -= 1.2 * bool(NONE.search(t))   # 없다는 말은 아래로
        w = sorted(ws, key=lambda x: -idf(x[1:])); v = sum(max(0, idf(x[1:]) - 2.2) for x in w[:3]) / 4 + extra; tp = topic(' '.join(x[1:] for x in ws)) or topic(t)   # 드문 낱말(제품, 상대, 지역 이름)이 바뀐 문장이 위로
        v += {'소송·제재': 1.2, '고객·계약': 1.0, '투자·생산': .9, '사고팔기': 1.1, '새 제품·기술': .6, '규제': .2, '자금·위험': .4, '시장·경쟁': .1}.get(tp, 0); out.append([kind, a, b, w[:5], tp, round(v, 2)])
    for i, j in po.items():
        a, b = old[i], new[j]; wa, wb = words(NUM.sub(' ', a)), words(NUM.sub(' ', b)); ga, gb = sq(a), sq(b)
        plus = [w for w in dict.fromkeys(wb) if sq(w) not in ga]; minus = [w for w in dict.fromkeys(wa) if sq(w) not in gb]
        plus, minus = [w for w in plus if fresh(w, to) or (rare and idf(w) >= 5.2)], [w for w in minus if fresh(w, tn) or (rare and idf(w) >= 5.2)]   # 글 전체에 처음 나온 말, 아주 없어진 말만
        neg = bool(NEG.search(a)) != bool(NEG.search(b)); done = bool(PLAN.search(a)) and not DONE.search(a) and bool(DONE.search(b))
        low = len(plus) + len(minus) < (1 if neg or done else 2)
        if low:                                                                   # 글 어딘가에는 있던 말이지만 이 문장에서는 여럿이 바뀐 것: 아래에 둔다
            plus, minus = [w for w in dict.fromkeys(wb) if sq(w) not in ga], [w for w in dict.fromkeys(wa) if sq(w) not in gb]
            if len(plus) + len(minus) < 3: n['말투만'] += 1; continue
        if max(df.get(mo[i], 0), df.get(mn[j], 0)) >= 4: n['정형'] += 1; continue
        add('chg', a, b, [('+' + w) for w in plus[:4]] + [('-' + w) for w in minus[:3]], (.8 if neg else 0) + (.8 if done else 0) - (1.2 if low else 0))
    for j in N:                                                                   # 3. 새로 생긴 문장
        if j in pn: continue
        if near(gn[j], whole_o) >= .88: n['나뉘거나 합침'] += 1; continue
        if df.get(mn[j], 0) >= 3: n['정형'] += 1; continue
        if ncap[0] and j > last[1]: n['잘려서 모름'] += 1; continue
        w = [x for x in dict.fromkeys(words(NUM.sub(' ', new[j]))) if fresh(x, to)]
        low = len(w) < 2
        if low:
            w = list(dict.fromkeys(words(NUM.sub(' ', new[j]))))
            if near(gn[j], whole_o) >= .7 or len(w) < 3: n['말투만'] += 1; continue
        add('add', '', new[j], ['+' + x for x in w], -.9 if low else .3)
    for i in O:                                                                   # 4. 사라진 문장
        if i in po: continue
        if near(go[i], whole_n) >= .88: n['나뉘거나 합침'] += 1; continue
        if df.get(mo[i], 0) >= 3: n['정형'] += 1; continue
        if ncap[1] and i > last[0]: n['잘려서 모름'] += 1; continue
        w = [x for x in dict.fromkeys(words(NUM.sub(' ', old[i]))) if fresh(x, tn)]
        low = len(w) < 2
        if low:
            w = list(dict.fromkeys(words(NUM.sub(' ', old[i]))))
            if near(go[i], whole_n) >= .7 or len(w) < 3: n['말투만'] += 1; continue
        add('cut', old[i], '', ['-' + x for x in w], -1.2 if low else 0)
    out.sort(key=lambda r: -r[5]); told = collections.Counter()
    for r in out:                                                                 # 같은 일을 되풀이한 문장은 아래로
        k = {r[0] + x[1:] for x in r[3]}; h = sum(told[x] > 0 for x in k)
        if k and h / len(k) >= .5: r[5] = round(r[5] - 1.2, 2)
        told.update(k)
    out.sort(key=lambda r: -r[5]); seen = set(); out = [r for r in out if (k := (mask(r[1]), mask(r[2]))) not in seen and not seen.add(k)]; n['남김'] = len(out); return out, n


def pair(f):
    d = json.load(gzip.open(f)); r = d['reports']; y = sorted(k for k in r if r[k].get('mdna'))[-2:]
    if len(y) < 2 or int(y[1]) - int(y[0]) != 1: return None
    a, b = r[y[0]], r[y[1]]; return d['code'], a, b, sentences(a['mdna']), sentences(b['mdna']), (len(a['mdna']) > 14300, len(b['mdna']) > 14300)


def build(src, biz, dst):
    os.makedirs(dst, exist_ok=True); P = [p for f in sorted(glob.glob(src + '/*.json.gz')) for p in [pair(f)] if p]; df = collections.Counter()
    for _, _, _, o, n, _ in P: df.update({mask(s) for s in o} | {mask(s) for s in n})
    wf = collections.Counter(); [wf.update({w for s in n for w in words(NUM.sub(' ', s))}) for _, _, _, _, n, _ in P]; rare = {w: math.log(len(P) / k) for w, k in wf.items() if k > 1}
    B = json.load(open(biz))['co'] if biz != '-' else {}; tot = collections.Counter(); size = k = 0; keep = {}
    for c, a, b, o, n, cap in P:
        if len(o) < 5 or len(n) < 5: tot['글이 짧아 뺌'] += 1; continue
        L, st = diff(o, n, df, cap, rare); tot += st; keep[c] = dict(d=[a['d'], b['d']], r=[a['r'], b['r']], n=[len(o), len(n)], L=L[:30], m=len(L), same=st['같음'], num=st['숫자만'])
    for c, v in keep.items():
        s = f'(window.PROTXD=window.PROTXD||{{}})["{c}"]=' + json.dumps(v, ensure_ascii=False, separators=(',', ':')); size += len(s.encode()); open(f'{dst}/{c}.js', 'w').write(s)
    print('회사', len(keep), dict(tot), f'{size / 1e6:.1f}MB'); return keep


if __name__ == '__main__': build(*sys.argv[1:4])
