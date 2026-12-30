#!/usr/bin/env python3
"""회사를 사고판 공시 원문에서 상대 회사의 형편을 읽는다 → tools/evdeal.json   (tools/bigev.mjs 가 읽어 질문과 대본에 쓴다)
python3 tools/evdeal.py [공시 원문이 든 git 저장소]     원문은 events-doc-kr/<종목>.json.gz {접수번호: [날짜, 이름, 글]}
{접수번호: {r 회사와의 관계, f [연도, 자산, 부채, 자본, 매출, 순이익 (억 원), 감사의견], rh 회생절차를 밟는 회사 1, cv 받을 돈을 주식으로 바꾸는 것 1, nw 새 돈을 넣는 것(증자) 1, es 새로 세우는 회사 1, gp 넣은 돈으로 다른 회사를 사는 것 1, sh [이번에 받는 주식 수, 그 뒤 가진 주식 수, 공시에 적은 발행주식 총수], ik 돈이 아니라 자산을 넘기는 것 1, pr 되팔 권리를 우리가 가짐 1, pd 되사 줄 의무를 우리가 짐 1}}
없거나 단위를 모르면 넣지 않는다."""
import glob, gzip, json, os, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); G = sys.argv[1] if len(sys.argv) > 1 else '/tmp/evk/events-doc-kr.git'
UN = {'원': 1e8, '천원': 1e5, '백만원': 1e2, '억원': 1.0}
def num(z):
    z = re.sub(r'[,\s]', '', z); m = re.fullmatch(r'[(△▲−-]?(\d+(?:\.\d+)?)\)?', z)
    return None if not m else (-1 if z[0] in '(△▲−-' else 1) * float(m[1])
def fin(s):
    i = s.find('요약 재무상황', 0)
    for m in re.finditer(r'요약 ?재무 ?상황[^\n]*\n(?:[^\n]*\n){0,3}?\s*구 ?분 *\|([^\n]*)\n\s*당해 ?[년연]도[^|\n]*\|([^\n]*)', s):
        u = re.search(r'단위\s*[:：]?\s*(백만\s?원|천\s?원|억\s?원|원)', m[0]); h = [re.sub(r'\s', '', z) for z in m[1].split('|')]; v = [z.strip() for z in m[2].split('|')]
        if not u or len(h) != len(v): continue
        u = UN[re.sub(r'\s', '', u[1])]; g = lambda k: next((num(v[j]) for j, x in enumerate(h) if re.match(k, x)), None); A, L, E, R, N = g('자산총'), g('부채총'), g('자본총'), g('매출'), g('당기순')
        if A is None or L is None or E is None or abs(A - L - E) > max(3, abs(A) * .02): continue
        yr = re.search(r"당해 ?[년연]도[^.]{0,24}?(20[12]\d)", s); op = next((v[j] for j, x in enumerate(h) if '감사의견' in x), '')
        return [int(yr[1]) if yr else 0, *(None if z is None else round(z / u, 2) for z in (A, L, E, R, N)), op if re.fullmatch(r'(적정|한정|부적정|의견거절)(의견)?', op) else '']
def put(s):
    """풋옵션 칸이 '예' 인 것만. 내용에 '당사가 … 권리를 가진다' 와 '당사가 의무' 가 또렷할 때만"""
    m = re.search(r'풋옵션[^\n]*?\| *예[^\n]*\n([^\n]*)', s)
    if not m: return ''
    z = max(m[1].split('|'), key=len).strip()
    z = re.sub(r'(\d)\.\s?(?=\d)', r'\1', z)
    if re.search(r'당사[가는][^.]{0,80}(지급의무|의무를 부담)|풋옵션 ?의무자 ?:|(매수인|취득인|당사)(에게|에 대하여)[^.]{0,60}(매수를? ?(할 것을 )?청구|매수할 것을 청구)[^.]{0,30}(풋옵션|권리|수 있다)', z): return 'pd'
    return 'pr' if re.search(r'당사가 소유하게 될[^.]{0,140}권리를 가', z) else ''
