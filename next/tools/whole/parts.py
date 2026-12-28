# 회사 전체 그림에서 같이 쓰는 작은 부품: 사람, 책상, 차, 나무. 장면은 회사마다 따로 그림.
import math,json,os
o=[]
def L(d,c='l'): o.append(f'<path class="{c}" d="{d}"/>')
def ln(x,y,x2,y2,c='l'): L(f'M{x:.1f} {y:.1f}L{x2:.1f} {y2:.1f}',c)
def R(x,y,w,h,c='l',r=0): o.append(f'<rect class="{c}" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}"'+(f' rx="{r}"' if r else '')+'/>')
def C(x,y,r,c='l'): o.append(f'<circle class="{c}" cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}"/>')
def P(pts,c='l',z=0): L('M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in pts)+('Z' if z else ''),c)
def rel(x,y,k,f=1):  # 부품 안 좌표를 그림 좌표로
    return lambda a,b:(x+a*k*f,y+b*k)
def stand(x,y,h=26,f=1,arm='down',bag=0,c=''):
    k=h/26; q=lambda *p:P([(x+a*k*f,y+b*k) for a,b in p],('p '+c).strip())
    l=lambda *p:P([(x+a*k*f,y+b*k) for a,b in p],('l '+c).strip())
    q((-3,-12.4),(-2.8,0),(-.5,0),(0,-9),(.8,0),(3,0),(3,-12.4))
    L(f'M{x-3.4*k:.1f} {y-12*k:.1f}L{x-3.8*k:.1f} {y-17.5*k:.1f}Q{x-3.6*k:.1f} {y-19.6*k:.1f} {x:.1f} {y-19.6*k:.1f}Q{x+3.6*k:.1f} {y-19.6*k:.1f} {x+3.8*k:.1f} {y-17.5*k:.1f}L{x+3.4*k:.1f} {y-12*k:.1f}Z',('p '+c).strip())
    C(x,y-23*k,2.9*k,('p '+c).strip())
    if arm=='fwd': l((1,-17.5),(4,-13.5),(8.5,-15))
    elif arm=='up': l((3,-18),(6,-21.5),(8,-26)); l((-3.8,-17.5),(-5,-11))
    elif arm=='phone': l((1,-17),(3.6,-13.4),(6.6,-16.4)); P([(x+a*k*f,y+b*k) for a,b in((6,-20),(8.4,-19.4),(7.6,-15.4),(5.2,-16))],('k '+c).strip(),1)
    else: l((3.8,-17.5),(5,-11)); l((-3.8,-17.5),(-5,-11))
    if bag: R(x+(3.4 if f>0 else -8.4)*k,y-11*k,5*k,4.6*k,'p'); L(f'M{x+(4.6 if f>0 else -7.2)*k:.1f} {y-11*k:.1f}v{-1.6*k:.1f}h{2.6*k:.1f}v{1.6*k:.1f}')
def sit(x,y,h=26,f=1,chair=1,arm=1,phone=0):  # f=1 오른쪽을 봄. y 바닥
    k=h/26
    if chair: L(f'M{x-5*f*k:.1f} {y-17*k:.1f}L{x-4.4*f*k:.1f} {y-7.6*k:.1f}H{x+3*f*k:.1f}M{x-.6*f*k:.1f} {y-7.6*k:.1f}V{y-1.5*k:.1f}M{x-4*f*k:.1f} {y-.3*k:.1f}H{x+3*f*k:.1f}','t')
    C(x-.4*f*k,y-20.6*k,2.8*k,'p')
    L(f'M{x-3.4*f*k:.1f} {y-8.2*k:.1f}L{x-3.2*f*k:.1f} {y-15*k:.1f}Q{x-2.8*f*k:.1f} {y-17.2*k:.1f} {x:.1f} {y-17*k:.1f}Q{x+2.2*f*k:.1f} {y-16.6*k:.1f} {x+2.2*f*k:.1f} {y-14.5*k:.1f}L{x+2.4*f*k:.1f} {y-10.6*k:.1f}L{x+6.4*f*k:.1f} {y-10.4*k:.1f}L{x+6.6*f*k:.1f} {y-.4*k:.1f}H{x+9*f*k:.1f}M{x-3.4*f*k:.1f} {y-8.2*k:.1f}H{x+4.2*f*k:.1f}V{y:.1f}H{x+6.6*f*k:.1f}','p')
    if phone: L(f'M{x+.4*f*k:.1f} {y-15*k:.1f}L{x+3.4*f*k:.1f} {y-11.8*k:.1f}L{x+6*f*k:.1f} {y-14*k:.1f}'); P([(x+a*k*f,y+b*k) for a,b in((5.4,-17.6),(7.8,-17),(7,-13),(4.6,-13.6))],'k',1)
    elif arm: L(f'M{x+.4*f*k:.1f} {y-15.2*k:.1f}L{x+4*f*k:.1f} {y-12.2*k:.1f}L{x+9*f*k:.1f} {y-13*k:.1f}')
def desk(x,y,w=26,h=11.5):
    R(x,y-h,w,1.6,'k'); ln(x+1.5,y-h+1.6,x+1.5,y); ln(x+w-1.5,y-h+1.6,x+w-1.5,y); R(x+w-9,y-h+1.6,6.4,h-3.4,'t'); ln(x+w-9,y-h+5,x+w-2.6,y-h+5,'t')
def mon(x,y,w=9,h=6.5,c='l',g=0):
    R(x,y-h-2,w,h,'k '+c); ln(x+w/2,y-2,x+w/2,y,c); ln(x+w/2-2,y,x+w/2+2,y,c)
    if g: L(f'M{x+1.2:.1f} {y-4:.1f}l{w*.2:.1f} -1.6l{w*.2:.1f} 1l{w*.2:.1f} -2l{w*.2:.1f} .6',c)
def lamp(x,y): ln(x,y,x,y+5,'t'); L(f'M{x-6:.1f} {y+5:.1f}h12M{x-5:.1f} {y+6.6:.1f}h10','t')
def plant(x,y,k=1):
    L(f'M{x-3*k:.1f} {y-6*k:.1f}h{6*k:.1f}l{-1*k:.1f} {6*k:.1f}h{-4*k:.1f}z','k')
    for a in(-60,-32,-8,18,44,66):
        t=math.radians(a); L(f'M{x:.1f} {y-6*k:.1f}q{math.sin(t)*3*k:.1f} {-math.cos(t)*8*k:.1f} {math.sin(t)*10*k:.1f} {-math.cos(t)*12*k:.1f}','t')
def tree(x,y,h=40,c='k'):  # 길가 나무
    k=h/40; L(f'M{x-1.2*k:.1f} {y:.1f}V{y-14*k:.1f}M{x+1.2*k:.1f} {y:.1f}V{y-14*k:.1f}')
    L(f'M{x-3*k:.1f} {y-13*k:.1f}q{-8*k:.1f} {-1*k:.1f} {-7*k:.1f} {-8*k:.1f}q{-3*k:.1f} {-8*k:.1f} {4*k:.1f} {-11*k:.1f}q{2*k:.1f} {-8*k:.1f} {8*k:.1f} {-6*k:.1f}q{7*k:.1f} {1*k:.1f} {6*k:.1f} {8*k:.1f}q{5*k:.1f} {5*k:.1f} {1*k:.1f} {11*k:.1f}q{-2*k:.1f} {7*k:.1f} {-9*k:.1f} {6*k:.1f}z',c)
    L(f'M{x:.1f} {y-14*k:.1f}V{y-26*k:.1f}M{x:.1f} {y-18*k:.1f}l{4*k:.1f} {-4*k:.1f}M{x:.1f} {y-21*k:.1f}l{-4*k:.1f} {-4*k:.1f}','t')
def car(x,y,k=1,dent=0):
    L(f'M{x:.1f} {y-3*k:.1f}q0 {-5*k:.1f} {5*k:.1f} {-5.6*k:.1f}l{5*k:.1f} {-5.4*k:.1f}q1 -1 {3*k:.1f} {-1*k:.1f}h{11*k:.1f}q{2*k:.1f} 0 {3.4*k:.1f} {1.4*k:.1f}l{5*k:.1f} {5*k:.1f}q{7*k:.1f} {.8*k:.1f} {7*k:.1f} {4*k:.1f}v{2.6*k:.1f}q0 {1*k:.1f} {-1.4*k:.1f} {1*k:.1f}h{-36.6*k:.1f}q{-1.4*k:.1f} 0 {-1.4*k:.1f} {-2*k:.1f}z','k')
    L(f'M{x+7.4*k:.1f} {y-8.8*k:.1f}l{3.8*k:.1f} {-4*k:.1f}h{6*k:.1f}v{4*k:.1f}zM{x+18.6*k:.1f} {y-8.8*k:.1f}v{-4*k:.1f}h{5.6*k:.1f}l{4.4*k:.1f} {4*k:.1f}zM{x+18*k:.1f} {y-8*k:.1f}v{6*k:.1f}M{x+20*k:.1f} {y-6.6*k:.1f}h{2.4*k:.1f}M{x+1*k:.1f} {y-5.6*k:.1f}h{2.6*k:.1f}M{x+35.6*k:.1f} {y-6*k:.1f}h{2.6*k:.1f}','t')
    for cx in(8.6,31): C(x+cx*k,y-3*k,3.5*k,'k'); C(x+cx*k,y-3*k,1.6*k,'t')
    if dent: L(f'M{x+34*k:.1f} {y-9*k:.1f}l{2*k:.1f} {2.4*k:.1f}l{1*k:.1f} {-1.6*k:.1f}l{1.4*k:.1f} {3*k:.1f}l{1.6*k:.1f} {-1*k:.1f}')
def truck(x,y,k=1,f=1):  # 짐칸은 따로 그림. 길이 46k. f=1 오른쪽으로 감
    q=lambda a,b:(x+(a if f>0 else 46-a)*k,y+b*k)
    P([q(0,-6),q(33,-6),q(33,-8.4),q(0,-8.4)],'k',1); P([q(33,-3),q(33,-20),q(40,-20),q(44.6,-12),q(45.6,-10),q(45.6,-3)],'k',1)
    P([q(35.4,-12),q(35.4,-17.6),q(39.2,-17.6),q(42.4,-12)],'t',1); ln(*q(0,-4),*q(33,-4),'t')
    for a in(7,14,38.6): C(*q(a,-3.2),3.2*k,'k'); C(*q(a,-3.2),1.3*k,'t')
def hatch(x1,x2,y,st=15.6):
    x=x1+6
    while x<=x2: ln(x,y+2,x-5,y+7,'t'); x+=st
def save(sym,vb,label,rows,note,src):
    svg=f'<svg class="figw" viewBox="0 0 {vb[0]} {vb[1]}" role="img" aria-label="{label}">'+''.join(o)+'</svg>'
    d={'svg':svg,'rows':[[round(t/vb[1]*100,2),r] for t,r in rows],'note':note,'src':src}
    p=os.path.join(os.path.dirname(os.path.abspath(__file__)),f'../../public/whole/{sym}.js')
    open(p,'w').write(f'(window.PROWHOLE=window.PROWHOLE||{{}})["{sym}"]='+json.dumps(d,ensure_ascii=False)+';\n')
def wave(x,y,w): L(f'M{x} {y}q{w/8:.1f} -2.6 {w/4:.1f} 0t{w/4:.1f} 0t{w/4:.1f} 0t{w/4:.1f} 0','t')
def cloud(x,y,k=1,c='k t'): L(f'M{x:.1f} {y:.1f}q{2*k:.1f} {-9*k:.1f} {11*k:.1f} {-7*k:.1f}q{4*k:.1f} {-8*k:.1f} {13*k:.1f} {-3*k:.1f}q{9*k:.1f} {-2*k:.1f} {9*k:.1f} {6*k:.1f}q{8*k:.1f} {1*k:.1f} {6*k:.1f} {6*k:.1f}h{-37*k:.1f}q{-4*k:.1f} 0 {-2*k:.1f} {-2*k:.1f}z',c)
def go(x,y,rot=0): o.append(f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot:.1f})">')
def gc(): o.append('</g>')
def bed(x,y,w=46,f=1):  # 병상과 누운 사람. x 왼쪽, y 바닥
    q=lambda a:x+(a if f>0 else w-a)
    R(x,y-10,w,4,'k',1.5); L(f'M{q(0):.1f} {y-17:.1f}V{y:.1f}M{q(w):.1f} {y-14:.1f}V{y:.1f}M{x+2:.1f} {y-3:.1f}h{w-4:.1f}')
    R(min(q(2),q(11)),y-13,9,3,'p',1.4); C(q(7),y-15.6,2.7,'p'); L(f'M{q(11):.1f} {y-13:.1f}Q{q(w*.5):.1f} {y-17.4:.1f} {q(w-3):.1f} {y-13.4:.1f}V{y-10:.1f}H{q(11):.1f}Z','p')
