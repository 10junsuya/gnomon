# 시안용: 삼성전기 한 곳의 원문 줄과 공시. 모든 회사로 넓히기 전의 견본
import json, gzip, glob, re
C='009150'; D='/tmp/wtpro/data/kr/'
for g in glob.glob(D+'detail-*.json'):
    d=json.load(open(g))
    if C in d.get('co',{}): cols=d['cols']; q=d['co'][C]['q']
L=gzip.open(f'/tmp/filings-kr/{C}.txt.gz','rt').read().split('\n')
lines={}
def find(v,names):
    s=f'{abs(v):,}'
    for i,l in enumerate(L):
        c=[x.strip() for x in l.split('|')]
        if len(c)>1 and any(x.strip('()')==s for x in c[1:]) and any(n in c[0].replace(' ','') for n in names):
            k=next(j for j,x in enumerate(c) if j and x.strip('()')==s)
            # 가장 가까운 앞 제목
            h=next((re.sub(r'^#+\s*','',L[j]) for j in range(i,-1,-1) if L[j].startswith('#')),'')
            return [re.sub(r'\s*\(주[\d,]+\)','',c[0]),c[1:],k-1,h]
N={'rev':['매출액'],'cogs':['매출원가'],'gp':['매출총이익'],'sga':['판매비와관리비','판매비'],'op':['영업이익'],'ni':['분기순이익','당기순이익'],'cfo':['영업활동순현금','영업활동'],'capex':['유형자산의취득'],'assets':['자산총계'],'ca':['유동자산'],'cash':['현금및현금성자산'],'ar':['매출채권'],'inv':['재고자산'],'ppe':['유형자산'],'liab':['부채총계'],'cl':['유동부채'],'eq':['자본총계']}
for r in q:
    if r[0]not in('2026Q3','2025Q3','2025Q4'): continue
    for i,c in enumerate(cols):
        v=r[i+1]
        if v is None: continue
        f=find(v,N[c])
        if f: lines[f'{c}|{r[0]}']=f
print(len(lines),{k:(v[0],v[1][v[2]]) for k,v in list(lines.items())[:20]}); print('없는 것',[c for c in cols if f'{c}|2026Q3' not in lines])
ev=[x for t in 'BIA' for p in glob.glob(f'/tmp/events-kr/list/{t}-*') for x in json.load(gzip.open(p,'rt')) if x[0]==C]
skip=re.compile('주주명부|안내공시|실적공시예고|소유주식변동|의결권|주주총회소집공고|IR')
ev=sorted(([x[1],x[2],re.sub(r'\s+',' ',x[3])] for x in ev if not skip.search(x[3])),reverse=True)
json.dump({'lines':lines,'ev':ev},open('src/prodemo.json','w'),ensure_ascii=False,separators=(',',':')); print(len(ev),ev[:14])
