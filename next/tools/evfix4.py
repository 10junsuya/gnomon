#!/usr/bin/env python3
"""회사마다 공시(public/evx)를 본문으로 한 번 더 바로잡는다. evall.sh 에서 capeq.py 앞에 돈다. 돌릴 때마다 같은 결과가 나온다. AI 없음
① 같은 사건번호의 소송 제기가 여러 줄이면 마지막 것 하나로 (한국자산신탁 2024가합76544: 1,808억, 1,765억, 1,700억)   ② 1심 뒤의 항소, 상고를 새 소송처럼 적은 것에 이름을 붙임 (메리츠 566억)
③ 벌금이나 과징금을 내지 않게 된 것: fre 1 (한솔제지 1,426억 '납부 면제')   ④ 제목만 있던 생산 중단에 크기와 다시 시작할 날 (한솔제지 장항공장 2,718억, 11.87%)
⑤ 거둬들인 공시의 금액이 비면 앞 공시의 것 (탑런토탈솔루션 1,041억)   ⑥ 돈을 주고 산 것이 아니라 나눠 받은 지분: got 1 (솔브레인 Sun Fluoro)
python3 -B tools/evfix4.py <공시 폴더(events-doc-kr 이 든 곳)> [evx 폴더] [--count]"""
import collections, glob, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); CASE = re.compile(r'\b((?:19|20)\d\d ?[가-힣]{1,3} ?\d{2,8})'); n = collections.Counter(); ex = collections.defaultdict(list)
won = lambda s: int(re.sub(r'[^\d]', '', s) or 0); day = lambda s: re.sub(r'\D', '', s)[:8]; last = lambda i: max([(i['d'], i['no'])] + [(h[0], h[1]) for h in i.get('fix', []) if len(h) > 1])
body = lambda b: b.split('정정신고(보고)')[-1]
def case(b):
    """그 공시가 스스로 적은 사건번호 (사건번호 칸, 또는 사건 이름 옆)"""
    m = re.search(r'사건번호[^\n]{0,40}?((?:19|20)\d\d ?[가-힣]{1,3} ?\d{2,8})|\| ?((?:19|20)\d\d ?[가-힣]{1,3} ?\d{2,8}) ?(?:\||$)', b, re.M); return re.sub(r'\s', '', m[1] or m[2]) if m else ''
