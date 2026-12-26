"""사업보고서 글에서 바로 찾기: 업종 표와 매출 품목에 없는 말(주차장, 만두, 안경, 장례)을 그 회사가 하는 일로 적은 회사를 찾는다. public/findt.js
쓰는 법: python3 tools/profindt.py <사업보고서 글 폴더(corpus/kr)>
넣는 것: '사업의 개요, 주요 제품, 매출'에서 ① 제품과 매출 표의 이름 칸 ② 만들다, 팔다, 운영하다 같은 말의 바로 앞. 스쳐 지나간 말(고객 이름, 시장 이야기, 비유)은 넣지 않는다
꼴: {n: 회사 코드들, t: {낱말: '회사번호(2)+점수(1)+문장번호(1)' 이어 붙임}, s: [회사마다 근거 문장들]}"""
import sys, os, re, json, gzip, collections
H = os.path.dirname(os.path.abspath(__file__)); PUB = H + '/../public/'; D36 = '0123456789abcdefghijklmnopqrstuvwxyz'
WORD = re.compile(r'[가-힣]+'); JO = re.compile(r'(?:으로써|으로서|에서는|으로|에서|에게|까지|부터|이며|이고|과의|와의|들의|들을|들이|에는|은|는|을|를|의|에|와|과|로|도|만|등|들|이|가)$')
DO = r'(?:제조|생산|판매|운영|공급|개발|유통|가공|제작|수입|임대|시공|대여|제공|재배|사육|양식|서비스|사업|영위|취급|납품|수출|출시|매장|브랜드|전문)'
MAIN = re.compile(r'(?:당사|회사|지배기업|연결실체|종속회사|자회사|㈜|\(주\)|주식회사|부문|사업부)'); PASS = re.compile(r'매출처|거래처|고객사|납품처|수요처|경쟁|시장 ?(?:규모|동향|상황|전망)|업계|정부|국내외 ?시장|소비자|전방산업|경기 ?변동|계절|예를 ?들|처럼|같은 ?날|성장률|규제|법률|원재료|매입처|수요가|수요는|수요의|선호|트렌드|세계|글로벌 ?시장|인허가|관련 ?법|방지하|확산되|착용|타격|사육하고 있|투자 ?재원|~에 사용')
STOP = set('사업 제품 상품 기타 매출 서비스 제조 생산 판매 유통 개발 공급 운영 부문 회사 당사 국내 해외 시장 고객 관련 주요 전문 종합 일반 다양 각종 최고 최대 신규 기존 자체 통해 위해 기반 중심 경쟁력 품질 기술 연구 확대 강화 지속 성장 수출 내수 합계 소계 총계 비중 금액 품목 구분 용도 특징 내용 현황 실적 전략 계획 목표 영향 증가 감소 가격 변동 추이 비율 당기 전기 제조업 서비스업 도매업 소매업 도소매 부품 소재 장비 설비 기계 기기 장치 시스템 솔루션 플랫폼 프로젝트 업체 기업 산업 분야 업종 자회사 종속회사 지배회사 계열사 본사 지점 공장 연결 별도 내부거래 조정 수익 이익 비용 자산 투자 지분 계약 수주 납품 원재료 재료 원료 매입 가능 필요 사용 이용 적용 활용 제공 구성 보유 확보 진행 추진 수행 등록 출시 영위 취급 이하 이상 미만 초과 포함 제외 위탁 임가공 용역 도급 하청 수수료 로열티 라이선스 상표 브랜드 매장 대리점 직영 온라인 오프라인 고객사 거래처 협력사 소비자 사용자 가정 가정용 산업용 업무 업무용 대형 소형 중형 고급 저가 고가 세계 글로벌 한국 중국 미국 일본 유럽 베트남 인도 아시아 서울 경기 부산 지역 전국 현지 법인 주식 보통주 사항 부분 전체 모두 대부분 하나 여러 가장 특히 또한 따라 대한 대해 의한 인한 위한 통한 관한 있는 있으 하는 되는 않는 없는 새로운 다른 같은 이러한 그러나 따라서 현재 최근 향후 매년 매월 분기 연간 년도 상반기 하반기 전년 금년 작년 올해'.split())
def words(s):
    for m in WORD.finditer(s):
        w = m[0]; yield w
        for _ in range(2):
            z = JO.sub('', w)
            if z == w or len(z) < 1: break
            w = z; yield w
