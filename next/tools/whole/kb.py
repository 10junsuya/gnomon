# KB금융: 건물 단면. 방 넓이 = 2026년 1~9월 순이익 (같은 자). 손실은 땅 밑.
import math
o=[]
def L(d,c='l'): o.append(f'<path class="{c}" d="{d}"/>')
def ln(x,y,x2,y2,c='l'): L(f'M{x:.1f} {y:.1f}L{x2:.1f} {y2:.1f}',c)
def R(x,y,w,h,c='l',r=0): o.append(f'<rect class="{c}" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}"'+(f' rx="{r}"' if r else '')+'/>')
def C(x,y,r,c='l'): o.append(f'<circle class="{c}" cx="{x:.1f}" cy="{y:.1f}" r="{r}"/>')
def stand(x,y,h=26,f=1,arm='down',bag=0):
    k=h/26; C(x,y-h+3*k,2.9*k,'p')
    L(f'M{x-3.4*k:.1f} {y-12*k:.1f}L{x-3.8*k:.1f} {y-17.5*k:.1f}Q{x-3.6*k:.1f} {y-19.6*k:.1f} {x:.1f} {y-19.6*k:.1f}Q{x+3.6*k:.1f} {y-19.6*k:.1f} {x+3.8*k:.1f} {y-17.5*k:.1f}L{x+3.4*k:.1f} {y-12*k:.1f}Z','p')
    L(f'M{x-3*k:.1f} {y-12*k:.1f}L{x-2.8*k:.1f} {y:.1f}H{x-.5*k:.1f}L{x:.1f} {y-9*k:.1f}L{x+.8*k:.1f} {y:.1f}H{x+3*k:.1f}L{x+3*k:.1f} {y-12*k:.1f}','p')
    if arm=='fwd': L(f'M{x+1*f*k:.1f} {y-17.5*k:.1f}L{x+4*f*k:.1f} {y-13.5*k:.1f}L{x+8.5*f*k:.1f} {y-15*k:.1f}')
    else: L(f'M{x+3.8*k:.1f} {y-17.5*k:.1f}L{x+5*k:.1f} {y-11*k:.1f}M{x-3.8*k:.1f} {y-17.5*k:.1f}L{x-5*k:.1f} {y-11*k:.1f}')
    if bag: R(x+3.4*k,y-11*k,5*k,4.6*k,'p'); L(f'M{x+4.6*k:.1f} {y-11*k:.1f}v{-1.6*k:.1f}h{2.6*k:.1f}v{1.6*k:.1f}')
def sit(x,y,h=26,f=1):  # f=1 오른쪽을 봄. y 바닥
    k=h/26; L(f'M{x-5*f*k:.1f} {y-17*k:.1f}L{x-4.4*f*k:.1f} {y-7.6*k:.1f}H{x+3*f*k:.1f}M{x-.6*f*k:.1f} {y-7.6*k:.1f}V{y-1.5*k:.1f}M{x-4*f*k:.1f} {y-.3*k:.1f}H{x+3*f*k:.1f}','t')
    C(x-.4*f*k,y-20.6*k,2.8*k,'p')
    L(f'M{x-3.4*f*k:.1f} {y-8.2*k:.1f}L{x-3.2*f*k:.1f} {y-15*k:.1f}Q{x-2.8*f*k:.1f} {y-17.2*k:.1f} {x:.1f} {y-17*k:.1f}Q{x+2.2*f*k:.1f} {y-16.6*k:.1f} {x+2.2*f*k:.1f} {y-14.5*k:.1f}L{x+2.4*f*k:.1f} {y-10.6*k:.1f}L{x+6.4*f*k:.1f} {y-10.4*k:.1f}L{x+6.6*f*k:.1f} {y-.4*k:.1f}H{x+9*f*k:.1f}M{x-3.4*f*k:.1f} {y-8.2*k:.1f}H{x+4.2*f*k:.1f}V{y:.1f}H{x+6.6*f*k:.1f}','p')
    L(f'M{x+.4*f*k:.1f} {y-15.2*k:.1f}L{x+4*f*k:.1f} {y-12.2*k:.1f}L{x+9*f*k:.1f} {y-13*k:.1f}')
