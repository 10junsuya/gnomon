#!/usr/bin/env python3
"""자기자본의 20%를 넘는 지분 한 덩어리(연결에 안 드는 회사): 3분기보고서 주석의 지분 표에서 → src/stake.json. 개요와 질문이 읽는다(src/stake.js)
{종목: {no: 접수번호, L: [[이름, 지분율 %, 9월 말 장부 값(억), 자기자본의 %, 지난 결산 말 값(억) 또는 0, 'kin' 지분법 | 'fv' 금융자산]]}} 큰 것부터 둘까지
증명: 연결 회사는 연결 주석만. 머리글에 지분율과 장부금액(공정가치)이 있는 9월 말 표에서, 줄에 지분율이 있고, 그 값이 (① 표의 합계와 맞게 더해지거나 ② 같은 이름과 같은 값이 보고서의 다른 표에도 있을 때)만. 못 읽으면 아무 말도 하지 않는다
python3 -B tools/stake.py <보고서 폴더>    시험: --test"""
import collections, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import once9 as O, debttab as T
SKIP = re.compile('은행|증권|보험|카드|저축'); sq = lambda s: re.sub(r'\s+', '', s or '')
clean = lambda s: re.sub(r'\s+', ' ', re.sub(r'\(\*[^)]*\)|\(주\s?\d[^)]*\)|\[\*?\d+\]|\*\d*|\(\d\)', '', s)).strip(' .,')
key = lambda s: re.sub(r'[^가-힣A-Za-z0-9]', '', re.sub(r'㈜|\(주\)|\(유\)|주식회사|유한회사', '', clean(s))).lower()
GEN = re.compile(r'^(?:합\s*계|소\s*계|총\s*계|계|기타.*|.*(?:지분증권|채무증권|비상장주식|상장주식|수익증권|출자금|회원권|채권|예금|국공채|국채|펀드등|시장성.*|관계기업.*|공동기업.*|종속기업.*|.*우선주.*|투자주식|합계|소계|금액|주식|기업|법인))$')
OLD = re.compile(r'전기말|전\s*기|전년말|2025|직전'); NEW = re.compile(r'당분기말|당\s*3?\s*분기|당기말|2026')
UN = re.compile(r'단위[^)\n|]{0,30}?(백만|천|억)?\s?원'); PCT = re.compile(r'지분율|소유지분|소유비율|지분비율'); AMT = re.compile(r'장부금액|장부가액|장부가|^기말|기말금액|당분기말|당3분기말|공정가치|평가금액|순공정'); BADH = re.compile('자산총|부채총|총자산|총부채|매출액|당기순|총포괄|담보|채무자|보증|약정|민감도|변동에따른|유리한|주주명|할인율|요약|한도|유동자산|자산.{0,14}부채.{0,20}(?:매출|수익|자본)|이자율|이율|차입|대출|만기|금융기관|상환')
def tables(x, con):
    """[(머리글 줄들, 앞 글, 단위, [[칸…]…], 절 제목)] 연결 회사는 연결 주석만"""
    out, h, on, u, T, HD, pre = [], '', False, None, [], [], ''
    def flush():
        nonlocal T, HD
        if T and HD and on and u: out.append((HD, pre, u, T, h))
        T, HD = [], []
    for l in x.split('\n'):
        if l.startswith('## '):
            flush(); h = l; pre = ''; m = '재무제표' in l and '주석' in l or re.search(r'\((?:연결|별도)\)|주석', l); on = bool(m) and (('연결' in l) == bool(con)) if m else on if not re.match(r'## (?:[IVX]+\.|[4-9]\. (?!재무))', l) and '연결' not in l and '별도' not in l else (('연결' in l) == bool(con) and not re.search('손익계산서|재무상태표|현금흐름|자본변동', l)); continue
        if (m := UN.search(l)): flush() if T else 0; u = O.U[(m[1] or '') + '원']
        if ' | ' not in l: flush(); pre = (pre + ' ' + l)[-200:]; continue
        c = [z.strip() for z in l.strip().rstrip('|').split(' | ')]; big = [z for z in c if (v := O.num(z)) is not None and z.strip() not in ('', '-') and (abs(v) >= 1000 or re.search(r'\d', z))]
        if not big or re.search(r'지분율|장부금액|구\s*분|회사명|기업명', l) and len(big) < 2:
            if T: flush()
            HD = (HD + [c])[-4:]; continue
        T.append(c)
    flush(); return out
