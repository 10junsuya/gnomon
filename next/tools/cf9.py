#!/usr/bin/env python3
"""3분기 석 달의 영업현금흐름을 못 뺀 회사: 분기보고서 현금흐름표에 그대로 적힌 1~9월 값 → {종목: [올해, 1년 전, 원문 줄]} (억 원). owetab.py 가 public/owe.js 의 cf9 로 싣는다
현금흐름표가 있는 글에서 첫 '영업활동 현금흐름' 줄. 머리가 3개월과 누적으로 갈리거나, 칸이 둘이 아니거나, 자산보다 크면 싣지 않는다. 시험: python3 cf9.py --test"""
import gzip, os, re, sys
import prioryear as Y
ROW = re.compile(r'^\W*(?:[ⅠI1]\W{0,3})?(?:영업활동(?:으로 ?인한|에서 ?창출된)? ?(?:순)? ?현금 ?(?:흐름|유입(?:\(유출\))?액?)|영업활동으로부터의 ?(?:순)?현금 ?흐름)\s*(?:합계)?\s*(?:\([^)|]*\))?\s*\|')
def num(z): m = re.fullmatch(r'\s*([(△▲−-]*)\s*([\d,]+)\s*\)?\s*', z); return (-1 if m[1] else 1) * int(m[2].replace(',', '')) if m and m[2].strip(',') else None
def one(s, con):
    for p in (['## 2-', '## 4-'] if con else ['## 4-', '## 2-']):
        for m in re.finditer(r'(?ms)^(' + p + r'\d+\. [^\n]*현금 ?흐름표[^\n]*)\n(.*?)(?=^## |\Z)', s):
            b = m[2]; u = re.search(r'단위\s*[:：]?\s*([가-힣]+)', b[:900]); u = Y.U.get(u[1] if u else '원'); L = b.split('\n'); i = next((i for i, l in enumerate(L) if ROW.match(l) and re.search(r'\d,\d{3}|\d{4}', l)), None)
            if i is None or not u or any('3개월' in l for l in L[:i]): continue
            c = L[i].split('|')[1:]; v = [num(z) for z in c if z.strip()]
            if len(v) >= 2 and v[0] is not None and v[1] is not None and len(v) <= 3: return [round(v[0] * u, 2), round(v[1] * u, 2), L[i].strip()[:200]]
        if con: return None   # 연결인데 연결 현금흐름표를 못 읽었으면 별도 값을 대신 쓰지 않는다
    return None
def read(IN, co, cols, i3):
    k, a = cols.index('cfo'), cols.index('assets'); out = {}
    for c, v in co.items():
        r = v[7][i3 - v[6]] if v[7] and 0 <= i3 - v[6] < len(v[7]) else None; f = f'{IN}/{c}.txt.gz'
        if not r or r[k] is not None or v[4] != '12' or not os.path.exists(f): continue
        s = gzip.open(f, 'rt', errors='replace').read(); j = s.find('\n=== ', 5); s = s[:j if j > 0 else None]; z = one(s, v[3] == '연결' and bool(re.search(r'(?m)^## 2-\d+\. ', s)))   # 이번에는 연결 재무제표를 안 낸 회사는 별도 (인지소프트)
        if z and '2026.09' in s[:300] and (r[a] is None or abs(z[0]) < r[a]): out[c] = z
    return out
if __name__ == '__main__' and '--test' in sys.argv:
    z = one('## 2-5. 연결 현금흐름표\n(단위 : 천원)\n구분 | 제 5 기 3분기 | 제 4 기 3분기\nⅠ. 영업활동으로 인한 현금흐름 | (1,000,000) | 2,000,000\n', True); assert z[:2] == [-10.0, 20.0], z
    assert one('## 4-5. 현금흐름표\n(단위 : 원)\n | 당기 | 전기\n영업활동현금흐름 | 1,000 | 2,000\n', True) is None; print('cf9 시험 2개 통과')
elif __name__ == '__main__':
    import json; H = os.path.dirname(os.path.abspath(__file__)); t = open(H + '/../public/prokr.js', encoding='utf8').read(); P = json.JSONDecoder().raw_decode(t[t.index('{'):])[0]; o = read(sys.argv[1], P['co'], P['cols'], P['Q'].index('2026Q3')); print(len(o)); [print(c, P['co'][c][0], z) for c, z in list(o.items())[::6]]