def kid(x,y,h=17,f=1,arm='down'):  # 아이: 머리가 큼
    k=h/17; C(x,y-13.6*k,3.2*k,'p')
    L(f'M{x-2.4*k:.1f} {y-4.6*k:.1f}L{x-2.2*k:.1f} {y:.1f}h{1.7*k:.1f}l{.5*k:.1f} {-3.4*k:.1f}l{.5*k:.1f} {3.4*k:.1f}h{1.7*k:.1f}L{x+2.4*k:.1f} {y-4.6*k:.1f}','p')
    L(f'M{x-2.6*k:.1f} {y-4.6*k:.1f}L{x-2.6*k:.1f} {y-8.6*k:.1f}Q{x-2.4*k:.1f} {y-10.4*k:.1f} {x:.1f} {y-10.4*k:.1f}Q{x+2.4*k:.1f} {y-10.4*k:.1f} {x+2.6*k:.1f} {y-8.6*k:.1f}L{x+2.6*k:.1f} {y-4.6*k:.1f}Z','p')
    if arm=='fwd': P([(x+a*k*f,y+b*k) for a,b in((1.4,-9),(4,-6.6),(6.4,-8))])
    elif arm=='up': P([(x+a*k*f,y+b*k) for a,b in((2.4,-9.4),(4.6,-12),(6,-15.4))]); P([(x+a*k*f,y+b*k) for a,b in((-2.6,-9),(-4,-5.4))])
    else: P([(x+a*k,y+b*k) for a,b in((2.6,-9),(4,-5.4))]); P([(x+a*k,y+b*k) for a,b in((-2.6,-9),(-4,-5.4))])
def curve(x,y,w,h,n=9,s=1,c='t'):  # 작은 꺾은선
    import random; r=random.Random(s); L('M'+' L'.join(f'{x+w*i/(n-1):.1f} {y+h*(.75-.6*i/(n-1)+r.uniform(-.2,.2)):.1f}' for i in range(n)),c)
