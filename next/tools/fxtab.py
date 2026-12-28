#!/usr/bin/env python3
"""환율로 난 이익과 손실 표 하나 → tools/fxtab.json. 개요(proopw.py → niw), 질문과 대본(askfit.mjs → ASKFIT.s), 상황 장부가 이것만 읽는다
{종목: {g: {묶음: [순이익에 준 몫 이번 석 달, 1년 전 석 달, [[이름, 이번, 1년 전, 원문 글], …]]}, no: [속을 못 읽은 묶음], all: 1(모든 묶음을 읽음), t: [모두 더한 값]}}  억 원, 이익은 + 손실은 −
뜻: 외환차익, 외환차손, 외화환산이익, 외화환산손실과 이것을 묶어 적은 줄을 모두 더한 것. 이익이라는 이름이 마이너스로 적힌 것(앞 분기 것을 되돌림)도 그대로 더한다. 파생상품, 사채와 차입금 이름이 든 줄은 뺀다
믿는 조건: 손익계산서의 그 묶음(기타손익, 금융손익) 줄마다 주석 표의 합이 이번과 1년 전 모두 맞을 때만. 속을 못 읽은 줄이 크면 그 묶음은 말하지 않는다 (외환차익만 보이고 외환차손이 빠지는 일을 막는다)
python3 fxtab.py <보고서 원문 폴더>"""
import collections, gzip, itertools, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import prioryear as Y
PATH = H + '/fxtab.json'; load = lambda: json.load(open(PATH, encoding='utf8')) if os.path.exists(PATH) else {}
FX = re.compile(r'외환|외화|환율|환차|(?<!전)환산(?:이익|손실|손익)'); OFF = re.compile(r'파생|사채|차입|평가손실충당|해외사업|선도|스왑|위험회피')
SP = re.compile(r'(?m)(?<![가-힣])(?:[가-힣] ){2,}[가-힣](?![가-힣])')   # '외 환 차 익'처럼 벌려 쓴 줄 이름 (한일단조 등)
isfx = lambda n: bool(FX.search(n)) and not OFF.search(n)
CANT = re.compile(r'(?:.*(?:이자수익|이자비용)$)|^(?:이자|지분법|관계기업|공동기업|배당|종속기업|투자부동산|유형자산|무형자산|영업권|파생|기부금|잡|염가|.*손상차손|.*대손|.*(?:처분|매각|평가)(?:이익|손실|손익))')
def tabs(L, O):
    CF = O.cashflow(L)
    return [(q, [r for r in r_ if len(r[2]) == collections.Counter(len(x[2]) for x in r_).most_common(1)[0][0]]) for q, r_ in ((q, O.rows(z)) for q, z in O.blocks(L) if len(z) < 90 and O.nocash(q, z, CF) and re.search('기타|영업외|금융|재무|외환|이자|관계기업|지분법', ' '.join(L[max(0, q - 4):q]) + ' '.join(c[0] + (c[1] if len(c) > 1 else '') for _, c in z))) if 1 < len(r_) < 60 and any(O.ITEM.search(r[1]) for r in r_)]
def only(L, a, b):
    """그 줄이 이자 한 가지뿐인가: 주석의 '이자비용' 줄 하나에 이번과 1년 전 값이 모두 적혀 있음"""
    for l in L:
        if l[:2] != '이자' or '|' not in l: continue
        v = [abs(z) for z in (Y.num(x.strip()) for x in l.split('|')[1:] if x.strip()) if z]
        if any(any(abs(x * u - abs(a)) <= u * 1.01 + 1e-9 for x in v) and any(abs(x * u - abs(b)) <= u * 1.01 + 1e-9 for x in v) for u in (1e-8, 1e-5, 1e-2)): return True
    return False
KIND = lambda n: (lambda m: m and m[1] + m[2])(re.search(r'(외환|외화환산|외화|환산)(?:거래)?(차익|차손|이익|손실|순?손익|차이)', re.sub(r'\s', '', n)))
def kinds(L, O):
    """주석 어디든 0이 아닌 값과 함께 적힌 환율 줄의 갈래 (현금흐름표는 빼고)"""
    CF = O.cashflow(L); out = set()
    for i, l in enumerate(L):
        if '|' not in l or i in CF or not FX.search(l[:60]): continue
        c = [z.strip() for z in l.split('|')]; n = next((z for z in c[:3] if FX.search(z)), '')
        if n and len(n) < 30 and isfx(n) and any(Y.num(z) for z in c[1:] if z): out.add(KIND(n))
    return out - {None}
