#!/usr/bin/env python3
"""조선 화면의 계약(public/ind/ship.js 의 N, V, P)을 그 줄이 여는 원문과 맞춘다: 계약금액과 넘기는 날. AI 없음.
못 맞춘 줄은 화면에 '원문 확인'이라고 적힌다. 결과는 ship.js 의 bad = {접수번호: 1 금액 | 2 넘기는 날 | 4 원문을 못 열음 (더한 값)}
쓰는 법: shipcheck.py <보고서 폴더> <공시 폴더 events-doc-kr> <사업보고서 폴더>, 또는 --test. tools/proindship.py 를 돌린 뒤 같은 폴더로 돌린다"""
import re, sys, os, json, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); F = os.environ.get('SHIPOUT') or f'{HERE}/../public/ind/ship.js'
T = {'hhi': '329180', 'shi': '010140', 'hwo': '042660', 'dhs': '439260', 'sam': '009540', 'kso': '009540', 'hj': '097230'}


def nums(b):
    """원문에 적힌 돈을 억 원으로. 원, 천 원, 백만 원, 억 원 가운데 무엇으로 적었는지는 몰라도 되게 모두 넣는다"""
    out = collections.defaultdict(set)
    for m in re.finditer(r'(?<![\d.])\d{1,3}(?:,\d{3})+(?![\d,])|(?<![\d.,])\d{4,}(?![\d,])', b):
        v = int(m[0].replace(',', ''))
        for n, d in (('원', 1e8), ('천', 1e5), ('백만', 100), ('억', 1)): out[n].add(round(v / d))
    return out


def days(b):
    return {f'{y}{int(m):02d}{int(d):02d}' for y, m, d in re.findall(r'(20\d\d)\s*[-./년]\s*(\d{1,2})\s*[-./월]\s*(\d{1,2})', b)} | set(re.findall(r'(?<!\d)20\d{6}(?!\d)', b)) | {f'20{y}{m}{d}' for y, m, d in re.findall(r"(?<![\d.])'?(\d\d)[./-](\d\d)[./-](\d\d)(?![\d.])", b)}


def look(a, e, b, rep=False):
    """a 억 원, e 넘기는 날(없으면 '')이 원문 b 에 있나. 공시는 원으로 적으므로 원만 본다"""
    if not b: return 4
    n = nums(b); ok = any(abs(a - v) <= 1 for v in (n['원'] if not rep else set().union(*n.values())) if v); D = days(b)
    return (0 if ok else 1) | (0 if not e or e in D or rep and any(x[:6] == e[:6] for x in D) or rep and re.search(rf"{e[:4]}\s*[-./년]\s*0?{int(e[4:6])}\b", b) else 2)


def test():
    b = '2. 계약내역 | 계약금액(원) | 609,700,000,000\n5. 계약기간 | 종료일 | 2027-01-15'
    assert look(6097, '20270115', b) == 0 and look(6098, '20270115', b) == 0 and look(6197, '20270115', b) == 1 and look(6097, '20270215', b) == 2 and look(6097, '', b) == 0 and look(1, '', '') == 4; print('shipcheck 시험 통과')


def main():
    import proindship as S
    z = open(F).read(); h, j = z.split('.ship=', 1); O = json.loads(j); bad = {}; n = collections.Counter(); show = []
    rows = [(x[0], x[5], x[10], x[9], x[3], 0) for x in O['N']] + [(x[0], x[5], x[2], x[8], x[3], x[9]) for x in O['V']] + [(x[2], x[5], x[9], x[8], x[3], 0) for x in O['P']]
    for y, a, e, no, name, rep in dict.fromkeys(rows):
        t = T[y]; n['계약'] += 1
        if rep: b = '\n'.join(next((r['L'] for r in S.text(t).values() if r['no'] == no), []))
        else: d = S.docs(t).get(no); b = d[2] if d else ''
        r = look(a, e, b, bool(rep))
        if r: bad[no + (':' + e if rep else '')] = bad.get(no + (':' + e if rep else ''), 0) | r; n[r] += 1; show.append((y, name, a, e, no, r, rep))
    O['bad'] = bad; open(F + '.new', 'w').write(h + '.ship=' + json.dumps(O, ensure_ascii=False, separators=(',', ':'))); os.replace(F + '.new', F); print('조선 계약', dict(n)); [print(*x) for x in show]


if __name__ == '__main__': test(); '--test' in sys.argv or main()
