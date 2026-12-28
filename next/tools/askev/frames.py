"""증거에서 질문으로. 원문 줄이 있는 것만, 까닭은 후보로만. 묻는 말은 그 회사 숫자를 한 번 더 셈한 것(남은 해에 해마다 얼마)에서 나온다."""
from graph import *
NOWY,NOWM=2026,12
def won(v):
    a=abs(v); s='−' if v<0 else ''
    if a>=9999.5:
        j_=int(round(a)//10000); r=int(round(a))-j_*10000
        return f'{s}{j_}조 {r:,}억 원' if r else f'{s}{j_}조 원'
    return f'{s}{a:,.0f}억 원' if a>=99.95 else f'{s}{a:.1f}억 원'.replace('.0억','억')
def bat(s):
    s=re.sub(r'\([^)]*\)$','',s).strip() or s; c=ord(s[-1]) if s else 32
    return (c-0xac00)%28 if 0xac00<=c<=0xd7a3 else int(bool(re.search('[lmnrLMNR136780]$',s)))
def j(s,a,b): return s+(a if bat(s) else b)
def short(s): 
    s=s.strip(' ,'); return s if len(s)<=22 else re.sub(r'[, ]+[^, ]*$','',s[:22]).strip(' ,')+' 등' if re.search('[, ]',s[:22]) else s[:22]
def ro(s): return s+('으로' if bat(s) not in(0,8) else '로')
def wa(s): return s+('과' if bat(s) else '와')
def ym(d): return f'{d[:4]}년 {int(d[4:6])}월'
def mv(a,b): return f'{won(b)}에서 {ro(won(a))}'
def moved(n,a,b,per=''):
    """이익이 움직인 말. 손실과 이익이 바뀐 것까지"""
    if a<0 and b<0: return f"{n} 영업손실이 {per}{mv(-a,-b)} {'줄었' if a>b else '커졌'}습니다."
    if a<0<=b: return f"{j(n,'은','는')} {per}영업이익 {won(b)}에서 영업손실 {ro(won(-a))} 돌아섰습니다."
    if b<0<=a: return f"{j(n,'은','는')} {per}영업손실 {won(-b)}에서 영업이익 {ro(won(a))} 돌아섰습니다."
    return f"{n} 영업이익이 {per}{mv(a,b)} {'늘었' if a>b else '줄었'}습니다."
def net(v): return f'순이익 {won(v)}' if v>=0 else f'순손실 {won(-v)}'
def seg(s): return re.sub(r'[와과] ?그 ?종속(기업|회사)(들)?$','',s).strip()
def mon(a,b): return (int(b[:4])*12+int(b[4:6]))-(int(a[:4])*12+int(a[4:6]))
def nm(s,n=46):
    s=re.sub(r'^Engineering, Procurement and Construction ?(\(EPC\))? of ','',s); s=re.sub('^당사 ','',re.sub('(?<=계약) 체결$| 체결 ?건?$','',s)).strip()
    if re.fullmatch('(신규)? ?(시설|설비)? ?(투자|신설|증설|신규시설|신규 ?시설투자|시설투자)( ?등)?',s): return '새 시설'
    if len(s)<=n: return s
    t=s[:n]; t=(t[:t.rfind(' ')] if t.rfind(' ')>n*.5 else t); t=t[:t.rfind('(')] if t.count('(')>t.count(')') and t.rfind('(')>5 else t; return t.rstrip(' ,(')
def cap(s):
    if len(s)>26 and '(' in s[2:]: s=s[:s.index('(',2)].strip()
    return s if len(s)<=26 else s[:s[:26].rfind(' ')] if s[:26].rfind(' ')>8 else s[:26]
CFO,CEO,BIZ='재무 책임자','대표','사업 책임자'; FINI=re.compile('증권|은행|금융|보험|카드|캐피탈')
def isf(c): return bool(FINI.search(c.ind+c.G['n']) or c.k('seg_nii'))
class C:
    def __init__(s,G):
        s.G=G;s.E=G['E'];s.f=G['f'];s.y=G['y'];s.ind=G['ind'];s.out=[];s.rev=s.f.get('rev') or 0;s.op=s.f.get('op'); s.g=(s.rev/s.y['rev']-1) if s.rev and s.y.get('rev') else None
        V=[fin(G['c'],back(G['q'],i)).get('rev') for i in range(4)]; h=[v for v in V if v]; s.ry=sum(h)/len(h)*4 if h else s.rev*4   # 크기를 어림할 때만 쓴다. 글에 적는 비율은 share()
        s.r4=year_rev(G['c'],V)
    def k(s,*a): return [e for e in s.E if e['kind'] in a]
    def add(s,id,sec,g,who,w,q,ev,cand=(),n=(),src=()): s.out.append(dict(id=id,sec=sec,g=g,who=who,w=round(w,3),q=re.sub(r'\s+',' ',q).strip(),ev=[x for x in ev if x],cand=[[a,b,[z for z in p if z],[z for z in q_ if z]] for a,b,p,q_ in cand],n=list(n),src=[e for e in src if e]))
def year_rev(c,V):
    """글에 적을 한 해 매출 (이름, 억 원). 네 분기가 다 있고 기준이 섞이지 않았을 때만 '최근 1년', 아니면 2025년 네 분기가 다 있을 때 '2025년 한 해', 그것도 없으면 None.
    금융회사의 매출 칸은 보험수익처럼 일부만일 때가 있어 쓰지 않는다 (코리안리 29% → 5%)"""
    P=PK; o=P['co'].get(c)
    if not o or re.search('은행|증권|보험|금융|카드|투자·신탁',o[2]) or P.get('ins',{}).get(c): return None
    r=P.get('re',{}).get(c,{}); ix=P['cols'].index('rev')
    if (r.get('m') or {}).get('rev') is not None: return '최근 1년',r['m']['rev']
    if any(e.get('k')!='born' and '20251001'<=e.get('d','')<='20260930' and e.get('eff') for e in P.get('spl',{}).get(c,[])): return None   # 사업을 떼거나 합친 해
    if None not in V and not {'rev'}&set((r.get('h') or [])+(r.get('l') or [])) and sum(V)>0: return '최근 1년',sum(V)
    y=(r.get('y') or {}).get('2025',{}).get('rev'); Y=[o[7][i][ix] if 0<=i<len(o[7]) and o[7][i] else None for q in range(1,5) for i in [P['Q'].index(f'2025Q{q}')-o[6]]]
    y=y if y is not None else sum(Y) if None not in Y else None
    return ('2025년 한 해',y) if y and y>0 else None
_EV={}
def share(c,x):
    """이 금액이 얼마나 큰가 한 문장. 매출을 모르면 공시에 적힌 자기자본 비율, 그것도 없으면 빈 글"""
    if c.r4:
        z=x['v']/c.r4[1]*100
        if z<=300: return f" {c.r4[0]} 매출의 {z:.0f}%입니다."
        return f" {c.r4[0]} 매출의 {z/100:.1f}배입니다."
    g=c.G['c']
    if g not in _EV:
        f=os.path.join(os.path.dirname(os.path.abspath(__file__)),f'../../public/evx/{g}.js'); t=open(f).read() if os.path.exists(f) else ''; _EV[g]=json.loads(t[t.index(']=')+2:].rstrip().rstrip(';'))['i'] if ']=' in t else []
    e=next((i for i in _EV[g] if x.get('no') in (i['no'],i.get('no0')) or any(h[1]==x.get('no') for h in i.get('fix',[]))),None)
    return f" 공시에는 자기자본의 {e['pct']:g}%라고 적혀 있습니다." if e and e.get('pct') and e.get('of')=='자기자본' else ''
own=lambda c,w: bool(w) and re.sub(r'[^가-힣A-Za-z]','',c.G['n'])[:3].lower() in re.sub(r'[^가-힣A-Za-z]','',w).lower() or bool(re.search('자회사|종속|계열',w or ''))
YEAR='20250930' # 이날 뒤에 바뀐 것만 '바뀌었다'고 묻는다
def amt_move(x):
    """같은 계약의 정정 사슬에서 지난 한 해에 금액이 바뀐 것. → (앞 금액 억 원, 앞 금액이 적힌 공시 줄) 숨겼던 금액을 처음 밝힌 것은 바뀐 것이 아니다"""
    h=[z for z in x['hist'] if z[2]]; L=[(a,b) for a,b in zip(h,h[1:]) if a[2]!=b[2] and b[0]>YEAR]
    if not L: return None
    # 바로 앞 금액을 쓴다. 마지막 바뀐 폭이 작고 지난 한 해를 모두 더해야 크면 그 해의 첫 금액
    a,b=L[-1]; f=L[0][0]; step=abs(b[2]/a[2]-1)>=.1
    return (a[2]/1e8,a,b[0],h[0],None) if step or len(L)==1 else (f[2]/1e8,f,b[0],h[0],a)
def when_amt(m,now,first):
    """언제 값인지: 바뀐 때, 처음 금액과 그때, 여러 번에 걸쳐 바뀌었으면 바로 앞 금액"""
    a,h0,d,f,mid=m; t=''
    if mid: t+=f" 바로 앞 금액은 {ym(mid[0])}의 {won(mid[2]/1e8)}이었습니다."
    if first and f[1]!=h0[1] and abs(f[2]/1e8/a-1)>.01: t+=f" {ym(f[0])}에 처음 맺을 때는 {won(f[2]/1e8)}이었습니다."
    return t
def past(x,h): return dict(kind='first',s=x['s'],v=(h[2] or 0)/1e8,who=x['who'],e=h[3] or '',src='공시 '+h[1],no=h[1])
def old(x):
    """처음 공시. 고치기 전 금액과 끝나는 날의 근거"""
    h=x['hist'][0] if x['hist'] else None
    return h and h[1]!=x['no'] and dict(kind='first',s=x['s'],v=(h[2] or 0)/1e8,who=x['who'],e=h[3] or '',src='공시 '+h[1],no=h[1]) or None
def nn(s): return re.sub(r'[^가-힣A-Za-z]|주식회사','',s).upper()[:5]
def f_cut(c):
    """금액이 고쳐진 계약: 진행표의 옛 금액과 새 공시, 또는 고친 공시 이력"""
    done=set()
    for x in c.k('d_order'):
        if x['e']<NOW or not x['v'] or x['sub'] or own(c,x['who']) or re.search('자회사|종속',x['rel']): continue
        m=amt_move(x)
        if not m: continue
        a,h0=m[:2]; A_=[z[2]/1e8 for z in x['hist'] if z[2]]
        e=next((p for p in c.k('prog') if p['e']==x['e'] and p['who'] and x['who'] and (p['who'] in x['who'] or x['who'] in p['who']) and any(abs(p['p']/z-1)<.02 for z in A_)),None) # 진행표는 금액까지 맞는 것만 같은 계약
        if not a or abs(x['v']/a-1)<.1 or abs(x['v']-a)<c.ry*.02: continue
        dn=x['v']<a; W=f"{wa(cap(x['who']))} 맺은 " if x['who'] else ''; left=max(mon('20261001',x['e'])/12,.25); q=f"{W}{nm(x['s'])}{'' if re.search('계약|공사|사업|건설|용역$',nm(x['s'])[-8:]) else ' 공급계약'} 금액이 {ym(h0[0])}의 {mv(x['v'],a)} {'줄었' if dn else '늘었'}습니다."+when_amt(m,x['v'],not x.get('first0'))
        ev=[['계약 금액',won(x['v']),won(a)]]+([['처음 금액, '+ym(m[3][0]),won(m[3][2]/1e8),'']] if '처음 맺을 때는' in q else [])+([['바로 앞 금액, '+ym(m[4][0]),won(m[4][2]/1e8),'']] if m[4] else [])
        if e and e['v']>0:
            y=(x['v']-e['v'])/left; q+=f" {ym(e['asof'])}까지 {j(won(e['v']),'을','를')} 넘겼으니 {x['e'][:4]}년까지 해마다 {won(y)}쯤을 더 넘겨야 합니다."; ev.append([f"{ym(e['asof'])}까지 넘긴 것",won(e['v']),''])
        o=max([p for p in c.k('prog') if p is not e and p['e']>NOW and p['p']>a*.1 and p['who'] and nn(p['who'])!=nn(x['who'])],key=lambda p:p['p'],default=None)
        cons=re.search('공사|건설|신축',x['s']) or re.search('건설|토목',c.ind)
        q+=" 공사가 늘어난 것입니까, 물가를 셈에 넣어 값만 오른 것입니까?" if not dn and cons else f" {'줄어든' if dn else '늘어난'} 것은 넘길 양입니까, 양은 그대로 두고 값만 다시 셈한 것입니까?"+(f" {wa(cap(o['who']))} 맺은 {won(o['p'])}도 다시 셈해야 합니까?" if o and not cons else '')
        c.add('v:amt'+x['no'][-6:],'gap','계약',BIZ,abs(x['v']-a)/c.ry+1,q,ev,[('값만 다시 셈한 것','파는 양은 그대로고 매출만 달라져요',[],['바뀐 폭이 커서 값만으로 설명하기 어려울 수 있어요'] if x['v']<a*.7 else []),('양을 바꾼 것',f"공장을 채울 {'다른 고객이 필요해요' if dn else '자리가 더 필요해요'}",[e and e['el']>.2 and e['v']/a<e['el']*.5 and f"기간은 {e['el']*100:.0f}% 지났는데 넘긴 것은 처음 금액의 {e['v']/a*100:.1f}%예요"],[])],['고객이 최소로 사야 하는 양이 있습니까?'],[x,past(x,h0),e]); done.add(x['e']+x['who'][:4])
        if len(done)>1: break
    c.cutd=done
def f_slow(c):
    A=[]
    for e in c.k('prog'):
        if e['e']<'20270601' or own(c,e['who']) or e['e']+e['who'][:4] in c.cutd or re.search('건설|토목',c.ind) or re.search('척|공사|건설|신축',e['s']): continue
        left=e['p']-e['v']; ye=max(mon(e['asof'],e['e'])/12,.25); yp=max(mon(e['st'],e['asof'])/12,.25)
        if e['v']>=1 and e['el']>.25 and e['v']/e['p']<e['el']*.5 and left>c.ry*.03 and yp>=.9: A.append((left/c.ry,e,left/ye,e['v']/yp,ye))
    A.sort(key=lambda x:-x[0])
    for w,e,need,past,ye in A[:2]:
        t=need/max(past,.01); c.add('v:slow'+re.sub(r'\D','',e['st']+e['e'])[2:],'gap','계약',BIZ,1+min(w,3),
          f"{wa(cap(e['who']))+' 맺은 ' if e['who'] else ''}{nm(e['s'])} {won(e['p'])} 가운데 {ym(e['asof'])}까지 넘긴 것은 {won(e['v'])}입니다. 지금까지 한 해에 {won(past)}꼴이었는데, 남은 {ye:.1f}년에는 해마다 {won(need)}을 넘겨야 합니다. "+('뒤로 갈수록 많이 넘기기로 한 계약입니까, 기한을 미루거나 금액을 줄여야 합니까?' if t>=8 else f"{t:.0f}배로 늘리는 일정이 고객과 정해져 있습니까, 계약 기한을 미뤄야 합니까?" if t>=2.5 else '남은 물량의 일정이 고객과 정해져 있습니까?'),
          [['계약 금액',won(e['p']),''],['넘긴 것',won(e['v']),''],['지난 기간',f"{e['el']*100:.0f}%",'']],[('뒤로 갈수록 많이 넘기기로 한 계약','남은 해의 매출이 커져요',[],[]),('고객이 덜 가져가는 것','남은 금액을 그대로 믿기 어려워요',[e['v']/e['p']<e['el']*.3 and '지난 기간의 3분의 1에도 못 미쳐요'],[])],['고객이 덜 가져가면 받는 돈이 있습니까?'],[e])
def f_late(c):
    # 몇 번 바뀌었는지는 처음 공시부터 정정 공시를 모두 받은 계약에만 말한다 (full). 앞의 것을 못 받았으면 '적어도'도 말하지 않는다
    H=[]
    for x in c.k('d_order'):
        z=[h for h in x['hist'] if h[3]]
        if len(z)<2 or x['e']<=NOW or not x['v'] or x['sub'] or own(c,x['who']): continue
        a,b=z[0][3],z[-1][3]; last=next((h for h,p in zip(z[::-1],z[-2::-1]) if h[3]!=p[3]),None)
        if b>a and mon(a,b)>=9 and last and last[0]>'20260101' and x['v']>c.ry*.01: H.append((x['v'],x,a,b,sum(p[3]!=h[3] for p,h in zip(z,z[1:])) if x['full'] else 0,last))
    H.sort(key=lambda h:-h[0])
    for v,x,a,b,n,last in H[:2]:
        k=len(H); c.add('v:late'+x['no'][-6:],'gap','계약',BIZ,.7+min(v/c.ry,1.5),f"{wa(cap(x['who']))+' 맺은 ' if x['who'] else ''}{nm(x['s'])} {won(v)}의 끝나는 때가 {f'''{['','한','두','세','네','다섯','여섯'][n] if n<7 else n} 번 바뀌어 ''' if n else ''}{ym(a)}에서 {ro(ym(b))} 밀렸습니다."+(f" 이 회사에서 아홉 달 넘게 밀린 계약은 모두 {k}건입니다." if k>1 else '')+(f" 금액도 {mv(v,x['hist'][0][2]/1e8)} 늘었습니다. 일이 늘어 길어진 것입니까, 늦어진 것입니까?" if x['hist'][0][2] and v>x['hist'][0][2]/1e8*1.1 else " 공사가 길어져 더 든 돈은 발주처가 냅니까?" if re.search('건설',c.ind) else " 고객이 미룬 것입니까, 만드는 일이 늦은 것입니까?"),
          [['끝나는 때',ym(b),ym(a)],['계약 금액',won(v),'']],[('고객이 뒤로 미룬 것','매출이 늦어질 뿐 사라지지 않아요',[],[]),('우리 쪽 일이 늦은 것','늦은 값을 물거나 원가가 더 들 수 있어요',[],[])],['늦은 데 따라 무는 돈이 있습니까?'],[x,old(x)])
def f_end(c):
    E=[x for x in c.k('d_end') if x['v']>0 and x['d']>'20251001' and x['v']>c.ry*.02]; E.sort(key=lambda e:-e['v'])
    E=[x for i,x in enumerate(E) if not any(z['v']==x['v'] and z['s'][:8]==x['s'][:8] for z in E[:i])]
    for x in E[:2]:
        part=x['p'] and x['v']<x['p']*.95; oth=sum(1 for y in c.k('d_order') if y['e']>NOW and y['who'] and x['who'] and y['who'][:4]==x['who'][:4])
        c.add('v:end'+x['no'][-6:],'gap','계약',CEO,1.2+min(x['v']/c.ry,3),f"{ym(x['d'])}에 {wa(cap(x['who']))+' 맺은 ' if x['who'] else ''}{nm(x['s'])}{f' {won(x[chr(112)])} 가운데' if part else ''} {j(won(x['v']),'이','가')} 해지됐습니다.{share(c,x)}"+(f" 회사가 적은 까닭은 '{x['raw'][:44]}'입니다." if 4<len(x['raw'])<=44 else '')+(f" 같은 고객과 남은 계약 {oth}건은 그대로입니까?" if oth else ' 이미 들인 공사비는 돌려받고, 빌려준 돈이나 보증은 남아 있습니까?' if re.search('건설|토목',c.ind) or re.search('공사|재개발|재건축|신축|정비사업',x['s']) else ' 이 계약 때문에 들인 설비와 재료는 어떻게 하고, 돌려받는 돈이 있습니까?'),
          [['해지 금액',won(x['v']),''],['해지 공시',ym(x['d']),'']],[('그 고객만의 일','다른 계약은 그대로예요',[],[]),('시장 전체의 일','남은 계약도 다시 봐야 해요',[],[])],['빠진 매출은 무엇으로 채웁니까?'],[x])
def f_inv(c):
    I=c.k('inv'); T=next((e for e in I if e['tot']),None); q=next((e for e in c.k('acq') if not e['self'] and e['date']>='202510'),None)
    if not T or T['p']<=0: return
    d=T['v']-T['p']; parts=[e for e in I if not e['tot']]
    if not parts: return
    if q and q['D'].get('inv') and q['date']>='202601' and d>0 and q['D']['inv'][0]>d*.25 and q['D']['inv'][0]>10:
        a=q['D']['inv'][0]; rs=max(parts,key=lambda e:e['res'][1]-e['res'][0]); dr=rs['res'][1]-rs['res'][0]; rest=d-a
        who=q['s']+(f" 등 {len(q['all'])}곳" if len(q['all'])>1 else ''); t=f"재고가 아홉 달 사이 {mv(T['v'],T['p'])} 늘었는데, 그 가운데 {j(won(a),'은','는')} {ym(q['date']+'01')}에 {who+'에서 사업을 사들이며' if q['biz'] else '사들인 '+who+'에서'} 넘겨받은 것입니다. "
        t+=f"{rs['s']}에서 값을 깎아 적은 돈도 {mv(-rs['res'][0],-rs['res'][1])} 늘었습니다. {'사들인 사업에' if q['biz'] else '사들인 회사에서'} 따라온 것입니까, 사들인 뒤에 새로 깎은 것입니까?" if dr>max(5,d*.05) else f"나머지 {j(won(rest),'은','는')} 원래 사업에서 늘어난 것입니까?" if rest>d*.15 else f"넘겨받은 재고를 다 파는 데 몇 달이 걸립니까?"
        c.add('v:invq','gap','재고와 외상',CFO,2+d/c.ry*4,t,[['재고',won(T['v']),won(T['p'])],['넘겨받은 재고',won(a),'']]+([[f"{rs['s']} 깎아 적은 돈",won(-rs['res'][0]),won(-rs['res'][1])]] if dr>5 else []),[('사들이며 합쳐진 것','회사가 새로 쌓은 재고가 아니에요',[f'넘겨받은 재고가 {won(a)}이에요'],[]),('사들인 뒤 덜 팔린 것','값을 깎아 적는 손실이 더 나올 수 있어요',[dr>5 and '깎아 적은 돈이 늘었어요'],[])],['사들인 재고는 언제까지 팝니까?'],[T,(q['D']['inv'][1],q['D']['inv'][2]),rs if dr>5 else None]); return
    dr=[(e['res'][1]-e['res'][0],e) for e in parts]; w,e=max(dr,key=lambda x:x[0]); q0=-e['res'][0]/max(e['gross'][0],1); q1=-e['res'][1]/max(e['gross'][1],1)+0.0
    if w>max(10,T['v']*.02) and q0>q1+.03 and e['v']>T['v']*.1:
        c.add('v:res','gap','재고와 외상',CFO,1.3+w/c.ry*8,f"{e['s']} 재고에서 값을 깎아 적은 몫이 지난해 말 {q1*100:.0f}%에서 {q0*100:.0f}%로 커졌습니다. 돈으로는 {mv(-e['res'][0],-e['res'][1])+' 늘었습니다' if -e['res'][1]>=.5 else won(-e['res'][0])+'입니다'}. 어느 제품이 얼마나 오래 남아 있고, 더 깎아야 합니까?",[[f"{e['s']} 깎아 적은 몫",f'{q0*100:.0f}%',f'{q1*100:.0f}%'],[f"{e['s']} 재고",won(e['v']),won(e['p'])]],[('파는 값이 내린 것','값이 돌아오면 되돌려 적을 수 있어요',[],[]),('오래 안 팔린 것','결국 버리거나 싸게 팔아야 해요',[e['v']>e['p'] and '재고 자체도 늘었어요'],[e['v']<e['p'] and '재고 자체는 줄었어요'])],['이번 분기 이익에서 빠진 돈은 얼마입니까?'],[e])
    w,e=min(dr,key=lambda x:x[0])
    if -w>max(50,T['v']*.03) and -e['res'][0]<-e['res'][1]*.5:
        c.add('v:resx','gap','재고와 외상',CFO,1.3-w/c.ry*6,f"{e['s']} 재고가 아홉 달 사이 {mv(e['v'],e['p'])} {'줄면서' if e['v']<e['p']*.97 else '거의 그대로인데'}, 값을 깎아 적어 둔 {won(-e['res'][1])}{'도 없어졌습니다' if -e['res'][0]<.5 else '도 '+j(won(-e['res'][0]),'이','가')+' 됐습니다'}. 무엇을 넘겼고, 깎아 두었던 돈이 올해 이익으로 얼마나 돌아왔습니까?",[[f"{e['s']} 재고",won(e['v']),won(e['p'])],['깎아 적어 둔 돈',won(-e['res'][0]),won(-e['res'][1])]],[('묵은 재고를 팔아 넘긴 것','올해 이익에 한 번뿐인 몫이 있어요',['깎아 둔 돈이 절반 넘게 사라졌어요'],[]),('버리고 장부에서 지운 것','이익에는 거의 영향이 없어요',[],[])],['내년에도 돌아올 돈이 남아 있습니까?'],[e])
def f_ar(c):
    a,b=c.f.get('ar'),c.y.get('ar'); q=next((e for e in c.k('acq') if not e['self'] and e['D'].get('ar') and e['date']>='202510'),None)
    if not(a and b and q) or a-b<c.rev*.08 or a<b*1.2: return
    v=q['D']['ar'][0]
    if v>(a-b)*.25 and v>20: c.add('v:arq','gap','재고와 외상',CFO,1.8,f"받을 돈이 1년 전 {mv(a,b)} 늘었는데, {ym(q['date']+'01')}에 {q['s']+'에서 사업을 사들이며' if q['biz'] else '사들인 '+q['s']+'에서'} 넘겨받은 것이 {won(v)}입니다. 그 가운데 지금까지 받은 돈은 얼마이고, 못 받을 것으로 본 돈은 얼마입니까?",[['받을 돈',won(a),won(b)],['넘겨받은 것',won(v),'']],[('인수로 넘겨받은 것','회사가 외상을 늘려 판 것이 아니에요',[f'넘겨받은 것이 {won(v)}이에요'],[]),('외상을 늘려 판 것','못 받는 돈이 생길 수 있어요',[],[])],[],[(q['D']['ar'][1],q['D']['ar'][2])])
def f_sub(c):
    e=(c.k('sub') or [None])[0]
    if not e or not c.op or c.y.get('op') is None or e['v']<abs(c.op)*.15 or e['v']<10: return
    a,b=c.op-e['v'],c.y['op']-e['p']; c.add('v:sub','gap','이익',CFO,2.5,f"영업이익 {won(c.op)}에는 정부 보조금 {j(won(e['v']),'이','가')} 들어 있습니다. 빼면 "+moved('회사',a,b,'1년 전 ').replace('은 1년 전 영업','는 1년 전 영업')+' '+("보조금 없이도 이익이 나는 때는 언제입니까? 보조금 가운데 고객과 나누는 몫은 얼마입니까?" if a<c.op*.3 else '보조금은 만든 양에 따라 느는 돈입니까, 받을 수 있는 한도가 있습니까?'),[['보조금',won(e['v']),won(e['p'])],['보조금 뺀 영업이익',won(a),won(b)]],[('만드는 양에 따라 받는 돈','더 만들면 함께 늘어요',[e['p']>0 and e['v']>e['p']*1.3 and f"1년 전보다 {(e['v']/e['p']-1)*100:.0f}% 늘었어요"],[]),('제도가 바뀌면 줄 돈','본업만으로 버틸 수 있어야 해요',[],[])],[],[e])
SG=lambda e:1 if '환입' in e['s'] and '손실' in e['s'] else -1 if (e.get('sd')=='비용' if e.get('sd') else re.search('손실|비용|차손|손상|원가',e['s'])) else 1
def between(c,I,pb,tx,op,ni,d):
    """손익계산서에서 영업이익과 세전이익 사이의 줄. 더해서 맞을 때만 가장 큰 줄을 말한다"""
    if any(q['id']=='v:tax' for q in c.out): return
    a=next((i for i,e in enumerate(I) if re.search('^영업이익|^영업손익|^영업손실',e['s'])),None); b=next(i for i,e in enumerate(I) if e is pb)
    if a is None or a>=b: return
    X=[e for e in I[a+1:b] if not re.search('주당|포괄',e['s'])]; cost=lambda e:re.search('비용|원가|손실|차손',e['s']) and not re.search('손익|이익',e['s']); near=lambda a,b:abs(a-b)<=max(2,abs(b)*.02); got=None
    for sg in (lambda e:-1 if cost(e) else 1, lambda e:1): # 비용을 양수로 적는 회사와 음수로 적는 회사
        Y=[];i=0;kid={}
        while i<len(X): # 소계 줄 바로 아래의 줄들은 소계에 들어 있다
            n=next((n for n in (2,3,4) if i+n<len(X) and abs(X[i]['v'])>1 and near(sum(sg(e)*e['v'] for e in X[i+1:i+1+n]),sg(X[i])*X[i]['v'])),0); Y.append(X[i]); kid[id(X[i])]=X[i+1:i+1+n]; i+=1+n
        if Y and near(sum(sg(e)*e['v'] for e in Y),d): got=(sg,Y,kid); break
    if not got: return
    sg,X,kid=got; X=[z for e in X for z in (kid[id(e)] or [e])]
    m=max(X,key=lambda e:sg(e)*e['v']*(1 if d>0 else -1)); v=sg(m)*m['v']
    if v*d<=0 or (ni-op)*d<=0 or abs(v)<abs(d)*.35 or abs(v)<abs(op)*.15: return
    dv=m['v']-m['p']; mr=[e for e in c.k('fin' if re.search('금융',m['s']) else 'oth') if SG(e)*v>0 and not re.search('합계|^발생한',e['s']) and abs(abs(e['v'])-abs(m['v']))>abs(m['v'])*.02]; t=max(mr,key=lambda e:abs(e['v']),default=None); t=t if t and abs(t['v'])>abs(v)*.4 and abs(t['v'])<=abs(m['v'])*1.02 else None
    p=sg(m)*m['p']; ef=lambda x:f"이익을 {won(abs(x))} {'늘렸' if x>0 else '줄였'}습니다"
    q=f"영업이익 {j(won(op),'과','와')} {net(ni)} 사이에서 가장 큰 줄은 {ro(m['s'])}, {ef(v)}. "+('1년 전에는 거의 없던 줄입니다.' if abs(p)<abs(v)*.02 else f'1년 전에는 {ef(p)}.')
    q+=(f" 그 안에서는 {j(t['s'],'이','가')} {ro(won(abs(t['v'])))} 가장 큽니다. 한 번뿐입니까, 다음 분기에도 이어집니까?" if t else f" {'방향이 바뀐 까닭은 무엇이고' if v*p<0 and abs(p)>=abs(v)*.02 else '무엇이 들어 있고'}, 다음 분기에도 이어집니까?")
    c.add('v:mid','gap','순이익',CFO,1.5+min(abs(v)/max(abs(op),1),2),q,[['영업이익',won(op),won(c.y['op']) if c.y.get('op') is not None else ''],['순이익',won(ni),won(c.y['ni']) if c.y.get('ni') is not None else ''],[m['s']+', 이익에 준 영향',won(v),won(p)]]+([[t['s'],won(t['v']),won(t['p'])]] if t else []),[('되풀이되는 이자나 관계 회사 몫','다음 분기에도 이어져요',[],[]),('자산을 다시 매기거나 판 것','한 번으로 끝날 수 있어요',[t and re.search('손상|처분|평가',t['s']) and f"{j(t['s'],'이','가')} 가장 커요"],[])],[],[m,t,pb])
def proven(c):
    """환율, 확정계약, 파생상품을 모두 더한 값 (이번, 1년 전). 속을 다 읽은 회사만"""
    import json,os
    p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../public/jb',c.G['c']+'.js')
    if not os.path.exists(p): return None
    s=open(p,encoding='utf8').read(); n=json.JSONDecoder().raw_decode(s,s.index(']=')+2)[0].get('niw') or {}; T=n.get('th') or []
    F=[z for z in T if z[0] in ('fx','firm','dsell','dmix') or z[0]=='val' and re.search('파생',' '.join(map(str,z[5] or [])))]
    return (sum(z[2] for z in F),sum(z[3] for z in F)) if F and any(z[0]=='fx' for z in F) and (n.get('un') or 0)<=max(3,abs(sum(z[2] for z in F))*.2) else None
def f_ni(c):
    op,ni=c.op,c.f.get('ni'); I=c.k('is'); I=[e for e in I if e.get('three')]
    pb=next((e for e in I if re.search('차감 ?전|세전',e['s']) and not re.search('포괄|재분류',e['s'])),None); tx=next((e for e in I if re.search('^법인세',e['s']) and '차감' not in e['s']),None)
    if isf(c) and not c.f.get('cogs'):
        f,y=c.f,c.y; z=max([e for e in I if re.search('영업외|관계기업|지분법|매각|처분',e['s']) and not re.search('자본변동|포괄|재분류|재측정|평가손익',e['s'])],key=lambda e:abs(e['v']-e['p']),default=None)
        if op and y.get('op') and ni and y.get('ni') and abs(ni/y['ni']-op/y['op'])>.08 and z and abs(z['v']-z['p'])>abs((ni-y['ni'])-(op-y['op']))*.4:
            c.add('v:fgap','gap','순이익',CFO,2.2,f"3분기 영업이익은 {mv(op,y['op'])}, 순이익은 {mv(ni,y['ni'])} 움직였습니다. 그 사이에서 {j(z['s'],'이','가')} {mv(z['v'],z['p'])} 바뀐 것이 가장 큽니다. 한 번뿐인 몫은 얼마이고, 배당을 셈할 때도 넣습니까?",[['영업이익',won(op),won(y['op'])],['순이익',won(ni),won(y['ni'])],[z['s'],won(z['v']),won(z['p'])]],[('건물이나 지분을 판 이익처럼 한 번뿐인 것','다음 해에는 없어요',[],[]),('관계 회사 이익처럼 이어지는 것','다음 해에도 남아요',[],[])],[],[z]); return
        return
    if op is None or ni is None or not pb or op<30: return
    # 세금 줄을 더하기로 적는 회사도 있고(법인세수익) 빼기로 적는 회사도 있다. 순이익과 맞는 쪽이 진짜 방향이다. 돌려받은 것이면 '더 많습니다'가 아니다
    back=bool(tx) and abs(pb['v']+abs(tx['v'])-ni)<abs(pb['v']-abs(tx['v'])-ni) and abs(pb['v']+abs(tx['v'])-ni)<=max(2,abs(ni)*.02)
    if back and abs(tx['v'])>max(20,abs(ni)*.15):
        T=abs(tx['v']); return c.add('v:tax','gap','순이익',CFO,1.6,f"세금 내기 전 이익은 {won(pb['v'])}인데, 세금 {won(T)}을 돌려받는 것으로 잡아 순이익은 {j(won(ni),'이','가')} 됐습니다. 이번에 세금을 돌려받는 것으로 잡은 까닭은 무엇이고, 다음 분기에도 있습니까?",[['돌려받는 것으로 잡은 세금',won(T),''],['세금 내기 전 이익',won(pb['v']),won(pb['p'])],['순이익',won(ni),'']],[('이번에만 잡힌 것','다음 분기에는 평소로 돌아와요',[],[]),('앞으로 줄일 수 있는 세금을 미리 잡은 것','앞으로 이익이 나야 실제로 줄어요',[],[])],[],[tx,pb])
    X=c.k('oth','fin'); S=sum(SG(e)*e['v'] for e in X); d=pb['v']-op
    if tx and not back and pb['v']>0 and tx['v']>pb['v']*.42 and tx['v']-pb['v']*.25>max(20,abs(ni-op)*.15) and tx['v']<pb['v']*4:
        ls=[e for e in c.k('seg_op') if e['v']<0]; l=min(ls,key=lambda e:e['v']) if ls else None
        c.add('v:tax','gap','순이익',CFO,1.6,(f"세금 내기 전 이익은 {won(pb['v'])}인데 법인세비용이 {won(tx['v'])}으로 더 많습니다. " if tx['v']>pb['v'] else f"세금 내기 전 이익 {won(pb['v'])}에서 법인세비용이 {won(tx['v'])}으로 {tx['v']/pb['v']*100:.0f}%를 차지합니다. ")+(f"{l['s']}에서 1~9월에 {won(-l['v'])} 손실이 났는데, 그 손실로는 세금을 줄이지 못한 것입니까, 이번에만 잡힌 세금이 있습니까?" if l else '이번에만 잡힌 세금은 얼마이고, 평소에는 이익의 몇 %입니까?'),[['법인세비용',won(tx['v']),won(tx['p'])],['세금 내기 전 이익',won(pb['v']),won(pb['p'])]],[('이번에만 잡힌 세금','다음 분기에는 평소로 돌아와요',[],[]),('손실이 난 회사가 있어 줄지 않는 세금','손실이 이어지는 동안 계속 높아요',[l and f"{l['s']}에서 손실이 났어요"],[])],[],[tx,pb,l])
    if not(ni<op*.55 or ni>op*1.15): return
    if abs(S-d)>max(abs(d)*.25,20): return between(c,I,pb,tx,op,ni,d)
    fx=[e for e in X if re.search('^순?외환|^순?외화|환산|환율|환차|파생|확정계약|통화',e['s'])]; h=sum(SG(e)*e['v'] for e in fx)
    # 외환차익만 있고 외환차손이 빠지는 따위를 막는다: 손익계산서의 묶음마다 합이 맞은 갈래의 값(장부 niw.th)과 같을 때만 말한다 (신원 43.6억 손실이 아니라 9.2억 손실)
    pr=proven(c)
    if pr is None or abs(pr[0]-h)>max(1,abs(pr[0])*.03): return between(c,I,pb,tx,op,ni,d)
    if h*d<=0 or abs(h)<abs(d)*.35: return between(c,I,pb,tx,op,ni,d)
    pa=sum(SG(e)*e['v'] for e in fx if re.search('평가|환산',e['s'])); re_=h-pa; hdg=any('파생' in e['s'] or '확정계약' in e['s'] for e in fx)
    H=sorted(fx,key=lambda e:-abs(e['v']))[:4]
    c.add('v:fx','gap','순이익',CFO,1.4+abs(h)/max(abs(op),1),f"영업이익 {j(won(op),'과','와')} {net(ni)} 사이에서 환율과 파생상품이 {won(abs(h))} {'이익' if h>0 else '손실'}을 냈습니다."+(f" 장부에서 다시 매긴 몫이 {won(pa)}, 실제로 오간 몫이 {won(re_)}입니다." if abs(pa)>1 and abs(re_)>1 else '')+(" 수주한 배나 계약의 환율을 묶어 둔 데서 온 장부 숫자라면, 납품할 때 매출로 되돌아오는 것은 얼마입니까?" if hdg and abs(pa)>=abs(re_) and re.search('조선|방산|기계|건설',c.ind) else " 외화로 빌린 돈 때문입니까, 외화로 받을 돈 때문입니까?" if abs(pa)>=abs(re_) else ' 실제로 나간 돈이면 환율을 묶어 두는 비율을 바꿀 생각이 있습니까?'),[['영업이익',won(op),won(c.y['op']) if c.y.get('op') else ''],['순이익',won(ni),won(c.y['ni']) if c.y.get('ni') else ''],['환율과 파생상품, 더한 값',won(h),won(sum(SG(e)*e['p'] for e in fx))]],[('장부에서만 다시 매긴 것','환율이 돌아오면 되돌아와요',[abs(pa)>abs(re_) and '장부 몫이 더 커요'],[abs(pa)<abs(re_) and '실제로 오간 몫이 더 커요']),('실제로 오간 것','이미 끝난 이익이나 손실이에요',[abs(re_)>abs(pa) and '실제로 오간 몫이 더 커요'],[])],['환율이 지금 그대로면 다음 분기에는 얼마가 남습니까?'],H+[pb])
def f_fin(c):
    if not isf(c): return
    S=[e for e in c.k('seg_op') if e['p'] and not re.search('^기타',e['s'])]; S.sort(key=lambda e:-abs(e['v']-e['p']))
    FN={'seg_fee':('수수료 이익',{'증권':'주식 거래 수수료와 투자은행 수수료 가운데 어느 쪽입니까? 거래가 식으면 얼마나 줄어듭니까?','은행':'신탁과 펀드 판매 가운데 어디서 늘었습니까?'}),'seg_nii':('이자이익',{'은행':'대출이 늘어난 몫과 금리 차이가 벌어진 몫은 각각 얼마입니까?'}),'seg_etc':('기타영업손익',{}),'seg_prov':('못 받을 돈에 쌓은 돈',{})}
    DEF={'seg_fee':'어떤 수수료가 움직였고 내년에도 남습니까?','seg_nii':'빌려준 돈이 늘어난 것입니까, 금리 차이가 바뀐 것입니까?','seg_etc':'가진 채권과 주식의 값이 바뀐 몫은 얼마이고, 한 번뿐인 비용이 있습니까?','seg_prov':'어떤 대출 때문이고 더 쌓아야 합니까?'}
    for i,a in enumerate(S[:3]):
        d=a['v']-a['p']
        if abs(d)<max(20,abs(a['p'])*.06): continue
        sg_=lambda z:-1 if z['kind']=='seg_prov' and z['v']>0 else 1; P=[(z['v']-z['p'],z) for k in FN for z in c.k(k) if z['s']==a['s'] and (z['v']-z['p'])*d*sg_(z)>0]; b=max(P,key=lambda x:abs(x[0]),default=None); s=a['s'].replace(' 부문','').replace('부문','')
        if b and abs(b[0])>abs(d)*.45:
            z=b[1]; t,Q_=FN[z['kind']]; ask=next((v for k,v in Q_.items() if k in s),DEF[z['kind']]); v=lambda x:abs(x) if z['kind']=='seg_prov' else x
            c.add(f'v:fs{i}','gap' if d<0 else 'floor','사업',BIZ,2.4-i*.4,f"{moved(s+' 부문',a['v'],a['p'],'1~9월에 ')} 가장 크게 움직인 줄은 {ro(t)}, {mv(v(z['v']),v(z['p']))} 바뀌었습니다. {ask}",[[f'{s} 영업이익',won(a['v']),won(a['p'])],[t,won(v(z['v'])),won(v(z['p']))]],[('시장이 좋거나 나빴던 덕분','시장이 바뀌면 함께 움직여요',[],[]),('고객이나 상품이 바뀐 것','다음 해에도 남아요',[],[])],[],[a,z])
    h=next((e for e in c.k('sga') if re.search('해고급여',e['s'])),None)
    if h and h['p']>max(30,5*abs(h['v'])): c.add('v:ret','gap','비용',CFO,1.1,f"희망퇴직에 드는 해고급여비용이 1년 전 3분기에는 {won(h['p'])}이었는데 이번에는 {won(h['v'])}입니다. 올해는 4분기에 합니까, 하지 않습니까?",[['해고급여비용',won(h['v']),won(h['p'])]],[('4분기로 미룬 것','4분기 이익에서 빠져요',[],[]),('올해는 하지 않는 것','비용이 그대로 줄어요',[],[])],[],[h])
def f_bank(c):
    """부문을 못 읽은 금융사: 손익계산서에서 가장 크게 움직인 줄"""
    if not isf(c) or any(q['id'].startswith('v:fs') for q in c.out) or c.op is None or c.y.get('op') is None: return
    I=[e for e in c.k('is') if e.get('three')]; a=next((i for i,e in enumerate(I) if re.search('^영업이익|^영업손익',e['s'])),None)
    if a is None: return
    B=[('순이자(손익|이익)|^이자이익$','빌려준 돈이 늘어난 몫과 금리 차이가 바뀐 몫은 각각 얼마입니까?','빌려준 돈이 줄어든 것입니까, 금리 차이가 좁아진 것입니까?'),('순수수료','어떤 수수료가 늘었고 내년에도 남습니까?','어떤 수수료가 줄었습니까?'),('보험(서비스)? ?(손익|결과)|보험영업','보험금이 덜 나간 덕입니까, 새 계약의 이익이 는 덕입니까?','보험금이 더 나간 것입니까, 전에 쌓은 이익이 줄어든 것입니까?'),('^순?투자(서비스)? ?(손익|결과|이익)','가진 채권과 주식의 값이 바뀐 몫은 얼마입니까?','가진 채권과 주식의 값이 바뀐 몫은 얼마입니까?'),('당기손익.*금융상품.*(손익|이익)|트레이딩','가진 채권과 주식의 값이 바뀐 몫은 얼마입니까?','가진 채권과 주식의 값이 바뀐 몫은 얼마입니까?'),('신용손실|대손','어떤 대출 때문이고 더 쌓아야 합니까?','어떤 대출 때문이고 더 쌓아야 합니까?')]
    R=[(abs(e['v']-e['p']),e,b) for e in I[:a] for b in B if re.search(b[0],e['s']) and re.search('순|손익$|결과|신용손실|대손',e['s']) and not re.search('반영|영업이익|일반관리|환입',e['s'])]
    if not R: return
    d,e,b=max(R,key=lambda x:x[0]); D=c.op-c.y['op']
    if d<max(30,abs(c.y['op'])*.04,abs(D)*.35): return # 바뀐 몫의 3분의 1도 못 채우는 줄은 까닭 자리에 두지 않는다
    cost=bool(re.search('신용손실|대손',e['s'])); A=lambda v:abs(v) if cost else v; up=A(e['v'])>A(e['p'])
    c.add('v:bank','floor','이익',CFO,2.6,moved('회사',c.op,c.y['op'],'3분기에 ')+f" 손익계산서에서 크게 움직인 줄 가운데 하나는 {ro(e['s'])}, {mv(A(e['v']),A(e['p']))} {'늘었' if up else '줄었'}습니다. {b[1] if up else b[2]}",[['영업이익',won(c.op),won(c.y['op'])],[e['s'],won(A(e['v'])),won(A(e['p']))]],[('시장이 좋거나 나빴던 덕분','시장이 바뀌면 함께 움직여요',[],[]),('고객이나 상품이 바뀐 것','다음 해에도 남아요',[],[])],[],[e,I[a]])
def f_lta(c):
    B={}
    for x in c.k('d_order'):
        if x['v']>0 and not x['lost'] and not x['sub'] and not own(c,x['who']) and x['d']>'20260101' and x['e'][:4]>='2027':
            W=re.sub(r'\(.*','',x['s']).split(' '); k=re.sub('(의|용)$','',W[0] if not re.search('형$|용$|^(LNG|LPG|HBM|ESS|OLED|AI|K2|K9)$',W[0]) or len(W)<2 else ' '.join(W[:2])); B.setdefault(k,[]).append(x)
    B={k:v for k,v in B.items() if len(v)>=3 and len(k)>=2 and not re.fullmatch('공급|계약|생산|제품|상품|기타|미국|한국|중국|국내|해외|북미|유럽|중동|일본|인도|호주|글로벌|반도체|물품|신규|20.*|EV|단일.*|.*(발주|납품|구매)',k)}
    if not B or re.search('건설',c.ind): return
    k,X=max(B.items(),key=lambda z:sum(x['v'] for x in z[1])); S=sum(x['v'] for x in X); y=max(x['e'][:4] for x in X)
    if S<c.ry*.05: return
    N=[int(m[1]) for x in X for m in [re.search(r'(\d+) ?척',x['s'])] if m]
    if len(N)==len(X):
        one=sorted(((x['d'],x['v']/n) for x,n in zip(X,N))); a,b=one[0],one[-1]
        c.add('v:lta','floor','계약',BIZ,2.6,f"올해 {k}만 {len(X)}건, {sum(N)}척, {won(S)}을 받았습니다. 한 척 값은 {ym(a[0])} 계약이 {won(a[1])}, {ym(b[0])} 계약이 {won(b[1])}입니다. "+(f"값이 {'오른' if b[1]>a[1] else '내린'} 까닭은 배의 크기와 사양입니까, 시장 값입니까?" if abs(b[1]/a[1]-1)>.03 else '')+f" {y}년까지 {j(k,'을','를')} 더 지을 자리가 있습니까?",[[f'{k} 올해 계약',f'{len(X)}건 {sum(N)}척',''],['금액',won(S),'']],[],[],sorted(X,key=lambda x:-x['v'])[:3]); return
    r=next((e for e in c.k('seg_rev') if e['per']!='3분기' for l in c.G['L'][:700] if '|' in l and e['s'] in l and k in l),None); y1=[x for x in X if x['e'][:4]=='2027']; s1=sum(x['v'] for x in y1)
    ap=next((e for e in c.k('asp') if k[:4] in e['s'] or e['s'][:4] in k),None)
    t=f"올해 공시한 {j(k,'이','가') if k.endswith('계약') else k+' 공급계약이'} {len(X)}건, {won(S)}입니다."
    if r and s1>r['v']*.05: t+=f" {'모두 2027년에 끝나고' if abs(s1/S-1)<.01 else f'2027년에 끝나는 것만 {won(s1)}으로'}, {r['s']}의 1~9월 매출 {won(r['v'])}과 견주면 {s1/(r['v']/.75)*100:.0f}%쯤입니다."
    if ap: t+=f" 올해 {k} 평균 판매가격은 {ap['b']} {abs(ap['v']):g}% {'올랐' if ap['v']>0 else '내렸'}습니다. 이 계약들의 값은 {'오른' if ap['v']>0 else '내린'} 값으로 묶었습니까, 그때그때 정합니까?"
    elif re.search('해운',c.ind): t+=' 이 계약에 쓸 배는 모두 마련돼 있습니까, 새로 지어야 합니까?'
    elif re.search('조선|기계|방산|전선|전동기|장비',c.ind): t+=f' 가장 늦은 것은 {y}년에 끝납니다. 이 가운데 지금보다 비싸게 받은 몫은 얼마이고, 새 주문을 받을 자리는 언제 나옵니까?'
    else: t+=' 값까지 정한 계약입니까, 양만 정한 계약입니까?'
    c.add('v:lta','floor','계약',BIZ,2.6,t,[[k if k.endswith('계약') else f'{k} 공급계약',f'{len(X)}건',''],['금액',won(S),'']]+([[f"{r['s']} 1~9월 매출",won(r['v']),won(r['p'])]] if r else []),[('값까지 정해 둔 계약','값이 내려도 버티지만, 더 올라도 못 따라가요',[],[]),('양만 정한 계약','시장 값을 그대로 따라가요',[],[])],['고객이 덜 사 가면 받는 돈이 있습니까?'],sorted(X,key=lambda x:-x['v'])[:3]+[r,ap])
def f_seg(c):
    if isf(c): return
    S=[e for e in c.k('seg_op') if e['p'] is not None and not re.search('^기타|^공통',e['s'])]; R={e['s']:e for e in c.k('seg_rev')}
    if len(S)<2: return
    D=sum(e['v']-e['p'] for e in S); S.sort(key=lambda e:-abs(e['v']-e['p'])); a=S[0]; per=a['per'].replace('3분기','3분기에').replace('1~9월','1~9월에'); r=R.get(a['s']); d=a['v']-a['p']
    if abs(d)>max(20,abs(a['p'])*.12) and abs(d)>c.ry*.002:
        ap=next((x for x in c.k('asp') if x['s'][:3] in a['s'] or a['s'][:3] in x['s'] or any('|' in l and a['s'] in l and x['s'][:4] in l for l in c.G['L'][:900])),None)
        sh=f" 부문을 모두 더한 이익이 {'늘어난' if D>0 else '줄어든'} 폭의 {d/D*100:.0f}%입니다." if D*d>0 and .4<d/D<1 else ''
        t=moved(seg(a['s']),a['v'],a['p'],per+' ')+sh; ev=[[f"{a['s']} 영업이익",won(a['v']),won(a['p'])]]
        if r: ev.append([f"{a['s']} 매출",won(r['v']),won(r['p'])])
        cand=[('파는 값이나 제품 구성이 바뀐 것','값이 돌아서면 이익도 바로 돌아서요',[],[]),('판 양이나 비용이 바뀐 것','더 오래가요',[],[])]
        if ap and r:
            g=r['v']/r['p']-1; t+=f" 매출은 {g*100:.0f}% 움직였고 {ap['s']} 평균 판매가격은 {ap['b']} {abs(ap['v']):g}% {'올랐' if ap['v']>0 else '내렸'}습니다. 같은 제품의 값이 {'오른' if ap['v']>0 else '내린'} 몫과 비싼 제품을 더 판 몫은 각각 얼마입니까?"; ev.append([f"{ap['s']} 평균 판매가격",f"{ap['v']:+g}%",''])
        elif r and r['p']>0 and r['v']>0:
            m0,m1=a['p']/r['p']*100,a['v']/r['v']*100
            if abs(r['v']/r['p']-1)<.06: t+=f" 매출은 {mv(r['v'],r['p'])} 거의 그대로인데 100원 팔아 {'남긴' if m1>0 else '잃은'} 돈이 {m0:.1f}원에서 {m1:.1f}원이 됐습니다. 파는 값입니까, 줄인 비용입니까?" if d>0 and m0>0 else f" 매출은 {mv(r['v'],r['p'])} 거의 그대로입니다. 무슨 비용이 늘었고 언제까지 이어집니까?" if d<0 else f" 매출은 거의 그대로인데 이익이 돌아왔습니다. 지난해에 한 번 든 비용이 빠진 몫은 얼마입니까?"
            else: t+=f" 매출은 {mv(r['v'],r['p'])} 움직였습니다. "+(f"늘어난 매출 100원에서 {(d)/(r['v']-r['p'])*100:.0f}원이 이익으로 남은 셈입니다. 다음 분기에도 이만큼 남습니까?" if d>0 and r['v']>r['p'] and d<(r['v']-r['p']) else '더 팔고도 이익이 줄어든 까닭은 무엇입니까?' if d<0 and r['v']>r['p'] else '덜 팔리고도 이익이 늘어난 까닭은 무엇입니까?' if d>0 and r['v']<r['p'] else '이익이 매출보다 크게 움직인 까닭은 무엇입니까?')
        else: t+=' 가장 크게 움직인 제품과 까닭은 무엇입니까?'
        c.add('v:seg','floor','사업',BIZ,2.3,t,ev,cand,[],[a,r,ap])
    b=next((e for e in S[1:] if (e['v']-e['p'])<0 and d>0 and max(abs(e['v']),abs(e['p']))>max(30,abs(c.op or 0)*.05) and (e['s'] not in R or R[e['s']]['v']>c.rev*.03) and abs(e['v']-e['p'])>max(15,abs(e['p'])*.12,abs(d)*.1)),None)
    if b:
        r=R.get(b['s']); bd=b['v']-b['p']; loss=b['v']<0
        t=moved(seg(b['s']),b['v'],b['p'],per+' ')+f" 같은 때 {seg(a['s'])} 이익은 {won(d)} 늘었습니다."
        t+=(f" 매출은 {mv(r['v'],r['p'])} 오히려 늘었습니다. 팔수록 손해가 나는 계약이 섞여 있습니까?" if r and r['v']>r['p']*1.03 and loss else f" 매출은 {mv(r['v'],r['p'])} 늘었는데 이익이 줄어든 까닭은 무엇입니까?" if r and r['v']>r['p']*1.03 else f" 매출도 {mv(r['v'],r['p'])} 줄었습니다. 고정비를 줄일 계획이 있습니까?" if r and r['v']<r['p']*.97 else ' 무엇이 이익을 깎았고 언제까지 이어집니까?')
        c.add('v:segb','gap','사업',BIZ,1.9,t,[[f"{b['s']} 영업이익",won(b['v']),won(b['p'])]]+([[f"{b['s']} 매출",won(r['v']),won(r['p'])]] if r else []),[('시장이 나빠진 것','시장이 돌아서면 함께 나아져요',[r and r['v']<r['p']*.97 and '매출도 줄었어요'],[r and r['v']>r['p']*1.03 and '매출은 줄지 않았어요']),('이 사업의 비용이 늘었거나 계약 값이 낮은 것','매출이 늘어도 나아지지 않아요',[r and r['v']>r['p']*1.03 and '매출은 늘었어요'],[])],[],[b,r])
def f_rate(c):
    def tie(e): # 그 공장이나 그 제품의 투자만 이어요. 데이터센터 투자와 양극재 가동률은 남남이에요
        W={w for w in re.split(r'[\s,()·/]+',e['s']+' '+e['raw'].split('|')[0]) if len(w)>=2 and not re.fullmatch('제조|생산|제품|공장|사업|부문|국내|해외|기타|본사|투자|신규|시설|설비|증설|등',w)}
        return max([x for x in c.k('d_invest') if x['e']>NOW and x['v']>c.ry*.02 and not x['sub'] and any(re.sub('(공장|사업장|사업부?|부문)$','',w) in x['s'] for w in W if len(re.sub('(공장|사업장|사업부?|부문)$','',w))>=2)],key=lambda x:x['v'],default=None)
    def size(e):
        z=[num(x) for x in e['raw'].split('|')]; z=[x for x in z if x is not None]; return z[0] if len(z)>2 else None
    for e in c.k('rate'):
        if re.fullmatch('합 ?계|제조|전체|계|총계|평균',e['s']): e['s']='공장'
        e['s']=short(e['s'])
    un={(re.search(r'\(([^)]*)\)',e['raw'].split('|')[0]) or [0,''])[1] for e in c.k('rate')} # 재는 단위가 저마다 다르면 크기를 견주지 않는다
    big=0 if len(un)>1 else max([size(e) or 0 for e in c.k('rate')],default=0); ok=lambda e:not re.search('^기 ?타',e['s']) and (size(e) is None or size(e)>=big*.15)
    A=[e for e in c.k('rate') if ok(e) and e['p'] and abs(e['v']-e['p'])>=6 and e['v']<=130 and e['p']<=130]
    if not A: # 견줄 지난해 값이 없거나 거의 그대로면 높이로 묻는다
        Z=[e for e in c.k('rate') if ok(e) and (e['v']>=97 or e['v']<=55) and e['v']<=130]
        if not Z: return
        e=max(Z,key=lambda e:abs(e['v']-76)); hi=e['v']>=97; s='공장' if e['s']=='공장' else e['s']; iv=tie(e)
        same=f" 지난해 {e['p']:g}%와 거의 같습니다." if e['p'] else ''
        c.add('v:rate','floor','생산',BIZ,1.9,f"{s} 가동률이 올해 1~9월 {e['v']:g}%입니다.{same} "+((f"{nm(iv['s'],34)}에 {j(won(iv['v']),'을','를')} 쓰는 공사는 {ym(iv['e'])}에야 끝납니다. 그때까지 늘어난 주문은 어떻게 받습니까?" if iv else '더 만들 자리가 없는데 증설합니까, 주문을 골라 받습니까?') if hi else (f"그런데도 {nm(iv['s'],34)}에 {j(won(iv['v']),'을','를')} 쓰는 까닭은 무엇입니까?" if iv else f"남은 {100-e['v']:.0f}%는 언제 어떤 주문으로 채웁니까?")),[[f'{s} 가동률',f"{e['v']:g}%",f"{e['p']:g}%" if e['p'] else '']],[],['이번 분기만 보면 몇 %입니까?'],[e,iv]); return
    e=max(A,key=lambda x:abs(x['v']-x['p'])); up=e['v']>e['p']; s='공장' if e['s']=='공장' else e['s']; iv=tie(e)
    oth=[x for x in c.k('rate') if ok(x) and x['p'] and x is not e and (x['v']-x['p'])*(e['v']-e['p'])<0 and abs(x['v']-x['p'])>=4]; o=max(oth,key=lambda x:abs(x['v']-x['p']),default=None)
    t=f"{s} 가동률이 지난해 {e['p']:g}%에서 올해 1~9월 {ro(f'''{e['v']:g}%''')} {'올랐' if up else '내렸'}습니다."+(f" {j(o['s'],'은','는')} {o['p']:g}%에서 {ro(f'''{o['v']:g}%''')} {'내렸' if up else '올랐'}습니다." if o else '')
    if up and e['v']>=85: t+=(f" {nm(iv['s'],34)}에 {j(won(iv['v']),'을','를')} 쓰는 공사는 {ym(iv['e'])}에야 끝납니다. 그때까지 늘어난 주문은 어떻게 받습니까?" if iv else ' 더 받을 자리가 얼마나 남았고, 증설을 정했습니까?')
    elif up: t+=f" 남은 {100-e['v']:.0f}%를 채울 주문이 있습니까?"
    else: t+=(' 만든 양이 줄어든 것입니까, 만들 수 있는 자리가 늘어난 것입니까?' if not iv else f" 그런데도 {nm(iv['s'],34)}에 {j(won(iv['v']),'을','를')} 쓰는 까닭은 무엇입니까?")
    c.add('v:rate','floor','생산',BIZ,1.8+min(abs(e['v']-e['p'])/20,1),t,[[f'{s} 가동률',f"{e['v']:g}%",f"{e['p']:g}%"]]+([[f"{o['s']} 가동률",f"{o['v']:g}%",f"{o['p']:g}%"]] if o else []),[],['이번 분기만 보면 몇 %입니까?'],[e,o,iv if (up and e['v']>=85) or not up else None])
def f_cust(c):
    if isf(c): return
    if any(fin(c.G['c'],back(c.G['q'],i)).get('rev') is None for i in (0,1,2,4,5,6)): return   # 석 달 하나라도 비면 1~9월이 아니다
    T=sum((fin(c.G['c'],back(c.G['q'],i)).get('rev') or 0) for i in range(3)); T0=sum((fin(c.G['c'],back(c.G['q'],i+4)).get('rev') or 0) for i in range(3))
    if not T or not T0: return
    A=[e for e in c.k('cust') if not re.search('멕시코|인도|튀르키예|터키|대만|홍콩|싱가포르|태국|말레이|필리핀|인도네시아|폴란드|독일|영국|프랑스|캐나다|호주|러시아|브라질|아프리카|기타국|수출|매출|상품|제품|용역|로열티',e['s']) and e['p'] and e['v'] and abs(e['v']-e['p'])>T*.04 and (e['v']/e['p']<.75 or e['v']/e['p']>1.5) and e['v']<T]
    if not A: return
    e=max(A,key=lambda x:abs(x['v']-x['p'])); d=e['v']-e['p']; D=T-T0; n=e['s']; an=bool(re.fullmatch(r'.{0,8}[A-Z가-하]?(사|회사|고객|거래처)?.{0,3}',n)) and len(n)<10
    t=f"{'이름을 밝히지 않고 '+ro(n)+' 적은 고객' if an else n}에서 나온 1~9월 매출이 {mv(e['v'],e['p'])} {'줄었' if d<0 else '늘었'}습니다. 매출에서 차지하는 몫은 {e['p']/T0*100:.0f}%에서 {ro(f'''{e['v']/T*100:.0f}%''')} 바뀌었습니다."
    if d<0: t+=(f" 그런데 회사 매출은 {won(D)} 늘었습니다. 빈자리를 채운 고객은 누구이고, " if D>0 else ' ')+'이 고객은 다른 곳에서 사기 시작했습니까, 쌓아 둔 것을 먼저 쓰는 것입니까?'
    else: t+=(f" 회사 전체가 늘어난 매출 {won(D)}의 {min(d/D,9)*100:.0f}%입니다." if D>0 and .3<d/D<=1 else '')+' 한 번에 들어온 큰 주문입니까, 해마다 이어질 거래입니까?'
    c.add('v:cust','floor' if d>0 else 'gap','고객',BIZ,2+abs(d)/T,t,[[f'{n} 매출, 1~9월',won(e['v']),won(e['p'])]],[('쌓아 둔 물량을 먼저 쓰는 것','다 쓰면 주문이 돌아와요',[],[]),('다른 회사로 옮긴 것','돌아오지 않아요',[D>0 and '다른 고객 매출은 늘었어요'],[])] if d<0 else [('한 번에 받은 큰 주문','다음 해에는 없을 수 있어요',[],[]),('해마다 이어질 거래','다음 해의 바닥이 올라가요',[],[])],[],[e])
def f_invest(c):
    I=[x for x in c.k('d_invest') if x['v']>max(c.ry*.05,50) and x['e']>'20270101' and x['d']>'20250901' and not x['sub']]
    if not I or c.ry<=0: return
    x=max(I,key=lambda e:e['v']); KW=[w for w in re.split(r'[\s,()·]+',x['s']) if len(w)>=3 and not re.fullmatch('공급|생산시설|시설투자|신규시설투자|신규시설|공장신설|공장증설|제조시설|제조공장|신축|증설|신설|확장|구축|설비투자|생산설비|기계장치|부대시설|제4|제5',w)]
    od=[o for o in c.k('d_order') if o['v']>0 and o['d']>'20251001' and not o['sub'] and any(w[:4] in o['s'] for w in KW)]; so=sum(o['v'] for o in od); cash=c.f.get('cash') or 0
    aft=[(m[0],e) for e in c.k('after') for m in [re.search(r'([\d,]+)억 ?원의? ?(상환전환우선주|전환우선주|전환사채|신주인수권부사채|무보증사채|회사채|유상증자)',e['s'])] if m]
    t=f"{nm(x['s'])}에 {ym(x['e'])}까지 {j(won(x['v']),'을','를')} 씁니다.{share(c,x)}"; F=sum(float(re.sub(r'\D','',m.split('억')[0])) for m,_ in aft)
    if aft: t+=f" 분기가 끝난 뒤 {j(' '.join(dict.fromkeys(re.sub('^.*? ','',re.sub('원의? ?','원 ',m)) for m,_ in aft[:2])).replace(' ','와 '),'을','를')} 새로 내 {j(won(F),'을','를')} 모았습니다."
    if od: t+=f" 이 시설과 이어질 만한 올해 계약은 {len(od)}건, {won(so)}입니다. 새로 생기는 자리 가운데 이 계약들로 차는 몫은 얼마입니까?"
    elif re.search('해운|항공',c.ind) and re.search('선|기|척|VL[GC]C|Tanker',x['s']): t+=' 실어 나를 화물이나 노선이 정해져 있습니까?'
    elif cash and x['v']>cash and not aft: t+=f" 가진 현금은 {won(cash)}입니다. 해마다 버는 돈으로 댑니까, 빌리거나 주식을 새로 냅니까? 다 지은 뒤 쓸 고객이 정해져 있습니까?"
    else: t+=' 다 지은 뒤 이 자리를 쓸 고객이나 제품이 정해져 있습니까?'
    c.add('v:inv','floor','증설',CEO,2+min(x['v']/c.ry,2),t,[['투자 금액',won(x['v']),''],['끝나는 때',ym(x['e']),'']]+([['가진 현금',won(cash),'']] if cash else [])+([['분기 뒤에 모은 돈',won(F),'']] if aft else []),[('받아 줄 고객이 정해진 투자','다 지으면 바로 매출이 돼요',[od and f"이어질 만한 계약이 {len(od)}건 있어요"],[]),('수요를 내다보고 먼저 짓는 것','고객이 늦으면 비용만 먼저 나와요',[],[])],['지금까지 얼마를 썼습니까?'],[x]+od[:2]+[e for _,e in aft[:2]])
def f_sga(c):
    if c.g is None or not c.rev or c.g>.8 or isf(c): return
    acq=next((z for z in c.k('acq') if not z['self'] and z['date']>='202510'),None); R=[]
    for e in c.k('sga'):
        if e['p']<=0 or e['v']<=0 or re.search('^기타|그밖|퇴직|대손|이익|수익|매입|원재료|재고|매출원가|도급',e['s']) or re.search('^급여|^임금',e['s']) and e['v']<e['p']*1.4: continue
        R.append((e['v']-e['p']*max(.5,1+c.g),e))
    if not R: return
    lo=[e for x,e in R if e['v']<e['p']*.4 and e['p']>c.y['rev']*.008]; lo.sort(key=lambda e:-e['p'])
    if len(lo)>=2: a,b=lo[:2]; c.add('v:move','gap','비용',CFO,1.4,f"{j(a['s'],'이','가')} {mv(a['v'],a['p'])}, {j(b['s'],'이','가')} {mv(b['v'],b['p'])} 한꺼번에 줄었습니다. 이 비용을 매출원가로 옮겨 적은 것입니까, 실제로 덜 쓴 것입니까? 옮겨 적었다면 지난해와 같은 자로 잰 영업이익률은 얼마입니까?",[[a['s'],won(a['v']),won(a['p'])],[b['s'],won(b['v']),won(b['p'])]],[('다른 줄로 옮겨 적은 것','비용이 줄어든 것이 아니에요',['두 비용이 같은 때 크게 줄었어요'],[]),('실제로 덜 쓴 것','이익률이 좋아진 채로 이어져요',[],[c.g>-.05 and '매출은 거의 줄지 않았어요'])],[],[a,b])
    x,e=max(R,key=lambda z:z[0])
    if x>max(c.rev*.008,abs(c.op or 0)*.08) and e['v']>e['p']*1.15:
        a,b=e['v']/c.rev*100,e['p']/c.y['rev']*100; tot=(c.f.get('sga') or 0)-(c.y.get('sga') or 0)*(1+c.g)
        t=f"{j(e['s'],'이','가')} {mv(e['v'],e['p'])} 늘어 매출 100원에 {b:.1f}원에서 {a:.1f}원이 됐습니다."
        if acq: t+=f" {ym(acq['date']+'01')}부터 {j(acq['s'],'이','가')} 합쳐졌습니다. {j(acq['s'],'을','를')} 빼고 봐도 늘었습니까?"
        else:
            mx=max([m for m in c.k('mix') if m['v']-m['p']>4],key=lambda m:m['v']-m['p'],default=None); ch=next((m for m in c.k('chan') if m['v']-m['p']>3),None)
            m=ch or mx; t+=(f" 같은 때 {m['s']} 매출 비중이 {m['p']:g}%에서 {ro(f'''{m['v']:g}%''')} 커졌습니다. {ch and '파는 곳이 바뀐' or m['s']+(' ' if 0 else '이' if bat(m['s']) else '가')+' 커진'} 데 따른 비용입니까, 원래 사업에서도 늘었습니까?" if m else f" 늘어난 비용은 한 번으로 끝납니까, 다음 분기에도 나갑니까?")
        c.add('v:sga','gap','비용',CFO,1+x/c.rev*10,t,[[e['s'],won(e['v']),won(e['p'])],['매출 100원에',f'{a:.1f}원',f'{b:.1f}원']],[('한 번뿐이거나 새 사업의 첫 비용','자리를 잡으면 줄어요',[acq and '올해 사들인 회사가 있어요'],[]),('매출이 늘어도 따라오는 비용','이익률이 돌아오지 않아요',[e['v']/e['p']>1+c.g+.15 and '매출보다 빨리 늘었어요'],[])],[],[e,acq])
F_=[f_cut,f_slow,f_late,f_end,f_inv,f_ar,f_sub,f_ni,f_fin,f_bank,f_lta,f_seg,f_rate,f_cust,f_invest,f_sga]
def questions(G):
    x=C(G); x.cutd=set(); err=[]
    for f in F_:
        try: f(x)
        except Exception as e: err.append(f'{f.__name__}: {type(e).__name__} {e}')
    x.out.sort(key=lambda q:(-q['w'],q['id'])); return x,x.out,err
if __name__=='__main__':
    for c in sys.argv[1:]:
        G=graph(c);x,R,err=questions(G);print(f"\n== {c} {G['n']} ({G['ind']}) {err or ''}")
        for q in R: print(f" [{q['sec']} {q['id']} {q['w']}] {q['q']}")
