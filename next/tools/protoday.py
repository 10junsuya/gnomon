#!/usr/bin/env python3
"""오늘 화면이 쓰는 자료 → public/today.js
python3 protoday.py <공시 목록이 있는 git 폴더> <deal.json.gz> [나올 파일]
최근 45일에 나온 공시를 모두 담는다(고친 것, 거둬들인 것도 표시해서). 금액과 상대는 proevx.py 가 원문 표와 구조화 자료에서 읽고,
차례 값과 까닭은 prosurp.py 가 셈한다. 읽지 못한 것은 비워 둔다.
한 줄 = [종목, 날, 번호, 종류, 표시, 제목 번호, 읽은 칸 또는 0, [차례 값, 까닭 [이름, 수], 처음 공시 번호]]
읽은 칸 = [금액, 비율, 내용, 상대, 정한 날, 시작, 끝, 앞판 금액, 앞판 끝, 무엇에 견준 비율, 고친 것 [이름, 앞, 뒤]...]"""
import sys, os, re, json, gzip, subprocess, datetime, collections, tempfile
H = os.path.dirname(os.path.abspath(__file__)); PUB = H + '/../public/'; sys.path.insert(0, H)
import proevx as V, prosurp as S
s = open(H + '/profind.py').read(); ns = {}; exec(s[s.index('EV = ['):s.index('# 말 묶음')], ns); EV = [('rep', '^(사업|반기|분기)보고서')] + ns['EV']
G, DEAL = sys.argv[1:3]; OUT = sys.argv[3] if len(sys.argv) > 3 else PUB + 'today.js'
P = open(PUB + 'prokr.js').read(); CO = json.loads(P[P.index('{'):P.rindex('}') + 1])['co']
if os.path.isdir(G + '/events-kr'): RAW = G          # 이미 풀어 둔 폴더
else:
    TMP = tempfile.TemporaryDirectory(); RAW = TMP.name
    for ref in ('events-kr', 'events-doc-kr'):
        a = subprocess.Popen(['git', '-C', G, 'archive', f'origin/data-{ref}', ref], stdout=subprocess.PIPE); subprocess.run(['tar', '-x', '-C', RAW], stdin=a.stdout, check=True); a.wait()
D = lambda x: datetime.date(int(x[:4]), int(x[4:6]), int(x[6:]))
by, det = V.load(RAW + '/events-kr', RAW + '/events-doc-kr'); R = {}
import glob
for f in sorted(glob.glob(RAW + '/events-kr/list/A-*.json.gz'))[-3:]:
    for c, d, no, t, *_ in json.load(gzip.open(f)):
        if c in CO: R[no + c] = (c, d, no, t)
for c, L in by.items():
    if c in CO:
        for r in L: R[r[2] + c] = tuple(r[:4])
asof = max(r[1] for r in R.values()); frm = (D(asof) - datetime.timedelta(45)).strftime('%Y%m%d'); R = {k: r for k, r in R.items() if r[1] >= frm}
UP = []; lim = (D(asof) + datetime.timedelta(180)).strftime('%Y%m%d')
for c, v in json.load(gzip.open(DEAL)).items():
    for x in v:
        if c in CO and x['kind'] != 'end' and not x.get('cut') and not x.get('lost') and not x.get('bad') and x.get('end') and asof < x['end'] <= lim: UP.append([c, x['end'], x['kind'], x.get('name') or '', x.get('who') or x.get('sub') or '', x['amt'], x.get('pct'), x['no']])
# 회사마다: 읽은 칸(고친 판마다)과, 그 회사가 그 일을 몇 번 했나
hist = collections.defaultdict(list); PER = {}; big = collections.defaultdict(list); born = {}; cnt = collections.Counter(); live = {r[0] for r in R.values()}
for c, L in by.items():
    if c not in CO: continue
    born[c] = min(r[1] for r in L)
    for r in L:
        k = V.kind(r[3])
        if k and not V.isfix(r[3]): hist[c, k].append(r[1])
    if c in live:
        per = {}; it, *_ = V.company(L, V.docs(RAW + '/events-doc-kr', c), det.get(c, {}), per); PER[c] = per
        for i in it:
            if i.get('amt') and not i.get('off'): big[c, i['ty']].append((i['amt'], i['no'], i.get('no0', i['no'])))
