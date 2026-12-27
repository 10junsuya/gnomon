#!/usr/bin/env python3
"""3분기보고서의 '사업의 내용'에서 경쟁 회사와 점유율을 읽어요 (AI 없음). 받아 둔 사업보고서 글은 장마다 6,000자쯤에서 잘려 있어, 뒤쪽에 있는 점유율 표가 빠진 회사가 많았어요.
쓰기: python3 procomp3.py <보고서 폴더> <deal.json.gz> <cust.json.gz> <나갈 파일.json.gz> [chsay.json.gz]     분기보고서는 FILINGS 에서 읽어요
읽는 법은 procomp.py 의 것을 그대로 쓰고, 표를 먼저 바로 펴요 (fix): 머리 아래 한 줄로 내려간 연도, 여러 줄에 걸친 회사 이름, 짧은 줄의 빈 끝칸. 그래도 못 읽은 표는 이름과 합계 100%로 확인해요 (full)
나가는 꼴은 comp 와 같고 no(접수번호)가 붙어요. 사업보고서에서 점유율을 읽은 회사에는 profact.py 가 쓰지 않아요"""
import collections, gzip, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prochk, procomp
from procomp import SHR, ETC, SUM, ME, EMP, num, who_is, source, n_, YR
from procust import Known, clean, norm
from proshare import yearfill
from custsay import HOLD
FI = os.environ.get('FILINGS', '/tmp/filings-kr')
YC = re.compile(r"(?:제? ?\d{1,2} ?\(?(?:당|전|전전)?\)? ?기 ?(?:\d ?분기|반기)?|(?:20)?\d\d ?년(?:도|말)? ?(?:\d{1,2} ?월(?:말)?|[1-4] ?분기|[1-4]Q|상반기|당 ?분기|현재)?(?: ?누적| ?말)?|20\d\d(?:\.\d{1,2})?\.?|(?:20)?\d\d[.\-']? ?[1-4]Q|당 ?분기|전기|전전기)(?: ?\([^)]{1,14}\))?")
yc = lambda s: bool(YC.fullmatch(s.strip()))
SC = lambda c: bool(SHR.search(re.sub(r'\s', '', c))) and not re.search('출 ?처|자 ?료', c)
def fix(T):
    """표 하나(줄 목록)를 바로 펴요"""
    R = [[c.strip() for c in l.split('|')] for l in T]
    if len(R) < 3: return T
    for r in R[:3]: r[:] = ['자료출처' if SHR.search(re.sub(r'\s', '', c)) and not SC(c) else c for c in r]
    k = next((i for i in range(min(3, len(R) - 1)) if any(SC(c) for c in R[i])), None)
    if k is not None:   # '제품 | 시장점유율 | 출처' 아래에 '2025년 | 2024년 | 2023년'
        j = next(i for i, c in enumerate(R[k]) if SC(c)); s = R[k + 1]
        if len(s) >= 2 and all(yc(c) for c in s) and sum(SC(c) for c in R[k]) == 1: R[k:k + 2] = [R[k][:j] + ['시장점유율 ' + c for c in s] + R[k][j + 1:]]
    W = len(R[1]) if len(R) > 1 else 0; h = R[0]
    if len(R) > 4 and len(R[1]) == W and W >= 3 and yc(R[1][1]) and all(len(r) == W and yc(r[1]) or len(r) == W - 1 and yc(r[0]) or len(r) == W + 1 for r in R[1:]):   # 회사 이름이 여러 해에 걸친 표: 이름을 채우고 가장 새 해만
        cur = ''; O = []
        for r in R[1:]:
            if yc(r[0]): O.append([cur] + r)
            else: cur = r[0] if len(r) == W else r[0] + ' ' + r[1]; O.append([cur] + r[len(r) - W + 1:])
        ys = [r[1] for r in O]; top = max(ys, key=lambda s: ([int(x) for x in re.findall(r'\d+', s)] + [0, 0])[:2]); R = [[h[0], '기준'] + (h[-(W - 2):])] + [r for r in O if r[1] == top]; return [' | '.join(r) for r in R]
    h = R[0]; V = [i for i, c in enumerate(h) if SHR.search(c) or yc(c)]
    if V and len(h) >= 3:
        pv = None
        for r in R[1:]:   # 짧은 줄: 숫자가 점유율 칸에 꼭 맞는 자리를 찾아, 왼쪽은 윗줄 이름으로, 오른쪽은 빈칸으로 채워요
            if len(r) < len(h):
                for o in range(len(h) - len(r) + 1):
                    c = [i - o for i in V]
                    if min(c) < 1 or max(c) >= len(r) or not all(num(r[i]) is not None or EMP(r[i]) for i in c) or not any(num(r[i]) is not None for i in c) or num(r[min(c) - 1]) is not None and len(V) == max(V) - min(V) + 1: continue
                    if o and not pv: break
                    r[:] = (pv[:o] if o else []) + r + [''] * (len(h) - len(r) - o); break
            if len(r) == len(h): pv = list(r)
    return [' | '.join(r) for r in R]
