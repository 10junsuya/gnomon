#!/usr/bin/env python3
"""가동률: 가장 최근 분기보고서와 지난해 사업보고서에서 같은 공장(품목)의 가동률을 짝지어요 (AI 없음).
쓰기: python3 tools/prorate.py <공시 원문 폴더> <나갈 파일.json> [코드 ...]
회사마다 재는 법이 달라 회사끼리 크기를 견주지 않는다. 같은 회사의 같은 줄만 견준다."""
import gzip, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
import promake as M
HEAD = re.compile(r'^=== (\S*?)(분기보고서|반기보고서|사업보고서) \((\d{4})\.(\d\d)\) \| 접수 (\d+) \| \S*rcpNo=(\d+) ===$', re.M)
def part(s):
    """생산과 설비를 적은 자리만"""
    a = re.search(r'^\s*(?:3\.|나\.|다\.)?\s*원재료 ?및 ?생산 ?설비', s, re.M); i = a.start() if a else 0
    b = re.search(r'^\s*4\.\s*매출', s[i + 50:], re.M); return s[i:i + 50 + b.start()] if b else s[i:i + 60000]
def basis(L, i):
    """잰 법: 표 머리와 단위에 시간이 적혀 있으면 시간, 금액이면 금액, 아니면 수량"""
    w = []
    for j in range(i - 1, max(-1, i - 9), -1):
        w.append(L[j])
        if '단위' in L[j] or re.search(r'가동 ?[률율].{0,12}$', L[j]) and '|' not in L[j]: break
    h = ' '.join(x for x in w if '|' not in x or not re.search(r'\d{2,}', x.replace('20', '')))
    return '시간' if re.search(r'시간|Hr|HR', h) else '금액' if re.search(r'원', h) else '수량'
def rows(txt):
    """당기 가동률 줄만: (이름, 값, 잰 법, 원문, 검산)"""
    R, L = M.read(txt); out = []
    for z in R:
        if z['m'] != 'rate' or z['v'][0] is None or not 1 <= z['v'][0] <= 160: continue
        q = L[z['l']][:300]
        if str(z['v'][0]).rstrip('0').rstrip('.') not in q.replace(',', ''): continue   # 원문에 그 숫자가 있어야 한다
        how = basis(L, z['l'])
        t = ' > '.join(z['t']) or '모두'
        if not any(o[0] == t for o in out): out.append([t, z['v'][0], how, q, z['ok'], z.get('sum', False), z['y'][0] if z['y'] else ''])
    return out
def main(src, dst, ts):
    O = {}; no = []
    for t in ts or sorted(f[:6] for f in os.listdir(src)):
        p = f'{src}/{t}.txt.gz'
        if not os.path.exists(p): no.append(t); continue
        s = gzip.open(p, 'rt', encoding='utf-8').read(); H = list(HEAD.finditer(s)); D = {}
        for i, h in enumerate(H):
            k = (h[3], h[4])
            if k not in D: D[k] = (h[2], h[6], rows(part(s[h.end():H[i + 1].start() if i + 1 < len(H) else len(s)])))
        K = sorted(D, reverse=True); now = next((k for k in K if k[1] != '12'), None); yr = next((k for k in K if k[1] == '12'), None)
        O[t] = {'now': now and [''.join(now), D[now][1], D[now][2]], 'yr': yr and [''.join(yr), D[yr][1], D[yr][2]]}
    json.dump(O, open(dst, 'w'), ensure_ascii=False); return O, no
if __name__ == '__main__': O, no = main(sys.argv[1], sys.argv[2], sys.argv[3:]); print(len(O), '곳, 원문 없음', len(no))
