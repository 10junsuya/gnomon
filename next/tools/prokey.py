#!/usr/bin/env python3
"""3분기보고서의 '6. 주요계약' 표에서 사고파는 계약의 상대 → key.json.gz {종목: {no, r: [[상대, 종목코드, 계약 이름, 기간, 쪽, 원문]]}}   (AI 없음)
서울도시가스의 한국가스공사(천연가스수급계약), 흥국에프엔비의 이마트와 BGF리테일. 쪽: 'b' 사 오는 계약이 이름으로 뚜렷한 것, '' 어느 쪽인지 단정하지 않는 것
python3 prokey.py <3분기보고서 폴더> <나갈 파일>       python3 prokey.py --test"""
import gzip, json, os, re, sys
import prosaleq as Q
sp = lambda s: re.sub(r'\s+', ' ', s or '').strip(' -*·')
WHO = re.compile(r'^(?:[①-⑩\d.]*\s*)?(?:주요 ?)?(?:계약|거래) ?(?:상대(?:방|처|자|회사)?|처|업체|회사)(?:명)?$|^(?:거래처|상대방|상대처|매입처|공급처|공급업체|판매처)(?:명)?$')
WHAT = re.compile(r'내용|목적|계약 ?명|계약 ?구분|계약 ?종류|계약의? ?유형|계약 ?형태|^구 ?분$|품 ?목|비 ?고|제 ?품|상 ?품|대상')
TERM = re.compile(r'기간|체결|종료|만료|계약 ?일|시기|날짜|일자')
YES = re.compile(r'공급|수급|납품|판매|구매|매입|대리점|총판|위탁 ?(?:생산|제조|가공)|임가공|OEM|ODM|유통|임대차|임대|물품|수출|수입|도급')
NO = re.compile(r'주식|지분|증자|사채|감사|차입|대출|신탁|보증|합병|분할|특허|라이[선센]스|기술 ?(?:이전|도입)|노하우|양수|양도|연구|임상|금융|투자|펀드|경영지원|브랜드|상표|전산|보험|자문|개발|M&A|합작|MOU|양해각서|사업권|독점|판권|허가|콘텐츠|방영|영화|소프트웨어|사무실|사무소|본사 ?(?:건물|임)|창고|차량|토지|부지|리스|자산 ?(?:매각|매입|관리|보관)|수수료|부동산 ?(?:매매|매입)|업무 ?대행|상계|우선매수권|채권')
BUY = re.compile(r'수급 ?계약|(?:원|부|원부)(?:재)?료[^|]{0,14}(?:공급|구매|구입|매입|조달)|(?<!판매)구매 ?(?:계약|약정)|매입 ?(?:계약|약정)|공급 ?받|상품 ?매입|물품 ?매입')
BADW = re.compile(r'^(?:유통|합 ?계|소 ?계|해당 ?사항|없음|상동|비공개|상기|주\d?\)|\d+$|기타|국내|해외|개인|다수|각 ?\S*사$|미공개|[A-Z가-하] ?사$)|영업 ?비밀|비밀 ?유지|고객사?$|거래처$|업체$|(?:개발|제약|글로벌|다국적|전문) ?(?:\S+ ?)?(?:기업|회사|제약사)$|제약기업$')
YR = re.compile(r"(?<!\d)(20\d\d|'?\d\d)\s*[.년/\-]\s*(\d{1,2})")
def ended(t):
    """기간의 끝이 2026년 9월 앞이면 끝난 계약. 자동 연장이라고 적었거나 끝을 모르면 산 것으로"""
    if re.search(r'자동 ?(?:연장|갱신)|연장|갱신|이후|무기한|현재', t) or not re.search(r'[~∼～\-–]|까지|종료|만료', t): return False
    Y = [(int(a), int(b)) for a, b in re.findall(r'(20\d\d)\s*[.년/\-]\s*(\d{1,2})', t)] or [(int(a.strip("'")) + (2000 if len(a.strip("'")) == 2 else 0), int(b)) for a, b in YR.findall(t)]; Y = [y for y in Y if 1990 < y[0] < 2100 and 1 <= y[1] <= 12]; return len(Y) > 1 and max(Y) < (2026, 9)
D8 = r'(?:20\d\d|19\d\d) ?[.년/\-] ?\d{1,2}(?: ?[.월/\-] ?\d{1,2})?(?: ?일)?\.?'
def when(h, C):
    """화면에 보일 계약 기간: '2025.02.01 ~ 2026.12.31' 또는 '2025.09.08 체결, 2027.06.30까지'. 두 날짜가 칸 안에서 붙었으면 떼고, 날짜가 아니면 비운다"""
    a = e = ''
    for i, c in enumerate(C):
        if not TERM.search(h[i]): continue
        G = [re.sub(r'[년월/\-] ?', '.', re.sub(r' |일$|\.$', '', x)).rstrip('.') for x in re.findall(D8, c)]; G = [x for x in G if 1 <= int(x.split('.')[1]) <= 12]
        if re.search('종료|만료', h[i]) and not re.search('체결|기간', h[i]): e = G[-1] if G else e; continue
        m = re.search(r'[~∼～–]|부터| - |\d-20', c)
        if m and len(set(G)) > 1: return f'{G[-2]} ~ {G[-1]}'
        if m and G: return f'{G[-1]}부터' + (', 자동 연장' if re.search('자동 ?(?:연장|갱신)', c) else '')
        if G: a = a or G[0]
        elif re.fullmatch(r'\d+ ?(?:년|개월)(?: ?\([^)]*\))?', c): e = e or c
    return f'{a} 체결' * bool(a) + (', ' if a and e else '') + (e + '까지' if re.match(r'\d{4}\.', e) else e)
