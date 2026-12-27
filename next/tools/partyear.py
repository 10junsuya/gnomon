#!/usr/bin/env python3
"""한 해가 아닌 해: 나뉘거나 새로 세워져 사업보고서의 이번 해나 앞 해가 1월 1일에 시작하지 않는 회사 → {종목: {해: [시작 달, 시작 날, 근거]}}
한 달치 숫자를 한 해 숫자와 견줘 +1156%라고 말하지 않기 위한 것(GS피앤엘 2024년 12월 1일). profact.py 가 읽는다. 시험: python3 -B partyear.py --test
12월에 끝나는 해만 본다. 1월 1일(또는 2일)에 시작하는 같은 해의 표가 하나라도 있으면(합병 뒤의 회사 따위) 한 해로 본다"""
import re, sys
P = re.compile(r"(20\d\d)\s*(?:년|[.\-/])\s*0?(\d{1,2})\s*(?:월|[.\-/])\s*0?(\d{1,2})\s*일?\s*(?:\([^)]{0,8}\)\s*)?(?:[~∼～\-–]|부터)\s*(20\d\d)\s*(?:년|[.\-/])\s*0?12\s*(?:월|[.\-/])\s*0?31(?!\d)")
def years(text, last):
    n = {}; ev = {}
    for m in P.finditer(text):
        y, a, b, z = m[1], int(m[2]), int(m[3]), m[4]
        if y != z or y not in (str(last), str(last - 1)) or not 1 <= a <= 12 or not 1 <= b <= 31: continue
        # 표의 머리나 기수 옆에 있는 때만: '제 1 기(2024.12.1 ~ 2024.12.31)', '전기(…)', '당기'
        near = text[max(0, m.start() - 16):m.start()]
        if not re.search(r'기\s*\)?\s*[(\[:]?\s*$|기\s*말?\s*[|(]?\s*$|^\s*$|\|\s*$', near): continue
        d = n.setdefault(y, {}); d[a, b] = d.get((a, b), 0) + 1; ev.setdefault((y, a, b), re.sub(r'\s+', ' ', text[max(0, m.start() - 16):m.end() + 1]).strip())
    out = {}
    for y, d in n.items():
        if any(a == 1 and b < 5 for a, b in d): continue
        (k, c) = max(d.items(), key=lambda x: x[1])
        if c >= 2 and len(d) == 1: out[y] = [*k, ev[(y, *k)]]
    return out
B = re.compile(r"(?:당사|회사|지배기업|" "\\S{2,12})(?:는|은)\\s[^.\\n]{0,70}?(20\\d\\d)\\s*년\\s*(\\d{1,2})\\s*월\\s*(\\d{1,2})\\s*일[^.\\n]{0,90}?(?:(?:단순|인적|물적)\\s*분할[^.\\n]{0,40}?(?:신설|설립)|인적\\s*분할\\s*(?:되어|되었|하여))")
def born(biz, last, first):
    """'당사는 2024년 7월 1일을 분할기일로 하여 …에서 인적분할되어 신설되었습니다' + 우리가 받은 첫 분기가 그 분기일 때만 (HS효성, 한화비전). first: 첫 분기 '2024Q3'"""
    m = first and next((m for m in B.finditer(biz) if m[1] in (str(last), str(last - 1))), None)
    if not m or '자회사' in m[0] or '종속' in m[0]: return {}
    y, a, b = m[1], int(m[2]), int(m[3])
    return {y: [a, b, re.sub(r'\\s+', ' ', m[0])[:120]]} if (a, b) > (1, 5) and first == f'{y}Q{(a + 2) // 3}' else {}
if __name__ == '__main__' and '--test' in sys.argv:
    assert years('제 1 기(2024.12.1 ~ 2024.12.31) a 전기(2024.12.1~2024.12.31) 당기(2025.1.1~2025.12.31)', 2025)['2024'][:2] == [12, 1]
    assert years('제 1 기(2024.12.1 ~ 2024.12.31) 전기(2024.1.1~2024.12.31) 전기(2024.12.1~2024.12.31)', 2025) == {}
    assert years('계약기간 2024.12.1 ~ 2024.12.31 계약기간 2024.12.1 ~ 2024.12.31', 2025) == {}
    assert born('당사는 2024년 7월 1일을 기해 (주)효성으로부터 인적분할되어 지주회사로', 2025, '2024Q3')['2024'][:2] == [7, 1]; assert born('당사는 2024년 5월 2일을 기해 일반건강기능식품 부문을 물적분할 하였습니다', 2025, '2024Q2') == {}; assert born('당사는 2024년 7월 1일 인적분할되어', 2025, '2021Q1') == {}
    print('partyear 시험 6개 통과')
elif __name__ == '__main__':
    import glob, gzip, json, os
    for f in sorted(glob.glob(sys.argv[1] + '/*.json.gz')):
        t = gzip.open(f, 'rt', encoding='utf8').read(); z = years(t, 2025)
        if z: print(os.path.basename(f)[:6], json.loads(t).get('name'), z)