ONE1 = set('빵떡김꽃술책옷쌀콩껌캔칼컵펜꿀잼죽묵엿')
CUST = re.compile(r'매출처|거래처|고객|발주처|납품처|판매 ?경로|판매 ?방법|판매 ?조직|수주일|계약일|경쟁|대리점|→')
def chunks(ln, n=66):
    """긴 문장을 낱말 사이에서 자른다"""
    out = []; cur = ''
    for w in re.split(r'(?<=[ ,/·|])', ln):
        if len(cur) + len(w) > n and cur: out.append(cur.strip()); cur = ''
        cur += w
    if cur.strip(): out.append(cur.strip())
    return out
def main(src):
    s = open(PUB + 'prokr.js', encoding='utf-8').read(); co = json.loads(s[s.index('{'):].rstrip().rstrip(';'))['co']; CO = sorted(co); NAMES = {re.sub(r'\(주\)|\s', '', v[0]) for v in co.values()}
    HIT = []; RAW = collections.Counter(); KIND = collections.defaultdict(set); have = 0; df = collections.Counter()
    for ci, c in enumerate(CO):
        f = os.path.join(src, c + '.json.gz'); D = {}; HIT.append((D, collections.Counter()))   # D: 토막 → {낱말: 점수}
        if not os.path.exists(f): continue
        x = json.load(gzip.open(f, 'rt', encoding='utf-8')); ys = [k for k, r in x['reports'].items() if r.get('biz')]
        if not ys: continue
        have += 1; seen = set(); N = HIT[-1][1]; me = re.sub(r'\(주\)|㈜|\s', '', co[c][0]); my = set()
        for k, t in x['reports'][max(ys)]['biz'].items():
            if k[:1] not in '124': continue
            for ln in re.split(r'\n|(?<=다)\. ?|(?<=[음함됨])\. ', t):
                ln = re.sub(r'\s+', ' ', ln).strip()
                if len(ln) < 2 or ln in seen: continue
                seen.add(ln); row = ln.count(' | ') > 0 or ln.count(' / ') > 1
                for w in WORD.findall(ln): N[w] += 1
                for q in re.split(r' \| | ?[,/·ㆍ] ?', ln):
                    if re.fullmatch(r'[가-힣]{1,8}', q): KIND[q].add('칸')
                if row:
                    if k[:1] == '1' and not re.search(DO, ln) or CUST.search(ln): continue
                    name = ', '.join(q.strip() for q in re.split(r' \| ', ln) if q.strip() and not re.fullmatch(r'[\d,.()%\s\-–△▲~]*', q.strip()))
                    for z in chunks(name)[:3]:
                        for w in {q for g in WORD.finditer(z) if not (g.start() and z[g.start() - 1].isdigit()) for q in words(g[0])}: D.setdefault(z, {})[w] = 4 if re.search(r'\d', ln) else 3
                else:
                    if PASS.search(ln) and not re.search(r'(?:당사|회사|지배기업|연결실체|종속|㈜|\(주\)|주식회사)[^.]{0,60}' + DO, ln): continue
                    M = [q.start() for q in re.finditer(DO, ln)]; pos = 0
                    for z in chunks(ln):
                        o = ln.find(z, pos); pos = o + len(z)
                        for g in WORD.finditer(z):
                            if g.start() and z[g.start() - 1].isdigit(): continue
                            e = o + g.end(); y = next((y for y in M if y >= e), None); gap = 99 if y is None else y - e   # 만들거나 판다는 말이 바로 뒤에 있거나, 그 말로 끝나는 나열 안에 있을 때만
                            ls = gap > 6 and any(e < q <= e + 110 and re.match(r'(?:류|외|제품)?(?:,|·|ㆍ|/| 및 |와 |과 )[^.]*(?:등|및)[^.]{0,24}$', ln[e:q]) for q in M)
                            if gap <= 16 or ls or re.search(r'(?:제품|품목|상품|사업)(?:으로는|은|는|으로) [^.]{0,40}$', ln[max(0, o + g.start() - 50):o + g.start()]):
                                for w in set(words(g[0])): D.setdefault(z, {})[w] = max(D.get(z, {}).get(w, 0), 3 if gap <= 6 or ls else 2)
        for z, W in list(D.items()):
            for w in list(W):
                if w in STOP or w in NAMES or len(w) > 8 or (len(w) < 2 and w not in ONE1) or w in me or me in w or len(w) > 2 and w[-1] in '하되' or re.search(r'(?:[을를]|[사오가나]는|하는|하고|하여|되는|있는|합니다|입니다|됩니다|하며|으며|습니다|하기|된|한)$', w): del W[w]
            my |= set(W)
        df.update(my)
        for w in {q for t in N for q in words(t)}: RAW[w] += 1
        for t in N:
            m = re.fullmatch(r'([가-힣]{1,8}?)(을|를|은|는|이|가|의|와|과|및|으로|로|에)', t)
            if m: KIND[m[1]].add({'를': '을', '는': '은', '가': '이', '과': '와', '로': '으로'}.get(m[2], m[2]))
    drop = {w for w in df if JO.sub('', w) != w and df.get(JO.sub('', w), 0) >= df[w]}
    ok = lambda w: w not in drop and df[w] <= 220 and RAW[w] <= 420 and ('칸' in KIND[w] or len(KIND[w]) > 2)   # 이름씨만: 토씨를 여럿 달고 나오거나 표의 한 칸을 혼자 차지한 말. 흔한 말은 뺀다
    T = collections.defaultdict(list); S = []
    for ci, (D, N) in enumerate(HIT):
        val = {}; keep = []
        for z, W in D.items():
            for w, v in W.items():
                if ok(w): val[w] = max(val.get(w, 0), v + min(sum(n for q, n in N.items() if w in q) if df[w] < 60 else N[w], 31))
        left = set(val)
        for _ in range(10):
            b = max(D, key=lambda z: sum(val[w] / (3 + df[w]) ** .5 for w in D[z] if w in left), default=None)
            if b is None or not any(w in left for w in D[b]): break
            keep.append(b); left -= set(D[b])
        S.append(keep); got = set()
        for j, z in enumerate(keep):
            for w in D[z]:
                if ok(w) and w not in got: got.add(w); T[w].append((ci, val[w], j))
        for w, v in val.items():   # 문장 자리를 못 얻은 낱말은 근거 문장 없이 번호 35로
            if w not in got and v >= 5 and df[w] <= 90 and N[w] > 1: T[w].append((ci, v, 35))
    out = {}
    for w, L in T.items():
        if len(L) == 1 and len(w) > 5: continue
        out[w] = ''.join(D36[ci // 1296] + D36[ci // 36 % 36] + D36[ci % 36] + D36[min(35, v)] + D36[j] for ci, v, j in sorted(L, key=lambda z: -z[1])[:80])
    J = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')); r = {'n': CO, 't': out, 's': S}
    print('글이 있는 회사', have, '낱말', len(out), len(J(out).encode()) / 1e6, '문장', sum(map(len, S)), len(J(S).encode()) / 1e6)
    return r, J
if __name__ == '__main__':
    r, J = main(sys.argv[1]); p = PUB + 'findt.js'; open(p + '.new', 'w', encoding='utf-8').write('window.PROFINDT=' + J(r) + ';'); os.replace(p + '.new', p); print(os.path.getsize(p) / 1e6, 'MB')
    for q in sys.argv[2:]:
        z = r['t'].get(q, ''); print('##', q, len(z) // 5)
