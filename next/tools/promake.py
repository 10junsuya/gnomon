#!/usr/bin/env python3
"""사업보고서 '3. 원재료 및 생산설비'에서 생산능력, 생산실적, 가동률, 가동시간을 규칙으로 읽어요 (AI 없음).
쓰기: python3 promake.py <보고서 폴더> <나갈 파일.json.gz>
한 줄 = {t 이름(부문 > 품목 > 공장), m 무엇, v 해마다 값(최근부터), y 해 이름, u 단위, ok}. m: cap 능력, out 실적, rate 가동률, hp 가동 가능 시간, ha 실제 가동 시간
ok: 2 = 실적 ÷ 능력(또는 시간)이 적힌 가동률과 맞음, 1 = 합계 줄과 맞음, 0 = 견줄 것이 없음"""
import collections, gzip, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prochk
MET = [('rate', re.compile(r'가 ?동 ?[률율]|조업[률율]|이용[률율]|^Utiliz', re.I)), ('hp', re.compile(r'(?:가동 ?가능|가능|총 ?가동|표준|기준|계획).{0,8}(?:시간|일수)|가동 ?가능 ?(?:분|시간)|생산 ?가능 ?(?:시간|일수)')), ('ha', re.compile(r'(?:실제|실) ?(?:가동|생산|작업|조업|투입)? ?(?:시간|일수)|^생산 ?일수|^가동 ?(?:시간|일수)$')), ('cap', re.compile(r'생산 ?능 ?력|가능 ?생산 ?량|가능 ?수량|최대 ?생산 ?(?:량|수량|능력)|목표 ?생산|생산 ?가능 ?(?:량|수량|대수)|CAPA|생산 ?규모', re.I)), ('out', re.compile(r'생산 ?실 ?적|생산 ?량|생산 ?대수|생산 ?수량|실제 ?생산 ?(?:량|수량)|^실적$|생산 ?금액'))]
BAD = re.compile(r'해당 ?월|장부|상각|취득|소유|투자|자산|면적|단가|매입|인원|재고|시간당|1일|일일|하루|월 ?평균|일 ?평균|스펙|규격|매출|판매|수주')
FACT = re.compile(r'^구축물|비품$|차량 ?운반구|건설 ?중인|자산$|^대체$|^처분|투입 ?공수|가동 ?월수|월 ?평균|목표 ?시간|^대수$|평균 ?(?:작업|가동|근무|설비|생산)|작업 ?인원|설비 ?대수|부하율|재 ?고|^기초|^기말|작업 ?(?:시간|일수)|가동 ?일수|근무 ?일수|^건 ?물$|^기계 ?장치$|^토 ?지$|년차|수율|효율|불량|증감|시간당|^일 ?생산|^월 ?생산|1일|일일|^판매|판매 ?(?:량|실적|수량|금액|액|현황|대수|단가)$|출하|^주\d?\)|산출|공수|^1대|작업대|제품 ?사양')
SUM = re.compile(r'^[\[<(]?(?:총|소|합|누|중)? ?계[\])>]?$|^합 ?계|^총 ?합|^총 ?계|^소 ?계|합계$|소계$|^평 ?균$'); YR = re.compile(r'20\d\d|(?:^|\D)\d{2}년|제? ?\d+ ?\(?(?:당|전|전전)?\)? ?기|당 ?기|전 ?기|전전기|당해|당 ?사업|연간|누적')
UNIT = re.compile(r'단 ?위\s*[:;]?\s*([^)|\]]*)'); n_ = lambda s: re.sub(r'\s+', ' ', s).strip()
def val(s):
    s = s.replace(' ', ''); m = re.fullmatch(r'(?:약)?(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)(%|시간|톤|천톤|대|개|천개|백만원|억원|Hr|H|일)?(?:\(.{0,6}\))?', s); return float(m[1].replace(',', '')) if m and re.search(r'\d', s) else None
EMP = lambda s: s.strip() in ('-', '', '－', '–', '―', 'N/A', '해당없음', '해당사항없음', '해당사항 없음')
def met(s):
    for k, rx in MET:
        if rx.search(s): return k
def when(h):
    m = re.search(r'20\d\d', h)
    if m: return int(m[0])
    m = re.search(r'(?:^|\D)(\d\d)년', h)
    if m: return 2000 + int(m[1])
    m = re.search(r'(\d+) ?\(?(?:당|전|전전)?\)? ?기', h)
    if m: return int(m[1])
    return 3 if re.search(r'당', h) else 1 if '전전' in h else 2 if '전' in h else None
