#!/usr/bin/env python3
"""공시가 고쳐지며 지금은 달라진 일 → src/live.json 의 over 에 더한다 (live.py, cbleft.py, nowbig.py 뒤에). 개요, 오늘, 공시, 질문, 대본, 재무가 live.js 의 overOf 로 같이 읽는다. AI 없음
over 의 새 갈래 [갈래, 날, 그 공시의 접수번호, 까닭, 앞서 적힌 금액(원)]:
  held 법원이 처분을 멈춰 둠(영업정지, 입찰 제한, 과징금)   void 처분이 취소로 확정돼 없어짐   rid 과징금을 취소하는 판결이 남(상대가 다시 다투거나 다시 매길 수 있음)
  clr 갚거나 면제받아 보증·담보가 풀림   safe 중대재해가 아니라는 조사 결과   gone 낸 쪽이 신청을 거둬들임
cvt 에는 9월 말 뒤에 주식으로 바꿔 달라는 청구가 있었던 사채 {접수번호: [날, 그 공시]} (얼마인지는 제목에 없음), lq 에는 남은 액면을 읽은 날
left 에는 9월 말 뒤의 전환가액 조정 공시에 적힌 '아직 안 바꾼 사채'의 액면을 넣는다
python3 -B tools/evnow.py <공시 폴더(events-kr 와 events-doc-kr 가 있는 곳)>   시험: python3 -B tools/evnow.py --test"""
import collections, glob, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import proevx as V
sq = lambda t: re.sub(r'\s+', '', t or ''); P = H + '/../src/live.json'
HO = lambda t: (re.search(r'제?\s?(\d{1,3})\s?(?:회|차)', t or '') or [0, ''])[1]
def reason(x):
    """정정표에 적힌 까닭만. 본문의 '집행정지를 신청할 예정' 같은 말은 안 본다"""
    top = re.split(r'\n## 주요사항보고서', x)[0].split('\n')[:80]; w = [' '.join(dict.fromkeys(l.split(' | ')[1:])) for l in top if re.match(r'\W*\d*\.?\s*정정 ?사유', l)]
    h = next((k for k, l in enumerate(top) if re.match(r'항목\|정정사유\|정정전', sq(l))), None)
    if h is not None: w += list(dict.fromkeys(l.split(' | ')[1] for l in top[h + 1:h + 25] if l.count(' | ') >= 3))
    return re.sub(r'\s+', ' ', ' / '.join(w)).strip()
def state(ty, t, why, last_, x=''):
    """갈래, 제목, 정정사유, 고친 뒤 금액이나 날짜가 비었나 → 갈래 또는 '' """
    w = sq(why)
    if ty in ('stop', 'law') and re.search(r'(?:집행정지|효력정지)(?:가처분)?(?:신청)?(?:에대한)?(?:법원의?)?(?:잠정적효력정지|일부|전부)?(?:인용|결정|에따른)', w) and not re.search(r'기각|종료|취소결정|각하|해제', w): return 'held'
    if ty == 'stop' and re.search(r'처분취소확정|판결확정|직권취소', w) and re.search(r'처분(?:은|이)?[^.]{0,20}취소(?:확정|되어)', sq(x)): return 'void'
    if ty == 'law' and re.match('벌금', t) and last_ and re.search(r'취소', w) and re.search(r'판결', w): return 'rid'
    if ty == 'guar' and last_ and re.search(r'상환|해소|해[제지]|소멸|면제|전환', w): return 'clr'
    if ty == 'stop' and re.match('중대재해', t) and last_ and re.search(r'조사결과', w) and (not x or re.search(r'미대상|아닌 ?것으로|해당하지 ?않', x)): return 'safe'
    if ty == 'law' and last_ and re.search(r'신청취하|소취하', w): return 'gone'
    return ''
def test():
    T = [(('stop', '거래중단', '입찰 참가자격 제한 처분 효력정지에 따른 정정', 1), 'held'), (('stop', '영업정지', '영업정지에 대한 집행정지 가처분 인용', 1), 'held'), (('stop', '거래중단', '집행정지 신청에 대한 잠정적 효력정지 인용결정', 1), 'held'), (('stop', '거래중단', '집행정지 신청', 0), ''), (('law', '벌금·과징금', '부과금액의 변경(시정명령등취소 판결에 따른 과징금납부명령 취소)', 1), 'rid'), (('law', '벌금·과징금', '납부기한 정정', 0), ''), (('law', '벌금', '납부기한 정정 및 집행정지 결정', 0), 'held'), (('guar', '채무보증', '피보증채무 상환에 따른 채무보증의 해소', 1), 'clr'), (('guar', '채무보증', '보증기간 연장', 0), ''), (('stop', '중대재해, 추락', '중대재해 조사 결과 반영', 1), 'safe')]
    bad = [(a, state(*a), b) for a, b in T if state(*a) != b]; print('시험', '떨어짐 %s' % bad if bad else '통과'); return not bad
