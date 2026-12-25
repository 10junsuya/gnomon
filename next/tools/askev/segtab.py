"""부문 표 한 줄 읽기: 머리글 여러 줄과 숫자 칸을 맞춘다. 이름과 칸의 짝이 확실하지 않으면 None (읽지 않는다).
받은 글에는 합친 칸이 몇 칸짜리인지 적혀 있지 않다. 그래서 꼴을 셋으로 나눠 풀고, 어느 것이든 '부문 + 기타 + 조정 = 합계'가 숫자로 맞을 때만 돌려준다.
 ① 하나씩: 부문 A | B | C | (기타) | (조정) | 합계        이름 뒤에 남은 칸 수가 윗줄의 이름 수를 넘으면 버린다
 ④ 부문마다 [밖에 판 것 | 조정 | 합계]: group()
 ② 되풀이: 부문마다 [영업부문 | 부문간 제거한 금액]        한 부문이 여러 칸. 더한 값이 부문 값
 ③ 두 묶음: [A | B | (기타) | 합계] [A 의 조정 | B 의 조정 | (기타) | 합계] | 전체      부문 값 = 두 칸의 합(부문끼리 판 것을 뺀 값)
시험: tools/askev/test_seg.py (모든 회사)"""
import re
TOT=re.compile(r'(?:^|[ 문업]) ?계$|합 ?계|총계|소계|^계$|^총|합산|^전체|전체$|부문의 ?합|^연결$|연결 ?(?:금액|실체|기준|재무제표)?$|공시 ?금액|재무제표')
ADJ=re.compile(r'조정|제거|상계|(?<!국)내부|차감|미배분|배분되지|단순')
BOX=re.compile(r'^(?:(?:영업|보고)?부문|보고 ?부문 ?(?:합계)?|사업 ?부문|부문의 합계|기업 ?전체 ?총계|제품과 ?용역|지역|구분|과목)?$')   # 묶음의 이름이지 부문이 아니다
TIME=re.compile(r'시점|기간에 ?걸쳐|당기|당분기|전분기|3개월|누적|장부 ?(?:금액|가)|취득 ?원가|범위')
word=lambda z:bool(re.search('[가-힣A-Za-z]',z))
def close(a,b,k): return abs(a-b)<=max(k+1,abs(b)*2e-6)   # 줄마다 반올림한 끝자리만
def cells(H,c,num):
    """줄의 이름 칸을 뗀 숫자 칸과 줄 이름. 이름 칸이 둘이면 뒤의 것이 그 줄의 이름이다"""
    k=1
    while k<len(c)-1 and c[k] and num(c[k]) is None and word(c[k]): k+=1
    return [num(z) for z in c[k:]],c[k-1]
def isname(z): return word(z) and not BOX.match(z) and not TOT.search(z) and not ADJ.search(z)
def tail(H):
    """부문 줄 위의 머리글에서, 부문 뒤에 올 수 있는 칸들의 이름 수: (합계가 아닌 것, 합계)"""
    x=[z for h in H for z in h[1:] if word(z)]; return sum(not TOT.search(z) for z in x),sum(bool(TOT.search(z)) for z in x)
def one(S,rest,w,room):
    """부문 칸 S=[(이름, 칸들)] 뒤로 남은 칸이 기타, 조정, 합계로 풀리는가 → (조정 합, 합계)"""
    v=lambda j:w[j] or 0; run=sum(v(j) for _,ix in S for j in ix); s=run; tot=None; used=0; n=len(w)
    if sum(any(w[j] for j in ix) for _,ix in S)<1: return None
    for j in rest:
        if w[j] is None: continue
        if close(run,w[j],n) and w[j]!=0: 
            tot=run=w[j]
            if w[rest[-1]] is not None and close(tot,w[rest[-1]],n): break   # 뒤에 중단영업 칸이 끼어도 끝의 합계가 같으면 됐다
            continue
        if w[j]!=0: used+=1
        run+=w[j]
        tot=None
    return None if tot is None or used>room else (run-s,tot,used)
def group(H,w):
    """④ 부문마다 [부문의 합계 .. | 부문의 합계 합계]: 부문 값은 묶음의 끝 칸. 묶음 안의 덧셈이 모두 맞을 때만"""
    n=len(w); v=lambda j:w[j] or 0
    for i in range(1,len(H)):
        x=H[i]; g=len(x)//2
        if g<2 or len(x)%2 or x!=x[:2]*g or x[1]!=x[0]+' 합계' : continue
        h=next((h for h in H[i-1::-1] if len(h)==g and all(isname(z) or TOT.search(z) for z in h)),None)
        if not h or len(set(h))!=g or any(TIME.search(z) for z in h) or any(TOT.search(z) for z in h[:-1]): return None
        for k in (3,4):
            if not 0<=n-g*k<=3: continue
            G=[list(range(a*k,a*k+k)) for a in range(g)]
            if any(any(w[j] is not None for j in ix[:-1]) and not close(sum(v(j) for j in ix[:-1]),v(ix[-1]),n) for ix in G) or not any(w[ix[-1]] for ix in G): continue
            S=[(z,w[ix[-1]],[ix[-1]]) for z,ix in zip(h,G) if isname(z)]; rest=[G[-1][-1]] if TOT.search(h[-1]) else []; rest+=list(range(g*k,n)); s=sum(y or 0 for _,y,_ in S)
            if not [j for j in rest if w[j] is not None]: return S,0.,None,s
            r=one([(z,ix) for z,_,ix in S],rest,w,2); return r and (S,r[0],r[1],s)
        return None
    return None