def full(T, pre, post, K, me):
    """회사 이름이 줄마다 있고 우리 회사가 있으며, 더해서 100%가 되는 점유율 표. 모르는 회사 이름이라도 합계가 맞으면 믿어요"""
    R = [[c.strip() for c in l.split('|')] for l in T]; near = ' '.join(pre[-3:])
    if len(R) < 3 or not SHR.search(' '.join(R[0] + [r[0] for r in R]) + near[-200:]) or re.search(r'매출 ?비중|판매 ?비중|지분|수출 ?비중', ' '.join(R[0]) + near[-60:]): return []
    h = R[0]; W = len(h); B = [r for r in R[1:] if len(r) == W]; z9 = [r for r in B if re.fullmatch(r'(?:시장 ?)?점유[율률](?: ?\(%\))?|M/?S', r[0])]
    if W >= 3 and all(yc(c) for c in h[1:]) and len(z9) == 1 and all(num(c) is not None or EMP(c) for c in z9[0][1:]) and '%' in ' '.join(z9[0]) + near[-60:]:   # '구분 | 2025년 | 2024년' 아래 '점유율 | 35% | 34%'
        w, q = source(pre[-1:] + post[:4]); t9 = next((x for x in reversed(pre[-3:]) if not re.search('단 ?위', x)), '')[-90:]
        if '시장' in z9[0][0]: t9 = '시장점유율. ' + t9
        elif not SHR.search(t9): t9 = next((re.search(r'.{0,60}점유[율률].{0,30}', x)[0] for x in post[:2] if SHR.search(x)), t9)
        return [{'k': 'own', 't': t9, 'y': h[1:7], 'r': [['me', '', '', [num(c) for c in z9[0][1:7]], ' | '.join(z9[0])[:200]]], 'who': w, 'src': q, 'ok': 0, 'me': True}]
    if W < 2 or len(B) < 3 or len(B) < len(R) - 2: return []
    mi = [i for i, r in enumerate(B) if who_is(r[0], K, me) == 'me']; V = [i for i in range(1, W) if all(num(r[i]) is not None or EMP(r[i]) for r in B) and (SHR.search(h[i]) or yc(h[i]) or re.search('%|비율', h[i])) and not re.search(r'증감|순위', h[i])]
    if len(mi) != 1 or not V: return []
    P = [r for r in B if not SUM.match(re.sub(r'\s', '', r[0]))]; s = sum(num(r[V[0]]) or 0 for r in P)
    if not 98.5 <= s <= 101.5 or len(P) < 3 or any(len(r[0]) > 34 or not re.search('[가-힣A-Za-z]', r[0]) for r in P): return []
    w, q = source(pre[-1:] + post[:4]); sp = lambda c: re.sub(r'(?<=[가-힣]) (?=[가-힣](?: |$))', '', c) if re.fullmatch(r'(?:[가-힣] )+[가-힣]', c) else c
    tab = [['me' if who_is(r[0], K, me) == 'me' else 'etc' if ETC.match(r[0]) or re.search('^기 ?타|업체$|^수입|개사', r[0]) else '', clean(sp(r[0])) or r[0], '', [num(r[i]) for i in V][:6], ' | '.join(r)[:200]] for r in P]
    return [{'k': 'share', 't': (pre[-1] if pre else '')[-90:], 'y': [h[i] for i in V][:6], 'r': tab, 'who': w, 'src': q, 'ok': 1, 'me': True}]
