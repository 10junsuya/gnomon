#!/usr/bin/env python3
"""끝난 일 표 하나: 공시에 적힌 일이 지금도 살아 있나 → src/live.json. 읽는 말은 src/live.js 하나(개요, 오늘, 공시, 질문, 대본이 같이 쓴다). AI 없음
{asof, over: {접수번호: [갈래, 끝난 날, 끝냈다는 공시의 접수번호, 까닭]}, law: {소송을 낸 공시의 접수번호: [결과, 날, 결과 공시의 접수번호]}}
 over 의 갈래: trust 자기주식 신탁이 해지됨   trust? 해지 공시는 있는데 어느 신탁인지 못 가림(앞날로 말하지 않는다)   part 신탁의 일부만 해지(살아 있다)   con 공급계약 해지   quit 증자, 사채, 인수, 합병, 투자를 거둬들임
              cb 그 회차의 사채를 만기 전에 다 사들임   law 소송이 끝남(취하, 확정, 신청 사건의 결정)
 law 의 결과: drop 낸 쪽이 거둬들임   fin 확정되거나 신청 사건의 결정이 남   rule 판결은 났고 다음 심급으로 갈 수 있음(살아 있을 수 있다)   again 판결 뒤 다시 다툼(항소, 항고. 살아 있다)
신탁은 해지 공시의 '해지 전 계약기간'의 끝나는 날과 금액으로, 소송은 사건번호로 잇는다. 없으면 이름과 상대가 같을 때만. 못 이으면 적지 않는다.
쓰는 법: python3 -B tools/live.py <공시 폴더(events-kr 와 events-doc-kr 가 있는 곳)>   시험: node tools/test_live.mjs"""
import collections, difflib, glob, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import proevx as V
sq = lambda t: re.sub(r'[^가-힣A-Za-z0-9]', '', t or ''); D8 = re.compile(r'(20\d\d)\s*[년.\-/]\s*(\d{1,2})\s*[월.\-/]\s*(\d{1,2})'); day = lambda t: (lambda m: f'{m[1]}{int(m[2]):02d}{int(m[3]):02d}' if m else '')(D8.search(t or ''))
CASE = re.compile(r'(?:19|20)\d\d\s?(?:가합|가단|가소|카합|카단|카확|카담|카기|카구|비합|비단|구합|구단|타채|타경|타기|고합|고단|재나|차전|나|다|라|마|누|두|루|무|머|차|허|후|노|도|그|아)\s?\d+')
def cell(R, k, n=1):
    """표에서 이름이 k 인 칸 바로 오른쪽"""
    for r in R:
        for q, z in enumerate(r[:-1]):
            if re.search(k, sq(z)): return r[q + n] if q + n < len(r) else ''
    return ''
def unbuy(i, x, det):
    """해지 공시 → (계약이 끝나기로 한 날, 해지 전 금액, 해지 뒤 금액, 까닭)"""
    if x:
        R = V.split(x)[1]; e = ''; a = b = None
        for r in R:
            s = [sq(z) for z in r]
            if '해지전계약기간' in s[0] + (s[1] if len(s) > 1 else '') and '종료일' in s: e = day(r[-1])
            if '계약금액' in s[0] and '해지전' in s: a = V.num(r[-1])
            if '계약금액' in s[0] and '해지후' in s: b = V.num(r[-1]) or 0
        return e, a, b, next((v for k, v in (r[:2] for r in i.get('raw', []) if len(r) > 1) if k == '사유'), '')
    d = det.get(i['no'])
    if d: return day(d.get('ctr_pd_bfcc_edd')), V.num(d.get('ctr_prc_bfcc')), V.num(d.get('ctr_prc_atcc')) or 0, re.sub(r'\s+', ' ', d.get('cc_pp') or '')
    return None
