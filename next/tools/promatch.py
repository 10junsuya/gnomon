"""'고객 J', 'A사'처럼 가린 큰 고객의 이름을 같은 보고서의 특수관계자 거래표에서 찾아요 (AI 없음).
고객 표의 금액과 특수관계자에게 판 금액이 끝자리까지 같을 때만 이어요. 금액으로 이은 것이라 화면에서도 그렇게 말해요"""
import re
n_ = lambda s: re.sub(r'\s+', ' ', s).strip()
MASKED = re.compile(r'고객|거래 ?처|매출 ?처|^[A-Z가-하]{1,2} ?(?:사|社|회사|기업|업체|법인|그룹)?$|업체 ?[A-Z]|^[A-Z] (?:회사|기업|업체)|외부|%')
NUM = re.compile(r'\d{1,3}(?:,\d{3})+')
GEN = re.compile(r'^[\s\d.,()%~\-－"〃]*$|관계|종속|지배|합 ?계|소 ?계|총 ?계|매출|매입|수익|비용|거래|기간|제품|상품|용역|서비스|당분기|전분기|당기|누적|3개월|구 ?분|범주|기타$|^기 ?타|^\d{4}|단위|공시|주요 ?경영진|임직원|개인|채권|채무|배당|이자|원재료|재화|판매|대규모|그 ?밖|부문|사업|해당|도급|공사$|임대|영향력|제작|계약|수주|프로젝트|국내|해외|수출|\d{3}|^[\s\-]*(?:한국|대한민국|중국|미국|일본|인도|베트남|유럽|북미|중남미|남미|아시아|미주|중동|프랑스|독일|영국|러시아|대만|홍콩|싱가포르|태국|인도네시아|멕시코|브라질|폴란드|터키|튀르키예|호주|캐나다)$')
LAW = re.compile(r'㈜|\(주\)|\(유\)|주식회사|유한|Ltd|LTD|Inc|INC|Corp|CORP|Co\b|CO\b|LLC|GmbH|S\.A|B\.V|Pte|PTE|법인|공사$|조합')
key = lambda s: re.sub(r'㈜|\(주\)|주식회사|\(\*?\d*\)|\(주\d\)|[\s.,*]', '', s).lower()
clean = lambda s: re.sub(r'(?<=[가-힣)]) \d$|와 그 ?(?:의 )?종속 ?(?:기업|회사)들?$', '', n_(re.sub(r'\((?:\*+\d*|주\d+|\*?\d+|대주주)\)|\*+\d*$|\(구[ ,.:)][^)]*\)?', '', s)))
def name(cells, me):
    """줄에서 회사 이름 칸 하나. 뜻이 갈리면 None"""
    C = [clean(x) for x in cells]; C = [x for x in C if x and not GEN.search(x) and 2 < len(x) < 70 and key(x) != key(me)]
    if len(C) > 1: C = [x for x in C if LAW.search(x)] or C
    return C[0] if len({key(x) for x in C}) == 1 else None
def find(text, top, me):
    """→ [[고객 차례, 이름, 원문 줄]]"""
    L = text.split('\n'); S = [i for i, l in enumerate(L) if l.startswith('=== ')]; L = L[S[0] if S else 0:S[1] if len(S) > 1 else len(L)]; out = []
    for k, r in enumerate(top):
        if len(r) < 4 or r[1] is None or not MASKED.search(r[0]) or LAW.search(r[0]): continue
        V = {y for y in NUM.findall(r[3]) if len(y) >= 7 and any(abs(float(y.replace(',', '')) * u - r[1]) <= max(.06, r[1] * 1e-4) for u in (1e-8, 1e-5, 1e-2))}
        H = {}
        for y in V:
            rx = re.compile(r'(?<![\d,.])' + re.escape(y) + r'(?![\d,])')
            for i, l in enumerate(L):
                if '|' not in l or not rx.search(l): continue
                c = [x.strip() for x in l.split('|')]; j = next((q for q, x in enumerate(c) if rx.fullmatch(x)), None)
                if j is None: continue
                a = i
                while a > 0 and '|' in L[a - 1] and i - a < 60: a -= 1
                head = ' '.join(L[max(0, a - 3):a + 3]); near = ' '.join(L[max(0, a - 14):i])
                if not re.search(r'특수 ?관계|관계 ?기업|대주주|계열 ?회사', near) or re.search(r'주요 ?고객|10 ?%|채권|채무|미수|요약|자산 ?\||부채 ?\||대여|차입|잔액', head): continue
                q = name(c[:j], me)
                if not q and re.search(r'매출|수익|판매|제공', ' '.join(c[:j])):   # 회사가 머리에 가로로 놓인 표
                    for h in range(i - 1, max(a, i - 9) - 1, -1):
                        d = [x.strip() for x in L[h].split('|')]
                        if len(d) >= 3 and sum(bool(LAW.search(x)) for x in d) >= 2:
                            t = d[j] if len(d) == len(c) else ''
                            if t: q = name([t], me)
                            break
                if q: H.setdefault(key(q), (q, n_(l)[:260]))
        if len(H) > 1:   # '삼성전자'와 '삼성전자와 그 종속기업'처럼 한 이름이 다른 이름을 품으면 긴 쪽
            z = max(H, key=len); H = {z: H[z]} if all(h in z for h in H) else {}
        if len(H) == 1: q = next(iter(H.values())); out.append([k, q[0], q[1]])
    N = [key(o[1]) for o in out]; return [o for o in out if N.count(key(o[1])) == 1]
