# LS: 잘라 놓은 굵은 해저케이블. 속에 든 구리 가닥(동그라미)의 넓이 = 2026년 1~9월 자회사 이익 (같은 자)
from parts import *
W,H=560,356; X,Y=160,186; RO,RI=152,132; G=Y+RO
V={'el':5386,'mnm':4101,'wire':3687,'ess':1759,'mtron':558}
POS={'el':(-.35895,.34654),'mnm':(.55057,-.11404),'wire':(-.18185,-.55795),'ess':(.39288,.59662),'mtron':(-.73814,-.39621)}
c0=RI*.98*.00686875; rad={k:c0*math.sqrt(v) for k,v in V.items()}; P_={k:(X+a*RI,Y+b*RI) for k,(a,b) in POS.items()}
for k in V:
    assert abs(rad[k]**2/V[k]-c0**2)<1e-9 and math.hypot(P_[k][0]-X,P_[k][1]-Y)+rad[k]<RI+.5
    for j in V: assert j==k or math.hypot(P_[k][0]-P_[j][0],P_[k][1]-P_[j][1])>rad[k]+rad[j]
# ---- 케이블 몸통: 오른쪽으로 눕고, 껍질을 벗긴 데서 쇠줄이 보임
ln(0,G,W,G,'b'); hatch(0,560,G)
R_=RO; x1,x2=326,560
L(f'M{X} {Y-R_+8}H{x1+20}M{X} {Y+R_-8}H{x1+20}','l')
rr=R_-8; sh=0
def side(x,a,r): return x+r*math.cos(a),Y+r*math.sin(a)
# 쇠줄: 살짝 비틀려 감김
for i in range(-22,40):
    a0=-math.pi/2+i*math.pi/26; pts=[]
    for t in range(0,13):
        x=X+(x1-X)*t/12; a=a0+.34*t/12
        if -math.pi/2<=a<=math.pi/2: pts.append(side(x,a,rr))
    if len(pts)>1: P(pts,'t')
# 겉껍질
o.append(f'<path class="k b" d="M{x1} {Y-R_}A{R_} {R_} 0 0 1 {x1} {Y+R_}H{x2+10}V{Y-R_}Z"/>')
o.append(f'<path class="l" d="M{x1-7} {Y-R_+4}A{R_-4} {R_-4} 0 0 1 {x1-7} {Y+R_-4}"/>')
L(f'M{x1} {Y-R_}L{x1-7} {Y-R_+4}M{x1} {Y+R_}L{x1-7} {Y+R_-4}','l')
# ---- 자른 면
C(X,Y,RO,'k b'); C(X,Y,RO-4,'l'); n=50; ra=(RO-5+RI)/2; [C(X+ra*math.cos(2*math.pi*i/n),Y+ra*math.sin(2*math.pi*i/n),ra*math.pi/n-.5,'k') for i in range(n)]; C(X,Y,RI,'k')
# 빈틈의 가는 통신선
fill=[]
for _ in range(11):
    best=(0,0,0)
    for i in range(-32,33):
        for j in range(-32,33):
            x,y=X+i*4,Y+j*4; q=min([RI-1.5-math.hypot(x-X,y-Y)]+[math.hypot(x-P_[k][0],y-P_[k][1])-rad[k]-1.5 for k in V]+[math.hypot(x-a,y-b_)-r-1.5 for a,b_,r in fill]); best=max(best,(min(q,10.5),x,y))
    if best[0]>4: fill.append((best[1],best[2],best[0]))
for x,y,r in fill: C(x,y,r,'k'); C(x,y,r*.62,'t'); C(x,y,r*.26,'t')
def core(k):
    x,y=P_[k]; r=rad[k]; a=' a' if k=='el' else ''; C(x,y,r,'k b'+a); C(x,y,r-2.6,'t'+a); return x,y,r-2.6
def floor(x,y,r,d,c='l'): h=math.sqrt(r*r-d*d); ln(x-h,y+d,x+h,y+d,c); return x-h,x+h,y+d
# 1 LS일렉트릭: 변압기, 배전반 (파랑)
x,y,r=core('el'); a,b,f=floor(x,y,r,30,'b a')
R(x-46,f-32,42,28,'k a'); [ln(x-43+i*5.2,f-29,x-43+i*5.2,f-7,'t a') for i in range(8)]; L(f'M{x-44} {f-4}v4h5v-4M{x-11} {f-4}v4h5v-4','l a')
for i in range(3):
    q=x-39+i*14; [R(q-2.4,f-37-j*4.2,4.8 ,3.2,'k a',1.2) for j in range(4)]; ln(q,f-50,q,f-56,'l a'); C(q,f-57,1.4,'k a')
