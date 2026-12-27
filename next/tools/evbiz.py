#!/usr/bin/env python3
"""종속회사의 영업양수 공시(다른 서식)를 public/evx 에서 바로잡는다: '상대 회사 지분 취득, 금액 없음'으로 읽던 것 → 무슨 사업을 얼마에 (국도화학 LG화학 BPA 사업 784억, 우양피앤엘 1,400억)
python3 -B tools/evbiz.py <공시 글 폴더(events-doc-kr)>   여러 번 돌려도 같다. evall.sh 가 proevx.py 뒤에 돌린다"""
import glob, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import proevx as V
cl = lambda z: re.sub(r'\s+', ' ', re.sub(r'\((?:주|유)\)|㈜|주식회사|유한회사', ' ', z or '')).strip(' ,')
def main(dc):
    n = 0
    for f in sorted(glob.glob(H + '/../public/evx/*.js')):
        s = open(f, encoding='utf8').read()
        if '지분 취득"' not in s and '영업 양수 결정"' not in s: continue
        a = s.index(']=') + 2; X, e = json.JSONDecoder().raw_decode(s[a:]); L = [i for i in X['i'] if i['ty'] == 'ma' and not i.get('amt') and not i.get('off')]; t = os.path.basename(f)[:6]; k = 0
        if not L: continue
        D = V.docs(dc, t)
        for i in L:
            x = D.get(i['no'], ['', '', ''])[2]
            if '영업양수' not in re.sub(r'\s', '', D.get(i['no'], ['', '', ''])[1])[:60] and '양수영업' not in x: continue
            x = x[x.rfind('1. 양수영업'):] if '1. 양수영업' in x else x; g = lambda r: next((c for l in x.split('\n') for q in [[z.strip() for z in l.split('|')]] if re.match(r, q[0]) for c in q[1:] if c not in ('', '-') and not re.match(r, c)), '')
            b, v, w, y, d, h = g(r'1\. ?양수영업$'), g(r'3\. ?양수가액'), '', g(r'4\. ?양수목적'), g(r'5\. ?양수예정일자'), g(r'2\. ?양수영업 ?주요내용'); m = re.search(r'양도법인내역 ?\| ?회사명 ?\| ?([^|\n]+)', x); w = cl(m[1]) if m else ''; v = int(re.sub(r'\D', '', v) or 0)
            if not b or not v: continue
            i['t'] = re.sub(r'(?:의|에 대한)?\s*(?:영업)?\s*(?:일체|전부)$', '', re.sub(r'\s*양수$', '', cl(b))).strip()[:60] + ' 양수'; i['amt'] = v; i.pop('pct', None); i.pop('of', None)
            if w: i['who'] = w[:40]
            if re.match(r'20\d\d-\d\d-\d\d', d): i['end'] = d[:10].replace('-', '')
            i['ln'] = '사업을 {A}에 넘겨받기로 함' + (f', 상대 {w}' if w else '') + (f", {i['end'][:4]}년 {int(i['end'][4:6])}월" if i.get('end') else ''); i['raw'] = [['목적', y[:200]], ['무엇을', h[:140] + ('…' if len(h) > 140 else '')]]; k += 1; print(t, i['d'], i['t'], round(v / 1e8), w, i.get('sub', ''))
        if k: open(f + '.n', 'w', encoding='utf8').write(s[:a] + json.dumps(X, ensure_ascii=False, separators=(',', ':')) + s[a + e:]); os.replace(f + '.n', f); n += k
    # 오늘 자료의 같은 줄도 (금액 없는 '지분 취득'을 사업 이름과 금액으로)
    f = H + '/../public/today.js'; s = open(f, encoding='utf8').read(); a = s.index('{', s.index('=')); T, e = json.JSONDecoder().raw_decode(s[a:]); m = 0
    for r in T['r']:
        if r[3] != 'acq' or not r[6] or r[6][0] is not None: continue
        x = open(H + f'/../public/evx/{r[0]}.js', encoding='utf8').read(); i = next((i for i in json.JSONDecoder().raw_decode(x[x.index(']=') + 2:])[0]['i'] if i['no'] == r[2] and str(i.get('ln', '')).startswith('사업을 {A}에 넘겨받기로')), None)
        if i: r[6][0] = i['amt']; r[6][2] = i['t'] + '. ' + next((z[1] for z in i['raw'] if z[0] == '목적'), '')[:80]; r[6][3] = i.get('who', ''); m += 1
    if m: open(f + '.n', 'w', encoding='utf8').write(s[:a] + json.dumps(T, ensure_ascii=False, separators=(',', ':')) + s[a + e:]); os.replace(f + '.n', f)
    print('영업양수를 바로잡음', n, '오늘', m)
if __name__ == '__main__': main(sys.argv[1].rstrip('/'))