B0 = collections.defaultdict(set)   # 이동표의 '기초' 값: 9월 말 값이 아니다
def rows(x, con):
    """[(이름, 지분율 또는 None, 값(억), 지난 것인가, 표의 합과 맞나, 갈래)]"""
    out, when = [], 0; B0.clear()
    for HD, pre, u, T, h in tables(x, con):
        hs = sq(' '.join(' '.join(c) for c in HD)); z = pre[-140:] + ' ' + ' '.join(' '.join(c) for c in HD[:1])
        if BADH.search(hs) or not AMT.search(hs) and not re.search('기말', hs): continue
        a, b = [m.end() for m in NEW.finditer(z)], [m.end() for m in OLD.finditer(z)]; both = bool(NEW.search(hs)) and bool(OLD.search(hs))
        if a or b: when = 0 if both else 1 if b and (not a or b[-1] > a[-1]) else 0
        if re.search('종속(?:기업|회사)', z + hs) and not re.search('관계|공동|금융자산|공정가치', z + hs): continue
        kind = 'kin' if re.search('관계기업|공동기업|지분법|관계회사', z + h + hs) else 'fv'; last = HD[-1]; val = []
        for c in T:
            v = [O.num(q) if q not in ('', '-') else (0. if q == '-' else None) for q in c]; first = next((i for i, q in enumerate(v) if q is not None), len(c)); names = [q for q in c[:first] if re.search('[가-힣A-Za-z]{2}', q)]
            if not names: continue
            lab = {}; n = len(c)   # 마지막 머리글 줄을 오른쪽에 맞춘다
            for i in range(n):
                j = i - (n - len(last)); lab[i] = sq(last[j]) if 0 <= j < len(last) else ''
            P = [i for i in range(n) if PCT.search(lab[i]) and v[i] is not None and 0 < v[i] <= 100]; A = [i for i in range(n) if AMT.search(lab[i]) and not PCT.search(lab[i]) and v[i] is not None and not re.search('취득원가|기초', lab[i])]
            for i in range(n):
                if v[i] and re.search('^기초|기초금액|기초장부', lab[i]): B0[key(names[-1])].add(round(v[i] * u, 1)); B0[key(names[0])].add(round(v[i] * u, 1))
            if not A: continue
            BK = [i for i in A if re.search('장부|기말', lab[i])] or A; twin = len(BK) >= 2 and lab[BK[0]] == lab[BK[-1]] or any('전기' in lab[i] for i in BK)
            i1 = BK[0]; i0 = BK[-1] if twin and len(BK) > 1 else None
            nm_ = names[0] if len(names) == 1 or not GEN.search(clean(names[0])) and len(key(names[0])) > 1 and not re.search(r'기업$|투자$|상장$|금융자산', names[0]) else names[1]
            pl = [i for i in range(i1) if v[i] is not None and 0 < v[i] <= 100 and (PCT.search(hs) and ('.' in c[i] or '%' in c[i]) or PCT.search(lab[i])) and v[i] not in (12.31, 3.31, 6.3, 9.3, 12, 3, 6, 9)]; val.append((clean(nm_), v[pl[0]] if pl else v[P[0]] if P else None, v[i1] * u, v[i0] * u if i0 is not None and both else None, c[i1]))
        tot = [r[2] for r in val if re.search(r'^(?:합\s*계|총\s*계|계)$', r[0])]; s_ = sum(r[2] for r in val if not re.search(r'(?:합|총|소)\s*계|^계$', r[0])); fit = bool(tot) and len(val) > 2 and abs(s_ - tot[-1]) <= max(.05, abs(tot[-1]) * 1e-3)
        for n, p, a1, a0, tx in val:
            if not n or GEN.search(n) or a1 <= 0: continue
            out.append((n, p, a1, when, fit or tx, kind))
            if a0: out.append((n, p, a0, 1, fit, kind))
    return out
