#!/usr/bin/env python3
"""상장된 자회사 짝을 사업보고서 글과 공시에서 찾아요 → tools/sub.json {모회사: [자회사]}. 비슷한 회사 추천에서 서로 빼는 데 써요.
근거 둘: 보고서가 "종속회사인 ○○", "자회사 ○○"라고 적은 것, 공시의 자회사 이름 칸(fact 의 deal.sub)."""
import glob,gzip,json,os,re,collections
PUB='/tmp/wtpro/next/public/'; s=open(PUB+'prokr.js').read(); C=json.loads(s[s.index('{'):s.rindex('}')+1])['co']; H=os.path.dirname(os.path.abspath(__file__))
sq=lambda n:re.sub(r'\(주\)|㈜|주식회사|\s','',n); NM={sq(v[0]):c for c,v in C.items() if len(sq(v[0]))>=3}
names=sorted(NM,key=len,reverse=True); ALT='|'.join(map(re.escape,names)); JO=r'(?:㈜|\(주\))?(?:은|는|이|가|을|를|의|와|과|도|에|로|으로|에서|에서는|및)?(?![가-힣A-Za-z0-9&])(?! [A-Z][A-Za-z]{2})'
R=[re.compile(r'(?<![가-힣])(?:당사의 ?|회사의 ?|연결실체의 ?|주요 ?|당사 ?|연결대상 ?|\[주요)?(?:종속회사|자회사|종속기업)(?:인|중|로는| ?:)? ?(?:\(주\) ?|㈜ ?|주식회사 ?)?('+ALT+')'+JO),re.compile(r'(?<![가-힣A-Za-z0-9])('+ALT+r')(?:\(주\)|㈜)? ?\((?:주요)?(?:종속회사|자회사|종속기업)\)')]
out=collections.defaultdict(dict)
for f in sorted(glob.glob('/tmp/ai-j13/corpus/kr/*.json.gz')):
    c=os.path.basename(f)[:-8]
    if c not in C: continue
    r=json.load(gzip.open(f))['reports']; t=json.dumps(r[max(r)],ensure_ascii=False).replace('\\n','\n'); 
    for line in t.split('\n'):
        if not re.search('종속회사|자회사|종속기업',line): continue
        z=re.sub(r'[ \t]+',' ',line)
        for q in R:
            for m in q.finditer(z):
                b=NM[m[1]]
                if b!=c and not re.search(r'(그|[가-힣]의|업체|경쟁사) ?$',re.sub(r'(당사|회사|연결실체)의 ?$','',z[max(0,m.start()-12):m.start()])): out[c].setdefault(b,z[max(0,m.start()-30):m.end()+30])
for f in glob.glob(PUB+'fact/*.js'):
    c=os.path.basename(f)[:-3]; s=open(f).read(); d=json.loads(s[s.index(']=')+2:].rstrip().rstrip(';'))
    for x in d.get('deal') or []:
        b=NM.get(sq(x.get('sub') or ''))
        if b and b!=c: out[c].setdefault(b,'공시의 자회사 칸')
for c,v in {'003490':['020560','272450','298690','005430'],'004170':['037710']}.items():   # 글에 안 적혀 있어 손으로: 대한항공, 신세계
    for b in v: out[c].setdefault(b,'손으로')
json.dump({c:sorted(v) for c,v in sorted(out.items())},open(H+'/sub.json','w'),ensure_ascii=False); print('모회사',len(out),'짝',sum(map(len,out.values())))
if __name__=='__main__':
    import random; random.seed(2); L=[(C[c][0],C[b][0],w) for c,v in out.items() for b,w in v.items()]; [print(*x,sep=' | ') for x in random.sample(L,min(45,len(L)))]
