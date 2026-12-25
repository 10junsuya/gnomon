#!/usr/bin/env python3
"""사업보고서 '3. 원재료'에서 무엇을, 얼마나, 어디서 사 오는지 규칙으로 읽어요 (AI 없음).
쓰기: python3 probuy.py <보고서 폴더> <deal.json.gz> <나갈 파일.json.gz>
합쳐진 칸 때문에 짧아진 줄은 오른쪽부터 맞추고, 칸의 모양(숫자, %)이 다르면 버려요. ok: 1 = 금액과 비중이 서로 맞음, 0 = 견줄 것이 없음, -1 = 서로 안 맞음"""
import collections, gzip, json, os, re, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from procust import LAW, Known, clean, good, norm, pieces
SUP = re.compile(r'매입 ?처|구입 ?처|구매 ?처|조달 ?처|공급 ?처|공급 ?업체|공급 ?사|공급 ?선|매입 ?거래처|구입 ?업체'); SUPNO = re.compile(r'관계|여부|특이|안정|현황|비중|비율|금액')
ITEM = re.compile(r'품 ?목|원 ?재 ?료|원 ?부 ?재 ?료|품 ?명|자재|재료명|상품명|매입 ?품'); KIND = re.compile(r'매입 ?유형|^유 ?형|^구 ?분'); SEG = re.compile(r'부문|부분|사업|회사|법인|제품'); USE = re.compile(r'용 ?도'); PCT = re.compile(r'비 ?중|비 ?율|구성비|점유|\(%\)|^%$'); AMT = re.compile(r'매입 ?액|금 ?액|매입 ?금액|구입 ?액|투입 ?액|사용 ?액'); YR = re.compile(r'20\d\d|제? ?\d+ ?\(?당?\)? ?기|당 ?기|당기')
SUM = re.compile(r'^[\[<(]?(?:합|총|소) ?계|^(?:총|소|합|누|중|부문)? ?계$|^합 ?계|^총 ?합|^총 ?계|^소 ?계|^계 ?\(|합계$|소계$')
NOSUP = re.compile(r'^(?:국내외?|해외|수입|다수|업체|기타|자체|내부|직접|특수|관계|없음|해당|당사|협력|외주|대리점|상사|현지|국내 ?업체|농가|산지|시장|일반|개인|제조사|공개|비공개|미공개|거래처|주요|중국|일본|미국|독일|베트남|유럽|한국|대만|인도|호주|브라질|태국|영국|프랑스|스위스|이탈리아|인도네시아|말레이시아)(?:$|[\s,(/·]|산$|등|업체|외|현지|회사)|업체$|농가$|회사$|^주 ?\d|^\(?\*|^[-\d.,% ]+$|생산|제조$|원재료|부재료|상품|\d{4}')
n_ = lambda s: re.sub(r'\s+', ' ', s).strip()
ORG = re.compile(r'^(?:달러|외화|원화|USD|US\$|국 ?내|수 ?입|국 ?외|해 ?외|내 ?수|국내산|수입산|외산|국산)$'); OGEN = re.compile(r'류$|관계|공용품|(?-i:^[A-Z][가-힣]{2,3}$)|\(주\) (?=\S{3})|[A-Za-z]기$|\s\d$|^\w?\d사$|^B2B|^and\b|^(?:LED|LENS|SCREW|SPIRIT|POWER|IC|PCB|FET|CABLE|FILM|PANEL|LCD|MOTOR|SENSOR|TUBE|BOX|PET|PP|PE|ABS)$|^(?:카타르|사우디|오만|캐나다|칠레|페루|스페인|덴마크|네덜란드|벨기에|싱가포르|홍콩|터키|러시아|인도|멕시코|오스트리아|스웨덴|노르웨이|핀란드|뉴질랜드)$|\s계$|^etc|^건재$|[가-힣]O|O[가-힣]|\*|(?-i:[a-z]{3}[A-Z]{4})|법인.+법인|^(.{3,})\1$|\bIC\b|suppliers?$|traders?$|recycler|packline|수입품|직수입|직거래|(?:연료|원단|콘트롤러|베젤|기판|필름|강판|부품|자재|약품|장비|설비|포장재|용기)$|구매대행|내부조달|출판사|기공소', re.I)
def num(s):
    s = s.replace(' ', ''); m = re.fullmatch(r'([\d,]+(?:\.\d+)?)(?:원|천원|백만원)?', s); return float(m[1].replace(',', '')) if m and re.search(r'\d', s) else None
def pct(s, bare=True):
    m = re.fullmatch(r'\(?\s*(\d{1,3}(?:\.\d+)?)\s*(%?)\s*\)?', s.strip()); return float(m[1]) if m and (m[2] or bare) and float(m[1]) <= 100 else None
