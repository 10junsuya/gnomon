"""tools/pages/*.txt (회사 페이지를 통째로 새로 쓴 글) → tools/pages.json
=기호 | 기준일 | CIK/접수번호 이름 | 이름 URL ...   # 탭   @ 이름 / 영어 / 그림 / 꼬리표 / 한 줄   - 항목 | 값   > 설명   ^ 사 오는 곳 | 기호 | 무엇   v 파는 곳 | 기호 | 무엇   $ 돈은 어디서 버나"""
import json, os, pathlib, re
H = pathlib.Path(__file__).parent; O = {}
for f in sorted((H/'pages').glob('*.txt')):
    for n, l in enumerate(f.read_text().splitlines(), 1):
        if not l.strip(): continue
        k, r = l[0], l[1:].strip()
        if k == '=':
            p = [x.strip() for x in r.split(' | ')]; src = []
            keep = '+' in p; p = [x for x in p if x != '+']
            for s in p[2:]:
                m = re.match(r'(\d+/\d{18}) (.+)', s)
                if m: src.append([m[2], 'https://www.sec.gov/Archives/edgar/data/%s/' % m[1]])
                else: a, u = s.rsplit(' ', 1); assert u.startswith('https://'), (f.name, n); src.append([a, u])
            cur = O[p[0]] = {'asof': p[1], 'src': src, 'cats': [], 'keep': keep}
        elif k == '#': cur['cats'].append({'k': r, 'items': []})
        elif k == '@':
            q = [x.strip() for x in re.split(r' /(?= )', l[1:])]; assert len(q) == 5, (f.name, n, q)
            it = {'name': q[0], 'en': q[1], 'art': q[2], 'tag': q[3], 'one': q[4], 'specs': [], 'body': ''}; cur['cats'][-1]['items'].append(it)
        elif k == '-': a, b = r.split(' | ', 1); it['specs'].append([a, b])
        elif k == '>': it['body'] = r
        elif k == '$': cur['money'] = r
        elif k in '^v': cur.setdefault('up' if k == '^' else 'down', []).append([x.strip() for x in r.split(' | ')])
        else: raise SystemExit(f'{f.name} {n}: {l[:40]}')
pathlib.Path(os.environ.get('PAGES_OUT', H/'pages.json')).write_text(json.dumps(O, ensure_ascii=False)); print(len(O), '곳', sum(len(c['items']) for v in O.values() for c in v['cats']), '개')
