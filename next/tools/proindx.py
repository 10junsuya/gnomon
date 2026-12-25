# Pro 산업 화면 자료: 어느 회사를 어느 자리에 넣고 왜 뺐는지, 삼성전자 반도체 부문 분기 숫자. 숫자 셈은 화면에서 prokr.js 로 한다
import json
R=lambda f,g:json.loads((lambda s:s[s.index('=')+1:].rstrip().rstrip(';'))(open(f).read()))
K=R('public/prokr.js',0);co=K['co'];A=range(7,23)   # 2022년 4분기~2026년 3분기 열여섯 분기가 다 있어야 넣는다
# 코드:하는 일(사업보고서 2025.12 에서 확인)
S=[('chip','종합·설계·파운드리','''005930:D램, 낸드, 파운드리. DS 부문만
000660:D램, 낸드
000990:8인치 파운드리
108320:DDI
080220:모바일 메모리 팹리스
102120:가전용 MCU
092220:전력 반도체
054450:차량용 AP
200710:디자인하우스, ASIC
032580:저전력 메모리 팹리스
017900:디스크리트, 광센서
094170:OIS 구동 IC
123860:T-Con
087600:CIS
303030:터치 칩
052860:통신, 전력량계 칩
094360:비디오 IP
115610:터치, 그립 센서 칩
096870:DDI
317120:차량 통신, 보안 칩'''),
('tool','장비','''240810:증착 장비
319660:PR 스트립 장비
003160:번인 테스터
042700:TC 본더
281820:CMP, 세정 장비
039030:레이저 마커, 절단
095610:PECVD, 건식 식각 장비
170920:웨트 세정 장비, 웨트 케미칼
083450:스크러버, 칠러
084370:LPCVD, ALD 장비
036200:스크러버, 칠러
079370:매엽식 세정 장비 61%
232140:메모리 웨이퍼 테스터
039440:CCSS
053610:디스펜서, 다이 본더
083310:드라이 진공펌프
089970:건식 식각 장비
036930:ALD 장비
089030:테스트 핸들러
031980:패키징 장비
160980:EFEM, CTS
086390:메모리 테스터
110990:레이저 어닐링 장비 61%
092870:SSD, SoC 테스터
122640:열처리, 가압 장비 79%
253590:SSD 테스터
025560:테스트 핸들러 89%
064290:외관 검사 장비
089790:테스트 핸들러
348210:웨이퍼 결함 검사 장비
217500:증착 장비 78%'''),
('mat','소재·부품','''033160:본딩 와이어, 솔더볼
005290:포토레지스트, 웨트 케미칼
357780:식각액, 세정액
074600:쿼츠웨어
195870:리드프레임, 패키지 기판
222800:패키지 기판 75%, 모듈 기판
102710:웨트 케미칼, 신너
183300:부품 세정·코팅, 세라믹 부품
131290:프로브 카드, 테스트 소켓, 인터페이스 보드
058470:포고핀, 테스트 소켓
064760:SiC 포커스 링
104830:특수가스
077360:솔더볼 53%
036810:펠리클, 칠러
101160:실리콘, 쿼츠 부품
095340:테스트 소켓
101490:블랭크마스크
114810:장비 부품 가공, 세정
052900:IC 트레이, SSD 케이스
281740:프리커서 69%
098120:테스트 소켓
080580:번인 소켓
241770:히터 블록
092070:프리커서
171010:식각액'''),
('pack','후공정 (OSAT)','''067310:칩 패키징, 테스트. 하나머티리얼즈 포함
078350:메모리 모듈, SSD 조립
033640:패키징. 네패스아크 포함
061970:범핑, 테스트
036540:메모리 패키징
131970:시스템 반도체 테스트
200470:칩 패키징, 테스트
033170:패키징
097800:칩 패키징, 테스트
119830:시스템 반도체 테스트 83%''')]
X='''330860:네패스 숫자에 이미 들어 있어요
166090:하나마이크론 숫자에 이미 들어 있어요
219130:티에스이 숫자에 이미 들어 있어요
252990:와이씨 숫자에 이미 들어 있어요
059090:코미코를 거느린 모회사예요. 나머지는 연료전지와 보일러라 코미코만 넣었어요
014680:반도체에 쓰는 정밀화학이 32%예요
353200:패키징 기판과 서버 기판이 섞여 있고, 둘의 몫이 적혀 있지 않아요
029460:설비 공사가 46%예요
036090:디스플레이 장비 부품이 71%예요
144960:반도체 장비 부품의 몫을 확인하지 못했어요
098460:전자 기판 검사 장비가 주된 일이에요
082270:클린룸 공기 필터와 신약 개발이에요
265520:디스플레이 만드는 장비가 84%예요
065130:디스플레이, 배터리, 카메라 장비예요
088130:디스플레이 장비예요
171090:디스플레이 장비예요
083930:디스플레이, 배터리 장비예요
040910:디스플레이 장비예요
255440:디스플레이 장비예요
078150:디스플레이 장비예요
068790:디스플레이 장비예요
161580:디스플레이, 배터리 장비예요
009310:디스플레이 장비예요
143540:디스플레이 장비예요
049950:디스플레이 장비예요
079810:디스플레이, 배터리 장비예요
141000:디스플레이 장비가 중심이고 반도체 몫을 확인하지 못했어요
083500:디스플레이 장비와 부품이에요
238490:디스플레이 장비가 70%예요
131760:디스플레이 부품과 장비예요
297890:디스플레이 장비예요
290520:디스플레이 장비예요
063760:디스플레이 검사 장비예요
079950:디스플레이 장비예요
320000:수동부품 검사 장비예요
195990:공작기계예요
317330:디스플레이용 재료가 중심이에요
256630:디스플레이 장비 부품이 중심이에요
046890:조명, 디스플레이에 쓰는 LED예요
092190:LED예요
038060:LED와 자동차 전장이에요
153490:LED와 건강기능식품이에요
036170:LED가 절반을 넘어요
045970:전자부품 유통이 섞여 있고 몫을 확인하지 못했어요
122990:휴대폰 통신 필터예요
101400:음향 칩과 외식이 섞여 있어요
080520:센서 부품이 61%예요
066310:산업용 레이저 다이오드예요'''
# 삼성전자 반도체(DS) 부문, 조 원. 회사 분기 실적 발표. 2023~2025년은 한 해 합이 사업보고서와 맞는지 아래에서 견준다
DS={'2022Q4':(20.07,.27),'2023Q1':(13.73,-4.58),'2023Q2':(14.73,-4.36),'2023Q3':(16.44,-3.75),'2023Q4':(21.69,-2.18),'2024Q1':(23.14,1.91),'2024Q2':(28.56,6.45),'2024Q3':(29.27,3.86),'2024Q4':(30.1,2.9),'2025Q1':(25.1,1.1),'2025Q2':(27.9,.4),'2025Q3':(33.1,7.0),'2025Q4':(44.0,16.4),'2026Q1':(81.7,53.7),'2026Q2':(127.5,89.2),'2026Q3':(147.1,106.5)}
for y,(r,o) in {'2023':(66.5945,-14.8795),'2024':(111.066,15.0945),'2025':(130.1282,24.8581)}.items():
    a=[sum(DS[f'{y}Q{i}'][k] for i in(1,2,3,4)) for k in(0,1)];print(y,'분기 합',[round(x,2) for x in a],'사업보고서',r,o);assert abs(a[0]-r)<.25 and abs(a[1]-o)<.25
