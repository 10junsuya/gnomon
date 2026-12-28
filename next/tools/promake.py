#!/usr/bin/env python3
"""사업보고서 '3. 원재료 및 생산설비'에서 생산능력, 생산실적, 가동률, 가동시간을 규칙으로 읽어요 (AI 없음).
쓰기: python3 promake.py <보고서 폴더> <나갈 파일.json.gz>
한 줄 = {t 이름(부문 > 품목 > 공장), m 무엇, v 해마다 값(최근부터), y 해 이름, u 단위, ok}. m: cap 능력, out 실적, rate 가동률, hp 가동 가능 시간, ha 실제 가동 시간
ok: 2 = 실적 ÷ 능력(또는 시간)이 적힌 가동률과 맞음, 1 = 합계 줄과 맞음, 0 = 견줄 것이 없음"""
import collections, gzip, itertools, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prochk, proscope
MET = [('rate', re.compile(r'가 ?동 ?[률율]|조업[률율]|이용[률율]|^Utiliz', re.I)), ('hp', re.compile(r'^누적 ?가동 ?시간$|(?:가동 ?가능|가능|총 ?가동|표준|기준|계획).{0,8}(?:시간|일수)|가동 ?가능 ?(?:분|시간)|생산 ?가능 ?(?:시간|일수)')), ('ha', re.compile(r'(?:실제|실) ?(?:가동|생산|작업|조업|투입)? ?(?:시간|일수)|^생산 ?일수|^가동 ?(?:시간|일수)$')), ('cap', re.compile(r'생산 ?능 ?력|가능 ?생산 ?량|가능 ?수량|최대 ?생산 ?(?:량|수량|능력)|(?:생산|가동) ?가능 ?물량|가동 ?가능 ?수량|목표 ?생산|생산 ?가능 ?(?:량|수량|대수)|CAPA(?!CITOR)|생산 ?규모', re.I)), ('out', re.compile(r'생산 ?실 ?적|실 ?생산(?! ?(?:능력|가능))|생산 ?량|생산 ?대수|생산 ?수량|실제 ?(?:생산|가동) ?(?:량|수량|물량)|^실적$|생산 ?금액'))]
BAD = re.compile(r'해당 ?월|장부|상각|취득|소유|투자|자산|면적|단가|매입|인원|재고|시간당|1일|일일|하루|월 ?평균|일 ?평균|스펙|규격|매출|판매|수주')
FACT = re.compile(r'횟수$|사육 ?관리 ?수$|평균 ?대수|\d시간 ?/ ?월|조업 ?능력|라인 ?수(?:\(.*\))?$|보유 ?대수|(?:가동|조업) ?가능 ?일|실제 ?(?:가동|조업) ?일|^구축물|비품$|차량 ?운반구|건설 ?중인|자산$|^대체$|^처분|투입 ?공수|가동 ?월수|월 ?평균|목표 ?시간|^대수$|평균 ?(?:작업|가동|근무|설비|생산)(?! ?[률율])|작업 ?인원|설비 ?대수|부하율|재 ?고|^기초(?! ?(?:화장|제품|소재|유분|무기|케어|스킨|의약|라인|수액))|^기말|작업 ?(?:시간|일수)|가동 ?일수|근무 ?일수|^건 ?물$|^기계 ?장치$|^토 ?지$|년차|수율|효율|불량|증감|시간당|^일 ?생산|^월 ?생산|1일|일일|^판매|판매 ?(?:량|실적|수량|금액|액|현황|대수|단가)$|출하|^주\d?\)|산출|공수|^1대|작업대|제품 ?사양')
SUM = re.compile(r'^[\[<(]?(?:총|소|합|누|중)? ?계[\])>]?(?:\([^()]{1,8}\))?$|^합 ?계|^총 ?합|^총 ?계|^소 ?계|합계$|(?<!염)소계$|^평 ?균$|.{2}(?:\)|부문|사업장|공장|사업부|주식회사|㈜)계$'); YR = re.compile(r'20\d\d|(?:^|\D)\d{2}년|제? ?\d+ ?\(?(?:당|전|전전)?\)? ?기|당 ?기|전 ?기|전전기|당해|당 ?사업|연간|누적')
UNIT = re.compile(r'단 ?위\s*[:;]?\s*((?:[^()|\]]|\([^()|]*\))*)'); n_ = lambda s: re.sub(r'\s+', ' ', s).strip()
def val(s):
    s = s.replace(' ', ''); m = re.fullmatch(r'(?:약)?(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)(%|시간|톤|천톤|대|개|천개|백만원|억원|Hrs?|H|일|척|기|(?:천|백만)?M/?H|KL|㎘|kl|EA|ea|PCS|pcs|㎡|㎥|M/T|MT|TON|Ton|ton|kg|KG|Kg|만개|억개|백만개|천대|천매|천장|만장|매|병|본|박스|BOX|SET|set|MWh|GWh|MW|Gcal|천톤|천족|천본|만본|천병|만병|연|CBM|D/M)?(?:\((?:.{0,6}|[\d,.]+(?:시간|H|Hr|hr)?[×xX*][\d,.]+일?(?:[×xX*][\d,.]+.{0,4})?)\))?', s); return float(m[1].replace(',', '')) if m and re.search(r'\d', s) else None
EMP = lambda s: s.strip() in ('-', '', '－', '–', '―', 'N/A', '해당없음', '해당사항없음', '해당사항 없음')
COMP = re.compile(r'(?:\bCo\.?,? ?|S\.p\.A\.?|C\.V|z o\.? ?o|\bLTD|\bLtd|\bINC|Inc|CORP|Corp|LLC|GmbH|S\.A)\.?\)?$|^PT\.? |법인$|㈜|\(주\)|유한공사$|\(유\)$', re.I)
TOP = re.compile(r'(?:부 ?문|사업부|사업 ?본부)\s*(?:\([^)]*\))?$')
CUNIT = re.compile(r'^[\d,.\s]+(천톤|톤|천대|대|천개|개|백만원|억원|척|기|KL|㎘|kl|EA|ea|PCS|pcs|㎡|㎥|M/T|MT|TON|Ton|ton|kg|KG|Kg|만개|억개|백만개|천대|천매|천장|만장|매|병|본|박스|BOX|SET|set|MWh|GWh|MW|Gcal|천톤|천족|천본|만본|천병|만병|연|CBM|D/M)\s*(?:\(.*\))?$')
NO_NAME = re.compile(r'(?:분기|년간|월수|매출액|연결재무제표에대한|총|연간?|누적|월|일|평균|연평균|실제|최대|최소|이론|설계|표준|기준|당기|당해|전체|합계?|계|주|제품|상품|완제품|품목|수량|금액|단위|별|자체|당사|환산|설비|기계|라인|공장|본사|시간|비율|정상|유효|가능|가동|실|생산|사업|연도|부문|중|대비|율|률|및|의|\d|\W|[A-Z])*', re.I)
def nameof(c):
    """능력, 실적, 가동률이라는 말을 떼고 남는 물건 이름. 단위나 흔한 말뿐이면 ''"""
    c = re.split(r'/(?=[^/]{1,6}$)', c)[0]
    for _, rx in MET: c = rx.sub(' ', c)
    c = re.sub(r'\(([^()]*)\)', lambda m: '' if UCELL.fullmatch(m[1].strip()) or re.search(r'단 ?위|주 ?\d|%|÷|/|\*', m[1]) else ' ' + m[1] + ' ', c)
    c = n_(re.sub(r'^\W+|\W+$', '', c)); return '' if len(c) < 2 or NO_NAME.fullmatch(c.replace(' ', '')) or UCELL.fullmatch(c) else c[:40]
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
def whens(H):
    """머리 칸들을 해로. '당기 | 제49기 | 제48기'처럼 숫자 없는 칸이 섞이면 숫자로 적은 기에 맞춰요 (당기 = 50)"""
    W = [when(h) for h in H]; B = [bool(w and w <= 3 and not re.search(r'\d ?\(?(?:당|전|전전)?\)? ?기', h)) for w, h in zip(W, H)]; N = [w for w, b in zip(W, B) if w and not b]
    if not N or not any(B): return W
    top = max(N) + any(b and w == 3 for w, b in zip(W, B)); return [top + w - 3 if b else w for w, b in zip(W, B)]
