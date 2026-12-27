#!/usr/bin/env python3
"""합쳐진 칸의 매입처를 아래 줄까지: 펼친 표가 있는 사업보고서(칸 합침이 풀린 글)에서, 매입처를 읽은 줄과 같은 칸에 같은 이름이 든 줄을 찾는다
python3 buycarry.py <펼친 사업보고서 폴더> [fact 폴더] → 매입-이어.json {종목: {원문 줄: 매입처를 가져올 원문 줄}}. profact.py 가 원문 줄이 같을 때만 쓴다"""
import collections, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sp = lambda s: re.sub(r'\s', '', s or '')
def load(p): t = open(p, encoding='utf8').read(); return json.JSONDecoder().raw_decode(t[t.index(']=') + 2:])[0]
def nums(q): return [x for x in re.findall(r'\d{1,3}(?:,\d{3})+|\d{4,}', q)]
def carry(F, buy):
    """F 펼친 글. → {이름 없는 줄의 원문: 이름 있는 줄의 원문}"""
    L = [l for l in F.split('\n') if '|' in l]; C = [[sp(x) for x in l.split('|')] for l in L]; O = {}
    def at(b):
        """그 매입 줄이 펼친 글에서 어느 줄인가: 줄의 이름 칸과 큰 수가 모두 있는 곳. 하나로 정해질 때만"""
        q = b['q'].split(' // ')[0]; c = [sp(x) for x in q.split('|') if sp(x) not in ('', '-')]
        if not nums(q): return None
        big = [x for x in c if nums(x)]; I = [i for i, r in enumerate(C) if all(x in r for x in big) and all(any(x == y or len(x) > 1 and x in y for y in r) for x in c)]
        return I if I else None
    named = [(b, at(b)) for b in buy if b.get('s') and b.get('q')]
    for b in buy:
        if b.get('s') or b.get('own') or not b.get('q') or ' // ' in b['q']: continue
        I = at(b)
        if not I or re.search(r'㈜|\(주\)|주식회사', b['q'].split('|')[-1]): continue   # 제 줄의 끝 칸에 매입처를 따로 적은 줄
        own = {sp(x) for x in b['q'].split('|')}; hit = set()
        for i in I:
            for n, J in named:
                for j in J or []:
                    if abs(j - i) > 40 or len(C[i]) != len(C[j]): continue
                    nm = [sp(x) for x in n['q'].split(' // ')[0].split('|')]
                    for k, x in enumerate(C[j]):
                        # 매입처가 든 칸: 이름 있는 줄의 그 칸 글자가 이름을 모두 담고, 이름 없는 줄도 같은 칸에 같은 글. 그런데 그 줄의 원문에는 그 글이 없다(합쳐진 칸)
                        if x and x in nm and x == C[i][k] and x not in own and any(sp(s[0])[:4] in x or x in sp(s[0]) for s in n['s']): hit.add(n['q'])
        g = {tuple(sorted(s[0] for s in n['s'])) for n in buy if n.get('q') in hit}
        if len(g) == 1: O[b['q']] = sorted(hit)[0]
    return O
def main(B, fact):
    O = {}; n = 0
    for f in sorted(os.listdir(fact)):
        c = f[:6]; p = f'{B}/{c}.json.gz'; b = load(f'{fact}/{f}').get('buy') or []
        if not os.path.exists(p) or not any(x.get('s') for x in b) or all(x.get('s') for x in b): continue
        r = carry(str(json.load(gzip.open(p)).get('F') or ''), b); n += 1
        if r: O[c] = r
    json.dump(O, open(H + '/매입-이어.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0); print('본 회사', n, '이어 붙일 회사', len(O), '줄', sum(map(len, O.values()))); return O
if __name__ == '__main__': main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else H + '/../public/fact')
