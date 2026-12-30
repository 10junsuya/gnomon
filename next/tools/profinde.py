#!/usr/bin/env python3
"""공시로 찾기의 자료 → public/finde.js. 회사마다의 공시(public/evx)에서 찾기에 쓰는 갈래만, 금액과 비율, 기간, 상대까지 뽑는다 (AI 없음)
python3 -B tools/profinde.py [events-kr 폴더]   다시 만들기 (evx 가 바뀐 뒤). 폴더를 주면 옆의 events-doc-kr 과 함께, 본래 제목으로 끝난 계약과 되판 사채를, 본문의 빈 금액 칸으로 거둬들인 결정을 가려 tools/evcancel.json 에 적고, 안 주면 적어 둔 것을 쓴다
python3 -B tools/profinde.py --test     규칙 시험
꼴: {종목: {갈래: [[날, 번호, 자회사, 금액(억 원), 비율 %, 비율의 바탕, 시작, 끝, 상대, 거둬들임], ...]}} 새 것부터. 끝의 빈 칸은 자른다. SUBS 의 작은 갈래는 큰 갈래의 줄 번호만 (src/proseekev.js 가 편다)
  날은 처음 알린 날, 번호와 숫자는 마지막으로 고친 공시의 것. 자회사는 0 또는 이름(이름을 모르면 1)
  비율의 바탕은 공시에 적힌 그대로: r 매출, e 자기자본, a 자산, s 주식 수 (유상증자는 증자 전 주식, 사채는 주식 총수, 소각은 발행주식)
내용을 읽지 못한 공시는 금액 칸이 비어 '모름'으로 셈한다. 처음 공시를 찾지 못한 정정은 본문을 못 읽었거나 앞의 것과 같은 일이면 따로 세지 않고(lost), 앞에 그런 일이 없으면 그 날의 일로 넣는다"""
import sys, os, re, json, collections; sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); PUB = H + '/../public/'
from profind import PLANT, NOTP, js, js2
WD = re.compile('철회|미발행|취소|해제|투자 ?중단'); LAND = re.compile(r'유형 ?자산|토지|건물|부동산|빌딩|부지|사옥|대지'); CAPX = re.compile('시설 ?투자|신축|증축|설비|건설')
BASE = {'최근 매출': 'r', '매출': 'r', '자기자본': 'e', '자산': 'a', '주식 총수': 's', '증자 전 주식': 's', '발행주식': 's', '보통주': 's'}
SUBS = {'fac': ('capx', 'land', 'plant'), 'split': ('spin', 'swap', 'spinp', 'spini'), 'mgmt': ('mgmtw', 'delst'), 'law': ('ctrl', 'lawpat', 'suer', 'sued'), 'paid': ('both',)}
nm = lambda s: re.sub(r'\(주\)|㈜|주식회사|\s', '', s or '')
def kinds(i, me=''):
    """공시 한 건 → 갈래들"""
    t, y = i.get('t') or '', i['ty']; raw = ' '.join(str(x[1]) for x in i.get('raw') or [] if len(x) > 1); wd = WD.search(t)
    if y == 'con' and not wd: return ['con']
    if y == 'end': return ['end']
    if y == 'inv' and not wd:
        more = ' / '.join([t, *[str(x[1]) for x in i.get('raw') or [] if len(x) == 2 and re.search('구분|목적|무엇|물건', str(x[0]))]])
        return ['fac', 'land' if LAND.search(t) and not CAPX.search(t) else 'capx'] + (['plant'] if PLANT.search(re.sub('공장 ?자동화', '', more)) and not NOTP.search(t) else [])
    if y == 'paid' and not wd: return ['paid', 'both'] if t.startswith('유무상') else ['paid'] if re.match('유상 ?증자|일반공모|주주배정|제3자', t) else []
    if y == 'cb' and not wd: return ['cb'] if t.startswith('전환') else ['bw'] if t.startswith('신주인수권') else ['eb'] if t.startswith('교환') else []
    if y in ('buy', 'burn'): return [] if wd else [y]
    if y == 'own' and re.search('계약 해제$', t): return ['ownx']
    if y == 'own' and not wd: return ['own'] if re.match('최대주주 변경(?!을)', t) else ['ownc'] if re.search('최대주주|경영권', t) else []
    if y == 'ceo': return ['ceo'] if t.startswith('대표이사') else []
    if y == 'law':
        if re.match('벌금', t): return ['fine']
        w = nm(i.get('who')); return ['law'] + (['ctrl'] if re.search('경영권 ?분쟁', t) and '제기' in t else []) + (['lawpat'] if '특허' in t + raw else []) + (['suer' if nm(me) in w else 'sued'] if w and me else [])
    if y == 'merge' and not wd:
        if re.match('합병|회사 ?합병', t): return ['merge']
        if re.match('회사 ?분할', t): return ['split', 'spin'] + ([] if '합병' in t else ['spinp'] if '물적' in t + raw else ['spini'] if '인적' in t + raw else [])
        if re.match('분할합병', t): return ['split', 'spin']
        if re.match('주식 ?(?:교환|이전)', t): return ['split', 'swap']
    if y == 'mkt':
        if re.match('주식 (?:매매)?거래 ?정지', t) and not re.search('정지 (?:해제|기간)', t): return ['halt']
        if re.search('관리종목 ?지정|상장폐지|상장적격성', t) and not re.search('해제|해소|제외|승인|이전상장|신주인수권|미진행', t): return ['mgmt', 'mgmtw' if re.search('우려|투자유의', t) else 'delst']
    if y == 'ma' and not wd: return ['acq']
    if y == 'sell' and not wd: return ['ppes'] if i.get('of') == '자산' or re.match('유형자산', t) else ['disp']
    if y == 'guar': return [] if re.search('채무 ?인수', t) else ['lend'] if re.match('금전 ?대여', t) else ['coll'] if '담보' in t else ['guar']
    if y in ('loan', 'red', 'free') and not wd: return [y]
    if y == 'give' and not wd: return ['sell']
    if y == 'cbback' and not re.search('재매각|매도|철회', t): return ['cbuy']
    return []