def heads(R):
    k = 0
    while k < min(len(R), 3) and not any(val(c) is not None and not re.fullmatch(r'20\d\d', c.strip()) for c in R[k]) and (k == 0 or not any(met(c) and not YR.search(c) for c in R[k][:3]) or len(R[k]) > 2 and all(met(c) or re.search(r'수 ?량|금 ?액|비율', c) for c in R[k])): 
        if k and not all(YR.search(c) or met(c) or re.search(r'수 ?량|금 ?액|비 ?율|증감|구 ?분|품 ?목|부문', c) for c in R[k] if c.strip()): break
        k += 1
    if not k: return None, 0
    h = [n_(c) for c in R[0]]
    if k >= 2:
        s = [n_(c) for c in R[1]]
        y0 = [i for i, c in enumerate(h) if YR.search(c) or met(c)]; W0 = max(len(r) for r in R[k:]) if R[k:] else 0
        if len(s) == len(h) and not (y0 and y0[0] > 0 and len(s) % len(y0) == 0 and W0 == y0[0] + len(s) > len(h)): h = [a if a == b else a + ' ' + b for a, b in zip(h, s)]
        else:
            y = [i for i, c in enumerate(h) if YR.search(c) or met(c)]
            if y and y == list(range(y[0], y[0] + len(y))) and len(s) % len(y) == 0: q = len(s) // len(y); h = h[:y[0]] + [h[y[a // q]] + ' ' + s[a] for a in range(len(s))] + h[y[-1] + 1:]
            else: return None, 0
    return h, min(k, 2)
MK = re.compile(r'(?:\(?(?:\d{1,2}|[가-하])\)|[①-⑳]|(?:\d|[가-하A-Z])\.|[\[<【■□◆○●ㆍ▶-]|^)\s*(?:\([^)]{0,14}\)|[^.|()]){0,24}?(?=생산 ?능력|생산 ?실적|가동 ?[률율]|가동 ?시간|생산 ?량)')
def title(pre, last):
    """이 표가 무엇을 적은 것인지: 바로 앞 제목. 앞 표 뒤에 제목이 없으면 앞 표와 같은 것"""
    for l in reversed(pre[-30:]):
        l = re.sub(r'^\W*[(\[<]\s*(생산 ?능력|생산 ?실적)\s*[)\]>]\s*$', r'\1', l)
        if re.search(r'가격 ?변동|원재료|매입|주요 ?자재', l) and not re.search(r'능력|실적|가동', l): return 'x'
        if re.search(r'설비.{0,6}(?:현황|에 ?관한|투자)|유형 ?자산|자산 ?항목|영업용|시설.{0,4}현황', l) and not re.search(r'능력|실적|가동', l[-60:]): return 'x'
        if re.match(r'\W*(?:주 ?\d*\)|\[?주 ?\d|산출 ?근거|작성 ?기준|※|\*)', l):   # 표 아래 각주. '산출근거 : 생산실적/회수율' 은 제목이 아님. 각주 뒤에 붙은 다음 제목만 봐요
            q = list(re.finditer(r'(?:\(\d{1,2}\)|(?<![주\d])\d{1,2}[).]|(?<![가-힣])[가-하][.)]|[①-⑩]) ?(?=[^)]{0,20}(?:생산|가동|능력|설비))', l[3:]))
            if not q: continue
            l = l[3 + q[-1].start():]
        c = None
        for m in MK.finditer(l): c = m
        if not c: continue
        t = l[c.end():c.end() + 24]; t = re.split(r'산출 ?근거|\. |:|습니다|은 |는 ', t)[0]; F = [k for k, rx in MET if rx.search(t)]
        if not F and re.match(r'\W*(?:[\d가-하]{1,2}[).]|[①-⑩])?\s*(?:월|연|일)? ?평균 ?가동 ?시간(?! ?기준)', l) and len(l) < 60: return 'x'   # '(2) 평균가동시간' 표의 숫자는 능력이 아님
        if len(F) == 1: return F[0]
        if set(F) == {'out', 'rate'}: return 'out'
        if F: return None
    return last
def pick(u, s):
    u = re.sub(r'\s*,\s*(?:별도|연결) ?기준', '', u); u = re.sub(r'^\s*([^,/]{1,8}?)\s*[,/]\s*월 ?단위\s*$', r'\1/월', u)   # "천개, 백만원" 가운데 이 값의 단위
    P = [p.strip() for p in re.split(r',(?!\s*\d)|(?:(?<![A-Z(])|(?=/\s*(?:천|백만|억)?원))/(?!\s*(?:일|년|월|年|日|day|month|year|Hr|시간|hr|h|H)\b)| 및 ', u) if p.strip()]; won = [p for p in P if re.search(r'원$', p)]
    if s == '금액': return won[0] if won else ''
    if won and len(P) > 1 and all(re.search(r'원$|RMB|CNY|위안|USD|달러|\$|엔|JPY|EUR|유로|VND|동$|HUF|PLN|INR|루피', p) for p in P): return won[0] + '#' + '|'.join(p for p in P if p not in won)   # 돈 단위가 둘: 어느 공장이 어느 돈인지는 줄 이름으로 가려요
    if won and len(P) == 1 and s == '수량': return ''   # 수량인데 단위는 금액만 적힘
    if won and not s and all(p in won or p in ('%', '시간') for p in P) and len(won) == 1: return won[0]
    P = [p for p in P if p not in won and p not in ('%', '시간', '일', '명')] if won and len(P) > 1 or len(P) > 1 else P
    return P[0] if len(P) == 1 else ', '.join(P)
SITEH = re.compile(r'^(?:사업소|사업장|공 ?장|소 ?재 ?지|생산 ?지|지 ?역|장 ?소|생산 ?공장|생산 ?거점)(?: ?명)?$')
PLACE = re.compile(r'공장|본사|본점|사업장|사업소|국 ?내|해 ?외|법인|지점|지사|빌딩|본부|센타|공단|공사$|GmbH|Sp\.|연구소|센터|단지|캠퍼스|㈜|\(주\)|Ltd|Inc|LLC|Co\.|소재지|[가-힣]{2,}(?:시|군|도|구|읍|면|동)$|서울|부산|대구|인천|광주|대전|울산|세종|경기|강원|충북|충남|충청|전북|전남|전라|경북|경남|경상|제주|수원|성남|용인|안산|안양|안성|평택|화성|시흥|군포|부천|파주|김포|이천|여주|오산|의왕|양주|포천|구미|김천|포항|경주|경산|영천|칠곡|왜관|상주|안동|창원|마산|진해|김해|양산|함안|창녕|함양|사천|진주|거제|통영|밀양|천안|아산|당진|서산|예산|공주|논산|보령|홍성|청주|충주|진천|음성|제천|증평|오창|오송|옥천|영동|괴산|전주|군산|익산|완주|김제|정읍|남원|고창|여수|순천|광양|목포|영암|나주|장성|담양|함평|화순|원주|춘천|강릉|동해|횡성|남양|시화|풍세|광혜원|청양|부여|태안|금산|영월|단양|삼척|고성|하동|산청|거창|합천|의령|고령|성주|의성|영주|문경|예천|무안|해남|완도|고흥|보성|곡성|부안|연천|가평|양평|철원|홍천|속초|정선|평창|태백|보은|서천|반월|남동|송도|판교|기흥|동탄|향남|온산|온양|중국|미국|베트남|인도|태국|일본|멕시코|브라질|폴란드|헝가리|체코|슬로바키아|튀르키예|터키|러시아|독일|영국|프랑스|이태리|이탈리아|스페인|말레이시아|필리핀|싱가포르|대만|캄보디아|미얀마|방글라데시|스리랑카|우즈벡|칠레|캐나다|호주|상해|상하이|북경|베이징|천진|톈진|청도|칭다오|연태|옌타이|위해|웨이하이|소주|쑤저우|남경|난징|무석|우시|심양|대련|광저우|동관|둥관|혜주|하노이|호치민|하이퐁|박닌|첸나이|텍사스|조지아|앨라배마|오하이오|테네시|미시간|사우디|남아공|남아프리카|이집트|카자흐|파키스탄|네덜란드|벨기에|오스트리아|스위스|스웨덴|노르웨이|포르투갈|아일랜드|덴마크|홍콩|몽골|라오스|뉴질랜드|아르헨티나|콜롬비아|페루|다낭|하이즈엉|빈즈엉|동나이|박장|빈증|강소성|호북성|절강성|산동성|광동성|하북성|요녕성|길림성|안휘성|복건성')
UCELL = re.compile(r'(?:천|백만|십만|만|억|k|K|M)? ?(?:개|대|톤|EA|PCS|Pcs|TON|KG|M/T|MT|㎡|m2|㎥|m3|KL|㎘|ℓ|[MkK]Wh|MWH|Gcal|배럴|매|장|척|box|켤레|족|km|YD|원|CBM|대수|roll|set|m)(?: ?/ ?(?:월|일|년))?|%', re.I)
COH = re.compile(r'^(?:회 ?사|법 ?인|업 ?체|종속 ?회사)(?: ?명)?$'); UHEAD = re.compile(r'^\(?(?:생산 ?)?단 ?위\)?$')
TOPU = re.compile(r'\((?:천|백만|십만|만|억)? ?(?:개|대|톤|㎡|㎥|m2|원|정|본|매|장|EA|TEU|MT|kg|톤)\)$', re.I)
SITE2 = re.compile(r'계열|종속|자회사|관계사|외 ?주|임 ?가공|위탁|전 ?체|사 ?내|국내외|라인|호기|\d동$|사업부$|공정|농장|축산|제유소|조선소|제련소|발전소|양식장|外$|ELECTRONIC|INDUSTR|SEMICON|\((?:제조|생산)시설\)|^[가-하] ?동$')
def siteish(x, SV, old, nl=1):
    """공장 칸에 있을 만한 이름인가: 장소, 회사, 외주이거나 이 표의 다른 공장 이름과 앞이나 뒤의 두 글자가 같음"""
    z = x.replace(' ', ''); V = {v.replace(' ', '') for v in SV} | {(old or '').replace(' ', '')} - {''}
    if nl > 1 and re.fullmatch('[가-힣]{2}', z): return True
    if z in V or SITE2.search(x) or COMP.search(x) or PLACE.search(z) and not re.search(r'[담백우라생국냉쫄]면$|젤리|시럽|[기완도공농]구$', z): return True
    B = [z[i:i + 3 if re.match('[A-Za-z]', z[i:]) else i + 2] for i in range(0, max(1, len(z) - 1))]
    return any(len(b) >= 2 and b in v and not re.fullmatch(r'제품|기타|\W+.*', b) for b in B for v in V)
