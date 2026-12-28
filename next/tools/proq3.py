#!/usr/bin/env python3
"""3분기보고서의 가동률(올해 1~9월)을 사업보고서와 같은 읽기(promake)로 읽어요 (AI 없음). 쓰기: FILINGS=<분기보고서 폴더> python3 proq3.py <나갈 파일.json.gz>
제품 탭이 지난해 값 옆에 올해 값을 세울 때 써요. 이름이 똑같은 줄에만 붙여요 (profact.py 의 now9)"""
import gzip, json, os, re, sys
import promake
OLDB = re.compile(r'(20\d\d) ?년 ?도? ?(?:말|기말|연간|12월 ?말?|사업연도)? ?기준')
def basis(T, y=2026):
    """'* 2025년도말 기준입니다': 지난해 표를 그대로 실은 보고서. 표 바로 아래 글이나 머리에 적힌 해가 올해가 아니면 그 해 → {줄 번호: 해}"""
    O = {}; i = 0
    while i < len(T):
        if '|' not in T[i]: i += 1; continue
        j = i
        while j < len(T) and '|' in T[j]: j += 1
        dn = []
        for l in T[j:j + 4]:
            if '|' in l or re.match(r'\s*(?:\(?\d+\)|[가-하]\.|\d+[.)]) ?', l) and dn: break
            dn.append(l[:160])
        S = ' '.join(T[max(0, i - 2):i])[-160:] + ' ' + ' '.join(T[i:i + 2]) + ' ' + ' '.join(dn); m = OLDB.search(S)
        if m and int(m[1]) < y and not re.search(rf'{y}|당 ?(?:3 ?)?분?기|3 ?분기|누적', ' '.join(T[max(0, i - 2):i])[-80:] + ' '.join(T[i:i + 2])):
            for k in range(i, j): O[k] = int(m[1])
        i = j
    return O
FI = os.environ.get('FILINGS', '/tmp/filings-kr')
def nohead(T, l):
    """값이 모두 정수이고 %도 없는 줄인데, 그 표의 머리 칸에 가동률이라는 말이 없나"""
    c = [z.strip() for z in T[l].split('|')]; v = [z for z in c if re.search(r'\d', z) and not re.search('[가-힣A-Za-z]', z)]
    if '%' in T[l] or not v or any('.' in z for z in v): return False
    if len(v) == 3 and all(re.fullmatch(r'[\d,]+', z) for z in v):
        a, b, r = (float(z.replace(',', '')) for z in v)
        if a > 0 and abs(b / a * 100 - r) <= 1: return False
    return _head(T, l)
def _head(T, l):
    for i in range(l - 1, max(-1, l - 40), -1):
        c = [z.strip() for z in T[i].split('|')]
        if max(map(len, c)) > 60: return True
        if '|' not in T[i]: return not re.search(r'가동 ?[률율]|조업[률율]|%', T[i][-60:])
        if any(re.search(r'가동 ?[률율]|조업[률율]|비율|%', z) and not re.search(r'\d', z) for z in c): return False
    return True
def main(dst):
    O = {}; n = 0
    for f in sorted(os.listdir(FI)):
        if not re.fullmatch(r'[0-9A-Z]{6}\.txt\.gz', f): continue
        L = gzip.open(os.path.join(FI, f), 'rt', encoding='utf-8').read().split('\n'); m = re.search(r'분기보고서 \(2026\.09\).*?rcpNo=(\d{14})', L[0])
        if not m: continue
        st = [i for i, l in enumerate(L) if l.startswith('=== ')]; L = L[:st[1]] if len(st) > 1 else L; H = [i for i, l in enumerate(L) if l.startswith('## ')]; a = next((i for i in H if re.search(r'원재료 및 생산|생산 ?설비', L[i])), None)
        if a is None: continue
        r, T = promake.read('\n'.join(L[a + 1:next((i for i in H if i > a), len(L))]), re.sub(r'.*?([가-힣A-Za-z&]+)\s*$', r'\1', L[1])); p = []
        old = basis(T)
        r = [z for z in r if not (z['m'] == 'rate' and z['ok'] < 2 and nohead(T, z['l']))]   # 금형 '9 | 13 | 35'(만든 개수)를 가동률 35%로 읽던 것 (SG&G)
        for z in r: z['q'] = T[z['l']][:300]; z.update({'old': old[z['l']]} if z['l'] in old else {}); p.append(z)
        if any(z['m'] in ('rate', 'cap') for z in p): O[f[:6]] = {'no': m[1], 'p': p, 'tx': [l[:300] for l in T if '|' in l and re.search(r'\d', l)]}   # tx: 이름을 못 이은 줄을 profact.loose9 가 수로 다시 맞춰 볼 때
        elif re.search(r'가\s*동\s*[률율]', ' '.join(T)): O[f[:6]] = {'no': m[1], 'p': p, 'tx': [l[:300] for l in T if '|' in l and re.search(r'\d', l)]}
        else: continue
        n += any(z['m'] == 'rate' for z in p)
    json.dump(O, gzip.open(dst, 'wt', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); print({'분기 생산 표': len(O), '가동률 있는 회사': n})
if __name__ == '__main__': main(sys.argv[1])
