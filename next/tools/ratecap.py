#!/usr/bin/env python3
"""올해 1~9월 가동률인데 분모(생산능력)는 한 해 치 그대로인 표 → src/ratecap.json
아홉 달 만든 것을 한 해 생산능력으로 나눈 비율은 지난해 비율과 견줄 수 없다 (전진바이오팜 캡슐형 세제 14.94%: 생산능력 3억 5,625만 개가 지난해와 같고 만든 것만 아홉 달 치).
{종목: [[올해 비율, 지난해 비율, 올해 생산능력, 지난해 생산능력, 원문 줄], …]}
python3 -B tools/ratecap.py <3분기보고서 폴더>   시험: node tools/test_told.mjs"""
import gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); PUB = H + '/../public/'
n = lambda s: float(s.replace(',', ''))
def cells(l): return [c.strip() for c in l.split('|')]
def val(c):
    m = re.fullmatch(r'\(?(\d[\d,]*(?:\.\d+)?)\s*%?\)?', c); return n(m[1]) if m else None
def main(rp):
    O = {}; seen = 0
    for f in sorted(os.listdir(PUB + 'ask')):
        t = f[:-3]; s = open(PUB + 'ask/' + f, encoding='utf8').read(); A = json.JSONDecoder().raw_decode(s[s.index(']=') + 2:])[0]; R = [r for r in A.get('r') or [] if r[1]]
        p = f'{rp}/{t}.txt.gz'
        if not R or not os.path.exists(p): continue
        L = gzip.open(p, 'rt', encoding='utf8', errors='ignore').read().split('\n'); head = L[0]; months = 9 if '분기' in head else 6
        fp = PUB + f'fact/{t}.js'; F = {}
        if os.path.exists(fp): z = open(fp, encoding='utf8').read(); F = json.JSONDecoder().raw_decode(z[z.index(']=') + 2:])[0]
        mk = [(m['cap'].get(str(F.get('y'))), m.get('rate', {}).get(str(F.get('y'))), m['out'].get(str(F.get('y')))) for m in F.get('make') or []]
        for r in R:
            now, was = r[1], r[2] if len(r) > 2 else None; hit = None
            for i, l in enumerate(L):
                if '|' not in l: continue
                c = cells(l); v = [val(x) for x in c]; k = [j for j, x in enumerate(v) if x is not None and abs(x - now) < .051]
                if not k: continue
                if re.search('가동', c[0]) or any(re.search('가 ?동 ?[률율]', x) for x in c[:3]):   # 생산능력, 생산실적, 가동률이 줄로 놓인 표
                    up = next((cells(L[j]) for j in range(i - 1, max(0, i - 4), -1) if re.search('생산 ?능력|가동 ?가능', L[j])), None)
                    V = [x for x in v if x is not None and x > 0]; j = next((q for q, x in enumerate(V) if abs(x - now) < .051), 0)
                    if up:   # 비율 칸과 같은 자리의 생산능력. 옛 해부터 적은 표는 맨 뒤가 올해다
                        w = [x for x in (val(x) for x in up) if x]; w = w[::2] if len(w) == 2 * len(V) else w
                        if len(w) == len(V) > 1: hit = (w[j], w[j - 1] if j == len(V) - 1 else w[j + 1])
                else:   # 한 줄에 생산능력 | 생산실적 | 가동률
                    a = [x for x in v[:k[0]] if x]
                    if len(a) >= 2 and a[-2] and abs(a[-1] / a[-2] * 100 - now) < 1.1:
                        c0 = next((x[0] for x in mk if x[0] and (x[1] is not None and was and abs(x[1] - was) < .06 or was and x[2] and abs(x[2] / x[0] * 100 - was) < .6)), None)
                        if c0: hit = (a[-2], c0)
                if hit: break
            if hit: seen += 1
            q9 = next((m['q3'] for m in F.get('make') or [] if m.get('q3') and m['q3'][0] is not None and abs(m['q3'][0] - now) < .06 and m['q3'][1] and m['q3'][2]), None)
            if q9 and abs(q9[2] / q9[1] * 100 - now) > 1.5: hit = None   # 능력 칸은 한 해 치지만 가동률은 아홉 달 치 능력으로 셈해 적은 회사 (제이씨케미칼 103,700 ÷ 165,000 = 62.8%인데 83.8%)
            if hit and hit[0] >= hit[1] * .93 and hit[0] <= hit[1] * 1.07: O.setdefault(t, []).append([now, was, hit[0], hit[1], re.sub(r'\s+', ' ', L[i])[:120]])
    json.dump(O, open(H + '/../src/ratecap.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); import glob
    for f in glob.glob(H + '/../public/fact/*.js'):   # 제품 탭의 '한 해 치 능력으로 나눈 값' 말 (f.rc). factall 이 먼저 돌아 옛 표를 쓰던 것
        z = open(f, encoding='utf8').read(); a = z.index(']=') + 2; F, e = json.JSONDecoder().raw_decode(z[a:]); t = os.path.basename(f)[:-3]; new = [x[0] for x in O[t]] if t in O and F.get('make') else None
        if new != F.get('rc'): F.pop('rc', None); new and F.update(rc=new); open(f, 'w', encoding='utf8').write(z[:a] + json.dumps(F, ensure_ascii=False, separators=(',', ':')) + z[a + e:])
    print('생산능력을 견준 줄', seen, '한 해 치 그대로인 회사', len(O), '줄', sum(map(len, O.values())))
if __name__ == '__main__': main(sys.argv[1].rstrip('/'))
