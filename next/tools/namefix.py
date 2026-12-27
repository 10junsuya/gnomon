#!/usr/bin/env python3
"""public/fact 의 이름 다듬기 (factall.sh 끝에서 돈다. 여러 번 돌려도 같다): ① '원재료 (내수)'처럼 뜻 없는 이름인데 같은 줄에 품목 이름이 있으면 그것으로 ② 고객 이름 뒤에 붙은 '이며', '등이며' ③ 이름 앞의 점과 줄표(부국철강 '.강관')
줄에 적힌 글자만 쓴다.  python3 tools/namefix.py [fact 폴더]"""
import collections, glob, json, os, re, sys
D = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__)) + '/../public/fact'; n = collections.Counter()
GEN = re.compile(r'^(원재료|상품|부재료|부자재|제품|기타|기타 원재료|원 재료)? ?\((내수|수입|국내|해외|수출)\)$'); BAD = re.compile(r'^\d|^(?:원재료|상품|제품|수입|내수|국내|USD)|^[A-Z]+$|매입$|^[\d,.()%△\-$￦₩\s/]*$|^(?:무|유|원|합 ?계|소 ?계|원 ?재 ?료|부 ?재 ?료|상 ?품|제 ?품|부 ?자 ?재|저 ?장 ?품|외주가공비|기 ?타|내 ?수|수 ?입|국 ?내|해 ?외|수 ?출|매입)$|사 ?(?:외|등)?$|외$|外$|등$|㈜|\(주\)|주식회사|부문|사업|[A-Z]{3,} [A-Z]')
TAIL = re.compile(r'\s*(?:등)?\s*(?:이며|하며|이고|입니다|으로서)$'); HEAD = re.compile(r'^(?:[\s.\-·ㆍ/]+(?=[가-힣A-Za-z])|주\d\)\s*)|\s*주\d\)$')
for f in glob.glob(D + '/*.js'):
    s = open(f, encoding='utf8').read()
    if ']=' not in s: continue
    a = s.index(']=') + 2; F, e = json.JSONDecoder().raw_decode(s[a:]); hit = 0
    for r in F.get('buy') or []:
        i = r.get('i') or ''; m = GEN.match(i)
        if m:
            c = [x.strip() for x in str(r.get('q') or '').split(' | ')]; sup = {z if isinstance(z, str) else z[0] for z in r.get('s') or []} | {str((r.get('mk') or ['', ''])[1])}; k = next((x for x in c[:4] if 1 < len(x) <= 24 and not BAD.search(x) and x not in sup and x != r.get('g')), None)
            if k: r['i'] = f'{k} ({m[2]})'; n['품목 이름'] += 1; hit = 1
        elif HEAD.search(i): r['i'] = HEAD.sub('', i); hit = 1; n['앞의 점'] += 1
    for k in ('now', 'sold'):
        for r in (F.get(k) or {}).get('r') or []:
            for j in (0, 1):
                if j == 1 and isinstance(r[1], str) and r[0] and re.fullmatch(r'[\s,.]*등?', r[1]) and r[1]: r[1] = ''; hit = 1; n['빈 이름'] += 1
                if isinstance(r[j], str) and HEAD.search(r[j]): r[j] = HEAD.sub('', r[j]); hit = 1; n['앞의 점'] += 1
    for L, j in ((F.get('cust') or [], 0), ((F.get('top') or {}).get('r') or [], 0)):
        for r in L:
            if isinstance(r[j], str) and TAIL.search(r[j]) and len(TAIL.sub('', r[j])) > 1: r[j] = TAIL.sub('', r[j]); hit = 1; n['고객 이름'] += 1
    T = F.get('top') or {}   # 앞 해 금액이 아주 작아 0.09억처럼 줄인 것: 같은 줄의 올해 숫자와 비로 다시 셈해 넷째 자리까지 (몫이 39.0%로 나오던 오름테라퓨틱)
    for y in T.get('y') or []:
        r = (T.get('r') or [])[y[0]] if y[0] < len(T.get('r') or []) else None; q = [float(x.replace(',', '')) for x in str(y[3]).split(' | ')[1:] if re.fullmatch(r'[\d,]+(?:\.\d+)?', x)]
        if r and y[1] and y[1] < 10 and len(q) >= 2 and q[0] and r[1]:
            v = round(q[1] * r[1] / q[0], 4)
            if v != y[1] and abs(v - y[1]) <= .0051: y[1] = v; hit = 1; n['앞 해 금액'] += 1
    if hit: open(f, 'w', encoding='utf8').write(s[:a] + json.dumps(F, ensure_ascii=False, separators=(',', ':')) + s[a + e:])
print('이름 다듬기', dict(n))