def alike(a, b, r=.72): a, b = sq(a), sq(b); return bool(a and b) and (a == b or len(min(a, b, key=len)) > 5 and (a in b or b in a) or difflib.SequenceMatcher(None, a, b).ratio() >= r)
KW = {'paid': '유상증자', 'cb': '사채', 'ma': '취득|양수|인수', 'sell': '처분|양도|매각', 'merge': '합병|분할|교환|이전', 'inv': '유형자산|시설|투자', 'coco': '사채', 'burn': '소각', 'buy': '자기주식|자사주', 'give': '자기주식|자사주', 'free': '무상증자', 'red': '감자|자본감소', 'div': '배당', 'own': '최대주주|경영권'}
def one(a):
    c, X, dc, det = a; I = X['i']; O = {}; W = {}; un = []; D = V.docs(dc, c) if any(i['ty'] in ('unbuy', 'law') or re.search('철회', i['t']) for i in I) else {}; body = lambda n: D.get(n, ['', '', ''])[2]
    put = lambda i, v: [O.setdefault(n, v) for n in dict.fromkeys([i['no'], i.get('no0') or i['no']])]
    # 1) 자기주식 신탁
    T = [i for i in I if i['ty'] == 'buy' and '신탁' in i['t'] and not i.get('off')]; loose = []
    for u in sorted((i for i in I if i['ty'] == 'unbuy' and not i.get('off')), key=lambda i: i['d']):
        z = unbuy(u, body(u['no']), det); L = [i for i in T if i['d'] <= u['d'] and (i.get('sub') or '') == (u.get('sub') or '') and O.get(i['no'], ['part'])[0] in ('part', 'trust?')]; dd = next((day(v) for k, v in (r[:2] for r in u.get('raw', []) if len(r) > 1) if k.startswith('해지')), '') or u['d']
        if z and z[0]:
            m = [i for i in L if i.get('end') == z[0]]; m0 = m; m = [i for i in m if not (i.get('amt') and z[1]) or abs(i['amt'] - z[1]) <= z[1] * .01]
            if m0 and not m: [put(i, ['trust?', dd, u['no'], '']) for i in m0]; continue   # 끝나는 날은 같은데 금액이 다르다
            if not m and z[1]: m = [i for i in L if i.get('amt') and abs(i['amt'] - z[1]) <= z[1] * .002 and i.get('end') and abs(int(i['end']) - int(z[0])) <= 100]
            if len(m) > 1: m = [i for i in m if u.get('who') and i.get('who') and alike(i['who'], u['who'])] or m[:1]
            if m: put(m[0], ['part' if (z[2] or 0) > 0 else 'trust', dd, u['no'], z[3]]); continue
            if not [i for i in L if not i.get('end') or i['end'] > u['d']]: continue
            if z[0] and L and all(i.get('end') for i in L): continue   # 목록에 없는 옛 신탁의 해지
        loose.append((u, dd, z))
    for u, dd, z in loose:
        L = [i for i in T if i['d'] <= u['d'] and (i.get('end') or '9') > u['d'] and (i.get('sub') or '') == (u.get('sub') or '') and i['no'] not in O]
        if not L: continue
        n = sum(1 for v, _, _ in loose if v['d'] >= u['d'] - 0 if False) if False else sum(1 for v, _, _ in loose if v['d'] == u['d'] and (v.get('sub') or '') == (u.get('sub') or ''))
        am = (z and z[1]) or u.get('amt'); L = [i for i in L if not (i.get('who') and u.get('who')) or alike(i['who'], u['who'])]
        for i in L: put(i, ['trust' if n >= len(L) and not (am and i.get('amt') and abs(i['amt'] - am) > am * .01) else 'trust?', dd, u['no'], z[3] if z else ''])
    # 2) 공급계약 해지
    for u in (i for i in I if i['ty'] == 'end' and not i.get('off')):
        L = [i for i in I if i['ty'] == 'con' and not i.get('off') and i['d'] <= u['d'] and i['no'] not in O and (i.get('sub') or '') == (u.get('sub') or '')]
        same = lambda a, b: (lambda p, q: bool(p and q) and (p == q or min(len(p), len(q)) > 7 and (p.startswith(q) or q.startswith(p)) or difflib.SequenceMatcher(None, p, q).ratio() >= .92 and re.findall(r'\d+', p) == re.findall(r'\d+', q)))(sq(a), sq(b))   # '동삼2구역 재개발'과 '용두동2구역 재개발'은 다른 일
        s = lambda i: 3 * same(i['t'], u['t']) + 2 * bool(u.get('amt') and i.get('amt') and abs(i['amt'] - u['amt']) <= u['amt'] * .02) + 2 * bool(u.get('who') and i.get('who') and same(i['who'], u['who']))
        L = sorted((i for i in L if s(i) >= 5 or s(i) == 4 and i['amt'] == u['amt']), key=lambda i: (s(i), i['d']), reverse=True)
        if L: put(L[0], ['con', u['d'], u['no'], next((v for k, v in (r[:2] for r in u.get('raw', []) if len(r) > 1) if k == '해지 사유'), '')])
    # 3) 거둬들인 증자, 사채, 인수, 합병, 투자
    for u in (i for i in I if '철회' in i['t'] and not re.search(r'철회 ?(?:가능|기간|권)|소송|가처분|자기전환사채|매도 ?결정|만기 ?전', i['t'])):
        ks = [u['ty']] if u['ty'] in KW and u['ty'] not in ('own',) else [k for k, r in KW.items() if re.search(r, u['t'])]; no_ = set(re.findall(r'(?<!\d)(\d{1,3})(?=[^가-힣]{0,2}(?:,\s?\d+)*\s?회차)|제\s?(\d{1,3})\s?회', u['t'])); no_ = {a or b for a, b in no_}
        x = body(u['no']); said = {f'{a}{int(b):02d}{int(d):02d}' for a, b, d in D8.findall(x)} if x else set()
        L = [i for i in I if i['ty'] in ks and i is not u and not i.get('off') and '철회' not in i['t'] and i['d'] <= u['d'] and i['d'] >= str(int(u['d']) - 20000) and i['no'] not in O and (i.get('sub') or '') == (u.get('sub') or '')]
        if no_: L = [i for i in L if no_ & set(re.findall(r'제?\s?(\d{1,3})\s?회', i['t']))]
        A = [i for i in L if {i['d'], *[h[0] for h in i.get('fix', []) if h], str(i.get('old') or '')} & said]; L = A if A else [i for i in L if (i.get('end') or '') > u['d'] or i['d'] >= str(int(u['d']) - 10000) and not i.get('end')]
        if len(L) == 1 or no_ and L or A: [put(i, ['quit', u['d'], u['no'], '']) for i in (L if no_ or A else L[:1])]
    # 4) 만기 전에 다 사들인 사채
    G = collections.defaultdict(list); rd = lambda t: (re.search(r'제?\s?(\d{1,3})\s?(?:회|차)', t) or [None, None])[1]
    for u in I:
        if u['ty'] == 'cbback' and rd(u['t']) and u.get('amt') and not u.get('off'): G[rd(u['t']), u.get('sub') or ''].append(u)
    for i in I:
        if i['ty'] == 'cb' and i.get('amt') and rd(i['t']) and not i.get('off'):
            L = [u for u in G.get((rd(i['t']), i.get('sub') or ''), []) if u['d'] > i['d']]
            if L and sum(u['amt'] * (-1 if '되팔기' in u['t'] else 1) for u in L) >= i['amt'] * .99: u = max(L, key=lambda u: u['d']); put(i, ['cb', u['d'], u['no'], ''])
    # 5) 소송: 사건번호로, 없으면 이름과 상대로
    S = []
    for i in sorted((i for i in I if i['ty'] == 'law' and not i.get('off')), key=lambda i: (i['d'], i['no'])):
        x = body(i['no']); R = V.split(x)[1] if x else []; raw = dict(r[:2] for r in i.get('raw', []) if len(r) > 1); cn = cell(R, r'^사건번호$'); ti = V.sq(D.get(i['no'], ['', ''])[1] or i['t']); st = '판결' in ti.split('(')[0] or bool(re.match('판결|소송 판결', i['t'])); nm = cell(R, r'사건의명칭') or re.sub(r'^(?:소송 (?:제기|판결)[·・ㆍ]?(?:신청|결정)?|판결)\s*(?:\((?:경영권 ?분쟁(?: ?소송)?)\))?\s*,?\s*', '', i['t'])
        S.append(dict(i=i, st=st, cn=set(re.sub(r'\s', '', z) for z in CASE.findall(cn or '')), all=set(re.sub(r'\s', '', z) for z in CASE.findall(x)), nm=re.sub(r'[-,(]\s*(?:신청 ?|소 ?)?취하\)?.*$|\s*신청$', '', nm).strip('() '), who=i.get('who') or cell(R, r'^2(?:원고|신청인)'), say=raw.get('판결 내용') or cell(R, r'^3판결결정내용') or '', t=i['t'], ask=raw.get('청구 내용') or cell(R, r'^3청구내용') or '', why=cell(R, r'^4판결결정사유') or ''))
    for n, a_ in enumerate(S):
        if a_['st'] or not re.search('제기|신청|소송', a_['t']): continue
        hit = None
        for b in S[n + 1:]:
            y = next((int(z[:4]) for z in b['cn'] if re.search('카합|비합|가합|카단|가단', z)), None); near_ = alike(a_['nm'], b['nm'], .85) and int(b['i']['d'][:4]) - int(a_['i']['d'][:4]) <= 3
            same = bool(a_['cn'] & b['cn'] or near_ and a_['cn'] & b['all']) if a_['cn'] and (b['cn'] or b['all']) else near_ and (y is None or abs(y - int(a_['i']['d'][:4])) <= (1 if a_['i']['d'][4:6] == '01' else 0)) and (not (a_['who'] and b['who']) or alike(a_['who'], b['who'], .6) or sq(a_['who'])[:1] == sq(b['who'])[:1])
            if not same: continue
            if not b['st']:
                if hit and re.search(r'항소|항고|상고', b['ask'] + b['nm'] + b['t']): hit = ('again', b)
                continue
            T_ = f"{b['t']} {b['say']} {b['why']}"; ap = bool(re.search(r'항고|항소|상고', b['say'][:200])); soft = bool(re.search(r'가처분|가압류|허가|신청|검사인|열람|등사|직무집행|회생|파산', a_['nm'] + (a_['t'] if '가처분' in a_['t'] else ''))) or any(re.search('카합|카단|비합|비단|라|마', z) for z in a_['cn'])
            hit = ('drop' if re.search(r'취하', T_) and not re.search(r'일부 ?취하', T_) else 'fin' if soft or re.search(r'확정|상고를? ?(?:모두 ?)?기각|화해|조정|각하', T_) else 'rule', b)
        if hit: W[a_['i']['no']] = [hit[0], hit[1]['i']['d'], hit[1]['i']['no']]
        if hit and hit[0] in ('drop', 'fin'): put(a_['i'], ['law', hit[1]['i']['d'], hit[1]['i']['no'], hit[0]])
    return c, O, W, un
