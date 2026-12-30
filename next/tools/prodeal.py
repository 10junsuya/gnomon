#!/usr/bin/env python3
"""수주(공급계약)와 시설투자를 공시 원문의 정해진 표에서 읽는다. 모든 한국 회사, AI 없음.

- 코스피와 코스닥의 표 모양, 자회사 공시, 해지, 고친 공시를 읽는다. 고친 공시는 뒤쪽의 새 본문만 읽는다.
- 스스로 검산한다: 금액 ÷ 최근 매출(자기자본)이 공시에 적힌 % 와 맞아야 ok. 안 맞으면 bad 에 까닭을 적고 화면에 쓰지 않는다.
- 같은 계약을 고친 공시는 한 줄로 묶는다(두 번 세지 않는다). 해지는 원래 계약을 찾아 붙인다.
쓰는 법: python3 prodeal.py <events-doc-kr 폴더> <나올 파일.json.gz>
"""
import collections, glob, gzip, json, os, re, sys

sq = lambda t: re.sub(r'\s|ㆍ|·|,', '', t or '')
EMPTY = {'', '-', '해당사항없음', '해당없음', '미정', '-원'}


def money(s):
    s = (s or '').strip()
    m = re.fullmatch(r'[₩\\]?\s*(-?[\d,]+)(?:\.\d+)?\s*원?', s)
    return int(m[1].replace(',', '')) if m and re.search(r'\d', m[1]) else None


def pct(s):
    m = re.fullmatch(r'\s*(-?[\d,]+(?:\.\d+)?)\s*%?\s*', s or ''); return float(m[1].replace(',', '')) if m else None


def day(s):
    m = re.search(r'(\d{4})\D{1,3}(\d{1,2})\D{1,3}(\d{1,2})', s or ''); return f'{m[1]}{int(m[2]):02d}{int(m[3]):02d}' if m else ''


def rows(x):
    return [[c.strip() for c in l.split(' | ')] for l in x.split('\n')]


HEAD = re.compile(r'^(단일판매공급계약(체결|해지)?|신규시설투자등?)(\(.*\))?$')


def body(x):
    """제목 줄이 여러 번 나오면 맨 뒤 것부터가 새 본문"""
    R = rows(x); k = [i for i, r in enumerate(R) if len(r) == 1 and HEAD.match(sq(r[0])) and i > 0]
    return R[k[-1]:] if k else R[1:], (R[:k[-1]] if k else [])


lab = lambda c: sq(re.sub(r'^[\s\-※]*(\d+\.)?[\s\-]*', '', c))


def field(R, *names, start=False, sec=None):
    for n in names:
        for r in R:
            if len(r) < 2 or (sec and not any(sec in lab(c) for c in r[:1])): continue
            for c in r[:-1]:
                l = lab(c)
                if (l == n or (start and l.startswith(n))) and lab(r[-1]) != l: return r[-1]
    return None


def clean(s):
    s = re.sub(r'\s+', ' ', s or '').strip(); return '' if sq(s) in EMPTY else s


