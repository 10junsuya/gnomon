# 기업은행: 비스듬히 내려다본 공단. 땅 넓이 = 대출 잔액(2026년 9월 말), 땅 밑 관의 굵기 = 돈을 구한 길(1~9월 평균 잔액).
import random
from parts import *
random.seed(11)
W,H=560,356; X0,Y0=3,281; KA=430  # 1조 원 = 430
A=dict(sf=143.4291,wc=137.0285,hm=23.4083,pr=20.0822); F=dict(bd=195.8111,dp=122.8937,br=32.4526)
q=lambda u,d,z=0:(X0+u+.3*d,Y0-.55*d-z)
D1,RD,D2=100,24,300; w={k:v*KA/(D2 if k in('sf','wc') else D1) for k,v in A.items()}
def pol(c,*p): P([q(*i) for i in p],c,1)
def land(u,d,wd,dp): pol('k',(u,d),(u+wd,d),(u+wd,d+dp),(u,d+dp)); return wd*dp
def box(u,d,wd,dp,h,c='k',z=0):
    h+=z; pol(c,(u,d,z),(u+wd,d,z),(u+wd,d,h),(u,d,h)); pol(c,(u+wd,d,z),(u+wd,d+dp,z),(u+wd,d+dp,h),(u+wd,d,h)); pol(c,(u,d,h),(u+wd,d,h),(u+wd,d+dp,h),(u,d+dp,h))
def win(u,d,wd,hh,z): pol('t',(u,d,z),(u+wd,d,z),(u+wd,d,z+hh),(u,d,z+hh))
def saw(u,d,wd,dp,h,n,t=6):  # 톱니 지붕 공장
    s=wd/n; pol('k',(u+wd,d),(u+wd,d+dp),(u+wd,d+dp,h),(u+wd,d,h))
    for i in range(n):
        a,b=u+i*s,u+(i+1)*s
        pol('k',(a,d,h),(b,d,h+t),(b,d+dp,h+t),(a,d+dp,h)); pol('k',(b,d,h),(b,d+dp,h),(b,d+dp,h+t),(b,d,h+t))
        for j in(.33,.66): P([q(b,d+dp*j,h),q(b,d+dp*j,h+t)],'t')
    P([q(u,d),q(u+wd,d)]+[c for i in range(n,0,-1) for c in(q(u+i*s,d,h+t),q(u+(i-1)*s,d,h))],'k',1)
    win(u+3,d,8,6.4,0); P([q(u+3,d,2.2),q(u+11,d,2.2)],'t'); P([q(u+3,d,4.4),q(u+11,d,4.4)],'t')
    x=u+15
    while x<u+wd-6: win(x,d,4,3,h-5); x+=7
def shed(u,d,wd,dp,h,t=6):  # 맞배지붕 공장: 용마루가 깊이 쪽
    m=u+wd/2; pol('k',(u+wd,d),(u+wd,d+dp),(u+wd,d+dp,h),(u+wd,d,h)); pol('k',(u,d,h),(m,d,h+t),(m,d+dp,h+t),(u,d+dp,h)); pol('k',(u+wd,d,h),(m,d,h+t),(m,d+dp,h+t),(u+wd,d+dp,h))
    for j in(.3,.6): P([q(u+wd,d+dp*j,h),q(m,d+dp*j,h+t)],'t')
    pol('k',(u,d),(u+wd,d),(u+wd,d,h),(m,d,h+t),(u,d,h)); win(m-6,d,12,7,0); P([q(m,d),q(m,d,7)],'t')
def flat(u,d,wd,dp,h):
    box(u,d,wd,dp,h); box(u+wd*.2,d+dp*.4,8,8,3,z=h); box(u+wd*.55,d+dp*.4,8,8,3,z=h); x=u+4
    while x<u+wd-6: win(x,d,5,3.4,h-6); x+=8
    win(u+wd/2-4,d,8,6,0)
