#!/usr/bin/env python3
"""표의 칸이 없는 '투자판단 관련 주요경영사항', '기타 경영사항'에서 회사가 이름을 붙여 적은 금액을 읽는다 → src/evamt.json
{co: {접수번호: [억 원, 원문의 이름, 갈래 con 계약 | inv 사거나 넣는 돈 | loan 빌리거나 보증하는 돈 | end 해지, 최대인가, 돌려주지 않는 계약금(억, 없으면 0), 원문 조각, 다른 회사와 함께 개발하는가]}}
이름(계약금액, 투자금액 …) 바로 뒤의 원화만 읽고, 외화는 회사가 괄호에 적은 원화가 있을 때만 읽는다. 전체와 이 회사 몫이 같이 있으면 이 회사 몫. 하나라도 어긋나면 비운다
python3 -B tools/evamt.py <events-doc-kr> [--show]"""
import gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); PUB = H + '/../public/evx/'
KIND = [('end', r'해지 ?금액'),
  ('con', r'총 ?계약 ?금액|계약 ?예정 ?금액|계약 ?금액|계약 ?규모|공사 ?예정 ?금액|공사 ?금액|낙찰 ?금액|투찰 ?금액|수주 ?금액|공고 ?금액|추정 ?금액|기술 ?도입 ?총 ?금액|거래 ?금액|정산 ?예정 ?금액'),
  ('inv', r'총 ?투자 ?금액|투자 ?금액|출자 ?금액|출자 ?약정 ?총액|취득 ?예정 ?금액|취득 ?금액|인수 ?대금|인수 ?금액|양수 ?가액|양수 ?금액|총 ?매매 ?대금|매매 ?대금|양수도 ?대금|양수도 ?금액|처분 ?금액|매각 ?금액'),
  ('loan', r'자금보충 ?약정 ?금액|채무 ?보증 ?금액|보증 ?금액|약정 ?금액|대출 ?금액|차입 ?금액|발행 ?금액|발행 ?예정 ?금액|(?:권면|전자등록)[^:|]{0,10}총액')]
LAB = re.compile(r'(?<![가-힣])(?:' + '|'.join(f'(?P<{k}>{r})' for k, r in KIND) + r')\s*(?:\([^)]{0,24}\))?\s*(?:[:：]|\|)\s*')
NO = re.compile(r'기부|출연|후원|국책|과제|소각|매수청구|주식 ?병합|정관|보도|풍문|시황|연회비|격려금|임상시험|품목허가|특허|배당|조회|소송|청산|처분에 ?따른|보유현황|영향평가|지연|기한이익|연체|상환|자본잠식|회생|파산|가압류|수령|청구|정산')
W = r'(?:금|약|총|최대|원화|한화|\s|₩|KRW)*'
MON = r'(?:(?P<a>\d[\d,.]*)\s*조\s*)?(?:(?P<b>\d[\d,.]*)\s*(?P<u>억|백만|천만)\s*)?(?:(?P<c>\d{1,3}(?:,\d{3}){2,})\s*)?원'
def won(m):
    f = lambda x: float(x.replace(',', '').rstrip('.')) if x else 0
    if m['c'] and (m['a'] or m['b']): return None
    v = f(m['c']) / 1e8 if m['c'] else f(m['a']) * 1e4 + f(m['b']) * {'억': 1, '백만': .01, '천만': .1, None: 0}[m['u']]
    return v or None