def one(x, con, eq, assets):
    LN = [l for l in x.split('\n') if ' | ' in l]; A = rows(x, con); now = collections.defaultdict(list); was = collections.defaultdict(list)
    for n, p, a, w, f, k in A: (was if w else now)[key(n)].append((n, p, a, f, k))
    out = []
    for q in set(now) | set(was):   # 앞 글만으로 때를 모를 때: 지분율 표의 큰 값 가운데 이동표의 기초가 아닌 것이 하나뿐이고, 다른 값은 기초로 적혀 있으면 그것이 9월 말 (농심홀딩스의 농심)
        Z = now.get(q, []) + was.get(q, []); G = {round(z[2], 1) for z in Z if z[2] >= .2 * eq}; V = {round(z[2], 1) for z in Z if z[1] is not None and z[2] >= .2 * eq} - B0[q]
        if len(G) > 1 and len(V) == 1 and G - V and any(any(abs(g - b) < .11 for b in B0[q]) for g in G - V): w = next(iter(V)); now[q] = [z for z in Z if round(z[2], 1) == w]; was[q] = [z for z in Z if round(z[2], 1) in B0[q]]
    for q, L in now.items():
        c = collections.Counter(round(z[2], 1) for z in L); ok = [z for z in L if z[3] is True or c[round(z[2], 1)] > 1 or len({l for l in LN if z[3] in l and q in key(l)[:80]}) > 1]
        ok = [z for z in ok if .2 * eq <= round(z[2], 1) <= assets * 1.001]
        if not q or not ok: continue
        a = max({round(z[2], 1) for z in ok}, key=lambda v: (c[v], -v))
        if len({v for v in c if v > .2 * eq and abs(v / a - 1) > .02}) and c[a] < 2: continue   # 같은 이름에 다른 큰 값이 있으면 어느 것인지 모른다
        z = next((z for z in L if round(z[2], 1) == a and z[1] is not None), None)
        if not z: continue
        if not .2 * eq <= a <= assets * 1.001 or z[1] > 50.5 and z[4] == 'fv': continue
        o = collections.Counter(round(y[2], 1) for y in was.get(q, [])).most_common(1); o = o[0][0] if o and abs(o[0][0] - a) > .05 else 0; o = o if a / 5 < o < a * 5 else 0
        out.append([re.sub(r'^㈜|㈜$', '', z[0]).strip(), z[1], a, round(a / eq * 100, 1), o, z[4]])
    return sorted(out, key=lambda r: -r[2])[:2]
def test():
    x = '## 3. 연결재무제표 주석\n당분기말 (단위 : 원)\n구분 | 주식수 | 지분율 | 취득원가 | 공정가치 | 장부금액\n두나무㈜ | 2,510,282 | 7.20 | 5,544,372,207 | 872,614,187,712 | 872,614,187,712\n가나다 | 10 | 1.00 | 1,000,000,000 | 1,000,000,000 | 1,000,000,000\n합계 | | | 6,544,372,207 | 873,614,187,712 | 873,614,187,712\n전기말 (단위 : 원)\n구분 | 주식수 | 지분율 | 취득원가 | 공정가치 | 장부금액\n두나무㈜ | 2,510,282 | 7.20 | 5,544,372,207 | 791,800,679,286 | 791,800,679,286\n합계 | | | 5,544,372,207 | 791,800,679,286 | 791,800,679,286\n'
    z = one(x, 1, 8486, 9500); ok = z == [['두나무', 7.2, 8726.1, 102.8, 7918.0, 'fv']]; print('시험', '통과' if ok else f'떨어짐 {z}'); return ok
def main(d):
    s = open(H + '/../public/prokr.js', encoding='utf8').read(); P = json.JSONDecoder().raw_decode(s[s.index('{'):])[0]; K = P['cols']; i3 = P['Q'].index('2026Q3'); out = {}
    for t, v in P['co'].items():
        f = f'{d}/{t}.txt.gz'; r = v[7][i3 - v[6]] if v[7] and 0 <= i3 - v[6] < len(v[7]) else None
        if not r or not os.path.exists(f) or SKIP.search(v[2]): continue
        eq, a = r[K.index('eq')], r[K.index('assets')]
        if not eq or eq <= 0 or not a: continue
        h, b = T.body(gzip.open(f, 'rt', errors='replace').read()); L = one(b, 1 if v[3] == '연결' else 0, eq, a); n = re.search(r'rcpNo=(\d{14})', h)
        if L: out[t] = dict(no=n[1] if n else '', L=L)
    json.dump(out, open(H + '/../src/stake.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print('자기자본의 20%를 넘는 지분', len(out), '곳')
if __name__ == '__main__': sys.exit(not test()) if '--test' in sys.argv else main(sys.argv[1])
