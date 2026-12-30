#!/usr/bin/env python3
"""제품 탭의 표 다듬기 (public/fact/*.js 를 고쳐 쓴다). AI 없음. ratefix.py 앞에 돌린다
① 원재료 표에서 가운데가 빠진 줄: 읽은 두 줄 사이에 있는데 안 읽힌 줄을 이웃 줄의 칸 자리로 읽어 넣는다 (아모레퍼시픽홀딩스의 코스비전 원재료 504억)
② 남의 묶음 이름이 앞에 붙은 매출 줄: 그 줄에 칸이 다 있는데 윗줄의 이름을 이어 붙인 것 (삼지전자 '운영정보표시장치 등, 공사및 용역')
③ 단위가 빈 생산 줄: 표 머리의 '생산수량 (천PCS)'에서 (한세실업). 올해 실적만 적힌 줄은 q9 에 ④ 묶음 이름 앞의 찌꺼기('의 내용] 엘아이지정밀기술')
python3 -B tools/prodtidy.py <보고서 폴더> [--dry]"""
import collections, glob, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import supcol
PUB = H + '/../public'; dec = json.JSONDecoder().raw_decode; sq = lambda s: re.sub(r'\s+', '', s); cells = lambda l: [re.sub(r'\s+', ' ', z).strip() for z in l.split('|')]
num = lambda z: (lambda m: float(m[1].replace(',', '')) if m else None)(re.fullmatch(r'\(?(\d[\d,]*(?:\.\d+)?)\)? ?%?', z.strip())); isn = lambda z: num(z) is not None or z.strip() in ('-', '')
SUM = re.compile(r'소\s*계|합\s*계|총\s*계|^계$')
def holes(B, L, me):
    """[(끼울 자리, 새 줄)]"""
    ix = collections.defaultdict(list); O = []
    for i, l in enumerate(L):
        if '|' in l: ix[sq(l)].append(i)
    at = [ix.get(sq(b['q'])) or [] for b in B]
    for k in range(len(B)):   # 읽은 줄 k 의 바로 앞 줄이 안 읽혔나
        if not at[k] or len({L[i - 1] for i in at[k]}) != 1: continue   # 같은 표가 뒤에 한 번 더 실린 보고서는 앞의 것으로
        i = at[k][0]; used = {a[0] for a in at if a}; j = i - 1
        if j < 0 or j in used or '|' not in L[j] or B[k].get('a') is None: continue
        c, d = cells(L[i]), cells(L[j]); df = len(d) - len(c)
        if df not in (0, 1) or SUM.search(d[0]) or any(SUM.search(z) for z in d[:3]): continue
        ia = next((n for n, z in enumerate(c) if num(z) and any(abs(num(z) * u / B[k]['a'] - 1) < 2e-3 for u in (1e-8, 1e-5, 1e-2, 1))), None); it = next((n for n, z in enumerate(c) if sq(z) and sq(z) == sq(B[k]['i'])), None)
        if ia is None or it is None: continue
        u = next(u for u in (1e-8, 1e-5, 1e-2, 1) if abs(num(c[ia]) * u / B[k]['a'] - 1) < 2e-3); v = num(d[ia + df]); nm = d[it + df]
        if not v or v * u < .5 or not re.search(r'[가-힣A-Za-z]{2}', nm) or [isn(z) for z in d[df:]] != [isn(z) for z in c]: continue
        if B[k].get('a1') is not None or any(sq(b['i']) == sq(nm) and b.get('a') and abs(b['a'] - v * u) < .06 for b in B): continue
        n = {'g': d[0] if df and it + df > 0 and d[0] != B[k]['g'] and len(d[0]) < 40 and sq(d[0]) != sq(B[k].get('k') or '') else B[k]['g'], 'k': B[k].get('k', ''), 'i': nm, 'use': '', 'p': None, 'ok': 1, 'q': re.sub(r'\s+', ' ', L[j]).strip()[:300], 's': [], 'a': round(v * u, 4)}
        kk = next((z for z in d[:it + df] if re.fullmatch(r'원 ?재 ?료|부 ?재 ?료|상 ?품|외주.{0,4}|저장 ?품', z)), None); n['k'] = kk or n['k']; iu = next((x for x, z in enumerate(c) if B[k].get('use') and sq(z) == sq(B[k]['use'])), None)
        if iu is not None: n['use'] = d[iu + df]
        ip = next((x for x, z in enumerate(c) if '%' in z and B[k].get('p') is not None and abs((num(z) or -9) - B[k]['p']) < .06), None)
        if ip is not None: n['p'] = num(d[ip + df]); n.update({'pb': B[k]['pb']} if B[k].get('pb') else {})
        if n['p'] is None or re.search(r'계$|^\(|^저장품$', sq(nm)) or supcol.MASK.match(nm) or supcol.LAND.match(nm): continue
        st = e9 = i
        while st > 0 and '|' in L[st - 1]: st -= 1
        while e9 + 1 < len(L) and '|' in L[e9 + 1]: e9 += 1
        if re.search('사업$', nm) or sum(b.get('p') or 0 for b, z in zip(B, at) if z and st <= z[0] <= e9) + n['p'] > 101.5: continue   # 넣어서 100%를 넘으면 잘못 읽은 줄이다
        N, more, _ = supcol.names(d[-1], me); n['s'] = [[x, ''] for x in N] if B[k].get('s') else []
        if more and n['s']: n['m'] = 1
        if any(w and w in supcol.norm(d[-1]) for w in me): n['own'] = [next(z.strip() for z in d[-1].split(',') if any(w and w in supcol.norm(z) for w in me))]   # 자기 이름은 매입처가 아니라 같은 그룹 안에서 산 것
        O.append((k, n))
    return O
