#!/usr/bin/env python3
"""비교 탭에서 추천할 회사와, 업종 안 자리를 잴 회사 무리를 모든 회사에 만들어요. → public/propeer.js
재료: 비슷한 회사 AI(14차, 16차)의 점수, 매출 크기, 공시의 업종 분류. 이름 앞말이 같은 계열사는 추천에서 빼요.
추천은 AI 가 같은 사업이라고 본 곳만(점수 0.5 이상). 모자라면 업종이 같고 매출이 가까운 곳을 더하되, 화면에서 그렇다고 알려요."""
import sys
import json,gzip,math,collections,re
s=open('/tmp/wtpro/next/public/prokr.js').read(); P=json.loads(s[s.index('{'):s.rindex('}')+1]); C=P['co']; Q=P['Q']; ci={k:i for i,k in enumerate(P['cols'])}
B='/tmp/ai-j13/train/compare/results/'; r14=json.load(gzip.open(B+'20261220-0523/rerank-scores.json.gz')); r16=json.load(gzip.open(B+'20261222-0527/rerank-scores.json.gz')); 
d=[k for k in r14 if isinstance(r14[k],dict)][-1]; a14,a16=r14[d],r16[d]; k14=json.load(gzip.open(B+'20261220-0523/ai_rank.json.gz')); k16=json.load(gzip.open(B+'20261222-0527/ai_rank.json.gz'))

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
# 업종 이웃: 분류가 달라도 AI 이웃이 많이 속한 분류면 같은 업종으로 봄
def cats(c):
    n=collections.Counter()
    for i,p in sorted(SC[c].items(),key=lambda z:-z[1])[:10]:
        if p>.6: n[C[i][2]]+=p
    n[C[c][2]]+=1.5; return n
CT={c:cats(c) for c in C}
def pick(c,wc,wg,th,n=4):
    t=sum(CT[c].values()); R=[]
    for i,p in SC[c].items():
        same=max(CT[c][C[i][2]]/t, 1. if C[i][2]==C[c][2] else 0); s=p+wc*same-wg*min(2,gap(c,i))
        if p>=th: R.append((s,i))
    return [i for s,i in sorted(R,reverse=True)[:n]]
GEN={'코스','에코','메타','네오','넥스','바이','디지','코아','인포','파인','서부','삼성전' and '삼화','한국','대한','동양','서울','신성','대성','제일','우리','미래','코리','아이','에스','디에','케이','에이','엔에','제이','엘에','인터','유니','바이','글로','세종','동아','태광','대원','동원','삼양','국제','신한'}-{'신한','우리','미래','태광','동원','삼양'}
def brand(n):
    n=re.sub(r'^\(주\)|\s','',n); m=re.match(r'(HD현대|HD|SK|LG|LS|LX|CJ|GS|KG|DL|DB|KT|NH|KB|BNK|JB|iM|KCC|OCI|HDC|SM|JW|DI|HL|HS|SB|SG|SNT|TKG|YG)',n)
    if m: return m[1][:2] if m[1].startswith('HD') and m[1]!='HDC' else m[1]
    b=n[:2]; return None if b in GEN or not re.match('[가-힣]{2}',b) else b
def kin(a,b):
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
HOLD={c for c in C if (c in HAND or re.search('홀딩스|지주$',C[c][0]) or C[c][2]=='지주·투자' and c in HAND) and not FIN.search(C[c][0])}
def main():
    out={}; n=collections.Counter()
    for c in C:
        if c in HOLD:   # 지주회사는 지주회사끼리, 매출이 가까운 순서
            p=sorted((i for i in HOLD if i!=c and not kin(c,i) and gap(c,i)<1.2),key=lambda i:gap(c,i))[:4]; out[c]=[[],p,sorted(HOLD),'지주회사']; n['지주회사']+=1; continue
        p=[i for i in pick(c,.5,.3,.5,14) if not kin(c,i)][:4]; more=[]
        if len(p)<3 and RV[c]:   # 업종이 같은 곳 가운데 매출이 가까운 순서
            more=sorted((i for i in C if i!=c and i not in p and C[i][2]==C[c][2] and not kin(c,i) and gap(c,i)<1),key=lambda i:gap(c,i))[:4-len(p)]
        g=group(c,.65)&set(C); g=sorted(g) if len(g)>=10 else 0
        if not p and not more:   # 매출이 많이 다르더라도 업종이 같은 곳. 그래도 없으면 비워 두고 화면에 없다고 적어요
            more=sorted((i for i in C if i!=c and C[i][2]==C[c][2] and C[c][2] not in ('기타','기타 제조') and not kin(c,i) and RV[i]),key=lambda i:gap(c,i))[:3]; n['매출이 달라도 같은 업종' if more else '비슷한 상장사 없음']+=1
        out[c]=[p,more,g,'']; n[f'추천 {len(p)}+{len(more)}']+=1; n['무리 따로' if g else '업종 분류대로']+=1
    U=[]; ix={}
    for c,v in out.items():
        if v[2]: k=' '.join(v[2]); v[2]=ix.setdefault(k,len(ix)+1)
    t='window.PROPEER='+json.dumps({'g':[k for k in ix],'co':{c:[' '.join(v[0]),' '.join(v[1]),v[2]]+([v[3]] if v[3] else []) for c,v in out.items()}},ensure_ascii=False,separators=(',',':'))+';\n'
    open('/tmp/wtpro/next/public/propeer.js','w').write(t); print(dict(n),'무리',len(ix),'크기',len(t))
if __name__=='__main__': main()