def desk(x,y,w=26,h=11.5):
    R(x,y-h,w,1.6,'k'); ln(x+1.5,y-h+1.6,x+1.5,y); ln(x+w-1.5,y-h+1.6,x+w-1.5,y); R(x+w-9,y-h+1.6,6.4,h-3.4,'t'); ln(x+w-9,y-h+5,x+w-2.6,y-h+5,'t')
def mon(x,y,w=9,h=6.5,c='l',g=0):
    R(x,y-h-2,w,h,'k '+c); ln(x+w/2,y-2,x+w/2,y,c); ln(x+w/2-2,y,x+w/2+2,y,c)
    if g: L(f'M{x+1.2:.1f} {y-4:.1f}l{w*.2:.1f} -1.6l{w*.2:.1f} 1l{w*.2:.1f} -2l{w*.2:.1f} .6',c)
def lamp(x,y): ln(x,y,x,y+5,'t'); L(f'M{x-6} {y+5}h12M{x-5} {y+6.6}h10','t')
def plant(x,y,k=1):
    L(f'M{x-3*k:.1f} {y-6*k:.1f}h{6*k:.1f}l{-1*k:.1f} {6*k:.1f}h{-4*k:.1f}z','k')
    for a in(-60,-32,-8,18,44,66):
        t=math.radians(a); L(f'M{x:.1f} {y-6*k:.1f}q{math.sin(t)*3*k:.1f} {-math.cos(t)*8*k:.1f} {math.sin(t)*10*k:.1f} {-math.cos(t)*12*k:.1f}','t')
def car(x,y,k=1,dent=0):
    L(f'M{x:.1f} {y-3*k:.1f}q0 {-5*k:.1f} {5*k:.1f} {-5.6*k:.1f}l{5*k:.1f} {-5.4*k:.1f}q1 -1 {3*k:.1f} {-1*k:.1f}h{11*k:.1f}q{2*k:.1f} 0 {3.4*k:.1f} {1.4*k:.1f}l{5*k:.1f} {5*k:.1f}q{7*k:.1f} {.8*k:.1f} {7*k:.1f} {4*k:.1f}v{2.6*k:.1f}q0 {1*k:.1f} {-1.4*k:.1f} {1*k:.1f}h{-36.6*k:.1f}q{-1.4*k:.1f} 0 {-1.4*k:.1f} {-2*k:.1f}z','k')
    L(f'M{x+7.4*k:.1f} {y-8.8*k:.1f}l{3.8*k:.1f} {-4*k:.1f}h{6*k:.1f}v{4*k:.1f}zM{x+18.6*k:.1f} {y-8.8*k:.1f}v{-4*k:.1f}h{5.6*k:.1f}l{4.4*k:.1f} {4*k:.1f}zM{x+18*k:.1f} {y-8*k:.1f}v{6*k:.1f}M{x+20*k:.1f} {y-6.6*k:.1f}h{2.4*k:.1f}M{x+1*k:.1f} {y-5.6*k:.1f}h{2.6*k:.1f}M{x+35.6*k:.1f} {y-6*k:.1f}h{2.6*k:.1f}','t')
    for cx in(8.6,31): C(x+cx*k,y-3*k,3.5*k,'k'); C(x+cx*k,y-3*k,1.6*k,'t')
    if dent: L(f'M{x+34*k:.1f} {y-9*k:.1f}l{2*k:.1f} {2.4*k:.1f}l{1*k:.1f} {-1.6*k:.1f}l{1.4*k:.1f} {3*k:.1f}l{1.6*k:.1f} {-1*k:.1f}')
