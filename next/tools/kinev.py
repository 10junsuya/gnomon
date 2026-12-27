#!/usr/bin/env python3
"""누구의 일인가: 공시가 바깥과의 거래인지 그룹 안의 일인지 → src/kinev.json (읽는 것 src/kinev.js). AI 없음
{in: {접수번호: 까닭}  종속회사끼리, 또는 이 회사와 종속회사 사이의 일. 연결 재무제표로는 돈이 들어오거나 나가지 않는다.  까닭: who 상대가 종속회사, pair 같은 날 같은 금액으로 한쪽이 팔고 한쪽이 삼, paid 새 주식을 받는 쪽이 모두 그룹 안, say 공시에 그렇게 적음, own 자회사가 지금 주주에게만 파는 새 주식(이 회사 몫만큼 그룹 안의 돈)
 cash: {접수번호: [가져가는 회사, 넘기는 회사]}  새 주식 없이 현금만 주는 주식교환}
종속회사 이름은 보고서의 '연결대상 종속회사 현황(상세)' 표(분기보고서에 없으면 앞 사업보고서의 표). 그룹 안인지 모르면 적지 않는다
python3 -B tools/kinev.py <보고서 폴더> <공시 글 폴더(events-doc-kr)>   시험: node tools/test_topev.mjs"""
import collections, datetime, difflib, glob, gzip, json, multiprocessing as mp, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import proevx as V
N = lambda s: re.sub(r'\s|주식회사|유한회사|㈜|\(주\)|\(유\)|[.,()\-&]|co|ltd|inc|corp(?:oration)?|limited|llc', '', re.sub(r'\((?:주\d|\*\d?|구)[^)]*\)', '', s or '').lower())
def subs(f):
    S = set(); on = 0
    for x in gzip.open(f, 'rt', encoding='utf8', errors='ignore'):
        if x.startswith('#'): on = '연결대상' in x and '종속' in x and '상세' in x; continue
        if on and x.count('|') >= 5 and not re.search(r'지배관계|단위', x): S.add(N(x.split('|')[0]))
    return {z for z in S if len(z) > 2}
