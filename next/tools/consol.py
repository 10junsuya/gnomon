#!/usr/bin/env python3
"""받은 재무가 별도(개별)인데 이번 3분기보고서에는 연결 재무제표가 있는 회사를 연결로 바꾼다. 자회사가 새로 생겼는데 옛 구분대로 계속 받아 온 곳.
python3 tools/consol.py <보고서 원문 폴더>  → consol.json {종목코드: {now: 이번 석 달과 9월 말, cum: 올해 쌓인 것, end: 앞 사업연도 말 잔액, no}} (억 원)
앞 분기는 DART 주요 계정(data/kr/q-*.json, 연결이 있으면 연결)의 매출, 영업이익, 순이익, 자산, 부채, 자본으로 바꾼다. 거기 없는 칸(원가, 현금흐름 따위)은 별도와 섞이므로 비운다.
prokr.py 가 merge 를 부른다. 바꾼 뒤의 P.bas[종목코드] = 연결 숫자가 별도와 달라지는 첫 분기."""
import glob, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import fiscal; PATH = H + '/consol.json'
load = lambda: json.load(open(PATH, encoding='utf8')) if os.path.exists(PATH) else {}
SIX = ('rev', 'op', 'ni', 'assets', 'liab', 'eq'); IS = fiscal.IS; E = 1e8


def merge(raw, two, z, m, cols):
    """raw {달력 분기: {칸: 원}} 를 연결로 바꾼 새 표와, 기준이 바뀐 첫 분기. two 는 같은 꼴의 주요 계정"""
    near = lambda a, b: a is None or b is None or abs(a - b) <= max(.06 * E, abs(b) * .002); out = {}; LQ = '2026Q3'
    has = lambda q: any((two.get(q) or {}).get(k) is not None for k in SIX); L = sorted(q for q in set(raw) | {q for q in two if has(q)} if q <= LQ)
    same = {q: bool(raw.get(q)) and (all(near(raw[q].get(k), two[q].get(k)) for k in SIX) if has(q) else None) for q in L}
    last = max((q for q in L if q != LQ and same[q]), default=''); bas = next((q for q in L if q > last and has(q) and not same[q]), LQ)   # 별도와 연결이 같던 마지막 분기의 다음부터
    for q in L:
        r, T = raw.get(q), two.get(q)
        if q < bas and r and (same[q] is not False or all(T.get(k) is None or r.get(k) is None or abs(T[k] - r[k]) <= .02 * abs(T[k]) for k in ('rev', 'assets'))): out[q] = r   # 자회사가 없던 때: 별도가 곧 회사 전체
        else: out[q] = {k: T.get(k) if T and k in SIX else None for k in cols}
    o = out[LQ] = {k: None for k in cols}
    for k, v in z['now'].items(): o[k] = v * E
    Y = [q for q in out if fiscal.fis(q, m)[:4] == fiscal.fis(LQ, m)[:4] and q < LQ]
    for k in ('rev', 'op', 'ni'):   # 올해 앞 분기를 더한 것이 보고서의 누적과 다르면 다시 적은 것이다. 최근 1년을 잘못 더하지 않게 비운다
        v = [out[q].get(k) for q in Y]
        if k in z.get('cum', {}) and Y and None not in v and not abs(sum(v) + z['now'].get(k, 0) * E - z['cum'][k] * E) <= max(1 * E, .01 * abs(z['cum'][k] * E)):
            for q in Y: q >= bas and out[q].__setitem__(k, None)
    e = fiscal.cal(f"{int(fiscal.fis(LQ, m)[:4]) - 1}Q4", m)
    if e in out and e >= bas and out[e].get('assets') and near(out[e]['assets'], z.get('end', {}).get('assets', 0) * E):
        for k, v in z['end'].items():
            if out[e].get(k) is None: out[e][k] = v * E
    return out, bas


if __name__ == '__main__':
    import prioryear as Y
    FL = sys.argv[1] if len(sys.argv) > 1 else '/tmp/qkr/quarter-kr'; out = {}; FY = fiscal.load(); L3 = json.load(open(H + '/last3.json')); drop = []
    for g in sorted(glob.glob(H + '/../../data/kr/detail-*.json')):
        for c, v in json.load(open(g)).get('co', {}).items():
            f = f'{FL}/{c}.txt.gz'
            if 'q' not in v or v.get('fs') != '개별' or c[0] == '9' or c in L3['co'] or c in L3['cur'] or 'off' in FY.get(c, {}) or not os.path.exists(f): continue
            R, no = Y.filing(gzip.open(f, 'rt', errors='replace').read(), True); q = R.get('Q3', {})
            if not (q.get('assets') and any(len(q.get(k) or []) >= 4 for k in ('rev', 'op', 'ni'))): continue
            z = {'now': {}, 'cum': {}, 'end': {}, 'no': no.get('Q3')}
            for k, a in q.items():
                if k in IS and len(a) >= 4:
                    s = -1 if k in ('cogs', 'sga') and (a[1] or 0) < 0 else 1
                    if a[0] is not None or a[1] is not None: z['now'][k] = s * (a[0] or 0)   # 석 달 칸이 비고 누적만 있으면 0
                    if a[1] is not None: z['cum'][k] = s * a[1]
                elif k not in IS and a and a[0] is not None:
                    z['now'][k] = a[0]
                    if len(a) > 1 and a[1] is not None: z['end'][k] = a[1]
            n = z['now']
            if None not in (n.get('assets'), n.get('liab'), n.get('eq')) and abs(n['assets'] - n['liab'] - n['eq']) > max(1, .002 * n['assets']): drop.append(c); continue
            if None not in (n.get('rev'), n.get('cogs'), n.get('gp')) and abs(n['rev'] - n['cogs'] - n['gp']) > max(1, .005 * abs(n['rev'])): [n.pop(k) for k in ('cogs', 'gp')]
            out[c] = z
    json.dump(out, open(PATH, 'w'), ensure_ascii=False, separators=(',', ':')); print('별도에서 연결로 바꿀 곳', len(out), '셈이 안 맞아 뺀 곳', drop)