def cause(i):
    """거래정지와 거래소 안내는 상대 대신 까닭을, 유상증자와 사채는 누구에게 파는지(제3자배정, 사모)를 적는다"""
    if i['ty'] == 'paid': return (re.search('제 ?3자 ?배정|주주 ?배정|일반 ?공모', i.get('t') or '') or [None])[0]      # 새 주식을 누구에게
    if i['ty'] == 'cb': return (re.search('사모|공모', i.get('t') or '') or [None])[0]
    if i['ty'] != 'mkt': return None
    r = next((x[1] for x in i.get('raw') or [] if x[0] == '까닭'), None) or (re.search(r'\((.+)$', i.get('t') or '') or [0, None])[1]; r = re.sub(r'\s*\)?\s*\(\s*', ', ', r or '').strip(' ,()'); return r[:40] or None
def alike(i, j):
    """처음 공시를 적지 않은 정정이 앞의 이 공시를 고친 것인가: 금액이 같거나, 상대와 이름이 같다"""
    if bool(i.get('sub')) != bool(j.get('sub')): return False
    n = lambda s: re.sub(r'[^가-힣A-Za-z0-9]', '', s or ''); a = i.get('amt') and i.get('amt') == j.get('amt'); w = nm(i.get('who')) and nm(i.get('who')) == nm(j.get('who')); t = n(i.get('t')) == n(j.get('t'))
    return bool(a and (w or t) or w and t or t and i['ty'] in ('merge', 'cb', 'paid') and (i.get('end') == j.get('end') or i['ty'] == 'cb'))
