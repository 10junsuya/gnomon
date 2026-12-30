#!/usr/bin/env python3
"""'3분기보고서에 지난해 표가 그대로 실려 있다'(fact 의 n9o)는 말을 원문으로 다시 본다. AI 없음. profact 뒤에 한 번
① 같은 이름의 줄이 새 값(날수나 시간이 준 것)으로 있으면 올해 1~9월 가동률로 넣고 n9 로 바꾼다 (대한해운 광업 273일 가운데 204일, 74.73%)
② 사업보고서에서 옮긴 줄이 3분기보고서에 모두 그대로 있을 때만 그 말을 남기고, 아니면 지운다
python3 -B tools/n9ofix.py <보고서 폴더>"""
import glob, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); D = sys.argv[1]; num = lambda z: float(re.sub(r'[,%\s]', '', z)) if re.fullmatch(r'\s*[\d,]+(?:\.\d+)?\s*%?\s*', z) else None; st = [0, 0, 0]
for f in sorted(glob.glob(H + '/../public/fact/*.js')):
    s = open(f, encoding='utf8').read()
    if '"n9o"' not in s: continue
    m = re.search(r'\]\s*=\s*\{', s); d, e = json.JSONDecoder().raw_decode(s, m.end() - 1); t = os.path.basename(f)[:-3]
    try: X = gzip.open(f'{D}/{t}.txt.gz', 'rt', errors='ignore').read().split('\n')
    except OSError: continue
    S = set(X); k = 0; W = [r for r in d['make'] if r.get('rate')]
    for r in W:
        q = next((q for q in reversed(r.get('q') or []) if num(q.split(' | ')[-1]) is not None and abs(num(q.split(' | ')[-1]) - next(iter(r['rate'].values()))) < .06), None)
        if not q: continue
        c = q.split(' | '); v = [num(z) for z in c]; name = [z for z, w in zip(c, v) if w is None]
        L = {l for l in X if l != q and l.count(' | ') == q.count(' | ') and [z for z in l.split(' | ') if num(z) is None] == name}
        L = [l for l in L if (w := [num(z) for z in l.split(' | ')]) and w[-1] is not None and w[-1] <= 200 and len(v) > 2 and v[-3] and w[-3] and .6 < w[-3] / v[-3] < .9 and abs(w[-2] / w[-3] * 100 - w[-1]) < .6]
        if len(L) == 1: r['q3'] = [num(L[0].split(' | ')[-1]), None, None, '', L[0]]; k += 1
    if k and k == len(W): d['n9'] = d.pop('n9o'); st[0] += 1
    elif k: d['n9'] = d.pop('n9o'); st[0] += 1
    elif not all(q in S for r in d['make'] for q in r.get('q') or []): del d['n9o']; st[1] += 1
    else: st[2] += 1; continue
    open(f, 'w', encoding='utf8').write(s[:m.end() - 1] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + s[e:])
print('지난해 표라던 곳: 올해 값을 읽음', st[0], '말을 지움', st[1], '정말 그대로', st[2])