W=500; X0=14; S=500*170/37599
fl=lambda v:v*S/W
hB,h2,h3=170,fl(7353+6811),fl(3317+2028+1540+1053); G=330
yB=G-hB; y2=yB-h2-3; y3=y2-h3-3   # 층판 3
w2=[W*v/14164 for v in(7353,6811)]; w3=[W*v/7938 for v in(3317,2028,1540,1053)]; wT=1499*S/h3
# 겉
R(X0-3,y3-3,W+6,G-y3+3,'b'); R(X0-3,yB-3,W+6,3,'f'); R(X0-3,y2-3,W+6,3,'f'); R(X0-3,y3-6,W+6,4,'f')
ln(0,G,X0-3,G,'b'); ln(X0+W+3,G,W+2*X0,G,'b')
R(X0+300,y3-15,38,9,'k'); [ln(X0+303+i*4,y3-13,X0+303+i*4,y3-8,'t') for i in range(9)]; C(X0+362,y3-11,4.6,'k'); C(X0+362,y3-11,1.4,'t'); R(X0+355,y3-16,14,10,'l')
ln(X0+60,y3-6,X0+60,y3-24); ln(X0+56,y3-20,X0+64,y3-20,'t'); ln(X0+57.5,y3-16,X0+62.5,y3-16,'t')
# ---- 은행: 위는 사무실, 아래는 영업점
ym=G-84; R(X0-3,ym-3,W+6,3,"f2")
# 영업점 바닥 G
for x in(40,110,180,250,320): lamp(X0+x,ym)
# 자동화기기
for i in range(4):
    x=X0+8+i*17; R(x,G-34,14,34,'k'); R(x+2.4,G-30,9.2,6.4,'l'); L(f'M{x+2} {G-20}h10l1.4 3h-12.8z','t'); R(x+4,G-14,6,2,'t'); ln(x+4,G-9,x+10,G-9,'t')
R(X0+6,G-41,69,6,'k'); stand(X0+31,G,28,1); 
ln(X0+82,ym,X0+82,G,'t'); R(X0+82,G-46,1.6,46,'k')
# 창구 다섯
for i in range(5):
    x=X0+128+i*41; R(x,G-17,34,17,'k'); R(x-1.5,G-19,37,2.4,'k'); L(f'M{x+4} {G-14}v11M{x+17} {G-14}v11M{x+30} {G-14}v11','t')
    C(x+13,G-32,2.8,'p'); L(f'M{x+8.6} {G-19}v-6q0 -3.6 4.4 -3.6q4.4 0 4.4 3.6v6','p'); mon(x+20,G-19,10,7)
    R(x+9,ym+15,14,7.4,'k'); L(f'M{x+12} {ym+18.8}h8','t'); ln(x+12,ym,x+12,ym+15,'t'); ln(x+20,ym,x+20,ym+15,'t')
    ln(x+35.5,G-19,x+35.5,G-33,'t')
for x,b in((95,0),(112,1)): stand(X0+x,G,27,1,'down',b)
# 상담 자리
x=X0+346; sit(x,G,27,1); desk(x+9,G,26,12); mon(x+25,G-12,8,6); sit(x+45,G,27,-1); plant(X0+410,G,1.3)
# 금고
x=X0+426; R(x,G-62,70,62,'k'); C(x+35,G-31,24); C(x+35,G-31,20.5,'t'); C(x+35,G-31,8); C(x+35,G-31,2.4,'t')
for a in range(0,360,45):
    t=math.radians(a); ln(x+35+8*math.cos(t),G-31+8*math.sin(t),x+35+15*math.cos(t),G-31+15*math.sin(t)); C(x+35+17.4*math.cos(t),G-31+17.4*math.sin(t),1.4,'t')
R(x+4,G-48,5.4,9,'t'); R(x+4,G-23,5.4,9,'t'); 
for yy in(-68,): R(x-1,G+yy,72,6,'k')
# 위 사무실: 기업대출과 심사
yo=ym-3
for x in(30,100,170,240,310,380,450): lamp(X0+x,yB)
for i in range(6):
    x=X0+14+i*52; sit(x,yo,26,1); desk(x+7,yo,27,11.5); mon(x+14,yo-11.5,10,7.4); R(x+27,yo-15,5,3.4,'t')
