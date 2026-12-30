#!/usr/bin/env python3
"""감사기 B: 공시의 빠짐. 공시 목록(events-kr/list)과 본문(events-doc-kr)에서 큰 것을 따로 세어 화면 글(dump.sh)과 견줘요.
python3 -B tools/audit/b.py <화면 글.gz>     크다 = 공시가 스스로 적은 자기자본·매출·자산 대비 10% 이상, 또는 상장과 회사 존속에 걸린 것"""
from base import *
F = Fin(); FROM, M3 = '20260701', (lambda a: f'{int(a[:4]) - (int(a[4:6]) <= 3)}{(int(a[4:6]) - 4) % 12 + 1:02d}{a[6:]}')((json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../src/live.json')))['asof'])); ASOF = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../src/live.json')))['asof']
TY = [('상장폐지·정리매매', r'상장폐지|정리매매|개선기간|실질심사'), ('관리종목', r'관리종목'), ('자본잠식·매출 미달', r'자본잠식|매출액\S*미[만달]|검토의견\S*부적정|감사의견|완전자본'), ('회생·파산·해산', r'회생|파산|해산사유|부도|연체사실|미지급발생|채권금융기관'), ('횡령·배임', r'횡령|배임'), ('회계처리 위반', r'회계처리기준'), ('자산재평가', r'자산재평가'), ('주식교환·이전', r'교환ㆍ이전|교환·이전|주식교환'), ('합병', r'합병결정|합병종료'), ('분할', r'(?<!주식)분할결정|분할합병'), ('영업양수도', r'영업양[수도]'), ('최대주주 변경 계약', r'최대주주변경을수반하는주식양수도|경영권변경'), ('최대주주 변경', r'^최대주주변경(?:\s|$)'),
      ('계약 해지', r'계약해지'), ('계약', r'단일판매'), ('지분 취득', r'출자증권(?:취득|양수)결정'), ('지분 처분', r'출자증권(?:처분|양도)결정'), ('유형자산', r'유형자산'), ('시설투자', r'신규시설'), ('사채 발행', r'사채권?발행결정|조건부자본증권'), ('사채 되삼', r'만기전(?:사채)?취득'), ('사채 되팔기', r'사채매도'), ('단기차입', r'단기차입금증가'), ('유상증자', r'유상증자결정|유무상증자'), ('감자', r'감자결정'), ('자기주식', r'자기주식|주식소각'), ('소송 제기', r'소송등의제기'), ('소송 판결', r'소송등의판결'), ('벌금', r'벌금'), ('생산중단', r'생산중단|영업정지|거래중단'), ('배당', r'배당결정'), ('파생손실', r'파생상품'), ('보증·담보·대여', r'채무보증|담보제공결정|금전대여|채무인수|선급금')]
HARD = {'상장폐지·정리매매', '관리종목', '자본잠식·매출 미달', '회생·파산·해산', '횡령·배임', '회계처리 위반', '자산재평가', '주식교환·이전', '합병', '분할', '영업양수도', '최대주주 변경 계약', '최대주주 변경', '감자'}
base = lambda t: re.sub(r'\s+', ' ', re.sub(r'^\[[^\]]+\]\s*', '', t)).strip()
kind = lambda t: next((k for k, r in TY if re.search(r, base(t).replace('주요사항보고서(', '').replace(' ', ''))), None)
PC = re.compile(r'(자기자본|매출액?|자산총액|자산총계|최근매출액)\s*(?:\(원\))?\s*대비\s*(?:비율)?\s*\(?%?\)?[^|\n]{0,12}\|\s*([\d.,]+)'); PC2 = re.compile(r'대비\s*\(%\)[^|\n]{0,20}\|\s*(?:[^|\n]*\|\s*)?([\d.,]+)\s*(?:\||$)', re.M)
WORD = {'상장폐지·정리매매': r'상장폐지|정리매매|개선기간|실질심사|거래소', '관리종목': r'관리종목|시가총액|1,000원|상장폐지|주식을 (?:합|병)|병합', '자본잠식·매출 미달': r'자본잠식|관리종목|상장폐지|매출이? ?(?:\S+ ){0,3}(?:못|미달|미만)|검토 ?의견|의견', '회생·파산·해산': r'회생|파산|해산|갚지 못|연체|밀린|미지급|부도|제때', '횡령·배임': r'횡령|배임', '회계처리 위반': r'회계|검찰|증권선물', '자산재평가': r'값을 다시 매|재평가', '주식교환·이전': r'주식교환|완전 자회사|바꾸|가져오', '합병': r'합치|합병|합쳐', '분할': r'나누|분할|떼어', '영업양수도': r'넘겨|양수|양도|사 오|팔기로|사기로', '최대주주 변경 계약': r'최대주주', '최대주주 변경': r'최대주주', '감자': r'감자|줄이기로|합치|병합'}
def pct(b):
    b = b.split('정정신고(보고)', 1); b = b[-1]; i = b.rfind('\n-\n'); b = b[i:] if i > 0 and len(b) - i > 300 else b
    v = [float(x.replace(',', '')) for _, x in PC.findall(b) if re.fullmatch(r'[\d,]*\.?\d+', x)] + [float(x.replace(',', '')) for x in PC2.findall(b) if re.fullmatch(r'[\d,]*\.?\d+', x)]
    return max([x for x in v if x < 5000], default=None)
