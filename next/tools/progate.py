"""내보내기 전 문지기: 어제 판과 오늘 판(fact 폴더)을 견줘 이상하면 1로 끝나요. 걸리면 어제 판을 그대로 둬요.
python3 progate.py <어제 fact> <오늘 fact> [넘김.json]
넘김.json: {"경쟁 갈래 이름": {"to": 오늘 줄 수, "why": 까닭, "by": 날짜}}. 줄 수가 적힌 값과 같을 때 한 번만 통하고, 다른 값이면 다시 막아요"""
import collections, json, os, sys
KEY = ('make', 'buy', 'cust', 'comp', 'deal')
def load(d): return {f[:6]: json.loads(open(os.path.join(d, f), encoding='utf-8').read().split(']=', 1)[1]) for f in sorted(os.listdir(d)) if f.endswith('.js')}
def stat(D):
    n = collections.Counter(회사=len(D))
    for o in D.values():
        for k in KEY: n[k] += len(o.get(k) or [])
        n['comp'] += len(o.get('comp3') or [])   # 같은 시장을 두 보고서가 다 적으면 새 분기 것만 남겨서, 둘을 더해 세요
        for b in o.get('buy') or []: n['매입 금액'] += b.get('a') is not None; n['매입 억'] += b.get('a') or 0
        for c in o.get('cust') or []:
            for r in c[2]:
                if r[1] is not None and len(r) > 3: n['분모'] += 1; n['분모 모름'] += r[3] == '모름'
    return n
def compare(a, b, ok=None):
    """→ 막는 까닭들"""
    both = set(a) & set(b); gone, new = sorted(set(a) - set(b)), len(set(b) - set(a)); why = []
    A, B = stat({c: a[c] for c in both}), stat({c: b[c] for c in both})   # 줄 수는 두 판에 다 있는 회사끼리. 원문이 새로 온 회사 때문에 막히지 않게
    if new: print(f'새로 온 회사 {new}곳')
    if len(gone) > max(3, .005 * len(a)): why.append(f'사라진 회사 {len(gone)}곳: {gone[:5]}')
    for k in ('회사',) + KEY + ('매입 금액',):
        if A[k] and abs(B[k] / A[k] - 1) > .03 and (ok or {}).get(k, {}).get('to') != B[k]: why.append(f'{k} {A[k]} → {B[k]}')
    if B['분모'] and B['분모 모름'] / B['분모'] > max(.45, 1.3 * A['분모 모름'] / max(1, A['분모'])): why.append(f"분모 모름 {B['분모 모름']}/{B['분모']}")
    jump = [c for c in a if c in b and (lambda x, y: x and y and not .1 < y / x < 10)(*[sum(z.get('a') or 0 for z in o.get('buy') or []) for o in (a[c], b[c])])]
    if len(jump) > 5 and (ok or {}).get('매입 10배', {}).get('to') != len(jump): why.append(f'매입이 10배 넘게 달라진 회사 {len(jump)}곳: {jump[:5]}')
    return why
if __name__ == '__main__':
    ok = json.load(open(sys.argv[3], encoding='utf-8')) if len(sys.argv) > 3 and os.path.exists(sys.argv[3]) else {}
    for k, v in ok.items(): print('넘김:', k, v)
    w = compare(load(sys.argv[1]), load(sys.argv[2]), ok); print('\n'.join('막음: ' + x for x in w) or '통과'); sys.exit(bool(w))