def main(src):
    import multiprocessing as mp
    det = {}
    for r in (lambda o: o if isinstance(o, list) else list(o.values())[0])(json.load(gzip.open(src + '/events-kr/detail/tsstkAqTrctrCcDecsn.json.gz', 'rt', encoding='utf8'))):
        for z in (r.get('list') or [r] if isinstance(r, dict) else r if isinstance(r, list) else []):
            if isinstance(z, dict) and z.get('rcept_no'): det[z['rcept_no']] = z
    A = []; asof = ''
    for f in sorted(glob.glob(H + '/../public/evx/*.js')):
        t = open(f, encoding='utf8').read(); X = json.JSONDecoder().raw_decode(t[t.index(']=') + 2:])[0]; asof = max(asof, X['d']); A.append((os.path.basename(f)[:-3], X, src + '/events-doc-kr', {i['no']: det[i['no']] for i in X['i'] if i['no'] in det}))
    with mp.Pool(4) as p: R = p.map(one, A, chunksize=20)
    O, W = {}, {}; n = collections.Counter(); lo = str(int(asof[:4]) - 3) + '0101'; keep = {}
    for (c, X, *_), (_, o, w, _) in zip(A, R):
        I = {i['no']: i for i in X['i']}; I.update({i['no0']: i for i in X['i'] if i.get('no0')})
        for k, v in o.items():
            i = I[k]
            if i.get('end', '') and i['end'] >= asof or i['d'] >= lo: O[k] = [*v[:3], (v[3] or '')[:60]] if v[3] else v[:3]; n[v[0]] += 1; n['앞날이던 것 ' + v[0]] += bool(i.get('end') and i['end'] >= asof)
        for k, v in w.items():
            if I[k]['d'] >= lo: W[k] = v; n['소송 ' + v[0]] += 1
    json.dump({'asof': asof, 'over': O, 'law': W}, open(os.environ.get('LIVE') or H + '/../src/live.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print(asof, dict(sorted(n.items())))
if __name__ == '__main__': main(sys.argv[1].rstrip('/'))
