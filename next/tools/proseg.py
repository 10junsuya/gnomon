#!/usr/bin/env python3
"""부문마다 비슷한 회사. 사업보고서에서 읽은 부문(이름, 품목, 매출 비중)끼리 견줘요. 두 부문 넘는 회사만 → pronear.py 가 회사 파일에 같이 넣어요.
이름 댄 계열사(LG에너지솔루션, 한화오션)와 prohold.js 의 대표 자회사의 이웃, 자기 AI 후보 가운데 이 부문을 하는 곳, 그 부문이 본업인 곳의 이웃을 등수로 합쳐요.
보이는 것은 근거가 두 겹이고, 상대 회사의 부문 글이 실제로 겹치거나 대표 자회사의 가까운 회사일 때뿐이에요. 사람이 읽은 엉뚱한 비율은 공부-p.md 에."""
import re,math,collections,json,functools,os
import propeer as PP
C=PP.C; BIZ=(lambda s:json.loads(s[s.index('BIZ = {')+6:s.rindex('}')+1]))(open(os.path.dirname(os.path.abspath(__file__))+'/../src/prohold.js').read())
CO={(c:=json.loads(l))['id'][3:]:c.get('rtext') or c['text'] for l in open(PP.B+'../data/companies.jsonl') if '"KR:' in l[:20]}; FW=PP._w
PP.brand=functools.lru_cache(None)(PP.brand); PP.kin=functools.lru_cache(None)(PP.kin); PP.fused=functools.lru_cache(None)(PP.fused)
def split(s):   # 괄호 밖 쉼표에서 나눔
    o=[];d=0;b=''
    for ch in s:
        if ch in '([': d+=1
        if ch in ')]': d=max(0,d-1)
        if ch==',' and d==0: o.append(b); b=''
        else: b+=ch
    return [x.strip() for x in o+[b] if x.strip()]
PP.brand=functools.lru_cache(None)(PP.brand); PP.kin=functools.lru_cache(None)(PP.kin); PP.fused=functools.lru_cache(None)(PP.fused)
JUNK=re.compile(r'제 ?품상 ?품|제 ?품|상 ?품|용 ?역|기타 ?매출\s*등?|수출|내수|등$|외$|연결|㈜|\(주\)|주식회사|부문$|사업부$|사업$|및$')
def clean_name(s):
    s=re.sub(r'\((?:주\d*|\*?\d+)\)|\*\d+|\(\*\)','',s); s=re.sub(r'\s+',' ',s).strip(' -—·,/'); s=re.sub(r'(?<![가-힣])(?:[가-힣] ){1,}[가-힣](?![가-힣])',lambda m:m[0].replace(' ',''),s)   # '엔 진 기 계' → '엔진기계'
    return re.sub(r'^(부정|상|건|식)\s(형|사|설|품)$',r'\1\2',s)
def segs(c):
    t=CO.get(c,''); S=[]
    for name,p,items in re.findall(r'([^;/:]{2,60}?) \(매출 (\d+)%\)(?:: ([^;/]*))?',t): S.append([clean_name(name),clean_name(re.sub(r'^(?:제 ?품상 ?품|상품 ?·제품|제품|상 ?품|용 ?역 ?등?|기타|제품,공사|제품,용역 등)\s*—\s*','',items)),float(p)])
    m=re.search(r'주력 사업: (.*?)(?: / (?:주력 제품|회사 소개|사업부문)|$)',t)
    if m:
        for x in split(m[1]):
            p=re.search(r'(\d+(?:\.\d+)?)%\s*$',x); y=re.sub(r'\s*\d+(?:\.\d+)?%\s*$','',x); q=re.match(r'([^(]+)\((.*)\)\s*$',y); nm,it=(q[1].strip(),q[2]) if q else (y,'')
            if p: 
                P=float(p[1]); dup=[s for s in S if abs(s[2]-P)<=6 and (nm.replace(' ','')[:3]==s[0].replace(' ','')[:3])]
                if dup: 
                    if len(it)>len(dup[0][1]): dup[0][1]=it
                elif not S or sum(s[2] for s in S)+P<=112: S.append([nm,it,P])
            elif not S and len(split(m[1]))==1: S.append([nm[:40],it,100.])
    if m:   # '주력 사업' 줄은 사람이 다듬은 요약이라, 비중이 둘 넘게 적혀 있으면 그 줄을 믿는다 (HD현대 조선 42%, 정유 38%)
        U=[]
        for x in split(m[1]):
            p=re.search(r'(\d+(?:\.\d+)?)%\s*(?:\([^)]*\))?$',x)
            if p: y=x[:p.start()].strip(); g=re.match(r'([^(]+)\((.*)\)\s*$',y); U.append([clean_name(g[1]),g[2],float(p[1])] if g else [clean_name(y),'',float(p[1])])
        if len(U)>=2 and 50<=sum(u[2] for u in U)<=112:
            for u in U:
                d=[s for s in S if abs(s[2]-u[2])<=3 and s[0].replace(' ','')[:2]==u[0].replace(' ','')[:2]]
                if d and len(d[0][1])>len(u[1]): u[1]=d[0][1]
            S=U
    S=[s for s in S if s[2]>=5 and not re.match(r'^(기타|기 ?타|합 ?계|소 ?계|연결|내부|국내|해외|수출|내수|지주|배당|임대료?$|제품$|상품$)',s[0].replace(' ',''))]
    S.sort(key=lambda s:-s[2]); o=[]; tot=0
    for s in S:
        if any(s[0]==x[0] for x in o): continue
        if tot+s[2]>104: continue
        tot+=s[2]; o.append(s)
    return o[:6]