R(X0+6,yB+14,0.01,.01,'t')
for i in range(5): # 창
    x=X0+20+i*56; R(x,yB+13,40,22,'t'); ln(x+20,yB+13,x+20,yB+35,'t'); ln(x,yB+24,x+40,yB+24,'t')
ln(X0+326,yB,X0+326,yo,'t'); R(X0+325,yB,2.4,yo-yB,'k')
# 회의
x=X0+346; sit(x,yo,26,1); sit(x+16,yo,26,1); R(x+24,yo-12,54,2,'k'); ln(x+36,yo-10,x+33,yo); ln(x+66,yo-10,x+69,yo); sit(x+86,yo,26,-1); sit(x+102,yo,26,-1)
R(x+26,yB+12,50,28,'k'); L(f'M{x+32} {yB+35}v-6h5v6M{x+41} {yB+35}v-10h5v10M{x+50} {yB+35}v-13h5v13M{x+59} {yB+35}v-17h5v17M{x+29} {yB+35}h42')
for i in range(3): R(X0+468,yo-14-i*14,25,14,'k'); L(f'M{X0+472} {yo-3-i*14}v-8M{X0+475} {yo-3-i*14}v-8M{X0+478.5} {yo-3-i*14}v-8M{X0+482} {yo-3-i*14}v-8M{X0+486} {yo-3-i*14}l2 -8','t')
# ---- 2층: 증권 | 손해보험
y=yB-3; x0=X0; w=w2[0]
R(x0+w-1,y2,2,h2,'f')
R(x0+18,y2+6,w-36,15,'k a'); 
import random; random.seed(4)
L('M'+' L'.join(f'{x0+22+i*7.2:.1f} {y2+17-i*.22+random.uniform(-2.6,2.2):.1f}' for i in range(int((w-44)/7.2)+1)),'a')
for i in range(5):
    x=x0+16+i*49; sit(x,y,25,1); desk(x+7,y,30,11.5)
    for a in(0,1,2): mon(x+10+a*8.6,y-11.5,8,5.6,'a',1)
    for a in(0,1,2): R(x+10+a*8.6,y-26.6,8,5.6,'k a'); 

x0=X0+w2[0]+3
car(x0+20,y-13,1.5,1); R(x0+16,y-13,66,2,'k'); L(f'M{x0+30} {y-11}l36 11M{x0+66} {y-11}l-36 11M{x0+24} {y}h50'); stand(x0+94,y,26,-1,'fwd'); R(x0+80,y-18,5,6.6,'p')
ln(x0+110,y2,x0+110,y,'t'); L(f'M{x0+6} {y2+10}h96M{x0+6} {y2+14}h96','t')
for i in range(3):
    x=x0+124+i*37; sit(x,y,25,1); desk(x+7,y,20,11.5); mon(x+13,y-11.5,9,6.6); L(f'M{x-3.4} {y-20.4}a3.4 3.4 0 0 1 6 0','l')
R(x0+122,y2+7,100,14,'t'); [ln(x0+122+i*25,y2+7,x0+122+i*25,y2+21,'t') for i in(1,2,3)]
# ---- 3층: 카드 | 캐피탈 | 라이프 | 운용
y=y2-3; xs=[X0]; 
for v in w3: xs.append(xs[-1]+v)
for v in xs[1:-1]: R(v-1,y3,2,h3,'f')
a=xs[0]  # 카드: 찍어 내는 줄과 단말기
R(a+6,y-13,96,3,'k'); [C(a+11+i*10.7,y-8,2,'t') for i in range(9)]; L(f'M{a+12} {y-6}v6M{a+96} {y-6}v6')
for i in range(6):
    x=a+12+i*15; L(f'M{x} {y-14}l3 -7h10l-3 7z','k'); L(f'M{x+3.4} {y-18.6}h9.4','t')