def one(a):
    t, f, dc, me = a
    try: s = open(H + f'/../public/evx/{t}.js', encoding='utf8').read()
    except OSError: return {}, {}
    I = [i for i in json.JSONDecoder().raw_decode(s[s.index(']=') + 2:])[0]['i'] if i['d'] >= '20260101' and i['ty'] in ('sell', 'inv', 'ma', 'con', 'paid', 'merge', 'cb')]
    if not I: return {}, {}
    S = subs(f) if os.path.exists(f) else set(); D = None; A, C = {}, {}; me = N(me); U = {N(i['sub']) for i in I if i.get('sub') and i['sub'] != '자회사' and '…' not in i['sub']}
    inn = lambda w, own: bool(w) and (N(w) in S or N(w) in U or own and N(w) == me)
    for i in I:
        if i['ty'] in ('sell', 'inv', 'con', 'ma') and i.get('who') and inn(i['who'], bool(i.get('sub'))) and N(i['who']) != N(i.get('sub')): A[i['no']] = 'who'
        if i['ty'] == 'con' and i['no'] not in A and not i.get('sub'):   # 계약 공시의 '회사와의 관계' 칸에 종속회사라고 적음 (대성하이텍 중국 자회사). 지분을 판 공시의 그 칸은 사는 쪽이 아니라 팔린 회사라 보지 않는다
            D = V.docs(dc, t) if D is None else D
            if re.search(r'회사와의 ?관계\s*(?:\|\s*-?\s*회사와의 ?관계\s*)*\|\s*(?:해외 ?|국내 ?|연결 ?|당사의? ?)*(?:종속회사|종속기업|자회사)\s*(?:\||\n|$)', D.get(i['no'], ['', '', ''])[2]): A[i['no']] = 'who'
        if i['ty'] == 'sell' and i.get('sub') and i.get('amt') and any(j['ty'] in ('inv', 'ma') and j['amt'] == i['amt'] and abs(int(j['d']) - int(i['d'])) <= 3 and N(j.get('sub')) != N(i['sub']) for j in I if j.get('amt')): 
            for j in I:
                if j['ty'] in ('inv', 'ma', 'sell') and j.get('amt') == i['amt'] and abs(int(j['d']) - int(i['d'])) <= 3: A.setdefault(j['no'], 'pair')
        if i['ty'] in ('paid', 'cb') and i.get('sub') or i['ty'] == 'merge' and re.search('교환', i['t']):
            D = V.docs(dc, t) if D is None else D; x = D.get(i['no'], ['', '', ''])[2]; y = re.sub(r'\s+', ' ', x)
            if i['ty'] == 'merge':
                if re.search(r'본 ?건 주식교환은 현금교부형|교부금\(현금\)으로만|대가로 신주를 발행하지 ?않', y):
                    m = re.search(r'현재 ([^|.]{2,24}?)[을를] ?제외한 나머지 ([^|.]{2,24}?)(?:의)? 주주', y); p = next((r[1] for r in i.get('raw', []) if r[0] == '완전 모회사'), ''); cl = lambda z: re.sub(r'\(주\)|㈜|주식회사', '', z).strip()
                    C[i['no']] = [cl(m[1]), cl(m[2])] if m else [p, i.get('who') or '']
                continue
            k = x.rfind('제3자배정 대상자 |'); R = []
            for l in x[k:].split('\n')[1:60] if k > 0 else []:
                c = [z.strip() for z in l.split('|')]
                if len(c) < 4: break
                R.append(c[:2])
            if R and all(re.fullmatch(r'종속(?:회사|기업)|자회사|지배(?:회사|기업)|모회사', re.sub(r'\s', '', r[1])) or inn(r[0], 1) for r in R): A[i['no']] = 'paid'
            elif re.search(r'종속회사 ?간(?:의)? ?(?:출자|유상증자)|(?:지배회사|당사)[가이의]? ?100% ?(?:참여|인수|출자)', y): A[i['no']] = 'say'
            elif i['ty'] == 'paid' and '주주배정' in i['t'] and '공모' not in i['t'] and x and not re.search(r'일반 ?공모|주권상장법인|코스닥시장 ?상장|유가증권시장 ?상장', y): A[i['no']] = 'own'
    # 이 회사가 넘기고 자회사가 산 것(효성티앤씨), 자회사가 지분을 모두 가진 회사의 새 주식을 산 것(모트렉스, 에코프로비엠)
    dd = lambda x, y: abs((datetime.date(int(x[:4]), int(x[4:6]), int(x[6:])) - datetime.date(int(y[:4]), int(y[4:6]), int(y[6:]))).days); L = [i for i in I if i.get('amt') and not i.get('off')]; sb = lambda i: N(i.get('sub')) or '-'
    for i in L:
        for j in L:
            if j is i or abs(j['amt'] / i['amt'] - 1) > .005 or dd(i['d'], j['d']) > 10: continue
            if i['ty'] == 'sell' and j['ty'] in ('ma', 'inv') and sb(i) != sb(j) and i['amt'] == j['amt'] and difflib.SequenceMatcher(None, N(i['t']), N(j['t'])).ratio() > .6: A.setdefault(i['no'], 'pair'); A.setdefault(j['no'], 'pair')
            if i['ty'] == 'ma' and j['ty'] == 'paid' and j.get('sub') and sb(i) != sb(j) and re.match(r'100(?:\.0+)? ?%?$', next((r[1] for r in i.get('raw', []) if r[0] == '거래 뒤 지분율'), '')) and (j['sub'] == '자회사' or N(j['sub'].replace('…', ''))[:8] in N(i['t'])): A[i['no']] = 'pair'; A[j['no']] = 'paid'
    for no, z in list(C.items()):   # 같은 주식교환을 자회사 쪽 이름으로 한 번 더 낸 것 (에이플러스리얼티)
        d = next(i['d'] for i in I if i['no'] == no)
        for i in I:
            if i['ty'] == 'merge' and i['no'] not in C and re.search('교환', i['t']) and abs(int(i['d']) - int(d)) <= 3 and i.get('who') and N(i['who']) in (N(z[0]), N(z[1])): C[i['no']] = z
    return A, C
def main(fil, dc):
    s = open(H + '/../public/prokr.js', encoding='utf8').read(); P = json.JSONDecoder().raw_decode(s[s.index('{'):])[0]['co']; A, C = {}, {}
    with mp.Pool(4) as p:
        for a, c in p.imap_unordered(one, [(t, f'{fil}/{t}.txt.gz', dc, P[t][0]) for t in sorted(P)], chunksize=20): A.update(a); C.update(c)
    json.dump({'in': A, 'cash': C}, open(H + '/../src/kinev.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'), sort_keys=True); print('그룹 안의 일', len(A), dict(collections.Counter(A.values())), '현금 주식교환', len(C))
if __name__ == '__main__': main(sys.argv[1].rstrip('/'), sys.argv[2].rstrip('/'))
