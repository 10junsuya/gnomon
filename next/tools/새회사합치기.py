# tools/new/*.json 의 새 회사를 앱 자료에 한 줄씩 더해요. 이미 있으면 그 줄을 바꿔요.  python3 tools/새회사합치기.py us-new-b
import json, os, re, sys
T = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(T, '..', '..', 'data')
rd = lambda p: json.load(open(p, encoding='utf-8'))
def put(path, items):
    s = open(path, encoding='utf-8').read(); head = '\n "co": {\n'; assert s.count(head) == 1
    for t, e in items.items():
        if t in json.loads(s)['co']:
            s, n = re.subn(r'\n  "%s": .*?(,?)\n(?=  "| \})' % re.escape(t), lambda m: '\n  %s: %s%s\n' % (json.dumps(t), json.dumps(e, ensure_ascii=False), m[1]), s, count=1, flags=re.S); assert n == 1, t
        else:
            s = s.replace(head, head + '  %s: %s,\n' % (json.dumps(t), json.dumps(e, ensure_ascii=False)))
    d = json.loads(s)['co']; assert all(d[t] == e for t, e in items.items())
    open(path, 'w', encoding='utf-8').write(s)
for name in sys.argv[1:]:
    new = rd(f'{T}/new/{name}.json'); qf = f'{T}/new/{name}-q.json'; q = rd(qf) if os.path.exists(qf) else {}; memo = q.pop('_note', {}); cur = q.pop('_cur', {})
    assert all(len(r) == 4 for rows in q.values() for r in rows)
    put(f'{R}/companies_aleph.json', new)
    for rows in q.values():   # 상장 전이라 숫자가 없는 앞 분기는 빼요
        while rows and rows[0][1:] == [None] * 3: rows.pop(0)
    if q: put(f'{R}/quarterly_hand.json', {t: {'name': new[t]['ko'], 'cur': cur.get(t, 'USD'), 'src': '회사 분기 발표' if t in {'FNCNF', 'MHVIY', 'GZPZY', 'WRTBY', 'KMAR', 'AMKBY', 'YSHLF', 'IFNNY', 'RNECY', '2454', 'KXIAY', 'SIUIF', 'DSCSY', 'SHECY', 'ASMIY', 'BESIY', 'NTDOY', 'LVMUY', 'LRLCY', '2317', 'TCEHY', 'XIACY', 'BYDDY', 'RHHBY', 'VWAGY'} else '회사 분기 발표 · SEC 공시', 'q': [[*r, 0] for r in rows], **({'note': memo[t]} if t in memo else {})} for t, rows in q.items()})
    print(name, {t: (len(r), r[-1][0]) for t, r in q.items()} or list(new))
