#!/usr/bin/env python3
"""부문이 가로로 놓인 표(줄이 '영업수익', 칸이 부문)를 읽어 public/fact 의 div 에 넣는다. 제품 표도 부문 표도 못 읽은 회사만. AI 없음
맞는 것만: 마지막 칸(합계)이 이 회사 1~9월 매출과 0.3% 안에서 같고, 바로 위 머리글의 이름 수가 합계와 조정을 뺀 칸 수와 같고, 칸을 더하면 합계와 같을 때 (다우데이타 33조 2,235억)
python3 -B tools/segcol.py <보고서 폴더>"""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/audit'); os.environ['FILINGS'] = sys.argv[1] if len(sys.argv) > 1 else '/tmp/ai30/g/fil'; import base as B
sq = lambda s: re.sub(r'\s|\(주[^)]*\)|\(\*\d*\)', '', s); GEO = re.compile(r'국내|해외|한국|중국|아시아|유럽|미주|아메리카|국가|지역')
def read(t, F):
    r = [F.g(t, q, 'rev') for q in ('2026Q1', '2026Q2', '2026Q3')]
    if any(v is None for v in r): return None
    R = sum(r); x = B.text(t); no = (re.search(r'rcpNo=(\d{14})', x[:600]) or [0, ''])[1]; u = None; G = []
    for l in x.split('\n'):
        if '단위' in l and (m := re.search(r'단위\s*[:：]?\s*(십억|억|백만|천)?\s*원', l)): u = B.U[(m[1] or '') + '원']; G = []
        if ' | ' not in l: continue
        c = [z.strip() for z in l.split('|')]; v = [B.num(z) if z not in ('', '-') else 0 for z in c[1:]]
        if any(z is None for z in v): G = (G + [c])[-3:]; continue
        if not u or not G or len(v) < 3 or not re.fullmatch(r'(?:총)?(?:영업수익|매출액?|수익)(?:합계)?', sq(c[0])) or abs(v[-1] * u - R) > max(.6, .003 * R): continue
        two = len(G) > 1 and G[-1][0] and not re.match(r'구\s*분', G[-1][0]); S = G[-1] if two else G[-1][1:]; top = G[-2][1:] if two else []
        S = [z for z in S if not re.fullmatch(r'합\s*계|.*조정.*|.*제거.*', z)]; adj = len(v) - 1 - len(S)
        if len(S) < 2 or adj not in (0, 1) or any(not z or GEO.search(z) or re.search(r'기$|20\d\d|개월|누적', z) for z in S) or abs(sum(v[:-1]) - v[-1]) > max(3, abs(v[-1]) * 1e-4): continue
        if len(set(S)) < len(S) and len(top) >= 2:   # 비금융의 기타와 금융의 기타: 이름이 거듭되면 뒤의 것부터 둘째 묶음
            k = max(i for i, z in enumerate(S) if S.index(z) < i); a = S.index(S[k]); S = [f'{top[0]} {z}' if i == a else z if i < a else f'{z}({top[1]})' if i <= k else z for i, z in enumerate(S)]
        return {'no': no, 't': round(v[-1] * u, 1), 'r': [[re.sub(r'(?<=업)및 ?|및(?=\S)', ' 및 ', n).replace('  ', ' ').strip(), round(a * u, 1), l] for n, a in zip(S, v) if a > 0], 'col': 1, **({'full': 1} if not adj else {'x': 1})}
def main():
    F = B.Fin(); n = []
    for t in F.co:
        p = f'{H}/../public/fact/{t}.js'
        if not F.co[t][7] or not os.path.exists(p): continue
        s = open(p, encoding='utf8').read(); m = re.search(r'\]\s*=\s*\{', s)
        if not m: continue
        d, e = json.JSONDecoder().raw_decode(s, m.end() - 1)
        if d.get('now') or d.get('sold') or d.get('nowf') or d.get('div') and not d['div'].get('col'): continue
        z = read(t, F)
        if z and len(z['r']) > 1: d['div'] = z; open(p, 'w', encoding='utf8').write(s[:m.end() - 1] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + s[e:]); n.append((t, F.co[t][0], [(r[0], r[1]) for r in z['r']]))
    print('가로로 놓인 부문 표', len(n), n)
if __name__ == '__main__': main()