def one(t, con, B, O):
    IS = O.isrows(t, con); L = t.split('\n'); T_ = None; g, no = {}, []
    for nm, now, was, lines in B['b']:
        if nm in ('법인세', '중단영업', '지분법과 관계기업'): continue
        V = [(n, IS[re.sub(r'\s', '', n)]) for n in lines if re.sub(r'\s', '', n) in IS]
        if not V or len(V) != len(lines) or len(V) > 6: no.append(nm); continue
        sg = next((z for z in itertools.product((1, -1), repeat=len(V)) if all(abs(sum(q * v[1][j] for q, v in zip(z, V)) - (now, was)[j]) <= .05 for j in (0, 1))), None)
        if not sg: no.append(nm); continue
        got, left = [], 0
        for s_, (n, (a, b)) in zip(sg, V):
            if isfx(n): got.append([n, round(s_ * a, 2), round(s_ * b, 2), n]); continue
            if max(abs(a), abs(b)) < .3 or CANT.match(re.sub(r'\s', '', n)): continue
            if T_ is None: T_ = tabs(L, O)
            hit = O.deep(T_, a, b, L)
            if not hit and only(L, a, b): continue
            if not hit or O.wrong(hit, s_, L): left += max(abs(a), abs(b)); continue
            got += [[q[0], round(s_ * q[1], 2), round(s_ * q[2], 2), q[4], *q[5:]] for q in hit if isfx(q[0])]
        fx = max([abs(sum(x[j] for x in got)) for j in (1, 2)], default=0)
        if left > max(1, .05 * fx): no.append(nm); continue   # 속을 모르는 줄이 1억 원이나 환율 몫의 5%보다 작으면 그 안의 환율도 그보다 작다
        if got: g[nm] = [round(sum(x[1] for x in got), 2), round(sum(x[2] for x in got), 2), got]
    if g or not no:      # 보고서에 외환차손이 적혀 있는데 여기서 못 만났으면 우연히 합이 맞은 다른 표를 읽은 것이다 (포스코홀딩스, 오리온)
        side = lambda S: {'+' if re.search('익$', k) and not re.search('손익', k) else '-' if re.search('손$|실$', k) else '=' for k in S if k}
        if side(kinds(L, O)) - side({KIND(x[0]) for z in g.values() for x in z[2]}) - {'='}: no += list(g); g = {}; no = no or ['모름']
    return {'g': g, **({'no': no} if no else {'all': 1, 't': [round(sum(z[0] for z in g.values()), 2), round(sum(z[1] for z in g.values()), 2)]})}
def ledger(c):
    f = (os.environ.get('JBOUT') or H + '/../public/jb') + f'/{c}.js'
    if not os.path.exists(f): return None
    s = open(f, encoding='utf8').read(); i = s.find(']={')
    if i < 0 or '환율' not in s: return None
    return next(([w['cur'], w['prev']] for w in json.JSONDecoder().raw_decode(s[i + 2:])[0].get('where', []) if w.get('of') == 'ni' and w['k'] == '환율' and '합계 맞음' in (w.get('chk') or [])), None)
def main(FL):
    import proopw as O
    b = open(H + '/../public/below.js', encoding='utf8').read(); BL = json.JSONDecoder().raw_decode(b[b.index('{', b.index('=')):])[0]['co']; s = open(H + '/../public/prokr.js', encoding='utf8').read(); P = json.JSONDecoder().raw_decode(s[s.index('{'):])[0]['co']; out = {}; st = collections.Counter()
    for c, B in BL.items():
        f = f'{FL}/{c}.txt.gz'
        if not B.get('b') or c not in P or not os.path.exists(f): continue
        t = SP.sub(lambda m: m[0].replace(' ', ''), gzip.open(f, 'rt', errors='replace').read()); z = one(t, P[c][3] == '연결', B, O); st['회사'] += 1; st['모두 읽음'] += 'all' in z; st['환율이 있는 묶음'] += len(z['g']); st['못 읽은 묶음'] += len(z.get('no', []))
        w = ledger(c)      # 상황 장부가 따로 맞춘 합계와 다르면 둘 다 믿지 않는다
        if w and 'all' in z and any(abs(z['t'][j] - w[j]) > max(1, .02 * abs(w[j])) for j in (0, 1)): z = {'g': {}, 'no': ['장부와 다름']}; st['장부와 다름'] += 1
        out[c] = z
    json.dump(out, open(PATH, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print('환율 표', dict(st)); return out
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else '/tmp/filings-kr')
