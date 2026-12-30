#!/usr/bin/env python3
"""고쳐 낸 공시의 처음 값과 바뀐 날 → src/was.json. 읽는 말은 src/live.js 의 wasOf (개요, 오늘, 공시, 질문, 대본이 이것만 읽는다)
{c: {접수번호: [처음 금액(억), 지금 금액(억), 금액이 바뀐 날 또는 '', 처음 끝나는 날, 지금 끝나는 날, 그날이 바뀐 날 또는 '', 0 처음 금액을 앎 | 1 고치기 바로 앞 금액만 앎]}, k: {처음 접수번호: 지금 접수번호}}
금액이나 끝나는 날이 바뀐 것만. 금액은 처음 낸 공시의 금액 칸(evx 의 a0)과 지금 금액 칸을 견주므로 '고친 까닭' 표에 금액이 빠졌어도(화승코퍼레이션 370억 → 479억) 잡는다. 2026년 뒤에 고친 것만
python3 -B tools/was.py    시험: --test"""
import glob, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); TY = {'con', 'lic', 'inv', 'ma', 'sell', 'paid', 'cb', 'coco', 'loan', 'burn', 'buy', 'give', 'guar'}
KEY = re.compile(r'금액|총액|대금|가액의? ?총'); NOK = re.compile(r'발행가액|주당|1주|기준주가|전환가|행사가|자기자본|최근 ?매출액\(원\)|자산총액|잔액|한도')
num = lambda s: [float(z.replace(',', '')) for z in re.findall(r'\d{1,3}(?:,\d{3}){2,}|\d{7,}', str(s or ''))]
day8 = lambda s: re.sub(r'\D', '', m[0]) if (m := re.search(r'20\d\d-\d\d-\d\d', str(s or ''))) else ''
near = lambda a, b: a and b and abs(a / b - 1) < .001
def dates(i, a, e):
    """금액이 지금 값이 된 날, 끝나는 날이 지금 값이 된 날. 고친 줄에 없으면 까닭 글, 그것도 없으면 고친 것이 한 번뿐일 때만 그날"""
    F = sorted([list(f) + [None] * (4 - len(f)) for f in i.get('fix') or []], key=lambda f: (f[0], f[1])); da = de = ''
    for f in F:
        for r in f[2] or []:
            x, y = (list(r) + ['', '', ''])[1:3]; n = r[0].replace(' ', '')
            if a and KEY.search(r[0]) and any(near(v, a) for v in num(y)) and not any(near(v, a) for v in num(x)): da = f[0]
            if e and day8(y) == e and day8(x) != e: de = f[0]
    if not da and a:
        W = [f[0] for f in F if re.search(r'금액|총액|규모', str(f[3] or ''))]; da = W[-1] if W else F[0][0] if len(F) == 1 else ''
    if not de and e: de = F[0][0] if len(F) == 1 else ''
    return da, de
def was(i):
    F = [list(f) + [None] * (4 - len(f)) for f in i.get('fix') or []]; a, a0 = i.get('amt') or 0, i.get('a0') or 0; k = 0
    if not F or i['ty'] not in TY or max(f[0] for f in F) < '20260101': return None
    if a and not a0 and i.get('old'):   # 처음 공시를 못 받은 것: 고친 줄에 적힌 맨 앞 금액
        for f in sorted(F, key=lambda f: (f[0], f[1])):
            for r in f[2] or []:
                if KEY.search(r[0]) and not NOK.search(r[0]) and len(r) > 2 and len(num(r[1])) and len(num(r[2])) and (near(num(r[2])[0], a) or a0): a0 = a0 or num(r[1])[0]; k = 1
            if a0: break
    if i.get('u') or not a or not a0 or not 1 / 30 < a / a0 < 30 or abs(a / a0 - 1) < .005: a0 = 0
    e, e0 = str(i.get('end') or ''), str(i.get('e0') or '')
    if len(e) != 8 or len(e0) != 8 or e == e0 or e[:4] > '2090' or e0[:4] > '2090': e0 = ''
    if not a0 and not e0: return None
    da, de = dates(i, a if a0 else 0, e if e0 else ''); r = lambda v: round(v / 1e8, 4)
    return [r(a0), r(a) if a0 else 0, da, e0, e if e0 else '', de, k]
if '--test' in sys.argv:
    A = dict(ty='inv', amt=47.9e9, a0=37e9, end='20271130', e0='20271031', fix=[['20261113', 'x', [['투자기간 종료일', '2027-10-31', '2027-11-30']], '투자금액 및 투자기간 변경']])
    assert was(A) == [370, 479, '20261113', '20271031', '20271130', '20261113', 0], was(A)
    B = dict(ty='con', amt=25810030000, a0=34823250000, fix=[['20261028', 'x', [['계약금액', '34,823,250,000 23.80', '25,810,030,000 17.64']], '']]); assert was(B)[:3] == [348.2325, 258.1003, '20261028']
    assert was(dict(ty='con', amt=5e9, a0=5e9, fix=[['20261028', 'x', [], '']])) is None
    print('처음 값 시험 3개 맞음'); sys.exit()
C, K, n = {}, {}, {}
for p in sorted(glob.glob(H + '/../public/evx/*.js')):
    s = open(p, encoding='utf8').read()
    for i in json.JSONDecoder().raw_decode(s[s.index(']={') + 2:])[0]['i']:
        z = was(i)
        if not z: continue
        C[i['no']] = z; n[i['ty'], bool(z[0]), bool(z[3])] = n.get((i['ty'], bool(z[0]), bool(z[3])), 0) + 1
        if i.get('no0') and i['no0'] != i['no']: K[i['no0']] = i['no']
json.dump(dict(c=C, k=K), open(H + '/../src/was.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print('처음 값이 바뀐 공시', len(C), '금액', sum(bool(z[0]) for z in C.values()), '끝나는 날', sum(bool(z[3]) for z in C.values()), '바뀐 날을 모름', sum(bool(z[0]) and not z[2] for z in C.values()))
