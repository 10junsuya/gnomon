"""'16억 원에서 16억 원으로 늘었어요'처럼 보이는 값이 같은데 바뀌었다고 하는 말을 고친다. 시험: python3 tools/samenum.py --test, 찾기: python3 tools/samenum.py <파일…>"""
import re, sys
N = r'(?<![\d,.−-])([−-]?\d[\d,]*(?:\.\d+)?(?:조(?: [\d,]+억)?|억|만|%|일|배)? ?(?:원)?)(?<! )'
SAME = re.compile(rf'(?:(1년 전|작년 말|지난 결산 때) )?{N}에서 (?:이번 )?\2(으로|로|이) ?(?:[^.]|\.(?=\d))*?(?:어요|습니다)\.')
def flat(s):
    def f(m): p = m[3] if m[3] != '이' else '으로'; end = '같습니다' if m[0].endswith('습니다.') else '같아요'; return f"{m[2]}{p} {m[1] or '앞과'}{'과' if m[1] == '1년 전' or m[1] == '작년 말' else '와' if m[1] else ''} 거의 {end}."
    return SAME.sub(f, s) if '에서' in s else s
def walk(o):
    if isinstance(o, str): return flat(o)
    if isinstance(o, list): return [walk(x) for x in o]
    if isinstance(o, dict): return {k: v if k in ('src', 'q') else walk(v) for k, v in o.items()}
    return o
if __name__ == '__main__':
    if '--test' in sys.argv:
        assert flat('순이익은 1년 전 16억 원에서 16억 원으로 평소 움직이던 폭 안에서 늘었어요. 뒤') == '순이익은 16억 원으로 1년 전과 거의 같아요. 뒤'
        for z in ('영업이익은 1년 전 1.6억 원에서 16억 원으로 늘었어요.', '영업현금흐름은 1년 전 −17억 원에서 17억 원으로 늘었어요.', '이익률은 1년 전 1.2%에서 11.2%로 올랐어요.', '매출은 116억 원에서 16억 원으로 줄었어요.'): assert flat(z) == z, z
        print('같은 값 시험 통과'); sys.exit()
    n = 0
    for p in sys.argv[1:]:
        for m in SAME.finditer(open(p, encoding='utf8').read()):
            n += 1
            if n < 12: print(p, m[0][:140])
    print('같은 값의 변화', n); sys.exit(bool(n))