def main(d, dry):
    s = open(PUB + '/prokr.js', encoding='utf8').read(); P = dec(s[s.index('{'):])[0]['co']; C = collections.Counter(); N = collections.defaultdict(set)
    for f in sorted(glob.glob(PUB + '/fact/*.js')):
        t = os.path.basename(f)[:-3]; x = open(f, encoding='utf8').read(); a = x.index(']=') + 2; F, e = dec(x[a:]); old = json.dumps(F); T = None; name = P.get(t, ['?'])[0]
        def src():
            nonlocal T
            if T is None:
                z = gzip.open(f'{d}/{t}.txt.gz', 'rt', errors='ignore').read() if os.path.exists(f'{d}/{t}.txt.gz') else ''; q = z.find('\n=== ', 9); T = ((z if q < 0 else z[:q]).split('\n'), (z[q:] if q >= 0 else supcol.old(t)).split('\n'))
            return T
        for B, w in (((F.get('bq') or {}).get('r') or [], 0), (F.get('buy') or [], 1)):
            for b in B:
                g = re.sub(r'^의 ?(?:내용|현황)\]\s*', '', b.get('g') or '')
                if g != (b.get('g') or ''): b['g'] = g; C['④ 찌꺼기'] += 1; N['④'].add(t)
            if not B: continue
            if any(str(b.get('d') or '').endswith('기준') for b in B):   # ⑤ 어느 회사 기준인지는 표 바로 아래의 '주) … 기준'이다. 윗표의 것을 붙인 줄 (코스비전 표에 '아모레퍼시픽 기준')
                L = src()[w]
                for b in B:
                    if not str(b.get('d') or '').endswith('기준'): continue
                    i = next((i for i, l in enumerate(L) if '|' in l and sq(l) == sq(b['q'])), None)
                    while i is not None and i + 1 < len(L) and '|' in L[i + 1]: i += 1
                    m = i is not None and i + 1 < len(L) and re.match(r'\W*주?\W*\d?\)?\s*(?:.*종속 ?회사인 ?)?((?:\(주\)|㈜)?[^|.]{2,24}?) ?기준', L[i + 1])
                    if m and sq(m[1]) not in sq(b['d']): b['d'] = f'{m[1].strip()} 기준'; C['⑤ 어느 회사 기준인지'] += 1; N['⑤'].add(t); dry and print('⑤', t, name, b['i'][:20], b['d'])
            for k, n in sorted(holes(B, src()[w], {supcol.norm(name)}), key=lambda z: -z[0]):
                B.insert(k, n); C['① 빠진 원재료 줄'] += 1; N['①'].add(t); dry and print('①', t, name, 'bq' if not w else 'buy', n['g'], '|', n['i'][:40], n['a'], n['p'], n['s'][:2], '←', n['q'][:100])
        for k in ('now', 'nowf', 'sold'):
            R = (F.get(k) or {}).get('r') or []
            if len(R) < 3: continue
            tx = lambda r: (lambda c: next((i for i, z in enumerate(c) if num(z) is not None), len(c)))(cells(r[6].split(' // ')[0])); n0 = tx(R[0])
            for q, r in enumerate(R[1:], 1):
                G = r[0].split(', '); own = sq(r[6])
                if len(G) > 1 and sq(G[0]) not in own and all(sq(g) in own for g in G[1:]) and tx(r) == n0 >= 3 and tx(next((w for w in R[:q][::-1] if sq(G[0]) in sq(w[6])), r)) > n0 and sq(R[0][0].split(', ')[0]) in sq(R[0][6]): dry and print('②', t, name, k, r[0], '→', ', '.join(G[1:])); r[0] = ', '.join(G[1:]); C['② 남의 묶음 이름'] += 1; N['②'].add(t)
        for r in F.get('make') or []:
            if r.get('u') or not r.get('q') or not (r['out'] or r['cap']): continue
            L9, L5 = src(); u = ''; lab = [z for z in cells(r['q'][0]) if not isn(z)]
            for L in (L5, L9):
                i = next((i for i, l in enumerate(L) if '|' in l and sq(l) == sq(r['q'][0])), None) if L is L5 else next((i for i, l in enumerate(L) if '|' in l and lab and len(lab) > 1 and [z for z in cells(l) if not isn(z)] == lab), None)
                if i is None: continue
                st = i
                while st > 0 and ('|' in L[st - 1] or len(L[st - 1]) <= 12) and i - st < 40: st -= 1
                h = ' '.join(L[j] for j in range(max(0, st - 1), i) if not re.search(r'\d,\d{3}', L[j])); h = '' if re.search('가격|단가|매출|금액', h) else h; m = re.findall(r'(?:생산 ?(?:수량|실적|능력|량)|단위)[^()|]{0,12}\(?\s*[:：]?\s*\(?((?:백만|천|만|억)?\s?(?:PCS|pcs|EA|ea|개|대|톤|TON|MT|M/T|kg|KG|㎡|매|장|병|정|셀|set|SET|켤레|벌|박스|BOX))\)', h)
                if m: u = sq(m[-1]); break
            if u: r['u'] = u; C['③ 단위를 찾은 줄'] += 1; N['③'].add(t); dry and print('③', t, name, r['t'][:40], u)
            # 올해 실적만 적힌 줄
            i = next((i for i, l in enumerate(L9) if '|' in l and len(lab) > 1 and [z for z in cells(l) if not isn(z)] == lab), None)
            if i is not None and not r.get('q3') and not r.get('q9') and not r['cap'] and r['out'].get('2025'):
                v = [num(z) for z in cells(L9[i]) if num(z) is not None]; hd = ' '.join(L9[j] for j in range(max(0, i - 14), i) if not re.search(r'\d,\d{3}', L9[j]))
                if len(v) == 1 and re.search('생산 ?(?:수량|실적|량)', hd) and v[0] != r['out']['2025']: r['q9'] = [None, v[0], '', re.sub(r'\s+', ' ', L9[i])[:300]]; C['③ 올해 실적만 있는 줄'] += 1; dry and print('③q', t, name, r['t'][:40], v)
        if not dry and json.dumps(F) != old: open(f, 'w', encoding='utf8').write(x[:a] + json.dumps(F, ensure_ascii=False, separators=(',', ':')) + x[a + e:])
    print(dict(C), {k: len(v) for k, v in N.items()})
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else '/tmp/qkr/all', '--dry' in sys.argv)
