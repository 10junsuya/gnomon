# 그룹 안에서만 오간 돈 → src/inkin.json [접수번호]. 연결 재무제표로는 들어오거나 나간 돈이 없어 질문과 대본에서 묻지 않는다 (proafter.js)
#  자회사의 유상증자: 새 주식을 받는 쪽이 모두 종속회사나 이 회사(지배회사)일 때, 받는 쪽 표가 없으면 널리 파는 증자(공모)가 아닐 때
#  자회사끼리 사고판 것: HAND 에 하나씩 적음 (상대가 연결대상 종속회사 표나 이 회사 자신인지 보고서로 확인)
# 쓰는 법: python3 tools/inkin.py <공시 글 폴더>. bigafter.py 뒤에 돌린다
import json, gzip, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); B = json.load(open(H + '/../src/bigafter.json'))
co = next(v for v in B.values() if isinstance(v, dict) and any(isinstance(x, dict) and 'ev' in x for x in v.values()))
P = open(H + '/../public/prokr.js', encoding='utf8').read()
HAND = {'20260908800389': '에이플러스리얼티(종속회사)에게서', '20260908800393': '에이플러스라이프(종속회사)에게', '20261020800208': '디에스단석이 자회사에', '20260918900538': '계양전기(종속회사)가 해성디에스에', '20261007800630': '비지에프에코머티리얼즈가 비지에프에'}
N = lambda s: re.sub(r'\s|주식회사|유한회사|㈜|\(주\)|[.,()\-]', '', s).lower()
out, show = set(HAND), []
for t, v in co.items():
    I = [e[3] for e in v.get('ev', []) if e[0] in ('paid', 'cb')]; LD = [e[3] for e in v.get('ev', []) if e[0] == 'lend']
    p = f'{sys.argv[1]}/{t}.json.gz'
    if not (I or LD) or not os.path.exists(p): continue
    D = json.load(gzip.open(p)); me = N(re.search(rf'"{t}":\["([^"]+)"', P)[1]) if re.search(rf'"{t}":\["([^"]+)"', P) else ''
    for no in LD:   # 이 회사가 종속회사에 빌려준 돈
        m = re.search(r'회사와의 ?관계[^|\n]*\|([^|\n]*)', D[no][2]) if no in D else None
        if m and re.search(r'종속|자회사', m[1]) and not re.search('종속회사|자회사', D[no][1]): out.add(no)
    for no in I:
        if no not in D or not re.search('종속회사|자회사', D[no][1]): continue
        b = D[no][2]; i = b.rfind('제3자배정 대상자 |'); R = []
        for l in b[i:].split('\n')[1:60] if i > 0 else []:
            c = [x.strip() for x in l.split('|')]
            if len(c) < 4: break
            R.append(c[:2])
        inn = lambda r: bool(re.fullmatch(r'종속(회사|기업)|자회사|지배(회사|기업)|모회사|최대주주', re.sub(r'\s', '', r[1]))) or bool(me) and N(r[0]) == me
        ok = all(inn(r) for r in R) if R else not re.search(r'일반 ?공모|주권상장법인|코스닥시장 ?상장|유가증권시장 ?상장', b) and '전환사채' not in D[no][1] and '교환사채' not in D[no][1]
        show.append((t, no, ok, D[no][1][:26].strip(), [r[0][:16] for r in R][:3]))
        if ok: out.add(no)
json.dump(sorted(out), open(H + '/../src/inkin.json', 'w')); print('그룹 안의 돈', len(out), '바깥도 든 증자', sum(not s[2] for s in show))
if os.environ.get('SHOW'): [print(*s) for s in show]
