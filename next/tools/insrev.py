#!/usr/bin/env python3
"""보험사의 '매출' 자리. 받은 자료에는 보험사 매출이 비어 있다. 보고서에서 두 줄을 읽는다 → insrev.json (prokr.py 가 public/prokr.js 의 ins 로 싣는다)
y 요약재무정보의 매출액 또는 영업수익: [이름, 올해 1~9월, 1년 전 1~9월(적혀 있을 때만)]   r 손익계산서의 보험수익: [이름, 석 달, 1~9월, 1년 전 석 달, 1년 전 1~9월]   (억 원)
python3 insrev.py [분기보고서 글 폴더]"""
import gzip, json, os, re, sys, glob
import prioryear as Y
H = os.path.dirname(os.path.abspath(__file__)); D = sys.argv[1] if len(sys.argv) > 1 else '/tmp/qkr/quarter-kr'
nm = lambda s: re.sub(r'\s|\((?:주|\*)[^)]*\)|\*+|^(?:[ⅠIi1]\.)', '', s)
def read(t, con):
    a = re.split(r'(?m)^=== (.*?) ===$', t); h, b = next(((a[i], a[i + 1]) for i in range(1, len(a), 2) if '2026.09' in a[i]), ('', '')); X = list(re.finditer(r'(?m)^## (.*)$', b)); o = {}
    for i, x in enumerate(X):
        s = b[x.end():X[i + 1].start() if i + 1 < len(X) else len(b)]
        if re.match(r'\d+\. 요약재무정보', x[1]) and 'y' not in o:
            u = None; hd = ''
            for l in s.split('\n'):
                m = re.search(r'단위\s*[:：]?\s*([가-힣]+)', l); u = Y.U.get(m[1], u) if m else u; c = [z.strip() for z in l.split(' | ')]; v = [Y.num(z) for z in c[1:]]
                if len(c) > 2 and re.search(r'기|20\d\d', c[1]): hd = [re.sub(r'\s', '', z) for z in c[1:]]
                if nm(c[0]) in ('영업수익', '매출액') and v and v[0] and u:
                    was = v[1] if len(v) >= 4 and len(hd) >= 2 and all(re.search('3분기|9월', z) for z in hd[:2]) else None
                    o['y'] = [nm(c[0]), round(v[0] * u, 1), round(was * u, 1) if was else None]; break
        if re.match(rf"{'2' if con else '4'}-\d+\. .*손익계산서", x[1]) and 'r' not in o:
            m = re.search(r'단위\s*[:：]?\s*([가-힣]+)', s); u = Y.U.get(m[1] if m else '원'); L = {}
            for l in s.split('\n'):
                c = [z.strip() for z in l.split(' | ')]; v = [Y.num(z) for z in c[1:]]
                if nm(c[0]) in ('보험수익', '보험서비스수익', '보험영업수익') and len(v) == 4 and None not in v: L.setdefault(nm(c[0]), v)
            k = next((k for k in ('보험수익', '보험서비스수익', '보험영업수익') if k in L), None)
            if k and L[k][1] >= L[k][0] > 0 and L[k][3] >= L[k][2] > 0: o['r'] = [k, *(round(z * u, 1) for z in L[k])]
    if o: m = re.search(r'rcpNo=(\d{14})', h); o['no'] = m and m[1]
    return o
def main():
    s = open(H + '/../public/prokr.js').read(); P = json.JSONDecoder().raw_decode(s[s.index('{'):])[0]; out = {}
    for c, x in P['co'].items():
        f = f'{D}/{c}.txt.gz'
        if x[2] != '보험' or not os.path.exists(f): continue
        o = read(gzip.open(f, 'rt', errors='replace').read(), x[3] == '연결')
        if 'y' in o or 'r' in o: out[c] = o
        else: print('못 읽음', c, x[0])
    json.dump(out, open(H + '/insrev.json', 'w'), ensure_ascii=False, separators=(',', ':')); print('보험사 매출 자리', len(out)); return out
if __name__ == '__main__': [print(c, o) for c, o in main().items()]
