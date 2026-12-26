"""가동률 표를 한 번 더 (AI 없음). promake 가 놓친 꼴: '향남공장 | 생산실적 | 생산능력 | 167%'처럼 칸 이름 없이 줄마다 다 적은 표, '천안공장 | 94.4'처럼 이름과 비율뿐인 표.
줄에 적힌 두 숫자를 나눠 가동률이 되거나, 이름과 비율만 있는 줄일 때만 써요 → [{'t','r','a','b','h','q','l'}] a 실적 b 능력 h 시간인가"""
import re
import prochk
n_ = lambda s: re.sub(r'\s+', ' ', s).strip()
RT = re.compile(r'(?:평 ?균 ?|연 ?간 ?)?(?:설 ?비 ?)?가 ?동 ?[률율](?: ?\(.{0,14}\))?$|^조 ?업 ?[률율](?: ?\(.{0,6}\))?$'); PER = re.compile(r'20(\d\d)|제? ?(\d{1,3}) ?기|(?<![가-힣])(당|전) ?(?:기|년)')
STOP = re.compile(r'^(?:합 ?계|소 ?계|총 ?계|계|평 ?균|전 ?체|모 ?두|구 ?분|합 ?산)$'); BAD = re.compile(r'산출|수율|점유|판매|매출|원재료|토지|건물|장부|자산|인원|이용객|객실|투자|임차|수주|목표|불량|임대|면적|빌딩')
def nums(c):
    """'274일x24=6,576시간' → 6576, '14.39' → 14.39"""
    c = c.split('=')[-1]; m = re.fullmatch(r'\s*(?:약 ?)?(\d[\d,]*(?:\.\d+)?) ?([가-힣A-Za-z㎡㎥/·()]{0,8})\s*', c); return (float(m[1].replace(',', '')), m[2]) if m else None