def place(h, prev, lab, left):
    """위아래로 합쳐진 칸 때문에 이름 칸이 모자란 줄: 적힌 이름이 어느 칸의 것인지 칸의 종류로 골라요. → 칸 번호들, 오른쪽 맞춤이 가장 그럴듯하면 None"""
    kind = ['co' if COH.match(x) else 'site' if SITEH.match(x) else 'unit' if UHEAD.match(x) else 'item' for x in h[:left]]
    isp = lambda x: bool(PLACE.search(x.replace(' ', '')) and not re.search(r'(?:담백|우동|라|생|국|냉|쫄)면|젤리|[기완도공농]구$|시럽', x) or COMP.search(x) or re.search(r'^(?:계열|종속|자) ?회사|^(?:한 ?국|대한민국)$', x)); isc = lambda x: bool(COMP.search(x))
    def sc(j, x):
        if EMP(x): return 0
        k = kind[j]; v = 0
        if k == 'co': v = 2 if isc(x) else -2 if isc(prev[j]) else -1
        elif k == 'site': v = 2 if isp(x) else -2 if prev[j] and isp(prev[j]) else -1 if prev[j] else 0
        elif k == 'unit': v = 2 if UCELL.fullmatch(x) or re.fullmatch(r'[A-Za-z. ]{1,12}', x) else -3
        else: v = -5 if isp(x) and ('co' in kind or 'site' in kind) and not TOP.search(x) else -1 if UCELL.fullmatch(x) and 'unit' in kind else 0
        if j == 0: v += 2 if prev[0] and (TOP.search(x) and TOP.search(prev[0]) or TOPU.search(x) and TOPU.search(prev[0])) and not TOP.search(prev[1]) else -1.5 if len(lab) > 1 and 'unit' in kind else -5   # 맨 앞 칸은 '벌크부문'처럼 뚜렷할 때만
        return v
    n = len(lab); base = tuple(range(left - n, left)); best = max(itertools.combinations(range(left), n), key=lambda C: (sum(sc(j, x) for j, x in zip(C, lab)), C == base, sum(C)))
    f = lambda C: sum(sc(j, x) for j, x in zip(C, lab)); return best if f(best) - f(base) >= 2 else None
U1 = r'(?:천|백만|십만|만|억|십억|k|K|M|10)? ?(?:개|대|톤|EA|ea|Ea|PCS|Pcs|pcs|TON|Ton|ton|KG|Kg|kg|㎏|M/T|MT|㎡|평방미터|m2|㎥|N㎥|m3|KL|kl|㎘|ℓ|L|[MkKG]Wh|MWH|[MGk]W|MW|Gcal|배럴|매|장|척|박스|box|Box|BOX|평|갑|관|켤레|족|봉|포|두|수|마리|병|정|본|식|건|회|벌|세트|SET|set|Set|셋트|km|KM|KYD|YD|yd|m|M|CBM|TEU|Unit|unit|Roll|롤|배치|batch|Batch|CGRT|cgt|g|원|위안|RMB|USD|S/T|D/M|SQM|시트|시간|Hr|hr|MH|M/H|톤/년|속)(?: ?/ ?(?:월|일|년|年|H|h|시간))?'
UF = re.compile(U1); UP = re.compile(r'\(\s*(?:단 ?위\s*[:;]?\s*)?(' + U1 + r'(?:\s*[,/]\s*' + U1 + r')*)\s*\)'); UTM = re.compile(r'시간|Hr|hr|H/|MH')
def one(u, s):
    """'톤, 백만원'처럼 양과 돈이 함께 적힌 것에서 이 값의 것. 양이 둘이면 ''"""
    P = [q.strip() for q in re.split(r'\s*,\s*|(?<=[A-Za-z가-힣㎏㎡㎥㎘])/(?=\s*(?:천|백만|억)?원)', u) if q.strip()]; w = [q for q in P if q.endswith('원')]; v = [q for q in P if not q.endswith('원')]
    P = w if s == '금액' else v or (w if not s else []); return P[0] if len(P) == 1 else ''
def units(out, R, k, h, foot):
    """단위가 빈 줄: 줄 안, 칸 안, 머리, 이름, 소계 줄, 표 아래 '※ 단위'에서 이 줄의 것이라고 적힌 단위를 찾아요. 못 찾으면 빈 채로 둬요"""
    row = lambda z: [n_(c) for c in R[z['l']]]; num = re.compile(r'\d[\d,.]*')
    T = n_(' '.join(foot)); m = re.search(r'※? ?단위 ?(?:[:：]|(?= ))(.*)', T); MP = []
    if m:
        for g in re.split(r'[ㆍ·]|(?<=[가-힣A-Za-z㎘/]) (?=[^:]{1,60}:)', m[1]):
            q = re.match(r'\s*(.+?)\s*[:：]\s*(\S{1,8})\s*$', g)
            if q and UF.fullmatch(q[2]): MP.append(({re.sub(r'\s', '', w) for w in re.split(r'[,/]', q[1])}, q[2]))
    OV = [(proscope.nz(q[1]), q[2]) for q in re.finditer(r'([가-힣A-Za-z/ ]{2,20}?) ?(?:부문)?의 단위는 ?(' + U1 + r') ?(?:입니다|임)', T)] + [(proscope.nz(q[1]), q[2]) for q in re.finditer(r'※\s*([가-힣A-Za-z/ ]{2,20}?)(?:은|는) ?(' + U1 + r') ?단위로 ?(?:작성|기재|표시)', T)]   # '(주2) 자동차 제조업 부문의 단위는 대 입니다'
    tail = None; TU = {}
    if re.fullmatch(r'단 ?위', h[-1]):   # 맨 끝 칸이 단위이고 위아래로 합쳐진 표
        W = max(map(len, R[k:])) if R[k:] else 0
        for i, r in enumerate(R):
            c = n_(r[-1]); tail = c if val(c) is None and not EMP(c) and i >= k and re.match(U1, c) else tail; TU[i] = tail
    for z in out:
        if re.fullmatch(r'[년연월]간|별도 ?표시|해당 ?단위|내용 ?참조|수량', (z['u'] or '').strip()): z['u'] = ''
        many = [re.sub(r'\s', '', q) for q in re.split(r'[,/]', z['u'] or '')] if re.search(r'[,/]', z['u'] or '') and not re.search(r'/ ?(?:일|월|년|h|H)', z['u']) else []
        if z['m'] not in ('cap', 'out'): continue
        ov = [w for n, w in OV if any(n in proscope.nz(t) or proscope.nz(t) in n and len(t) > 3 for t in z['t'])]
        if len(set(ov)) == 1 and not z['s']: z['u'] = ov[0]; continue
        for c in row(z):   # 그 줄에 '단위 : MW'라고 따로 적었으면 표의 단위보다 먼저
            q = re.search(r'단 ?위\s*[:;]?\s*(' + U1 + r')\s*\)?$', c)
            if q and not met(c): z['u'] = q[1]; many = []
        if many:   # 단위를 여럿 적은 표: 줄 끝 칸이나 이름에 이 줄의 단위가 있으면 그것만
            r = row(z); C = [r[-1]] + [q[1] for c in z['t'] for q in [UP.search(c)] if q]
            F = [c for c in C if UF.fullmatch(c) and any(re.sub(r'\s', '', c).lower() == w.lower() for w in many)]
            if F and not z['s']: z['u'] = F[0]
        if (z['u'] or '').strip(): continue
        r = row(z); u = ''; v0 = z['v'][0] if z['v'] else None; j = next((i for i, c in enumerate(r) if v0 is not None and val(c) == v0), None)
        for c in r:
            q = re.search(r'단 ?위\s*[:;]?\s*(' + U1 + r')\s*\)?$', c)
            if q: u = q[1]
        if not u and not z['s'] and len(r) > 2 and j is not None and j < len(r) - 1 and UF.fullmatch(r[-1]) and val(r[-1]) is None: u = r[-1]   # 비고 칸에 적은 단위
        if not u:
            q = next((q for c in r[:j if j is not None else 1] if met(c) for q in [re.search(r'[/(]\s*(' + U1 + r')\s*\)?$', c)] if q), None); u = one(q[1], z['s']) if q else ''
        if not u and j is not None:
            q = re.search(r'^[\d,.\s]+\(?\s*(' + U1 + r')\s*\)?$', r[j]); u = q[1] if q else ''
            if not u and j + 1 < len(r) and UF.fullmatch(r[j + 1]) and not z['s'] and len(r) <= 5: u = r[j + 1]
        if not u:
            q = UP.search(z['hh']); u = one(q[1], z['s']) if q else ''
        if not u:
            for c in reversed([c for c in r[:j if j is not None else 0] if met(c)] + z['t']):
                q = UP.search(c) if c else None
                if q: u = one(q[1], z['s']); break
        if not u and TU.get(z['l']): u = one(TU[z['l']], z['s'])
        if not u:
            for c in h[:3]:
                q = UP.search(c) if not met(c) and not YR.search(c) else None
                if q: u = one(q[1], z['s'])
        if not u:   # 바로 아래 '소계(천족)'
            for rr in R[z['l'] + 1:]:
                c = n_(rr[0])
                if re.match(r'^(?:소|합|총)? ?계', c.replace(' ', '')):
                    q = UP.search(c); u = one(q[1], z['s']) if q else ''; break
                if len(rr) >= len(h): break
        if not u and MP:
            F = [w for ns, w in MP if any(re.sub(r'\s', '', t) in ns for t in z['t']) or all(re.sub(r'\s', '', x) in ns for x in re.split(r'[,/]', z['t'][min(1, len(z['t']) - 1)])) if z['t']]; u = F[0] if len(set(F)) == 1 else ''
        if u and not (UTM.search(u) and z['m'] == 'out' and '시간' in u): z['u'] = u.strip()