def titles(kr):
    """evx 의 짧은 제목에서 빠진 말: 최대주주 변경 계약의 해제, 자기 사채의 매도. {접수번호: x(계약이 깨짐) 또는 s(되팔기)}"""
    import glob, gzip; O = {}
    for f in glob.glob(kr + '/list/*.json.gz'):
        for c, d, no, t, *_ in json.load(gzip.open(f, 'rt', encoding='utf8')):
            z = re.sub(r'[\sㆍ·,()]', '', t)
            if re.search('(?:양수도|경영권변경)[^가]*계약(?:의)?(?:해제|해지|취소)', z): O[no] = 'x'
            elif re.search('자기(?:전환사채|신주인수권부사채|교환사채)매도', z): O[no] = 's'
            elif re.search('철회', z): O[no] = 'w'
    return O
AMTL = {'inv': r'투자 ?금액|양수 ?금액|취득 ?금액|취득가액', 'cb': r'권면', 'paid': r'자금 ?\(원\)', 'buy': r'취득 ?예정 ?금액|신탁계약의 계약금액', 'burn': r'소각 ?예정 ?금액'}
def blanked(i, body):
    """고친 공시의 본문에서 금액 칸이 모두 '-' 로 비었나: 거둬들였다는 말이 있으면 w, 없으면 n(금액을 모름)"""
    if i['ty'] not in AMTL or not i.get('fix') or not i.get('amt'): return ''
    g = [p[-1].strip() for p in (l.split('|') for l in body.split('\n')) if len(p) > 1 and re.search(AMTL[i['ty']], ' '.join(p[:-1])) and re.fullmatch(r'\s*(?:-|[\d,.]+)\s*', p[-1])]
    return '' if not g or any(z != '-' for z in g) else 'w' if re.search('철회|취소|미발행|해제|중단|모든 기재내역|권리와 의무를 전부 승계', body) and not body.lstrip().startswith('[연장') and not (i['ty'] == 'buy' and '연장' in body) else '' if i['ty'] == 'buy' else 'n'