def chim(u,d,h,s=1):
    x,y=q(u,d); P([(x-2.2,y),(x-1.6,y-h),(x+1.6,y-h),(x+2.2,y)],'k',1); ln(x-1.8,y-h+4,x+1.8,y-h+4,'t')
    if s: L(f'M{x:.1f} {y-h-2:.1f}q-3 -5 2 -6q0 -5 6 -4q6 -1 6 4q4 3 -1 5q-3 3 -7 1q-3 2 -6 0z','k t')
def frame(u,d,wd,dp,h):  # 짓는 중인 공장 뼈대
    for a in(0,.5,1):
        for z in(h,): P([q(u,d+dp*a),q(u,d+dp*a,z),q(u+wd,d+dp*a,z),q(u+wd,d+dp*a)]); P([q(u+wd/2,d+dp*a),q(u+wd/2,d+dp*a,z)])
    for a in(0,.5,1): P([q(u+wd*a,d,h),q(u+wd*a,d+dp,h)])
    P([q(u,d),q(u+wd/2,d,h)],'t'); P([q(u+wd/2,d),q(u,d,h)],'t')
def lorry(u,d,k=.42,f=1,load=1):
    x,y=q(u,d)
    if load: R(x+(0 if f>0 else 13)*k,y-22*k,32*k,13.6*k,'k')
    truck(x,y,k,f)
    if load: ln(x+(16 if f>0 else 29)*k,y-22*k,x+(16 if f>0 else 29)*k,y-8.4*k,'t')
def man(u,d,**a): stand(*q(u,d),11,**a)
# ---- 뒤 산
L('M0 104q14 -30 34 -40q12 -6 20 4q18 -34 40 -34q16 0 34 20','l'); L('M36 64q8 12 4 24M92 34q10 14 6 30M70 48q0 8 -4 14','t')
for x,y,h in((86,82,18),(62,92,20),(92,104,20),(30,112,20),(66,124,22),(8,130,20),(44,146,22),(70,150,20),(20,168,22),(48,184,20),(12,206,22),(32,216,18)): tree(x,y,h)
# ---- 땅
uS=0; uW=w['sf']+22; dB=D1+RD; uR=uW+w['wc']
pol('k',(-3,-0),(uR+4,0),(uR+4,dB+D2+4),(-3,dB+D2+4))
ar={'sf':land(uS,dB,w['sf'],D2),'wc':land(uW,dB,w['wc'],D2),'hm':land(0,4,w['hm'],D1),'pr':land(w['hm']+6,4,w['pr'],D1)}
for a in A:
    for b in A: assert abs(ar[a]/ar[b]-A[a]/A[b])<1e-9
for i in range(17): P([q(w['sf']+11,dB+8+i*17),q(w['sf']+11,dB+16+i*17)],'t')
for i in range(19): P([q(8+i*22,D1+4+RD/2-2),q(18+i*22,D1+4+RD/2-2)],'t')
# ---- 바다와 부두
xq=lambda d:q(uR+4,d)
P([q(uR+4,0),q(uR+4,dB+D2+4)],'b')
for x,y,l in((452,268,46),(516,256,34),(470,246,30),(520,226,34),(500,204,24),(536,186,20),(534,150,18),(545,120,12)): wave(x,y,l)
# 짐배
L('M444 226l7 18h84l12 -18z','k'); L('M449 231h95','t'); R(522,204,16,22,'k'); R(520,201,20,3,'k'); L('M525 209h10M525 214h10','t'); R(527,193,5,8,'k')
for i in range(5):
    for j in range(2+(i%3>0)):
        R(451+i*13.4,218-j*8,13.4,8,'k'); L(f'M{455.4+i*13.4:.1f} {219.6-j*8}v4.8M{459.8+i*13.4:.1f} {219.6-j*8}v4.8','t')
