"""매입처 칸에 쉼표로 적은 이름 가운데 빠진 것을 채운다: '현대제철 주식회사, (주)삼표산업'에서 앞의 이름이 '회사'로 끝난다고 빠졌다 (감사 F7b).
법인 표시(주식회사, 유한회사, ㈜, (주))가 앞이나 뒤에 하나 붙은 이름만, 그 칸의 다른 이름을 이미 읽었을 때만 넣는다.  python3 -B tools/supfix.py [--dry]"""
import json, os, re, sys, glob
N = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); LAW = r'(?:주식회사|유한회사|㈜|\(주\)|\(유\))'; norm = lambda s: re.sub(rf'\s|{LAW}', '', s)
P = open(f'{N}/public/prokr.js', encoding='utf-8').read(); CO = json.JSONDecoder().raw_decode(P, P.index('{', P.index('PROKR')))[0]['co']; CODE = {}
for t, c in CO.items(): CODE.setdefault(norm(c[0]), t)
OK = re.compile(rf'(?:{LAW} ?[가-힣A-Z&]{{2,14}}|[가-힣A-Z&]{{2,}}(?: [가-힣A-Z&]{{2,8}})? ?{LAW})'); n = 0; H = set()
for f in sorted(glob.glob(f'{N}/public/fact/*.js')):
    s = open(f, encoding='utf-8').read(); i = s.index(']=') + 2; J, e = json.JSONDecoder().raw_decode(s, i); t = os.path.basename(f)[:-3]; d = 0; me = {norm(CO[t][0])} if t in CO else set()
    for z in (J.get('buy') or []) + ((J.get('bq') or {}).get('r') or []):
        S = z.get('s') or []
        if not S or not z.get('q'): continue
        own = [norm(x[0]) for x in S]; c = next((c for c in reversed(z['q'].split('|')) if ',' in c and any(o and o in norm(c) for o in own)), '')
        if not c or re.search(r'습니다|매출', c): continue
        L = [re.sub(r'\(\*+\)|\s*(?:등|외)\s*$|^\s*[-ㆍ·]\s*', '', x).strip() for x in c.split(',')]; add = [x for x in L if OK.fullmatch(x) and len(norm(x)) > 1 and not any(norm(x) in o or o in norm(x) for o in own) and norm(x) not in me]
        if not add: continue
        new = S + [[x, CODE.get(norm(x), '')] for x in add]; pos = lambda x: norm(c).find(norm(x[0])); z['s'] = sorted(new, key=lambda x: pos(x) if pos(x) >= 0 else 999); n += len(add); d = 1; H.add(t)
        if '--dry' in sys.argv: print(t, CO.get(t, ['?'])[0], add, '←', c.strip()[:110])
    if d and '--dry' not in sys.argv: open(f, 'w', encoding='utf-8').write(s[:i] + json.dumps(J, ensure_ascii=False, separators=(',', ':')) + s[e:])
print('매입처 칸에서 빠졌던 이름', n, '개', len(H), '곳')
