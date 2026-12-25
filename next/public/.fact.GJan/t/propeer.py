#!/usr/bin/env python3
"""비교 탭에서 추천할 회사와, 업종 안 자리를 잴 회사 무리를 모든 회사에 만들어요. → public/propeer.js
재료 여섯: 첫 AI(14차, 16차), 재순위(12차, 14차, 16차), 글자 규칙. 눈금이 달라 점수 대신 등수로 합쳐요: 1/(20+등수)를 더하고 무게는 모두 1.
칸 둘: 같은 사업(재순위 평균 0.5 이상, 최대 4), 가까운 회사(0.2 이상이거나 보고서가 경쟁사로 이름 댐, 최대 6). 업종과 매출로 채우던 것은 없앴어요.
이름 앞말이 같은 계열사와 지주회사는 추천에서 빼요. 까닭은 pronear.py 가 회사마다 작은 파일로 만들어요. 견준 기록: 보고서가 이름 댄 경쟁사가 네 곳 안 32 → 50%."""
import sys
import json,gzip,math,collections,re
s=open('/tmp/wtpro/next/public/prokr.js').read(); P=json.loads(s[s.index('{'):s.rindex('}')+1]); C=P['co']; Q=P['Q']; ci={k:i for i,k in enumerate(P['cols'])}
B='/tmp/ai-j13/train/compare/results/'; r14=json.load(gzip.open(B+'20261220-0523/rerank-scores.json.gz')); r16=json.load(gzip.open(B+'20261222-0527/rerank-scores.json.gz')); 
d=[k for k in r14 if isinstance(r14[k],dict)][-1]; a14,a16=r14[d],r16[d]; G=lambda f: json.load(gzip.open(f)); k14=G(B+'20261220-0523/ai_rank.json.gz'); k16=G(B+'20261222-0527/ai_rank.json.gz'); a12=G(B+'20261211-1449/rerank-scores.json.gz')['scores']; rule=G(B+'../data/rule_top.json.gz')
NAMED={(x['a'][3:],x['b'][3:]):x['s'] for x in map(json.loads,open(B+'../kr_named.jsonl')) if x['how'] in ('list','table','zone')}   # 사업보고서가 경쟁사로 이름 댄 짝

def rev(c):
    v=C[c]; r=[x[ci['rev']] if x else None for x in v[7]][-5:]; r=[x for x in r if x is not None and x>0]; return sum(r[-4:]) if len(r)>=4 else None
RV={c:rev(c) for c in C}
def sc(c):
    S=collections.defaultdict(float)
    for a in (a14,a16):
        for i,p in a.get('KR:'+c,[]):
            if i[:3]=='KR:' and i[3:] in C and i[3:]!=c: S[i[3:]]+=p/2
    return S
SC={c:sc(c) for c in C}
def gap(a,b): return 9 if not RV[a] or not RV[b] else abs(math.log10(RV[a]/RV[b]))
GEN={'코스','에코','메타','네오','넥스','바이','디지','코아','인포','파인','서부','삼성전' and '삼화','한국','대한','동양','서울','신성','대성','제일','우리','미래','코리','아이','에스','디에','케이','에이','엔에','제이','엘에','인터','유니','바이','글로','세종','동아','태광','대원','동원','삼양','국제','신한'}-{'신한','우리','미래','태광','동원','삼양'}
def brand(n):
    n=re.sub(r'^\(주\)|\s','',n)
    if n in ('케이티앤지','지에스이'): return None   # KT, GS 와 다른 회사
    for k,e in (('에스케이','SK'),('케이티','KT'),('엘지','LG'),('엘에스','LS'),('지에스','GS'),('씨제이','CJ')): n=re.sub('^'+k,e,n)
    m=re.match(r'(HD현대|HD|SK|LG|LS|LX|CJ|GS|KG|DL|DB|KT|NH|KB|BNK|JB|iM|KCC|OCI|HDC|SM|JW|DI|HL|HS|SB|SG|SNT|TKG|YG|BGF|KBI|HLB|SGC)',n)
    if m: return m[1][:2] if m[1].startswith('HD') and m[1]!='HDC' else m[1]
    b=n[:2]; return None if b in GEN or not re.match('[가-힣]{2}',b) else b
