#!/usr/bin/env python3
"""7월 뒤에 난 큰일 표 하나 → src/bigafter.json. 읽는 말은 src/bigafter.js (개요, 공시, 질문, 대본이 같이 쓴다). AI 없음
{asof, co: {종목: {ev: [[갈래, 처음 낸 날, 마지막으로 고친 날, 접수번호, 억 원, 자기자본의 %, 3분기 석 달 매출의 %, 끝나는(들어오는) 날, 이름, 상대, 자회사, 채무보증의 갈래, 돈이 들어온 날(분기보고서의 증자 표에서 확인)]] (큰 차례로 여덟까지. 뒤의 빈 칸은 뺀다),
             cap: {n 번, a 억 원, pe, ipo 1이면 올해 상장하며 판 것, L: [[들어온 날, 갈래, 억 원]]}}}}
 ev: 7월 1일 뒤에 내거나 고친 공시 가운데 자기자본이나 석 달 매출의 10%가 넘는 것(공급계약은 자기자본의 25%. 멈춤과 처분은 nowbig 이 말한다). 금액이 없어도 합병, 분할, 감자는 넣는다. 끝나거나 거둬들인 것(live.json)과 자기 주식을 파는 것, 이미 1년 넘게 된 공시를 글자만 고친 것은 뺀다
 cap: 분기보고서의 '증자(감자)현황' 표에서 올해 1월 뒤에 새 주식을 팔아 받은 돈을 더한 것(수량 × 발행가, 비용을 빼기 전). 자기자본의 10%가 넘는 곳만
자기자본의 %는 공시에 적힌 것(자회사의 공시는 빼고)을 먼저 쓰고, 없으면 앱의 재무 표(prokr)에 있는 3분기 말 자기자본으로 셈한다. 매출의 %는 3분기 석 달 매출로 셈한다.
쓰는 법: python3 -B tools/bigafter.py <보고서 폴더>  (먼저 tools/live.py)   시험: node tools/test_bigafter.mjs"""
import collections, glob, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); FROM = '20260701'; Y = '2026'
KS = {'paid', 'cb', 'coco', 'inv', 'ma', 'sell', 'merge', 'red', 'guar', 'loan', 'con', 'end', 'burn', 'buy', 'law'}
num = lambda t: float(re.sub(r'[,\s]', '', t)) if re.fullmatch(r'[\d,\s]+(?:\.\d+)?', (t or '').strip()) and re.search(r'\d', t) else None
def capital(L):
    """'증자(감자)현황' 표: 올해 새 주식을 팔아 받은 돈 [[날, 갈래, 억 원]], 올해 상장했나"""
    out, on = [], False
    for l in L:
        if '발행(감소)일자' in l: on = True; continue
        if not on: continue
        c = [x.strip() for x in l.split('|')]
        if len(c) < 6:
            if '종류' in l and '수량' in l: continue
            on = False; continue
        m = re.match(r'(20\d\d)\s*[년.\-/]\s*(\d{1,2})\s*[월.\-/]\s*(\d{1,2})', c[0])
        if not m or m[1] != Y or not re.search('유상증자', c[1]): continue
        q, p = num(c[3]), num(c[5])
        if q and p: out.append([f'{m[1]}{int(m[2]):02d}{int(m[3]):02d}', re.sub(r'\s', '', (re.search(r'\(([^)]*)\)?', c[1]) or [0, ''])[1]), round(q * p / 1e8, 6)])
    seen = []; [seen.append(z) for z in out if z not in seen]
    ipo = any(re.match(r'기업 ?공개|(?:코스닥|유가증권|코스피)[^|]{0,8}상장', l) and re.search(Y + r'\s*[년.\-/]', l) and re.search(r'공모자금|운영|시설|기타|자금', l) for l in L if l.count('|') > 4) and any('일반공모' in z[1] for z in seen)
    return seen, ipo
