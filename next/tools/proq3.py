#!/usr/bin/env python3
"""3분기보고서의 가동률(올해 1~9월)을 사업보고서와 같은 읽기(promake)로 읽어요 (AI 없음). 쓰기: FILINGS=<분기보고서 폴더> python3 proq3.py <나갈 파일.json.gz>
제품 탭이 지난해 값 옆에 올해 값을 세울 때 써요. 이름이 똑같은 줄에만 붙여요 (profact.py 의 now9)"""
import gzip, json, os, re, sys
import promake
FI = os.environ.get('FILINGS', '/tmp/filings-kr')
def main(dst):
    O = {}; n = 0
    for f in sorted(os.listdir(FI)):
        if not re.fullmatch(r'[0-9A-Z]{6}\.txt\.gz', f): continue
        L = gzip.open(os.path.join(FI, f), 'rt', encoding='utf-8').read().split('\n'); m = re.search(r'분기보고서 \(2026\.09\).*?rcpNo=(\d{14})', L[0])
        if not m: continue
        st = [i for i, l in enumerate(L) if l.startswith('=== ')]; L = L[:st[1]] if len(st) > 1 else L; H = [i for i, l in enumerate(L) if l.startswith('## ')]; a = next((i for i in H if re.search(r'원재료 및 생산|생산 ?설비', L[i])), None)
        if a is None: continue
        r, T = promake.read('\n'.join(L[a + 1:next((i for i in H if i > a), len(L))]), re.sub(r'.*?([가-힣A-Za-z&]+)\s*$', r'\1', L[1])); p = []
        for z in r: z['q'] = T[z['l']][:300]; p.append(z)
        if any(z['m'] in ('rate', 'cap') for z in p): O[f[:6]] = {'no': m[1], 'p': p}; n += any(z['m'] == 'rate' for z in p)
    json.dump(O, gzip.open(dst, 'wt', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); print({'분기 생산 표': len(O), '가동률 있는 회사': n})
if __name__ == '__main__': main(sys.argv[1])
