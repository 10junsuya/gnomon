#!/usr/bin/env python3
"""비슷한 까닭: 추천한 회사마다 무엇이 같은지(제품, 고객, 원재료, 보고서가 경쟁사로 이름 댐), 가장 크게 다른 숫자 하나, 고객이나 매입처 관계.
→ public/near/<코드>.js. 모두 우리 자료(사업보고서에서 읽은 fact, 사업 낱말 findw, 재무 prokr)에서만. propeer.py 다음에 돌려요.
python3 pronear.py [--check]"""
import sys,os,glob,json,re,collections,shutil
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import propeer as PP, proseg as SEG
CC,NM,PUB=PP.C,PP.NAMED,'/tmp/wtpro/next/public/'
rd=lambda f:(lambda s:json.loads(s[s.index('{'):s.rindex('}')+1]))(open(PUB+f).read())
FW,PEER=rd('findw.js'),rd('propeer.js')['co']
FA={os.path.basename(f)[:-3]:(lambda s:json.loads(s[s.index(']=')+2:].rstrip().rstrip(';')))(open(f).read()) for f in sorted(glob.glob(PUB+'fact/*.js'))}
CO={(c:=json.loads(l))['id'][3:]:c.get('rtext') or c['text'] for l in open(PP.B+'../data/companies.jsonl') if '"KR:' in l[:20]}
THEME=collections.defaultdict(dict); TN=[len(x) for x in FW['x']]; TI={w[0]:i for i,w in enumerate(FW['w'])}
for i,w in enumerate(FW['w']):
    for c,h in FW['x'][i].items():
        if h[0]>=3: THEME[c][w[0]]=1
STOP=set('사업부문 사업 부문 제품 상품 기타 매출 주력 국내 해외 수출 내수 생산 판매 서비스 용역 제조 개발 관련 부품 소재 장비 시스템 원재료 부재료 외주 가공 가공비 외주가공비 산업 전자 글로벌 공장 본사 단위 합계 소계 회사 당사 제품군 용도 사용 솔루션 임대 수입 상표 주요 품목 일반 고객 기술 재료 자재 부자재 원자재 관리 영업 업무 마케팅 활동 지원 기구 기구물 저장품 구매품 포장재 포장재료 용기 자동차용 가공품 첨가제 국내외 권리자 특허 출원일 등록일 번호 IC FILM POWER ETC MODEL TYPE 자회사 종속회사 법인 연결 운영 유지보수 유통 브랜드 신규 수주 거래처 스위치 공사 시공 프로젝트 콘텐츠 컨텐츠 매출액 원료 수수료 별도 기준 영업부문 보고부문 직접 간접 매출처 인도네시아 베트남 중국 미국 일본 유럽 ABADI 중심 임대료 API 잡화 익산 평택 안산 화성 천안 아산 창원 구미 울산 부산 대구 인천 광주 대전 시화 반월 군산 여수 포항 김해 양산 이천 용인 수원 오산 청주 음성 진천 충주 원주 당진 서산 경주 김포 파주 판교 제주 서울 플랫폼 소프트웨어 제공 투자 설계 구축 통합 온라인 광고 의약품 화학 반도체 디스플레이 자동차 바이오 금속 건설 금융'.split())
def toks(t):
    t=re.sub(r'\([^)]*%[^)]*\)|\d[\d,.]*%?',' ',t); o=set()
    for w in re.findall(r'[가-힣]{2,}|[A-Za-z][A-Za-z\-]{2,}',t):
        w=w.upper() if w[0].isascii() else re.sub(r'(사업부문|사업부|부문|사업|제품|류|등|용|및)$','',w)
        if len(w)>=2 and w not in STOP and not re.search('(공장|매출|법인|지점|사업장)$',w): o.add(w)
    return o
def prod(c): a=re.split('회사 소개:',CO.get(c,''))[0]; return a if re.search('주력|제품',a) else ''
PT={c:toks(prod(c))|toks(' '.join(m['t'] for m in FA.get(c,{}).get('make') or [])) for c in CC}; DF=collections.Counter(w for v in PT.values() for w in v)
BAD=re.compile('^(기타|외주|부재|원재|원료|포장|저장|상품|제품|노무|경비|운반|합계|소계|매입|재료|가공|부자재|소모)')
BUY,CUS={},{}
for c in CC:
    BUY[c],CUS[c]={},{}
    for b in FA.get(c,{}).get('buy') or []:
        k=re.sub(r'\s|\(국내\)|\(수입\)|\(해외\)|\(내수\)','',b['i'].split('>')[-1]).upper()
        if 2<=len(k)<=14 and not BAD.match(k): BUY[c][k]=1
    for x in FA.get(c,{}).get('cust') or []: CUS[c].setdefault(x[1] or re.sub(r'\(주\)|㈜|주식회사|[\s,.]|INC|LTD|CO$','',x[0].upper()),re.sub(r'\(주\)|㈜|주식회사|\s*\(.*\)$','',x[0]).strip().replace(',',' '))