def one(t, X, D):
    I = X['i']; doc = lambda no: (D.get(no) or ['', '', ''])[2]; S = [i for i in I if i['ty'] == 'law' and re.match('소송 제기', i['t']) and not i.get('u')]
    G = collections.defaultdict(list)
    for i in S: c = case(body(doc(i['no']))); c and G[(c, i.get('sub', ''))].append(i)
    for (c, _), L in G.items():
        ap = lambda i: bool(re.search('항소|상고', i['t'] + ' '.join(r[1] for r in i.get('raw', [])))); L = [i for i in L if not ap(i)]
        if len(L) < 2: continue
        L.sort(key=last); z = L[-1]; fx = {h[1]: h for i in L for h in i.get('fix', []) if len(h) > 1}
        for i in L[:-1]: fx.setdefault(i['no'], [last(i)[0], i['no'], [], '']); I.remove(i)
        z['d'] = min(i['d'] for i in L); z['no0'] = min((i.get('no0') or i['no'] for i in L)); z['fix'] = sorted((h for h in fx.values() if h[1] != z['no0']), key=lambda h: (h[0], h[1])); z.setdefault('a0', L[0].get('a0', L[0].get('amt')))
        if all(re.fullmatch(r'\d{8}', str(i.get('old', ''))) for i in L if i.get('old')) and any(i.get('old') for i in L): z['old'] = min(str(i['old']) for i in L if i.get('old'))
        n['같은 사건을 하나로'] += len(L) - 1; ex['사건'].append((t, c, len(L)))
    for i in I:   # 합친 줄의 첫 날은 가장 이른 공시의 날, 처음 금액은 첫 고침 앞의 금액 (한국자산신탁 2025년 12월 31일 1,821억)
        if i['ty'] == 'law' and i.get('old') and str(i['old']) > i['d'] and len(i.get('fix', [])) > 1:
            i.pop('old'); v = next((won(r[1]) for h in i['fix'] if len(h) > 2 for r in h[2] if r[0].startswith('청구금액')), 0); n['합친 소송의 첫 날'] += 1
            if v: i['a0'] = v
    R = {case(body(doc(i['no']))): i for i in I if i['ty'] == 'law' and i['t'].startswith('판결')}
    for i in I:
        raw = lambda k: next((r[1] for r in i.get('raw', []) if r[0] == k), ''); b = doc(i['no'])
        if i['ty'] == 'law' and re.match(r'소송 제기(?!\()', i['t']) and b:
            q = raw('청구 내용'); m = re.search('항소인|상고인|항소를? ?제기|상고를? ?제기|항소취지|상고취지', q)
            if m: i['t'] = re.sub(r'^소송 제기', '소송 제기(상고)' if '상고' in m[0] else '소송 제기(항소)', i['t']); n['항소, 상고'] += 1; ex['항소'].append((t, i['no'], i['t'][:30]))
        if i['ty'] == 'law' and i['t'].startswith('벌금') and i.get('amt') and not i.get('fre') and b:
            z = body(b); m = re.search(r'(?:부과금액|부과명령|과징금)[^.\n|]{0,70}(?:납부)? ?(?:면제(?:되었|됨|받)|취소(?:되었|됨))', z)
            if m: i['fre'] = 1; n['내지 않게 된 과징금'] += 1; ex['면제'].append((t, i['no'], m[0][-60:]))
        if i['ty'] == 'etc' and b and re.search('생산|조업|가동|영업', i['t']) and (m := re.search(r'생산중단 ?분야 ?매출액 ?[:：]? ?([\d,]{8,})', b)):
            p = re.search(r'매출액 ?대비 ?(?:\(%\))? ?[:：]? ?([\d.]+)', b); w = re.search(r'생산중단 ?분야 ?[:：] ?([^\n|]{2,60}?) ?-', b); y = re.search(r'생산중단 ?사유 ?[:：] ?([^\n|]{2,60}?) ?-', b); s = re.search(r'생산중단 ?일자 ?[:：] ?([\d-]{8,10})', b); e = re.search(r'생산재개[^:：]{0,8}[:：] ?([\d-]{8,10})', b)
            if p and w: i.update({'ty': 'stop', 't': '생산중단, ' + w[1].strip(), 'amt': won(m[1]), 'pct': float(p[1]), 'of': '최근 매출', 'raw': [['내용', i['t']], *([['사유', y[1]]] if y else []), *([['중단한 날', s[1]]] if s else [])], **({'end': day(e[1])} if e else {})}); n['생산 중단에 크기'] += 1; ex['중단'].append((t, i['no'], i['t'], i['pct']))
        if i.get('off') and not i.get('amt') and not i.get('u') and i['ty'] in ('ma', 'sell', 'inv', 'paid', 'cb', 'merge'):
            for no in sorted({h[1] for h in i.get('fix', []) if len(h) > 1} | {i.get('no0', '')}, reverse=True):
                m = re.search(r'(?:양수가액|양도가액|취득금액|투자금액|처분금액|양수금액|양도금액|권면\(전자등록\)총액|권면총액)[^|\n]*\|(?:[^|\n]*\|)?\s*([\d,]{9,})', doc(no))
                if m: i['amt'] = won(m[1]); n['거둬들인 것의 금액'] += 1; ex['철회'].append((t, i['no'], i['amt'])); break
        if i['ty'] == 'con' and not i.get('amt') and b and 'fl' not in i:   # 금액을 공개하지 않은 계약: 글에 적힌 '매출의 10% 이상'
            m = re.search(r'매출액? ?(?:대비|의)? ?(?:약 ?)?([\d.]+) ?% ?이상', body(b)) or re.search(r'매출액? ?대비 ?(?:비율은? ?)?([\d.]+) ?% ?(?:를|을) ?(?:넘|초과)', body(b))
            if m and 1 <= float(m[1]) <= 100: i['fl'] = float(m[1]); n['금액 비공개, 크기만 적음'] += 1; ex['비공개'].append((t, i['no'], i['t'][:24], i['fl']))
        if i['ty'] in ('ma', 'sell') and i['t'].endswith((' 지분 취득', ' 지분 처분')) and re.search('영업 ?양[수도]', (D.get(i['no']) or ['', ''])[1]): i['t'] = re.sub(' 지분 취득$', ' 사업 양수', re.sub(' 지분 처분$', ' 사업 양도', i['t'])); n['지분이 아니라 사업'] += 1; ex['사업'].append((t, i['no'], i['t']))
        if i['ty'] == 'ma' and not i.get('got') and re.search(r'잔여 ?재산|청산[^.]{0,14}분배|현물 ?배당|해산[^.]{0,14}분배', raw('취득 방법')): i['got'] = 1; n['나눠 받은 지분'] += 1; ex['분배'].append((t, i['no'], raw('취득 방법')[:40]))
def main(a):
    src = a[0] if a and not a[0].startswith('-') else '/tmp/evk/src'; dir_ = next((x for x in a[1:] if not x.startswith('-')), H + '/../public/evx')
    for f in sorted(glob.glob(dir_ + '/*.js')):
        s = open(f, encoding='utf8').read(); p = s.index(']=') + 2; X, e = json.JSONDecoder().raw_decode(s[p:]); t = os.path.basename(f)[:-3]; k = json.dumps(X, ensure_ascii=False)
        if not re.search('"law"|"off"|"ma"|생산|조업|가동', k): continue
        try: D = json.load(gzip.open(f'{src}/events-doc-kr/{t}.json.gz'))
        except (OSError, EOFError): continue
        one(t, X, D)
        if json.dumps(X, ensure_ascii=False) != k and '--count' not in a: open(f, 'w', encoding='utf8').write(s[:p] + json.dumps(X, ensure_ascii=False, separators=(',', ':')) + s[p + e:])
    print('공시를 본문으로 바로잡음', dict(n)); '--count' in a and [print(k, len(v), v[:14]) for k, v in ex.items()]
if __name__ == '__main__': main(sys.argv[1:])