SG={c:segs(c) for c in C}
def grams(t):
    t=re.sub(r'(?:OLED ?디스플레이 ?)?(?:메탈|금속|섀도우?) ?마스크','FMM',t); t=JUNK.sub(' ',t); o=set()   # 보건용 마스크와 OLED 금속 마스크는 다른 물건
    for w in re.findall(r'[가-힣]{2,}|[A-Za-z][A-Za-z\-]+',t):
        if w[0].isascii(): o.add(w.lower())
        else: o|={w[i:i+2] for i in range(len(w)-1)}
    return o
ST=set(''.join(['사업 부문 업부 제품 상품 매출 기타 서비 비스 판매 제조 생산 관련 부품 소재 장비 시스 스템 솔루 루션 용품 개발 유통 산업 전자 화학 국내 해외 및판 및제 용역 임대 영업 플랫 랫폼 바이 이오 토탈 system parts kit system service products device module']).split())
ALI=[(z,w[0]) for w in FW['w'] for z in w if len(z)>1]
def themes(t): return {'T:'+k for z,k in ALI if (z in t if not z.isascii() else re.search(r'(?<![A-Za-z0-9])'+re.escape(z)+r'(?![A-Za-z0-9])',t,re.I))}
VEC={}; DF=collections.Counter()
for c,S in SG.items():
    for i,s in enumerate(S):
        g=(grams(s[0]+' '+s[1])-ST)|themes(s[0]+' '+s[1]); VEC[c,i]=g
        for x in g: DF[x]+=1
NS=len(VEC); idf={x:math.log(NS/(1+n)) for x,n in DF.items()}; NM={k:math.sqrt(sum(idf[x]**2 for x in sorted(g))) or 1 for k,g in VEC.items()}; INV=collections.defaultdict(list)
for k,g in VEC.items():
    for x in g: INV[x].append(k)
def sim(k,l): return round(sum(idf[x]**2 for x in sorted(VEC[k]&VEC[l]))/(NM[k]*NM[l]),6)
def seglike(c,i):
    s=collections.defaultdict(float)
    for x in sorted(VEC[c,i]):
        if DF[x]>NS*.06: continue
        for l in INV[x]:
            if l[0]!=c: s[l]+=idf[x]**2
    return {l:round(v/(NM[c,i]*NM[l]),6) for l,v in s.items()}
def ok(c,b): return b!=c and b not in PP.HOLD and not PP.kin(c,b)
def match(a,b):   # 두 회사에서 가장 닮은 부문 짝
    z=[(sim((a,i),(b,j)),i,j) for i in range(len(SG[a])) for j in range(len(SG[b]))]; return max(z) if z else (0,0,0)
nz=lambda n:re.sub(r'\(주\)|㈜|주식회사|\s','',n)
LN=sorted(((nz(v[0]),c) for c,v in C.items() if len(nz(v[0]))>=3),key=lambda z:-len(z[0]))
def LNF(c): return [(n,b) for b in FAM[c] for n in [nz(C[b][0])] if len(n)>=3]
def named(c,i):   # 부문 글에 이름이 나온 상장 계열사 (한화오션, LG에너지솔루션, 이노텍)
    t=nz(SG[c][i][0]+' '+SG[c][i][1]); o=[]
    for n,b in LNF(c):
        m=re.sub(r'^(LG|SK|CJ|GS|LS|HD현대|HD|한화|롯데|삼성|두산|포스코|POSCO|현대|KT|신세계|효성|코오롱)','',n)
        if n in t or (len(m)>=3 and t.startswith(m)): o.append(b)
    if not o:   # 이름이 없으면, 같은 그룹의 상장사 가운데 이 부문이 본업인 곳 (CJ 물류 → CJ대한통운)
        z=[]
        for b in FAM[c]:
            if b in o or b in PP.HOLD: continue
            for j,s in enumerate(SG[b]):
                if s[2]>=45:
                    v=sim((c,i),(b,j))
                    if v>=.25: z.append((-v,b))
        o+=[b for _,b in sorted(z)][:2-len(o)]
    return o[:2]