def heads(R):
    k = 0
    while k < min(len(R), 3) and not any(val(c) is not None and not re.fullmatch(r'20\d\d', c.strip()) for c in R[k]) and (k == 0 or not any(met(c) and not YR.search(c) for c in R[k][:3]) or len(R[k]) > 2 and all(met(c) or re.search(r'수 ?량|금 ?액|비율', c) for c in R[k])): 
        if k and not all(YR.search(c) or met(c) or re.search(r'수 ?량|금 ?액|비 ?율|증감|구 ?분|품 ?목|부문', c) for c in R[k] if c.strip()): break
        k += 1
    if not k: return None, 0
    h = [n_(c) for c in R[0]]
    if k >= 2:
        s = [n_(c) for c in R[1]]
        if len(s) == len(h): h = [a if a == b else a + ' ' + b for a, b in zip(h, s)]
        else:
            y = [i for i, c in enumerate(h) if YR.search(c) or met(c)]
            if y and y == list(range(y[0], y[0] + len(y))) and len(s) % len(y) == 0: q = len(s) // len(y); h = h[:y[0]] + [h[y[a // q]] + ' ' + s[a] for a in range(len(s))] + h[y[-1] + 1:]
            else: return None, 0
    return h, min(k, 2)
MK = re.compile(r'(?:\(?(?:\d{1,2}|[가-하])\)|[①-⑳]|(?:\d|[가-하A-Z])\.|[\[<【■□◆○●ㆍ▶-]|^)\s*(?:\([^)]{0,14}\)|[^.|()]){0,24}?(?=생산 ?능력|생산 ?실적|가동 ?[률율]|가동 ?시간|생산 ?량)')
def title(pre, last):
    """이 표가 무엇을 적은 것인지: 바로 앞 제목. 앞 표 뒤에 제목이 없으면 앞 표와 같은 것"""
    for l in reversed(pre[-8:]):
        if re.search(r'가격 ?변동|원재료|매입|주요 ?자재', l) and not re.search(r'능력|실적|가동', l): return 'x'
        if re.search(r'설비.{0,6}(?:현황|에 ?관한|투자)|유형 ?자산|자산 ?항목|영업용|시설.{0,4}현황', l) and not re.search(r'능력|실적|가동', l[-60:]): return 'x'
        c = None
        for m in MK.finditer(l): c = m
        if not c: continue
        t = l[c.end():c.end() + 24]; t = re.split(r'산출 ?근거|\. |:|습니다|은 |는 ', t)[0]; F = [k for k, rx in MET if rx.search(t)]
        if len(F) == 1: return F[0]
        if set(F) == {'out', 'rate'}: return 'out'
        if F: return None
    return last
def pick(u, s):   # "천개, 백만원" 가운데 이 값의 단위
    P = [p.strip() for p in re.split(r',(?!\s*\d)|(?<![A-Z(])/(?!\s*(?:일|년|월|年|日|day|month|year|Hr|시간|hr)\b)| 및 ', u) if p.strip()]; won = [p for p in P if re.search(r'원$', p)]
    if s == '금액': return won[0] if won else ''
    if won and len(P) == 1 and s == '수량': return ''   # 수량인데 단위는 금액만 적힘
    P = [p for p in P if p not in won and p not in ('%', '시간', '일', '명')] if won and len(P) > 1 or len(P) > 1 else P
    return P[0] if len(P) == 1 else ', '.join(P)