def read(code, no, date, title, x):
    t = sq(title); kind = 'end' if '해지' in t else 'order' if '공급계약' in t else 'invest'
    R, before = body(x); d = dict(code=code, no=no, date=date, kind=kind, fix='정정' in t or '첨부' in t)
    m = re.search(r'(?:자회사인|종속회사인) \| ([^|\n]+)', x)
    if m: d['sub'] = m[1].strip()
    if kind == 'invest':
        d['name'] = clean(field(R, '투자대상')) or clean(field(R, '투자구분')); d['why'] = clean(field(R, '투자목적')); base = '자기자본(원)'
        a = field(R, '투자금액(원)', '투자금액'); b = field(R, '자기자본(원)', '자기자본'); p = field(R, '자기자본대비(%)', '자기자본대비')
        d['sign'] = day(field(R, '이사회결의일(결정일)', '이사회결의일', '결정일', start=True)); per = '투자기간'
    else:
        d['name'] = clean(field(R, '체결계약명', '해지계약명', '세부내용')) or clean(field(R, '판매공급계약내용', '판매공급계약구분', '판매공급계약해지구분', '판매공급계약해지내용'))
        d['who'] = clean(field(R, '계약상대', '계약상대방')); d['where'] = clean(field(R, '판매공급지역')); d['rel'] = clean(field(R, '회사와의관계'))
        a = field(R, '계약금액총액(원)', '계약금액(원)', '확정계약금액', '해지금액(원)', '해지금액', '계약금액'); b = field(R, '최근매출액(원)', '최근매출액', sec='계약내역') or field(R, '최근매출액(원)', '최근매출액', sec='해지내역')
        p = field(R, '매출액대비(%)', '매출액대비'); d['sign'] = day(field(R, '계약(수주)일자', '해지일자', '계약(수주)일')); per = '계약기간'
        c = field(R, '조건부계약금액'); d['cond'] = money(c) or 0
        if kind == 'end': d['why'] = clean(field(R, '해지주요사유', '해지사유'))
    d['amt'], d['base'], d['pct'] = money(a), money(b), pct(p)
    d['start'], d['end'] = day(field(R, '시작일', sec=per)), day(field(R, '종료일', sec=per))
    hold = clean(field(R, '유보기한')); d['hold'] = day(hold) if hold else ''
    first = [day(q) for r in before if '제출일' in sq(' '.join(r[:-1])) for q in re.findall(r'\d{4}\D{1,3}\d{1,2}\D{1,3}\d{1,2}', r[-1])]
    d['first'] = min(first) if first else ''
    for r in before if d['fix'] else []:   # 정정표가 말하는 고치기 전 금액과 끝나는 날. 어느 공시를 고친 것인지 찾는 열쇠
        if len(r) < 3: continue
        l = sq(' '.join(r[:-2]))
        if re.search('(계약|투자)금액', l + sq(r[-2])[:12]) and not re.search('조건부|해지|선급|최초|기존|공시유보', l) and not re.match('(매출액|자기자본|최근)', l):   # 한 칸에 '계약금액(원) 매출액대비(%) | 1,402,370,333,636 50.2'처럼 둘을 적기도 한다
            q = re.search(r'\d{1,3}(?:,\d{3}){2,}|\d{7,}', r[-2]); v = int(q[0].replace(',', '')) if q else None if not re.fullmatch(r'\s*-?\s*(?:원)?\s*', r[-2]) else 0
            if v is not None: d.setdefault('wa', v or '-')
        if '계약명' in l: d.setdefault('wn', clean(r[-2]))
        if '계약상대' in l and '관계' not in l: d.setdefault('ww', clean(r[-2]))
        if '종료일' in l and '유보' not in l: d.setdefault('we', day(r[-2]) or '-')
    if d['amt'] is None: d['bad'] = '금액을 숨김' if (hold or sq(a) in EMPTY or a is None) else '금액 모양이 다름: ' + str(a)[:40]
    elif not d['base'] or d['pct'] is None: d['bad'] = '검산할 값이 없음'
    else:
        q = d['amt'] / d['base'] * 100; ok = abs(q - d['pct']) <= max(.06, d['pct'] * .006) or int(q) == d['pct'] or int(q * 10) / 10 == d['pct']   # 30.8%를 '30'이나 '30.8'로 내려 적은 것 (AP위성)
        if not ok and 1 / 12 < q / max(d['pct'], .01) < 12:   # 비율 칸이 어긋나도 확정 계약금액과 총액이 같으면 금액은 맞다
            g = lambda w: next((money(l.split('|')[-1]) for l in reversed(x.split('\n')) if re.search(w, sq(l.rsplit('|', 1)[0])) and re.search(r'\d', l.rsplit('|', 1)[-1])), None); ok = d['amt'] == g(r'확정계약금액') == g(r'계약금액총액')
        if not ok: d['bad'] = f'검산이 안 맞음: 셈 {q:.2f}% / 적힌 값 {d["pct"]}%'
    if not d['name']: d['bad'] = d.get('bad') or '이름이 없음'
    return {k: v for k, v in d.items() if v not in ('', None, False) or k in ('amt',)}


nk = lambda s: re.sub(r'[^가-힣a-z0-9]', '', (s or '').lower())


same = lambda a, b: bool(nk(a) and nk(b)) and (nk(a) in nk(b) or nk(b) in nk(a))


def belongs(o, d):
    """해지 d 가 계약 o 의 것인가. 이름만 같은 계약이 여럿이라(전기차 배터리 공급계약) 시작일, 상대, 금액을 같이 본다. 6점부터 붙인다"""
    H = [h[2] for h in o.get('hist', []) if h[2]] + [o.get('amt')]; a = d.get('amt'); st = bool(o.get('start')) and o.get('start') == d.get('start'); eq = bool(a) and a in H
    if (o['date'] > d['date'] and not o.get('lost')) or not (st or eq): return 0
    if o.get('who') and d.get('who') and not same(o['who'], d['who']) and not (st and nk(o.get('name')) == nk(d.get('name'))): return 0
    if a and any(H) and a > max(h for h in H if h) * 1.05 and not st: return 0
    return 4 * st + 4 * eq + 3 * same(o.get('who'), d.get('who')) + 2 * (nk(o.get('name')) == nk(d.get('name'))) + 2 * (bool(d.get('end')) and d.get('end') in [o.get('end')] + [h[3] for h in o.get('hist', [])])


