#!/usr/bin/env python3
"""공시의 '자기자본 대비 %'가 자본금(이나 옛 자본금)으로 나눈 값인 것을 자기자본으로 다시 셈한다 → public/evx, public/today.js. evall.sh 의 마지막에 돈다
자본잠식인 회사는 규정에 따라 자기자본 칸에 자본금을 적는다 (디에이피 228억: 공시 200.49%, 자기자본으로는 26%). 그 공시가 스스로 자본금이라고 적었고, 적은 금액이 재무 표의 자기자본과 10% 넘게 다를 때만 고친다
공시 날 앞에 나온 가장 새 분기의 자기자본을 쓴다. 자기자본이 0보다 작으면 비율을 비운다. 자회사가 한 일(자회사 자기자본)은 빼고 그대로 둔다
python3 -B tools/capeq.py <공시 폴더(events-doc-kr 이 든 곳)> [--count]"""
import glob, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); PUB = H + '/../public'
CAP = re.compile(r"자기자본[^|\n]{0,170}?(?:자본잠식|자본금 ?미만)[^|\n]{0,90}?자본금|자기자본(?!금액)[^|\n]{0,120}?(?:기준|말|은|는) *['‘\"]?(?<!자기)자본금['’\"]? ?(?:입니다|임|기준|으로)"); OUT = re.compile(r'증감|증가|변동분을 가감|합산|가감|합한')
def eqs(P):
    e = P['cols'].index('eq'); return {t: {P['Q'][v[6] + i]: r[e] for i, r in enumerate(v[7]) if r and r[e] is not None} for t, v in P['co'].items()}
def main(src, count):
    s = open(PUB + '/prokr.js', encoding='utf8').read(); P = json.JSONDecoder().raw_decode(s[s.index('{'):])[0]; EQ = eqs(P); done = {}
    for f in sorted(glob.glob(PUB + '/evx/*.js')):
        t = os.path.basename(f)[:-3]; s = open(f, encoding='utf8').read(); a = s.index(']=') + 2; X, e = json.JSONDecoder().raw_decode(s[a:]); D = None; k = 0
        for i in X['i']:
            if not i.get('pct') or not i.get('amt') or i.get('sub') or i.get('of') != '자기자본' or any(r[0] == '비율의 기준' for r in i.get('raw', [])): continue
            if D is None:
                try: D = json.load(gzip.open(f'{src}/events-doc-kr/{t}.json.gz'))
                except OSError: D = {}
            b = (D.get(i['no']) or ['', '', ''])[2]; m = CAP.search(b.split('정정신고(보고)')[-1]); g = re.search(r'자기자본\s*\(원\)\s*\|\s*([\d,]{6,})', b)
            if not m or not g or OUT.search(m[0]): continue
            w = float(g[1].replace(',', '')) / 1e8; q = [(x, v) for x, v in sorted(EQ.get(t, {}).items()) if f"{x[:4]}{ {'1': '0515', '2': '0814', '3': '1114'}.get(x[5]) }" <= i['d'] or x[5] == '4' and f'{int(x[:4]) + 1}0331' <= i['d']]
            if not q or abs(q[-1][1] - w) <= .1 * abs(w): continue
            eq, old = q[-1][1], i['pct']; k += 1; done[i['no']] = [t, P['co'][t][0], old, eq]
            if eq > 0: i['pct'] = round(i['amt'] / 1e8 / eq * 100, 2); done[i['no']].append(i['pct']); say = f"공시에는 자본금으로 나눈 {old}%로 적혀 있어요. 여기서는 {q[-1][0][:4]}년 {q[-1][0][5]}분기 말 자기자본으로 나눴어요."
            else: i.pop('pct'); i.pop('of', 0); done[i['no']].append(None); say = f'공시에는 자본금으로 나눈 {old}%로 적혀 있어요. {q[-1][0][:4]}년 {q[-1][0][5]}분기 말 자기자본이 0보다 작아서 비율을 비웠어요.'
            i.setdefault('raw', []).append(['비율의 기준', say])
        if k and not count: open(f, 'w', encoding='utf8').write(s[:a] + json.dumps(X, ensure_ascii=False, separators=(',', ':')) + s[a + e:])
    f = PUB + '/today.js'; s = open(f, encoding='utf8').read(); a = s.index('{'); T, e = json.JSONDecoder().raw_decode(s[a:]); k = 0
    for r in T['r']:
        if len(r) > 6 and r[2] in done and isinstance(r[6], list) and len(r[6]) > 1 and r[6][1] == done[r[2]][2]: r[6][1] = done[r[2]][4]; k += 1
    if k and not count: open(f, 'w', encoding='utf8').write(s[:a] + json.dumps(T, ensure_ascii=False, separators=(',', ':')) + s[a + e:])
    print('자본금으로 나눈 비율', len(done), '건', len({x[0] for x in done.values()}), '곳'); count and [print('  ', n, *x) for n, x in sorted(done.items())]
    return done
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else '/tmp/evk/src', '--count' in sys.argv)