SITEH = re.compile(r'^(?:사업소|사업장|공 ?장|소 ?재 ?지|생산 ?지|지 ?역|장 ?소|생산 ?공장|생산 ?거점)(?: ?명)?$')
PLACE = re.compile(r'공장|본사|본점|사업장|사업소|국 ?내|해 ?외|법인|지점|지사|빌딩|본부|센타|공단|공사$|GmbH|Sp\.|연구소|센터|단지|캠퍼스|㈜|\(주\)|Ltd|Inc|LLC|Co\.|소재|[가-힣]{2,}(?:시|군|도|구|읍|면|동)$|서울|부산|대구|인천|광주|대전|울산|세종|경기|강원|충북|충남|충청|전북|전남|전라|경북|경남|경상|제주|수원|성남|용인|안산|안양|안성|평택|화성|시흥|군포|부천|파주|김포|이천|여주|오산|의왕|양주|포천|구미|김천|포항|경주|경산|영천|칠곡|왜관|상주|안동|창원|마산|진해|김해|양산|함안|창녕|사천|진주|거제|통영|밀양|천안|아산|당진|서산|예산|공주|논산|보령|홍성|청주|충주|진천|음성|제천|증평|오창|오송|옥천|영동|괴산|전주|군산|익산|완주|김제|정읍|남원|고창|여수|순천|광양|목포|영암|나주|장성|담양|함평|화순|원주|춘천|강릉|동해|횡성|남양|시화|풍세|광혜원|청양|부여|태안|금산|영월|단양|삼척|고성|하동|산청|거창|합천|의령|고령|성주|의성|영주|문경|예천|무안|해남|완도|고흥|보성|곡성|부안|연천|가평|양평|철원|홍천|속초|정선|평창|태백|보은|서천|반월|남동|송도|판교|기흥|동탄|향남|온산|온양|중국|미국|베트남|인도|태국|일본|멕시코|브라질|폴란드|헝가리|체코|슬로바키아|튀르키예|터키|러시아|독일|영국|프랑스|이태리|이탈리아|스페인|말레이시아|필리핀|싱가포르|대만|캄보디아|미얀마|방글라데시|스리랑카|우즈벡|칠레|캐나다|호주|상해|상하이|북경|베이징|천진|톈진|청도|칭다오|연태|옌타이|위해|웨이하이|소주|쑤저우|남경|난징|무석|우시|심양|대련|광저우|동관|둥관|혜주|하노이|호치민|하이퐁|박닌|첸나이|텍사스|조지아|앨라배마|오하이오|테네시|미시간')
def table(R, pre, unit, last=None):
    h, k = heads(R)
    if not h or len(h) < 2 or k >= len(R) or BAD.search(' '.join(h)): return []
    if any(len(set(re.findall(r'제? ?(\d+) ?기', c))) > 1 or len(set(re.findall(r'20\d\d', re.sub(r'\(.*?\)', '', c)))) > 1 and not re.search('~|-', c) for c in h): return []   # 해가 겹친 머리
    if prochk.SITE.search(' '.join(h) + ' ' + ' '.join(pre[-2:])[-60:]): return []   # 공사 실적은 생산이 아님
    W = len(h); vc = [i for i, c in enumerate(h) if YR.search(c) or met(c) and not re.search(r'부문|사업소', c) or re.fullmatch(r'수 ?량|금 ?액', c)]
    if not vc: return []
    big = [r for r in R[k:] if len(r) == W + 1]
    if big and sum(any(met(c) for c in r[:vc[0] + 1]) for r in big) >= 1 and max(map(len, R[k:])) == W + 1: h = h[:vc[0]] + ['구분'] + h[vc[0]:]; W += 1; vc = [i + 1 for i in vc]
    left = vc[0]; tail = W - 1 - vc[-1]; nv = len(vc)
    if vc != list(range(left, left + nv)): return []
    # 이 표가 무엇을 적은 것인지: 바로 앞 제목
    P = title(pre, last)
    if P == 'x' and not any(met(c) for r in [h] + R[:4] for c in r): return []
    P = None if P == 'x' else P; pm = (None, 0)
    out, prev, tot = [], [''] * left, []; site = left - 1 if left > 1 and SITEH.match(h[left - 1]) else None; seen = {n_(r[site]) for r in R[k:] if site is not None and len(r) == W}
    for x, r in enumerate(R[k:]):
        r = [n_(c) for c in r]
        if len(r) > W or len(r) < 2: continue
        mt = next((met(c) for c in r[:left + 1] if met(c) and val(c) is None and len(c) < 25), None)
        # 가동률 줄은 수량/금액이 한 칸으로 합쳐지기도 해요
        per = list(dict.fromkeys(re.sub(r' ?(?:수 ?량|금 ?액)$', '', h[i]) for i in vc)); cols = vc; sp = nv
        def tailn(z): return all(val(c) is not None or EMP(c) for c in r[len(r) - z - tail:len(r) - tail])
        if mt == 'rate' and len(per) < nv and len(r) - tail >= len(per) and not (len(r) - tail >= nv and tailn(nv)): sp = len(per); cols = None
        nl = len(r) - sp - tail
        if nl < 0 or nl > left or not tailn(sp): continue
        if mt: pm = (mt, left - nl + next(i for i, c in enumerate(r[:left + 1]) if met(c) and val(c) is None and len(c) < 25))
        elif pm[0] and pm[1] < left - nl: mt = pm[0]   # 위아래로 합쳐진 '가동률' 칸
        elif nl: pm = (None, 0)
        lab = r[:nl]; vals = r[nl:nl + sp]
        if any(val(c) is not None for c in lab) and not any(re.search(r'\D', c) for c in lab): continue
        isum = any(SUM.search(c.replace(' ', '')) for c in lab); full = prev[:left - nl] + lab
        if site is not None and nl == 1 < left and prev[site] and lab[-1] not in seen and PLACE.search(prev[site].replace(' ', '')) and not PLACE.search(lab[-1].replace(' ', '')) and not met(lab[-1]) and not isum: full = prev[:left - nl - 1] + lab + [prev[site]]   # 공장 칸이 위와 합쳐진 줄: 적힌 것은 공장이 아니라 품목
        full = [prev[j] if j < len(prev) and re.fullmatch(r'[″"〃〞”]+|상동', c) else c for j, c in enumerate(full)]
        if not isum: prev = full
        elif not any(c for c in lab if c): continue
        if any(FACT.search(c) or re.fullmatch(r'\(?(?:명|인|인원|시간|일|일수|HR|Hr|hr|라인)\)?', c) for c in lab): continue
        name = [c for c in dict.fromkeys(full if not isum else lab) if c and not EMP(c) and not met(c) and val(c) is None and not SUM.search(c.replace(' ', '')) and not re.fullmatch(r'수 ?량|금 ?액|(?:수량|금액)?\(.*\)', c)]
        cells = [(h[i], v) for i, v in zip(cols, vals)] if cols else list(zip(per, vals)); G = collections.defaultdict(list)
        clear = not any(met(c) and re.search(r'\d|[×*]', c) for c in r[:left + 1])
        one = len({met(re.sub(YR, '', hh)) for hh, _ in cells} - {None}) < 2   # 머리가 능력과 실적을 가르지 않으면 줄에 적힌 이름이 먼저
        for hh, v in cells:
            if re.search(r'^일 ?생산|^월 ?생산|\(일\)|\(월\)|일 ?최대', hh): continue
            m = (mt if mt and one and clear else None) or met(re.sub(YR, '', hh)) or mt or P
            if m in ('cap', 'out') and re.search(r'(?:시간|일|%)$', v.strip()): continue
            if not m or re.search(r'증감|비율$', hh) and m != 'rate': continue
            s = '금액' if re.search(r'금 ?액', hh) else ''
            G[m, s].append((when(hh), hh, None if EMP(v) else val(v), v))
        uu = next((re.search(r'\(([^)]{1,14})\)', c)[1] for c in r[:left + 1] if met(c) and re.search(r'\([^)]{1,14}\)', c)), '') or unit
        for (m, s), a in G.items():
            if m == 'rate' and any(v and v > 400 for _, _, v, _ in a): continue
            if len(a) > 1 and all(w is not None for w, *_ in a): a = sorted(a, key=lambda z: -z[0])
            if len(a) > 1 and not all(YR.search(hh) for _, hh, *_ in a): a = [next((z for z in a if re.search(r'연|총|누적', z[1])), a[0])]
            if all(v is None for _, _, v, _ in a): continue
            if m == 'rate' and any(re.search(r'^(?:실제|총)? ?(?:가동|조업) ?(?:일수?|시간)$', c) for c in r[:left + 1]): continue
            if m == 'rate' and a[0][2] and '%' not in a[0][3]:   # 능력 | 실적 | 비율 줄에서 실적을 비율로 읽은 것
                N = [q for q in (val(c) for c in r) if q]; v = a[0][2]; g = N.index(v) if v in N else 0; t = next((q for u in N[:g] for q in N[g + 1:] if u > 10 and q > 5 and abs(q - v / u * 100) < .06), None)   # 차례도 맞아야
                if t: a = [(a[0][0], a[0][1], t, '')]
            w = [v for _, _, v, _ in a if v]
            if len(w) > 1 and m != 'rate' and any(600 < max(p, q) / min(p, q) < 1500 for p, q in zip(w, w[1:])): continue   # 자릿수를 잘못 적은 줄
            out.append({'t': name, 'm': m, 's': s, 'v': [v for _, _, v, _ in a][:4], 'y': [n_(re.sub(r'(?:수 ?량|금 ?액)$', '', hh)) for _, hh, _, _ in a][:4], 'u': '%' if m == 'rate' else pick(uu, s or ('수량' if any('금액' in c.replace(' ', '') for c in h) else '')), 'l': k + x, 'sum': isum})
    # 합계 줄과 견주기
    for key in {(z['m'], z['s']) for z in out}:
        Z = [z for z in out if (z['m'], z['s']) == key]; run = []; al = []
        for z in Z:
            if z['sum']:
                for S in (run, al):
                    if len(S) > 1 and z['v'][0] and key[0] != 'rate' and abs(sum(y['v'][0] or 0 for y in S) - z['v'][0]) <= max(2, z['v'][0] * .001):
                        for y in S + [z]: y['ok'] = 1
                run = []
            else: run.append(z); al.append(z)
    return out
