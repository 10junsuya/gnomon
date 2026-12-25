# Pro 회사 찾기 · 회사 화면이 쓰는 한국 회사 분기 재무 (단위 억 원). public/prokr.js 로 내보낸다.
import json, glob, gzip, os
D = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'kr')
ix = json.load(open(f'{D}/index.json'))['co']
K = {'2611':'반도체','2612':'반도체','2927':'반도체·디스플레이 장비','2621':'디스플레이','262':'전자부품','263':'컴퓨터·주변장치','264':'통신·방송 장비','265':'영상·음향기기','271':'의료기기','272':'측정·시험 기기','273':'광학기기','281':'전동기·변압기','282':'이차전지','283':'전선·케이블','284':'조명','285':'가전','289':'기타 전기장비','291':'일반 기계','292':'특수 기계','303':'자동차 부품','301':'자동차','302':'자동차','311':'조선','312':'철도','313':'항공우주·부품','319':'기타 운송장비','211':'제약 원료·바이오','212':'의약품','213':'의료용품·진단','201':'기초 화학','202':'합성수지·고무','203':'농약·비료','204':'화장품·기타 화학','205':'화학섬유','241':'철강','242':'비철금속','243':'주물','582':'소프트웨어·게임','620':'IT 서비스','631':'인터넷·데이터','639':'인터넷·정보','591':'영화·방송 제작','592':'음악·오디오','602':'방송','612':'통신','411':'건설','412':'건설','681':'부동산','701':'연구개발(바이오 등)','649':'지주·투자','641':'은행','642':'투자·신탁','651':'보험','661':'증권','713':'광고','721':'엔지니어링','352':'가스','351':'전력','471':'종합 소매','479':'온라인 쇼핑','511':'항공 운송','501':'해운','25':'금속 가공','23':'유리·시멘트','22':'고무·플라스틱','10':'식품','11':'음료·주류','12':'담배','13':'섬유','14':'의류','15':'가죽·신발','17':'종이','19':'정유','32':'가구','33':'기타 제조','42':'전문 건설','46':'도매·상사','47':'소매','49':'육상 운송','50':'해운','51':'항공 운송','52':'물류','55':'숙박','56':'음식점','58':'출판·콘텐츠','85':'교육','73':'디자인·전문 서비스','71':'전문 서비스','75':'사업 지원','90':'공연·예술','91':'스포츠·여가','76':'렌털','18':'인쇄','16':'목재','74':'사업 지원','64':'금융','66':'금융 서비스','26':'전자부품','28':'기타 전기장비','30':'자동차 부품','31':'기타 운송장비','60':'방송','59':'영화·방송 제작','62':'IT 서비스','63':'인터넷·정보','35':'전력·가스','20':'기초 화학','21':'의약품','24':'철강','29':'일반 기계','27':'의료기기','68':'부동산','70':'연구개발(바이오 등)','72':'엔지니어링','41':'건설','61':'통신'}
def ind(k):
    for n in (4, 3, 2):
        if k[:n] in K: return K[k[:n]]
    return '기타'
Q = [f'{y}Q{q}' for y in range(2021, 2027) for q in range(1, 5)]
rcp = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bizno.json')))   # 사업보고서 접수번호. 새 사업보고서를 받은 폴더가 있으면 그것으로 덮는다
for f in glob.glob('/tmp/bizkr/*.gz'):
    d = json.loads(gzip.open(f).read()); rcp[d['code']] = [d['no'], d['name']]
co, cols, names, asof = {}, None, None, ''
r1 = lambda v: None if v is None else (round(v / 1e8, 1) if abs(v) < 1e11 else round(v / 1e8))
for g in sorted(glob.glob(f'{D}/detail-*.json')):
    d = json.load(open(g)); asof = max(asof, d.get('asof', ''))
    if d.get('cols'): cols, names = d['cols'], d['names']
    for c, v in d.get('co', d).items():
        i = ix.get(c)
        if not isinstance(v, dict) or 'q' not in v or not i or i['m'] == '기타' or i['q'] < '2026Q2': continue
        by = {x[0]: x for x in v['q'] if x[0] in Q}
        if not by: continue
        s = Q.index(min(by)); e = Q.index(max(by))
        rows = [[r1(x) for x in by[q][1:18]] + [by[q][18] if len(by[q]) > 18 else 0] if q in by else None for q in Q[s:e + 1]]
        co[c] = [i['n'], {'유가증권': '코스피'}.get(i['m'], i['m']), ind(i['k'] or ''), v.get('fs') or i['f'], i['fy'], rcp.get(c), s, rows]