def read(text, K, me, cust=frozenset()):
    L = prochk.join(text) if False else [n_(l) for l in text.split('\n')]; O = []; i = 0; out = []; pre = []
    # 칸 안에서 줄이 바뀐 머리: '국제여객' 다음 줄에 '수송점유율 | 국제화물'
    M = []
    for l in L:
        if M and '|' in l and '|' in M[-1] and SHR.match(re.sub(r'^수송 ?', '', l)) and not re.search(r'\d', M[-1]): M[-1] += ' ' + l
        elif M and '|' in M[-1] and '|' not in l and re.fullmatch(r'(?:수송 ?|시장 ?)?점유[율률]', l): M[-1] += ' ' + l
        elif M and '|' not in l and re.fullmatch(r'\(.{3,28}(?:기준|단위.{0,8})\)', l) and '|' not in M[-1] and SHR.search(M[-1]) and len(M[-1]) < 60: M[-1] += ' ' + l   # '(2) 시장점유율' 아래 '(최근 3사업연도 기준)'
        else: M.append(l)
    while i < len(M):
        if '|' not in M[i]: O.append(M[i]); pre.append(M[i]); i += 1; continue
        j = i
        while j < len(M) and '|' in M[j]: j += 1
        a = i
        while a < j - 2 and re.search(r'단 ?위|기준일', M[a]) and not re.search(r'\d,\d{3}|\d\.\d', M[a]):
                u9 = M[a].replace('|', ' ').strip(); a += 1
                if O and SHR.search(O[-1]) and len(O[-1]) < 60: O[-1] += ' ' + u9; pre[-1:] = [O[-1]]
                else: O.append(u9); pre.append(u9)   # '| (단위: %)' 줄은 표가 아니에요
        i = a; T = fix(M[i:j]); x = full(T, pre, M[j:j + 4], K, me)
        P9 = [[c.strip() for c in l.split('|')] for l in T]
        n9 = re.split(r'(?<=다\.)', M[j])[0] if j < len(M) else ''   # 표 아래 첫 문장만
        if not x and j < len(M) and re.match(r'\W{0,4}(?:상기 ?|위 ?)?시장 ?점유[율률]은', M[j]) and len(P9) > 1 and len(P9[0]) > 2 and all(yc(c) for c in P9[0][1:]) and all(len(r) == len(P9[0]) and all(EMP(c) or c.endswith('%') and (num(c) or 0) <= 100 for c in r[1:]) for r in P9[1:]):   # 삼성전자: 표 아래에 '※ 시장점유율은 외부조사기관인 …'
            w9, q9 = source(M[j:j + 1]); x = [{'k': 'own', 't': n9[:90], 'y': P9[0][1:7], 'r': [['me', r[0], '', [num(c) for c in r[1:7]], ' | '.join(r)[:200] + ' | ' + n9[:150]] for r in P9[1:]], 'who': 'org' if re.search('외부 ?조사 ?기관|출 ?처', n9) else 'own' if '당사' in n9 else w9, 'src': n9[:160], 'ok': 0, 'me': True, 'pp': 1}]   # 조사 기관이 줄마다 달라서 그 말을 줄의 원문에 같이 둬요
            if out and out[-1].get('pp') and out[-1]['y'] == x[0]['y'] and out[-1]['who'] == x[0]['who']: out[-1]['r'] += x[0]['r']; out[-1]['src'] = ''; out[-1]['t'] = '시장점유율 표'; x = []; O.append(''); i = j; continue
        if x: out += x; O.append('')   # 합계가 100%로 맞은 표는 다시 읽지 않아요
        else: O += T
        i = j
    for z in procomp.read('\n'.join(O), K, me, cust): z.pop('l', 0); out.append(z)
    for z in out:
        z.pop('pp', 0)
        if z.get('who') == 'calc' and re.search(r'IDC|Omdia|TrendForce|DRAMeXchange|Gartner|SNE|IHS|TechInsights|Prismark|Clarkson', z.get('src') or ''): z['who'] = 'org'
        for t in z.get('r', []): t[4] = re.sub(r'(?: \|)+ *$', '', t[4])
        z['y'] = [re.sub(r'^시장점유율 ', '', y) for y in z.get('y', [])]
        if 'r' in z: z['r'] = [t for t in z['r'] if any(v is not None for v in t[3])]
        while len(z['y']) > 1 and z.get('r') and all(len(t[3]) < len(z['y']) or t[3][-1] is None for t in z['r']) and re.search('출 ?처|비 ?고|자 ?료', z['y'][-1]): z['y'].pop(); [t[3].pop() for t in z['r'] if len(t[3]) > len(z['y'])]
    return out