def link(L):
    """한 회사의 공시를 날짜순으로. 고친 공시는 원래 줄에 합치고, 해지는 원래 계약에 붙인다"""
    out = []; L = sorted(L, key=lambda d: (d['date'], d['no']))
    for d in L:
        old = [o for o in out if o['kind'] == ('order' if d['kind'] == 'end' else d['kind']) and (o.get('sub') == d.get('sub') or d.get('fix') and bool(o.get('sub')) and bool(d.get('sub')))]
        if d['kind'] == 'end':
            hit = max(((belongs(o, d), i, o) for i, o in enumerate(old) if not o.get('cut')), key=lambda z: z[:2], default=(0, 0, None))
            if hit[0] >= 6: hit[2]['cut'] = [d['date'], d['no'], d.get('amt'), d.get('why', '')]; continue
            out.append(d); continue
        if d.get('fix'):
            seen = lambda o: d.get('first') and (o['date'] == d['first'] or d['first'] in [h[0] for h in o.get('hist', [])] or o.get('first') == d['first'])
            score = lambda o: 4 * bool(seen(o)) + 2 * (nk(o.get('name')) == nk(d.get('wn', d.get('name')))) + (o.get('sign') == d.get('sign') and bool(d.get('sign'))) + (o.get('start') == d.get('start') and bool(d.get('start'))) + (o.get('amt') == d.get('amt') and d.get('amt') is not None) + (nk(o.get('who')) == nk(d.get('ww', d.get('who'))) and bool(d.get('who')))
            def fits(o):
                """정정표와 앞판이 맞는가. 금액을 고쳤다고 적었으면 앞판의 금액이 '정정 전'과 같고, 안 적었으면 금액이 그대로여야 한다. 끝나는 날도 마찬가지"""
                near = lambda a, b: (a or 0) == (b or 0) or bool(a and b) and abs(a - b) <= max(2, abs(b) * 1e-6)
                am = near(o.get('amt'), 0 if d['wa'] == '-' else d['wa']) if 'wa' in d else near(o.get('amt'), d.get('amt')); en = (o.get('end') or '-') == d['we'] if 'we' in d else (o.get('end') or '') == (d.get('end') or '')
                return 2 * am + en
            c = [(fits(o), score(o), i, o) for i, o in enumerate(old)]; c = [z[1:] for z in c if z[1] >= 4 and (z[3].get('sub') == d.get('sub') or z[0] == 3 and seen(z[3])) and (z[0] == 3 or z[0] == 2 and seen(z[3]) or z[0] == 1 and seen(z[3]) and nk(z[3].get('name')) == nk(d.get('name')) and same(z[3].get('who'), d.get('who')) and sum(bool(seen(o)) for o in old) == 1)]
            if c:
                o = max(c, key=lambda z: z[:2])[2]; cont = o.get('cont') or o.get('lost'); gap = o.get('gap') or int(bool(o.get('end')) and 'we' in d and d['we'] not in ('-', o['end']))   # 정정표의 '정정 전' 끝나는 날이 앞판과 다르면 그 사이의 공시를 못 받은 것
                h = o.get('hist', [[o['date'], o['no'], o.get('amt'), o.get('end', '')]]) + [[d['date'], d['no'], d.get('amt'), d.get('end', '')]]
                keep = o['date'], o['no'], o.get('first', ''); cut = o.get('cut'); o.clear(); o.update(d); o['hist'] = h; o['date'], o['no'] = keep[0], keep[1]
                if keep[2]: o['first'] = keep[2]
                if cut: o['cut'] = cut
                if gap: o['gap'] = 1
                if cont: o['cont'] = 1   # 묶음이 정정 공시에서 시작함: 처음 공시를 못 받아 몇 번 바뀌었는지 셀 수 없음
                [o.pop(k, 0) for k in ('fix', 'wa', 'we', 'wn', 'ww')]; continue
            d['lost'] = 1   # 처음 공시가 받은 자료에 없음(2021년 앞이거나 아직 못 받음)
        out.append(d)
    for d in out: [d.pop(k, 0) for k in ('wa', 'we', 'wn', 'ww')]
    # 해지와 같은 날이나 뒤에 고친 공시만 받은 계약: 다 묶은 뒤 한 번 더 찾는다
    for d in [x for x in out if x['kind'] == 'end']:
        hit = max(((belongs(o, d), i, o) for i, o in enumerate(out) if o['kind'] == 'order' and not o.get('cut') and o.get('sub') == d.get('sub')), key=lambda z: z[:2], default=(0, 0, None))
        if hit[0] >= 9: hit[2]['cut'] = [d['date'], d['no'], d.get('amt'), d.get('why', '')]; out.remove(d)
    return out


def main(src, dst):
    by, bad, n = collections.defaultdict(list), collections.Counter(), collections.Counter(); seen = set()
    for f in sorted(glob.glob(src + '/*.json.gz')):
        code = os.path.basename(f)[:-8]
        for no, (dt, title, x) in json.load(gzip.open(f)).items():
            t = sq(title)
            if no in seen or not re.search('공급계약(체결|해지)|시설투자', t) or '거래정지' in t: continue
            seen.add(no); d = read(code, no, dt, title, x); by[code].append(d); n[d['kind']] += 1
            if d.get('bad'): bad[d['kind'], re.sub(r'[:].*', '', d['bad'])] += 1
    out = {c: link(l) for c, l in by.items()}
    with gzip.open(dst, 'wt') as g: json.dump(out, g, ensure_ascii=False, separators=(',', ':'))
    print('공시', dict(n), '회사', len(out)); print('못 쓰는 것', dict(bad)); A = [d for l in out.values() for d in l]
    print('묶은 뒤', collections.Counter(d['kind'] for d in A), '고친 적 있음', sum('hist' in d for d in A), '처음 공시 없음', sum('lost' in d for d in A), '해지 붙음', sum('cut' in d for d in A))
    return out


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