def read(H,w):
    """[(이름, 값, 칸들)], 조정과 기타의 합, 합계, 부문의 합. w 는 숫자 칸(없으면 None)"""
    n=len(w); v=lambda j:w[j] or 0; r=group(H,w)
    if r: return r
    for i in range(len(H)-1,-1,-1):
        h=H[i]; nm=[z for z in h if isname(z)]
        if len(nm)<2: continue
        low=[x for x in H[i+1:] if len(x)>1]
        if any(TIME.search(z) for z in nm): 
            return None
        g=len(set(nm)); ok=None
        if len(nm)>g and nm==nm[:g]*(len(nm)//g) and len(set(nm[:g]))==g and not low and h==h[:len(h)*g//len(nm)]*(len(nm)//g) and h[:g]==nm[:g] and all(ADJ.search(z) for z in h if not isname(z)):   # ③ 묶음 m 개
            m=len(nm)//g; A=[v(j) for j in range(n)]
            for o in (0,1,2):
                for box in (1,0):   # 묶음마다 합계 칸이 있는 꼴, 끝에만 있는 꼴
                    b=g+o+box; e=n-m*b
                    if e not in(0,1) or b*m>n: continue
                    X=[A[q*b:q*b+g+o] for q in range(m)]; t=[A[q*b+g+o] if box and w[q*b+g+o] is not None else sum(X[q]) for q in range(m)]
                    if box and w[g] is None and o==0 or any(any(X[q]) and not close(sum(X[q]),t[q],n) for q in range(m)) or not any(X[0]): continue
                    if e and box and w[-1] is None and not any(any(X[q]) or t[q] for q in range(1,m)): e=0   # 조정과 끝 합계를 비워 둔 줄: 첫 묶음의 합계까지만 맞다
                    if e and (w[-1] is None or not close(sum(t),A[-1],2*n)): continue
                    S=[(z,sum(X[q][a] for q in range(m)) if any(w[q*b+a] is not None for q in range(m)) else None,[q*b+a for q in range(m)]) for a,z in enumerate(nm[:g])]
                    s=sum(x or 0 for _,x,_ in S); T=A[-1] if e else sum(t); return S,T-s,T if e else None,s
            return None
        if len(nm)!=g: return None if len(nm)>g and g>=2 and not(len(nm)%g==0) else (None if g>=2 and len(H[i-1] if i else [])<2 else None)
        k=1; q=len(h)
        for x in low:   # ② 아래 줄이 같은 꼴로 되풀이
            if len(x)<=len(h):
                if not all(TOT.search(z) or ADJ.search(z) or BOX.match(z) for z in x): return None
                continue
            f=next((f for f in range(len(h),1,-1) if len(x)%f==0 and x==x[:len(x)//f]*f and len(x)//f>1),None)
            if f is None or any(TIME.search(z) for z in x): return None
            if f==len(h) or f==len(nm) and all(isname(z) for z in h[:f]): k=len(x)//f; q=f
            else: return None
        S=[];rest=[];a=0;other=0
        for z in h[:q]:
            ix=list(range(a,a+k)); a+=k
            if isname(z): S.append((z,ix))
            else: rest+=ix; other+=not TOT.search(z)
        if a>n: return None
        r1,_=tail(H[:i]); rest+=list(range(a,n))
        if not rest: return ([(z,w[ix[0]],ix) for z,ix in S],0.,None,sum(v(j) for _,ix in S for j in ix)) if k==1 and not [x for x in H[:i]+H[i+1:] if len(x)>1] else None   # 머리글이 한 줄이고 칸 수가 똑같으면 짝이 하나뿐이다. 합계가 없어 확인은 graph.py 의 gate 가 한다
        r=one(S,rest,w,other*k+r1+(len(h)-q)*k)
        if not r: return None
        up=[[z for z in x if isname(z)] for x in H[:i]]; adj=other*k+sum(bool(ADJ.search(z)) for x in H[:i] for z in x)
        whole=a<n and w[a] is not None and close(sum(v(j) for j in range(a)),w[a],n)   # 이름 바로 뒤가 그 이름들의 합계면 이 줄이 맨 앞 묶음이라는 뜻이다
        if r[2]>adj and not whole and any(len(x)>1 and not all(re.match('기타|미분류|공통',z) for z in x[1:]) for x in up+[x for x in H[:i] if isname(x[0]) and any(BOX.match(z) for z in x[1:])]): return None   # 윗줄에 다른 부문이 나란히 있고 이름 없는 칸이 남으면 이 줄의 이름이 어느 칸부터인지 알 수 없다 (POSCO홀딩스: 철강 | 인프라[무역 건설 물류] | 이차전지)
        s=sum(v(j) for _,ix in S for j in ix); return [(z,sum(v(j) for j in ix) if any(w[j] is not None for j in ix) else None,ix) for z,ix in S],r[0],r[1],s
    return None