# ---- 공장과 기계를 사는 돈: 새로 짓고 들이는 곳. 뒤에서 앞으로
S=w['sf']; R4=[dB+232,dB+158,dB+84,dB+10]
d=R4[0]; chim(20,d+50,40,1); saw(8,d,78,50,11,4); flat(100,d,44,46,14); shed(156,d,42,48,10)
d=R4[1]; frame(8,d,58,48,15); saw(82,d,56,48,10,3); 
# 탑 기중기
x,y=q(74,d+30); hh=78
R(x-2.4,y-hh,4.8,hh,'k'); 
for i in range(12): L(f'M{x-2.4:.1f} {y-i*6.5:.1f}l4.8 -6.5','t')
L(f'M{x-28:.1f} {y-hh}H{x+54:.1f}M{x-28:.1f} {y-hh-4}H{x+54:.1f}M{x:.1f} {y-hh-13}L{x-26:.1f} {y-hh-4}M{x:.1f} {y-hh-13}L{x+50:.1f} {y-hh-4}M{x:.1f} {y-hh-13}V{y-hh}'); R(x-28,y-hh,9,7,'k')
shed(152,d,46,48,11)
d=R4[2]; flat(8,d,50,46,13); saw(72,d,62,46,11,3); 
# 기계를 실은 차, 받는 사람
box(150,d+10,48,36,3); box(158,d+22,14,10,7,z=3); box(178,d+22,10,10,5,z=3); lorry(148,d-2,.62,1,0); xx,yy=q(148,d-2); R(xx+3,yy-13,16,7.8,'k'); C(xx+8,yy-9,2.2,'t'); L(f'M{xx+12:.1f} {yy-11.4:.1f}h5M{xx+12:.1f} {yy-9:.1f}h5','t'); man(184,d-6,f=-1,arm='fwd')
d=R4[3]; saw(8,d,66,48,11,4); shed(90,d,46,48,10); frame(150,d,46,46,14); man(142,d+2,f=1,arm='fwd'); man(172,d-4)
# ---- 월급과 재료값: 돌아가는 공장, 재료 차, 줄 선 직원
O=uW
d=R4[0]; shed(O+8,d,42,48,10); saw(O+62,d,60,50,11,3); chim(O+136,d+50,42,1); flat(O+134,d,52,48,13)
d=R4[1]; chim(O+30,d+48,40,1); flat(O+8,d,54,46,13); shed(O+76,d,44,48,10); saw(O+134,d,54,46,10,3)
d=R4[2]; saw(O+8,d,72,48,11,4); lorry(O+94,d+8,.5,1); lorry(O+94,d+30,.5,1); shed(O+134,d,48,48,11)
d=R4[3]; flat(O+8,d,46,46,13); 
for i in range(6): man(O+64+i*8,d+26,**({'bag':1} if i%3==1 else {}))
box(O+116,d+24,14,10,9); win(O+118.5,d+24,9,4,3)
lorry(O+62,d+4,.5,1)
saw(O+144,d,46,44,10,3)
# 찻길의 차
for u,f in((40,1),): lorry(u,D1+8,.42,f)
for d,f in((dB+40,1),(dB+150,1),(dB+232,1)): car(*q(w['sf']+3,d),.36)
# ---- 집 대출과 그 밖의 개인 대출
def home(u,d,wd=20,dp=17,h=8): shed(u,d,wd,dp,h,5)
for d,us in((64,(8,38,70)),(18,(10,44))):
    for u in us:
        m=u+10; pol('k',(u+20,d),(u+20,d+20),(u+20,d+20,8),(u+20,d,8)); pol('k',(u-1,d,8),(m,d,15),(m,d+20,15),(u-1,d+20,8)); pol('k',(u+21,d,8),(m,d,15),(m,d+20,15),(u+21,d+20,8)); pol('k',(u,d),(u+20,d),(u+20,d,8),(m,d,15),(u,d,8)); win(u+3,d,5,4,3); win(u+12,d,4.6,6.4,0)
