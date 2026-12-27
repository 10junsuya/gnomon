# 보증, 담보, 대여의 상대가 자회사라고 공시에 적힌 것 → src/relsub.json [접수번호]. 있으면 '다른 회사'가 아니라 '자회사'라고 말한다 (asktold.js)
# 쓰는 법: python3 tools/relsub.py <공시 글 폴더>. bigafter.py 와 bigev 뒤에 돌린다
import gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); B = json.load(open(H + '/../src/bigafter.json'))['co']; s = open(H + '/../public/bigev.js', encoding='utf8').read(); G = json.JSONDecoder().raw_decode(s[s.index('{', s.index('=')):])[0]; G = G.get('co', G)
out, n = [], 0
for t in sorted(set(B) | set(G)):
    I = {e[3] for e in B.get(t, {}).get('ev', []) if e[0] in ('guar', 'lend')} | {e['no'] for e in (G.get(t) or {}).get('e', []) if isinstance(e, dict) and e.get('k') in ('aid', 'guar') and e.get('no')}
    p = f'{sys.argv[1]}/{t}.json.gz'
    if not I or not os.path.exists(p): continue
    D = json.load(gzip.open(p))
    for no in I:
        if no not in D: continue
        n += 1
        if re.search(r'자회사의 ?주요경영|종속회사의 ?주요경영', D[no][1]): continue   # 자회사가 낸 일은 관계가 그 자회사 기준이라 쓰지 않는다
        m = re.search(r'회사와의 ?관계[^\n]*', D[no][2]); c = [re.sub(r'\s', '', z) for z in m[0].split('|') if z.strip()] if m else []
        if len(c) > 1 and re.search(r'종속(?:회사|기업)|자회사', c[-1]): out.append(no)
json.dump(sorted(out), open(H + '/../src/relsub.json', 'w')); print('보증, 담보, 대여', n, '상대가 자회사', len(out))