SUB={frozenset((a,b)) for a,v in json.load(open(__file__.rsplit('/',1)[0]+'/sub.json')).items() for b in v}   # 보고서와 공시에서 찾은 모회사와 자회사 (prosub.py)
for _a,_v in json.loads((lambda s:s[s.index('BIZ = {')+6:s.rindex('}')+1])(open(__file__.rsplit('/',1)[0]+'/../src/prohold.js').read())).items():   # 지주회사 표에 적은 자회사
    for _p in _v.get('p',[]): SUB.add(frozenset((_a,_p.split(':')[-1])))
def kin(a,b):
    if frozenset((a,b)) in SUB: return True
    m,n=[re.sub(r'\s','',C[x][0]) for x in (a,b)]; x,y=brand(m),brand(n)
    if x and x==y: return True
    return len(m)>3 and m[:4]==n[:4]   # 흔한 앞말은 네 글자까지 같아야 계열사
def group(c,p1=.55,mx=60):
    H={i:p for i,p in SC[c].items() if p>=p1}; G=collections.Counter()
    for i,p in H.items():
        for j,q in SC[i].items():
            if q>=p1 and j!=c: G[j]+=1
    need=max(2,.3*len(H)); return {c}|set(H)|{j for j,m in G.items() if m>=need}

FIN=re.compile('금융|카드|캐피탈|증권|은행|신한지주|인베스트|벤처|창투|리츠|스팩|저축|신탁|자산운용')
HAND={'000150','000880','034730','003550','001040','078930','028260'}   # 이름에 지주가 없지만 자회사를 거느리는 것이 본업인 곳: 두산 한화 SK LG CJ GS 삼성물산
HOLD={c for c in C if (c in HAND or re.search('홀딩스|지주$',C[c][0]) or C[c][2]=='지주·투자' and c in HAND) and not FIN.search(C[c][0])}-{'0126Z0'}   # 삼성에피스홀딩스는 이름만 지주이고 매출이 바이오시밀러
FILL=json.load(open(__file__.rsplit('/',1)[0]+'/peerfill.json'))   # AI 점수로는 문턱을 못 넘지만 사업 글을 읽고 분명한 곳만 손으로 이은 것
TXT={json.loads(l)['id'][3:] for l in open(B+'../data/companies.jsonl') if '"KR:' in l[:20]}
NONE={'033780'}   # 손으로 확인: 국내에 같은 사업(담배)을 하는 상장사가 없음
ids=lambda l:[x[0] if isinstance(x,list) else x for x in l]
SRC=[{a:ids(v) for a,v in d.items()} for d in (k16,k14,a16,a14,a12,rule)]
def score(c,b):   # 재순위 점수: 한 판에만 있으면 그 판의 점수(예전에는 반값이 되어 578짝이 사라졌음)
    v=[p for a in (S14,S16) if (p:=a.get(c,{}).get(b)) is not None]; return sum(v)/len(v) if v else 0
S14,S16=[{a[3:]:{i[3:]:p for i,p in v if i[:3]=='KR:'} for a,v in d.items() if a[:3]=='KR:'} for d in (a14,a16)]
def fused(c,k=20):
    f=collections.defaultdict(float)
    for d in SRC:
        n=0
        for i in d.get('KR:'+c,[]):
            b=i[3:]
            if i[:3]!='KR:' or b not in C or b==c or kin(c,b) or b in HOLD: continue
            n+=1; f[b]+=1/(k+n)
    return sorted(f,key=lambda b:(-f[b],b))
THM=collections.defaultdict(set)
_w=open('/tmp/wtpro/next/public/findw.js').read(); _w=json.loads(_w[_w.index('{'):_w.rindex('}')+1])
for _i,_x in enumerate(_w['x']):
    for _c,_h in _x.items():
        if _h[0]>=3: THM[_c].add(_i)
