#!/usr/bin/env python3
"""오늘 화면이 쓰는 자료 → public/today.js
python3 protoday.py <공시 목록이 있는 git 폴더> <deal.json.gz>
최근 45일에 나온 공시를 모두 담는다(고친 것, 거둬들인 것도 표시해서). 계약과 투자는 원문에서 읽은 금액과 매출 대비를 붙인다."""
import sys, os, re, json, gzip, subprocess, datetime
H = os.path.dirname(os.path.abspath(__file__)); PUB = H + '/../public/'
s = open(H + '/profind.py').read(); ns = {}; exec(s[s.index('EV = ['):s.index('# 말 묶음')], ns); EV = ns['EV']
EV = [('rep', '^(사업|반기|분기)보고서')] + EV
G, DEAL = sys.argv[1:3]; REF = 'origin/data-events-kr'
P = open(PUB + 'prokr.js').read(); CO = json.loads(P[P.index('{'):P.rindex('}') + 1])['co']
def git(*a): return subprocess.run(['git', '-C', G, *a], capture_output=True).stdout
F = sorted(f for f in git('ls-tree', '-r', '--name-only', REF).decode().split() if re.search(r'/list/[ABI]-\d{6}\.', f))
last = sorted({re.search(r'-(\d{6})\.', f)[1] for f in F})[-3:]; R = {}
for f in F:
    if re.search(r'-(\d{6})\.', f)[1] in last:
        for c, d, no, t, *_ in json.loads(gzip.decompress(git('show', f'{REF}:{f}'))):
            if c in CO: R[no + c] = (c, d, no, t)
asof = max(r[1] for r in R.values()); D = lambda x: datetime.date(int(x[:4]), int(x[4:6]), int(x[6:]))
frm = (D(asof) - datetime.timedelta(45)).strftime('%Y%m%d')
B = {}; UP = []; lim = (D(asof) + datetime.timedelta(180)).strftime('%Y%m%d')
for c, v in json.load(gzip.open(DEAL)).items():
    for x in v:
        for i, h in enumerate(x.get('hist') or [[x['date'], x['no'], x['amt'], x.get('end')]]): B[h[1]] = (x, h, (x.get('hist') or [None])[i - 1] if i else None)
        if c in CO and x['kind'] != 'end' and not x.get('lost') and not x.get('bad') and x.get('end') and asof < x['end'] <= lim: UP.append([c, x['end'], x['kind'], x.get('name') or '', x.get('who') or x.get('sub') or '', x['amt'], x.get('pct'), x['no']])
# 주요사항보고서는 금액이 자료로 따로 온다: 접수번호 → [금액, 비율, 내용, 상대, 정한 날, 시작, 끝, 앞 금액, 앞 끝, 무엇에 견준 비율]
def dd(s): m = re.search(r'(\d{4})\D+(\d{1,2})\D+(\d{1,2})', s or ''); return f'{m[1]}{int(m[2]):02d}{int(m[3]):02d}' if m else ''
def nn(s): s = re.sub(r'[,\s원]', '', s or ''); return float(s) if re.fullmatch(r'-?\d+(\.\d+)?', s) else None
def dot(s): s = dd(s); return f'{s[:4]}.{s[4:6]}.{s[6:]}' if s else ''
def j(*a): return ', '.join(x for x in a if x)
def price(k, s): v = nn(s); return f'{k} {int(v):,}원' if v else ''
def bond(k, vs): return lambda x: [nn(x.get('bd_fta')), nn(x.get(vs)), j(x.get('bdis_mthn'), price(*k(x)), f"만기 {dot(x.get('bd_mtd'))}" if dd(x.get('bd_mtd')) else ''), '', dd(x.get('bddd')), '', '', None, None, '주식 총수']
def paid(x):
    a = [nn(v) for q, v in x.items() if q.startswith('fdpp_')]; a = sum(v for v in a if v); n, o = nn(x.get('nstk_ostk_cnt')), nn(x.get('bfic_tisstk_ostk'))
    return [a or None, round(n / o * 100, 2) if n and o else None, j(x.get('ic_mthn'), f'새 주식 {int(n):,}주' if n else ''), '', '', '', '', None, None, '앞선 주식 수']
