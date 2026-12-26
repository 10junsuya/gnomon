#!/usr/bin/env python3
"""회사마다 매출에서 가장 큰 고객 하나의 몫 → tools/topcust.json, 찾기가 읽는 짧은 꼴은 tools/bigcust.json (AI 없음). 찾기의 '매출의 절반 이상을 한 고객에게'와 질문 자료가 같은 것을 쓰게 하려는 표.
화면의 공급망과 같은 자료(public/fact 의 top, 없으면 사업보고서에 '전체 매출에서'라고 적힌 cust)만 써요. factall.sh 끝에서 불러요.
{종목코드: {p 몫 %, n 이름, k 갈래, b '연결'|'별도', per 기간, no 접수번호, q 원문 줄, a 억 원, ok 1|0}}
 k: '한 곳' / '묶음'(그룹, 계열사를 합쳐 적음) / '합'(여러 고객을 합쳐 적음) / '자회사' / '관계기업' / '현장'(공사 현장이나 분양 이름)
 ok 1 은 '한 고객에게 이만큼'이라고 말해도 되는 줄: 한 곳이나 묶음이고, 금액을 같은 기간 매출로 나눈 값이 적힌 비중과 맞는 것. 별도 기준은 b 로 알려 주고 ok 는 그대로예요"""
import collections, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); PUB = H + '/../public/'
def js(p): t = open(p, encoding='utf-8').read(); return json.loads(t[t.index(']=') + 2:].rstrip().rstrip(';'))
def kind(n, kid, q=''):
    if kid == 1: return '자회사'
    if kid == 2: return '관계기업'
    if n == '10%를 넘는 고객' and re.search(r'(?:거래처|고객|업체|곳)[^.0-9]{0,24}(?<!\d)1 ?(?:개|곳|명|인)|단일 ?(?:외부 ?)?고객으로부터', q[:400]) and not re.search(r'(?<!전분기[ :：])(?<!\d)[2-9] ?(?:개 ?사|곳|개 ?업체)', q[:200]): return '한 곳'
    if re.search(r'고객 ?(?:모두|\d+곳)|\d+곳 합|합계|^10%를 넘는 고객$|[1-9A-Z가-하] ?[,~및/] ?[1-9A-Z가-하](?:사|$)|\d ?개 ?사|외 \d+', n): return '합'
    if re.search(r'현장|오피스텔|아파트|분양|신축|타워|지식산업', n): return '현장'
    if re.search(r'그룹|계열|종속|및 그|관계기업|자회사', n): return '묶음'
    return '한 곳'
def one(f, rev9):
    T = f.get('top') or {}; A = [r for r in T.get('r') or [] if r[2] is not None]
    if A:
        m = max(A, key=lambda r: r[2]); k = kind(m[0], m[4] if len(m) > 4 else 0, m[3]); b = '별도' if T.get('sep') else '연결'; w = m[1] / rev9 * 100 if m[1] and rev9 and b == '연결' else None
        off = w is not None and abs(w - m[2]) > max(2.5, m[2] * .06)
        return {'p': m[2], 'n': m[0], 'k': k, 'b': b, 'per': ('2026년 1~9월' if not T.get('m') else f"{T['m'][0]}년 {T['m'][1]}월~2026년 9월"), 'no': T.get('no'), 'q': m[3], 'a': m[1], 'ok': int(k in ('한 곳', '묶음') and not off and m[2] <= 100.5), **({'w': round(w, 1)} if off else {})}
    Z = f.get('tc') or {}; G_ = [r for r in Z.get('r') or [] if r[2] is not None and not r[4]]   # 글로 적은 몫 (custsay.py). 사업보고서 표에 전체 매출의 몫이 있으면 그것과 견줘 표가 먼저
    C = [(r[1], e[0], r[2], e) for e in f.get('cust') or [] for r in e[2] if r[1] is not None and len(r) > 3 and r[3] == '전체']
    if C: p, n, q, e = max(C, key=lambda c: c[0]); many = next((r[4] for r in e[2] if r[1] == p and len(r) > 4), 0); k = '합' if many else kind(n, e[5] if len(e) > 5 else 0); return {'p': p, 'n': n, 'k': k, 'b': '사업보고서', 'per': f"{f.get('y')}년", 'no': f.get('rc') or '', 'q': q, 'a': None, 'ok': int(k in ('한 곳', '묶음') and p <= 100)}
    if G_:
        m = max(G_, key=lambda r: r[2]); q = Z.get('s') == 'q'; return {'p': m[2], 'n': m[0], 'k': '합' if m[5] else kind(m[0], 0), 'b': '글', 'per': {'올해 1~9월': '2026년 1~9월'}.get(m[3], m[3]) or (Z.get('rp') or '2026년 3분기보고서' if q else f"{f.get('y')}년 사업보고서"), 'no': Z.get('no') or f.get('rc') or '', 'q': m[7][:400], 'a': None, 'ok': int(not m[5] and kind(m[0], 0) in ('한 곳', '묶음'))}
    return None
def main(F, dst):
    t = open(PUB + 'prokr.js', encoding='utf-8').read(); P = json.loads(re.sub(r';?\s*$', '', t.split('window.PROKR=', 1)[1].split('\n')[0])); sys.path.insert(0, H); import prochsay; R9 = prochsay.nine(P); O = {}; n = collections.Counter()
    for f in sorted(os.listdir(F)):
        c = f[:-3]; z = one(js(f'{F}/{f}'), R9(c)) if c in P['co'] else None
        if z: O[c] = z; n['읽은 곳'] += 1; n['절반 이상'] += z['p'] >= 50; n['절반 이상이고 한 고객이라 말해도 되는 곳'] += z['p'] >= 50 and z['ok']; n['그 가운데 연결'] += z['p'] >= 50 and z['ok'] and z['b'] == '연결'
    if dst.endswith('topcust.json'): json.dump({c: [z['p'], z['n'] + (' (여러 회사를 합친 값)' if z['k'] == '묶음' else '')] for c, z in O.items() if z['ok'] and z['b'] != '별도'}, open(os.path.join(os.path.dirname(dst), 'bigcust.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))   # profind.py 가 읽는 짧은 꼴: 한 고객이라 말해도 되고 연결 기준인 것만
    json.dump(O, open(dst, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); print('가장 큰 고객', dict(n)); return O
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else PUB + 'fact', sys.argv[2] if len(sys.argv) > 2 else H + '/topcust.json')