key = lambda z: re.sub(r'\W|공장|사업장|사업소|사업부문?|부문', '', ''.join(z['t'])).lower()
def link(A):
    """실적 ÷ 능력, 실제 ÷ 가능 시간이 적힌 가동률과 맞는지"""
    for z in A: z.setdefault('ok', 0)
    by = collections.defaultdict(lambda: collections.defaultdict(list))
    for z in A: by[key(z)][z['m']].append(z)
    n = 0
    for k, M in by.items():
        for r in M['rate']:
            for a, b in (('out', 'cap'), ('ha', 'hp')):
                for o in M[a]:
                    for c in M[b]:
                        if o['v'][0] and c['v'][0] and r['v'][0] and abs(o['v'][0] / c['v'][0] * 100 - r['v'][0]) <= .6: r['ok'] = o['ok'] = c['ok'] = 2
    # 이름을 다르게 적은 표끼리: 가동률과 맞아떨어지는 짝이 하나뿐일 때만
    return A
def read(text):
    L = text.split('\n'); out = []; i = 0; pre = []; unit = ''; last = None; ent = ''
    while i < len(L):
        if '|' not in L[i]:
            m = UNIT.search(L[i]); unit = m[1].strip() if m else unit if len(L[i]) < 5 else ''; pre.append(n_(L[i])); i += 1; continue
        j = i
        while j < len(L) and '|' in L[j]: j += 1
        a = i
        while a < j and re.search(r'기준일|단 ?위\s*[:;]', L[a]) and not any(met(c) and not UNIT.search(c) for c in L[a].split('|')): m = UNIT.search(L[a]); unit = m[1].strip() if m else unit; a += 1
        R = [[c.strip() for c in l.split('|')] for l in L[a:j]]
        if len(R) >= 2:
            P = title(pre, last); e = prochk.caption(L, i, a)[0]; ent = e or ent   # 회사나 사업 이름 제목은 다음 이름이 나올 때까지
            for z in table(R, pre, unit, last): z['l'] += a; z['tb'] = i; z['ent'] = ent; out.append(z)
            last = P; pre = []
            if re.search(r'단위', L[i]): unit = ''
        i = j
    return link(out), L