DT = {'cvbdIsDecsn': bond(lambda x: ('전환가', x.get('cv_prc')), 'cvisstk_tisstk_vs'), 'bdwtIsDecsn': bond(lambda x: ('행사가', x.get('ex_prc')), 'nstk_isstk_tisstk_vs'), 'exbdIsDecsn': bond(lambda x: ('교환가', x.get('ex_prc')), 'extg_tisstk_vs'), 'piicDecsn': paid,
      'tsstkAqDecsn': lambda x: [nn(x.get('aqpln_prc_ostk')), None, j(re.sub(r'\s+', ' ', x.get('aq_pp') or '')[:60], f"{int(nn(x['aqpln_stk_ostk'])):,}주" if nn(x.get('aqpln_stk_ostk')) else ''), '', dd(x.get('aq_dd')), dd(x.get('aqexpd_bgd')), dd(x.get('aqexpd_edd')), None, None, ''],
      'tsstkAqTrctrCnsDecsn': lambda x: [nn(x.get('ctr_prc')), None, '증권사에 맡겨 삼(신탁)', '', dd(x.get('bddd')), dd(x.get('ctr_pd_bgd')), dd(x.get('ctr_pd_edd')), None, None, ''],
      'tsstkDpDecsn': lambda x: [nn(x.get('dppln_prc_ostk')), None, j(re.sub(r'\s+', ' ', x.get('dp_pp') or '')[:60], f"{int(nn(x['dppln_stk_ostk'])):,}주" if nn(x.get('dppln_stk_ostk')) else ''), '', dd(x.get('dp_dd')), dd(x.get('dpprpd_bgd')), dd(x.get('dpprpd_edd')), None, None, ''],
      'bsnSp': lambda x: [nn(x.get('bsnsp_amt')), nn(x.get('sl_vs')), re.sub(r'\s+', ' ', x.get('bsnsp_rm') or '')[:80], '', dd(x.get('bddd')), dd(x.get('bsnspd')), '', None, None, '매출'],
      'otcprStkInvscrInhDecsn': lambda x: [nn(x.get('inhdtl_inhprc')), None, re.sub(r'\s+', ' ', x.get('inh_pp') or '')[:80], re.sub(r'\s+', ' ', x.get('dlptn_cmpnm') or '')[:40], dd(x.get('bddd')), '', '', None, None, '']}
DB = {}
for f, fn in DT.items():
    raw = git('show', f'{REF}:events-kr/detail/{f}.json.gz')
    for v in (json.loads(gzip.decompress(raw)).values() if raw else ()):
        for x in v['list']:
            if x['rcept_no'] >= frm:
                r = fn(x); r[0] = int(r[0]) if r[0] else None
                if r[0]: DB[x['rcept_no']] = r
T, TI, out = [], {}, []
for c, d, no, t in R.values():
    if d < frm: continue
    z = re.sub(r'\s|ㆍ|·', '', t); fix = bool(re.match(r'\[(기재|첨부)?(정정|추가|연장|변경)', z)); att = z.startswith(('[첨부정정]', '[첨부추가]'))
    b = re.sub(r'\)$', '', re.sub(r'^주요사항보고서\(', '', re.sub(r'^(\[[^\]]*\])+', '', z))); off = '철회' in z or '취소' in z
    k = next((k for k, r in EV if re.search(r, b)), 'x') if not re.search('해제|기간변경', b) or b.startswith('단일판매공급계약해지') else 'x'
    n = re.sub(r'\s+', ' ', re.sub(r'^(\[[^\]]*\])+', '', t)).strip(); n = re.sub(r'^주요사항보고서\((.+)\)$', r'\1', n).replace('ㆍ', '·')
    if n not in TI: TI[n] = len(T); T.append(n)
    r = [c, d, no, k, (1 if '자회사' in z else 0) | (2 if fix else 0) | (4 if off else 0) | (8 if att else 0), TI[n]]; e = B.get(no)
    if e:
        x, h, p = e; r.append([h[2] or x['amt'], x.get('pct') if (h[2] or x['amt']) == x['amt'] else (round(h[2] / x['base'] * 100, 2) if x.get('base') else None), x.get('name') or '', x.get('who') or '', x.get('sign') or '', x.get('start') or '', h[3] if len(h) > 3 and h[3] else x.get('end') or '', p[2] if p else None, p[3] if p and len(p) > 3 else None])
    elif no in DB: r.append(DB[no])
    out.append(r)
out.sort(key=lambda r: (r[1], r[2]), reverse=True); UP.sort(key=lambda r: r[1])
day = {}
for r in out: day[r[1]] = day.get(r[1], 0) + 1
json_ = json.dumps({'asof': asof, 'days': sorted(d for d, n in day.items() if n > 5), 'T': T, 'r': out, 'up': UP}, ensure_ascii=False, separators=(',', ':'))
open(PUB + 'today.js', 'w').write('window.PROTODAY=' + json_)
import collections
print('공시', len(out), '회사', len({r[0] for r in out}), '금액 있음', sum(len(r) > 6 for r in out), '다가오는 날', len(UP), 'KB', len(json_.encode()) // 1024); print(collections.Counter(r[3] for r in out).most_common(40)); print(sorted(day.items())[-8:])
print([(T[r[5]], r[4]) for r in out if r[3] == 'halt'][:6]); print([r for r in out if len(r) > 6 and r[6][7] and r[6][7] != r[6][0]][:4])
