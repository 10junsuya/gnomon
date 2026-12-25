"""정밀 모형을 우리 선 그림(가는 선, 색 없음)으로. 작은 부품은 더 가는 선, 강조는 한 곳만"""
import sys; sys.path[:0]=[str(__import__('pathlib').Path(__file__).parent),str(__import__('pathlib').Path(__file__).parent.parent/'art3d')]
import numpy as np, json, time
import hlr
FLAT={'sea','sea2','land','road','s1','s2','s3','s4','oil','gas','pw'}
def parts(S,accent=lambda m,c:False,skip=lambda m,c:False,thin=5.0):
    o=[]
    for m,c in S:
        d=m.v.max(0)-m.v.min(0)
        if c in FLAT or skip(m,c) or (c=='a' and max(d)<2.2 and m.v[:,2].min()>14 and len(m.v)==8): continue   # 크레인 살은 뺌
        q=m.cp(); q.cls='a' if accent(m,c) else 't' if (c in ('m',) or (c=='a' and max(d)>9 and m.v[:,2].min()>12 and len(m.v)==8) or sorted(d)[1]<thin*.35) else ''; o.append(q)
    return o
def draw(name):
    import shell3d as K, three as TH, math
    thinrod=lambda m,c:sorted(m.v.max(0)-m.v.min(0))[1]<.34
    if name=='shell':
        S=K.S; f=lambda pts,c='t':(c,[(x,-.3,z) for x,z in pts]); xs=[p[0] for p in K.xs] if 0 else list(K.xs)
        ln=[f([(x,0) for x in np.linspace(0,K.SH,60)],''),f([(K.SH,0),(K.SH+3,1.6),(400,1.6)],''),f(K.bed,''),f([p for p in K.L1 if p[0]>0]),f(K.L2),f(K.L3)]
        ln+=[('',[(K.coast(y),y,.1) for y in np.linspace(0,K.D,50)])]
        for cx,cz,a,b in ((50,-33.5,36,4.6),(134,-31,27,3.8)): ln.append(f([(cx+a*math.cos(t),cz+(b if math.sin(t)>0 else b*.55)*math.sin(t)) for t in np.linspace(0,2*math.pi,70)],''))
        import random; R=random.Random(5)
        for i in range(46):
            x,y=R.uniform(3,165),R.uniform(3,80); l=R.uniform(3,7); ln.append(('t',[(x+l*u,y,.0) for u in (0,1)]))
        ac=lambda m,c:c in('w','g','m','r') and 225<m.v[:,0].mean()<253 and m.v[:,1].mean()>40 and m.v[:,2].max()>14 and np.ptp(m.v[:,0])<14
        P=parts(S,accent=ac,skip=lambda m,c:thinrod(m,c) or c=='tree' and False); return hlr.render(P,yaw=0,pitch=26,w=1020,h=270,pad=1,lines=ln,step=.45)
    getattr(TH,name)(); S=TH.S; ln=[]
    ac={'bhp':lambda m,c:c=='cu' and not (np.ptp(m.v[:,0])>30 or 233<m.v[:,0].mean()<262),'xiaomi':lambda m,c:c=='amb','novo':lambda m,c:False}[name]
    if name=='bhp': FLAT.difference_update({'land'}); FLAT.add('ore')
    if name=='bhp':   # 네모난 땅 덩어리는 빼고, 필요한 선만
        S[:]=[(m,c) for m,c in S if not (c=='land')]; f=lambda pts,c='t':(c,[(x,-.3,z) for x,z in pts]); sm=TH.smooth
        ln=[f([(0,1.6),(5.5,1.6)],''),f([(190,1.6),(338,1.6)],''),f([(341,-.2),(400,-.2)],''),('',[(338+1.5*math.sin(y*.09),y,1.6) for y in np.linspace(0,92,40)]),f([(0,-14),(26,-15.5)]),f([(172,-16),(230,-14),(300,-16),(400,-13)]),f([(0,-28),(40,-31),(100,-37.5),(160,-31),(230,-27),(320,-29),(400,-26)]),f([(0,-40),(100,-46),(200,-41),(300,-42),(400,-39)])]
        ln=[(c,[tuple(q) for q in p]) if len(p)!=4 and len(p)<6 or True else (c,p) for c,p in ln]; ln=[(c,[(x,p[0][1],z) for x,z in sm([(q[0],q[2]) for q in p])]) if c=='t' else (c,p) for c,p in ln]
        ln+=[('t',[(x+l*u,y,-.1) for u in (0,1)]) for x,y,l in ((348,10,8),(352,30,5),(346,52,7),(388,22,8),(390,60,6),(384,78,9),(350,72,6))]
    P=parts(S,accent=ac,skip=lambda m,c:(name=='bhp' and (thinrod(m,c) or (c=='a' and m.v[:,0].min()>315 and np.ptp(m.v[:,0])<2 and m.v[:,2].min()>12))) or c=='t')
    kw={'bhp':dict(yaw=0,pitch=30,h=240),'xiaomi':dict(yaw=0,pitch=44,h=300),'novo':dict(yaw=0,pitch=50,h=230)}[name]
    return hlr.render(P,w=1020,pad=2,step=.45,lines=ln,**kw)
if __name__=='__main__':
    for n in sys.argv[1:]:
        t=time.time(); g=draw(n); json.dump(g,open(__import__('pathlib').Path(__file__).parent/'lines'/f'{n}.json','w')); print(n,len(g),round(time.time()-t),flush=True)