L(f'M{x-39} {f-58}Q{x-32} {f-66} {x-25} {f-70}M{x-25} {f-58}Q{x-12} {f-72} {x+6} {f-76}M{x-11} {f-58}Q{x+4} {f-70} {x+22} {f-74}','t a')
for i in range(3):
    q=x+4+i*14; R(q,f-40,13,40,'k a'); R(q+2.4,f-36,8.2,6,'t a'); C(q+4,f-25,1.3,'l a'); C(q+9,f-25,1.3,'l a'); R(q+4.6,f-20,4,7,'t a'); ln(q+2.6,f-5,q+10.4,f-5,'t a'); ln(q+2.6,f-8,q+10.4,f-8,'t a')
R(x-34,f+4,68,5,'t a'); 
for i in range(4): R(x-30+i*16,f+13,12,11,'k a'); L(f'M{x-28+i*16} {f+18.4}h8','t a')
# 2 LS MnM: 쇳물을 붓는 국자와 구리판
x,y,r=core('mnm'); a,b,f=floor(x,y,r,28,'b')
ln(x-43,y-32,x+43,y-32); ln(x-45,y-29,x+45,y-29); R(x-17,y-34,18,7,'k'); ln(x-8,y-27,x-8,y-18)
L(f'M{x-22} {y-10}L{x-8} {y-20}L{x+6} {y-10}','l'); L(f'M{x-22} {y-11}h28l3 -2l-1.6 5l-4.4 16q-1 3 -4 3h-14q-3 0 -4 -3z','k'); L(f'M{x-20.6} {y-5}h26M{x-18} {y+8}h19','t')
L(f'M{x+8.4} {y-12}q5 2 5.4 12V{f-10}M{x+7} {y-9}q2.6 2 3 10V{f-10}','l')
R(x+4,f-10,24,10,'k'); ln(x+7,f-7,x+25,f-7,'t'); [R(x+6,f-10,20,2.4,'k')]
stand(x+37,f,23,-1,'fwd'); L(f'M{x+33.6} {f-20}h6.6','l')
for i in range(5): R(x-46+(i%2),f-3.2-i*3.2,26,3.2,'k')
for j in range(3):
    m=36-j*7; i=0; q=x-m
    while q+15<=x+m+1: R(q,f+4+j*7.4,14,5.6,'k'); q+=15.6
# 3 LS전선: 케이블 까는 배
x,y,r=core('wire'); wl=y+8; h=math.sqrt(r*r-64); 
L(f'M{x-34} {wl}l-5 -12h8M{x+24} {wl}l10 -14h-9','k'); P([(x-40,wl-12),(x-33,wl),(x+26,wl),(x+37,wl-14),(x+22,wl-14),(x+20,wl-12)],'k',1)
R(x+10,wl-28,14,15,'k'); R(x+8,wl-31,18,3,'k'); [R(x+12+i*4,wl-26,2.8,3,'t') for i in range(3)]; [R(x+12+i*4,wl-20,2.8,3,'t') for i in range(3)]; ln(x+17,wl-31,x+17,wl-39); ln(x+13,wl-36,x+21,wl-36,'t')
R(x-21,wl-24,26,12,'k'); [ln(x-21,wl-24+i*3,x+5,wl-24+i*3,'t') for i in(1,2,3)]; o.append(f'<ellipse class="k" cx="{x-8:.1f}" cy="{wl-24:.1f}" rx="13" ry="3.6"/>'); o.append(f'<ellipse class="t" cx="{x-8:.1f}" cy="{wl-24:.1f}" rx="7" ry="1.8"/>')
C(x-38,wl-13,4,'k'); L(f'M{x-20} {wl-25}Q{x-34} {wl-30} {x-38} {wl-17}','l')
ln(x-h,wl,x-40+7,wl); ln(x+26,wl,x+h,wl)
L(f'M{x-42} {wl-12}Q{x-46} {wl+8} {x-30} {wl+26}Q{x-22} {wl+33} {x+2} {wl+30}H{x+34}','b')
L(f'M{x-41} {wl+22}Q{x-20} {wl+37} {x} {wl+33}Q{x+18} {wl+29} {x+41} {wl+26}','t')
for a_,b_ in((-24,10),(6,14),(-8,22)): wave(x+a_,wl+b_,18)
wx=x+35; ln(wx-2,wl,wx-2,wl-30) ; [ln(wx-2,wl-30,wx-2+11*math.sin(t),wl-30-11*math.cos(t)) for t in(.3,2.4,4.5)]; C(wx-2,wl-30,1.4,'k')
ln(wx-2,wl,wx-2,wl+28,'t')
# 4 LS아이앤디: 가는 구리선을 감음
x,y,r=core('ess'); a,b,f=floor(x,y,r,18)
def spool(q,z,w,h):
    R(q,z-h,3,h,'k'); R(q+w-3,z-h,3,h,'k'); R(q+3,z-h+3,w-6,h-6,'k'); [ln(q+3+i*2.4,z-h+3,q+3+i*2.4,z-3,'t') for i in range(1,int((w-6)/2.4)+1) if 3+i*2.4<w-3]
