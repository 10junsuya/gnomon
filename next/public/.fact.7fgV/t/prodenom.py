"""고객 비중의 분모를 가려요. denom(L, i, share, rev, fs, me) → (갈래, 까닭, 분모 금액)
갈래: 회사 전체(연결 또는 개별), 별도, 일부(부문·자회사), 연결보다 큼, 모름. '회사 전체'일 때만 '매출의 몇 %'라고 말해요"""
import re, protbl as tbl
nn=tbl.nn
K={'원':1,'천원':1e3,'백만원':1e6,'십억원':1e9,'억원':1e8,'만원':1e4,'조원':1e12}
def unit(L,i):
    a=i
    while a>0 and '|' in L[a-1]: a-=1
    for k in range(i,max(-1,a-6),-1):
        m=re.search(r'단위\s*[:;：/]?\s*([^)\]】|]+)',L[k])
        if m:
            u=nn(m[1]).split(',')[0].split('/')[0]; return K.get(u) or K.get(u+'원') or K.get(re.sub('KRW','',u))
    return None
SEP=r'별도\s*(?:재무|기준|매출)|개별\s*(?:재무|기준)|별도재무제표'
CON=r'연결\s*(?:재무|기준|매출)|연결매출'
PART=r'(?:부문|사업부|자회사|종속회사|종속기업|법인|부분)'
def ctx(L,i):
    a=i
    while a>0 and '|' in L[a-1]: a-=1
    b=i
    while b+1<len(L) and '|' in L[b+1] and not re.match(r'\s*(?:주 ?\d*\)|※|\*)', L[b+1]): b+=1   # '주1) | 연결기준이며' 는 표 밑의 주석
    up=[]; k=a-1
    while k>=0 and len(up)<4:
        if L[k].strip(): up.append(L[k][-160:])
        k-=1
    return a,b,' '.join(reversed(up)),' '.join(x[:200] for x in L[b+1:b+4])
def denom(L,i,share,rev,fs,name=''):
    if share is None or not share: return '모름','비중 없음',None
    row=L[i]
    if '|' not in row or name and len(row) > 600:   # 글: 이름 바로 앞(같은 문장)에서 가장 가까운 말만 믿어요
        j = row.find(name) if name else -1
        if j < 0: return '모름', '글에서 이름 자리를 못 찾음', None
        z = re.split(r'(?<=다)\.|※|■|\n', row[:j])[-1][-170:]; t = re.split(r'(?<=다)\.|(?<=음)\.', row[j:j + 420])[0]
        aft = re.search(r'[(\[][^)\]]{0,20}(별도|연결)[^)\]]{0,12}[)\]]', row[j:j + len(t) + 40])
        cue = [(m.start(), g) for g, r in (('별도', r'지배회사|지배기업|별도|개별'), ('회사 전체', r'연결회사\s*매출|연결\s*(?:기준|매출)|연결재무'), ('일부', r'부문|사업부|매출\s*기준|자회사|종속회사')) for m in re.finditer(r, z)]
        if aft: return ('별도' if aft[1] == '별도' else '회사 전체'), '이름 뒤 괄호에 적힘', None
        if cue: g = max(cue)[1]; return g, '글에 적힌 말', None
        return '모름', '글에 기준이 없음', None
    a,b,up,dn=ctx(L,i); q=tbl.cells(row); u=unit(L,i); V=[(k,tbl.val(c)) for k,c in enumerate(q)]
    hd=' '.join(L[max(a,i-12):i][:3]+L[a:a+2])
    if re.search(r'증감\s*(?:비율|율)|증가율',hd) and not re.search(r'비\s*중|구성비|점유',hd): return '비중 아님','증감률 칸',None
    dec=max((len(m[1]) for c in q for m in [re.search(r'\d\.(\d+)\s*%?\s*\)?$',c)] if m and abs((tbl.val(c) or (0,))[0]-share)<1e-6),default=0)
    e=.55*10**-dec; bases=[]
    for k,v in V:
        if v and v[0]>=100 and tbl.isv(q[k]) and not re.fullmatch(r'(?:19|20)\d\d',q[k].strip()): 
            x=v[0]; bases.append((x/((share+e)/100),x/(max(share-e,.01)/100),x))
    ow=re.search(SEP,up+dn); cw=re.search(CON,up+dn)
    if not bases or not u: return ('별도','표 앞뒤에 별도라고 적힘',None) if ow and not cw else ('회사 전체','표 바로 아래 주석에 연결이라고 적힘',None) if re.match(r'\s*(?:※|\*|주\s*\d?\)|\()',dn) and re.search(CON,dn[:120]) and not re.search(PART+'|지배회사',up[-60:]) else ('모름','금액이나 단위 없음',None)
    if not rev: return '모름','우리 매출 자료 없음',None
    lo,hi,x=bases[0]; lo*=u; hi*=u
    if lo*.97<=rev<=hi*1.03: return '회사 전체','금액÷비중이 연 매출과 맞음',x*u/share*100
    B=x*u/share*100
    if B>rev*1.03: return '연결보다 큼','내부거래 빼기 전이나 별도 합',B
    if ow: return '별도','별도라고 적힘, 연결의 %.0f%%'%(B/rev*100),B
    return '일부','회사 매출의 %.0f%%만'%(B/rev*100),B