one_ = one
PAR = re.compile(r'\([\d,.]+\)')
def table(R, pre, unit, last=None, foot=()):
    R = [[('수량' if re.fullmatch(r'공 ?급(?: ?량)?|수 ?송(?: ?량)?', c) else c) for c in r] if i < 3 and any(re.fullmatch(r'금 ?액', c) for c in r) else r for i, r in enumerate(R)]   # 항공사는 '공급 | 금액', '수송 | 금액'
    if ',' in unit and '원' in unit and sum(all(PAR.fullmatch(c) for c in r) for r in R) > 1:   # 줄마다 아래에 '(3,520) | (1,520)' 을 따로 적은 표: 괄호 안이 수량이면 괄호 밖은 금액
        f_ = ' '.join(foot); in_ = re.search(r'괄호.{0,30}?(수량|금액)', f_); w_ = [p.strip() for p in unit.split(',')]; m_ = [p for p in w_ if p.endswith('원')]; q_ = [p for p in w_ if p not in m_ + ['%']]
        unit = m_[0] if in_ and in_[1] == '수량' and m_ else q_[0] if in_ and len(q_) == 1 else ''
    h, k = heads(R)
    if not h or len(h) < 2 or k >= len(R) or BAD.search(' '.join(h)): return []
    if re.match(r'원 ?재 ?료|매 ?입', h[0]) or re.match(r'\s*원 ?/ ?(?:kg|㎏|톤|ton)', unit, re.I): return []   # 원재료 단가표
    if len(h) > 3 and re.search(r'^비 ?고', h[-1]) and max(map(len, R[k:])) == len(h) - 1 and all(val(r[-1]) is not None or EMP(r[-1]) for r in R[k:] if len(r) == len(h) - 1): h = h[:-1]   # 비고 칸이 머리에만 있는 표
    if any(len(set(re.findall(r'제? ?(\d+) ?기', c))) > 1 or len(set(re.findall(r'20\d\d', re.sub(r'\(.*?\)', '', c)))) > 1 and not re.search('~|-', c) for c in h): return []   # 해가 겹친 머리
    if prochk.SITE.search(' '.join(h) + ' ' + ' '.join(pre[-2:])[-60:]): return []   # 공사 실적은 생산이 아님
    W = len(h); vc = [i for i, c in enumerate(h) if YR.search(c) or met(c) and not re.search(r'부문|사업소', c) or re.fullmatch(r'수 ?량|금 ?액', c)]
    if not vc: return []
    big = [r for r in R[k:] if len(r) == W + 1]
    if big and sum(any(met(c) for c in r[:vc[0] + 1]) for r in big) >= 1 and max(map(len, R[k:])) == W + 1: h = h[:vc[0]] + ['구분'] + h[vc[0]:]; W += 1; vc = [i + 1 for i in vc]
    left = vc[0]; tail = W - 1 - vc[-1]; nv = len(vc)
    if not left and not any(met(c) for c in h) and any(nv < len(r) and val(r[0]) is None and not EMP(r[0]) for r in R[k:]): return []   # 이름 칸의 머리가 떨어져 나간 표: 어느 줄이 능력이고 실적인지 몰라요
    if vc != list(range(left, left + nv)): return []
    if left > 2 and SITEH.match(h[left - 1]) and max((len(r) for r in R[k:]), default=0) == W - 1 and not any(PLACE.search(r[left - 2].replace(' ', '')) for r in R[k:] if len(r) == W - 1): h = h[:left - 1] + h[left:]; W -= 1; left -= 1; vc = [i - 1 for i in vc]   # 사업소 칸이 머리에만 있는 표
    h = [re.sub(r'(?<=[가-힣]) (?=[가-힣])', '', c) if i < left else c for i, c in enumerate(h)]   # '사 업 소' → '사업소'
    # 이 표가 무엇을 적은 것인지: 바로 앞 제목
    if re.search(r'단위 ?면적 ?당|\d+ ?a ?당', ' '.join(pre[-2:])[-120:] + ' ' + ' '.join(h)): return []   # 밭 넓이당 수확량
    P = title(pre, last)
    if P == 'x' and not any(met(c) for r in [h] + R[:4] for c in r): return []
    P = None if P == 'x' else P; pm = (None, 0)
    out, prev, tot = [], [''] * left, []; lead = []; lname = ([], False); site = left - 1 if left > 1 and SITEH.match(h[left - 1]) else None; seen = {n_(r[site]) for r in R[k:] if site is not None and len(r) == W} | {n_(r[len(r) - nv - tail - 1]) for r in R[k:] if site == left - 1 and nv + tail + 2 <= len(r) <= W}
    SV = {n_(r[site]) for r in R[k:] if site is not None and len(r) == W and val(r[site]) is None and not EMP(r[site])}; IV = {n_(r[site - 1]) for r in R[k:] if site and len(r) == W}   # 이름 칸이 다 적힌 줄의 공장 이름, 품목 이름
    SL = {n_(r[len(r) - nv - tail - 1]) for r in R[k:] if nv + tail < len(r) < W}   # 이름 칸이 모자란 줄의 마지막 이름
    CO1 = left >= 2 and COH.match(h[left - 2]) and [bool(COMP.search(n_(r[0]))) for r in R[k:] if len(r) == nv + tail + 1 and not SUM.search(r[0].replace(' ', ''))]
    for x, r in enumerate(R[k:]):
        r = [n_(c) for c in r]
        dbt = ''
        if len(r) > W and nv + tail < len(r) <= W + 3 and all(val(c) is not None or EMP(c) for c in r[len(r) - nv - tail:len(r) - tail]) and not any(val(c) is not None for c in r[:len(r) - nv - tail]):   # 머리보다 이름 칸이 많은 줄 (기타 | 제약 | 일반제 | 정제 | T)
            deep = r[:len(r) - nv - tail]; lead = deep[:len(deep) - left]; r = r[len(lead):]
        elif lead and len(r) == W and re.sub(r'\d+', '#', r[0]) == re.sub(r'\d+', '#', deep[len(lead)]) and re.search(r'\d', r[0]): pass   # 1호기 다음의 2호기
        elif len(r) >= W and not (lead and len(r) == W and PLACE.search(lead[0]) and not PLACE.search(r[0]) and not SUM.search(r[0].replace(' ', ''))): lead = []   # '1공장 | 주사제 | 앰플' 아래의 '점안제 | 일회용'은 아직 1공장
        if len(r) > W or len(r) < 2: continue
        mt = next((met(c) for c in r[:left + 1] if met(c) and val(c) is None and len(c) < 25), None)
        # 가동률 줄은 수량/금액이 한 칸으로 합쳐지기도 해요
        per = list(dict.fromkeys(re.sub(r' ?(?:수 ?량|금 ?액)$', '', h[i]) for i in vc)); cols = vc; sp = nv
        def tailn(z): return all(val(c) is not None or EMP(c) for c in r[len(r) - z - tail:len(r) - tail])
        if mt == 'rate' and len(per) < nv and len(r) - tail >= len(per) and not (len(r) - tail >= nv and tailn(nv)): sp = len(per); cols = None
        nl = len(r) - sp - tail
        if nl < 0 or nl > left or not tailn(sp):
            if (len(r) == W or len(r) > left and re.search(r'단 ?위|부문|업\(', r[0])) and left > 1 and r[0] and not any(val(c) is not None or met(c) or EMP(c) for c in r[:left]) and not SUM.search(r[0].replace(' ', '')) and not re.match(r'(?:구 ?분|품 ?[목명]|사업 ?부문|부 ?문|회사 ?명?|제품 ?명?|단 ?위|비 ?고)$', r[0]): prev = r[:left]   # 숫자를 글로 적어 못 읽는 줄도 아래 줄이 이어받는 부문 이름은 남겨요
            if mt and len(r) == W and left > 1: pm = (mt, next(i for i, c in enumerate(r[:left + 1]) if met(c) and val(c) is None and len(c) < 25)); prev = [c if not met(c) else '' for c in r[:left]]   # '생산실적 | 차량용 | 한국 | 72,016 | 140,17' 처럼 숫자가 깨진 줄도 묶음은 바뀐 것
            continue
        if mt: pm = (mt, left - nl + next(i for i, c in enumerate(r[:left + 1]) if met(c) and val(c) is None and len(c) < 25))
        elif pm[0] and pm[1] < left - nl: mt = pm[0]   # 위아래로 합쳐진 '가동률' 칸
        elif nl: pm = (None, 0)
        lab = [prev[left - nl + j] if re.fullmatch(r'[″"〃〞”]+|상동', c) and left - nl + j < len(prev) else c for j, c in enumerate(r[:nl])]; vals = r[nl:nl + sp]
        if any(val(c) is not None for c in lab) and not any(re.search(r'\D', c) for c in lab): continue
        isum = any(SUM.search(c.replace(' ', '')) or re.search(r'\S{2} 계$', c) for c in lab); full = prev[:left - nl] + lab
        if site is not None and (nl == 1 < left or 1 < nl < left and re.search(r'부문$|사업$|사업부$|부$', lab[0].replace(' ', ''))) and prev[site] and lab[-1] not in seen and PLACE.search(prev[site].replace(' ', '')) and not PLACE.search(lab[-1].replace(' ', '')) and not COMP.search(lab[-1]) and lab[-1][:3] != prev[site][:3] and not met(lab[-1]) and not isum: full = prev[:left - nl - 1] + lab + [prev[site]]   # 공장 칸이 위와 합쳐진 줄: 적힌 것은 공장이 아니라 품목
        elif site is not None and nl in (1, left - 1) and left >= 3 and not lead and not any(COH.match(q) for q in h[:left]) and not isum and not any(met(c) for c in lab) and not EMP(lab[-1]) and not siteish(lab[-1], SV, prev[site], nl):   # 적힌 마지막 이름이 공장이 아님: 공장 칸이 위와 합쳐졌으니 품목, 앞에 하나 더 있으면 새 부문
            if not any(siteish(v, set(), '', 1) for v in SV) and (nl > 1 or SV & SL): dbt = '' if SV & SL else '공장 칸에 공장이 아닌 이름'   # 머리만 '사업소'이고 칸에는 물건 이름을 적은 표
            elif nl > 1 and lab[0] in IV: dbt = '공장 칸에 공장이 아닌 이름'
            elif nl > 1: full = lab + ['']
            else: full = prev[:left - 2] + lab + [prev[site]]
        elif site is not None and nl == left - 1 >= 2 and not lead and EMP(lab[-1]) and re.fullmatch(r'기 ?타', lab[0]) and any(not EMP(v) for v in SV): full = [''] * (left - 2) + lab   # '기타 | -' 가 앞 부문의 것인지 모름
        elif 0 < nl < left and not isum and TOP.search(lab[0]) and TOP.search(prev[0]) and not any(TOP.search(q) for q in prev[1:] if q): full = lab + [''] * (left - nl)   # 첫 칸이 '벌크부문'이면 앞 줄의 '컨테이너부문' 아래가 아니라 나란한 부문
        elif nl == 1 < left and not isum and not met(lab[0]):
            cj = next((j for j in range(left - 1) if re.fullmatch(r'(?:회 ?사|법 ?인|공 ?장|사업소|사업장|지 ?역|소 ?재 ?지)(?: ?명)?', h[j]) and prev[j]), None)
            if cj is not None and COMP.search(lab[0]) and COMP.search(prev[cj]) and not COMP.search(prev[left - 1]): full = prev[:cj] + lab + prev[cj + 1:]   # 회사 | 품목 표에서 품목 칸이 합쳐진 줄: 적힌 것은 회사
            elif site is not None and prev[site] and lab[0] not in seen and not PLACE.search(lab[0].replace(' ', '')) and not COMP.search(lab[0]) and any(COMP.search(q) for q in seen): full = prev[:left - 2] + lab + [prev[site]]   # 품목 | 회사 표에서 회사 칸이 합쳐진 줄
        pi = next((i for i, c in enumerate(h[:left]) if re.fullmatch(r'(?:주요 ?)?(?:품 ?목|제 ?품)(?: ?명)?', c)), None)
        if nl == 1 < left and pi is not None and re.fullmatch(r'\(?단 ?위\)?', h[left - 1]) and prev[left - 1] and UCELL.fullmatch(prev[left - 1]) and not UCELL.fullmatch(lab[0]) and re.search(r'[가-힣A-Za-z]{2}', lab[0]) and not isum and not met(lab[0]): full = prev[:pi] + lab + prev[pi + 1:]   # 공장과 단위 칸이 위와 합쳐진 줄: 적힌 것은 품목
        if 0 < nl < left and not isum and len(prev) == left and full == prev[:left - nl] + lab and not any(met(c) for c in lab):
            C = place(h, prev, lab, left)
            if C: full = [lab[C.index(j)] if j in C else prev[j] for j in range(left)]
        if nl > 1 and nl == left - 1 and not isum and full == prev[:1] + lab and prev[1].startswith(prev[0]) and lab[1].startswith(lab[0]): full = lab + ['']   # '카톤 | 카톤팩' 다음의 '포장 | 포장자재'
        if nl == 1 and CO1 and sum(CO1) * 2 > len(CO1) and not COMP.search(lab[0]) and not isum and full == prev[:-1] + lab: dbt = '회사인지 품목인지 모름'
        full = [prev[j] if j < len(prev) and re.fullmatch(r'[″"〃〞”]+|상동', c) else c for j, c in enumerate(full)]
        if not isum: prev = full
        elif not any(c for c in lab if c): continue
        if any(FACT.search(c) or re.fullmatch(r'\(?(?:명|인|인원|시간|일|일수|HR|Hr|hr|라인)\)?', c) for c in lab): continue
        name = [c for c in dict.fromkeys(full if not isum else [c for c, c0 in zip(lab, r) if not re.fullmatch(r'["″〃〞”]+|상동', c0)]) if c and not EMP(c) and not met(c) and val(c) is None and not re.search(r'\d ?(?:hr|시간|일|day|month|EA)?\w* ?[*×] ?(?:UPH)?\d.*[*×]', c, re.I) and not SUM.search(c.replace(' ', '')) and not re.search(r'\S{2} 계$', c) and not re.fullmatch(r'수 ?량|금 ?액|(?:수량|금액)?\(.*\)', c)]
        name = [c for c in name if not re.fullmatch(r'[\d,.]+ ?\S{1,6}/ ?(?:Hr|hr|H|h|시간|일|월)', c)] or name
        name = [c for c in lead if c and c not in name] + name if lead and not isum else name
        if not name:
            if isum:   # '중국사업장(상해) 계'는 모두가 아니라 중국사업장의 합
                q = next((m_[1].strip() for c in lab for m_ in [re.match(r'^(.{2,}?)\s*(?:합|소)? ?계$', c)] if m_ and not re.fullmatch(r'(?:총|합|소|누|중|전체|총 ?합|누적|제품|상품|부문|생산|금액|수량|\W| )*', m_[1])), None)
                if q: name = [q]
                elif any(re.fullmatch(r'부 ?문 ?계', c) for c in lab): continue
            else:   # 'CA Filter 생산량', '실생산(Relay)/대'처럼 무엇을 적은 말에 물건 이름이 붙은 줄
                q = next((nameof(c) for c in r[:left + 1] if met(c) and val(c) is None and nameof(c)), None)
                if q: name = [q]
        uc = ''; hu = next((i for i, c in enumerate(h[:left]) if re.fullmatch(r'\(?(?:생산 ?|수량 ?)?단 ?위\)?', c)), None)   # 단위 칸이나 이름 뒤에 적힌 단위는 이름이 아니라 단위
        if name and (UCELL.fullmatch(name[-1]) or hu is not None and hu < len(full) and not isum and name[-1] == full[hu] and not re.search(r'[가-힣]{3}', name[-1])): uc = name[-1]; name = name[:-1]
        if not uc and hu is not None and hu < len(full) and full[hu] in name and len(name) > 1 and (UF.fullmatch(full[hu]) or len(full[hu]) <= 6): uc = full[hu]; name = [c for c in name if c != full[hu]]   # 단위 칸이 공장 칸 앞에 있는 표
        if uc and not name and not isum and not (mt and met(r[0])): name, uc = [uc], ''   # 'BOX' 라는 품목
        if not uc and tail and re.fullmatch(r'\(?단 ?위\)?', h[-1]) and re.fullmatch(r'(?:[\d,]+ ?)?[^\d,|]{1,10}', r[-1]) and not EMP(r[-1]) and val(r[-1]) is None: uc = r[-1]   # 맨 끝의 단위 칸
        if uc and '/' not in uc and re.fullmatch(r'[^,]*/ ?(?:일|월|시간)', unit): uc += '/' + unit.split('/')[-1].strip()   # 표 단위가 하루치면 하루치
        if uc and re.search(r'수량 ?[-:] ?천$', unit): uc = '천' + uc
        for i, c in enumerate(name):
            q = re.search(r'\s*\( ?단 ?위 ?[:;] ?([^()]{1,12})\)', c)
            if q: uc = uc or q[1].strip(); name[i] = (c[:q.start()] + c[q.end():]).strip()
        if name or isum: lname = (name, isum)
        elif uc and mt and met(r[0]): name, isum = list(lname[0]), lname[1]   # 능력 줄 아래의 '생산실적 | 개 | …'
        cells = [(h[i], v) for i, v in zip(cols, vals)] if cols else list(zip(per, vals)); G = collections.defaultdict(list)
        clear = not any(met(c) and re.search(r'\d|[×*]', c) for c in r[:left + 1])
        one = len({met(re.sub(YR, '', hh)) for hh, _ in cells} - {None}) < 2   # 머리가 능력과 실적을 가르지 않으면 줄에 적힌 이름이 먼저
        for hh, v in cells:
            if met(re.sub(YR, '', hh)) == 'cap' and re.search(r'^월 ?(?:간|평균|최대)? ?(?:생산|Capa|능력)|/ ?month', hh, re.I) and val(v):   # 한 달치 능력: 그 줄에 열두 배가 적혀 있으면 그것이 한 해 능력
                v = next((q for q in r if val(q) and abs(val(q) / val(v) / 12 - 1) < .001), '-')
            if re.search(r'^일 ?생산|^월 ?생산|\(일\)|\(월\)|일 ?최대|/ ?(?:일|월|day)\b', hh): continue   # 하루나 한 달치 능력
            m = (mt if mt and one and clear else None) or met(re.sub(YR, '', hh)) or mt or (P if not re.search(r'일수|시간|인원|단가|대수\b|횟수|공수|수율|효율|라인|교대|개월', hh) else None)
            if P == 'cap' and not mt and re.fullmatch(r'생산 ?수량 제? ?\d+ ?기|(?:연간? ?)?생산 ?(?:량|수량)', hh) and (hh[-1] == '기' or last != 'cap' and not re.search(r'산출|근거', ' '.join(pre[-3:])[-120:]) and not any(met(q) == 'cap' for q in h)): m = 'cap'   # '(1) 생산능력' 표의 머리에 '생산수량' 이라고만 적은 것
            if m in ('cap', 'out') and re.search(r'(?:시간|일|%)$', v.strip()): continue
            if m == 'cap' and any(re.search(r'능 ?력.*/ ?(?:Hr|hr|HR|시간|H)\b|시간당|목표 ?시간', c) for c in r[:left + 1] + full): continue   # 한 시간에 만드는 양
            if not m or re.search(r'증감|비율$', hh) and m != 'rate': continue
            s = '금액' if re.search(r'금 ?액', hh) else ''
            G[m, s].append((when(hh), hh, None if EMP(v) else val(v), v))
        uu = next((re.search(r'\(([^)]{1,14})\)', c)[1] for c in r[:left + 1] if met(c) and re.search(r'\([^)]{1,14}\)', c)), '') or unit
        for (m, s), a in G.items():
            if m == 'rate' and any(v and v > 400 for _, _, v, _ in a): continue
            if len(a) > 1 and all(w is not None for w, *_ in a): 
                w = whens([z[1] for z in a]); a = [z for _, z in sorted(zip(w, a), key=lambda q: -(q[0] or 0))]
            if len(a) > 1 and not all(YR.search(hh) for _, hh, *_ in a): a = [next((z for z in a if re.search(r'연|총|누적', z[1])), a[0])]
            if all(v is None for _, _, v, _ in a): continue
            if m == 'rate' and any(re.search(r'^(?:실제|총)? ?(?:가동|조업) ?(?:일수?|시간)$', c) for c in r[:left + 1]): continue
            if m == 'rate' and a[0][2] and '%' not in a[0][3]:   # 능력 | 실적 | 비율 줄에서 실적을 비율로 읽은 것
                N = [q for q in (val(c) for c in r) if q]; v = a[0][2]; g = N.index(v) if v in N else 0; t = next((q for u in N[:g] for q in N[g + 1:] if u > 10 and q > 5 and abs(q - v / u * 100) < .06), None)   # 차례도 맞아야
                if t: a = [(a[0][0], a[0][1], t, '')]
            if m == 'cap' and len(a) == 1 and a[0][2] and not YR.search(a[0][1]):   # 하루 | 한 달 | 한 해 능력이 나란한 표에서 한 달치를 읽은 것
                q = next((q for q in map(val, r[left + 1:]) if q and abs(q / a[0][2] / 12 - 1) < .001), None)
                if q: a = [(a[0][0], a[0][1], q, '')]
            if m in ('cap', 'out') and any(re.search(r'(?:설비|장비|기계|보유) ?(?:대 ?)?수$|(?:가동|작업|조업) ?(?:시간|일수?)$|작업 ?기간', re.sub(r'\(.*?\)|\s', '', c)) for c in name): continue   # 설비 대수와 시간은 만드는 양이 아님
            cu = {m_[1] for *_, v in a for m_ in [CUNIT.match(v)] if m_}; w = [v for _, _, v, _ in a if v]   # 칸 안에 적힌 단위가 표 위에 적힌 단위보다 먼저
            if len(w) > 1 and m != 'rate' and any(600 < max(p, q) / min(p, q) < 1500 for p, q in zip(w, w[1:])): continue   # 자릿수를 잘못 적은 줄
            out.append({'fu': ['' if EMP(c) or met(c) else c for c in full] if not isum else [], 'lb': next((c for c in lab if SUM.search(c.replace(' ', ''))), ''), 'top': prev[0] if left > 1 and prev and prev[0] and not EMP(prev[0]) else '', 'lead': list(lead), 'dbt': dbt, 't': name, 'm': m, 's': s, 'v': [v for _, _, v, _ in a][:4], 'y': [n_(re.sub(r'(?:수 ?량|금 ?액)$', '', hh)) for _, hh, _, _ in a][:4], 'u': '%' if m == 'rate' else cu.pop() if len(cu) == 1 else uc if uc and uc != '%' and not s else pick(uu, s or ('수량' if any('금액' in c.replace(' ', '') for c in h) else '')), 'ur': uc or '', 'l': k + x, 'sum': isum, 'mx': int(any(re.search(r'최대|이론|설계', c) and met(c) == 'cap' for c in r[:left + 1])), 'hh': a[0][1]})
    for z in out:   # 돈 단위가 둘인 표: 그 나라 공장은 그 나라 돈, 나머지는 원
        if '#' in z['u']:
            a, b = z['u'].split('#'); t = ' '.join(z['t']); b = b.split('|')
            z['u'] = next((q for q in b if re.search({'R': '중국|상해|북경|청도|천진|소주|China', 'C': '중국|상해|북경|China', '위': '중국', 'U': '미국|USA', '달': '미국', 'V': '베트남', 'H': '헝가리', 'P': '폴란드', 'J': '일본', '엔': '일본', 'I': '인도'}.get(re.sub(r'^(?:천|백만|만|억)', '', q)[:1], '^$'), t)), a) if len(b) == 1 or not re.search('중국|상해|미국|베트남|일본|헝가리|폴란드|인도', t) else ''
    units(out, R, k, h, foot)
    N0 = [z for z in out if not z['t']]; rows = R[k:]
    def secname(run, S):
        """소계 위의 줄들이 함께 가진 칸(부문, 공장)의 이름. 밖에도 그 이름을 가진 줄이 있으면 모름"""
        n = min(len(q['fu']) for q in run); I = [i for i in range(n) if run[0]['fu'][i] and len({q['fu'][i] for q in run}) == 1]
        if len(run) < 2 or not I or len({tuple(q['lead']) for q in run}) > 1 or any(q not in run and len(q['fu']) >= n and all(q['fu'][i] == run[0]['fu'][i] for i in I) and q['lead'] == run[0]['lead'] for q in S if not q['sum']): return None
        return run[0]['lead'] + list(dict.fromkeys(run[0]['fu'][i] for i in I))
    N0 = sorted(N0, key=lambda z: z['m'] == 'rate')
    if re.search(r'생산 ?능력은? ?(?:월|일|하루) ?(?:간|평균)? ?생산 ?능력(?:임|입니다|이며)|월간? ?기준 ?생산 ?능력', ' '.join(foot)[:200]):
        for z in out: z['dbt'] = z['dbt'] or ('한 달치나 하루치 능력' if z['m'] == 'cap' else '')
    for z in N0:   # 이름 없는 줄이 정말 '모두'인가: 표의 맨 끝 합계 줄이거나, 그 갈래의 줄이 하나뿐이고 못 읽은 줄도 없을 때만
        S = [q for q in out if (q['m'], q['s']) == (z['m'], z['s']) and q is not z]; me = z['l'] - k
        big = any(len(r) > W for r in rows); after = rows[me + 1:]
        any_ = [q for q in out if q['sum'] and q is not z and (q['m'], q['s']) == (z['m'], z['s'])]
        if z['sum'] and (re.search(r'소 ?계', z['lb']) or not re.search(r'(?:합|총) ?계', z['lb']) and any(q['l'] > z['l'] for q in any_)):   # 소계: 바로 위 줄들을 더한 값과 같으면 그 줄들이 함께 가진 부문과 공장 이름으로. 아니면 무엇의 소계인지 몰라요
            lo = max([q['l'] for q in any_ if q['l'] < z['l']], default=-1); run = [q for q in S if lo < q['l'] < z['l'] and not q['sum']]; v = z['v'][0]
            if z['m'] == 'rate': m_ = next((q for q in out if q['l'] == z['l'] and q.get('sec')), None); z['t'] = list(m_['t']) if m_ else []; z['sec'] = int(bool(m_)); z['all'] = 0; continue
            hit = run and v and abs(sum(q['v'][0] or 0 for q in run) - v) <= max(2, v * .001); nm = secname(run, S) if hit and len({q['u'] for q in run}) == 1 else None
            if nm: q = UP.search(z['lb']); z['u'] = (one_(q[1], z['s']) if q else '') or run[0]['u']; z['t'] = nm; z['sec'] = 1; continue
            z['all'] = int(not any_ and not any(q['l'] > z['l'] for q in S) and bool(hit)); z['sub'] = 1; continue
        if z['sum']:   # 한 표에 '합계'가 여럿: 앞의 합계들까지 더한 값이 아니면 그 부문만의 합계
            pr = [q for q in N0 if q['sum'] and q['l'] < z['l'] and (q['m'], q['s']) == (z['m'], z['s']) and q['v'][0] and re.search(r'^\W*(?:합|총) ?계', q['lb'])]
            nx = [q for q in N0 if q['sum'] and q['l'] > z['l'] and (q['m'], q['s']) == (z['m'], z['s']) and re.search(r'^\W*(?:합|총) ?계', q['lb'])]
            al = [q['v'][0] or 0 for q in S if not q['sum'] and q['l'] < z['l']]; v = z['v'][0]; near = lambda a: v and abs(a - v) <= max(2, v * .001)
            if (pr or nx) and z['m'] != 'rate' and not (pr and (near(sum(q['v'][0] for q in pr)) or near(sum(al)))) and not (nx and near(sum(al)) and not z['top']) or z['m'] == 'rate' and pr:
                lo = max([q['l'] for q in out if q['sum'] and q['l'] < z['l'] and (q['m'], q['s']) == (z['m'], z['s']) and re.search(r'^\W*(?:합|총) ?계', q['lb'])], default=-1); run = [q for q in S if lo < q['l'] < z['l'] and not q['sum']]
                if z['m'] == 'rate': good = any(q['l'] == z['l'] and q.get('sec') for q in out)
                else: good = run and near(sum(q['v'][0] or 0 for q in run)) and all(q['top'] == z['top'] for q in run)   # 그 부문 줄들을 더한 값과 같을 때만 부문 이름을 붙여요
                nm = secname(run, S) if good and z['m'] != 'rate' and len(run) > 1 else None
                if nm: z['t'] = nm; z['sec'] = 1; continue
                if z['m'] == 'rate' and good: z['t'] = next(q['t'] for q in out if q['l'] == z['l'] and q.get('sec')); z['sec'] = 1; continue
                z['all'] = 0; continue
        if z['sum']: z['all'] = int(not any(any(SUM.search(c.replace(' ', '')) for c in r[:2]) and sum(val(c) is not None for c in r) for r in after) and not any(q['l'] > z['l'] for q in S))
        else: z['all'] = int(not S and not big)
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
key = lambda z: re.sub(r'\W|공장|사업장|사업소|사업부문?|부문', '', ''.join(z['t']).replace('+', '플러스')).lower()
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
    D = collections.defaultdict(list)
    for z in A:
        if z['m'] == 'cap': D[z.get('tb'), z['s'], key(z)].append(z)
    drop = set()
    for a in D.values():   # '최대 생산능력'과 '생산능력'이 나란한 표: 가동률과 맞는 것, 없으면 '최대'가 아닌 것
        if len(a) > 1 and len({z['mx'] for z in a}) == 2: good = [z for z in a if z['ok'] == 2] or [z for z in a if not z['mx']]; drop |= {id(z) for z in a if z not in good}
    A = [z for z in A if id(z) not in drop]; whole(A); return A
