#!/usr/bin/env python3
"""3분기보고서가 적은 '지금 상태' → tools/livefil.json. 끝난 일 표(tools/live.py → src/live.json)가 공시만으로는 모르는 끝을 여기서 읽는다. AI 없음
{종목: {no 보고서 접수번호, q 기준일, cb: [[회차, 발행일, 만기, 미상환 금액(원. 0 이면 없음, -1 이면 모름), 권면 총액]] 미상환 전환사채와 신주인수권부사채, tab: 1이면 그 표를 찾았다, none: 1이면 없다고 적었다,
        paid: [[발행일, 만기, 금액, 상환여부]] 채무증권 발행실적, see: {만기일: a 남아 있음, g 기말 칸이 비었거나 상환, 전환이라고 적힘, ? 글에만 나옴}, bs0: [cv|bw] 재무상태표에서 0 이 된 사채, mgmt: [해제된 날, 원문], suit: [[심급, lose|win, 날, 원문]] 영업정지와 입찰 제한 처분을 다투는 소송의 판결}}
python3 -B tools/livefil.py <보고서 폴더(종목.txt.gz)>   시험: node tools/test_live.mjs"""
import collections, glob, gzip, json, multiprocessing as mp, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); D8 = re.compile(r'(20\d\d)\s*[년.\-/]\s*(\d{1,2})\s*[월.\-/]\s*(\d{1,2})'); num = lambda x: int(re.sub(r'\D', '', x)) if re.search(r'\d', x or '') else 0
day = lambda t: (lambda m: f'{m[1]}{int(m[2]):02d}{int(m[3]):02d}' if m else '')(D8.search(t or '')); days = lambda t: [f'{a}{int(b):02d}{int(c):02d}' for a, b, c in D8.findall(t or '')]
U = {'원': 1, '천원': 1e3, '백만원': 1e6, '억원': 1e8}
BAN = re.compile(r'입찰 ?참가 ?자격|영업 ?정지|부정당|적합판정|품목 ?허가|업무 ?정지'); WON = re.compile(r'(?:제?\s?([123])\s?심|(항소심)|(상고심|대법원))[^.|]{0,60}?(패소|승소)(?! ?(?:시|할|하는|될|되는 ?경우|한 ?경우|에 ?대비))')   # 처분을 다투는 소송의 판결
def one(f):
    t = os.path.basename(f)[:6]; L = gzip.open(f, 'rt', encoding='utf8', errors='ignore').read().split('\n')
    e = next((i for i, x in enumerate(L) if i > 5 and x.startswith('=== ')), len(L)); m = re.search(r'rcpNo=(\d{14})', L[0]); L = L[:e]; o = {'no': m[1] if m else ''}; C, P = [], []; tab = none = 0; skip = skp = -1
    for i, x in enumerate(L):
        # 제목이 '#' 줄이 아닌 보고서가 많아(스피어, 아이스크림에듀) 표의 머리글로도 찾는다
        if x.startswith('#') and re.search(r'미상환 ?(?:전환사채|신주인수권부사채|교환사채)', x) or x.count('|') > 5 and re.search(r'회 ?차.*발행일.*만기일.*권면', x) and '전환의 사유' not in x and i > skip:
            u = 1; mt = next((re.search(r'단위 ?: ?(천원|백만원|억원|원)', y) for y in (L[i:i + 4] if x.startswith('#') else L[max(0, i - 3):i]) if '단위' in y), None); u = U[mt[1]] if mt else 1
            skip = i + 6 if x.startswith('#') else i
            if not x.startswith('#'): tab = 1
            for y in L[i + 1:i + 40]:
                if y.startswith('#') and y.strip('# ') or y.startswith('[채무'): break
                c = [z.strip() for z in y.split('|')]
                if re.search(r'종류.{0,3}구분|회 ?차', y) and not D8.search(y): tab = 1; continue   # '제2회차전환사채 | 2 | 2024.09.20'은 머리글이 아니라 줄이다 (인벤티지랩, 이오플로우)
                if len(c) < 8 or re.match(r'합\s*계|^전환비율|^행사비율', c[0]): 
                    if re.search(r'해당 ?사항 ?(?:이 )?없|없습니다', y): none = 1
                    continue
                q0 = max([k_ for k_, z in enumerate(c) if D8.search(z)] or [0]); d = days(' '.join(c[1:4])); n = [num(z) for z in c[4:] if re.fullmatch(r'[\d,]+|[-－]', z)]; k = re.search(r'(\d{1,3})', c[1]) or re.search(r'제?\s?(\d{1,3})\s?(?:회|차)', c[0])
                if len(d) < 2 or len(n) < 3: continue
                st0 = next(iter(days(' '.join(c[4:8]))), '')   # 주식으로 바꿀 수 있는 첫날. 아직 안 왔는데 칸이 셋 다 비었으면 안 적은 것이다 (시큐레터)
                # 줄의 끝은 전환가, 미상환 금액, 전환할 수 있는 주식 수. 금액 / 전환가 = 주식 수 이면 그 금액, 둘 다 비었으면 0, 아니면 모름(-1)
                a, uu = next(((n[q] * w, w) for w in (u, 1, 1e3, 1e6) for q in range(len(n) - 2, max(0, len(n) - 6), -1) if n[q - 1] and n[q + 1] and abs(n[q] * w / n[q - 1] / n[q + 1] - 1) < .03), (None, u))   # 단위를 잘못 적은 표(한창제지: 백만원이라 적고 원으로 씀)는 금액 ÷ 전환가 = 주식 수가 맞는 단위로
                if a is None: a = 0 if n[-1] == n[-2] == 0 and next((v for v in reversed(n) if v), 0) >= 100 and not (st0 and st0 > '20260930' and n[-3] == 0) else -1
                C.append([k[1] if k else '', d[0], d[1], int(a), int(n[0] * uu)])
        if x.startswith('#') and '채무증권 발행실적' in x or x.count('|') > 6 and re.search(r'발행 ?회사.*증권 ?종류.*만기일.*상환', x) and i > skp:
            skp = i + 6
            u = 1; mt = next((re.search(r'단위 ?: ?(천원|백만원|억원|원)', y) for y in L[max(0, i - 3):i + 4] if '단위' in y), None); u = U[mt[1]] if mt else 1
            for y in L[i + 1:i + 400]:
                if y.startswith('#') and y.strip('# '): break
                c = [z.strip() for z in y.split('|')]
                if len(c) < 9: continue
                d1, d2 = day(c[3]), day(c[-3]); 
                if d1 and d2: P.append([d1, d2, int(num(c[4]) * u), c[-2][:30]])
        if '전환사채' in x and re.search(r'미상환', x) and re.search(r'해당 ?사항 ?(?:이 )?없|없습니다|존재하지 ?않', x) and len(x) < 200: none = 1
        if '관리종목' in x and '해제' in x:
            for z in re.split(r'(?<=다)\.\s*|\s*\|\s*|(?<=[니었였]다)\s', x):
                k = z.find('관리종목')
                if k >= 0 and re.search(r'관리종목[^.]{0,20}(?:에서 ?)?해제 ?(?:되었|됐|되어|됨|완료|결정)', z) and not re.search(r'해제 ?(?:될|되지|를 ?위|하기 ?위|예정)|경우', z): o['mgmt'] = [next(iter(reversed(days(z[:re.search(r'해제', z[k:]).start() + k]))), ''), re.sub(r'\s+', ' ', z).strip()[-200:]]
        if BAN.search(x) and re.search('패소|승소', x):
            z = re.sub(r'\s+', ' ', x)
            for r in WON.finditer(z):
                if BAN.search(z[max(0, r.start() - 160):r.end()]) and '일부' not in r[0]: v = [int(r[1] or 2) if not r[3] else 3, 'lose' if r[4] == '패소' else 'win', next(iter(reversed(days(z[max(0, r.start() - 40):r.end()]))), ''), z[max(0, r.start() - 90):r.end() + 40]]; o.setdefault('suit', []).append(v)
    # 공시에 적힌 사채의 만기일이 보고서 어디에 어떻게 적혔나: a 남아 있음, g 이번 기말 칸이 비었거나 '상환, 전환'이라고 적힘, ? 글에만 나옴
    try: ev = open(H + f'/../public/evx/{t}.js', encoding='utf8').read(); I = json.JSONDecoder().raw_decode(ev[ev.index(']=') + 2:])[0]['i']
    except (OSError, ValueError): I = []
    for i in I:
        if i['ty'] != 'cb' or i.get('sub') or (i.get('end') or '') <= '20260930' or i['d'] > '20260930': continue
        y, m, d = i['end'][:4], int(i['end'][4:6]), int(i['end'][6:]); r = re.compile(rf'(?<!\d){y}\s*[년.\-/]\s*0?{m}\s*[월.\-/]\s*0?{d}(?!\d)'); v = set()
        for x in L:
            if y not in x or not r.search(x) or re.search(r'발행결정|납입일', x[:400]): continue
            c = [z.strip() for z in x.split('|')]; q = next((k for k, z in enumerate(c) if r.search(z)), 0)
            if len(c) < 5: v.add('?'); continue
            w = [z for z in c[q + 1:] if z]; st = [z for z in w if re.match(r'(?:전액 ?|조기 ?|만기 ?)?(?:상환|전환)(?:완료|됨)?(?:$|\(|[/ ])|^여$|^미상환|^일부|^부$', z)]
            if st: v.add('a' if re.match('미상환|일부|부$', st[0]) else 'g'); continue
            z = [k for k in w if re.fullmatch(r'\(?[\d,]+\)?|[-－]', k)][-2:]
            v.add('?' if not z else 'g' if len(z) == 2 and num(z[0]) == 0 and num(z[1]) else 'a' if num(z[0]) or num(z[-1]) else '?')
        if v: o.setdefault('see', {})[i['end']] = 'a' if 'a' in v else 'g' if 'g' in v else '?'
    # 재무상태표에서 그 이름의 사채가 모두 0 이 되었나: cv 전환사채, bw 신주인수권부사채 (지니너스). 작년 말에 있다가 없어졌을 때만
    q0 = next((i for i, x in enumerate(L) if x.startswith('#') and re.search(r'재무상태표$', x.replace(' ', ''))), None)
    if q0 is not None:
        Z = {}
        for x in L[q0 + 1:q0 + 160]:
            if x.startswith('#') and x.strip('# '): break
            c = [z.strip() for z in x.split('|')]
            if len(c) < 3: continue
            for k, r in (('cv', '전환사채'), ('bw', '신주인수권부사채'), ('eb', '교환사채')):
                if re.search(r, c[0]) or re.search('복합금융|^(?:유동성?)?사채', re.sub(r'\s', '', c[0])): Z.setdefault(k, []).append((num(c[1]), num(c[2]), bool(re.search(r, c[0]))))
        z = [k for k, v in Z.items() if any(b and m for _, b, m in v) and not any(a for a, _, _ in v)]
        if z: o['bs0'] = z
    if tab: o['tab'] = 1
    if none: o['none'] = 1
    if C: o['cb'] = C
    if P: o['paid'] = [p for p in P if p[1] >= '20260901']
    return t, o
def main(d):
    with mp.Pool(4) as p: R = dict(p.imap_unordered(one, sorted(glob.glob(d + '/*.txt.gz')), chunksize=20))
    json.dump(R, open(os.environ.get('LIVEFIL') or H + '/livefil.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); n = collections.Counter(k for o in R.values() for k in o); print('보고서', len(R), dict(n))
    return R
if __name__ == '__main__': main(sys.argv[1].rstrip('/'))