BD=collections.Counter(k for v in BUY.values() for k in v); CDF=collections.Counter(k for v in CUS.values() for k in v)
def fin(c):
    r=CC[c][7][-4:]; ci=PP.ci
    if len(r)<4 or any(not x for x in r): return {}
    g=lambda k:None if any(x[ci[k]] is None for x in r) else sum(x[ci[k]] for x in r); R=g('rev')
    if not R or R<=0: return {}
    e=r[-1]; o={'영업이익률':None if g('op') is None else 100*g('op')/R,'유형자산 ÷ 매출':None if e[ci['ppe']] is None else 100*e[ci['ppe']]/R,'재고일수 (DIO)':None if not e[ci['inv']] or not g('cogs') else 365*e[ci['inv']]/g('cogs')}
    return {k:v for k,v in o.items() if v is not None and abs(v)<1000}
FI={c:fin(c) for c in CC}; WD={'영업이익률':10,'유형자산 ÷ 매출':40,'재고일수 (DIO)':90}
FINC=lambda c:bool(PP.FIN.search(CC[c][0])) or CC[c][2] in ('은행','보험','증권','금융 서비스','투자·신탁','리츠','지주·투자')
def why(a,b):
    o=[]
    if (a,b) in NM: o.append(['n',a])
    elif (b,a) in NM: o.append(['n',b])
    t=sorted(set(THEME[a])&set(THEME[b]),key=lambda w:(TN[TI[w]],w))[:2] or sorted((x for x in PT[a]&PT[b] if 2<=DF[x]<=.03*len(CC)),key=lambda x:(DF[x],x))[:2]
    if t: o.append(['p',*t])
    m=SEG.main_same(a,b)   # 상대 회사에서 우리와 겹치는 부문. 상대의 주력이 아니거나 까닭이 달리 없을 때만 (남화산업 → 메가스터디: 골프장 운영 26%)
    if m and (not o or m[1]<50 and CC[a][2]!=CC[b][2]): o.append(['s',*m])
    k=sorted((x for x in set(CUS[a])&set(CUS[b]) if CDF[x]<=60 and x not in (a,b)),key=lambda x:(CDF[x],x))[:2]
    if k: o.append(['c',*[CUS[a][x] for x in k]])
    m=sorted((x for x in set(BUY[a])&set(BUY[b]) if BD[x]<=40),key=lambda x:(BD[x],x))[:2]
    if m: o.append(['m',*m])
    if b in CUS[a]: o.append(['r','고객'])
    elif any(s[1]==b for z in FA.get(a,{}).get('buy') or [] for s in z.get('s') or []): o.append(['r','매입처'])
    d=None
    if not FINC(a) and not FINC(b):
        z=[(abs(FI[a][k]-FI[b][k])/WD[k],k) for k in WD if k in FI[a] and k in FI[b]]
        if z and max(z)[0]>=1: k=max(z)[1]; d=[k,round(FI[a][k],1),round(FI[b][k],1)]
    return o,d
def segs():   # 부문마다 비슷한 회사 (proseg.py): 지주회사는 모든 부문, 다른 회사는 위 추천이 덮지 못한 부문만
    return {c:g for c in CC if (g:=SEG.groups(c,None if c in PP.HOLD else (PEER[c][0]+' '+PEER[c][1]).split()))}
FOR=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/foreign.json'))   # 사업보고서가 이름 댄 해외 경쟁사 가운데 본 앱에 화면이 있는 곳. 160짝을 읽어 48짝만 남김 (나머지는 고객이거나 이름만 같음)
def build(): return {c:[[b,*why(c,b)] for b in v[0].split()+v[1].split()] for c,v in sorted(PEER.items()) if c not in PP.HOLD and (v[0] or v[1])}
def text(c,v,g,w=None): return f'(window.PRONEAR=window.PRONEAR||{{}})["{c}"]={json.dumps(v,ensure_ascii=False,separators=(",",":"))};'+(f'(window.PROSEG=window.PROSEG||{{}})["{c}"]={json.dumps(g,ensure_ascii=False,separators=(",",":"))};' if g else '')+(f'(window.PROOVS=window.PROOVS||{{}})["{c}"]={json.dumps(w,ensure_ascii=False,separators=(",",":"))};' if w else '')
if __name__=='__main__':
    out=build(); G=segs(); D=PUB+'near/'; T={c:text(c,out.get(c,[]),G.get(c),FOR.get(c)) for c in sorted(set(out)|set(G)|set(FOR))}
    if '--check' in sys.argv:
        bad=sum(open(f'{D}{c}.js').read()!=t for c,t in T.items() if os.path.exists(f'{D}{c}.js'))
        for c,v in out.items(): bad+=len({x[0] for x in v})!=len(v) or any(x[0]==c or PP.kin(c,x[0]) for x in v)
        for c,g in G.items(): bad+=any(x[0]==c or PP.kin(c,x[0]) or x[0] not in CC for s in g for x in s[2]) or sum(s[1] for s in g)>112
        assert not bad and len(os.listdir(D))==len(T),(bad,len(os.listdir(D)),len(T)); print('검사 통과',len(T)); sys.exit()
    shutil.rmtree(D,ignore_errors=True); os.makedirs(D); n=0
    for c,t in T.items(): n+=len(t.encode()); open(f'{D}{c}.js','w').write(t)
    print('파일',len(T),'모두 KB',n//1024,'줄',sum(map(len,out.values())),'까닭 있는 줄',sum(bool(x[1]) for v in out.values() for x in v),'부문별 추천이 있는 회사',len(G),'부문',sum(map(len,G.values())),'가장 큰 파일',max(os.path.getsize(D+f) for f in os.listdir(D)))
