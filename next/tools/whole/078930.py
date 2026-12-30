# GS: 주유소와 편의점, 그 땅 밑의 기름 탱크. 탱크 넓이 = 2026년 1~9월 이익 (같은 자). 큰 탱크는 GS칼텍스 순이익이고 파란 절반이 GS 몫
from parts import *
W,H=560,356; G=178; TOP=202; K=1.0; RR=10
V={'cal':37592,'gas':18821,'ret':2968,'trd':434}; TAX=12196
lossA=(4-math.pi)*RR*RR
def size(v,h,r=RR): return (v*K+(4-math.pi)*r*r)/h  # 모서리를 둥글린 만큼 더함
hh=136; w1=size(37592,hh); w2=size(18821,hh); w3=size(2968,62,6); w4=size(434,21,3)
x1=14; x2=x1+w1+16; x3=x2+w2+16
assert abs(w1*hh-lossA-V['cal']*K)<1e-6 and abs(w4*21-(4-math.pi)*9-V['trd']*K)<1e-6 and x3+w3+w4+10<556
# ---- 하늘과 먼 산: 바람개비, 굴뚝
L(f'M0 128Q50 92 104 112Q160 84 214 118Q262 98 316 124Q380 96 432 128Q500 104 560 132','t')
def mill(x,y,h):
    L(f'M{x-1} {y}L{x-.6} {y-h}M{x+1} {y}L{x+.6} {y-h}','t'); [L(f'M{x} {y-h}L{x+h*.42*math.sin(t):.1f} {y-h-h*.42*math.cos(t):.1f}','l') for t in(.4,2.5,4.6)]; C(x,y-h,1.4,'k')
for x,y,h in((40,100,42),(74,103,34),(112,110,40),(286,112,36)): mill(x,y,h)
cloud(160,34,.9); cloud(410,26,.8); cloud(8,30,.6)
# ---- 땅
ln(0,G,W,G,'b'); R(-2,G,564,8,'k'); [R(6+i*24,G+3,12,2.4,'t') for i in range(24)]
for x,y in((300,196),(470,194),(536,194),(474,284),(520,276),(496,296),(538,300),(472,310),(514,316),(490,330),(534,336),(474,346),(516,350)): L(f'M{x} {y}h9l3 4h7','t')
# ---- 호텔
hx=482; hw=66; R(hx,30,hw,G-30,'k'); R(hx+22,20,22,10,'k'); R(hx-3,28,hw+6,4,'f'); [[R(hx+5+i*9.6,39+j*12,7,7.4,'t') for i in range(6)] for j in range(9)]
R(hx-4,G-30,hw+8,5,'k'); [R(hx+6+i*19,G-21,15,21,'k') for i in range(3)]; ln(hx+32.6,G-21,hx+32.6,G); [L(f'M{x} {G-25}V{G}') for x in(hx-1,hx+hw+1)]
# ---- 편의점
sx,sw=312,152; R(sx,G-64,sw,64,'k'); R(sx-3,G-70,sw+6,15,'k'); [ln(sx-3,G-70+j*5,sx+sw+3,G-70+j*5,'t') for j in(1,2)]; R(sx+8,G-78,22,8,'k'); C(sx+19,G-74,2.8,'t')
R(sx+4,G-50,sw-8,50,'k'); ln(sx+104,G-50,sx+104,G); ln(sx+126,G-50,sx+126,G); R(sx+107,G-26,2,9,'l'); R(sx+121,G-26,2,9,'l')
for i in range(2):  # 진열대
    q=sx+10+i*33; R(q,G-40,28,40,'k')
    for j in range(4):
        ln(q,G-30+j*10,q+28,G-30+j*10); a=q+1.6; k=(i+j)%3
        while a<q+25: b_=(3.6,5,2.8)[k]; t=(6,5,7.4)[k]; R(a,G-30+j*10-t,b_,t,'t'); a+=b_+1
stand(sx+82,G,27,-1,'fwd')
R(sx+88,G-15,14,15,'k'); mon(sx+90,G-15,9,6)
stand(sx+115,G,28,1,'down',1); R(sx+130,G-36,13,36,'k'); [[C(sx+134+a*5,G-30+j*6,1.5,'t') for a in(0,1)] for j in range(3)]; R(sx+132,G-10,9,4,'t')
[ln(sx+20+i*30,G-50,sx+20+i*30,G-46,'t') for i in range(4)]
# ---- 주유소 지붕과 주유기
cx,cw=20,246; R(cx,G-88,cw,14,'k b'); ln(cx,G-83,cx+cw,G-83); ln(cx,G-79,cx+cw,G-79,'t'); [R(cx+14+i*37,G-74,16,2.6,'k') for i in range(6)]
def pump(x):
    R(x-13,G-4,26,4,'k'); R(x-8,G-36,16,32,'k'); R(x-6,G-33,12,8,'l'); [ln(x-4,G-31+i*2.4,x+3,G-31+i*2.4,'t') for i in range(3)]; ln(x-8,G-21,x+8,G-21,'t'); R(x-5,G-17,10,9,'t')
