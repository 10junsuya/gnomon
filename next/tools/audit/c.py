#!/usr/bin/env python3
"""감사기 C: 화면끼리의 어긋남과 이상한 글.  python3 -B tools/audit/c.py <화면 글.gz>"""
from base import *
import b as B
F = Fin(); HIT = collections.defaultdict(list)
def fact(t):
    try: s = open(f"{os.environ.get('FACTDIR', N + '/public/fact')}/{t}.js", encoding='utf8').read(); return json.JSONDecoder().raw_decode(s[s.index(']=') + 2:])[0]
    except OSError: return {}
FRAG = re.compile(r'(?:이며|하며|이고|하고|이다|입니다|합니다|됩니다|있음|없음|으로|에서|에게|부터|까지|에 ?대한|관련하여|따라|및|등의|또는)$|^[.,)\]·/]|[;:]$|^\(?주\d|(?:익월|당월|익월 ?말 ?현금|현금|어음|말일|정산)(?: ?조건)?$|^(?:내수|수출|국내|해외|합계|소계|기타|비고|구분|단위|주요 ?매입처|매입처)$')
OKF = re.compile(r'(?:카드|페이|크)어음|상품권|기프트|간편현금')
def names(t, f):
    for k, L, j in (('매입처', f.get('buy') or [], None), ('고객', (f.get('top') or {}).get('r') or [], 0), ('올해 제품', (f.get('now') or {}).get('r') or [], 1), ('지난해 제품', (f.get('sold') or {}).get('r') or [], 1)):
        for r in L:
            if j is None:
                yield '원재료', r.get('i') or '', r.get('q') or ''
                for z in r.get('s') or []: yield '매입처', z if isinstance(z, str) else str(z[0]), r.get('q') or ''
            else: yield k, str(r[j] or r[0] or ''), str(r[-1])
CMT = json.load(open(N + '/src/chainmore.json')).get('top', {})
S = B.screens(sys.argv[1]); KNOW = json.dumps(json.load(open(N + '/tools/intro.json')), ensure_ascii=False) if 0 else ''
AB = re.compile(r'^[A-Z][A-Z0-9&·,/\-. ]{1,14}$')
# C9, C10 첫 줄(소개 문장)만 보고 무엇을 파는지 알 수 있나. 흔한 줄임말(OKAY)은 빼고, 로마자 이름에 한글 뜻이 두 글자도 없으면 뜻 모를 이름
OKAY = set('AI IT LED PC TV LCD OLED LNG LPG LTE 5G CCTV USB GPS SNS CO2 DVD SUV CT MRI X-RAY SSD OEM ODM OTT PVC KT SK LG CJ GS'.split())
GENW = re.compile(r'제품|상품|부문|부분|사업부?|매출액?|용역|기타|부품|솔루션|시스템|장비|서비스|제조|판매|수출|내수|국내|해외|모듈|소재|수익|관련|[등외류및의용]|공사|도매|유통|플랫폼|디바이스|컴포넌트|유닛|재료|자재|프로젝트|시리즈|글로벌|메인|비즈|패키지|키트|세트')
VAGUE = re.compile(r'^(?:제\s*품|상\s*품|용\s*역|기\s*타|서비스|수수료|공사|매출|임대|제조|판매|유통|부품|장비|솔루션|시스템|도소매|수출|내수|국내|해외|자체|본사|사업|부문|물품|원부?/?자재|구축|유지보수|프로젝트|라이선스|개발|소재|완제|반제|완성|의|및|외|등|액|수익|/|·|ㆍ|\s|\(|\)|,)+$')
def lead(o): return next((x for x in (o.get('ov') or '').split('\n')[:8] if re.search(r'업종이에요|매출의 |매출은 |매출 비중|제품별 매출', x)), '')
def items(b):
    b = re.split(r'예요\.|이에요\.|나왔어요\.', (lambda m: b[m.start():] if m else '')(re.search(r'(?:올해 1~9월|20\d\d년[^.%]{0,24}?) 매출|사업보고서의 매출 표에', b)))[0]; m = re.search(r'매출의 ([\d.]+)%가 (.*?)(?:에서|$)', b)
    if m: return [(m[2], float(m[1]))]
    o = []
    for p in re.split(r', (?=[^()]*(?:\(|$))|(?<=%), ', re.sub(r'^.*?(?:매출은|비중은|적은 것은) ?(?:지역별로 )?', '', b)):
        m = re.match(r'(.+?) ([\d.]+)%$', p.strip()); p.strip() and o.append((m[1], float(m[2])) if m else (p.strip(), 0))
    return [x for x in o if x[0] != '그 밖']
def fogn(n):
    if not any(w.upper() not in OKAY for w in re.findall(r"[A-Za-z][A-Za-z0-9&.'\-]*", n)) or re.search(r'\([^()]*[가-힣]{2}[^()]*\)$', n) and not re.search(r'\((?:제품|상품|용역|국내|해외|제조|기타|\S*(?:부문|부분|사업부?))[^()]*\)$', n): return False
    return len(GENW.sub('', re.sub(r'[^가-힣]', '', re.sub(r'\([^()가-힣]*\)', '', n)))) < 2