_n4,_br=collections.defaultdict(set),collections.defaultdict(set)
for c in C:
    n=re.sub(r'\s','',C[c][0]); _br[PP.brand(n)].add(c)
    if len(n)>3: _n4[n[:4]].add(c)
_sb=collections.defaultdict(set)
for x in PP.SUB: a,b=tuple(x); _sb[a].add(b); _sb[b].add(a)
def _fam(c): n=re.sub(r'\s','',C[c][0]); b=PP.brand(n); return sorted(((_br[b] if b else set())|(_n4[n[:4]] if len(n)>3 else set())|_sb[c])-{c})
FAM={c:[b for b in _fam(c) if b in C] for c in C}
AI={}
def pool(c):
    if c not in AI:
        r={}
        for d in (PP.k16,PP.k14):
            for q,x in enumerate(PP.ids(d.get('KR:'+c,[]))[:100]):
                if x[:3]=='KR:' and x[3:] in C: r[x[3:]]=min(q,r.get(x[3:],999))
        AI[c]=r
    return AI[c]
HAND={(c,k[0]):k[1] for c,v in BIZ.items() for x in v.get('p',[]) if ':' in x for k in [x.split(':')]}   # "금융:088350" 처럼 부문을 손으로 이은 것
@functools.lru_cache(None)
def proxies(c):   # 부문 번호 → 그 부문을 대표하는 상장 계열사
    o={i:named(c,i) for i in range(len(SG[c]))}
    for (a,w),p in HAND.items():
        if a==c:
            for i,s in enumerate(SG[c]):
                if w in s[0]: o[i]=[p]
    for p in BIZ.get(c,{}).get('p',[]):
        if ':' in p or any(p in v for v in o.values()): continue
        z=[(sim((c,i),(p,j)),i) for i in range(len(SG[c])) for j in range(len(SG[p]))]
        if z and max(z)[0]>=.1: i=max(z)[1]; o[i]=[p]+[x for x in o[i] if x!=p][:1]
    seen=set()   # 한 계열사는 한 부문만 대표한다 (CJ제일제당은 식품이지 BIO 가 아님)
    for i in sorted(o,key=lambda i:(not any(a==c and w in SG[c][i][0] for a,w in HAND),-SG[c][i][2])): o[i]=[p for p in o[i] if p not in seen]; seen|=set(o[i])
    return o
TIX={w[0]:i for i,w in enumerate(FW['w'])}
VAGUE=re.compile(r'^(기타|종속회사|라이선스|일반제제류|상품제품용역|제품|상품|용역|임가공|사업수익|전산|프로페셔널|서비스|국내|해외|수출|내수|부품|소재|라이선스 매출|제조|판매|유통|도소매|건축|교통|민수|개발|운영)?\s*(매출|수익|부문|사업|사업부|사업부문|서비스|상품|제품| 등| 외)*$')
def bad(s): return bool(VAGUE.match(s[0].strip())) and (len(s[1])<4 or bool(VAGUE.match(s[1].split(' — ')[0].strip())))
def rec(c,i,n=3):
    if bad(SG[c][i]) and not proxies(c).get(i): return []
    L=seglike(c,i); best={}; own=pool(c); nm=proxies(c).get(i,[])
    for (b,j),v in L.items():
        if v>best.get(b,(0,0))[0]: best[b]=(v,j)
    f=collections.defaultdict(float); link=collections.Counter(); via=set(); pct=lambda b:SG[b][best[b][1]][2]
    if c in PP.HOLD: nm=[p for p in nm if any(x.split(':')[-1]==p for x in BIZ.get(c,{}).get('p',[])) or any(n in nz(SG[c][i][0]+SG[c][i][1]) for n,b in LNF(c) if b==p)]   # 지주회사는 손으로 이었거나 이름이 적힌 계열사만
    for p in nm:   # 1) 대표 계열사의 이웃
        z=[b for b in PP.fused(p) if ok(c,b) and PP.score(p,b)>=.5][:12]
        for q,b in enumerate(z): f[b]+=2/(10+q); link[b]+=2; via.add(b)
    hit=sorted((b for b in own if b in best and best[b][0]>=.12),key=lambda b:(-best[b][0]*(.6+pct(b)/250),b))   # 2) 자기 AI 후보 가운데 이 부문과 닮은 곳
    for q,b in enumerate(hit[:20]):
        if ok(c,b): f[b]+=1/(10+q); link[b]+=1+(best[b][0]>=.3)
    pure=[b for b in hit if best[b][0]>=.2 and pct(b)>=45 and b not in PP.HOLD][:4]   # 3) 그 부문이 본업인 곳의 이웃
    for r,p in enumerate(pure):
        for q,b in enumerate(PP.fused(p)[:12]):
            if ok(c,b) and PP.score(p,b)>=.5: f[b]+=1/((2+r)*(10+q)); link[b]+=1
    for t in [] if c in PP.HOLD else sorted(themes(SG[c][i][0]+' '+SG[c][i][1])):   # 4) 같은 산업 낱말이 매출이나 제품에 뚜렷이 적힌 곳
        k=TIX[t[2:]]
        if len(FW['x'][k])<=130:
            for q,b in enumerate([b for b in own if k in PP.THM[b] and ok(c,b)][:6]): f[b]+=1/(10+q); link[b]+=2; via.add(b)
    for b in f:
        if PP.score(c,b)>=.35 and best.get(b,(0,))[0]>=.1: f[b]+=.03; link[b]+=1
    out=[]
    for b in sorted(f,key=lambda b:(-f[b],b)):
        v,j=best.get(b,(0,None)); real=j is not None and v>=(.2 if b in via else .3) and SG[b][j][2]>=(10 if b in via else 25) and not bad(SG[b][j])
        if link[b]>=2 and (real or b in via): out.append([b,label(SG[b][j]) if real else '',round(SG[b][j][2]) if real else 0])
        if len(out)==n: break
    return out
