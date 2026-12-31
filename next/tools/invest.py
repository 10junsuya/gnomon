"""tools/invest/*.txt (회사마다 따로 짠 개요) → tools/invest.json. 칸의 종류와 차례, 제목, 숫자를 회사마다 골라요. 정해진 차례는 없어요.
=기호 | 기준일
k 이름 이름 ...              맨 위 숫자 2~5개 (metrics.js 의 이름이나 아래 m 으로 만든 이름)
m 이름 | 보일 이름 | 지금 (언제) | 앞선 값 (언제, 없으면 -) | 뜻 | 계산이나 기준 | 원문 이름 URL | 잘못 읽기 쉬운 자리(없어도 됨)
v 이름 | 값, 값 ...           m 에 지난 값이 있을 때: 2025Q1 12.3, 2025Q2 13.0 ... 뒤에 | 단위
e 이름 | 회사 | 지금 | 1년 전 | 한 줄       m 숫자의 경쟁사 값
x 이름 | 이 회사에서의 뜻 | 잘못 읽기 쉬운 자리       기본 숫자의 설명을 이 회사 말로 바꿔요
? 제목                       새 칸. 아래 줄들이 그 칸을 채워요
> 답 한두 문장
- 이름 | 값                  이름과 값 줄
h 칸 | 칸 | 칸               표 머리,  그 아래  t 칸 | 칸 | 칸
n 이름 이름 ...              숫자 표 (지금, 1년 전, 뜻). 누르면 옆 칸이 열려요
c 이름 [분기 수] | 차트 제목      한 숫자의 지난 분기 막대
b 단위 | 차트 제목            가로 막대,  그 아래  * 이름 | 숫자 | 보일 값 | 덧말
s 단위 | 차트 제목            빼 나가는 막대(매출에서 이익까지),  그 아래  * 이름 | 숫자 | 보일 값 | 덧말   (뺄 것은 음수, 중간 합은 = 을 앞에)
d 날짜나 때 | 종류 | 내용       최근 일과 회사 예상
@동전 @제품 @세대 @연혁 @경쟁 @소식 @개요:제목조각 @그림:이름(tools/figs)       이미 있는 자료를 그 자리에
~ 덧말
r 제목 ,  그 아래  + 이름 | 기호 | 한 줄        오른쪽 옆 칸 묶음. 없으면 사 오는 곳 · 파는 곳 · 겨루는 곳
"""
import json, pathlib, re, sys
H = pathlib.Path(__file__).parent; O = {}; bad = []
METRICS = set(re.findall(r"^  (\w+): m\('", (H.parent/'src'/'metrics.js').read_text(), re.M))
INTRO = json.loads((H/'intro.json').read_text()); PAGES = json.loads((H/'pages.json').read_text())
EMB = {'동전', '제품', '세대', '연혁', '경쟁', '소식'}
ADVICE = re.compile(r'매수|매도 의견|목표 ?주가|추천|저평가|고평가|사야|팔아야|유망|수혜|기대돼요|전망이 밝')
cols = lambda r: [x.strip() for x in re.split(r'\s\|(?=\s|$)', r)]
def when(a, b):   # 값 뒤 괄호는 언제 숫자인지
    f = lambda x: ((m := re.match(r'(.+?) \(([^)]+)\)$', x)) and (m[1], m[2])) or (('' if x == '-' else x), '')
    (n, nq), (w, wq) = f(a), f(b); return {'now': n, 'nq': nq, 'was': w, 'wq': wq}
