"""tools/intro/*.txt (회사 소개 글) → tools/intro.json
=기호 | 기준일 | CIK/접수번호 이름 | 이름 URL ...   ! 이름 아래 한 줄   * 먼저 보이는 요약 한두 문장   (표시 없는 줄) 펼치면 보이는 첫 문단   ? 소제목   > 먼저 보이는 알맹이 한 줄   (표시 없는 줄) 펼치면 보이는 문단   % 이름 | 숫자 | 보여 줄 값   ~ 막대 아래 작은 설명
화면에 보이는 줄: - 이름 | 값   + 연도 | 일   $ 돈이 나가는 곳 | 숫자 | 보여 줄 값 | 누구에게 (남는 이익은 이름을 '본업 이익' 으로)   & 겨루는 회사 | 기호 | 어디서 겨루나   (문단은 AI 가 읽는 바탕 글로 남기고 화면에는 줄만 보여요)"""
import json, os, pathlib, re, sys
H = pathlib.Path(__file__).parent; O = {}; bad = []
for f in sorted((H/'intro').glob('*.txt')):
    for n, l in enumerate(f.read_text().splitlines(), 1):
        l = l.strip()
        if not l: continue
        k, r = l[0], l[1:].strip()
        if k == '=':
            p = [x.strip() for x in r.split(' | ')]; src = []
            for s in p[2:]:
                m = re.match(r'(\d+/\d{18}) (.+)', s)
                if m: src.append([m[2], 'https://www.sec.gov/Archives/edgar/data/%s/' % m[1]])
                else: a, u = s.rsplit(' ', 1); assert u.startswith('https://'), (f.name, n); src.append([a, u])
            cur = O[p[0]] = {'asof': p[1], 'src': src, 'one': '', 'sum': '', 'lead': '', 'sec': []}
        elif k == '!': cur['one'] = r
        elif k == '*': cur['sum'] = r
        elif k == '>': cur['sec'][-1]['k'] = r
        elif k == '-' and cur['sec']: a, v = r.split(' | ', 1); cur['sec'][-1]['rows'].append([a, v])
        elif k == '+' and cur['sec']: a, v = r.split(' | ', 1); cur['sec'][-1]['time'].append([a, v])
        elif k == '$': a, v, t, w = [x.strip() for x in (r + ' ').split(' | ' if r.count(' | ') == 3 else ' |')][:4]; cur['sec'][-1]['out'].append([a, float(v), t, w])
        elif k == '&': cur['sec'][-1]['riv'].append([x.strip() for x in r.split(' | ')])
        elif k == '?': cur['sec'].append({'h': r, 'k': '', 'p': '', 'rows': [], 'time': [], 'riv': [], 'mix': [], 'out': [], 'note': ''})
        elif k == '%': a, v, s = [x.strip() for x in r.split(' | ')]; cur['sec'][-1]['mix'].append([a, float(v), s])
        elif k == '~': cur['sec'][-1]['note'] = r
        elif cur['sec']: cur['sec'][-1]['p'] = (cur['sec'][-1]['p'] + ' ' + l).strip()
        else: cur['lead'] = (cur['lead'] + ' ' + l).strip()
SAME = re.compile(r'^(돈은 어디서 버나|하는 일|경쟁( 회사| 상대)?|역사|연혁|위험( 요인)?|고객|개요|강점|약점|매출|어떻게 돈을 버나)(요)?$')
heads = {}
for t, d in O.items():
    e = []; txt = d['lead'] + ' '.join(s['p'] for s in d['sec'])
    if not 100 <= len(d['lead']) <= 320: e.append(f"첫 문단 {len(d['lead'])}자 (100~320)")
    if not 30 <= len(d['sum']) <= 75: e.append(f"요약(*) {len(d['sum'])}자 (30~75)")
    if len(d['sec']) < 5: e.append(f"소제목 {len(d['sec'])}개 (5개 이상)")
    if not any(s['mix'] for s in d['sec']) and t not in ('NXE',): e.append('매출 나눔 막대 없음')   # 아직 매출이 없는 회사
    m = next((s for s in d['sec'] if s['mix']), None)
    if m and not m['out']: e.append('돈이 나가는 곳($) 없음')
    for s in d['sec']:
        if not 8 <= len(s['k']) <= 38: e.append(f"'{s['h']}' 알맹이(>) {len(s['k'])}자 (8~38)")
        if len(s['h']) > 24: e.append(f"'{s['h']}' 소제목이 김")
        if len(s['p']) < 90: e.append(f"'{s['h']}' 글이 얕음 ({len(s['p'])}자)")
        if len(s['rows']) + len(s['time']) + len(s['riv']) < 3: e.append(f"'{s['h']}' 보이는 줄이 3개 미만")
        for a, v in s['rows']:
            if len(a) > 14 or len(v) > 40: e.append(f"'{a} | {v}' 줄이 김 (이름 14, 값 40자)")
        for a, v in s['time']:
            if len(v) > 36: e.append(f"'{a} | {v}' 줄이 김 (34자)")
        if SAME.match(s['h']): e.append(f"'{s['h']}' 은 어느 회사에나 붙는 소제목")
        if s['h'] in heads: e.append(f"'{s['h']}' 소제목이 {heads[s['h']]} 와 같음")
        heads[s['h']] = t
    if not any(s['time'] for s in d['sec']): e.append('연도 줄(+) 없음')
    if not any(s['riv'] for s in d['sec']) and t != 'DUK': e.append('겨루는 회사(&) 없음')   # 지역 독점 전력회사는 경쟁사가 없어요
    if len(re.findall(r'\d[\d,.]*', txt)) < 10: e.append('숫자 든 사실이 적음')
    if len(d['src']) < 2: e.append('출처 2곳 미만')
    if e: bad.append(t); print('✗', t, '·'.join(e))
    else: print(' ', t, '첫 문단', len(d['lead']), '전체', len(txt), '소제목', len(d['sec']), '출처', len(d['src']))
pathlib.Path(os.environ.get('INTRO_OUT', H/'intro.json')).write_text(json.dumps(O, ensure_ascii=False)); sys.exit(1 if bad else 0)
