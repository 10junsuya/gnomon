#!/usr/bin/env python3
"""감사기 G: 새 개요(src/ProOver2.jsx, over2.js). 묶음마다 몇 곳이 비는지 세고, 틀린 꼴이 하나라도 있으면 떨어진다. 읽기만 한다
AOUT=… npx vite build --config tools/audit/vite.config.mjs && node tools/audit/g.mjs $AOUT/entry.js all.gz && python3 -B tools/audit/g.py all.gz"""
import collections, gzip, json, re, sys
T = [json.loads(l) for l in gzip.open(sys.argv[1], 'rt')]; SHOW = int(sys.argv[2]) if len(sys.argv) > 2 else 4; ASOF = '26.12.24'; HIT = collections.OrderedDict(); C = collections.Counter()
def add(k, *x): HIT.setdefault(k, []).append(x)
def sect(o, h):
    m = re.search(rf'(?m)^{h} *\n(.*?)(?=^(?:견줄 때|가장 큰 까닭|한 번뿐인 돈|올해 큰일|다가오는 날) *$|^이 회사에 물을 것|\Z)', o['tx'], re.S); return m[1].strip() if m else ''
for o in T:
    t, n = o['t'], o['n']; x = o['tx']; why, once = sect(o, '가장 큰 까닭'), sect(o, '한 번뿐인 돈'); o['why'] = why
    C['파는 것: 표'] += bool(o['g']); C['파는 것: 소개 한 문장'] += not o['g'] and '무엇을 팔아 버나' in x; C['파는 것: 없음'] += not re.search('무엇을 팔아 버나|무엇으로 버나|어디에 팔아 버나', x)
    C['빚과 현금: 표'] += bool(o['w']); C['빚과 현금: 없음'] += not o['w']; C['3분기 표: 있음'] += '업종 내 순서' in x; C['3분기 표: 기간 그대로'] += '보고서에 적힌 기간' in x; C['3분기 표: 까닭만'] += '업종 내 순서' not in x and '보고서에 적힌 기간' not in x
    C['견줄 때: 있음'] += bool(sect(o, '견줄 때')); C['가장 큰 까닭: 있음'] += bool(why); C['가장 큰 까닭: 뺌'] += not why
    for k in ('있음', '없음', '확인 못 함'): C[f'한 번뿐인 돈: {k}'] += once.startswith(k)
    C['한 번뿐인 돈: 뺌'] += not once; C[f"올해 큰일: {len(o['ev'])}건"] += 1; C[f"다가오는 날: {len(o['day'])}개"] += 1
    if o['nb'] == 0: add('G1 누를 것이 하나도 없음', t, n)
    if re.search(r'undefined|NaN|\bnull\b|\[object|\bInfinity\b(?! Partners)', x): add('G2 깨진 글', t, n, re.search(r'.{0,30}(?:undefined|NaN|\bnull\b|\[object|Infinity).{0,20}', x)[0])
    if re.search(r'호재(?!무)|악재|추천(?!/)|목표 ?주가|저평가|고평가', x): add('G2b 쓰지 않는 말', t, n, re.search(r'.{0,30}(?:호재(?!무)|악재|추천(?!/)|목표 ?주가|저평가|고평가).{0,20}', x)[0])
    if o['g'] == 'ERR' or o['w'] == 'ERR' or not x: add('G2c 그리다 멈춤', t, n)
    if o['g']:
        s = sum(r[3] for r in o['g']['r'])
        if not 97 <= s <= 103 and not (o['g']['note'] or ''): add('G3 비중을 더해 100이 아닌데 말이 없음', t, n, round(s, 1), o['g']['r'])
        for r in o['g']['r']:
            if len(r[0]) > 34 or re.search(r'^[^\w"“‘(\[]|^\d+$|\($', r[0]): add('G3b 이름이 이상함', t, n, r[0])
        if len({r[0] for r in o['g']['r']}) < len(o['g']['r']): add('G3c 이름이 같은 줄', t, n, [r[0] for r in o['g']['r']])
        if len(o['g']['r']) and all(re.fullmatch(r'제\s?품|상\s?품|용역|기타|매출|서비스|그 밖 \d+가지', r[0]) for r in o['g']['r']): add('G3d 뜻 없는 이름뿐', t, n, [r[0] for r in o['g']['r']])
    if len(why) > 190: add('G4 까닭이 너무 김', t, n, len(why), why)
    if why and not re.search(r'(?:[요다]|\))\.$', why): add('G4b 까닭이 문장으로 안 끝남', t, n, why)
    if re.search(r'이익이에요|손실이에요', once) is None and once.startswith('있음') and not re.search('원이에요', once): add('G5 한 번뿐인 돈의 꼴', t, n, once)
    if o['side']: add('G6 눌러도 옆 칸이 빔', t, n, o['side'])
    shown = {e[0] for e in o['ev']}
    for a in o['all']:
        if a[1] in ('mkt', 'reorg', 'own', 'fraud') and a[3] >= 100 and a[0] not in shown and any(e[7] < 100 for e in o['ev']): add('G7 상장, 존속, 주인이 바뀌는 일이 셋에 없음', t, n, a, [e[3] for e in o['ev']]); break
    for e in o['ev']:
        if not e[3].strip() or re.search(r'^\W', e[3].strip()) and not re.match(r"[‘“\"(㈜\['〔「]", e[3].strip()): add('G8 큰일의 이름이 이상함', t, n, e[:6])
        if e[2] != '올해' and not re.fullmatch(r'26\.\d\d(?:\.\d\d)?', e[2]): add('G8b 올해가 아닌 날', t, n, e[:5])
        if re.search('의 일.*의 일', e[4]): add('G8c 자회사라는 말이 두 번', t, n, e[4])
        if e[7] < .3 and e[1] not in ('mkt',) : C['(큰일 가운데 작은 일로 채운 줄)'] += 1
    if o['nx'] and not o['ev']: C['올해 큰일: 공시는 있는데 못 찾음'] += 1
    for d in o['day']:
        if d[1] < '26.12.24' or len(d[1]) != 8: add('G9 지난 날', t, n, d)
print('\n'.join(f'{k}\t{v}' for k, v in sorted(C.items()))); print()
for k, v in HIT.items():
    print(f'{k}: {len(v)}')
    for x in v[:SHOW]: print('   ', *x)
sys.exit(1 if HIT else 0)