def rows(L, me='', X={}):
    """한 회사의 공시들 → {갈래: 줄들}, 처음 공시를 모르는 정정의 수. 처음 공시의 줄이 따로 있으면(같은 갈래, 같은 날) 고친 것 하나만 남긴다"""
    # 깨진 계약: 그 공시는 빼고, 앞의 계약에 거둬들임을 단다
    dead = [i for i in L if X.get(i['no']) == 'x']; L = [i for i in L if X.get(i['no']) != 'x' and not (X.get(i['no']) == 's' and i['ty'] == 'cbback')]
    for i in L:
        if X.get(i['no']) == 'w': i['off'] = i.get('off') or '철회'
        if X.get(i['no']) == 'n': i.pop('amt', None); i.pop('pct', None)
    for z in dead:
        c = [i for i in L if i['ty'] == 'own' and kinds(i, me) == ['ownc'] and i['d'] <= z['d'] and not i.get('off')]; b = [i for i in c if nm(i.get('who')) and nm(i.get('who')) == nm(z.get('who')) or i.get('amt') and i.get('amt') == z.get('amt')]
        if b: max(b, key=lambda i: i['d'])['off'] = '해제'
    O, lost = collections.defaultdict(dict), collections.Counter(); D = lambda s: isinstance(s, str) and re.fullmatch(r'20\d{6}', s)
    orph = [i for i in L if D(i.get('old')) and kinds(i, me)]; gone = set(); swap, first, todo = {}, {}, []
    for i in orph:      # 고친 공시가 처음 것과 안 이어진 채로 있으면 처음 것을 고친 것으로 바꾼다
        c = [j for j in L if j is not i and j['ty'] == i['ty'] and 'old' not in j and (j['d'] == i['old'] or (j.get('no0') or '')[:8] == i['old']) and bool(j.get('sub')) == bool(i.get('sub'))]
        if len(c) == 1 and (c[0].get('u') or not i.get('u')): gone.add(id(c[0]))
        elif c: gone.add(id(i))      # 어느 것을 고친 것인지 모르면 처음 것들을 둔다
        else:      # 적힌 날이 앞선 정정의 날일 때: 한 해 안의 같은 상대, 같은 이름인 일
            z = [j for j in L if j is not i and j['ty'] == i['ty'] and 'old' not in j and j['d'] <= i['d'] and int(i['d']) - int(j['d']) < 10000 and alike(i, j) and nm(i.get('who')) == nm(j.get('who')) and i.get('who')]
            if z and (i['ty'] == 'own' or i.get('end') and i.get('end') == z[0].get('end')): j = max(z, key=lambda j: j['d']); gone.add(id(j)); first[id(i)] = j['d']
    for i in L:      # 고친 날부터 새 줄로 갈라진 것: 앞 줄의 마지막 정정과 같은 날, 같은 상대와 금액
        if 'old' in i or not i.get('fix') or not i.get('who') or not i.get('amt'): continue
        j = next((j for j in L if j is not i and j['ty'] == i['ty'] and j.get('fix') and 'old' not in j and j['d'] < i['d'] == j['no'][:8] and nm(j.get('who')) == nm(i['who']) and j.get('amt') == i['amt'] and j.get('end') == i.get('end') and bool(i.get('sub')) == bool(j.get('sub'))), None)
        if j and id(j) not in gone: gone.add(id(j)); first[id(i)] = j['d']
    for i in L:
        if id(i) in gone: continue
        K = kinds(i, me)
        if not K: continue
        if 'old' in i and not D(i['old']) and not D((i.get('no0') or '')[:8]):
            if i.get('u'): lost[K[0]] += 1; continue
            z = next((j for j in L if j is not i and j['ty'] == i['ty'] and 'old' not in j and j['d'] <= i['d'] and int(i['d']) - int(j['d']) < 10000 and alike(i, j)), None)
            if z: lost[K[0]] += 1; swap[id(z)] = i; continue
        d = first.get(id(i)) or i['old'] if D(i.get('old')) or id(i) in first else i['no0'][:8] if 'old' in i and D((i.get('no0') or '')[:8]) else i['d']; todo.append((d, i, K))
    for d, i, K in todo:
        i = swap.get(id(i), i); amt = i.get('amt'); p = i.get('pct'); of = BASE.get(i.get('of') or '')
        r = [d, i['no'], (i['sub'] if i.get('sub') not in (None, '자회사', 1) else 1) if i.get('sub') else 0, round(amt / 1e8, 2) if amt else None, p if of else None, of if p is not None else None, i.get('s'), i.get('end'), i.get('who') or cause(i), 1 if i.get('off') else None]
        while r[-1] is None: r.pop()
        for k in K: O[k][i['no']] = r
    for z in dead:      # 깨졌다는 공시도 찾을 수 있게 따로
        if z['ty'] == 'own': O['ownx'][z['no']] = [z['d'], z['no'], 0, round(z['amt'] / 1e8, 2) if z.get('amt') else None, None, None, None, None, z.get('who')]
    for r in O.get('ownx', {}).values():
        while r[-1] is None: r.pop()
    return {k: sorted(v.values(), reverse=True) for k, v in O.items()}, lost