def read(x):
    O = []; H = None
    for l in x.split('\n'):
        if '|' not in l: H = None if len(l.strip()) > 1 else H; continue
        C = [sp(c) for c in l.split(' | ')]; w = [i for i, c in enumerate(C) if WHO.match(c)]
        if len(w) == 1 and len(C) >= 3 and sum(bool(WHAT.search(c)) for i, c in enumerate(C) if i != w[0]): H = (C, w[0]); continue
        if not H or len(C) != len(H[0]): continue
        h, k = H; n = re.sub(r'\s*(?:\(주\d\)|(?<!\()주\d?\)|\(\*\d?\)|\*+)$', '', C[k]); tx = ' | '.join(c for i, c in enumerate(C) if i != k); what = [c for i, c in enumerate(C) if i != k and WHAT.search(h[i]) and not TERM.search(h[i]) and not re.search('경과|상태|지역|국가', h[i]) and c]; term = [f'{h[i]} {c}' for i, c in enumerate(C) if TERM.search(h[i]) and c and re.search(r'\d', c)]
        q = ' '.join(what); n = re.sub(r'(?<=[가-힣]{2})㈜(?=[가-힣]{2})', '㈜, ', n)
        if not any(YES.search(c) and (not re.search('전역|지역', c) or '계약' in c or len(what) == 1) for c in what): continue
        if not (2 <= len(re.sub(r'\W', '', n)) and len(n) <= 40) or BADW.search(n) or not YES.search(q) or NO.search(q) or re.search(r'해지|종료됨|만료됨|계약 ?종료(?!일)|코로나|긴급 ?수출|공급 ?완료|납품 ?완료', tx): continue
        end = next((c for i, c in enumerate(C) if re.search('종료|만료', h[i]) and YR.search(c)), None); y9 = YR.search(end) if end else None
        if ended(' ~ '.join(term)) or y9 and not re.search('연장|갱신', tx) and (int(y9[1].strip("'")) + (2000 if len(y9[1].strip("'")) == 2 else 0), int(y9[2])) < (2026, 9): continue
        O.append([n, min(sorted((c for c in what if YES.search(c) and (not re.search('전역|지역', c) or '계약' in c or len(what) == 1)), key=len), key=len)[:70], when(h, C), 'b' if BUY.search(q) else '', l.strip()[:400]])
    seen = set(); return [o for o in O if not ((o[0], o[1]) in seen or seen.add((o[0], o[1])))]
# 표가 아니라 글에 '누구의 국내 대리점, 총판'이라고 적은 곳: 물건을 사 오는 곳이 뚜렷한 문장만 손으로 골랐어요. 새 보고서에 그 말이 없으면 안 써요
DEAL9 = {'013000': [('SABIC INNOVATIVE PLASTICS', r'SABIC INNOVATIVE PLASTICS 국내 ?대리점', '플라스틱 원료, 국내 대리점')], '002020': [('IBM', r'IBM 국내 총판', '국내 총판')], '045510': [('Fujitsu', r'Fujitsu의 한국 총판', '자회사 자엔시스가 한국 총판')], '370090': [('ADLINK', r'ADLINK 한국 총판', '한국 총판')],
    '051380': [('Intel', r'Intel의 국내 대리점', '국내 대리점'), ('Seagate', r'Seagate의 국내 대리점', '국내 대리점')], **{c: [(n, r'삼성전자 및 삼성디스플레이, 삼성전기, 삼성SDI 등의 국내 대리점', '전자부품, 국내 대리점') for n in ('삼성전자', '삼성디스플레이', '삼성전기', '삼성SDI')] for c in ('031330', '037460')}}
def main(src, dst):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); O = {}
    for f in sorted(os.listdir(src)):
        if not f.endswith('.txt.gz'): continue
        s = gzip.open(os.path.join(src, f), 'rt', encoding='utf-8', errors='replace').read(); a = s.find('\n=== ', 9); s = s[:a] if a > 0 else s; m = re.search(r'rcpNo=(\d{14})', s[:400])
        x = next((v for t, v in Q.body(s).items() if t[:2] == '6.'), None); R = read(x) if x else []
        for n, p, w in DEAL9.get(f[:6], []):
            g = re.search(r'[^.\n|]{0,160}' + p + r'[^.\n|]{0,160}', s)
            if g and n not in [r[0] for r in R]: R.insert(0, [n, w, '', 'b', g[0].strip()])
        if R: O[f[:6]] = {'no': m[1] if m else '', 'r': R[:12]}
    json.dump(O, gzip.open(dst, 'wt', encoding='utf-8'), ensure_ascii=False); print('주요계약', len(O), '곳', sum(len(v['r']) for v in O.values()), '줄, 사 오는 것', sum(any(r[3] == 'b' for r in v['r']) for v in O.values()))
def test():
    a = read('구분 | 계약일(기간) | 내용 | 계약상대방\n수급계약 | 2012.06.22 ~ 2026.11.30 | 천연가스수급계약 | 한국가스공사\n공급계약 | 2020.01.01 ~ 2024.12.31 | 도시가스 공급 | 대한전선\n감사 | 2025.01 | 외부감사 계약 | 삼일회계법인'); assert len(a) == 1 and a[0][0] == '한국가스공사' and a[0][3] == 'b', a
    a = read('계약상대방 | 체결시기 | 계약기간 | 계약내용\n이마트(자회사 포함) | 2016.03 | 2026.01∼2026.12 | PL상품NB제품 공급계약'); assert a and a[0][3] == '' and '2026.12' in a[0][2], a; print('시험 통과')
if __name__ == '__main__': test() if sys.argv[1:] == ['--test'] else main(*sys.argv[1:3])
