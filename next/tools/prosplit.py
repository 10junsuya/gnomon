#!/usr/bin/env python3
"""회사가 나뉘거나 합쳐지고 사업을 사고판 일의 표 → split.json (prokr.py 가 public/prokr.js 의 spl 로 싣는다). 칸의 뜻은 src/prosplit.js 머리.
python3 prosplit.py [분기보고서 글 폴더] [events-doc-kr 폴더]
① 공시 표(public/evx)의 분할, 합병, 사업 양수도 가운데 끝나는 날이 2025-10-01 뒤인 것 ② 공시 원문의 분할 표에서 사업 이름, 순자산, 두 사업의 매출 ③ splithand.json: 3분기보고서 문장에서 옮긴 것. 문장이 원문에 그대로 있을 때만 싣는다
자회사가 한 물적분할과 자회사끼리의 합병은 연결 숫자가 바뀌지 않아 빼고, 거둬들인 것도 뺀다."""
import collections, glob, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); IN = sys.argv[1] if len(sys.argv) > 1 else '/tmp/qkr/quarter-kr'; DOC = sys.argv[2] if len(sys.argv) > 2 else '/tmp/evk/src/events-doc-kr'
FROM = '20251001'; sq = lambda s: re.sub(r'\s+', ' ', str(s or '')).strip(); num = lambda s: (lambda m: int(m[0].replace(',', '')) if m else None)(re.search(r'\d[\d,]{4,}', str(s or '')))
corp = lambda s: sq(re.sub(r'\([^()]*\)|㈜|주식회사|\(가칭\)|\([A-Za-z].*$', ' ', sq(s)))
key = lambda s: re.sub(r'[\s().,·&㈜]|주식회사', '', s).lower()
def js(p): s = open(p, encoding='utf8').read(); return s
def cells(x, *ks):
    """'7. 분할설립회사 | 주요사업 | 주요사업 | 값' 에서 ks 가 차례로 들어 있는 첫 줄의 마지막 값"""
    for l in x.split('\n'):
        c = [sq(z) for z in l.split(' | ')]
        if len(c) > 1 and all(any(k in re.sub(r'\s', '', z) for z in c[:-1]) for k in ks): return c
    return None
def biz(x, raw=''):
    """떼어 내는 사업의 이름"""
    for t in (sq(cells(x, '분할방법')[-1]) if cells(x, '분할방법') else '', sq(cells(x, '분할목적')[-1]) if cells(x, '분할목적') else ''):
        m = re.search(r'영위하는 사업 ?(?:부문)? ?(?:중|가운데),? ?([^,()]{2,34}?) ?(?:사업 ?)?부문', t) or re.search(r'분할회사(?:는|가)? ?([^,()]{2,34}?) ?사업 ?부문을 ?(?:인적|물적)?분할', t)
        if m and not re.search('분할대상|아래', m[1]): return re.sub(r' ?사업$', '', m[1]).strip()
    c = cells(x, '분할설립회사', '주요사업'); v = c[-1] if c else raw; v = sq(v); return v if v and len(v) <= 34 and v not in ('-',) else ''
def neat(n):
    n = re.sub(r'^.{0,30}?(?:가지고 있는|보유한|영위하는) ', '', sq(n)); n = re.sub(r'^(?:재단법인|주식회사|\(주\))? ?[^ ]{2,20}(?:주식회사|\(주\))?의 (?=\S)', '', n); n = re.sub(r'^\S+(?:\(주\)|주식회사) (?=\S)', '', n); n = re.sub(r'^\S+ 주식회사(?:의)? (?=\S)', '', n); return re.sub(r' ?(?:관련 ?)?사업(?: ?부문)?$', '', n).strip()
