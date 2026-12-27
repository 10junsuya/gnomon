#!/usr/bin/env python3
"""제품 표에서 매출의 15%가 넘는 줄 이름이 영어 줄임말뿐일 때, 회사가 보고서에 적은 풀이를 찾는다 → 후보 목록(기본 /tmp/gloss.json). 사람이 골라 src/gloss.js 에 옮긴다. 10 가운데 넷쯤은 틀린 후보라 그대로 쓰지 않는다
믿는 꼴 셋: 'PCB(인쇄회로기판)', '인쇄회로기판(PCB)', 표의 줄 'PCB | 인쇄회로기판'. 한글이 든 것만, 두 번 넘게 나왔거나 하나뿐일 때 가장 많이 나온 것.  python3 tools/gloss.py <3분기보고서 폴더> <사업보고서 글 폴더>"""
import collections, glob, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); AB = re.compile(r'^[A-Z][A-Za-z0-9&·,/\-. ]{1,16}$'); out = {}
NO = re.compile(r'^(?:이하|단위|주\d|당사|회사|연결|국내|해외|수출|내수|기타|제품|상품|매출|부문|사업|등|외|또는|및|관련|포함|비중|합계|주요|신규|당분기|전기)|[|]|이하|단위|㈜|\(주\)|\d{3}|합니다|있다|습니다|으로|에서|에 대|하는 |되는 |한다|위한|통해|대비|증가|감소|억원|백만')
def ok(z): z = z.strip(' ,.;:·-“”"\'‘’'); return z if 2 <= len(z) <= 26 and len(re.findall('[가-힣]', z)) >= 2 and not NO.search(z) else ''
for f in glob.glob(H + '/../public/fact/*.js'):
    t = os.path.basename(f)[:-3]; s = open(f, encoding='utf8').read()
    if ']=' not in s: continue
    F = json.JSONDecoder().raw_decode(s[s.index(']=') + 2:])[0]; W = {str(r[j]).strip() for k in ('now', 'sold') for r in (F.get(k) or {}).get('r') or [] for j in (1, 0) if r[4] and r[4] >= 15 and r[j] and AB.match(str(r[j]).strip())}
    if not W: continue
    x = ''
    try: x = gzip.open(f'{sys.argv[1]}/{t}.txt.gz', 'rt', errors='ignore').read()
    except OSError: pass
    try: x += '\n' + '\n'.join(r.get('mdna') or '' for r in json.loads(gzip.open(f'{sys.argv[2]}/{t}.json.gz').read())['reports'].values())
    except (OSError, KeyError): pass
    for w in W:
        C = collections.Counter(); e = re.escape(w)
        for m in re.finditer(rf'(?<![A-Za-z0-9])({e}) ?\(([^()\n|]{{2,60}})\)', x):
            for z in re.split(r'[,:;]', m[2]): ok(z) and C.update({ok(z): 2})
        for m in re.finditer(rf'([가-힣A-Za-z· ]{{2,24}}) ?\(({e})(?:[,: ][^()\n]{{0,40}})?\)', x): z = re.split(r'[은는을를]? (?:및|또는|등의|인|의|한|된|할|해) |[,·] ?', m[1])[-1]; ok(z) and C.update({ok(z): 1})
        if C:
            z, n = C.most_common(1)[0]
            if n >= 2 or len(C) == 1: out.setdefault(t, {})[w] = z
json.dump(out, open((sys.argv[3] if len(sys.argv) > 3 else '/tmp/gloss.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'), sort_keys=True); print('줄임말 풀이', sum(map(len, out.values())), '회사', len(out))