for t in F.co:
    z = lead(S.get(t) or {}); I = items(z); told = re.search(r'업종이에요\. [^.]*(?:요)\.', re.sub(r'업종이에요\. (?:올해 1~9월|20\d\d년|사업보고서의|제품별|이 회사는 매출 대신).*', '업종이에요. ', z))
    for n, p in I: fogn(n) and HIT['C9 첫 줄에 뜻 모를 이름' + ('(하는 일 문장은 있음)' if told else '')].append([t, F.co[t][0], n, p, z[:140]])
    if z and not told and not re.search('은행|보험|증권|금융지주|지주', z[:16] + F.co[t][0]) and all(VAGUE.match(n) for n, _ in I): HIT['C10 무엇을 파는지 첫 줄에 없음'].append([t, F.co[t][0], z[:140]])
for t in F.co:
    f = fact(t); o = S.get(t) or {}
    for k, n, q in names(t, f):
        n = n.strip()
        if n and FRAG.search(n) and not OKF.search(n) and not (k != '매입처' and re.fullmatch(r'기타|수출|내수|국내|해외', n)): HIT[f'C2 이름에 조사나 문장 조각이 듦({k})'].append([t, F.co[t][0], n[:60], q[:90]])
        if n.count('(') != n.count(')'): HIT['C2b 이름의 괄호가 안 맞음'].append([t, F.co[t][0], k, n[:60], q[:90]])
    # C3 뜻 모를 줄임말만 있는 큰 제품(매출의 20% 넘음)이고 화면의 첫 줄에 그대로 나옴
    L0 = (o.get('ov') or '').split('\n')[0]
    for r in (f.get('now') or f.get('sold') or {}).get('r') or []:
        n = str(r[1] or r[0])
        if r[4] and r[4] >= 20 and AB.match(n) and n in L0 and not re.search(rf'{re.escape(n)} ?[(（]|\w\({re.escape(n)}', L0): HIT['C3 뜻 모를 줄임말이 첫 줄에 풀이 없이 나옴'].append([t, F.co[t][0], n, r[4], L0[:120]])
        P_ = [x.strip() for x in re.split(r',(?![^(]*\))', n)]
        if r[4] and r[4] >= 10 and len(P_) >= 2 and len(P_[0]) >= 4 and re.search(rf'{re.escape(P_[0])}(?:\([^)]*\))? [\d.]+%', L0): HIT['C4 여러 가지를 묶은 줄을 그 하나의 이름으로 부름'].append([t, F.co[t][0], r[0], n[:80], r[4], L0[:140]])
    # C11 3분기 표가 없어 지난해 사업보고서 표만 보여 주는 곳 (12월에 끝나는 회사)
    if F.co[t][4] == '12' and f:
        if f.get('buy') and not f.get('bq'): HIT['C11 원재료 표가 지난해 것뿐'].append([t, F.co[t][0]])
        if f.get('sold') and not f.get('now'): HIT['C11 제품 표가 지난해 것뿐'].append([t, F.co[t][0], 1 if f.get('div') else 0])
        if any((m.get('rate') or {}).get('2025') is not None for m in f.get('make') or []) and not any(m.get('q3') for m in f['make']): HIT['C11 가동률이 지난해 것뿐'].append([t, F.co[t][0]])
    if (f.get('top') or {}).get('say') and not f['top'].get('r') and not CMT.get(t, {}).get('r') and re.search(r'\d,\d{3}', f['top']['say']): HIT['C12 10% 고객의 금액이 글로만 있음'].append([t, F.co[t][0], f['top']['say'][-120:]])
    # C5 가동률 안내
    for x in f.get('rc') or []:
        m = next((m for m in f.get('make') or [] if m.get('q3') and abs((m['q3'][0] or 0) - x) < .06 and m['q3'][1] and m['q3'][2]), None)
        if m and abs(m['q3'][2] / m['q3'][1] * 100 - x) > 1.5: HIT['C5 가동률 안내 글이 틀림'].append([t, F.co[t][0], x, round(m['q3'][2] / m['q3'][1] * 100, 1)])
    # C7 같은 공시의 금액과 날이 화면마다 다름
    X = {}
    for i in B.evx(t):
        for z in [i['no'], i.get('no0')] + [y[1] for y in i.get('fix', [])]: z and X.setdefault(z, i)
    AM = re.compile(r'(?:([\d,]+)조 ?)?(?:([\d,.]+)억)? ?원'); amt = lambda s: [(float((m[0] or '0').replace(',', '')) * 1e4 + float((m[1] or '0').replace(',', ''))) for m in AM.findall(s) if m[0] or m[1]]
    for qid, q, ev, no in o.get('q', []):
        no = no if isinstance(no, str) else (no or ['', ''])[1] if len(no or []) > 1 else ''; i = X.get(no)
        if not i or not i.get('amt') or i['ty'] in ('cb', 'div', 'perf', 'law', 'cbback', 'pledge'): continue
        A = amt(q.replace('천억', '000억')); a = i['amt'] / 1e8
        if A and not any(abs(x - a) <= max(1, .01 * a) for x in A): HIT['C7 질문의 금액이 공시의 마지막 금액과 다름'].append([t, F.co[t][0], qid, round(a, 1), i['t'][:30], q[:120]])
    # C8 지주회사를 제 자회사와 견줌
if os.path.exists(N + '/public/propeer.js'):
    PE = js(N + '/public/propeer.js').get('co', {}); VS = json.load(open(N + '/src/vsmore.json'))
for k in sorted(HIT): print(k, len(HIT[k]), '건', len({x[0] for x in HIT[k]}), '곳')
dump('c', HIT)