def main(src):
    L = json.load(open(P, encoding='utf8')); O = L['over']; asof = L['asof']; n = collections.Counter(); NEW = {'held', 'void', 'rid', 'clr', 'safe', 'gone'}; L['cvt'] = {}; L['lq'] = {}
    for k in [k for k, v in O.items() if v[0] in NEW]: del O[k]
    N = json.load(open(H + '/../src/nowbig.json', encoding='utf8'))['co']; HELD = {s['no']: s for o in N.values() for s in o.get('stop', []) if s.get('held')}
    by, _ = V.load(src + '/events-kr', src + '/events-doc-kr')
    for f in sorted(glob.glob(H + '/../public/evx/*.js')):
        s = open(f, encoding='utf8').read(); c = os.path.basename(f)[:-3]; I = json.JSONDecoder().raw_decode(s[s.index(']=') + 2:])[0]['i']; D = None
        def put(i, v):
            for k in dict.fromkeys([i['no'], i.get('no0') or i['no']]):
                if O.get(k, ['part'])[0] in ('part', 'trust?', 'cbq'): O[k] = v
            n[v[0]] += 1
        for i in I:
            if i.get('off') or i['ty'] not in ('stop', 'law', 'guar') or not i.get('fix') or i['fix'][-1][0] < '20240101': continue
            D = D if D is not None else V.docs(src + '/events-doc-kr', c)
            for h in reversed(i['fix']):   # 마지막에 고친 것부터. 뜻이 있는 까닭이 나오면 거기서 멈춘다
                x = D.get(h[1], ['', '', ''])[2]; fx = [q for q in (V.fixes(V.split(x)[0]) if x else (h[2] if len(h) > 2 and h[2] else []))]
                last_ = any(re.search(r'\d', q[1]) and not re.search(r'[0-9A-Za-z가-힣]', q[2] or '') for q in fx); y = reason(x) if x else (h[3] if len(h) > 3 else '')
                k = state(i['ty'], i['t'], y, last_, x)
                if k:
                    a = i.get('a0') or i.get('amt') or max([V.num(q[1]) or 0 for q in fx if V.ISAMT(sq(q[0])) or '금액' in q[0]] or [0]); a = int(a) if a and a >= 1e6 else 0
                    if k == 'clr' and i.get('amt') and i['ty'] == 'guar' and not any(re.search(r'\d', q[1]) and not re.search(r'\d', q[2] or '') and '금액' in q[0] for q in fx): break   # 여러 보증 가운데 하나만 풀림
                    put(i, [k, h[0], h[1], y[:60], a]); break
                if re.search(r'기각|패소|확정|만료|종료', sq(y)): break
        for i in I:
            if i['no'] in HELD and O.get(i['no'], [''])[0] not in NEW: put(i, ['held', HELD[i['no']]['d'], (i.get('fix') or [[0, i['no']]])[-1][1], '', i.get('amt') or 0])
        # 9월 말 뒤에 주식으로 바뀐 사채
        cb = [i for i in I if i['ty'] == 'cb' and not i.get('off') and not i.get('sub') and (i.get('end') or '') >= asof and O.get(i['no'], ['part'])[0] in ('part',)]
        if not cb: continue
        ev = sorted((r[1], r[2], r[3]) for r in by.get(c, []) if r[1] > '20260930' and re.search(r'(?:전환|교환)청구권|신주인수권(?:ㆍ교환청구권)?행사', sq(r[3])) and '행사' in sq(r[3]) and '가액' not in sq(r[3]) and '해지' not in r[3]); refix = [i for i in I if i['ty'] == 'refix' and i['d'] > '20260930' and not i.get('off')]
        for i in cb:
            h = HO(i['t'])
            if not h: continue
            for q in refix:   # 조정 공시에 적힌 아직 안 바꾼 액면
                D = D if D is not None else V.docs(src + '/events-doc-kr', c); x = D.get(q['no'], ['', '', ''])[2]; k0 = next((k for k, l in enumerate(x.split('\n')) if '미전환사채의권면' in sq(l) or '미행사신주인수권부사채' in sq(l) or '미교환사채의권면' in sq(l)), None)
                if k0 is None: continue
                for l in x.split('\n')[k0 + 1:k0 + 8]:
                    r = [z.strip() for z in l.split(' | ')]; m = [z for z in r if re.fullmatch(r'[\d,]{9,}', z)]
                    if h in r[1:4] and m and 'KRW' in l and 0 < V.num(m[0]) < i['amt'] * .985: L['left'][i['no']] = L['left'][i.get('no0') or i['no']] = int(V.num(m[0])); n['남은 액면(조정 공시)'] += 1; L['lq'][i['no']] = L['lq'][i.get('no0') or i['no']] = q['d']; break
            e = [z for z in ev if HO(re.sub(r'.*?\(', '(', z[2])) in (h, '') and z[0] > i['d']]; other = [j for j in cb if j is not i]
            if any(HO(re.sub(r'.*?\(', '(', z[2])) == h for z in e) or e and not other:
                z = e[-1]; n['cvt'] += 1
                for k in dict.fromkeys([i['no'], i.get('no0') or i['no']]): L['left'][k] = 0; L['cvt'][k] = [z[0], z[1]]
                L['unk'] = [u for u in L['unk'] if u not in (i['no'], i.get('no0'))]
    json.dump(L, open(P, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print('지금 달라진 공시', dict(n))
if __name__ == '__main__': sys.exit(not test()) if '--test' in sys.argv else main(sys.argv[1].rstrip('/'))
