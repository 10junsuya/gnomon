"""한국 회사 글에 빠진 새 계약과 시설투자 찾기. 공시 원문(data-events-doc-kr 가지)의 금액이 그 회사 글에 있는지 봐요.
python3 새계약확인.py <공시 저장소> [YYYYMMDD부터] [코드 ...]   (먼저 git fetch origin +data-events-doc-kr:refs/remotes/origin/data-events-doc-kr)"""
import glob, gzip, json, re, subprocess, sys
repo, since, only = sys.argv[1], (sys.argv[2:3] or ['20261001'])[0], set(sys.argv[3:])
T = __file__.rsplit('/', 1)[0] + '/'; txt = {}
for f in glob.glob(T + 'pages/*.txt') + glob.glob(T + 'invest/*.txt'):
    for m in re.finditer(r'(?ms)^=(\d[0-9A-Z]{5})\b.*?(?=^=|\Z)', open(f).read()): txt[m[1]] = txt.get(m[1], '') + m[0]
get = lambda p, s: (re.search(p, s) or [None, ''])[1].strip()
n = 0
for c in sorted(only or txt):
    r = subprocess.run(['git', '-C', repo, 'show', f'origin/data-events-doc-kr:events-doc-kr/{c}.json.gz'], capture_output=True)
    if r.returncode or c not in txt: continue
    for k, v in sorted(json.loads(gzip.decompress(r.stdout)).items()):
        s = v[2]
        if k[:8] < since or '정정' in v[1]: continue
        a = get(r'(?:계약금액 총액\(원\)|계약금액\(원\)|투자금액\(원\)|확정 계약금액) \| ([\d,]+)', s)
        if not a: continue
        a = int(a.replace(',', '')) / 1e8; w = {f'{x:,}' for x in (round(a), int(a), round(a, 1))} | {f'{x / 10000:.{d}f}조' for x in (a,) for d in (1, 2)}
        if a >= 10000: w |= {f'{int(a) // 10000}조 {int(a) % 10000:,}'}
        if any(re.search(r'(?<![\d,.])' + re.escape(x) + ('' if '조' in x else r'(?:\.\d+)?억'), txt[c]) for x in w): continue
        n += 1; print(c, k[:8], round(a, 1), '억 |', get(r'(?:판매ㆍ공급계약 내용|체결계약명|투자구분) \| [^|\n]*\| ([^\n|]+)', s)[:46], '|', get(r'3\. 계약상대(?:방)? \| [^|\n]*\| ([^\n|]+)', s)[:22], '| 끝', get(r'종료일 \| (\d{4}-\d\d-\d\d)', s), '|', k)
print('글에 없는 새 공시', n)
