#!/usr/bin/env python3
"""회사가 적은 말(개요의 “…”)을 쉬운 말로 옮긴 요지. tools/easyq.txt(원문 앞 24자·길이|원문|요지 한 줄씩, 사람이 씀) → src/easyq.json {열쇠: 요지}
요지의 숫자는 원문에 꼭 있어야 하고(금액은 단위를 바꿔 견줌), 그 숫자에 붙은 방향(늘었다, 줄었다)이 원문과 같아야 한다. 하나라도 다르면 만들지 않고 멈춘다.
원문이 바뀌면 열쇠가 달라져 옛 요지는 저절로 안 쓰인다. python3 -B tools/easyq.py"""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__))
def key(q):
    h = 5381
    for c in re.sub(r'[^가-힣A-Za-z0-9]', '', q): h = (h * 33 + ord(c)) & 0xffffffff
    return format(h, 'x')
UP = r'증가|성장|상승|개선|확대|늘|인상|향상|신장|제고|급증|높|\+|추가|여 전환'; DN = r'감소|하락|축소|줄|△|둔화|저하|낮|악화|미뤄|\(-|개선된|증감|개선되|절감|이상 '
SKIP = r'1~9월|1년 (?:전|넘)|3분기|11년'
def nums(s): return [(m.start(), m.end(), float(m[0].replace(',', ''))) for m in re.finditer(r'\d[\d,]*(?:\.\d+)?', s)]
def check(q, g):
    bad = ['1~9월인지 원문에 없음'] if '1~9월' in g and not re.search('누적|누계|9월', q) else []; Q = nums(q); g0 = g; g = re.sub(SKIP, lambda m: '○' * len(m[0]), g)
    for i, j, v in nums(g):
        c = [v] + ([v * 100, v * 1e5] if g[j:j + 5].startswith('억') else []) + ([v * 1e4] if g[j:].startswith('조') else [])
        hit = [(a, b) for a, b, w in Q if any(abs(w - x) < 1e-6 for x in c)]
        if not hit: bad.append(f'{g[i:j]} 이 원문에 없음'); continue
        t = re.match(r'(?:%|배|억 원|조 [\d,]+억 원)?(?:으로|씩)? ?(늘|줄|올랐|떨어졌|낮)', g[j:])
        if t:
            up = t[1] in ('늘', '올랐'); W = [q[max(0, a - 22):b + 24] for a, b in hit]
            if not any(re.search(UP if up else DN, w) for w in W): bad.append(f'{g[i:j]} 의 방향이 원문과 다름')
    if re.search(r'추천|전망|유망|기대돼|주가가', g): bad.append('쓰지 않는 말')
    if not re.search(r'요\.$', g): bad.append('끝이 ~요가 아님')
    return bad
def main():
    out = {}; n = 0
    for l in open(H + '/easyq.txt', encoding='utf8'):
        if l.startswith('#') or '\t' not in l: continue
        q, g = l.rstrip('\n').split('\t'); b = check(q, g)
        if b: n += 1; print(q[:60], '|', g[:110], '|', '; '.join(b))
        out[key(q)] = g
    print('요지', len(out), '틀림', n)
    if n: sys.exit(1)
    json.dump(out, open(H + '/../src/easyq.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
if __name__ == '__main__': main()