def okay(c,b,q):   # 가까운 회사로 보일 만한가: 이름 댐, 점수 0.35, 또는 0.25 넘고 업종이나 제품이 같음 (엉뚱한 곳 17 → 13%)
    return (c,b) in NAMED and q>=.1 or q>=.35 or q>=.25 and (C[b][2]==C[c][2] or bool(THM[c]&THM[b]))
_n8=lambda d:{a[3:]:{i[3:] for i in ids(v)[:40]} for a,v in d.items() if a[:3]=='KR:'}
RU40=_n8(rule); BIZ=(lambda s:{k:set(v['i']) for k,v in json.loads(s[s.index('BIZ = {')+6:s.rindex('}')+1]).items()})(open(__file__.rsplit('/',1)[0]+'/../src/prohold.js').read())
IND=lambda c:{C[c][2]}|BIZ.get(c,set())
def thin(c,b):   # AI 점수 말고는 아무 근거가 없는 짝: 업종도 제품 낱말도 이름 댐도 글 겹침도 부문도 다름. 점수가 0.6 아래면 뺀다 (읽은 것 가운데 엉뚱한 줄이 셋에 하나)
    import proseg as S
    return not (IND(c)&IND(b) or THM[c]&THM[b] or (c,b) in NAMED or (b,c) in NAMED or b in RU40.get(c,()) or c in RU40.get(b,()) or S.match(c,b)[0]>=.15)
def lone(l): return [b for b in l if not (C[b][2]=='지주·투자' and any(x!=b and kin(x,b) for x in l))]   # 모회사와 자회사가 같이 서면 자회사만
def near(c):   # [같은 사업, 가까운 회사]
    F=lone([b for b in fused(c) if score(c,b)>=.1 and not (score(c,b)<.6 and thin(c,b))]); p=[b for b in F if score(c,b)>=(.65 if thin(c,b) else .5)][:4]; more=[b for b in F if b not in p and (c,b) in NAMED and score(c,b)>=.1]+[b for b in F if b not in p and (c,b) not in NAMED and okay(c,b,score(c,b))]; return p,more[:6]
def main():
    out={}; n=collections.Counter()
    for c in C:
        if c in HOLD:   # 지주회사는 지주회사끼리, 매출이 가까운 순서
            p=sorted((i for i in HOLD if i!=c and not kin(c,i) and gap(c,i)<1.2),key=lambda i:gap(c,i))[:4]; out[c]=[[],p,sorted(HOLD),'지주회사']; n['지주회사']+=1; continue
        p,more=([],[]) if c in NONE else near(c)
        if not p and not more: more=[b for b in FILL.get(c,[]) if b in C and not kin(c,b)]
        no='' if p or more else 1 if c not in TXT else 2 if c in NONE else 3; n['까닭',no]+=1   # 1: 읽은 사업 글이 없음, 2: 국내에 같은 사업이 없음, 3: 겹치는 곳을 못 찾음
        first=[] if p else [b for b in more if C[b][2]==C[c][2] or score(c,b)>=.35 or (c,b) in NAMED][:3]   # 같은 사업이 없을 때 처음 놓을 곳: 업종도 다르고 점수도 낮으면 놓지 않음
        g=group(c,.65)&set(C); g=sorted(g) if len(g)>=10 else 0
        n['비슷한 상장사 없음']+=not p and not more
        out[c]=[p,more,g,'',first,no]; n['같은 사업 있음']+=bool(p); n['가까운 회사 있음']+=bool(more); n['무리 따로' if g else '업종 분류대로']+=1
    U=[]; ix={}
    for c,v in out.items():
        if v[2]: k=' '.join(v[2]); v[2]=ix.setdefault(k,len(ix)+1)
    t='window.PROPEER='+json.dumps({'g':[k for k in ix],'co':{c:[' '.join(v[0]),' '.join(v[1]),v[2]]+([v[3]] if v[3] else ['',' '.join(v[4])]+([v[5]] if v[5] else []) if len(v)>4 and (v[4] or v[5]) else []) for c,v in out.items()}},ensure_ascii=False,separators=(',',':'))+';\n'
    open('/tmp/wtpro/next/public/propeer.js','w').write(t); print(dict(n),'무리',len(ix),'크기',len(t))
if __name__=='__main__': main()