spool(x-29,f,21,22); 
R(x-2,f-11,18,11,'k'); ln(x+7,f-11,x+7,f-30); C(x+7,f-32,3.4,'k'); C(x+7,f-32,1.2,'t'); L(f'M{x-19} {f-19}Q{x-8} {f-38} {x+5} {f-35}M{x+9.6} {f-34}Q{x+20} {f-32} {x+24} {f-18}','l')
stand(x+25,f,19,-1,'fwd'); [spool(x-21+i*14,f+13,12,10) for i in range(3)]; ln(x-23,f+13,x+23,f+13)
# 5 LS엠트론: 트랙터
x,y,r=core('mtron'); f=y+9; h=math.sqrt(r*r-81); ln(x-h,f,x+h,f)
L(f'M{x-10} {f-8}V{f-22}h12l2 9h9q2 0 2 3v5z','k'); L(f'M{x-7.6} {f-13}v-6.6h7.6l1.6 6.6z','t'); ln(x+9,f-13,x+9,f-19); C(x-6,f-6.6,6.6,'k'); C(x-6,f-6.6,2.8,'t'); C(x+10.4,f-3.8,3.8,'k'); C(x+10.4,f-3.8,1.4,'t')
[ln(x-10+i*5,f+3,x-12+i*5,f+7,'t') for i in range(5)]
# ---- 둘레에서 일하는 사람: 껍질을 벗기는 기계, 굵기를 재는 사람
tp=Y-RO; stand(290,tp+8,27,1,'phone'); 
for q in(388,404): o.append(f'<path class="l" d="M{q} {tp}A{RO} {RO} 0 0 1 {q} {G}"/>')
for i in range(1,17):
    a=-math.pi/2+math.pi*i/17; ln(388+RO*math.cos(a),Y+RO*math.sin(a),404+RO*math.cos(a-.05),Y+RO*math.sin(a-.05),'t')
R(344,tp-17,30,14,'k'); C(352,tp-3,3,'k'); C(366,tp-3,3,'k'); C(355,tp-10,3.8,'t'); [ln(363+i*3,tp-14,363+i*3,tp-6,'t') for i in range(3)]; L(f'M344 {tp-10}h-13v8M328 {tp-1}l3 3l3 -3','l'); stand(386,tp,27,-1,'fwd'); stand(436,tp,27,1); stand(452,tp,27,-1,'fwd'); stand(528,tp,27,-1,'phone')
stand(330,G,28,-1,'fwd'); stand(398,G,28,-1,'phone'); stand(414,G,28,-1)
def drum(q,rr_): C(q,G-rr_,rr_,'k'); C(q,G-rr_,rr_*.72,'k'); [C(q,G-rr_,rr_*v,'t') for v in(.64,.56,.48,.4)]; C(q,G-rr_,rr_*.2,'l')
drum(532,25); stand(474,G,28,1,'fwd'); L(f'M482.6 {G-16}L509 {G-8}','l')
save('006260',(W,H),'LS. 잘라 놓은 굵은 케이블 속 구리 가닥마다 변압기, 구리 제련, 케이블 까는 배, 권선, 트랙터가 있어요.',
 [(108,[['LS전선','3,687억',0]]),(135,[['LS엠트론','558억',0]]),(174,[['LS MnM','4,101억',0]]),(230,[['LS일렉트릭','5,386억',1]]),(264,[['LS아이앤디','1,759억',0]])],
 '케이블 속 동그라미의 넓이가 2026년 1~9월 그 회사의 이익이에요. 이자와 세금, 다른 주주 몫을 빼기 전 값이에요. 본사가 받은 배당은 모두 925억 원이고, 가장 많은 436억 원을 LS일렉트릭이 보냈어요.',
 ['2026년 3분기 분기보고서','https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261116000922'])
