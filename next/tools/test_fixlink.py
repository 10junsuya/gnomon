"""정정 잇기 전수 검사: public/evx 의 이어 붙은 공시를 원문으로 다시 센다. python3 tools/test_fixlink.py <events-doc-kr 폴더>
맞은 짝: 앞판 금액이 정정표의 '정정 전'에 적혔거나, 금액이 그대로거나, 숨겼던 금액을 밝혔거나, 이름과 시작한 날이 모두 같다. 금액이 바뀌었다고 말하는 것은 정정표에 옛 금액이 있을 때만"""
import collections, glob, json, os, re, sys
import proevx as V
dc = sys.argv[1]; here = os.path.dirname(os.path.abspath(__file__)); n = collections.Counter(); bad = []
if not os.path.isdir(dc): sys.exit('원문 폴더가 없어요')
for f in sorted(glob.glob(here + '/../public/evx/*.js')):
    c = os.path.basename(f)[:-3]; I = [i for i in json.loads(re.search(r'\]=(.*)$', open(f, encoding='utf-8').read(), re.S)[1].rstrip(';'))['i'] if i['ty'] in ('con', 'inv', 'ma', 'sell') and i.get('fix')]
    if not I: continue
    D = V.docs(dc, c)
    for i in I:
        R = []
        for no in dict.fromkeys([i.get('no0', i['no'])] + [h[1] for h in i['fix']]):
            if no not in D: continue
            try: r = V.from_doc(i['ty'], D[no][1], D[no][2])
            except (IndexError, KeyError, TypeError, ValueError): r = None
            if r: R.append((no, r['t'], r.get('amt') or 0, r.get('s'), re.sub(r'\D', '', ' '.join(q[-2] if len(q) > 2 else '' for q in V.split(D[no][2])[0]))))
        for a, b in zip(R, R[1:]):
            n['짝'] += 1; same = V.pure(a[1]) == V.pure(b[1]); n['이름이 다른 짝'] += not same
            if not a[2] or not b[2]: n['금액을 밝히거나 숨김'] += 1; continue
            if abs(a[2] - b[2]) < 3 or abs(a[2] / b[2] - 1) < 1e-5: n['금액 같음'] += 1; continue
            if str(int(a[2])) in b[4]: n['옛 금액이 정정표에 있음'] += 1; continue
            if same and a[3] and a[3] == b[3]: n['이름과 시작한 날이 같음'] += 1; continue
            bad.append((c, a[:4], b[:4]))
        if i.get('a0') and len(R) > 1 and R[0][0] == i.get('no0') and not any(str(int(i['a0'])) in r[4] for r in R[1:]): bad.append((c, i['no'], '정정표에 없는 옛 금액', i['a0'], i['amt']))
print(dict(n), '틀린 짝', len(bad)); [print(*b) for b in bad[:15]]; sys.exit(bool(bad) or n['짝'] < 5000)