both = lambda s: re.fullmatch(r'([\d,]+(?:\.\d+)?)\s*[(\[/]\s*(\d{1,3}(?:\.\d+)?)\s*%?\s*[)\]]?', s.strip())
def when(h):   # 머리 칸의 해
    m = re.search(r'20\d\d', h)
    if m: return int(m[0])
    m = re.search(r'(\d+) ?\(?당?\)? ?기', h); return int(m[1]) if m else (9999 if '당' in h else None)
def heads(R):
    """머리 줄들을 한 줄로: 각 칸의 이름"""
    k = 0
    while k < min(len(R), 4) and not any(num(c) is not None and not re.fullmatch(r'20\d\d', c.strip()) or both(c) or re.fullmatch(r'[\d.]+ ?%', c.strip()) for c in R[k]) and any(ITEM.search(c) or PCT.search(c) or AMT.search(c) or SUP.search(c) or YR.search(c) or KIND.search(c) for c in R[k]):
        if k and not any(PCT.search(c) or AMT.search(c) or YR.search(c) for c in R[k]) : break
        k += 1
    if not k: return None, 0
    W = collections.Counter(len(r) for r in R[k:]).most_common(); top = max(len(r) for r in R[k:]) if R[k:] else 0; h = [n_(c) for c in R[0]]
    if k >= 2 and len(R[1]) != len(h):   # 둘째 줄은 해마다 (매입액, 비율)
        y = [i for i, c in enumerate(h) if YR.search(c)]
        if y and len(R[1]) % len(y) == 0 and y == list(range(y[0], y[0] + len(y))): q = len(R[1]) // len(y); sub = [n_(c) for c in R[1]]; h = h[:y[0]] + [h[y[a // q]] + ' ' + sub[a] for a in range(len(sub))] + h[y[-1] + 1:]
        elif y and len(R[1]) == len(y): h = [c if i not in y else c + ' ' + R[1][y.index(i)] for i, c in enumerate(h)]
        else: return None, 0
    elif k >= 2: h = [a if a == n_(b) else a + ' ' + n_(b) for a, b in zip(h, R[1])]
    return h, k