for x in(84,200): L(f'M{x-2.4} {G-74}V{G-36}M{x+2.4} {G-74}V{G-36}'); pump(x)
car(26,G,1.02); car(98,G,1.0); L(f'M76 {G-28}q-6 1 -6 7q0 5 -5 7','l'); L(f'M92 {G-28}q5 2 6 9q1 6 4 8','l'); 
stand(146,G,28,-1,'fwd'); stand(178,G,28,1); 
# 오토바이
C(217,G-5,5,'k'); C(217,G-5,2,'t'); C(240,G-5,5,'k'); C(240,G-5,2,'t'); L(f'M217 {G-5}L223 {G-13}H234L240 {G-5}M226 {G-13}l3 7h5M234 {G-13}l3 -8h-4M220 {G-14}h9','l'); R(212,G-24,12,9,'k'); L(f'M208 {G-28}q5 2 4 8','l'); stand(252,G,28,-1,'phone')
# 기름 넣는 관: 땅 위 뚜껑에서 탱크로
# ---- 탱크 1: GS칼텍스. 왼쪽 절반(파랑)이 GS, 오른쪽 절반이 셰브론 쪽
def tank(x,y,w,h,r=RR,c=''): R(x,y,w,h,'k b'+c,r)
for x in(84,200): R(x-1.6,G+8,3.2,TOP-G-8,'k'); R(x-5,TOP-5,10,5,'k')
tank(x1,TOP,w1,hh); mx=x1+w1/2; B=TOP+hh
o.append(f'<path class="k b a" d="M{mx:.1f} {TOP}H{x1+RR}Q{x1} {TOP} {x1} {TOP+RR}V{B-RR}Q{x1} {B} {x1+RR} {B}H{mx:.1f}Z"/>')
def refinery(x0,f,c,fl):  # f 거울
    q=lambda a:x0+a*f
    def r(a,y,w,h,cl,rr=0): R(min(q(a),q(a+w)),y,w,h,cl+c,rr)
    r(22,TOP+20,14,fl-TOP-20,'k',6); [ln(q(22),TOP+34+i*12,q(36),TOP+34+i*12,'t'+c) for i in range(6)]
    r(44,TOP+44,11,fl-TOP-44,'k',5); [ln(q(44),TOP+56+i*12,q(55),TOP+56+i*12,'t'+c) for i in range(4)]
    L(f'M{q(29)} {TOP+20}v-5H{q(49.5)}V{TOP+44}M{q(36)} {TOP+38}H{q(40)}V{fl-14}H{q(62)}M{q(55)} {TOP+62}H{q(70)}V{fl-34}','l'+c)
    L(f'M{q(19)} {TOP+52}H{q(39)}M{q(19)} {TOP+76}H{q(39)}M{q(41)} {TOP+80}H{q(58)}','l'+c)
    P([(q(77),fl-8),(q(79.4),TOP+30),(q(83.4),TOP+30),(q(86),fl-8)],'k'+c,1); L(f'M{q(81.4)} {TOP+30}q-5 -5 0 -10q3 -3 1 -7q7 6 3 12q-1 4 -4 5z','k'+c)
    for a in(62,90): r(a,fl-34,25,34,'k'); L(f'M{q(a)} {fl-34}Q{q(a+12.5)} {fl-44} {q(a+25)} {fl-34}','k'+c); ln(q(a),fl-22,q(a+25),fl-22,'t'+c); ln(q(a),fl-11,q(a+25),fl-11,'t'+c); L(f'M{q(a+18)} {fl-34}V{fl}M{q(a+22)} {fl-34}V{fl}','t'+c)