def main(src):
    s = open(H + '/../public/prokr.js', encoding='utf8').read(); P = json.JSONDecoder().raw_decode(s[s.index('{'):])[0]; J = {k: n for n, k in enumerate(P['cols'])}; LV = json.load(open(H + '/../src/live.json', encoding='utf8')); O = {}; n = collections.Counter(); asof = LV['asof']
    for c, v in P['co'].items():
        q = P['Q'].index('2026Q3') - v[6]; r = v[7][q] if 0 <= q < len(v[7]) and v[7][q] else [None] * 20; eq, rev = r[J['eq']], r[J['rev']]; rev = rev if (rev or 0) > 0 else None; eq = eq if (eq or 0) > 0 else None
        f = H + f'/../public/evx/{c}.js'; E = []; X = []
        if os.path.exists(f): t = open(f, encoding='utf8').read(); X = json.JSONDecoder().raw_decode(t[t.index(']=') + 2:])[0]['i']
        p = f'{src}/{c}.txt.gz'; cap, ipo = capital(gzip.open(p, 'rt', encoding='utf8', errors='replace').read().split('\n')) if os.path.exists(p) else ([], False)
        for i in X:
            if i['ty'] not in KS or i.get('off'): continue
            z = LV['over'].get(i['no'])
            if z and z[0] != 'part': continue
            if re.search('철회', i['t']): continue
            d0 = i['old'] if isinstance(i.get('old'), str) and len(i['old']) == 8 else i['d']; fx = max([h[0] for h in i.get('fix', []) if h] or ['']); last = max(i['d'], fx); a = i['amt'] / 1e8 if i.get('amt') else None; e = i.get('end') or ''
            if last < FROM or d0 < str(int(Y) - 1) + '0701' and not (i['ty'] in ('merge', 'ma', 'sell') and e >= FROM): continue
            if i['ty'] == 'con' and i.get('old') == 1: continue   # 처음 낸 때를 모르는 옛 계약의 정정
            if i['ty'] in ('merge', 'red') and not a and (i.get('sub') or re.search('소규모|종료|결과|무증자', i['t'])): continue
            pe = round(a / eq * 100, 1) if a and eq else None
            if pe and not i.get('sub') and i.get('of') == '자기자본' and (i.get('pct') or 0) >= 1 and .3 < i['pct'] / pe < 3: pe = round(i['pct'], 1)   # 공시에 적은 %가 있으면 그것을 쓴다. 화면마다 다른 %가 나오지 않게 (미원화학 29.9%와 25%)
            pq = round(a / rev * 100, 1) if a and rev else None
            if not ((pe or 0) >= (25 if i['ty'] == 'con' else 10) or i['ty'] != 'con' and (pq or 0) >= 10 or a and eq is None and rev is None and (i.get('pct') or 0) >= 10 or i['ty'] in ('merge', 'red') and not a): continue
            if i['ty'] == 'law' and (not re.search('제기|판결|신청', i['t']) or re.search('취하', i['t'] + str(i.get('raw') or ''))): continue
            o = dict(k='lend' if i['ty'] == 'guar' and i['t'].startswith('금전') else i['ty'], d=d0, f=fx if fx > d0 else '', no=i['no'], t=i['t'][:70], a=round(a, 6) if a else None, pe=pe, pq=pq, e=e, who=(i.get('who') or '')[:40], sub=i.get('sub', ''), g=i.get('gk', ''))
            if o['k'] == 'merge':   # 여러 회사를 합치면 방식 칸에 다 적혀 있다 (진에어: 에어부산과 에어서울)
                m = ' '.join(str(z[1]) for z in i.get('raw', []) if len(z) > 1 and '방식' in z[0]); w = re.search(r'소멸(?:될 ?|되는 ?)?회사[^:：]{0,14}[:：]\s*([^※:：]{2,120}?)\s*(?:※|[-ㆍ·]\s*(?:존속|합병)|$)', m)
                L = [z for z in (re.sub(r'\([^)]*\)|㈜|주식회사|\s', '', z) for z in re.split(r',|，| 및 | 과 | 와 ', re.sub(r'\((?:주|유)\)', '', w[1]) if w else '')) if z]
                if len(L) > 1 and re.sub(r'\([^)]*\)|㈜|주식회사|\s', '', o['who']) in L and all(2 <= len(z) <= 24 and re.fullmatch(r'[\w&.-]+', z) for z in L): o['who'] = ', '.join(L)   # 소멸회사 칸에 여럿이 적혀 있고 공시의 상대가 그 안에 있을 때만
            if o['k'] == 'paid' and a:
                w = next((z for z in cap if abs(z[2] - a) <= a * .03), None)
                if w: o['done'] = w[0]
            E.append(o); n[o['k']] += 1
        # 같은 일을 두 번 낸 것 (이름과 금액이 같으면 나중 것)
        U = {}
        for o in sorted(E, key=lambda o: (max(o['d'], o['f']), o['no'])): U[o['k'], re.sub(r'\W', '', o['t'])[:24], o['a'], o['sub']] = o
        if any(o['k'] == 'merge' and (o['who'] or ',' in o['t']) for o in U.values()): U = {k: o for k, o in U.items() if not (o['k'] == 'merge' and not o['who'] and ',' not in o['t'])}   # 이름 없는 '회사 합병 결정'은 이름을 읽은 합병을 고친 것이다 (카카오, 알테오젠)
        E = sorted(U.values(), key=lambda o: -max(o['pe'] or 0, (o['pq'] or 0) / 4)); S = round(sum(z[2] for z in cap), 6); out = {}
        if E: out['ev'] = [[o[k] or '' for k in ('k', 'd', 'f', 'no', 'a', 'pe', 'pq', 'e')] + [o['t'][:46], o['who'][:40], o['sub'], o['g'], o.get('done', '')] for o in E[:8]]; [z.pop() for z in out['ev'] for _ in range(5) if not z[-1]]
        if S and eq and S >= eq * .1: out['cap'] = {k: v_ for k, v_ in dict(n=len(cap), a=S, pe=round(S / eq * 100, 1), ipo=int(ipo), L=cap[-6:]).items() if v_}; n['증자 합'] += 1; n['상장'] += ipo
        if out: O[c] = out
    json.dump({'asof': asof, 'co': O}, open(H + '/../src/bigafter.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print(asof, len(O), '곳', dict(n.most_common()))
if __name__ == '__main__': main(sys.argv[1].rstrip('/'))