FX = re.compile(r'\s*(?:총|약|최대|금|미화|\s)*(?:USD|US\$|\$|EUR|€|JPY|￥|AUD|GBP|CNY|RMB|유로|EURO?)\s*[\d,.]+ ?(?:만|백만|억|천만|M|million)?\s*(?:불|달러|엔|유로|위안|USD|EUR|JPY)?|\s*(?:총|약|최대|금|미화|\s)*[\d,.]+ ?(?:만|백만|억|천만|M|million)?\s*(?:불|달러|미국달러|엔|유로|위안|USD|EUR|JPY|AUD)', re.I)
def value(s):
    """이름 바로 뒤의 글에서 원화. [억, 최대인가, 끝난 자리]"""
    m = re.match(W + MON, s)
    if m and won(m): return won(m), '최대' in m[0], m.end()
    x = FX.match(s)
    if not x: return None
    r = re.match(r'[^\d가-힣]{0,6}[(\[,/ ]\s*' + W + MON, s[x.end():]) or re.match(r'\s*\([^)]{0,30}?(?:원화|한화|약)\s*' + W + MON, s[x.end():])
    return (won(r), '최대' in s[:x.end()], x.end() + r.end()) if r and won(r) else None
def read(t):
    i = t.find('2. 주요내용'); x = re.sub(r'\s+', ' ', t[i:] if i >= 0 else t); x = re.split(r'\d\. 이사회결의일', x)[0]; out = []
    for m in LAB.finditer(x):
        if re.search(r'(?:최근|전체|총 공사|변경 ?전|당초|기존|정부|해당|최초|1차|2차|건별|각)\s*$', x[max(0, m.start() - 8):m.start()]): continue
        v = value(x[m.end():m.end() + 160])
        if not v or not v[0]: continue
        k = m.lastgroup; z = x[m.end() + v[2]:m.end() + v[2] + 70]; own = re.search(r'당사 ?(?:분|지분|몫)[^:은\d]{0,8}(?:\([\d.]+ ?%\))?\s*[:은]?\s*' + W + MON, z); a = won(own) if own and won(own) and won(own) < v[0] else v[0]
        out.append([k, m[0].strip(' :：|'), a, v[1], x[max(0, m.start() - 10):m.end() + v[2] + (own.end() if own else 0)].strip(), m.end()])
    if not out: return None
    k, n, a, up, q, at = out[0]; same = [o for o in out if o[0] == k and re.sub(r'\W', '', o[1]) == re.sub(r'\W', '', n)]
    if len({round(o[2], 1) for o in same}) > 1:   # 같은 이름이 여럿: 여러 건을 따로 적은 것이라 하나로 말할 수 없다
        return None
    U = re.search(r'(?:계약금 ?\(? ?Up-?front[^:]{0,24}|Up-?front[^:]{0,20}|선급금[^:]{0,14}|(?<![가-힣])계약금)\s*\)?\s*[:：]\s*', x[at:], re.I); f = value(x[at + U.end():at + U.end() + 120]) if U else None
    return [round(a, 1), re.sub(r'\s*\(.*', '', n), k, int(up), round(f[0], 1) if f and f[0] and f[0] < a else 0, re.sub(r'\s+', ' ', q)[:140], int(k == 'con' and bool(re.search(r'공동 ?개발', re.sub(r'\s+', ' ', t))))]
def main(dc, show=0):
    O, n, asof = {}, 0, ''
    for f in sorted(os.listdir(PUB)):
        s = open(PUB + f, encoding='utf8').read(); X = json.JSONDecoder().raw_decode(s[s.index(']=') + 2:])[0]; asof = max(asof, X['d']); p = f'{dc}/{f[:-3]}.json.gz'; L = [i for i in X['i'] if i['ty'] in ('etc', 'lic') and not i.get('amt') and not NO.search(i['t'])]
        if not L or not os.path.exists(p): continue
        D = json.loads(gzip.open(p).read())
        for i in L:
            d = D.get(i['no'])
            if d and re.search('투자판단|기타 ?(?:주요)?경영사항', d[1]) and (b := read(d[2])) and b[0] >= 1: O[i['no']] = b; n += 1; show and i['d'] >= '20260701' and print(f[:-3], i['no'], (i.get('sub') or '')[:8], '|', i['t'][:50], '|', *b[:5], '|', b[5][:110])
    json.dump({'asof': asof, 'no': O}, open(H + '/../src/evamt.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print('본문의 이름 붙은 금액', n, '건')
if __name__ == '__main__': main(sys.argv[1].rstrip('/'), '--show' in sys.argv)