def pct(c): m = re.fullmatch(r'\s*(\d{1,3}(?:\.\d+)?) ?%?\s*(?:\(.*\))?', c); return float(m[1]) if m else None
def read(sec, me='', y=2025):
    sec = re.sub(r'((?:제? ?\d+ ?\(?[당전]*\)? ?기|20\d\d ?(?:년도?|연도)?)[^\n|]{0,8})\n(\([^|\n]{2,22}\))', r'\1 \2', sec); L = prochk.join(sec); O = []; i = 0; ent = ''; seen = set()
    while i < len(L):
        t = n_(L[i])
        if '|' not in L[i]:
            m = re.fullmatch(r'\W*[\[<【(]?\s*((?:주식회사 |㈜|\(주\))?[가-힣A-Za-z0-9&. ]{2,24}(?:㈜|\(주\)|주식회사| ?부문|주요 ?종속 ?회사.{0,6})?)\s*(?:에 관한 사항)?[\]>】)]\W*', t)
            if m and re.search(r'㈜|\(주\)|주식회사|부문$|종속', t): ent = '' if re.sub(r'㈜|\(주\)|주식회사| ', '', m[1]) in (re.sub(r'㈜|\(주\)|주식회사| ', '', me), '지배회사') else m[1].strip()
            i += 1; continue
        a = i
        while i < len(L) and '|' in L[i]: i += 1
        T = [[n_(x) for x in l.split('|')] for l in L[a:i]]; near = ' '.join(L[max(0, a - 3):a]); un = re.search(r'단 ?위 ?[:：]? ?([^)|\]]{1,12})', near[-60:] + ' ' + ' '.join(T[0])); un = n_(un[1]) if un else ''
        T0 = a
        while len(T) > 1 and re.search(r'단 ?위|기준일', ' '.join(T[0])) and not any(pct(x) for x in T[0][1:]): T.pop(0); T0 += 1
        h = 0
        while h < min(4, len(T)) and not (len(T[h]) > 1 and (pct(T[h][-1]) is not None or any(nums(x) and nums(x)[0] not in range(2015, 2027) for x in T[h][1:]))): h += 1
        H = T[:h]; ht = ' '.join(' '.join(r) for r in H); D = T[h:]
        if not D or BAD.search(ht) or len(D) > 60: continue
        k = next((len(r) - 1 - q for r in H for q, x in enumerate(r) if RT.search(x)), None); only = False
        if k is None:
            if h or not re.search(r'가 ?동 ?[률율][^|]{0,30}$', re.sub(r'\(?단 ?위.*', '', near).strip()[-44:]) : 
                if not (h and re.search(r'가 ?동 ?[률율][^|]{0,30}$', re.sub(r'\(?단 ?위.*', '', near).strip()[-44:]) and len(H[-1]) >= 2): continue
            only = True; k = 0
        if only and (un and '%' not in un or not un and not any('%' in x for r in D for x in r[1:]) and re.search(r'실적|능력', near[-50:])): continue   # '천톤', '대'는 가동률이 아니라 양
        P = [x for r in H for x in r if PER.search(x)]
        if P and max([int('20' + PER.search(x)[1]) for x in P if PER.search(x)[1]] or [y]) < y: continue
        if len({PER.search(x)[0] for x in P}) > 1 and not only: continue   # 해가 여럿 나란한 표는 promake 의 일
        prev = []; W = max(len(r) for r in D); rows = []
        for q, r in enumerate(D):
            f = next((z for z, x in enumerate(r) if z and (nums(x) or pct(x) is not None)), None)
            if only and f:
                while f > 1 and r[f - 1] in ('-', '－'): f -= 1
            if not f or STOP.fullmatch(r[f - 1]) or STOP.fullmatch(r[0]) or re.search(r'습니다', ' '.join(r)): continue
            lab = r[:f]
            if len(prev) > len(lab) and len(r) < W: lab = prev[:len(prev) - len(lab)] + lab
            V = r[f:]
            if only:   # 이름 | 올해 | (지난해 …) 비율뿐
                if any(pct(x) is None and x not in ('-', '') for x in V) or not (len(V) == 1 or P and len(V) == len({PER.search(x)[0] for x in P})): rows = []; break
                if len(V) > 1:
                    g = [PER.search(x) for x in P][:len(V)]; b = [int(m[1] or m[2] or 0) for m in g]; j = b.index(max(b)) if any(b) else 0
                else: j = 0
                v = pct(V[j]); A = B = None
            else:
                if len(r) - 1 - k < f: continue
                v = pct(r[len(r) - 1 - k]); N = [nums(x) for x in r[f:len(r) - 1 - k]]; N = [x for x in N if x]; A = B = None
                if v is None: continue
                for p in range(len(N)):
                    for z in range(len(N)):
                        if p != z and N[z][0] and abs(N[p][0] / N[z][0] * 100 - v) < .6 and A is None and abs(p - z) == 1: A, B = N[p], N[z]
                if N and A is None: continue
            if v is None or not 0 < v <= 250: continue
            prev = lab; nm = [x for x in lab if x and x not in ('-', '"') and not re.search(r'\d ?일 ?[*xX×]', x)]
            if not nm or any(re.search(r'합 ?계$|가 ?동 ?[률율]', x) or BAD.search(x) or len(x) > 50 or re.fullmatch(r'[\d.,%]+', x) or STOP.fullmatch(x) for x in nm): continue
            hr = bool(re.search(r'시 ?간', ht + un + (A[1] if A else ''))) and not re.search(r'생산 ?(?:실적|능력|량)', ht); rows.append({'t': ([ent] if ent else []) + nm, 'r': v, 'a': A and A[0], 'b': B and B[0], 'h': hr, 'u': '' if hr else un if re.fullmatch(r'[^,%]{1,8}', un) else '', 'q': n_(L[T0 + h + q])[:300], 'l': T0 + h + q})
        g = [[PER.fullmatch(re.sub(r' ?\(.*\)|년도?$|도$', '', x)) for x in r['t']] for r in rows]; g = [next((m for m in z if m), None) for z in g]
        if any(g):   # 해마다 줄이 따로인 표: 가장 새 해만
            if not all(g): continue
            b = [int(m[1] or m[2] or (2 if m[3] == '당' else 1)) for m in g]; rows = [r for r, z in zip(rows, b) if z == max(b)]
            for r in rows: r['t'] = [x for x in r['t'] if not PER.fullmatch(re.sub(r' ?\(.*\)|년도?$|도$', '', x))] or ['모두']
        K = [tuple(r['t']) for r in rows]
        if rows and len(set(K)) == len(K) and (not only or len(rows) <= 25): O += rows
    D_ = {}; [D_.setdefault(tuple(r['t']), set()).add(r['r']) for r in O]
    return [r for r in O if len(D_[tuple(r['t'])]) == 1 and not (r['l'] in seen or seen.add(r['l']))]   # 이름이 같고 값이 다른 줄은 어느 것인지 몰라요
