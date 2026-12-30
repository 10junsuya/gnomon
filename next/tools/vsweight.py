#!/usr/bin/env python3
"""같은 사업이라고 고른 회사가 정말 이 회사의 큰 사업과 겹치나 → tools/vsweight.json {bad: {종목: [[뺄 회사, 겹친 줄, 그 줄의 매출 %]]}, fin: {종목: 금융 몫 %}}. vsmore.py 가 읽어 뺀다. AI 없음
이 회사의 부문·품목 표의 줄마다 매출의 몫을 알 때만. 고른 회사의 큰 줄(20% 넘는 것)과 낱말이 겹치는 줄이 모두 이 회사 매출의 10%가 안 되고, 30%가 넘는 줄과는 하나도 안 겹치면 '작은 사업으로 고른 짝'
금융(증권, 은행, 보험)이 매출의 절반을 넘는데 금융이 아닌 회사만 고른 곳도 같다 (다우데이타: 증권이 대부분, 소프트웨어와 결제는 0.8%)
python3 -B tools/vsweight.py"""
import collections, glob, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); J = lambda f: (lambda s: json.JSONDecoder().raw_decode(s[s.index('{'):])[0])(open(f, encoding='utf8').read())
P = J(H + '/../public/prokr.js')['co']; PE = J(H + '/../public/propeer.js')['co']; FIN = re.compile(r'증권|은행업|보험업|금융사업|금융투자업|금융업|자산운용|캐피탈|저축은행|위탁매매|Asset Management|\(금융\)'); FN = re.compile(r'은행|보험|증권|투자·신탁')
GEN = set('사업부문 영업부문 사업부 제품 상품 매출 기타 용역 서비스 부문 사업 국내 해외 수출 내수 외 등 판매 수익 제조 임대 공사 및 관련 부품 장비 시스템 소재 기술 산업 자동차 전자 반도체 화학 식품 의약품 주식회사 합계 그외 상품매출 제품매출 용역매출 기타매출 로열티 수수료 유지보수 개발 연구 기기 재료 원료 가공 생산 유통 도매 소매 연결 조정 지주 경영 관리 컨설팅 임대료 임대수익 부동산'.split())
def rows(t):
    """[(이름 글, 몫 %)] 올해 표가 먼저"""
    p = f'{H}/../public/fact/{t}.js'
    if not os.path.exists(p): return []
    s = open(p, encoding='utf8').read(); m = re.search(r'\]\s*=\s*\{', s); d = json.JSONDecoder().raw_decode(s[m.end() - 1:])[0] if m else {}
    V = d.get('div') or {}
    if V.get('r'): n = sum(r[1] or 0 for r in V['r']); return [(str(r[0]), r[1] / n * 100) for r in V['r'] if r[1] and n > 0]
    for k in ('now', 'sold'):
        z = d.get(k) or {}
        if z.get('r') and not z.get('ch'): return [(f'{r[0] or ""} {r[1] or ""}', r[4]) for r in z['r'] if r[4] is not None]
    return []
def tok(s): return {w for w in re.findall(r'[가-힣]{2,}|[A-Za-z]{3,}', s) if w not in GEN and not any(w.endswith(g) and len(w) - len(g) < 2 for g in ('매출', '제품', '상품', '부문', '사업'))}
def hit(a, b): return any(x == y or min(len(x), len(y)) >= 3 and (x in y or y in x) for x in a for y in b)
def main():
    R = {t: rows(t) for t in PE}; bad, fin, n = {}, {}, collections.Counter()
    for t, v in PE.items():
        A = R[t]; L = [c for c in v[0].split() if c in P]
        if not A: n['표 없음'] += 1; continue
        f = sum(p for s, p in A if FIN.search(s) and p > 0)
        if f >= 50 and not FN.search(P[t][2]): fin[t] = round(f, 1)
        if not L: continue
        for c in L:
            if t in fin and not (FN.search(P[c][2]) or sum(p for s, p in R.get(c, []) if FIN.search(s) and p > 0) >= 30): bad.setdefault(t, []).append([c, '금융 밖의 사업', round(100 - f, 1)]); continue
            T = set().union(*[tok(s) for s, p in R.get(c, []) if p >= 20] or [set()])
            if not T: continue
            H_ = [(p, s) for s, p in A if hit(tok(s), T)]
            if H_ and sum(p for p, _ in H_) < 10 and P[c][2] != P[t][2]: p, s = max(H_); bad.setdefault(t, []).append([c, s.strip()[:30], round(p, 1)])
    json.dump({'bad': bad, 'fin': fin}, open(H + '/vsweight.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0); print('작은 사업으로 고른 짝', sum(map(len, bad.values())), '건', len(bad), '곳. 금융이 절반 넘는 비금융 이름', len(fin), dict(n)); return bad, fin

if __name__ == '__main__':
    b, f = main()
    if '-v' in sys.argv:
        print({P[t][0]: (P[t][2], x) for t, x in f.items()})
        for t, L in b.items(): print(t, P[t][0], P[t][2], [(P[c][0], P[c][2], s, p) for c, s, p in L])
