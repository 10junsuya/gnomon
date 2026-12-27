# 산 자기 주식을 없앤다고 공시에 적은 것 → src/burnk.json [접수번호]. 있으면 '없앱니까'라고 되묻지 않는다 (asktold.js)
# 쓰는 법: python3 tools/burnk.py <공시 글 폴더>. bigafter.py 뒤에 돌린다
import json, gzip, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); B = json.load(open(H + '/../src/bigafter.json'))['co']; out, n = [], 0
for t, v in B.items():
    I = [e[3] for e in v.get('ev', []) if e[0] == 'buy']; p = f'{sys.argv[1]}/{t}.json.gz'
    if not I or not os.path.exists(p): continue
    D = json.load(gzip.open(p))
    for no in I:
        n += 1
        if no in D and re.search(r'소각할 ?예정|소각 ?예정|소각을 ?통한|소각 ?목적|소각을 ?위한|소각하는 것을 원칙|취득,? ?(?:및 ?)?소각|전량 ?소각', D[no][2]) and not re.search(r'승인되지 않을 경우 전량', D[no][2]): out.append(no)
json.dump(sorted(out), open(H + '/../src/burnk.json', 'w')); print('자기 주식을 사는 공시', n, '없앤다고 적은 것', len(out))
