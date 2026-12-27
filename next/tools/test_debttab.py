"""갚을 빚 표(debttab.json)를 만든 읽기와 다른 읽기로 다시 센다. python3 tools/test_debttab.py <보고서 원문 폴더>
다른 읽기: 나무를 세우지 않고, 원문을 뒤에서부터 훑어 '유동부채' 머리와 그다음 큰 머리 사이에서 빚 이름이 든 줄을 모은다. 부모와 자식이 다 빚이면 자식을 뺀다. 줄 하나하나가 원문에 있는지, 빠진 줄이 없는지, 유동부채를 넘지 않는지"""
import gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); T = json.load(open(H + '/debttab.json', encoding='utf8')); IN = sys.argv[1]
s = open(H + '/../public/prokr.js', encoding='utf8').read(); P = json.JSONDecoder().raw_decode(s[s.index('{'):])[0]; K = P['cols']; i3 = P['Q'].index('2026Q3')
WORDS = ('차입', '사채', '기업어음', '유동성장기부채', '유동장기부채', '유동성장기채무', '유동화채무', '전환권조정', '할증금', '할인발행차금', '신주인수권조정'); OUT = ('리스', '파생', '우선주', '보증', '차입원료', '공사채무', '조기상환권', '기타금융부채', '거래일손익'); SC = {'원': 1e-8, '천원': 1e-5, '백만원': 1e-2, '억원': 1, '십억원': 10}
def val(z): z = z.strip(); g = re.sub(r'[^\d.]', '', z).strip('.'); return 0. if not g or g.count('.') > 1 else (-1 if z[0] in '(-△▲−' else 1) * float(g)
bad = []; n = {'읽음': 0, '빚 있음': 0, '말 안 함': 0, '주석으로 나눔': 0}
for c, z in T.items():
    if 'x' in z: n['말 안 함'] += 1; continue
    n['읽음'] += 1; v = P['co'][c]; r = v[7][i3 - v[6]]; cl, ca = r[K.index('cl')], r[K.index('ca')]; L = gzip.open(f'{IN}/{c}.txt.gz', 'rt', errors='replace').read().split('\n'); S = {l.strip()[:150] for l in L}
    if abs(sum(x[1] for x in z['D']) - z['d']) > .05 + .01 * len(z['D']) or z['d'] > cl * 1.001 + .1 or z['c'] > ca * 1.001 + .1: bad.append((c, v[0], '합이나 크기', z['d'], cl))
    if any(re.sub(r'\s*\|\s*$', '', x[3])[:150] not in {re.sub(r'\s*\|\s*$', '', q) for q in S} and x[3][:120] not in ''.join(L) for x in z['D']): bad.append((c, v[0], '원문에 없는 줄'))
    if not z['d']: pass
    else: n['빚 있음'] += 1
    if 'd1' not in z: n['주석으로 나눔'] += 1; continue
    if z.get('w'):   # 이름을 '단기금융부채' 그대로 말하는 곳: 그 줄이 원문 재무상태표에 그대로 있고 다른 빚 줄은 없다
        n['이름 그대로'] = n.get('이름 그대로', 0) + 1
        if len(z['D']) != 1 or not re.fullmatch('(?:단기|유동)금융부채', z['w']) or not any(z['D'][0][3] in x for x in L): bad.append((c, v[0], '이름 그대로인데 원문 줄이 없음', z['D']))
        continue
    # 재무상태표 가운데 유동부채가 맞는 곳
    ok = False; best = None
    for i in range(len(L) - 1, -1, -1):
        q = re.sub(r'[\s\d.()ⅠⅡⅢⅣⅤIVX]', '', L[i].split('|')[0])
        if not re.fullmatch(r'(총)?유동부채(합계|총계|계|소계|\[.*)?', q): continue
        a = [x for x in L[i].split('|')[1:]]; u = None
        for j in range(i, max(-1, i - 400), -1):
            m = re.search(r'단위\s*[:：]?\s*([가-힣]+)', L[j])
            if m: u = SC.get(m[1]); break
            if L[j].startswith('## '): break
        u = u or 1e-8
        off = next((k for k, x in enumerate(a[:2]) if abs(val(x) * u - cl) <= max(.2, cl * .012)), 0 if not ''.join(a).strip() else None)
        if off is None: continue
        for step in (1, -1):
            R = []; j = i + step; tot = 0
            while 0 <= j < len(L) and '|' in L[j]:
                w = L[j].split('|'); k = re.sub(r'\s|\((?:주|\*)[^)]*\)', '', w[0]); k0 = re.sub(r'^[\W\d]*(?:[가-하][.)])?(?:[ⅠⅡⅢⅣⅤIVX]+\.)?', '', k)
                if re.match(r'비유동(?:성)?부채|부채총계|부채합계|자본|유동부채|부채$|비유동자산|자산총계|유동자산', k0): break
                x = val(w[1 + off]) if len(w) > 1 + off else 0
                if any(z_ in k for z_ in WORDS) and not any(z_ in k for z_ in OUT) and x: R.append(x)
                j += step
            if step < 0: R = R[::-1]
            k = 0
            while k < len(R):      # 부모 뒤에 자식이 이어지면 자식을 뺀다
                e = next((e for e in range(k + 2, len(R) + 1) if abs(sum(R[k + 1:e]) - R[k]) * u < .02 and e - k > 2), 0)
                if e: del R[k + 1:e]
                k += 1
            y = sum(R) * u
            if abs(y - z['d']) <= max(.05, 2e-4 * z['d']): ok = True; break
            if best is None or abs(best - z['d']) > abs(y - z['d']): best = y
        if ok: break
    if not ok: bad.append((c, v[0], '다른 읽기와 다름', z['d'], best and round(best, 2), [x[:2] for x in z['D']][:5]))
if '-v' in sys.argv: [print(*b) for b in bad]
# 이름난 틀림 (써보기11)
for nmx, d in (('조이시티', 985), ('타임X AI', 730.3), ('신세계인터내셔날', 2104.9), ('삼립', 1874.5), ('풍산', 9112.5), ('탑머티리얼', 662.6), ('크린앤사이언스', 284), ('지역난방공사', 12137.3), ('코스맥스', 9337), ('디아이동일', None), ('저스템', 179.3), ('에이치피오', 103.3), ('대호에이엘', 322)):
    c = next(c for c, v in P['co'].items() if v[0] == nmx)
    if d is None and not T[c].get('w') or d is not None and abs(T[c].get('d', 0) - d) > 1: bad.append((c, nmx, d, T[c].get('d')))
print('갚을 빚', n, '어긋남', len(bad)); [print(*b) for b in bad[:14]]; sys.exit(bool(bad) or n['읽음'] < 2250)