tree(*q(82,24),17); tree(*q(70,30),15); man(36,24)
U=w['hm']+6
box(U+10,56,30,24,24); [win(U+13+i*9,56,5,4,3+j*7) for i in range(3) for j in range(3)]
box(U+48,56,28,24,17); [win(U+51+i*8.4,56,5,4,3+j*7) for i in range(3) for j in range(2)]
car(*q(U+10,16),.5); man(U+42,20,arm='phone'); man(U+54,20,bag=1); tree(*q(U+70,18),17)
# ---- 은행: 땅 밑 관이 올라오는 곳
B0=w['hm']+w['pr']+24; bw=uR-B0-10
box(B0,34,bw,40,33); 
for j in range(1):
    for i in range(int((bw-4)//14)): win(B0+6+i*14,34,9,8,22)
n=8
for i in range(n): 
    u=B0+8+i*(bw-16)/(n-1); a,b=q(u,34); R(a-1.7,b-16,3.4,16,'k')
pol('k',(B0-3,31,16),(B0+bw+3,31,16),(B0+bw+3,31,19.4),(B0-3,31,19.4)); 
xa,ya=q(B0+bw/2,34); R(xa-9,ya-13,18,13,'k'); ln(xa,ya-13,xa,ya)
box(B0+20,50,24,16,46.5) if 0 else None
a,b=q(B0+30,52,33); R(a,b-9,26,9,'k'); [ln(a+4+i*4,b-7,a+4+i*4,b-2,'t') for i in range(5)]; a,b=q(B0+bw-50,52,33); C(a,b-6,5,'k'); C(a,b-6,1.6,'t'); R(a-7,b-12,14,12,'l')
for u,kw in((B0+14,{}),(B0+30,dict(bag=1)),(B0+bw/2-14,dict(arm='fwd')),(B0+bw-46,dict(bag=1,f=-1)),(B0+bw-22,{})): stand(*q(u,12),14,**kw)
# ---- 땅 밑: 관 세 개
ln(0,Y0,q(uR+4,0)[0],Y0,'b'); L(f'M{q(uR+4,0)[0]:.1f} {Y0}V{H-1}','b')
KP=.135; y=Y0+9; h0={k:v*KP for k,v in F.items()}; assert abs(h0['bd']/h0['dp']-F['bd']/F['dp'])<1e-9
xe=q(B0+66,0)[0]
order=['br','dp','bd']; top=y; ups=[]
for k in order:
    t=h0[k]; c='k a' if k=='bd' else 'k'; g='a' if k=='bd' else 't'; r=5
    L(f'M0 {top:.1f}H{xe-r:.1f}Q{xe:.1f} {top:.1f} {xe:.1f} {top-r:.1f}V{Y0}H{xe+t:.1f}V{top+t-r:.1f}Q{xe+t:.1f} {top+t:.1f} {xe+t-r-(t>8)*4:.1f} {top+t:.1f}H0',c)
    ups.append((xe,t,c)); 
    x=22
    while x<xe-20: R(x,top-1.4,4,t+2.8,c); x+=80
    R(xe-1.6,Y0+1.5,t+3.2,3.6,c)
    if k!='br':
        x=44
        while x<xe-34:
            C(x,top+t/2,min(4.6,t/2-2.4),g); 
            if k=='bd': C(x,top+t/2,2.6,g); C(x+12,top+t/2-6,4.6,g); C(x+12,top+t/2-6,2.6,g); C(x+13,top+t/2+6,4.6,g); C(x+13,top+t/2+6,2.6,g)
            x+=(40 if k=='dp' else 40)
    xe+=t+13; top+=t+6
assert top<H,top
x=xe+6
while x<q(uR+4,0)[0]-8: ln(x,Y0+3,x-5,Y0+8,'t'); x+=15.6
sid=lambda k:0
save('024110',(W,H),'기업은행. 비스듬히 내려다본 공단에서 땅의 넓이가 대출 잔액이고 땅 밑 관으로 돈이 들어와요.',
 [(108,[['공장과 기계 사는 돈','143조 4,291억',0]]),(132,[['월급과 재료값 대출','137조 285억',0]]),(218,[['집 대출','23조 4,083억',0]]),(242,[['그 밖의 개인 대출','20조 822억',0]]),(290,[['빌린 돈','32조 4,526억',0]]),(313,[['예금','122조 8,937억',0]]),(336,[['중소기업금융채권 등','195조 8,111억',1]])],
 '땅의 넓이가 2026년 9월 말 대출 잔액이에요. 왼쪽 위가 공장과 기계, 오른쪽 위가 월급과 재료값이에요. 땅 밑 관의 굵기는 1~9월에 구한 원화의 평균 잔액이고, 파란 관이 채권이에요.',
 ['2026년 3분기 분기보고서','https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261202000104'])
