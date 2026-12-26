"""공시 자료 문지기: 지금 것과 새것을 견줘 이상하면 1로 끝난다. python3 proevgate.py <지금 public> <새것 폴더>"""
import collections, glob, json, os, re, sys
cut = lambda p: (lambda s: json.loads(s[re.search(r'\]=|PROTODAY=', s).end():]))(open(p, encoding='utf-8').read())
def evx(d):
    n = collections.Counter()
    for f in glob.glob(d + '/evx/*.js'):
        n['회사'] += 1
        for i in cut(f)['i']:
            k = len({i['no'], i.get('no0', i['no'])} | {h[1] for h in i.get('fix') or []}); n['공시'] += k;   # 줄 수가 아니라 접수번호 수. 고친 공시가 처음 것에 이어지면 줄은 준다
            n['읽음'] += k * (not i.get('u')); n['금액'] += k * bool(i.get('amt')); n['읽음 ' + i['ty']] += k * (not i.get('u')); n['고친 것'] += sum(len(h) > 2 and bool(h[2]) for h in i.get('fix') or [])
    return n
def check(a, b):
    why = []; A, B = evx(a), evx(b)
    for k, v in A.items():
        if v >= 50 and B[k] < v * (.97 if ' ' not in k else .9): why.append(f'{k} {v} → {B[k]}')
    p, q = a + '/today.js', b + '/today.js'
    if not B['회사']: why.append('회사가 없음')
    if os.path.exists(p):
        x, y = cut(p), cut(q)
        if y['asof'] < x['asof']: why.append(f"오늘 날짜가 뒤로 감 {x['asof']} → {y['asof']}")
        if len(y['r']) < .5 * len(x['r']): why.append(f"오늘 공시 {len(x['r'])} → {len(y['r'])}")
    if os.path.isdir(b + '/txd') and os.path.isdir(a + '/txd') and len(os.listdir(b + '/txd')) < .97 * len(os.listdir(a + '/txd')): why.append('글 변화 회사가 줄어듦')
    print('지금', dict(A.most_common(4)), '새것', dict(B.most_common(4))); return why
if __name__ == '__main__':
    w = check(*sys.argv[1:3]); print('\n'.join('막음: ' + x for x in w) or '통과'); sys.exit(bool(w))