# 내보내기 전 검사: 셈으로 모순이 드러난 칸은 비운다. 외화로 적는 회사는 통화를 알기 전까지 넣지 않는다
USD = {'241560': '2023Q4'}   # 두산밥캣: 2024년부터 천 달러로 적는다. 2023년 4분기는 두 통화를 뺀 값이라 함께 비운다
C = {k: i for i, k in enumerate(cols)}; bad = []
def drop(c, q, r, ks, why):
    for k in ks:
        if r[C[k]] is not None: bad.append([c, co[c][0], q, k, r[C[k]], why]); r[C[k]] = None
for c in [c for c in co if c[0] == '9']: bad.append([c, co[c][0], '', '모두', None, '외화 회사']); del co[c]
for c, v in co.items():
    R = v[7]; qn = [Q[v[6] + i] for i in range(len(R))]
    for q, r in zip(qn, R):
        if not r: continue
        g = lambda k: r[C[k]]
        if c in USD and q >= USD[c]: drop(c, q, r, cols, '외화'); continue
        if g('assets') is not None and g('assets') <= 0: drop(c, q, r, ['assets', 'liab', 'ca', 'cl'], '자산이 0')
        if None not in (g('assets'), g('liab'), g('eq')) and abs(g('assets') - g('liab') - g('eq')) > max(1, abs(g('assets')) * .01): drop(c, q, r, ['assets', 'liab', 'eq'], '자산≠부채+자본')
        if None not in (g('rev'), g('cogs'), g('gp')) and abs(g('rev') - g('cogs') - g('gp')) > max(1, abs(g('rev')) * .01) and g('cogs') >= 0: drop(c, q, r, ['cogs', 'gp'], '매출-원가≠총이익')
        if g('rev') is not None and g('rev') < 0 and v[2] not in ('은행', '증권', '보험', '금융', '금융지주', '금융지원'): drop(c, q, r, ['rev', 'cogs', 'gp', 'sga', 'op', 'ni'], '매출이 음수')
        if g('cogs') is not None and g('cogs') < 0 and g('gp') is not None and g('rev') is not None and g('gp') > g('rev'): drop(c, q, r, ['cogs', 'gp'], '원가가 음수')
    for k in ('rev', 'op', 'ni', 'assets'):   # 앞뒤 분기보다 100배 넘게 튀었다 돌아온 것
        for i in range(1, len(R) - 1):
            if R[i] and R[i - 1] and R[i + 1]:
                x, a, b = R[i][C[k]], R[i - 1][C[k]], R[i + 1][C[k]]
                if k in ('rev', 'assets') and None not in (x, a, b) and a > 5 and abs(x) > 100 * a and (abs(x) > 100 * abs(b) or b < 0): drop(c, qn[i], R[i], cols[:8] if k == 'rev' else ['assets', 'liab', 'eq'], '100배 튐')
json.dump(bad, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'prokr-비운칸.json'), 'w'), ensure_ascii=False, indent=0)
print('비운 칸', len(bad), '회사', len({b[0] for b in bad}))
out = {'asof': asof, 'cols': cols, 'names': names, 'Q': Q, 'co': co}
s = 'window.PROKR=' + json.dumps(out, ensure_ascii=False, separators=(',', ':'))
p = os.path.join(os.path.dirname(__file__), '..', 'public', 'prokr.js'); open(p, 'w').write(s)
print(len(co), '곳', len(s.encode()) // 1000, 'KB', '원문 번호', sum(1 for v in co.values() if v[5]))
import collections; print(collections.Counter(v[2] for v in co.values()).most_common(12)); print(names)

import subprocess, sys; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'proind.py')], check=True)   # 업종 이름 바로잡기