def test():
    I = lambda ty, t, **k: {'ty': ty, 't': t, 'd': '20260301', 'no': '20260301000001', **k}
    T = [(I('con', '배'), ['con']), (I('paid', '제3자배정 유상증자 결정 철회'), []), (I('paid', '유무상증자, 주주배정'), ['paid', 'both']), (I('own', '최대주주가 바뀌는 주식 계약'), ['ownc']), (I('own', '최대주주 변경'), ['own']), (I('inv', '토지 및 건물'), ['fac', 'land']), (I('inv', '반도체용 제품 생산공장 증설'), ['fac', 'capx', 'plant']), (I('merge', '회사분할결정 취소 결의'), []), (I('mkt', '주식 매매거래 정지 해제 (x)'), []), (I('mkt', '주식 매매거래 정지 (무상증자)'), ['halt']), (I('law', '벌금·과징금'), ['fine']), (I('mkt', '투자유의안내 (관리종목지정 우려 예고)'), ['mgmt', 'mgmtw']), (I('mkt', '기타 시장 안내 (상장적격성 실질심사 대상 제외 결정)'), []), (I('sell', '토지', of='자산'), ['ppes']), (I('law', '소송 제기, 손해배상', who='(주)가나'), ['law', 'suer'])]
    for i, w in T: assert kinds(i, '가나') == w, (i['t'], kinds(i, '가나'), w)
    a = I('con', '가', amt=5e8, pct=3, of='최근 매출'); a['who'] = '나'; b = {**a, 'no': '20260401000001', 'd': '20260401', 'old': '20260301', 'amt': 7e8}
    o, l = rows([a, b]); assert [r[1:4] for r in o['con']] == [['20260401000001', 0, 7.0]] and o['con'][0][0] == '20260301', o
    o, l = rows([{**b, 'old': 1, 'u': 1}]); assert not o and l['con'] == 1
    o, l = rows([{**b, 'old': 1}]); assert o['con'][0][0] == '20260401'; o, l = rows([a, {**b, 'old': 1}]); assert len(o['con']) == 1 and o['con'][0][3] == 7.0 and o['con'][0][0] == '20260301', o; 
    assert kinds(I('own', '최대주주가 바뀌는 주식 계약 해제'), '') == ['ownx']; k = I('own', '최대주주가 바뀌는 주식 계약', who='나'); o, l = rows([dict(k), {**k, 'no': '20260501000001', 'd': '20260501'}], '', {'20260501000001': 'x'}); assert len(o['ownc']) == 1 and o['ownc'][0][9] == 1 and len(o['ownx']) == 1, o; print('규칙 시험 통과')
def main(kr=''):
    J = H + '/evcancel.json'; X = titles(kr) if kr else json.load(open(J, encoding='utf-8'))
    if kr:
        import gzip; DOC = os.path.join(os.path.dirname(kr.rstrip('/')), 'events-doc-kr')
        for f in sorted(os.listdir(PUB + 'evx')):
            L = [i for i in js(PUB + 'evx/' + f)['i'] if i['ty'] in AMTL and i.get('fix') and i.get('amt') and i['no'] not in X]; g = f'{DOC}/{f[:-3]}.json.gz'
            if not L or not os.path.exists(g): continue
            d = json.load(gzip.open(g, 'rt', encoding='utf8'))
            for i in L:
                z = blanked(i, d[i['no']][2]) if i['no'] in d else ''
                if z: X[i['no']] = z
    P = js2(PUB + 'prokr.js')['co']; out, lost, n, a = {}, collections.Counter(), collections.Counter(), collections.Counter(); asof = ''; seen = set()
    for f in sorted(os.listdir(PUB + 'evx')):
        c = f[:-3]
        if c not in P or not f.endswith('.js'): continue
        D = js(PUB + 'evx/' + f); asof = max(asof, D.get('d') or ''); o, l = rows(D['i'], P[c][0], X); lost += l; seen.update(i['no'] for i in D['i'] if i['no'] in X)
        for k, L in o.items(): n[k] += len(L); a[k] += sum(len(r) > 3 and r[3] is not None for r in L)
        for u, S in SUBS.items():      # 갈래 안의 갈래는 자리 번호로만 (파일을 줄인다)
            at = {r[1]: j for j, r in enumerate(o.get(u, []))}
            for k in S:
                if k in o: o[k] = [at[r[1]] for r in o[k]]
        if o: out[c] = o
    if kr: json.dump({k: X[k] for k in sorted(seen)}, open(J, 'w', encoding='utf-8'), separators=(',', ':')); print('본래 제목에서 가린 것', dict(collections.Counter(X[k] for k in seen)))
    s = 'window.PROFINDE=' + json.dumps({'asof': asof, 'lost': lost, 'co': out}, ensure_ascii=False, separators=(',', ':')) + ';'; open(PUB + 'finde.js.new', 'w', encoding='utf-8').write(s); os.replace(PUB + 'finde.js.new', PUB + 'finde.js')
    print(asof, len(out), f'{len(s.encode()) / 1e6:.1f}MB', '건수(금액 읽음)', {k: f'{n[k]}({a[k]})' for k in n}, '처음 공시를 모르는 정정', dict(lost))
if __name__ == '__main__': test() if sys.argv[1:] == ['--test'] else main(*sys.argv[1:2])