def main(src, dst):
    O = {}; n = collections.Counter()
    for f in sorted(os.listdir(src)):
        x = json.load(gzip.open(os.path.join(src, f), 'rt', encoding='utf-8')); ys = [k for k, r in x['reports'].items() if r.get('biz')]
        if not ys: continue
        y = max(ys); a = []
        for t, s in x['reports'][y]['biz'].items():
            if not t.startswith('3.'): continue
            r, L = read(s)
            for z in r:
                w = when(z['y'][0]) if z['y'] else None
                if w and w > 1900 and w < int(y[:4]): n['지난해 줄'] += 1; continue
                z['q'] = L[z['l']][:300]; a.append(z)
        if a: O[f[:6]] = {'name': x['name'], 'year': y, 'no': x['reports'][y].get('no'), 'p': a}
        TB = collections.defaultdict(list)
        for z in a:
            if z['m'] in ('cap', 'out'): TB[z['tb'], z['m'], z['s']].append(z)
        cv = prochk.cover([(k, None if z['sum'] else z['v'][0], None) for k, Z in TB.items() for z in Z] + [(k, None, Z[-1]['v'][0]) for k, Z in TB.items() if Z[-1]['sum'] and sum(z['sum'] for z in Z) == 1])   # 합계 줄이 하나뿐이고 맨 끝일 때만
        for z in a: z['cv'], z['cs'] = cv.get((z['tb'], z['m'], z['s']), (None, 'na'))
        for p, w in cv.values(): n['표 ' + w] += 1
        n['회사'] += bool(a); n['줄'] += len(a)
        for m, w in (('cap', '능력'), ('out', '실적'), ('rate', '가동률'), ('hp', '가능 시간')): n[w] += sum(z['m'] == m for z in a); n['회사 ' + w] += any(z['m'] == m for z in a)
        for k in (0, 1, 2): n[f'검산{k}'] += sum(z['ok'] == k for z in a); n[f'회사 검산{k}'] += any(z['ok'] == k for z in a)
    json.dump(O, gzip.open(dst, 'wt', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); print(dict(n))
if __name__ == '__main__': main(*sys.argv[1:3])