Y0 = (D(asof) - datetime.timedelta(365 * 5)).strftime('%Y%m%d'); yrs = {c: max(.5, min(5, V.days(b, asof) / 365)) for c, b in born.items()}
rate = {}
for (c, k), L in hist.items(): rate[k] = rate.get(k, 0) + sum(d >= Y0 for d in L)
rate = {k: v / sum(yrs.values()) for k, v in rate.items()}
MORE = {'own': 'ownc', 'pledge': 'pledge', 'cbback': 'cbback', 'unbuy': 'unbuy', 'etc': 'etc', 'plan': 'plan', 'loss': 'loss', 'coco': 'coco', 'guar': 'lend', 'sell': 'disp', 'mkt': 'late0', 'perf': 'perf', 'stop': 'stop', 'law': 'law', 'reorg': 'reorg', 'div': 'div', 'refix': 'refix', 'inv': 'fac', 'cb': 'cb', 'buy': 'buy'}
TY = {'own': 'own', 'red': 'red', 'reorg': 'reorg', 'fraud': 'fraud', 'mgmt': 'mkt', 'halt': 'mkt', 'late': 'mkt', 'merge': 'merge', 'split': 'merge', 'stop': 'stop', 'law': 'law', 'paid': 'paid', 'cb': 'cb', 'bw': 'cb', 'eb': 'cb', 'con': 'con', 'end': 'end', 'fac': 'inv', 'acq': 'ma', 'disp': 'sell', 'div': 'div', 'free': 'free', 'buy': 'buy', 'burn': 'burn', 'sell': 'give', 'ceo': 'ceo', 'loan': 'loan', 'guar': 'guar', 'refix': 'refix', 'tech': 'con'}
T, TI, out = [], {}, []
for c, d, no, t in R.values():
    z = re.sub(r'\s|ㆍ|·', '', t); fix = bool(re.match(r'\[(기재|첨부)?(정정|추가|연장|변경)', z)); att = z.startswith(('[첨부정정]', '[첨부추가]'))
    b = re.sub(r'\)$', '', re.sub(r'^주요사항보고서\(', '', re.sub(r'^(\[[^\]]*\])+', '', z))); off = bool(V.gone(V.kind(t) or 'x', t))
    k = next((k for k, r in EV if re.search(r, b)), 'x') if not re.search('해제|기간변경', b) or b.startswith('단일판매공급계약해지') else 'x'
    ty = V.kind(t) or TY.get(k)   # 제목 꼴이 달라 갈래를 못 읽어도 사건 종류는 안다 (최대주주등소유주식변동신고서(최대주주변경시) 등). 차례 값이 비면 맨 끝으로 가 버린다
    if k == 'x' and ty in MORE: k = MORE[ty]
    n = V.plain(t)
    if n not in TI: TI[n] = len(T); T.append(n)
    q = PER.get(c, {}).get(no) or {}; r = q.get('r'); off = off or bool(q.get('off')); sub = V.issub(t); e = 0
    if r:
        raw = {a: b for a, b in r.get('raw', [])}; det_ = [raw['법원이 한 일']] if raw.get('법원이 한 일') else [(f'{a} {v}' if a in ('전환가액', '교환가액', '행사가액', '바뀌기 전') else v) for a, v in r.get('raw', []) if a in ('전환가액', '교환가액', '행사가액', '자금 용도', '목적', '취득 목적', '처분 목적', '투자 목적', '매도 목적', '무엇에서', '바꿀 수 있는 주식', '사유', '내용', '판결 내용', '방식', '바뀌기 전')][:1]
        e = [int(r['amt']) if r.get('amt') else None, r.get('pct') if r.get('of') else None, r['t'] + (f'. {V.tidy(det_[0], 60)}' if det_ and k not in ('con', 'end') else ''), r.get('who') or '', '', r.get('s') or '', r.get('end') or '', int(q['a']) if q.get('a') else None, q.get('e') or None, r.get('of') or '']
        if raw.get('법원이 한 일'): e[0] = e[1] = e[7] = None   # 없어진 판결의 금액을 새로 물 돈처럼 보이지 않는다 (이오플로우 994억)
    fx = [f for f in q.get('fix') or [] if f[2]][:3]
    if fx or q.get('why'):
        if not e: e = [None, None, '', '', '', '', '', None, None, '']
        e += [fx, q.get('why') or '']
    m = None
    if k not in ('x', 'rep') and ty:
        a0 = q.get('a'); a = e[0] if e else None; H_ = [x for x in hist.get((c, ty), []) if Y0 <= x < d]; B = [x for x in big.get((c, ty), [])]; top = len(B) if a and not fix and B and a >= max(x[0] for x in B) and no in (max(B)[1], max(B)[2]) else 0
        note = ('proc', -2.6) if re.search('병합|변경상장|무상증자|주식배당|액면', b) and ty == 'mkt' else ('delist', 1.2) if re.search('상장폐지|실질심사|개선기간', b) else ('fight', 1.2) if '경영권분쟁' in b else ('spare', -1.8) if '미지정' in b else ('worry', .2) if re.search('우려|예고', b) else ('ownc', .2) if k == 'ownc' and '양수도' in b else ''
        sc, why = S.score(ty, sub, fix, off, len(H_), yrs[c], rate.get(ty, .1), e[1] if e and not (sub and '주식' in str(e[9] or '')) else None, a / a0 if a and a0 else None, 1, top, note, a)
        if '미만의청구' in b: sc = round(sc - 1, 2)
        m = [sc, why or 0, q.get('root', no) if q.get('root', no) != no else 0]
    row = [c, d, no, k, (1 if sub else 0) | (2 if fix else 0) | (4 if off else 0) | (8 if att else 0), TI[n]]
    if m: row += [e, m]
    elif e: row.append(e)
    out.append(row)
out.sort(key=lambda r: (r[1], r[2]), reverse=True); UP.sort(key=lambda r: r[1])
day = collections.Counter(r[1] for r in out)
lack = [r for r in out if r[3] not in ('x', 'rep') and len(r) < 8]
if lack: raise SystemExit(f'차례 값이 없는 줄 {len(lack)}: {lack[:3]}')
json_ = json.dumps({'asof': asof, 'days': sorted(d for d, n in day.items() if n > 5), 'T': T, 'r': out, 'up': UP}, ensure_ascii=False, separators=(',', ':'))
open(OUT, 'w').write('window.PROTODAY=' + json_)
n = collections.Counter(r[3] for r in out); h = collections.Counter(r[3] for r in out if len(r) > 6 and r[6] and r[6][2]); print('공시', len(out), '회사', len({r[0] for r in out}), '다가오는 날', len(UP), 'KB', len(json_.encode()) // 1024); print({k: f'{h[k]}/{v}' for k, v in n.most_common()}); print(sorted(day.items())[-3:])