KN = None
def table(R, pre, unit):
    h, k = heads(R)
    if not h or len(h) < 2 or k >= len(R): return []
    big = [r for r in R[k:] if len(r) == len(h) + 1]; o = next((i for r in big for i, c in enumerate(r) if ORG.match(n_(c))), None)
    if o: h = h[:o] + ['국내수입'] + h[o:]   # 머리에 없는 국내/수입 칸
    H = ' '.join(h)
    if re.search(r'단 ?가|가격|시세|예상|미결제|약정|파생|집행|계약 ?금액|생산 ?능력|가동|취득|투자|면적|장부|인원|판매|매출(?!원)|재고|기초|기말|수량|톤\)|kg|KG|제조 ?원가 ?대비', H + ' ' + pre[-60:]) and not (any(SUP.search(c) for c in h) and AMT.search(H)): return []
    if re.search(r'생산 ?실적|생산 ?능력|수송 ?실적|매출 ?실적|판매 ?실적|공급 ?실적|여객|화물', pre[-60:] + ' ' + ' '.join(c for q in R[k:k + 6] for c in q[:3])) and not re.search(r'매입|구입|구매|원 ?재 ?료', H + ' ' + pre[-60:]): return []   # 생산실적이나 수송 표
    W = len(h); F = lambda rx, no=None: [i for i, c in enumerate(h) if rx.search(c) and not (no and no.search(c))]
    sup = F(SUP, SUPNO)[:1]; am = [i for i in F(AMT) if i not in sup and not (PCT.search(h[i]) and not AMT.search(re.sub(r'\(.*?\)', '', h[i])))]; pc = [i for i in F(PCT) if i not in am and i not in sup]
    if not am: am = [i for i in F(YR) if i not in pc] if re.search(r'매입|구입|구매', pre[-80:] + H) and unit else []
    def newest(I):
        w = [(when(h[i]) or 0, -i) for i in I]; return -max(w)[1] if I else None
    a, p = newest(am), newest(pc)
    if p is not None and a is not None and when(h[a]) and when(h[p]) and when(h[a]) != when(h[p]): p = None
    use = F(USE); it = [i for i in F(ITEM, USE) if i not in sup and i not in am and i not in pc and not KIND.search(h[i])]; it = it[-1:] if len(it) > 1 and re.search(r'제품|부문', h[it[0]]) else it[:1]
    kd = F(KIND)[:1]; it = it or kd
    if not it or (a is None and p is None and not sup): return []
    seg = [i for i in F(SEG) if i < it[0] and i not in kd][:1]; left = min([x for x in am + pc] or [W]); out, prev = [], [''] * W
    for x, r in enumerate(R[k:]):
        r = [n_(c) for c in r]; tot = any(SUM.search(c.replace(' ', '')) for c in r[:3])
        if len(r) > W: continue
        d = W - len(r); row = prev[:d] + r
        if tot: out.append({'tot': num(row[a]) if a is not None and d < W and a >= d else None, 'l': k + x, 'sub': bool(re.search(r'소 ?계|부문', ' '.join(r[:3])))}); continue
        if d and d > min(it[0] + 1, 3): continue
        if d > it[0] and len(set(R[k + y][0] for y in range(min(3, len(R) - k)))) and row[it[0]] == '': continue
        A = P = None; bad = False
        if a is not None:
            m = both(row[a])
            if m: A, P = float(m[1].replace(',', '')), float(m[2])
            else: A = num(row[a]); bad |= A is None and row[a] not in ('-', '', '－')
        if p is not None and P is None: P = pct(row[p]); bad |= P is None and row[p] not in ('-', '', '－')
        for i in it + use + kd + seg + sup: bad |= num(row[i]) is not None or pct(row[i]) is not None or bool(both(row[i]))
        if bad: continue
        prev = row; S = []
        if sup and sup[0] >= d and not (d and sup[0] == d and len(r) > 1 and re.search(r'외$|外|\(주\)|㈜', r[1])):
            for q in pieces(re.sub(r'(?<=[가-힣A-Za-z)])(?:와|과) (?=[가-힣A-Z(㈜])| 및 ', ', ', row[sup[0]])):
                q = clean(q)
                if q and good(q) == 1 and (LAW.search(q) or not NOSUP.search(q)) and not OGEN.search(q):
                    w = q.split(' ')
                    S += w if len(w) == 2 and KN and all(KN.why(v)[:2] in ('co', 'de') for v in w) else [q]
        name = row[it[0]]; org = next((c.replace(' ', '') for c in row[:left] if ORG.match(c)), '')
        if ORG.match(name): name = next((c for c in row[:it[0]][::-1] + [row[q] for q in range(it[0] + 1, min(left, W))] if c and not ORG.match(c) and num(c) is None and not re.fullmatch(r'원재료|부재료|상품|저장품|기타|외주가공비|재료비', c.replace(' ', ''))), '')
        cut = use and d == use[0] and d > it[0]   # 용도 칸이 합쳐진 줄: 첫 칸이 품목이에요
        own = next((c for c in r[:max(0, left - d)] if c and c != '-' and not ORG.match(c) and num(c) is None), '')
        if cut and own: name = own
        elif d > it[0] and own and own != name and not (sup and own == row[sup[0]]) and not (use and own == row[use[0]] and d <= use[0]): name = f'{name} > {own}' if name else own   # 합쳐진 품목 아래의 세부 이름
        if re.search(r'인건비|외주비|판매 ?관리비|매출 ?원가|내부 ?거래|연결 ?조정|경비|노무비|감가상각|임차료|수수료$|^원가', name + ' ' + ' '.join(r[:2])): continue
        if '$' in name: continue
        if not name or name == '-' or len(name) > 80 or SUM.search(name): continue
        if A is None and P is None and not S: continue
        out.append({'i': name, 'k': row[kd[0]] if kd and kd != it else '', 'g': row[seg[0]] if seg else '', 'u': row[use[0]] if use and not cut else '', 'o': org, 'a': A, 'p': P, 's': S, 'l': k + x, 'h': h[a] if a is not None else h[p] if p is not None else ''})
    return check(out)
def check(out):
    """금액과 비중이 서로 맞는지. 합계가 표에 있으면 그것으로, 없으면 줄끼리 (금액 ÷ 비중)이 같은지로 봐요"""
    I = [z for z in out if 'tot' not in z]; T = [z['tot'] for z in out if z.get('tot')]
    near = lambda z, t: abs(z['a'] / t * 100 - z['p']) <= max(.51 if float(z['p']).is_integer() else .06, z['p'] * .012) if t else False
    imp = [z['a'] / z['p'] * 100 for z in I if z['a'] and z['p'] and z['p'] >= 1]
    cand = T + ([statistics.median(imp)] if len(imp) >= 3 else []) + [sum(z['a'] or 0 for z in I)]
    by = collections.defaultdict(float)
    for z in I: by[z['g']] += z['a'] or 0
    for z in I:
        if z['a'] and z['p']: z['ok'] = 1 if any(near(z, t) for t in cand + [by[z['g']]]) else -1
        else: z['ok'] = 0
    if not any(z['p'] for z in I) and T:   # 비중이 없으면 줄의 합이 합계와 같은지
        run, grp = 0, []
        for z in out:
            if 'tot' in z:
                if z['tot'] and grp and (abs(run - z['tot']) <= max(3, z['tot'] * .001) or abs(sum(y['a'] or 0 for y in I[:I.index(grp[-1]) + 1]) - z['tot']) <= max(3, z['tot'] * .001)):
                    for y in grp: y['ok'] = 1
                run, grp = 0, []
            else: run += z['a'] or 0; grp.append(z)
    return I
