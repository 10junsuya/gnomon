"""매입 표에서 가장 큰 돈을 놓쳤나 (AI 없음). probuy, prostuff 와 따로 표를 훑어 올해 칸의 가장 큰 금액만 찾아요.
읽은 가장 큰 금액이 이것보다 훨씬 작거나, 읽은 매입액이 한 해 매출원가의 2%도 안 되면 '매입액이 큰 품목'이라고 말하지 않아요 (profact.py)"""
import re
import prochk, protidy
W1 = {'원': 1e-8, '천원': 1e-5, '만원': 1e-4, '백만원': 1e-2, '억원': 1}
UN = re.compile(r'단 ?위[^|\n]{0,14}?(백만 ?원|천 ?원|억 ?원|만 ?원|원)(?! ?/)|\((백만 ?원|천 ?원|억 ?원)\)')
NO = re.compile(r'Credit|\bCDS\b|천JPY|만기|이자율|USD ?/|Swap|파생|명목|미결제|갤런|가격|단가|시세|생산|가동|투자|장부|설비|면적|매출(?!원)|판매|수주|기초|기말|재고|취득|특수 ?관계|채권|인원|연구|수량')
TOT = re.compile(r'^(?:[<(]?(?:합|총|소)합?계|총매입|계$|.*(?:합|소|총)계\)?$)|계$|計|^순매입|조정|^매출원가')
YH = re.compile(r'(20\d\d)|제? ?(\d{1,3}) ?\(?당?기?\)? ?기')
sq = lambda s: re.sub(r'[\s\[\]]', '', s)
def tables(sec):
    L = prochk.join(sec); i = 0; pre = []; un = ''
    while i < len(L):
        if '|' not in L[i]:
            m = UN.search(L[i]); un = (m[1] or m[2]).replace(' ', '') if m else un if len(L[i]) < 6 else ''
            if L[i].strip(): pre = (pre + [L[i].strip()])[-2:]
            i += 1; continue
        a = i
        while i < len(L) and '|' in L[i]: i += 1
        T = L[a:i]; m = UN.search(' '.join(T[:3])); u = (m[1] or m[2]).replace(' ', '') if m else un; hd = ' '.join(T[:2]); ti = ' '.join(x[-60:] for x in pre); pre = []; un = ''
        if not re.search(r'매 ?입|구 ?입|구 ?매|조달', ti[-60:] + hd) and not (re.search(r'원 ?재 ?료', ti + hd) and re.search(r'금 ?액|비 ?[율중]', hd)): continue
        if u in W1 and not re.search(r'가격|단가|시세|Swap|파생|차입|대출', ti[-40:] + hd) and not NO.search(re.sub(r'생산 ?설비|판매관리비|생산 ?품목|생산 ?제품|매출 ?유형', '', hd)): yield u, T
def biggest(biz):
    """(억 원, 그 줄). '기타'와 합계 줄은 빼요"""
    b = (0, '')
    for t, s in biz.items():
        if not t.startswith('3.'): continue
        for u, T in tables(s):
            ys = [int(m[1] or m[2]) for l in T[:3] for x in l.split('|') for m in [YH.search(x)] if m and not re.search(r'\d,\d{3}', x)]; up = len(ys) > 1 and 5 < ys[0] < ys[-1]; tt = 99
            for l in T:
                C = [x.strip() for x in l.split('|')]
                if any(TOT.search(sq(x)) or '합계' in x for x in C[:3]): tt = max(len(C), tt if tt < 99 else 0); continue
                if len(C) <= tt < 99 and re.match(r'(?:국 ?내|수 ?입|해 ?외|내 ?수|원 ?재 ?료|부 ?재 ?료|상 ?품|외 ?자|내 ?자|외 ?주)', C[0]): continue   # 합계 아래에 딸린 줄
                tt = 99
                if any(re.match(r'기 ?타|그 ?외|토 ?지|건 ?물|노무비|인건비', x) for x in C[:4]): continue
                V = [x for x in C if re.match(r'^\(?-?\s*\d{1,3}(?:,\d{3})+(?:\D|$)|^(?:0|-|－)$', x) or re.match(r'^\d{1,3}(?:,\d{3})+(?=\d)', x)]
                if not V: continue
                x = V[-1] if up else V[0]
                for q in protidy.parts(x) or [re.sub(r'\([^)]*[$A-Z￥€][^)]*\)', '', x)]:
                    m = re.match(r'\(?-?\s*(\d{1,3}(?:,\d{3})+)', q); v = float(m[1].replace(',', '')) * W1[u] if m else 0
                    if v > b[0]: b = (v, l)
    return b
def cogs(row):
    """prokr.js 의 회사 줄에서 지난 사업연도 네 분기의 매출원가(억). 12월 결산만"""
    if not row or len(row) < 8 or row[4] != '12': return None
    v = [r[1] for r in row[7][-7:-3] if r and len(r) > 1 and r[1] is not None]; return sum(v) if len(v) == 4 and sum(v) > 0 else None
