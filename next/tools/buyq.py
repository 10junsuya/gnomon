#!/usr/bin/env python3
"""올해 분기보고서의 '3. 원재료' 표를 사업보고서와 같은 읽개(probuy)로 → buyq.json.gz {종목: probuy 와 같은 꼴}   (AI 없음)
사업보고서에만 있던 매입처와 산 금액을 올해 1~9월 것으로 (스피어 2025년 673억, 올해 1~9월 1,748억)
python3 buyq.py <3분기보고서 폴더> <deal.json.gz> <나갈 파일>
보고서를 probuy 가 아는 꼴로 바꿔 임시 폴더에 두고 돌린다. 머리의 '제37기 3분기, 당분기'는 '2026년'으로, 앞 해는 옛 해로 바꿔 적으므로 q(원문 줄)는 그대로다"""
import gzip, json, os, re, sys, tempfile
import prosaleq as Q, probuy
YES, NOT = re.compile(r'매 ?입|원 ?재 ?료|원 ?부 ?재 ?료|부 ?재 ?료|구 ?매|조달'), re.compile(r'가격|단가|시세|생산|가동|설비|유형 ?자산|기초|재고|장부|투자|판매|매출|수주|외화|환율|임직원|면적')
def bought(x):
    """Q.heads 는 표 이름이 없으면 올해 칸을 '2026년 매출액'이라 적어요(매출 표를 읽으려고). 산 재료의 표에서는 probuy 가 매출 표로 보고 버려서 587곳을 못 읽었어요.
    바로 위 글이나 표 머리가 원재료 매입이라고 말하고, 가격·생산·설비·재고 표가 아닐 때만 '매입액'으로 바꿔요"""
    L = x.split('\n'); i = 0; w = f'{Q.Y}년 매출액'
    while i < len(L):
        if '|' not in L[i]: i += 1; continue
        j = i
        while j < len(L) and '|' in L[j]: j += 1
        H = [l for l in L[i:min(j, i + 4)] if not re.search(r'\d,\d{3}', l)]; ht = ' '.join(H).replace(w, ''); k = i - 1; pre = []
        while k >= 0 and len(pre) < 2 and i - k < 5 and '|' not in L[k]:
            if L[k].strip() and not re.match(r'\W*단위', L[k]): pre.append(re.split(r'(?<=다)\. ?', L[k].strip())[-1][-60:])
            k -= 1
        cap = pre[0] if pre else ''; cap = cap if YES.search(cap) or NOT.search(cap) or len(pre) < 2 else pre[1]
        first = ' '.join(l.split('|')[0] for l in L[i:min(j, i + 12)])
        if any(w in l for l in H) and (YES.search(cap) and not NOT.search(cap) or re.search('매 ?입', ht) and not re.search('가격|단가', cap)) and not re.search('생산|가동|기초|기말|장부|취득|감가|단가|가격', ht) and not re.search(r'생산 ?(?:능력|실적)|가동|기초|기말|재고|재공품|저장품|토지|건물|기계 ?장치', first):
            for a in range(i, min(j, i + 4)): L[a] = L[a].replace(w, f'{Q.Y}년 매입액')
        i = j
    return '\n'.join(L)
def main(src, deals, dst):
    H = os.path.dirname(os.path.abspath(__file__)); P = json.JSONDecoder().raw_decode((lambda s: s[s.index('{'):])(open(os.environ.get('PROKR') or H + '/../public/prokr.js', encoding='utf-8').read()))[0]['co']; k = 0
    with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(dst))) as D:
        for f in sorted(os.listdir(src)):
            c = f[:6]
            if not f.endswith('.txt.gz') or c not in P or P[c][4] != '12': continue
            s = gzip.open(os.path.join(src, f), 'rt', encoding='utf-8', errors='replace').read(); a = s.find('\n=== ', 9); s = s[:a] if a > 0 else s
            if '분기보고서' not in s[:300]: continue
            B = Q.body(s); N = Q.nowof(s, B); m = re.search(r'rcpNo=(\d{14})', s[:400]); biz = {t: Q.heads(x, N)[0] for t, x in B.items() if t[:2] == '3.'}
            if not biz: continue
            json.dump({'name': P[c][0], 'reports': {'20260930': {'no': m and m[1], 'biz': biz}}}, gzip.open(f'{D}/{c}.json.gz', 'wt', encoding='utf-8'), ensure_ascii=False); k += 1
        probuy.HAND = {}; print('분기보고서', k); probuy.main(D, deals, dst); B0 = json.load(gzip.open(dst)); T0 = {c: '\n'.join(json.load(gzip.open(f'{D}/{c}.json.gz'))['reports']['20260930']['biz'].values()) for c in B0}
        for f in os.listdir(D):   # 한 번 더: 머리를 '매입액'으로 바꿔서
            o = json.load(gzip.open(f'{D}/{f}')); z = o['reports']['20260930']; z['biz'] = {t: bought(x) for t, x in z['biz'].items()}; json.dump(o, gzip.open(f'{D}/{f}', 'wt', encoding='utf-8'), ensure_ascii=False)
        probuy.main(D, deals, dst); B = json.load(gzip.open(dst)); key = lambda z: (re.sub(r'\s', '', z['i']), z['a']); more = 0
        for c in B:   # profact 이 줄을 원문과 다시 맞출 때 써요
            B[c]['t'] = '\n'.join(json.load(gzip.open(f'{D}/{c}.json.gz'))['reports']['20260930']['biz'].values())
        for c, z in B0.items():   # 전에 읽히던 곳은 그 줄을 모두 담고 더 읽었을 때만 새것으로
            if c in B and len(B[c]['b']) > len(z['b']) and {key(r) for r in z['b']} <= {key(r) for r in B[c]['b']} and all(r.get('ok') for r in B[c]['b']): more += 1; continue
            B[c] = {**z, 't': T0[c]}
        print('올해 매입을 읽은 회사', len(B), '전부터 읽히던 곳', len(B0), '그 가운데 더 읽은 곳', more); json.dump(B, gzip.open(dst, 'wt', encoding='utf-8'), ensure_ascii=False)
if __name__ == '__main__': main(*sys.argv[1:4])
