#!/usr/bin/env python3
"""채무보증 공시 원문에서 누구의 무엇에 선 보증인지 가른다 → tools/guar.json   (tools/bigev.mjs 가 읽어 질문과 대본의 말을 고른다)
python3 tools/guar.py [공시 원문이 든 git 저장소]      원문은 events-doc-kr/<종목>.json.gz {접수번호: [날짜, 이름, 글]}
{접수번호: {k 갈래, r 회사와의 관계(sub 자회사, aff 계열회사), w 채무자, c 채권자}}. 갈래:
  ship 자기 배를 짓거나 사려고 세운 회사(특수목적법인)의 의무   lease 자회사 등이 빌린 비행기나 배의 리스료
  pre  분양받은 사람의 중도금 대출                             site  공사를 맡은 현장의 사업비 대출(cond 1: 제때 다 짓지 못하면 떠안는 조건)
  deal 물건값이나 계약의 의무(빌린 돈이 아님)                    spc   돈을 빌리려고 따로 세운 회사
  boss 회사를 지배하는 쪽의 빚     sub 자회사의 빚     aff 계열회사나 관계회사의 빚     mut 서로 보증
원문 칸과 풀이 글에 또렷이 적힌 것만. 모르면 k 를 비운다."""
import glob, gzip, json, os, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); G = sys.argv[1] if len(sys.argv) > 1 else '/tmp/evk/events-doc-kr.git'
def cell(s, p):
    m = re.search(p + r'[^\n]*', s); return re.sub(r'\s+', ' ', [z.strip() for z in m[0].split('|')][-1]) if m else ''
def note(s):
    """풀이 글: '기타 투자판단' 아래의 긴 칸을 한 번씩만. 뒤에 붙는 재무 표와 채무자별 잔액 표는 뺀다"""
    i = s.find('기타 투자판단'); z = s[i:] if i >= 0 else ''; L = [re.sub(r'\s+', ' ', x).strip() for x in re.split(r'\||\n', z)]; return ' '.join(x for x in dict.fromkeys(L) if len(x) > 40 and not x.startswith(('기타 투자', '[')))[:3000]
def kind(d, r, n, nm):
    if re.search(r'분양 ?계약자|수분양자|수분양인|중도금', d) or re.search(r'중도금 ?대출', n[:260]): return 'pre'
    if re.search(r'선박', n) and re.search(r'특수목적법인|SPC', n) and re.search(r'신조|선박 ?취득|선박의 ?매입|선박매매|매입자\(Buyer\)', n): return 'ship'
    if re.search(r'리스료|리스계약|장기 ?리스', n): return 'lease'
    if re.search(r'책임 ?준공|시공사|당사가 시공|도급공사', n[:1500]): return 'site'
    if re.search(r'물품 ?대금|구매 ?대금|매입 ?거래|납품계약|주식매매계약|공급계약|이행의무 전반|지급이행을 보증|양수도 ?대금', n[:1500]) and not re.search(r'운전자금|인수금융|대출약정과 관련', n[:900]): return 'deal'
    if re.search(r'(당사의|회사의) 자금 ?조달을 위하여|자금 ?조달 관련 법인', n[:300]): return 'spc'
    if re.search(r'지배 ?주주|최대 ?주주|대주주', r): return 'boss'
    if re.search(r'유동화|제\S{0,6}차', d) or re.search(r'유동화', n[:300]) and re.search(r'SPC|특수목적법인|유한회사', d + n[:300]) or re.search(r'^없음', r) and re.search('유동화', r + n): return 'spc'
    if re.search(r'상호 ?(간 ?)?(지급 ?|연대 ?|채무 ?)?보증', n[:1500]): return 'mut'
    if re.search(r'종속|자회사', r) or re.search(r'(당사|회사)[의가 ]{0,3}[^.]{0,24}(종속 ?회사|종속 ?법인|종속 ?기업|자회사)(인|에|의|이|\(| )', n[:900]) or re.search(r'지분 ?(5[1-9]|[6-9]\d|100)(\.\d+)?%', n[:900]): return 'sub'
    if re.search(r'계열|관계|현지법인', r): return 'aff'
    return ''
out, T = {}, {}
for f in sorted(glob.glob(H + '/../public/evx/*.js')):
    t = os.path.basename(f)[:-3]; m = re.search(r'\]=(\{.*\});?\s*$', open(f).read(), re.S)
    L = [e for e in json.loads(m[1])['i'] if e['ty'] == 'guar' and re.match('채무보증', e['t']) and e['d'] >= '20260101' and not e.get('off')] if m else []
    if not L: continue
    F9 = f'{G}/events-doc-kr/{t}.json.gz'; D = json.load(gzip.open(F9)) if os.path.exists(F9) else (lambda r: json.loads(gzip.decompress(r.stdout)) if r.returncode == 0 else {})(subprocess.run(['git', '-C', G, 'show', f'HEAD:events-doc-kr/{t}.json.gz'], capture_output=True))   # 풀어 둔 폴더가 있으면 그것부터
    for e in L:
        s = (D.get(e['no']) or ['', '', ''])[2]
        if not s: T['원문 없음'] = T.get('원문 없음', 0) + 1; continue
        d, re_, c, n = cell(s, r'(?:^|\n)1\. ?채무자'), cell(s, r'회사와의 ?관계'), cell(s, r'(?:^|\n)2\. ?채권자'), note(s); k = kind(d, re_, n, ''); o = {'k': k, 'w': d[:60], 'c': c[:40], 'r': 'sub' if re.search(r'종속|자회사', re_) or re.search(r'종속 ?회사|자회사', n[:400]) else 'aff' if re.search(r'계열|관계|현지법인', re_ + n[:200]) else ''}
        if k == 'site' and re.search(r'미이행|이행하지 ?(않|못)|조건부', n[:1500]) and not re.search(r'연대보증에 따른|연대하여', n[:600]): o['cond'] = 1
        out[e['no']] = o; T[k or '모름'] = T.get(k or '모름', 0) + 1
json.dump(out, open(H + '/guar.json', 'w'), ensure_ascii=False, separators=(',', ':')); print(T, len(out))
