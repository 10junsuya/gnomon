#!/usr/bin/env python3
"""회사가 이번 분기보고서에 다시 적은 "지난해 같은 기간" 손익을 읽는다 → tools/prior.json. 그다음 prokr.py 가 읽어 public/prokr.js 의 was 칸에 넣는다.
python3 prior.py [보고서 글 폴더]   글은 <종목코드>.txt.gz, 첫 줄에 "분기보고서 (2026.09) | 접수 … | …rcpNo=접수번호"
믿는 조건: ① 줄에 숫자가 딱 넷(이번 석 달, 이번 누적, 지난해 석 달, 지난해 누적) ② 앞의 둘이 우리가 DART 자료로 받은 석 달 값과 0.2% 안에서, 세 분기 합과 15% 안에서 같음
③ 매출-원가=총이익, 총이익-판관비=영업이익이 지난해 칸에서도 맞음(셋이 다 있을 때). 하나라도 어긋난 줄은 버린다. 까닭은 적지 않는다."""
import gzip, json, os, re, sys, glob
H = os.path.dirname(os.path.abspath(__file__)); SRC = sys.argv[1] if len(sys.argv) > 1 else '/tmp/filings-kr'
s = open(H + '/../public/prokr.js').read(); J = json.loads(s[s.index('{'):s.rindex('}') + 1]); P, Q = J['co'], J['Q']; FY = J.get('fy', {}); ix = {k: i for i, k in enumerate(J['cols'])}
PRE = r'^(?:[ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩIVX\d]+ ?\.)? ?'
PAT = {'rev': r'(?:매출액? ?(?:및|과) ?기타 ?(?:영업)?수익|매출액|수익 ?\(매출액\)|매출|영업수익|수익)', 'cogs': r'매출원가', 'gp': r'매출총이익', 'sga': r'판매비와 ?(?:일반)?관리비', 'op': r'영업 ?(?:이익|손실|손익)', 'ni': r'(?:연결 ?)?(?:당기|분기|당분기) ?(?:연결 ?)?순(?:이익|손실|손익)'}
END = r'(?: ?\([^|)]*\))*(?: ?\(주[^|]*)? ?\|'
def num(z):
    z = z.strip(); t = re.sub(r'[,\s()△▲−-]', '', z)
    return (-1 if re.match(r'[(△▲−-]', z) else 1) * float(t) if re.fullmatch(r'\d+(\.\d+)?', t) else None
def row(c, q): x = P[c]; i = Q.index(q) - x[6]; return x[7][i] if 0 <= i < len(x[7]) else None
def read(c, text):
    """{칸: (지난해 석 달, 지난해 누적)} 억 원"""
    now = row(c, '2026Q3'); r3 = [row(c, f'2026Q{i}') for i in (1, 2, 3)]; out = {}
    if not now: return out
    for k, p in PAT.items():
        v = now[ix[k]]
        if v is None or abs(v) < .5: continue
        cum = None if c in FY or c in J.get('bas', {}) or any(r is None or r[ix[k]] is None for r in r3) else sum(r[ix[k]] for r in r3)
        for m in re.finditer(PRE + p + END + r'.*$', text, re.M):
            a = [num(z) for z in m.group(0).split('|')[1:]]; a = [z for z in a if z is not None]
            if len(a) != 4 or a[0] == 0: continue
            for u in (1e8, 1e5, 1e2, 1):
                g = a[0] / u
                if abs(abs(g / v) - 1) < .002 or abs(abs(g) - abs(v)) < .06:
                    f = (1 if g * v > 0 else -1) / u
                    if cum is None or abs(a[1] * f - cum) <= max(.3, abs(cum) * .15): out[k] = (a[2] * f, a[3] * f)   # 올해 앞 분기도 고쳐 적은 회사가 있어 누적은 넉넉히 본다
                    break
            if k in out: break
    # 매출 줄의 이름이 낯설어 못 읽었으면 매출원가 + 매출총이익. 올해 칸에서 그 셈이 맞을 때만 (SK)
    if 'rev' not in out and 'cogs' in out and 'gp' in out and now[ix['rev']] and all(now[ix[k]] is not None for k in ('cogs', 'gp')) and abs(now[ix['cogs']] + now[ix['gp']] - now[ix['rev']]) <= max(1, now[ix['rev']] * .001): out['rev'] = tuple(a + b for a, b in zip(out['cogs'], out['gp']))
    for j in (0, 1):   # 지난해 칸의 셈이 안 맞으면 매출과 영업이익, 순이익만 남긴다
        if all(k in out for k in ('rev', 'cogs', 'gp')) and abs(out['rev'][j] - out['cogs'][j] - out['gp'][j]) > max(1, abs(out['rev'][j]) * .005): [out.pop(k, None) for k in ('cogs', 'gp', 'sga')]
        if all(k in out for k in ('gp', 'sga', 'op')) and abs(out['gp'][j] - out['sga'][j] - out['op'][j]) > max(1, abs(out['gp'][j]) * .005): out.pop('sga', None)
    return out
if __name__ == '__main__':
    R, n, head = {}, 0, 0
    for f in sorted(glob.glob(SRC + '/*.txt.gz')):
        c = os.path.basename(f)[:-7]
        if c not in P or 'off' in FY.get(c, {}): continue
        try: t = gzip.open(f, 'rt', errors='ignore').read()
        except (OSError, EOFError): print('못 엶', c); continue
        n += 1; h = re.search(r'(?:분기|반기)보고서 \(2026\.09\).*?rcpNo=(\d{14})', t[:400])
        if not h: continue
        head += 1; r = read(c, t)
        if 'rev' in r or 'op' in r: R[c] = {'q': '2025Q3', 'no': h[1], 'v': {k: [round(x, 4 if abs(x) < 10 else 2) for x in v] for k, v in r.items()}}
    json.dump(R, open(H + '/prior.json', 'w'), ensure_ascii=False, separators=(',', ':')); print('보고서', n, '3분기보고서', head, '읽힌 회사', len(R), '칸', sum(len(r['v']) for r in R.values()))
