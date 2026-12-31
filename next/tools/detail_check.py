"""회사 페이지가 얕아지지 않게 막는 검사. python3 detail_check.py [파일이름 조각]  → 기준에 못 미치는 곳이 있으면 끝값 1
기준은 글자 수가 아니라 알맹이: 항목 수, 항목마다 사실(값) 수, 숫자가 든 사실, 이름을 댄 거래 상대, 출처, 회사만의 탭 이름, 새 그림"""
import json, os, pathlib, re, sys, tempfile
H = pathlib.Path(__file__).parent; key = sys.argv[1] if len(sys.argv) > 1 else ''
import subprocess; T = tempfile.mktemp(); subprocess.run([sys.executable, str(H/'pages.py')], check=True, stdout=subprocess.DEVNULL, env={**os.environ, 'PAGES_OUT': T})   # 여럿이 같이 돌려도 안 부딪히게
O = json.loads(open(T).read()); os.remove(T); co = {}
for f in sorted((H/'pages').glob('*.txt')):
    for l in f.read_text().splitlines():
        if l.startswith('='): co[l[1:].split('|')[0].strip()] = f.stem
MIN = {'항목': 7, '탭': 3, '항목당 사실': 4, '숫자 든 사실': 12, '거래 상대': 4, '출처': 3}
GEN = {'제품', '사업', '실적', '기타', '브랜드', '회사', '서비스', '고객', '전망', '실적 · 전망'}
arts = {}; bad = 0; av = {}
for t, d in O.items():
    its = [i for c in d['cats'] for i in c['items']]; sp = [s for i in its for s in i['specs']]
    r = {'항목': len(its), '탭': len(d['cats']), '항목당 사실': round(len(sp)/len(its), 1), '숫자 든 사실': sum(bool(re.search(r'\d', b)) for a, b in sp), '거래 상대': len(d.get('up', []))+len(d.get('down', [])), '출처': len(d['src'])+(1 if d['keep'] else 0)}
    av.setdefault(co[t], []).append(r)
    m = [f'{k} {r[k]}<{v}' for k, v in MIN.items() if r[k] < v]
    m += ['흔한 탭 이름: '+c['k'] for c in d['cats'] if c['k'] in GEN]
    m += ['사실 3개 미만: '+i['name'] for i in its if len(i['specs']) < 3] + ['설명 없음: '+i['name'] for i in its if len(i['body']) < 30]
    FILL = re.compile(r'회사 전체|부문 매출|부문 이익|부문 전체|부문 비중|속한 부문|들어가는 부문|국방 매출|해외 매출')   # 옆 항목에 옮겨도 말이 되는 숫자는 디테일이 아니에요
    m += [f"회사 숫자로 칸 채움: {i['name']}" for i in its if i['art'] != 'none' and sum(bool(FILL.search(a + ' ' + b)) for a, b in i['specs']) >= 2]
    for i in its:
        if i['art'] != 'none':
            if i['art'] in arts: m.append('그림 돌려씀: '+i['art'])
            arts[i['art']] = t
    if key in co[t] and m: bad += 1; print(t, '|', ' · '.join(m))
for f, v in av.items(): print(f'[{f}] {len(v)}곳 평균:', ', '.join(f'{k} {sum(x[k] for x in v)/len(v):.1f}' for k in MIN))
sys.exit(bool(bad))
