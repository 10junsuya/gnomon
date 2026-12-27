#!/usr/bin/env python3
"""한 일을 고쳐 낸 공시가 앞 공시에 이어지지 않아 두 줄이 된 것을 하나로 모은다 → public/evx 를 고쳐 쓴다 (proevx.py 다음에 돌린다). AI 없음
이어짐의 조건: 같은 갈래, 나중 줄이 '고친 공시'이고 그 줄에 적힌 처음 낸 날(old)이 앞 줄의 낸 날이나 처음 낸 날과 같거나 사흘 안, 그리고
  ① 이름이 같거나  ② (회사 이름이 바뀐 것) 끝나는 날과 거래 뒤 지분율이 같고 금액이 2% 안
남는 줄은 마지막에 낸 것의 값, 처음 낸 날, 고친 기록을 합친 것. 돌릴 때마다 같은 결과가 나온다.   python3 -B tools/evdup.py [evx 폴더] [--dry]"""
import collections, datetime, glob, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); dry = '--dry' in sys.argv; DIR = next((a for a in sys.argv[1:] if not a.startswith('-')), H + '/../public/evx'); n = collections.Counter(); ex = []
pure = lambda s: re.sub(r'[^가-힣a-z0-9]', '', re.sub(r'\([^)]*\)|주식회사|㈜', '', (s or '').lower())); D = lambda s: datetime.date(int(s[:4]), int(s[4:6]), int(s[6:8])); day8 = lambda s: isinstance(s, str) and re.fullmatch(r'20\d{6}', s)
last = lambda i: max([i['d']] + [h[0] for h in i.get('fix', []) if h]); raw = lambda i, k: next((r[1] for r in i.get('raw', []) if len(r) > 1 and r[0] == k), None)
KEY = {'ma': 1, 'sell': 1, 'inv': 1, 'merge': 1, 'paid': 1, 'cb': 1, 'div': 1, 'burn': 1, 'buy': 1, 'con': 1, 'guar': 1, 'red': 1, 'free': 1, 'loan': 1}
def same(a, b):
    """a 앞 줄, b 고친 줄"""
    if a['ty'] != b['ty'] or a['ty'] not in KEY or a.get('off') or b.get('off') or b.get('u') or a.get('u') or not (day8(b.get('old')) or a['ty'] == 'div' and b.get('old') == 1) or not b.get('fix'): return False
    if a['ty'] == 'div': return a['no'] != b['no'] and a['d'] <= last(b) and (a['d'] == b['old'] or b['old'] == 1 and (D(last(b)) - D(a['d'])).days <= 120) and re.sub(r',.*', '', a['t']) == re.sub(r',.*', '', b['t']) and bool(raw(a, '배당 기준일')) and raw(a, '배당 기준일') == raw(b, '배당 기준일')
    root = {a['d'], a.get('old') if day8(a.get('old')) else a['d']} | {h[0] for h in a.get('fix', []) if h}
    if not any(r == b['old'] for r in root) and not (a['ty'] in ('ma', 'sell', 'inv') and any(abs((D(r) - D(b['old'])).days) <= 3 for r in root)): return False
    if a.get('no') == b.get('no'): return False
    A, B = a.get('amt') or 0, b.get('amt') or 0; nm = pure(a['t']) == pure(b['t']); near = A and B and abs(A / B - 1) <= .02; e = a.get('end') and a.get('end') == b.get('end')
    if a['ty'] in ('paid', 'guar', 'loan', 'buy', 'burn', 'red', 'free'): return nm and b['old'] == a['d'] and bool(near) and (e or not a.get('end') or not b.get('end') or a['ty'] in ('paid', 'burn')) and (not a.get('who') or not b.get('who') or pure(a['who'])[:4] == pure(b['who'])[:4])   # 이름이 갈래뿐이라 금액까지 같아야 한다
    if a['ty'] in ('cb', 'con'): return nm and b['old'] in root and bool(near) and (not a.get('who') or not b.get('who') or pure(a['who'])[:4] == pure(b['who'])[:4])
    if nm: return not (A and B) or abs(A / B - 1) <= .35
    return bool(a['ty'] in ('ma', 'sell') and near and e and raw(a, '거래 뒤 지분율') == raw(b, '거래 뒤 지분율') and raw(a, '거래 뒤 지분율'))
for f in sorted(glob.glob(DIR + '/*.js')):
    t = open(f, encoding='utf8').read(); p = t.index(']=') + 2; X, k = json.JSONDecoder().raw_decode(t[p:]); I = X['i']; go = True; ch = 0
    while go:
        go = False
        for b in I:
            L = [a for a in I if a is not b and same(a, b)]
            if len(L) != 1: continue
            a = L[0]; new, old = (b, a) if (last(b), b['no']) >= (last(a), a['no']) else (a, b); d0 = min([a['d'], b['d']] + [z for z in (a.get('old'), b.get('old')) if day8(z)]); fx = {h[1]: h for h in [*a.get('fix', []), *b.get('fix', [])] if len(h) > 1}
            z = {**new, 'd': a['d'], 'fix': sorted(fx.values(), key=lambda h: (h[0], h[1]))}; z['no0'] = a.get('no0', a['no']); 
            if 'old' in a: z['old'] = a['old']
            else: z.pop('old', None)
            if a.get('amt') and new.get('amt') and a['amt'] != new['amt'] and 'a0' not in z: z['a0'] = a.get('a0', a['amt'])
            ex.append((os.path.basename(f)[:6], a['ty'], a['d'], a['t'][:28], a.get('amt'), '+', b['d'], b['t'][:28], b.get('amt'), '→', z.get('amt'))); n[a['ty']] += 1; ch += 1
            I = [z if x is a else x for x in I if x is not b]; go = True; break
    if ch and not dry:
        X['i'] = sorted(I, key=lambda i: (last(i), i['no']), reverse=True) if False else I; g = open(f + '.tmp', 'w', encoding='utf8'); g.write(t[:p] + json.dumps(X, ensure_ascii=False, separators=(',', ':')) + t[p + k:]); g.close(); os.replace(f + '.tmp', f)
print('두 줄이던 것을 모음', sum(n.values()), dict(n))
if dry: [print(*x) for x in ex[::max(1, len(ex) // 45)]]