R(a+38,y-31,18,12,'k'); ln(a+47,y-19,a+47,y-15); stand(a+112,y,23,-1,'fwd')
for i in range(2):
    x=a+132+i*36; sit(x,y,23,1); desk(x+6,y,20,10.5); L(f'M{x+12} {y-10.5}l1.4 -7h6l1.6 7z','k'); R(x+14.4,y-16,4,2.4,'t')
a=xs[1]; car(a+8,y,1.12); car(a+58,y,1.12); stand(a+112,y,23,-1,'fwd'); L(f'M{a+8} {y3+7}h90M{a+8} {y3+10}h90','t')
a=xs[2]  # 요양원
R(a+10,y-10,44,4,'k',1.5); L(f'M{a+10} {y-16}v16M{a+54} {y-13}v13M{a+12} {y-3}h40M{a+34} {y-10}v-5M{a+48} {y-10}v-5M{a+32} {y-15}h18'); R(a+12,y-13,9,3,'p',1.4); C(a+17,y-15.4,2.6,'p'); L(f'M{a+20.6} {y-13}q14 -3.4 28 -.6v3','p')
ln(a+62,y,a+62,y-28,'t'); L(f'M{a+59} {y-28}h6M{a+59} {y-28}v3M{a+65} {y-28}v3','t'); R(a+57.6,y-25,3,5,'t'); stand(a+78,y,23,-1,'fwd')
a=xs[3]; sit(a+14,y,23,1); desk(a+20,y,22,10.5); mon(a+24,y-10.5,12,8,'l',1); stand(a+54,y,23,-1,'fwd')
# ---- 지하: 부동산신탁
a=X0+W-wT; R(a-3,G,wT+6,h3+3,'b'); y=G+h3
L(f'M{a+10} {y}v-22h17v22M{a+10} {y-7.4}h17M{a+10} {y-14.7}h17M{a+15.6} {y}v-22M{a+21.4} {y}v-22'); L(f'M{a+33} {y}v-30M{a+36} {y}v-30M{a+33} {y-4}l3 -4l-3 -4l3 -4l-3 -4l3 -4M{a+8} {y-29}h42M{a+13} {y-29}v5','t')
sit(a+58,y,23,1); desk(a+64,y,22,10.5); mon(a+69,y-10.5,9,6.4)
for i in range(26):
    x=4+i*15.6
    if x<a-14: ln(x,G+2,x-5,G+7,'t')
Hh=int(G+h3+10)
css='.f0{}.figkb *{fill:none;stroke:#1b2330;stroke-width:.8;stroke-linecap:round;stroke-linejoin:round}.figkb .t{stroke-width:.45;stroke:#5b6675}.figkb .k,.figkb .p{fill:#fff}.figkb .b{stroke-width:1.3}.figkb .f{fill:#1b2330;stroke:none}.figkb .f2{fill:#1b2330;stroke:none;opacity:.55}.figkb .a{stroke:#0b5fd0}'
svg=f'<svg class="figw" viewBox="0 0 {W+2*X0} {Hh}" role="img" aria-label="KB금융 건물 단면. 방의 넓이가 1~9월 순이익이에요.">'+''.join(o)+'</svg>'
svg=svg.replace('<rect class="b"','<rect class="b k"')
rows=[(y3+h3/2,[('카드','3,317억'),('캐피탈','2,028억'),('생명보험','1,540억'),('자산운용','1,053억')]),(y2+h2/2,[('증권','7,353억'),('손해보험','6,811억')]),(yB+hB/2,[('국민은행','3조 7,599억')]),(G+h3/2,[('부동산신탁','−1,499억')])]
import json,os
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../public/whole/105560.js')
rows=[[round(t/Hh*100,2),[[n,v,1 if n=='증권' else 0] for n,v in r]] for t,r in rows]
open(P,'w').write('(window.PROWHOLE=window.PROWHOLE||{})["105560"]='+json.dumps({'svg':svg,'rows':rows,'note':'방의 넓이가 2026년 1~9월 순이익이에요. 땅 밑은 손실이에요. 증권은 1년 전보다 48% 늘었어요.','src':['2026년 3분기 보고서','https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261116002225']},ensure_ascii=False)+';\n')