def part2(t):
    """첫 보고서의 'II. 사업의 내용' 가운데 1, 2, 4, 7장"""
    e = t.find('\n=== ', 5); t = t[:e] if e > 0 else t; a = re.search(r'^## II+\. ?사업의 내용', t, re.M); b = re.search(r'^## III\.', t, re.M)
    if not a: return ''
    s = t[a.end():b.start() if b and b.start() > a.end() else a.end() + 200000]; P = re.split(r'^## ', s, flags=re.M); return '\n'.join(p.split('\n', 1)[1] for p in P if '\n' in p and re.match(r'[1247]\.', p) or '금융' in p[:30] and '\n' in p)
NY = lambda s: (lambda m: int(m[-1]) if m else None)(re.findall(r'20(\d\d)', s))
def keep(c, me, R, subs, K):
    """화면에 '이 회사'라고 적어도 되는 것만. 해가 오래된 표, 순위를 비중으로 읽은 것, 우리 회사도 자회사도 없는 표는 빼요"""
    out = []; hold = bool(HOLD.search(me)); pre = norm(me)[:2]
    for z in R:
        q = z.get('z', '')
        if z['k'] == 'say':
            z['n'] = [n for n in z['n'] if not re.search(r'^(?:생산|없으나|자사.*|당사.*|현재)$|therapy', n)]
            if z.get('pr') or not z['n'] or not re.search(r'경쟁 ?(?:업체|사|회사|기업|자)|경쟁 ?제품', q): continue
        elif z['k'] == 'me':
            if hold or re.search(r'파트너사|매출처|고객사 내|미만', q) or z['v'] == 100: continue
        else:
            ys = [y for y in map(NY, z['y']) if y]
            if ys and max(ys) < 23 or any(re.search(r'\d ?%', y) or len(y) > 34 for y in z['y']) or not ys and re.search(r'20(?:0\d|1\d|2[0-2])년', z['t']) and not re.search(r'202[3-6]', z['t']): continue
            v = [t[3][0] for t in z['r'] if t[3]]
            if len(v) > 2 and None not in v and v == sorted(v) and all(x == int(x) and x <= 12 for x in v) and [b - a for a, b in zip(v, v[1:])].count(1) == len(v) - 1: continue   # 순위
            if z['k'] == 'own':   # 우리 제품이 아니라 회사 이름이 줄마다 있는 표
                F = [t for t in z['r'] if re.match(r'당사|당행|자사', t[1]) or norm(t[1].split(' > ')[-1]) != norm(me) and (K.why(t[1].split(' > ')[-1])[:2] in ('co', 'la', 'de') or re.search(r'계열(?:사)?(?: ?\(.*)?$|㈜|\(주\)|축협|약품$|\((?:中|日|美|韓)\)|그룹', t[1]))]; U = [t for t in z['r'] if re.match(r'당사|당행|자사', t[1]) or '(당사)' in t[1] or norm(t[1]) == norm(me)]
                if any(t[3][0] == 100 for t in z['r']) or len({re.sub(r'[\d\s년분기()~.\-\'’제월말누적당전%]|점유[율률]|시장|MS|M/S|매출액?', '', y) for y in z['y']}) > 1: continue   # 칸마다 다른 회사인 표
                if re.search(r'생산 ?실적|출하 ?실적|수급|판매 ?실적|수출입', z['t']) or not re.search(r'(?:당사|회사|자사|주요 ?제품|㈜|\(주\)).{0,60}점유|시장 ?점유[율률]', z['t'] + ' ' + ' '.join(z['y'])) or any(re.search(r'(?:^| > )(?:[A-Z] ?사|중국|미국|유럽|일본|호주|칠레)$|^\d\. |^\d,\d{3}|.{60}', t[1]) for t in z['r']): continue
                if U and (len(z['r']) > max(2, len(U)) or len(F) + len(U) == len(z['r']) > 1) and not any(' > ' in t[1] for t in U):
                    z['k'] = 'share'
                    for t in z['r']: t[0] = 'me' if t in U else 'etc' if ETC.match(t[1]) else ''
                elif F and len(z['r']) > 1 or len(F) == len(z['r']) == 1 and not U and norm(t0 := F[0][1].split(' > ')[-1])[:2] != pre and norm(t0) not in subs: continue
            z['r'] = [t for t in z['r'] if any(t[3]) and not re.search(r'총 ?계$|합 ?계$|^(?:타사|경쟁사|지상파)', t[1])]
            if z['k'] == 'share':
                if not any(t[0] == 'me' for t in z['r']):
                    S = [t for t in z['r'] if not t[0] and (norm(t[1]) in subs or norm(t[1])[:2] == pre)]
                    if not S or not SHR.search(z['t'] + ' '.join(z['y']) + ' '.join(t[4] for t in z['r'])) or re.search(r'매출액 현황|수주잔고', z['t']): continue
                if len(z['r']) < 2: continue
            else:
                for t in z['r']: t[1] = re.sub(r'^점 ?유 ?율$', '', t[1])
                z['r'] = [t for t in z['r'] if t[1] or not hold and re.search(r'당사|회사|㈜|\(주\)|점유[율률] ?(?:추이|현황|등)?\W*$', z['t'])]
                if not z['r']: continue
        out.append(z)
    if sum(z['k'] == 'own' and any(not t[1] for t in z['r']) for z in out) > 1: out = [z for z in out if z['k'] != 'own' or all(t[1] for t in z['r'])]   # 어느 시장인지 적지 않은 점유율이 둘 넘게 있으면 가릴 수 없어요
    if any(z['k'] == 'share' for z in out): out = [z for z in out if z['k'] != 'own']
    return out