out, n = {}, dict(공시=0, 원문=0, 재무=0, 회생=0, 권리=0)
for f in sorted(glob.glob(H + '/../public/evx/*.js')):
    t = os.path.basename(f)[:-3]; m = re.search(r'\]=(\{.*\});?\s*$', open(f).read(), re.S)
    L = [e for e in json.loads(m[1])['i'] if e['ty'] in ('ma', 'sell') and e['d'] >= '20260701' and (e.get('pct') or 0) >= 10 and not e.get('off')] if m else []
    if not L: continue
    n['공시'] += len(L); F9 = f'{G}/events-doc-kr/{t}.json.gz'; D = json.load(gzip.open(F9)) if os.path.exists(F9) else (lambda r: json.loads(gzip.decompress(r.stdout)) if r.returncode == 0 else {})(subprocess.run(['git', '-C', G, 'show', f'HEAD:events-doc-kr/{t}.json.gz'], capture_output=True))   # 풀어 둔 폴더가 있으면 그것부터
    for e in L:
        raw = dict((z[0], z[1]) for z in e.get('raw', [])); how = raw.get('취득 방법', ''); s = (D.get(e['no']) or ['', '', ''])[2]; o = {}
        if s: n['원문'] += 1
        if (x := raw.get('회사와의 관계', '')) and x != '-': o['r'] = x[:20]
        x = fin(s)
        if x: o['f'] = x; n['재무'] += 1
        if e['ty'] == 'ma':
            if re.search(r'회생', how + raw.get('취득 목적', '')) or re.search(r'회생(회사|절차 ?진행|절차 ?개시)', s): o['rh'] = 1; n['회생'] += 1
            if re.search(r'출자 ?전환|상계|전환권', how): o['cv'] = 1
            elif re.search(r'증자|출자|신주|증액|신규설립|주금', how) and not re.search(r'구주', how): o['nw'] = 1
            elif re.search(r'종속|자회사', o.get('r', '')) and not re.search(r'구주|현물', how) and re.search(r'증액|운영 ?자금|시설 ?자금|시설 ?투자|자본금|자본 ?확충|재무구조|재무건전', raw.get('취득 목적', '')) and raw.get('거래 뒤 지분율', '').startswith('100'): o['nw'] = 1
            elif re.search(r'종속|자회사', o.get('r', '')) and not e.get('who') and not re.search(r'구주|현물|양수도', how) and re.search(r'증자|출자|투자|인수 ?대금|운전 ?자본', raw.get('취득 목적', '')) or re.search(r'현금 ?납입', how): o['nw'] = 1
            if re.search(r'신설법인|설립 ?출자|법인 ?설립|신규설립', how + o.get('r', '')) or '(가칭)' in e['t']: o['es'] = 1
            if o.get('nw') and re.search(r'(?:인수|지분 ?취득)(?! ?후)', raw.get('취득 목적', '')) and re.search(r'지분', raw.get('취득 목적', '')): o['gp'] = 1
            g = lambda k: next((int(z.replace(',', '')) for m in re.finditer(k + r'\(주\)([^\n]*)', s) for z in [m[1].split('|')[-1].strip()] if re.fullmatch(r'\d[\d,]*', z)), 0); q = (g(r'(?:취득|양수)주식수'), g(r'소유주식수'))
            if q[0] > 0 and q[1] >= q[0]: o['sh'] = (*q, next((int(z.replace(',', '')) for z in reversed(re.findall(r'발행주식총수\(주\) *\| *(\d[\d,]*)', s))), 0))
            if '현물' in how and not o.get('cv'): o['ik'] = 1
            if (p := put(s)): o[p] = 1; n['권리'] += 1; print(t, p, re.search(r'풋옵션[^\n]*?\| *예[^\n]*\n([^\n]{0,700})', s)[1][20:420])
            elif re.search(r'풋옵션[^\n]*?\| *예', s): print(t, '?', re.search(r'풋옵션[^\n]*?\| *예[^\n]*\n([^\n]{0,700})', s)[1][20:420])
        if o: out[e['no']] = o
json.dump(out, open(H + '/evdeal.json', 'w'), ensure_ascii=False, separators=(',', ':')); print(n, len(out))