P=lambda t:[x.split(':',1) for x in t.split('\n')]
full=lambda t:all(i<len(co[t][7]) and co[t][7][i] and co[t][7][i][0] is not None and co[t][7][i][4] is not None for i in A)
out=[];xs=P(X);G=('반도체','반도체·디스플레이 장비','반도체 소재·부품')
for k,n,L in S:
    m=P(L);bad=[co[t][0] for t,_ in m if not full(t)];print(n,len(m),'분기가 빈 곳',bad);out.append({'k':k,'n':n,'co':[x for x in m if full(x[0])]})
use={t for s in out for t,_ in s['co']};ex={t for t,_ in xs}
assert not use&ex,use&ex
rest=[t for t in co if co[t][2].strip() in G and t not in use|ex];short=[t for t in rest if not full(t)];print('남은 곳',[(t,co[t][0]) for t in rest if full(t)])
D={'n':'반도체','a':'2022Q4','st':out,'x':[x for x in xs if x[0] not in short],'short':short,'ds':{q:[round(a*1e4),round(b*1e4)] for q,(a,b) in DS.items()}}
print(sum(len(s['co']) for s in out),'곳, 뺀 곳',len(D['x']),'분기가 모자란 곳',len(short))
# 계약과 투자(공시 본문), 세계 회사의 분기 숫자(회사 발표). python3 proindx.py <deal.json.gz> <세계 회사.json>
import sys,gzip,re
if len(sys.argv)>2:
    dl=json.loads(gzip.open(sys.argv[1]).read());W=json.load(open(sys.argv[2]));L=[]
    def who(w):
        if not w:return ''
        if re.search('디스플레이|Display|SDI|전기',w):return re.sub(r'\s+',' ',w)[:40]
        if re.search('삼성전자|Samsung (Elec|\\(China|China)',w,re.I):return '삼성전자'
        if re.search('하이닉스|hynix',w,re.I):return 'SK하이닉스'
        return re.sub(r'\s+',' ',re.sub(r'주식회사|\(주\)|㈜','',w)).strip()[:40]
    for t in use:
        for e in dl.get(t,[]):
            if e['date']>='20241001' and e.get('amt'):L.append([t,e['date'],0 if e['kind']=='order' else 1,re.sub(r'\s+',' ',e.get('name') or '')[:60],who(e.get('who')),round(e['amt']/1e8),e.get('pct'),e.get('start') or '',e.get('end') or '',e['no']])
    L.sort(key=lambda x:x[1],reverse=True);D['deal']=L;print('계약과 투자',len(L),sum(1 for x in L if x[2]),'가장 큰 것',sorted(L,key=lambda x:-x[5])[:4])
    D['wd']=[[g,[[t,W['c'][t]['n'],(W['c'][t].get('F') or [''])[0],[[q,r,o] for q,r,o in (W['c'][t].get('q') or [])]] for t in ts if W['c'][t].get('q')]] for g,ts in W['g'].items()];GN={'설계 도구와 설계도':'EDA·IP','AI와 서버 칩':'AI·데이터센터 로직','휴대폰, 통신, 화면 칩':'모바일·통신·DDI','아날로그와 전력 칩':'아날로그·전력 반도체','소재와 마스크':'소재·포토마스크','칩 만드는 장비':'전공정 장비','장비 속 부품':'장비 부품·서브시스템','위탁 생산':'파운드리','검사와 시험':'계측·테스트','칩 포장':'패키징·후공정 장비','기판':'패키지 기판·PCB'};D['wd']=[[GN.get(g,g),L] for g,L in D['wd']];print('세계',sum(len(x[1]) for x in D['wd']),[W['c'][t]['n'] for ts in W['g'].values() for t in ts if not W['c'][t].get('q')])