UNIT = re.compile(r'단위\s*[:;]?\s*([^)|\]]*)')
def read(text):
    L = text.split('\n'); out = []; i = 0; pre = ''; unit = ''
    while i < len(L):
        if '|' not in L[i]:
            m = UNIT.search(L[i]); unit = m[1] if m else unit if len(L[i]) < 5 else ''; pre = (pre + ' ' + L[i])[-160:]; i += 1; continue
        j = i
        while j < len(L) and ('|' in L[j]): j += 1
        a = i
        while a < j and re.search(r'기준일|단 ?위\s*[:;]|현재\]', L[a]): m = UNIT.search(L[a]); unit = m[1] if m else unit; a += 1
        R = [[c.strip() for c in l.split('|')] for l in L[a:j]]
        if len(R) >= 2:
            for z in table(R, pre, unit): u = re.search(r'조원|억원|백만 ?원|천 ?원|만원|원|(?:천|백만|만|억)?(?:US\$|USD|미?달러|유로|EUR|엔|JPY)', unit.replace(' ', '')); z['l'] += a; z['un'] = u[0] if u else ''; out.append(z)
        i = j; pre = ''; 
    return out, L
def main(src, deals, dst):
    global KN; KN = K = Known(src, deals); O = {}; ODD = []; DL = json.load(gzip.open(deals)); n = collections.Counter()
    for f in sorted(os.listdir(src)):
        x = json.load(gzip.open(os.path.join(src, f), 'rt', encoding='utf-8')); ys = [k for k, r in x['reports'].items() if r.get('biz')]
        if not ys: continue
        y = max(ys); a = []
        for t, s in x['reports'][y]['biz'].items():
            if t.startswith('3.'):
                r, L = read(s)
                for z in r:
                    old = [int(v) for v in re.findall(r'20\d\d', z['h'] + ' ' + z['g'] + ' ' + z['k'])]
                    if old and max(old) < int(y[:4]): n['지난해 줄'] += 1; continue
                    if z['ok'] < 0: n['안 맞아 버린 줄'] += 1; continue
                    z['s'] = [q for q in z['s'] if norm(q) != norm(x['name']) and K.co.get(norm(q)) != f[:6]]; z['q'] = L[z['l']][:300]; z['c'] = [K.co.get(norm(q), '') for q in z['s']]; a.append(z)
        W1 = {'원': 1, '천원': 1e3, '만원': 1e4, '백만원': 1e6, '억원': 1e8, '조원': 1e12}; rev = max([d.get('base') or 0 for d in DL.get(f[:6], [])] or [0]); m = {}
        for z in a:
            if z['a'] and z['un'] in W1: m[z['un']] = m.get(z['un'], 0) + z['a'] * W1[z['un']]
        for u, v in m.items():
            if f[:6] in ('005380', '005490', '015760', '006260', '267250'): break   # 원문과 매출을 보고 맞다고 확인한 큰 회사
            if v > (3 * rev if rev else 2e13) and v > 1e12:   # 회사가 단위를 잘못 적었거나 우리가 잘못 읽음: 금액은 쓰지 않아요
                n['단위 이상 회사'] += 1; ODD.append((x['name'], u, round(v / 1e12, 1), round(rev / 1e12, 1)))
                for z in a:
                    if z['un'] == u: z['un'] = '?'
        if a: O[f[:6]] = {'name': x['name'], 'year': y, 'no': x['reports'][y].get('no'), 'b': a}
        n['회사'] += bool(a); n['줄'] += len(a); n['금액 있는 줄'] += sum(z['a'] is not None for z in a); n['검산 맞은 줄'] += sum(z['ok'] == 1 for z in a); n['검산된 회사'] += any(z['ok'] == 1 for z in a); n['사 오는 곳 있는 줄'] += sum(bool(z['s']) for z in a); n['사 오는 곳 아는 회사'] += any(z['s'] for z in a); n['사 오는 곳'] += sum(len(z['s']) for z in a); n['상장사 상대'] += sum(bool(c) for z in a for c in z['c'])
    json.dump(O, gzip.open(dst, 'wt', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); print(dict(n)); print('단위 이상', ODD)
if __name__ == '__main__': main(*sys.argv[1:4])