def main():
    s = js(H + '/../public/prokr.js'); P = json.JSONDecoder().raw_decode(s[s.index('{'):])[0]; CO = P['co']; NAME = {key(v[0]): c for c, v in CO.items()}; out = collections.defaultdict(list); st = collections.Counter()
    rc = P['cols'].index('rev'); yr = lambda v: (lambda z: sum(z) if len(z) == 4 and None not in z else None)([r and r[rc] for r in v[7][-4:]])
    code = lambda w, me: next((c for c in [NAME.get(key(w))] if c and c != me), None)
    for c, v in CO.items():
        f = f'{H}/../public/evx/{c}.js'
        if not os.path.exists(f): continue
        s = js(f); I = json.JSONDecoder().raw_decode(s[s.index(']=') + 2:])[0]['i']; gone = [i for i in I if i['ty'] == 'merge' and re.search('철회', i['t'])] + [{'d': i['d'], 't': '회사 분할 합병, '} for i in I if i['ty'] != 'merge' and re.search('(?:분할|합병).{0,8}철회', i['t'])]
        I = [i for i in I if (i.get('end') or '') >= FROM and not i.get('off') and not i.get('u') and not i.get('sub') and (i['ty'] == 'merge' or i['ty'] in ('ma', 'sell') and re.search(r'영업(?:일체|부문)? ?양|사업(?:일체|부문)? ?양', i['t']))]
        if not I: continue
        D = {}; g = next(iter(glob.glob(f'{DOC}/{c}*')), None)
        if g: D = json.loads((gzip.open if g.endswith('gz') else open)(g, 'rt').read())
        con = v[3] == '연결'; seen = set()
        for i in I:
            r = dict(i.get('raw') or []); x = D.get(i['no'], ['', '', ''])[2]; e = {'d': i['end'], 'no': i['no']}
            if any(z['d'] >= i['d'] and i['t'].split(',')[0].split()[-1][:2] in z['t'] for z in gone) or x and any('철회' in y[1] and y[0] >= i['d'] and re.search('분할' if '분할' in i['t'] else '합병', y[1]) for y in D.values()): st['거둬들임'] += 1; continue
            if i['t'].startswith('회사 분할'):
                m = (sq(cells(x, '분할방법')[-1]) if cells(x, '분할방법') else '') + r.get('방식', '') + r.get('분할 비율', '')
                k = 'spin' if '인적분할' in m and not re.search(r'물적분할', m.split('인적분할')[0]) else 'drop' if '물적' in m else None
                if not k: st['분할 갈래를 모름'] += 1; continue
                y = x[x.rfind('분할방법'):] if x else ''; b = x if x else ''; q = []
                rv, kp, na = (cells(b, *z) for z in (('분할설립회사', '신설사업부문최근사업연도매출액'), ('존속회사', '존속사업부문최근사업연도매출액'), ('분할설립회사', '자본총계')))
                e.update(k=k, n=biz(b, r.get('새 회사가 할 일', '')), w=corp(i['t'].split(',', 1)[1] if ',' in i['t'] else i.get('who') or ''), rv=(lambda z: z and round(z / 1e8, 1))(num(rv[-1]) if rv else num(r.get('나뉘는 부문 매출'))), keep=(lambda z: z and round(z / 1e8, 1))(num(kp[-1]) if kp else None), eff=int(k == 'spin' or not con))
                if na: j = next((n for n, z in enumerate(na) if '자본총계' in re.sub(r'\s', '', z)), 0); a = num(na[j + 1]) if j + 1 < len(na) else None; e['na'] = a and round(a / 1e8, 1)
                e['q'] = [' | '.join(dict.fromkeys(z))[:300] for z in (rv, na, cells(b, '분할일정', '분할기일')) if z]
            elif i['t'].startswith(('합병', '주식교환')):
                rel = r.get('상대와의 관계', ''); ratio = r.get('합병 비율', ''); tail = [float(z) for z in re.findall(r'[:：]\s*([\d.]+\d)', ratio)]
                if i['t'].startswith('주식교환'): continue
                body = (sq(cells(x, '합병방법')[-1]) if cells(x, '합병방법') else '') + (sq(cells(x, '중요영향')[-1]) if cells(x, '중요영향') else ''); me = re.search(r'존속회사 ?[:：]? ?([^-,()]{2,30})', body)
                if re.search('모회사|최대주주', rel) and i['t'] and me and key(v[0]) not in key(me[1]): continue   # 이 회사가 사라지는 쪽
                pair = re.match(r'\s*([^:：=]{2,40}?)(?:보통주식?|기명식)?\s*[:：]', ratio)
                if pair and re.search('[가-힣]', pair[1]) and key(v[0])[:4] not in key(pair[1]) and key(corp(i.get('who') or '')) in key(corp(pair[1])): continue
                kin = bool(re.search('자회사|종속', rel)) or tail and max(tail) < 1e-4 or re.search(r'(?:완전 ?)?(?:자회사|종속회사)인', body)
                n = cells(x, '합병상대회사', '매출액'); j = next((q for q, z in enumerate(n or []) if '매출액' in re.sub(r'\s', '', z)), None); sv = num(n[j + 1]) if n and j is not None and j + 1 < len(n) else None
                if key(corp(i.get('who') or '')) == key(v[0]) and kin: i = {**i, 'who': '다른 회사'}
                e.update(k='kin' if kin else 'in', n='', w=corp(i.get('who') or i['t'].split(',', 1)[-1]), rv=sv and round(sv / 1e8, 1), eff=int((not kin or not con) and not (sv and yr(v) and sv / 1e8 < yr(v) * .05)), q=[' | '.join(dict.fromkeys(n))[:300]] if n else [])
            else:
                e.update(k='buy' if i['ty'] == 'ma' else 'sell', n=re.sub(r' ?(?:영업|사업)?(?:일체|부문)? ?양[수도]$', '', i['t'])[:40], w=corp(i.get('who') or ''), a=i.get('amt') and round(i['amt'] / 1e8, 1), eff=1, q=[])
            e['n'] = neat(e['n']) if e.get('n') else ''
            if e['k'] == 'in' and (re.search('기업인수목적|스팩', e['w']) or key(e['w']) == key(v[0])): e.update(w='상장하려고 만든 껍데기 회사(스팩)', eff=0)
            t = (e['k'], key(e['w']))
            if t in seen: continue
            seen.add(t); e['wc'] = code(e['w'], c); out[c].append(e); st[e['k']] += 1
    for c, L in json.load(open(H + '/splithand.json', encoding='utf8')).items():
        for e in L:
            if e.get('fix'): [z.update(n=e['n']) for z in out[c] if z['k'] == e['fix']]
        L = [e for e in L if not e.get('fix')]
        f = f'{IN}/{c}.txt.gz'; t = gzip.open(f, 'rt', errors='replace').read() if os.path.exists(f) else ''; no = (re.search(r'2026\.09.*?rcpNo=(\d{14})', t) or ['', ''])[1]
        for e in L:
            if sq(e['q']) not in sq(t): print('원문에 없는 문장', c, e['q'][:60]); st['손 표 버림'] += 1; continue
            if any(z['k'] == e['k'] and z['d'][:6] == e['d'][:6] for z in out[c]): continue
            out[c].append({**e, 'q': [e['q']], 'no': no, 'wc': code(e['w'], c)}); st['손 ' + e['k']] += 1
    # 인적분할은 3분기보고서의 자본변동표에 떼어 낸 실제 순자산이 있다
    for c, L in out.items():
        for e in L:
            if e['k'] == 'spin' and e['d'] <= '20260930' and os.path.exists(f'{IN}/{c}.txt.gz'):
                t = gzip.open(f'{IN}/{c}.txt.gz', 'rt', errors='replace').read()
                for m in re.finditer(r'(?m)^(?:인적)?분할[^|\n]{0,12} \| (.*)$', t):
                    z = [num(w) for w in m[1].split(' | ')]; z = [w for w in z if w]
                    if len(z) >= 4 and '(' in m[1].split(' | ')[-1]:
                        a = z[-1] / 1e8
                        if a < 1: a = z[-1] / 1e5
                        if e.get('na') and .5 < a / e['na'] < 2: e['na'] = round(a, 1); e['q'].append(sq(m[0])[:300]); e['nad'] = 1
                        break
        L.sort(key=lambda e: e['d'], reverse=True); [e.pop(k) for e in L for k in [k for k in e if e[k] in (None, '', [])]]
    # 떼어 낸 사업 때문에 비교 회사로 고른 곳 (토비스의 차량용 디스플레이 → 탑런토탈솔루션). 까닭은 public/near 에 있다
    for c, L in out.items():
        for e in L:
            f = f'{H}/../public/near/{c}.js'
            if e['k'] not in ('spin', 'sell', 'out') or not e['eff'] or not e.get('n') or e['d'] > json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/../src/live.json'))['asof'] or not os.path.exists(f): continue
            z = js(f); W = [w for w in re.split(r'[ ,·()]+', e['n']) if len(w) >= 2 and not re.fullmatch('사업|부문|가운데|등|공장|디스플레이|소재|제조|솔루션', w)]
            x = [r[0] for r in json.JSONDecoder().raw_decode(z[z.index(']=') + 2:])[0] if any(k[0] in 'psr' and any(w in str(v) for w in W for v in k[1:] if isinstance(v, str)) for k in (r[1] or [])) and not any(k[0] in 'ps' and not any(w in str(v) for w in W for v in k[1:] if isinstance(v, str)) for k in (r[1] or []))]
            if x: e['x'] = x
    out = {c: L for c, L in out.items() if L}; json.dump(out, open(H + '/split.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print('나누고 합친 일', len(out), '곳', dict(st)); return out, CO
if __name__ == '__main__':
    o, CO = main()
    if '-v' in sys.argv: [print(c, CO[c][0], json.dumps({k: x for k, x in e.items() if k != 'q'}, ensure_ascii=False)) for c, L in o.items() for e in L if e['k'] != 'kin']