def whole(A):
    """공장이나 회사마다 표가 따로 있으면 한 표의 합계는 '모두'가 아니에요"""
    T = collections.defaultdict(dict)
    for z in A:
        if z['m'] in ('cap', 'out', 'rate'): T[z['m']].setdefault(z['tb'], []).append(z)
    for z in A:
        if z['t'] or not z.get('all') or z['m'] not in T: continue
        mine = {key(q) for q in T[z['m']][z['tb']]}
        for tb, B in T[z['m']].items():
            if tb == z['tb'] or any(not q['t'] and q['v'][0] == z['v'][0] for q in B): continue
            if any(q['v'][0] and not (key(q) and any(key(q) in m or m and m in key(q) for m in mine)) for q in B): z['all'] = 0; break
def ufix(u):
    """'타이어 단위: 천개, 타이어외 단위: 백만원'처럼 물건마다 단위가 다르면 어느 줄이 어느 것인지 몰라 비워요"""
    u = re.sub(r'(?:금액|수량) ?단 ?위\s*[:;] ?', '', u); return '' if re.search(r'단 ?위', u) else u
def again(L, i, j):
    """표 가운데 새 머리 줄('구 분 | 환자감시장치 외')이 나오는가"""
    c = [n_(q) for q in L[j].split('|')]; p = [n_(q) for q in L[i].split('|')]; return bool(re.fullmatch(r'구 ?분|품 ?명|품 ?목(?: ?명)?|제 ?품(?: ?명)?|사업 ?부문|사업소|설비 ?명', c[0])) and j > i + 2 and len(c) > 1 and not any(num0(q) for q in c) and (c[0] == p[0] or len(c) != len(p)) and j + 1 < len(L) and '|' in L[j + 1]
