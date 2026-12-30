# SK: 반도체 공장 천장 레일. 매달린 상자 하나 = 2026년 1~9월 본사 장부에 적은 배당이나 이름값 100억 원. 상자 밑에 그 돈을 보낸 곳
from parts import *
W,H=560,356; FL=322; X0=27.5; PX=15.3; RY=[40,84,128]
S=[('ov',1746),('skc',1178),('skt',1090),('sq',658),('sil',513),('net',262),('reit',187),('name',3592)]
assert sum(v for k,v in S[:-1])==5634
n={k:round(v/100) for k,v in S}; assert [n[k] for k,_ in S]==[17,12,11,7,5,3,2,36]
cols={k:-(-n[k]//3) for k in n}; assert sum(cols.values())==33
# ---- 천장: 바람 구멍과 등
R(-2,2,564,12,'k'); [ln(4+i*8,2,4+i*8,14,'t') for i in range(70)]; ln(0,14,W,14,'b')
[(R(36+i*90,14,40,3.4,'k')) for i in range(6)]
# ---- 레일: 위에서 아래로 이어짐
def rail(y):
    ln(X0-2,y-2,W-X0+2,y-2,'b'); ln(X0-2,y+2,W-X0+2,y+2)
for y in RY: rail(y)
for i in range(12): x=34+i*44.6; L(f'M{x-3} 14V{RY[0]-2}M{x+3} 14V{RY[0]-2}','t')
def loop(x,a,b,f):
    for q,c in((2,'b'),(-2,'l')):
        r=(b-a)/2+q; o.append(f'<path class="{c}" d="M{x} {a-q}A{r} {r} 0 0 {1 if f>0 else 0} {x} {b+q}"/>')
loop(W-X0+2,RY[0],RY[1],1); loop(X0-2,RY[1],RY[2],-1)
def foup(x,y,c='',empty=0):
    if empty:
        L(f'M{x-3} {y+2}V{y+7}h6V{y+2}','t'); R(x-6,y+8,12,14,'k t',1); return
    R(x-4,y+2,8,3,'k'+c); L(f'M{x-3} {y+5}v4M{x+3} {y+5}v4','l'+c); R(x-2.6,y+7,5.2,2,'k'+c); R(x-6,y+9,12,14,'k'+c,1); [ln(x-3.6,y+12.4+j*2.6,x+3.6,y+12.4+j*2.6,'t'+c) for j in range(4)]
edge=[X0]; cnt=0
for k,v in S:
    m=0
    for i in range(cols[k]):
        for j in range(3):
            if m<n[k]: foup(edge[-1]+PX*(i+.5),RY[j],' a' if k=='sq' else '',k=='skc'); m+=1; cnt+=1
    edge.append(edge[-1]+PX*cols[k])
assert cnt==93
E_={k:(edge[i],edge[i+1]) for i,(k,_) in enumerate(S)}
# ---- 바닥: 구멍 뚫린 판
ln(0,FL,W,FL,'b'); R(-2,FL,564,9,'k'); [ln(6+i*28,FL,6+i*28,FL+9) for i in range(20)]; [[C(11.6+i*28+j*5.6,FL+4.6,1,'t') for j in range(4)] for i in range(20)]
for i in range(20): L(f'M{6+i*28} {FL+9}V{H-6}M{2+i*28} {H-6}h8','l')
ln(0,H-4,W,H-4,'b')
def suit(x,y,h=27,f=1,arm='down'):  # 방진복
    stand(x,y,h,f,arm); k=h/26; C(x,y-23*k,3.5*k,'p'); L(f'M{x-.6*f*k:.1f} {y-24.4*k:.1f}h{3.6*f*k:.1f}v{2.4*k:.1f}h{-3.6*f*k:.1f}z','k'); L(f'M{x-3.4*k:.1f} {y-20*k:.1f}h{6.8*k:.1f}M{x:.1f} {y-19*k:.1f}v{7*k:.1f}','t')
# 받침 표시: 상자 무리마다 아래로 내리는 문
def port(k,c=''):
    a,b=E_[k]; m=(a+b)/2; R(a+3,166,b-a-6,5,'k'+c); return a,b,m
T=171
# 해외 투자 회사: 지구본과 상담
a,b,m=port('ov'); L(f'M{a+7} {T}V{FL}M{b-7} {T}V{FL}','l')
C(m,222,27,'k'); 
for r_ in(9,19): o.append(f'<ellipse class="t" cx="{m:.1f}" cy="222" rx="{r_}" ry="27"/>')
L(f'M{m:.1f} 195V249M{m-27:.1f} 222h54M{m-23.4:.1f} 208.6h46.8M{m-23.4:.1f} 235.4h46.8','t'); L(f'M{m-19:.1f} 212l7 -6l8 1l3 5l-6 4l-2 6l-5 -2zM{m+4:.1f} 214l9 -5l8 6l-2 8l-7 3l-3 9l-5 -3l1 -9z','l')
L(f'M{m-8:.1f} 193A33 33 0 0 1 {m-6:.1f} 254M{m:.1f} 249V{260}','l'); R(m-14,260,28,4,'k'); R(m-30,264,60,4,'k'); L(f'M{m-26:.1f} 268V276M{m+26:.1f} 268V276','l'); R(m-36,276,72,3.4,'k')
L(f'M{m-32:.1f} 279.4V{FL}M{m+32:.1f} 279.4V{FL}','l')
sit(m-16,FL,27,1); R(m-6,FL-13,14,2,'k'); ln(m+1,FL-11,m+1,FL); sit(m+18,FL,27,-1)
# SKC: 빈 선반
a,b,m=port('skc'); R(a+6,184,b-a-12,FL-184,'k'); cw=(b-a-12)/3
for j in range(4): ln(a+6,184+27*(j+1),b-6,184+27*(j+1))
for i in(1,2): ln(a+6+cw*i,184,a+6+cw*i,292,'l')
[[ln(a+9+cw*i,184+27*(j+1)-3,a+3+cw*(i+1),184+27*(j+1)-3,'t') for i in range(3)] for j in range(4)]
suit(m+2,FL,27,-1,'phone')
# SK텔레콤: 기지국
a,b,m=port('skt'); L(f'M{m-13} {FL}L{m-3} 186M{m+13} {FL}L{m+3} 186','l'); y=FL; 
q=[FL,298,276,256,238,222,208,196]
w_=lambda y: 3+10*(y-186)/(FL-186)
for y1,y2 in zip(q,q[1:]): L(f'M{m-w_(y1):.1f} {y1}L{m+w_(y2):.1f} {y2}M{m+w_(y1):.1f} {y1}L{m-w_(y2):.1f} {y2}M{m-w_(y2):.1f} {y2}H{m+w_(y2):.1f}','t')
R(m-12,190,24,2.6,'k'); [R(m+x-2.6,180,5.2,20,'k',1) for x in(-14,0,14)]; [L(f'M{m+f*(20+i*4):.1f} {184-i*2}q{f*(3+i)} {6+i*2} 0 {12+i*4}','t') for f in(1,-1) for i in(0,1)]
R(m+10,FL-20,16,20,'k'); [ln(m+13,FL-16+i*3.4,m+23,FL-16+i*3.4,'t') for i in range(4)]; suit(m-19,FL,27,1,'phone')
# SK스퀘어: 하이닉스를 쥔 회사. 반도체 원판 (파랑)
a,b,m=port('sq',' a'); r=19.5; C(m,212,r,'k a'); C(m,212,r-2.4,'t a')
for i in range(-3,4):
    h_=math.sqrt((r-2.4)**2-(i*5)**2); L(f'M{m+i*5:.1f} {212-h_:.1f}V{212+h_:.1f}M{m-h_:.1f} {212+i*5}H{m+h_:.1f}','t a')
L(f'M{m-r-2:.1f} 206v12M{m+r+2:.1f} 206v12M{m-14:.1f} 236h28M{m:.1f} 231.5V236','l a'); R(m-18,236,36,10,'k a'); 
R(m-20,256,40,16,'k a',1); [R(m-17+i*9,259,7,8,'l a') for i in range(4)]; [ln(m-17+i*3.4,269,m-17+i*3.4,272,'t a') for i in range(11)]; L(f'M{m-13:.1f} 246v10M{m+13:.1f} 246v10','l a')
R(m-21,286,42,4,'k a'); L(f'M{m-17:.1f} 290V{FL}M{m+17:.1f} 290V{FL}M{m-11:.1f} 272v14M{m+11:.1f} 272v14','l a')
stand(m,FL,24,1,'up',0,'a')
# SK실트론: 실리콘 기둥을 뽑는 화로
a,b,m=port('sil'); ln(m,T,m,196); L(f'M{m-2} 196h4l5 9V244q-7 4 -14 0V205z','k'); L(f'M{m-7} 205h14M{m-3.4} 206v36M{m+3.4} 206v36','t'); R(m-13,248,26,FL-248,'k',2); L(f'M{m-13} 258h26M{m-9} 248v-6M{m+9} 248v-6','l'); C(m,276,6.4,'l'); C(m,276,3.4,'t'); [R(m-9,296+i*7,18,4,'t') for i in range(3)]
# 네트웍스와 리츠: 사무실 건물
a=E_['net'][0]; b=E_['reit'][1]; m=(a+b)/2; R(a+2,166,b-a-4,5,'k'); R(a+3,196,b-a-6,FL-196,'k'); R(m-6,189,12,7,'k'); [[R(a+6+i*7.2,201+j*11,5,7,'t') for i in range(3)] for j in range(9)]; R(m-5,FL-14,10,14,'k'); ln(m,FL-14,m,FL)
# 이름값: 이름을 쓰는 회사들. SK이노베이션 공장, SK AX 운영실
a,b=E_['name']; R(a+3,166,b-a-6,5,'k')
x=a+10; R(x,190,13,FL-190,'k',5); [ln(x,202+i*12,x+13,202+i*12,'t') for i in range(9)]; L(f'M{x+13} 200h8V{FL-34}M{x+13} 236h14V{FL-34}M{x+13} 270h20V{FL-34}','l')
L(f'M{x-3} 226h19M{x-3} 262h19','l')
cx=x+55; P([(cx-1,FL-10),(cx+2,204),(cx+8,204),(cx+11,FL-10)],'k',1); L(f'M{cx+5} 204q-6 -6 0 -12q5 -5 2 -10q8 7 4 15q-2 5 -6 7z','k')
for i in range(2): q=x+16+i*27; R(q,FL-34,24,34,'k'); L(f'M{q} {FL-34}q12 -9 24 0','k'); ln(q,FL-22,q+24,FL-22,'t'); ln(q,FL-11,q+24,FL-11,'t')
suit(x+76,FL,27,-1,'phone')
sx=a+100; R(sx,182,92,84,'k b'); R(sx+4,186,54,42,'t'); curve(sx+7,192,48,32,9,3,'l'); R(sx+4,232,26,30,'t'); [ln(sx+8+i*4.4,258,sx+8+i*4.4,250-(i*5)%12,'l') for i in range(5)]; R(sx+32,232,26,30,'t'); [ln(sx+35,237+i*5,sx+(54,49,52,46,50)[i],237+i*5,'t') for i in range(5)]
[[R(sx+62+i*9,187+j*8.6,7,6,'l' if (i+j)%4==0 else 't') for i in range(3)] for j in range(9)]
for x in(sx+8,sx+84): ln(x,266,x,FL,'t')
for i in range(3): q=sx+14+i*30; sit(q,FL,27,1); desk(q+7,FL,18,11.5) if i<2 else desk(q+7,FL,15,11.5); mon(q+10,FL-11.5,10,7.4,'l',1)
save('034730',(W,H),'SK. 반도체 공장 천장 레일에 상자가 매달려 있고, 그 밑에 통신 기지국과 실리콘 화로, 정유 공장, 운영실이 있어요.',
 [(38,[['이름값','3,592억',0]]),(98,[['해외 투자 회사','1,746억',0],['SKC','1,178억',0],['텔레콤','1,090억',0],['실트론','513억',0],['네트웍스','262억',0],['리츠','187억',0]]),(158,[['SK스퀘어','658억',1]]),(236,[['이노베이션 배당','0원',0]]),(263,[['SK AX 이익','1,732억',0]])],
 '천장에 매달린 상자 하나가 2026년 1~9월 본사 장부에 적은 배당이나 이름값 약 100억 원이에요. 파란 상자는 SK하이닉스를 가진 SK스퀘어의 배당이에요. SKC 보고서에는 그 배당이 0원으로 적혀 있어서 빈 상자로 그렸어요.',
 ['2026년 3분기 분기보고서','https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261116001074'])
