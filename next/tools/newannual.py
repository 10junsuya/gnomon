#!/usr/bin/env python3
"""사업보고서를 새로 낸 회사(9월 결산 따위)의 '사업의 내용'을 보고서 원문에서 떼어 옛것 대신 써요 (AI 없음).
쓰기: python3 newannual.py <보고서 폴더(corpus/kr)> <FILINGS> <나갈 폴더>   나갈 폴더에는 모든 회사가 있고, 새것이 없는 회사는 옛 파일을 가리켜요"""
import gzip, json, os, re, sys
HEAD = re.compile(r'^=== \S*사업보고서 \((\d{4})\.(\d\d)\) \| 접수 (\d+) \| \S*rcpNo=(\d+) ===$', re.M)
def biz(s):
    """'II. 사업의 내용' 아래의 1.부터 7.까지 {제목: 글}"""
    m = re.search(r'^## II\. ?사업의 내용[^\n]*\n(.*?)(?=^## III\.)', s, re.M | re.S); P = re.split(r'^## (\d\. ?[^\n]+)\n', m[1], flags=re.M) if m else []
    return {a.strip(): b.strip('\n') for a, b in zip(P[1::2], P[2::2])}
def main(src, fil, dst):
    os.makedirs(dst, exist_ok=True); n = []
    for f in sorted(os.listdir(src)):
        p = os.path.join(os.path.realpath(src), f); q = os.path.join(fil, f.replace('.json.gz', '.txt.gz')); o = os.path.join(dst, f)
        if os.path.exists(q):
            s = gzip.open(q, 'rt', encoding='utf-8').read(); m = HEAD.match(s.lstrip())
            if m:
                x = json.load(gzip.open(p, 'rt', encoding='utf-8')); old = max([r.get('d') or '' for r in x['reports'].values()] or ['']); b = biz(s)
                if m[3] > old and len(b) >= 5 and sum(map(len, b.values())) > 3000:
                    x['reports'][m[1]] = {'biz': b, 'r': m[4], 'd': m[3]}; json.dump(x, gzip.open(o, 'wt', encoding='utf-8', compresslevel=1), ensure_ascii=False); n.append(x['name']); continue
        os.path.lexists(o) or os.symlink(p, o)
    print('새 사업보고서', len(n), n)
def stub(fil, dst):
    """받아 둔 사업보고서가 없는 상장사(새로 상장): 빈 파일을 둬 분기보고서에서 읽은 것이라도 실리게"""
    t = open(os.environ.get('PROKR') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '../public/prokr.js'), encoding='utf-8').read(); C = json.JSONDecoder().raw_decode(t[t.index('{'):])[0]['co']; n = 0
    for c, v in C.items():
        o = os.path.join(dst, c + '.json.gz')
        if not os.path.lexists(o) and os.path.exists(os.path.join(fil, c + '.txt.gz')): json.dump({'code': c, 'k': '', 'name': v[0], 'reports': {}, 'src': ''}, gzip.open(o, 'wt', encoding='utf-8'), ensure_ascii=False); n += 1
    print('사업보고서가 없는 회사', n)
if __name__ == '__main__': stub(*sys.argv[2:4]) if sys.argv[1] == '--stub' else main(*sys.argv[1:4])