num0 = lambda q: val(q) is not None and not re.fullmatch(r'20\d\d', q)
def mid(L, j):
    """표 줄들 사이에 낀 제목 줄인가: 칸이 둘뿐이고 단위가 적혔고, 다음 줄은 칸이 더 많음"""
    c = [q.strip() for q in L[j].split('|')]; return len(c) <= 3 and re.search(r'단 ?위\s*[:;]', L[j]) and not re.match(r'\(?단 ?위', c[0]) and not any(val(q) is not None for q in c) and j + 1 < len(L) and L[j + 1].count('|') >= 2
def owner(t, w, R):
    """소제목의 회사 이름을 줄 이름 앞에. 이름에 이미 있거나 표가 회사마다 줄을 나눴으면 그대로"""
    k, n = w; f = proscope.ko; t = [q for q in t]
    if k not in ('co', 'lab') or not f(n) or any(f(n) in f(q) or len(f(q)) >= .7 * len(f(n)) and f(q) in f(n) for q in t) or any(COMP.search(q) for q in t): return t
    return t if k == 'lab' and not t else [n] + t
def read(text, me=''):
    L = [re.sub(r'^\(\s*수 ?량 ?[:;] ?(?=[^()|]{1,24}[,)])', '(단위 : ', l) for l in proscope.glue(prochk.foot(text)).split('\n')]; out = []; i = 0; pre = []; unit = ''; last = None; ent = ''; S = proscope.Scope(me, L); T_ = set()
    while i < len(L):
        if '|' not in L[i]:
            S.feed(L[i]); m = UNIT.search(L[i]); unit = m[1].strip() if m else unit if len(L[i]) < 5 else ''; pre.append(n_(L[i])); i += 1; continue
        j = i
        while j < len(L) and '|' in L[j] and not (j > i and (mid(L, j) or again(L, i, j))): j += 1   # 표 가운데 '(2) 전기 생산능력 | (단위 : GWh)' 가 나오면 거기서부터 새 표
        a = i
        for q in L[i:min(j, i + 3)]: S.feed(q)
        if j - a >= 3 and L[a].count('|') <= 2 and re.search(r'단 ?위\s*[:;]', L[a]) and L[a + 1].count('|') > L[a].count('|') and any(met(c) for c in L[a].split('|')):   # '(2) 가동률 | (단위 : 천톤)': 제목과 단위가 한 줄에 있는 표
            m = UNIT.search(L[a]); unit = m[1].strip() if m else unit; pre.append(n_(L[a].split('|')[0])); a += 1
        while a < j and re.search(r'기준일|단 ?위\s*[:;]', L[a]) and not any(met(c) and not UNIT.search(c) for c in L[a].split('|')): m = UNIT.search(L[a]); unit = m[1].strip() if m else unit; a += 1
        R = [[c.strip() for c in l.split('|')] for l in L[a:j]]
        if len(R) >= 2:
            P = title(pre, last); e = prochk.caption(L, i, a)[0]; ent = e or ('' if any(re.match(r'\s*(?:[\[<【■●◆]|[가-하]\. ?.{2,20}(?:부문|사업|공장)$)', q) and len(q) < 45 or (proscope.head(q) or ('',))[0] == 'div' for q in pre[-6:]) else ent)   # 회사나 사업 이름 제목은 다음 이름이 나올 때까지
            how = False   # 산출 방법을 보이려고 적은 표: 하루치 생산량이 한 해 실적으로 읽혀요
            for q in reversed(pre[-6:]):
                if re.search(r'산출 ?(?:방법|기준|근거)|산식', q) and not re.search(r'실적|가동[률율]', q): how = True
                if re.search(r'실적|가동[률율]|산출 ?(?:방법|기준|근거)', q): break
            hc = next((bool(re.search(r'산출 ?(?:방법|기준|근거)', q)) and not re.search(r'능력 ?(?:및|과|,|·)|단 ?위', q) for q in reversed(pre[-8:]) if re.search(r'산출 ?(?:방법|기준|근거)|실적|가동[률율]|생산 ?능력(?:\W|$)|단 ?위', q)), False) and any(z['m'] == 'cap' for z in out) and not any(met(c) == 'cap' for c in R[0] + R[1])   # 앞에 진짜 능력 표가 있고, 이 표는 그것을 셈하는 보기
            hc = hc or any(z['m'] == 'cap' for z in out) and sum(bool(re.search(r'표준|효율|작업 ?(?:시간|일수|월수)|가동 ?(?:시간|일수)|UPH|Cycle|설비 ?수|생산 ?설비$', c, re.I)) for c in R[0]) >= 2 and any(met(c) == 'cap' for c in R[0])
            W_ = S.now()
            for z in table(R, pre, ufix(unit), last, [q for q in L[j:j + 6] if '|' not in q]):
                if hc and z['m'] == 'cap': continue
                if how and z['m'] in ('out', 'ha') and not re.search(r'실 ?적', ' '.join(R[0] + R[1])): continue
                z['u0'] = unit + ',' + ' '.join(re.findall(r'단 ?위\s*[:;]?\s*([^)|\]]*)', ' '.join(' '.join(q) for q in R[:3]))); z['l'] += a; z['tb'] = i; z['ent'] = ent; z['co'] = list(W_); T_.add(W_ if W_[0] in ('co', 'lab') else ''); z['t'] = [ent] + z['t'] if z['t'] and re.fullmatch(r'(?:제? ?\d|[가-힣]{2,5} ?\d?) ?(?:공장|사업장|캠퍼스)', ent) and not any(proscope.nz(ent) in proscope.nz(q) for q in z['t']) and not any(PLACE.search(q) for q in z['t']) else z['t']; z['t'] = owner(z['t'], W_, R) if z['t'] or z.get('all') else []; out.append(z)
            ft = ' '.join(q for q in L[j:j + 3] if '|' not in q)[:240]; pf = re.search(r'(?:가동[률율].{0,24}?|^\W{0,3}(?:주 ?\d?\)? ?)?.{0,20}?)([가-힣A-Za-z0-9]{1,10} ?(?:설비|공장|라인|사업장|공정))(?:만)?(?:의|을|를)? ?기준', ft)
            if pf and not re.search(r'(?:전|각|국내|주요|보유|해당|당사|생산|모든|전체|현재) ?(?:설비|공장|라인|사업장|공정)$|^생산', pf[1]):
                for z in out:
                    if z['tb'] == i and z['m'] == 'rate' and not z['t']: z['dbt'] = '일부 설비 기준의 가동률'
            last = P; pre = []
            if re.search(r'단위', L[i]): unit = ''
        i = j
    for z in out:   # 자회사 표가 따로 있는 보고서에서 이 회사 표의 합계는 '모두'가 아니라 이 회사
        if z['t'] or not z.get('all'): continue
        if z['co'][0] == 'self' and any(T_): z['t'] = [z['co'][1] or me]
        elif z['co'][0] == 'lab': z['t'] = [z['co'][1]]
        elif z['co'][0] == 'div' and not re.fullmatch(r'\W*(?:주요 ?)?사업 ?부문\W*|.*(?:생산|현황|내용).*', z['co'][1]): z['t'] = [re.sub(r'^[\W\d]+|\s*[:：].*$', '', z['co'][1])]   # '■ 전자사업 부문' 아래의 합계
    for z in out: z['u'] = thousand(z['u'], z.pop('u0', ''))
    return link(out), L