fl=B-22; ln(x1+1,fl,mx,fl,'l a'); refinery(x1+1,1,' a',fl)
for a in(12,127): stand(x1+a,fl,24,1 if a<50 else -1,'fwd' if a<50 else 'phone',0,'a')
wv=lambda x,y,w,c: L(f'M{x:.1f} {y}q{w/8:.1f} -2.6 {w/4:.1f} 0t{w/4:.1f} 0t{w/4:.1f} 0t{w/4:.1f} 0',c)
for i in range(3): wv(x1+10+i*43,fl+8,32,'t a'); wv(x1+22+i*38,fl+15,28,'t a')
# 셰브론 쪽: 원유를 싣고 온 배와 통
fl2=fl; ln(mx,fl,x1+w1-1,fl); mx+=8
P([(mx+12,fl-14),(mx+17,fl),(mx+100,fl),(mx+110,fl-18),(mx+98,fl-18),(mx+96,fl-14)],'k',1); R(mx+18,fl-34,16,20,'k'); R(mx+16,fl-37,20,3,'k'); [[R(mx+20.5+i*5,fl-31+j*7,3.4,3.6,'t') for i in range(3)] for j in range(2)]; R(mx+22,fl-46,6,9,'k')
L(f'M{mx+38:.1f} {fl-18}H{mx+94:.1f}M{mx+66:.1f} {fl-14}V{fl-34}M{mx+66:.1f} {fl-34}l12 -8M{mx+66:.1f} {fl-30}l-10 -8','l'); [R(mx+40+i*13,fl-20,8,6,'k') for i in(0,1,3)]; mx-=8
R(mx+14,TOP+16,w1/2-28,36,'l'); L(f'M{mx+14:.1f} {TOP+52}V{fl}M{x1+w1-14:.1f} {TOP+52}V{fl}','l'); [[(C(mx+22.6+i*13.2,TOP+(26+j*17),6,'k'),C(mx+22.6+i*13.2,TOP+(26+j*17),3.4,'t')) for i in range(8)] for j in range(2)]; ln(mx+14,TOP+34,mx+w1/2-14,TOP+34,'t')
for i in range(3): wv(mx+10+i*42,fl+8,32,'t'); wv(mx+20+i*36,fl+15,28,'t')
# ---- 탱크 2: 유전과 발전. 아래 기름 층 = 유전에서 낸 세금
tank(x2,TOP,w2,hh); tx=TAX/V['gas']; lv=B-(TAX*K+lossA/2)/w2; assert abs((B-lv)*w2-lossA/2-TAX*K)<1e-6
ln(x2,lv,x2+w2,lv,'b')
# 땅 위: 펌프, 낙타, 발전소
def jack(x,y): L(f'M{x-7} {y}L{x} {y-19}L{x+7} {y}M{x-4.4} {y-7}h8.8','l'); P([(x-14,y-24),(x+13,y-18),(x+12.6,y-15),(x-14.4,y-21)],'k',1); L(f'M{x-14} {y-26}q-5 4 -3 9l3 0z','k'); ln(x-16,y-17,x-16,y); C(x+11,y-6,4,'k'); ln(x+11,y-10,x+12,y-16)
jack(x2+24,lv); 
R(x2+66,lv-16,34,16,'k'); [R(x2+69+i*8,lv-12,5,5,'t') for i in range(4)]
for a in(72,86): P([(x2+a,lv-16),(x2+a+1.4,lv-36),(x2+a+5.4,lv-36),(x2+a+7,lv-16)],'k',1); L(f'M{x2+a+3.4:.1f} {lv-37}q-3 -2.4 0 -5','t')
def camel(x,y): L(f'M{x} {y}v-8q0 -4 3 -4q2 -5 4 0q2 -5 4 0q3 0 4 -3l1 -4h4v2.4h-2.6l-1 5q-1 4 -4 4v7.6M{x+3} {y}v-7M{x+10} {y}v-7','k')
camel(x2+42,lv)
# 기름 층과 구멍
ln(x2+8,lv,x2+8,B-34,'l'); L(f'M{x2+6} {B-34}h4','l')
y=lv+11; j=0
while y<B-4:
    a=x2+(14 if j%2 else 20)
    while a<x2+w2-24: L(f'M{a:.1f} {y:.1f}h14','l' if (j+int(a))%3==0 else 't'); a+=22
    y+=8.4; j+=1
# ---- 탱크 3: 편의점과 슈퍼, 탱크 4: 무역
y3=TOP; tank(x3,y3,w3,62,6); fy=y3+62-3
R(x3+3,y3+7,24,52,'k'); 
for j in range(5): ln(x3+3,y3+17+j*10.4,x3+27,y3+17+j*10.4); [R(x3+5+i*(5.4 if j%2 else 7.2),y3+17+j*10.4-(5.4 if j%2 else 4),3.8 if j%2 else 5.4,5.4 if j%2 else 4,'t') for i in range(4 if j%2 else 3)]
stand(x3+38,fy,24,-1,'fwd')
x4=x3+w3+12; tank(x4,y3,w4,21,3); C(x4+w4/2,y3+11,6.4,'l'); C(x4+w4/2,y3+11,4,'t'); C(x4+w4/2,y3+11,1.6,'t')
for x in(x2+w2/2,x3+w3/2): R(x-1.6,G+8,3.2,TOP-G-8,'k'); R(x-5,TOP-5,10,5,'k')
print('폭',round(w1),round(w2),round(w3),round(w4),'끝',round(x4+w4),'층',round(lv))
save('078930',(W,H),'GS. 주유소와 편의점, 호텔이 있고 땅 밑에 기름 탱크가 묻혀 있어요.',
 [(112,[['GS칼텍스 주유소','1,926곳',0]]),(212,[['GS칼텍스 절반','1조 8,796억',1]]),(239,[['셰브론 쪽 절반','1조 8,796억',0]]),(266,[['유전과 발전','1조 8,821억',0]]),(293,[['그 가운데 유전 세금','1조 2,196억',0]]),(320,[['유통','2,968억',0],['무역','434억',0]])],
 '땅 밑 탱크의 넓이가 2026년 1~9월 이익이에요. 큰 탱크는 GS칼텍스 순이익이고 파란 절반이 GS 장부에 들어와요. 다른 탱크는 세금 떼기 전 본업 이익이고, 가운데 탱크의 기름 층이 유전에서 번 돈에 붙은 세금이에요.',
 ['2026년 3분기 분기보고서','https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261116001026'])