def label(s):   # 화면에 적을 부문 이름
    s=[re.sub(r'\s*\d+(\.\d+)?%.*$','',s[0]),re.sub(r'\s*\d+(\.\d+)?%.*$','',s[1])]; a=re.sub(r'\s*(사업부문|사업부|부문|사업)(?: 계)?$| 계$','',re.sub(r'㈜|(?<=^SM)\)','',s[0])).strip() or s[0]; it=s[1].split(' — ')[0].strip(); it=re.sub(r'\s*(등|외)$','',it)
    if VAGUE.match(a) and it: it=it[:26]; return (it[:it.rindex('(')] if it.count('(')>it.count(')') and it.rindex('(')>3 else it).rstrip(' (,·')
    if it and len(a)+len(it)<=24 and it not in a and not re.search('매출|제품|상품|용역',it) and it.count('(')==it.count(')'): a=f'{a} ({it})' if '(' not in it else a
    a=a[:26]; a=a[:a.rindex('(')] if a.count('(')>a.count(')') else a; return a.rstrip(' (,·')
SKIP={('035810','가금'),('006880','식품 (고추장)'),('383800','폴리머'),('005440','푸드서비스'),('046310','레이더 디텍터'),('000390','건축용'),('112040','라이선스'),('376290','테블릿 디스플레이')}   # 읽어 보니 말만 같고 물건이 다른 부문
def groups(c,cur=None):   # 화면에 보일 부문: 매출의 10% 넘는 부문이 둘 이상이고, 그 가운데 추천이 있는 것
    # cur(이미 보이는 추천)을 주면, 가장 큰 부문과 이미 보이는 회사가 덮는 부문은 뺀다. 눈 가린 견주기에서 다 보이면 20 대 14 로 비겼고, 이렇게 거르면 33 대 9 로 이겼다
    S=[i for i,s in enumerate(SG[c]) if s[2]>=10]; o=[]
    if len(S)>=2:
        for i in S:
            if (c,label(SG[c][i])) in SKIP: continue
            if cur is not None and (SG[c][i][2]>=max(x[2] for x in SG[c]) or any(sim((c,i),(b,j))>=.15 for b in cur for j in range(len(SG[b])))): continue
            r=rec(c,i)
            if r: o.append([label(SG[c][i]),round(SG[c][i][2]),r])
    if not o and c in PP.HOLD:   # 부문 비중이 없는 지주회사: 대표 자회사마다
        for p in [x.split(':')[-1] for x in BIZ.get(c,{}).get('p',[])] or ([] if len(S)!=1 else []):
            r=[[b,'',0] for b in PP.fused(p) if ok(c,b) and PP.score(p,b)>=.5][:3]
            if r: o.append([C[p][0],0,r])
        if not o and S:
            r=rec(c,S[0])
            if r: o.append([label(SG[c][S[0]]),round(SG[c][S[0]][2]),r])
    return o
def main_same(a,b):   # 두 회사에서 가장 닮은 부문: [b 의 부문 이름, 비중]. 겹치는 글이 뚜렷할 때만
    v,i,j=match(a,b)
    return [label(SG[b][j]),round(SG[b][j][2])] if v>=.3 and SG[b][j][2]>=5 and not bad(SG[b][j]) else None
if __name__=='__main__':
    import sys
    for c in sys.argv[1:]:
        print('■',C[c][0])
        for n,p,r in groups(c): print('  ',n,f'{p}%','→',' · '.join(f'{C[b][0]}[{l} {q}%]' for b,l,q in r))