def link(x): a, u = x.rsplit(' ', 1); return [a, u]
for f in sorted((H/'invest').glob('*.txt')):
    for n, l in enumerate(f.read_text().splitlines(), 1):
        l = l.strip()
        if not l or l.startswith('#'): continue
        at = f'{f.name}:{n}'
        try:
            if l[0] == '=' and re.match(r'=\w', l): t, a = cols(l[1:]); cur = O[t] = {'asof': a, 'kpi': [], 'm': {}, 'x': {}, 'sec': [], 'rail': []}; sec = None; continue
            k, r = (l[0], l[1:].strip())
            if k == 'k': cur['kpi'] = r.split()
            elif k == 'm':
                c = cols(r); cur['m'][c[0]] = {'t': c[1], 'd': c[4], **when(c[2], c[3]), 'calc': c[5], 'src': link(c[6]), 'warn': c[7] if len(c) > 7 else '', 'ser': [], 'unit': '', 'peers': []}
                if not c[6].rsplit(' ', 1)[1].startswith('https://'): bad.append((at, '원문 주소 없음'))
                if not cur['m'][c[0]]['nq']: bad.append((at, '언제 숫자인지 괄호로 적기 ' + c[1]))
            elif k == 'v': c = cols(r); cur['m'][c[0]]['ser'] = [[a.split()[0], float(a.split()[1])] for a in c[1].split(',')]; cur['m'][c[0]]['unit'] = c[2]
            elif k == 'e': c = cols(r); cur['m'][c[0]]['peers'].append(c[1:])
            elif k == 'x': c = cols(r); cur['x'][c[0]] = {'d': c[1], 'warn': c[2] if len(c) > 2 else ''}; c[0] in METRICS or bad.append((at, '없는 숫자 ' + c[0]))
            elif k == '?': sec = {'h': r, 'a': '', 'b': []}; cur['sec'].append(sec)
            elif k == '>': sec['a'] = r
            elif k == 'r': cur['rail'].append([r, []])
            elif k == '+': cur['rail'][-1][1].append(cols(r))
            elif k == '-': (sec['b'][-1]['r'] if sec['b'] and sec['b'][-1]['k'] == 'rows' else sec['b'].append({'k': 'rows', 'r': []}) or sec['b'][-1]['r']).append(cols(r))
            elif k == 'h': sec['b'].append({'k': 'table', 'h': cols(r), 'r': []})
            elif k == 't': sec['b'][-1]['r'].append(cols(r)); len(cols(r)) == len(sec['b'][-1]['h']) or bad.append((at, '표 칸 수가 다름'))
            elif k == 'n': sec['b'].append({'k': 'nums', 'r': r.split()})
            elif k == 'c': a, cap = cols(r); a = a.split(); sec['b'].append({'k': 'chart', 'm': a[0], 'n': int(a[1]) if len(a) > 1 else 20, 'cap': cap})
            elif k in 'bs': u, cap = cols(r); sec['b'].append({'k': 'bars' if k == 'b' else 'steps', 'u': u, 'cap': cap, 'r': []})
            elif k == '*': c = cols(r); s = c[1].startswith('='); sec['b'][-1]['r'].append([c[0], float(c[1].lstrip('=')), c[2], c[3] if len(c) > 3 else '', 1 if s else 0])
            elif k == 'd': (sec['b'][-1]['r'] if sec['b'] and sec['b'][-1]['k'] == 'days' else sec['b'].append({'k': 'days', 'r': []}) or sec['b'][-1]['r']).append(cols(r))
            elif k == '@':
                if r.startswith('개요:'): h = [s['h'] for s in INTRO[t]['sec'] if r[3:] in s['h']]; sec['b'].append({'k': 'intro', 'h': h[0]}) if len(h) == 1 else bad.append((at, '개요 제목을 못 찾음 ' + r))
                elif r.startswith('그림:'): g = json.loads((H/'figs'/f'{t}.json').read_text()); sec['b'].append({'k': '그림', 'f': r[3:]}) if r[3:] in g else bad.append((at, '없는 그림 ' + r))
                elif r in EMB: sec['b'].append({'k': r})
                else: bad.append((at, '모르는 칸 ' + r))
            elif k == '~': sec['b'].append({'k': 'note', 't': r})
            else: bad.append((at, '모르는 줄 ' + l[:30]))
        except Exception as e: bad.append((at, f'{type(e).__name__} {e} {l[:50]}'))
for t, d in O.items():
    E = lambda *a: bad.append((t, *a)); names = METRICS | set(d['m'])
    co = H.parent/'public'/'co'/f'{t}.js'
    if t not in PAGES and not (co.exists() and '"cats":[{' in co.read_text()): E('제품 쪽이 없는 회사')
    if not 2 <= len(d['kpi']) <= 5: E('맨 위 숫자는 2~5개')
    if not 3 <= len(d['sec']) <= 9: E(f"칸 {len(d['sec'])}개 (3~9)")
    use = d['kpi'] + [x for s in d['sec'] for b in s['b'] if b['k'] == 'nums' for x in b['r']] + [b['m'] for s in d['sec'] for b in s['b'] if b['k'] == 'chart']
    for x in use:
        if x not in names: E('없는 숫자 ' + x)
    for s in d['sec']:
        for b in s['b']:
            if b['k'] == 'chart' and b['m'] in d['m'] and len(d['m'][b['m']]['ser']) < 3: E('차트에 쓸 지난 값(v)이 없음 ' + b['m'])
    for x in set(d['m']) - set(use): E('안 쓴 숫자 ' + x)
    if sum(b['k'] in ('chart', 'bars', 'steps') for s in d['sec'] for b in s['b']) > 3: E('차트는 셋까지')
    if not any(b['k'] == '제품' for s in d['sec'] for b in s['b']): E('제품 칸이 없음')
    for s in d['sec']:
        if not s['b'] and not s['a']: E('빈 칸 ' + s['h'])
        if len(s['a']) > 150: E(f"답이 김 {len(s['a'])}자: {s['h']}")
        if any(b['k'] in ('chart', 'bars', 'steps') for b in s['b']) and not s['a']: E('차트 위에 답 문장이 없음: ' + s['h'])
    for w in ADVICE.findall(json.dumps(d, ensure_ascii=False)): E('투자 권유나 평가 낱말 ' + w)
# 회사마다 달라야 해요: 칸의 차례와 숫자가 같거나, 제목을 돌려 쓰면 알려요
shape = {}; heads = {}
for t, d in O.items():
    shape.setdefault((tuple(d['kpi']), tuple(tuple(b['k'] for b in s['b']) for s in d['sec'])), []).append(t)
    for s in d['sec']: heads.setdefault(s['h'], []).append(t)
for v in shape.values():
    if len(v) > 1: bad.append(('같은 틀', *v))
for h, v in heads.items():
    if len(v) > 2: bad.append(('같은 제목', h, *v))
(H/'invest.json').write_text(json.dumps(O, ensure_ascii=False, separators=(',', ':')))
print(f'투자자용 개요 {len(O)}곳'); [print('✗', *b) for b in bad]; sys.exit(bool(bad))