# 도는 법: 자리마다 하는 일과 돈 받는 법(사업보고서 원문에서), 산업 가치 100의 나라별 몫(보스턴컨설팅그룹, 미국반도체산업협회 2024), 몇 회사에 막힌 자리
H=json.load(open('tools/indhow-semi.json'))
if len(sys.argv)>4:
    V=json.load(open(sys.argv[3]));V=[x for x in V]
    for h in H['step']:
        c=[V[0],V[1],V[2],V[3],V[4],V[5],V[6],V[7]];o={'des':[0,1,2],'tool':[4],'mat':[5],'mem':[3],'fdy':[6],'pack':[7]}[h['k']];h['nat']=[[c[i][1],c[i][2],c[i][3]] for i in o];h.pop('out',None)
    t=open(sys.argv[4]).read();a=t.index('window.CHK=')+11;b=t.index('];\n(()=>',a)+1
    import subprocess;H['chk']=json.loads(subprocess.run(['node','-e','console.log(JSON.stringify('+t[a:b]+'))'],capture_output=True,text=True).stdout)
if 'chk' in H:
    CN={'기판용 절연 필름':'ABF 필름','위탁 생산':'파운드리','두뇌 칩 시험 장비':'SoC 테스터','설계 프로그램':'EDA','칩 포장 대행':'OSAT','실리콘 원판':'실리콘 웨이퍼'};CD={'ABF 필름':'패키지 기판의 층간 절연 필름','SoC 테스터':'AI 칩과 모바일 AP용 테스트 장비','HBM':'고대역폭 메모리','EDA':'반도체 설계 자동화 소프트웨어','OSAT':'패키징·테스트 외주','실리콘 웨이퍼':'회로를 형성하는 기판','EUV 노광 장비':'선단 공정용 극자외선 노광 장비'}
    H['chk']=[[CN.get(a,a),CD.get(CN.get(a,a),b),c,e] for a,b,c,e in H['chk']]
    for h in H['step']:h['nat']=[[{'설계 도구':'EDA·IP','공장':'웨이퍼 제조','포장과 시험':'패키징·테스트','아날로그 등 설계':'아날로그·디스크리트 설계'}.get(n,n),w,a] for n,w,a in h['nat']]
