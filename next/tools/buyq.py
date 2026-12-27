#!/usr/bin/env python3
"""올해 분기보고서의 '3. 원재료' 표를 사업보고서와 같은 읽개(probuy)로 → buyq.json.gz {종목: probuy 와 같은 꼴}   (AI 없음)
사업보고서에만 있던 매입처와 산 금액을 올해 1~9월 것으로 (스피어 2025년 673억, 올해 1~9월 1,748억)
python3 buyq.py <3분기보고서 폴더> <deal.json.gz> <나갈 파일>
보고서를 probuy 가 아는 꼴로 바꿔 임시 폴더에 두고 돌린다. 머리의 '제37기 3분기, 당분기'는 '2026년'으로, 앞 해는 옛 해로 바꿔 적으므로 q(원문 줄)는 그대로다"""
import gzip, json, os, re, sys, tempfile
import prosaleq as Q, probuy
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
        probuy.HAND = {}; print('분기보고서', k); probuy.main(D, deals, dst); B = json.load(gzip.open(dst))
        for c in B: B[c]['t'] = '\n'.join(json.load(gzip.open(f'{D}/{c}.json.gz'))['reports']['20260930']['biz'].values())   # profact 이 줄을 원문과 다시 맞출 때 써요
        json.dump(B, gzip.open(dst, 'wt', encoding='utf-8'), ensure_ascii=False)
if __name__ == '__main__': main(*sys.argv[1:4])