def thousand(u, un):
    """표에는 '천캔'만 적혔는데 이름의 '(캔)'을 단위로 삼은 줄: 천을 되살려요"""
    f = lambda q: re.sub(r'ea$', '개', re.sub(r'\s', '', q).lower()); P = {f(p) for p in re.split(r'[,/]|수량|금액|[:：()]', un) if p.strip()}
    if not u or not P or f(u) in P or re.match(r'천|백만|만|억', u): return u
    H = [k for k in ('천', '백만', '만', '십만', '억') if k + f(u) in P]; return next(p.strip() for p in re.split(r'[,/]|수량|금액|[:：()]', un) if f(p) == H[0] + f(u)) if len(H) == 1 else u
def main(src, dst):
    import prorate2
    O = {}; n = collections.Counter()
    for f in sorted(os.listdir(src)):
        x = json.load(gzip.open(os.path.join(src, f), 'rt', encoding='utf-8')); ys = [k for k, r in x['reports'].items() if r.get('biz')]
        if not ys: continue
        y = max(ys); a = []; r2 = []
        for t, s in x['reports'][y]['biz'].items():
            if not t.startswith('3.'): continue
            r2 += prorate2.read(s, x['name'], int(y[:4])); r, L = read(s, x['name']); RW = prochk.foot(s).split('\n')
            for z in r:
                w = when(z['y'][0]) if z['y'] else None
                if w and w > 1900 and w < int(y[:4]): n['지난해 줄'] += 1; continue
                z['q'] = (RW[z['l']] if z['l'] < len(RW) and RW[z['l']].strip() else L[z['l']])[:300]; a.append(z)
        if a or r2: O[f[:6]] = {'name': x['name'], 'year': y, 'no': x['reports'][y].get('no'), 'p': a, **({'r2': r2} if r2 else {})}; n['가동률 표를 한 번 더 읽은 줄'] += len(r2)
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