V=json.load(open('tools/indval-semi.json'));[H.pop(k,None) for k in('use','sale','chk')];[[h.pop(k,None) for k in('nat','v','vt')] for h in H['step']];H['g']=V   # 나눔, 규모, 과점은 노몬이 회사 실적으로 셈한 값(tools/indval.py)
D['how']=H
D['th']=json.load(open('tools/indthing-semi.json'))   # 쓰이는 것: 그게 뭔지, 만드는 회사
bad=[(x[0],t) for _,L in D['th']['g'] for x in L for t in x[4] if t not in use];assert not bad,bad
D['util']=json.load(open('tools/indrate-semi.json'));D['util']['no']=[t for t in use if t in D['util']['seen'] and t not in {x[0] for x in D['util']['L']}];D['util']['later']=[t for t in use if t not in D['util']['seen']];D['util'].pop('seen')   # 가동률: 같은 공장의 지난해와 올해 (tools/indrate.py)
# 수출: 관세청 품목별 국가별 수출입실적 (이용허락범위 제한 없음). 금액은 달러, 무게는 kg
X=json.load(open('tools/export-kr.json'));NM=[('8542','집적회로 전체',0),('8542321010','D램',1),('8542323000','복합구조칩 (HBM 포함)',1),('8542321030','플래시 메모리',1),('854231','프로세서·컨트롤러',1),('852351','SSD 등 저장장치',0),('8486','반도체·디스플레이 제조장비',0)]
XM=sorted(X['hs']['8542']['m']);assert all(sorted(X['hs'][h]['m'])==XM for h,_,_ in NM),'달이 안 맞음'
CM=[m for m in XM if m>='202501'];D['exp']={'m':XM,'cm':CM,'at':X['asof'],'L':[[h,n,sub,[X['hs'][h]['m'][m][0] for m in XM],[X['hs'][h]['m'][m][1] for m in XM],[[c,[v.get(m,[0])[0] for m in CM]] for c,v in X['hs'][h]['c'].items() if len(v)>=len(CM)-1]] for h,n,sub in NM]}
for i in range(len(XM)):assert sum(r[3][i] for r in D['exp']['L'] if r[2])<=D['exp']['L'][0][3][i],'부분이 전체보다 큼'
import os;os.makedirs('public/ind',exist_ok=True);open('public/ind/semi.js','w').write('(window.PROIND=window.PROIND||{}).semi='+json.dumps(D,ensure_ascii=False,separators=(',',':'))+';')
