"""한 파일 안에서 뒤에 쓴 회사가 얕아졌는지 재요. python3 order_check.py [파일 조각]"""
import glob, os, re, sys
key = sys.argv[1] if len(sys.argv) > 1 else ''
for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pages', f'*{key}*.txt'))):
    rows = []
    for b in re.split(r'(?m)^=', open(f, encoding='utf8').read())[1:]:
        fact = re.findall(r'(?m)^- (.*)', b)
        rows.append((b.split('|')[0].strip(), sum(bool(re.search(r'\d', x)) for x in fact), sum(map(len, re.findall(r'(?m)^> (.*)', b)))))
    if not rows: continue
    n0 = rows[0][1]; e0 = rows[0][2]
    bad = [t for t, n, e in rows[1:] if n < n0 * .75 or e < e0 * .65]
    print(os.path.basename(f), ' '.join(f'{t}:{n}/{e}' for t, n, e in rows), '얕아짐 ' + ' '.join(bad) if bad else '고름')