def evx(t):
    try: s = open(f'{N}/public/evx/{t}.js').read()
    except OSError: return []
    return json.JSONDecoder().raw_decode(s[s.index(']={') + 2:])[0]['i'] if ']={' in s else []
def screens(p): return {o['t']: o for o in map(json.loads, gzip.open(p, 'rt'))}
def events():
    L = collections.defaultdict(list)
    for f in glob.glob(f'{EV}/events-kr/list/*2026*.gz'):
        for c, d, no, t, *_ in json.load(gzip.open(f)):
            if c in F.co and d >= FROM: L[c].append((d, no, t))
    return L
def won(a):
    a = round(a / 1e8); return (f'{a // 10000}조' + (f' {a % 10000:,}억' if a % 10000 else '') if a >= 10000 else f'{a:,}억') + ' 원' if a >= 10 else '\0'
md = lambda d: f'{int(d[4:6])}월 {int(d[6:])}일'
def main():
    S = screens(sys.argv[1]); L = events(); HIT = collections.defaultdict(list); CNT = collections.defaultdict(collections.Counter)
    for c, E in L.items():
        if c not in S: continue
        o = S[c]; X = evx(c); m = {}
        for i in X:
            for n in [i['no'], i.get('no0')] + [x[1] for x in i.get('fix', [])]: n and m.setdefault(n, i)
        D = docs(c); seen = set(); QT = ' '.join(f'{q[1]} {json.dumps(q[2], ensure_ascii=False)}' for q in o['q']); ST = ' '.join(z for _, a in o['s'] for z in a if isinstance(z, str)); G = []
        eq = F.g(c, '2026Q3', 'eq') or 0
        for d, no, t in sorted(E, reverse=True):
            k = kind(t); 
            if not k or re.search('첨부추가|첨부정정|발행결과|청약결과', t): continue
            if re.search('해제ㆍ취소|해지기각|종결|종료보고|정지사유해소', t.replace(' ', '')): pass
            i = m.get(no); key = i['no'] if i else (k, base(t)); 
            if key in seen: continue
            seen.add(key); sub = '자회사의' in t or '종속회사의' in t; p = pct(D[no][2]) if no in D else i.get('pct') if i else None; p = i['pct'] if i and i.get('pct') and p is None else p
            CNT[k]['공시'] += 1; CNT[k]['본문 없음'] += no not in D
            if k not in HARD and i and max(i['d'], i['old'] if len(str(i.get('old') or '')) == 8 else '0') < FROM: CNT[k]['7월 앞 일의 고침'] += 1; continue   # 옛 계약의 끝나는 날을 고친 것
            if k not in HARD and i and i.get('old') and str(i['old']) < FROM and len(str(i['old'])) == 8: continue
            d1 = i['d'] if i else d
            if i and i.get('old') == 1 and any(j is not i and j['ty'] == i['ty'] and j['t'] == i['t'] and j['d'] < i['d'] for j in X): CNT[k]['7월 앞 일의 고침'] += 1; continue   # 앞에 낸 같은 일을 고친 공시
            if k in ('감자', '합병', '분할', '주식교환·이전', '영업양수도') and i and d1 < FROM and (i.get('end') or '0') < ASOF: continue   # 7월 앞에 정해 이미 끝난 일
            if k in ('보증·담보·대여', '생산중단') and i and i.get('end') and i['end'] <= ASOF and '인수' not in t: CNT[k]['이미 끝남'] += 1; continue
            big = k in HARD and not sub or p is not None and p >= 10 and k not in ('자기주식', '사채 되팔기'); 
            if not big: continue
            nos = {no, *( [i['no'], i.get('no0')] + [x[1] for x in i.get('fix', [])] if i else [])}; ds = {d, *( [i['d']] + [x[0] for x in i.get('fix', [])] if i else [])}
            over = 0; txt = lambda s: any(md(x) in s for x in ds) or bool(k in WORD and re.search(WORD[k], s)) or bool(i and i.get('amt') and won(i['amt']) in s); g = dict(목록=i is not None, 내용=bool(i and not i.get('u')), 개요=any(x[0] in nos for x in o['top']) or txt(o['ov']), 석달=any(x[0] in nos for x in o['b3']), 질문대본=txt(QT) or txt(ST) or any(n and n in json.dumps(o['q']) for n in nos))
            G.append((c, F.co[c][0], d1 if i and not re.search('철회', t + str(i.get('off') or '')) else d, k, no, base(t)[:60], p, sub, g)); CNT[k]['큰 것'] += 1; [CNT[k].update({a: 1}) for a, b in g.items() if b]
        for x in G:
            c_, n_, d, k, no, t, p, sub, g = x
            if not g['목록']: HIT['B1 큰 공시가 목록에도 없음'].append(x[:8])
            elif not g['내용']: HIT['B2 큰 공시인데 제목뿐'].append(x[:8])
            if d >= M3 and not o['b3'] and not sub: HIT["B3 석 달의 큰 공시가 있는데 '큰 공시가 없어요'"].append(x[:8])
            if not sub and not g['개요'] and (p or 0) >= 10: HIT['B4 10% 넘는데 개요에 없음'].append(x[:8])
            if not sub and not g['질문대본'] and (p or 0) >= 10: HIT['B5 10% 넘는데 질문과 대본에 없음'].append(x[:8])
            if k in HARD and not sub and not g['개요']: HIT['B6 상장과 회사 존속에 걸린 것이 개요에 없음'].append(x[:8])
    # B7 개요가 가장 크다고 한 두 가지가 질문에도 대본에도 없음
    for c, o in S.items():
        T = ' '.join(f'{q[1]} {json.dumps(q[2], ensure_ascii=False)}' for q in o['q']) + ' '.join(z for _, a in o['s'] for z in a if isinstance(z, str)); J = json.dumps(o['q'])
        for r, x in enumerate(sorted(o['top'], key=lambda x: -x[2])[:2]):
            if x[2] < 10 or x[1] in ('ceo',): continue
            ds = re.findall(r'\d+월 \d+일', x[3])[:1]; am = re.findall(r'(?:[\d,]+조 ?)?[\d,.]+억 원', x[3])[:1]
            w = {'mkt': '상장|관리종목|거래소|매매', 'reorg': '회생|파산|연체|갚지|부도', 'own': '최대주주', 'red': '감자|줄', 'merge': '합|나누|넘|사 온|주식교환|분할', 'fraud': '횡령|배임|회계', 'stop': '멈|중단|정지'}.get(x[1])
            if (x[0] or '-') in J or any(d in T for d in ds) or any(a in T for a in am) or w and re.search(w, T): continue
            HIT[f'B7 개요의 가장 큰 일이 질문과 대본에 없음'].append((c, F.co[c][0], x[0], x[1], x[2], x[3][:110]))
    print('갈래 | 공시 | 본문 없음 | 큰 것 | 그 가운데 목록 | 내용 | 개요 | 석 달의 큰일 | 질문·대본')
    for k, _ in TY:
        z = CNT[k]; print(k, '|', ' | '.join(str(v) for v in (z['공시'], z['본문 없음'], z['큰 것'], z['목록'], z['내용'], z['개요'], z['석달'], z['질문대본'])))
    for k in sorted(HIT): print(k, len(HIT[k]), '건', len({x[0] for x in HIT[k]}), '곳', dict(collections.Counter(x[3] for x in HIT[k]).most_common(9)))
    dump('b', HIT)
if __name__ == '__main__': main()