def main(src, deals, cu, dst, ch=None):
    CS = json.load(gzip.open(ch)) if ch else {}
    K = Known(src, deals); C = json.load(gzip.open(cu))['cust']; O = {}; n = collections.Counter(); HP = {}; hp = os.path.join(os.path.dirname(os.path.abspath(__file__)), '점유율-손.json')
    if os.path.exists(hp): HP = json.load(open(hp, encoding='utf-8')).get('+', {})
    for f in sorted(os.listdir(FI)):
        c = f[:6]; p = os.path.join(src, c + '.json.gz')
        if not f.endswith('.txt.gz') or not os.path.exists(p): continue
        t = gzip.open(os.path.join(FI, f), 'rt', encoding='utf-8').read(); m = re.search(r'rcpNo=(\d{14})', t[:400])
        if not m or '보고서 (2026.09)' not in t[:200]: continue
        me = json.load(gzip.open(p, 'rt', encoding='utf-8'))['name']; R = [z for z in read(part2(t), K, me, {norm(e['n']) for e in C.get(c, {}).values()}) if z['k'] in ('share', 'own', 'say', 'me')]
        yearfill(R, part2(t)); R = keep(c, me, R, {norm(x) for x in (CS.get(c) or {}).get('subs') or []}, K) if R else R
        for h in HP.get(c, []):   # 규칙으로 못 읽는 꼴은 원문을 보고 적어 뒀어요. 그 줄이 이번 보고서에 그대로 있을 때만
            if all(re.sub(r'\s', '', q) in re.sub(r'\s', '', t) for q in ([p for r in h['r'] for p in r[2].split(' // ')] if 'r' in h else [h['q']])):
                R.append({'k': 'own', 't': h['mk'], 'y': h['y'], 'r': [['me', a, '', v, q] for a, v, q in h['r']], 'who': h['who'], 'src': h['src'], 'ok': 0, 'me': True, 'mk': h['mk']} if 'r' in h else {'k': 'me', 'z': h['q'], 'v': float(h['v']), 'who': h['who'], 'src': h['src'], 'mk': h['mk'], 'vs': h['vs']})
        if R: O[c] = {'no': m[1], 'c': R, 'a': len(t)}
    W = collections.defaultdict(list)   # 자회사 보고서와 똑같은 글: 어미 회사 쪽의 '당사'는 자회사예요
    for c, v in O.items():
        for z in v['c']:
            if z['k'] in ('me', 'own'): W[z['k'], re.sub(r'\s', '', z.get('z') or z['r'][0][4])[:120]].append(c)
    for c in list(O):
        v = O[c]; v['c'] = [z for z in v['c'] if z['k'] not in ('me', 'own') or max((x for x in set(W[z['k'], re.sub(r'\s', '', z.get('z') or z['r'][0][4])[:120]])), key=lambda x: O[x]['a'], default=c) != c or len(set(W[z['k'], re.sub(r'\s', '', z.get('z') or z['r'][0][4])[:120]])) == 1]
    for c in list(O):
        if not O[c]['c']: del O[c]; continue
        O[c].pop('a'); n['회사'] += 1
        for k in {z['k'] for z in O[c]['c']}: n[k] += 1
    json.dump(O, gzip.open(dst, 'wt', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); print(dict(n))
if __name__ == '__main__': main(*sys.argv[1:6])
