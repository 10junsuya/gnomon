# 써클: 놀이공원의 표 파는 집. 1달러를 내면 동그란 표 하나, 표를 돌려주면 1달러. 받은 달러는 땅 밑 금고에 두고 이자가 나와요.
# 돈다발 하나 = 맡은 달러 약 10억 (2026년 9월 말), 동전 하나 = 2026년 3분기 이자 약 1,000만 달러
from parts import *
W,H=560,382; G=218; G2=H-14
RS=[('펀드',624.7),('예금',97.3),('국채',17.6)]; N=[62,10,2]; assert sum(N)==74==round(739/10) and [round(v/10+1e-9) for _,v in RS]==[62,10,2]
SP=[('코인베이스',331.3),('유통사',77.9),('써클',248.5)]; M=[round(v/10) for _,v in SP]; assert M==[33,8,25] and sum(M)==66==round(657.6/10)
def tok(x,y,r=5,c=''): C(x,y,r,'k'+c); C(x,y,r*.62,'t'+c); P([(x,y-r*.42),(x+r*.36,y),(x,y+r*.42),(x-r*.36,y)],'l'+c,1)
def bill(x,y,w=14,h=8): R(x,y,w,h,'k'); C(x+w/2,y+h/2,h*.24,'l'); L(f'M{x+2} {y+h/2:.1f}h{w*.12:.1f}M{x+w-2-w*.12:.1f} {y+h/2:.1f}h{w*.12:.1f}','t')
cloud(20,34,.9); cloud(148,22,.7); cloud(424,28,.8)
# ---- 대관람차: 칸 서른 개
wx,wy,wr=280,112,88
P([(wx-3,wy),(wx-44,G),(wx-37,G),(wx,wy+8),(wx+37,G),(wx+44,G),(wx+3,wy)],'k',1); L(f'M{wx-32} {G-27}H{wx+32}','l')
C(wx,wy,wr,'b'); C(wx,wy,wr-7,'l'); C(wx,wy,24,'t')
for i in range(30):
    a=2*math.pi*i/30; ln(wx+7*math.cos(a),wy+7*math.sin(a),wx+(wr-7)*math.cos(a),wy+(wr-7)*math.sin(a),'t'); ln(wx+(wr-7)*math.cos(a),wy+(wr-7)*math.sin(a),wx+wr*math.cos(a+.1),wy+wr*math.sin(a+.1),'t')
C(wx,wy,7,'k'); C(wx,wy,2.6,'l')
for i in range(30):
    a=2*math.pi*(i+.5)/30; x,y=wx+wr*math.cos(a),wy+wr*math.sin(a); L(f'M{x-6:.1f} {y+4:.1f}q6 -8 12 0z','k'); R(x-5.4,y+4,10.8,8.6,'k',1.6); L(f'M{x-5.4:.1f} {y+8.4:.1f}h10.8','t')
    if i%3!=1: C(x,y+6.4,1.7,'p')
# ---- 표 파는 집: 왼쪽 창은 달러를 표로, 오른쪽 창은 표를 달러로
bx=14; R(bx,G-68,132,68,'k b'); P([(bx-8,G-68),(bx+66,G-104),(bx+140,G-68)],'k b',1); [ln(bx+66,G-103,bx-8+i*18.5,G-68,'t') for i in range(1,8)]; ln(bx+66,G-104,bx+66,G-118); P([(bx+66,G-118),(bx+82,G-113),(bx+66,G-108)],'k',1)
for i in(0,1):
    x=bx+9+i*62; R(x,G-62,52,15,'k',2)
    (bill if i==0 else lambda a,b:tok(a+7,b+4,5))(x+5,G-58.6); L(f'M{x+22} {G-54.5}h8l-2.6 -2.4M{x+30} {G-54.5}l-2.6 2.4','l'); (bill if i==1 else lambda a,b:tok(a+7,b+4,5))(x+34,G-58.6)
    R(x+4,G-42,44,22,'k',2); C(x+26,G-32,3,'p'); L(f'M{x+20.6} {G-20}v-3.6q0 -4.4 5.4 -4.4q5.4 0 5.4 4.4v3.6','p'); R(x+1,G-20,50,3,'k')
# 손님
stand(bx+22,G,26,1,'fwd'); bill(bx+30,G-20,9,5.4); stand(bx+5,G,26,1,'phone')
stand(bx+84,G,26,1,'fwd'); tok(bx+94.6,G-16,3.6); stand(bx+118,G,26,-1,'down',1)
# 표를 들고 타러 가는 사람들
for x,f in((168,1),(188,1),(206,1)): stand(x,G,26,f,'fwd'); tok(x+10.4,G-15.4,3.2)
R(224,G-20,2.6,20,'k'); R(332,G-20,2.6,20,'k')
# ---- 오른쪽: 둥근 문의 새 놀이기구와 미리 판 표
ax=478; L(f'M{ax-62} {G}V{G-52}a62 62 0 0 1 124 0V{G}H{ax+48}V{G-52}a48 48 0 0 0 -96 0V{G}Z','k b')
for i in range(13): a=math.pi*(i+.5)/13; C(ax-55*math.cos(a),G-52-55*math.sin(a),2,'t')
[C(ax+s*55,G-42+q*13,2,'t') for s in(-1,1) for q in range(4)]
L(f'M{ax} {G-100}V{G-60}M{ax-22} {G-58}q22 14 44 0l-5 12q-17 8 -34 0z','k'); [C(ax+q,G-58,2.6,'p') for q in(-12,0,12)]; ln(ax-20,G-58,ax,G-80,'l'); ln(ax+20,G-58,ax,G-80,'l')
R(ax-24,G-13,48,13,'k'); R(ax-26,G-15.4,52,2.4,'k'); [tok(ax-17+i*9,G-20.4,4) for i in range(3)]; C(ax+16,G-29,3,'p'); L(f'M{ax+10.8} {G-15.4}v-6q0 -4 5.2 -4q5.2 0 5.2 4v6','p')
stand(ax-36,G,26,1,'fwd'); 
for x in(350,368,392): stand(x,G,26,1,'phone' if x==368 else 'down',1 if x==350 else 0)
stand(549,G,26,-1)
# ---- 땅 밑 금고: 돈다발 일흔네 개
R(0,G,W,6,'k'); ln(0,G,W,G,'b')
VT,VB=G+16,G+70; R(4,VT,552,VB-VT,'k b')
cw=(552-12-14)/37; x=4+6; k=0
for q,m in enumerate(N):
    for i in range(m//2):
        for j in(0,1): y=VB-4-(j+1)*22; R(x+1,y,cw-2,20,'k',1); R(x+1,y+7,cw-2,5.4,'k'); L(f'M{x+3:.1f} {y+3.4}h{cw-6:.1f}M{x+3:.1f} {y+16}h{cw-6:.1f}','t'); k+=1
        x+=cw
    if q<2: ln(x+3.5,VT,x+3.5,VB,'b'); x+=7
assert k==74 and abs(x-(4+552-6))<1e-6
R(bx+30,G+6,9,VT-G-6,'k'); R(bx+92,G+6,9,VT-G-6,'k')
# ---- 금고에서 나온 이자 동전: 세 통으로 나뉨
CT=G2-39; d=14.6; bins=[]; x=8
for q,m in enumerate(M):
    w=math.ceil(m/2)*d+5; bins.append((x,w,m)); x+=w+ (W-16-sum(math.ceil(v/2)*d+5 for v in M))/2
P([(200,VB),(360,VB),(350,VB+9),(210,VB+9)],'k',1); [C(222+i*13,VB+4.6,3,'l') for i in range(10)]
L(f'M8 {VB+15}H552V{VB+21}H8Z','k'); L(f'M270 {VB+9}v6M290 {VB+9}v6','l')
c=0
for q,(x,w,m) in enumerate(bins):
    a=' a' if q==2 else ''; mx=x+w/2; R(mx-6,VB+21,12,9,'k'+a)
    L(f'M{x:.1f} {CT-4}V{CT+31}H{x+w:.1f}V{CT-4}','k b'+a)
    [C(x+w*z,G2-4,4,'k'+a) for z in((.12,.88) if w>100 else (.2,.8))]
    for i in range(m): u=x+2.5+d*(i%math.ceil(m/2)+.5); v=CT+31-7.6-(i//math.ceil(m/2))*13.4; C(u,v,6.5,'k'+a); C(u,v,4.3,'t'+a); ln(u,v-2,u,v+2,'l'+a); c+=1
assert c==66
ln(0,G2,W,G2,'b'); hatch(0,W,G2)
print(CT+31,G2,[(round(a),round(b)) for a,b,_ in bins])
save('CRCL',(W,H),'써클. 놀이공원 표 파는 집에서 달러 한 장을 동그란 표 하나로 바꿔 주고, 사람들은 표를 들고 대관람차를 타요. 땅 밑 금고에 돈다발이 있고, 거기서 나온 동전이 세 통으로 나뉘어요.',
 [(64,[['USDC가 오가는 블록체인','30곳',0]]),(150,[['미리 판 아크 토큰','1억 8,180만 달러',0]]),(248,[['맡은 달러','739억 달러',0]]),(274,[['거기서 나온 이자','6억 5,760만 달러',0]]),(300,[['코인베이스 몫','3억 3,130만 달러',0]]),(326,[['다른 유통사와 비용','7,790만 달러',0]]),(352,[['써클에 남은 이자','2억 4,850만 달러',1]])],
 '돈다발 하나가 2026년 9월 말에 맡은 달러 약 10억 달러이고, 동전 하나가 3분기 이자 약 1,000만 달러예요. 남은 이자에서 월급과 전산 비용을 내요. 토큰 판 돈은 3분기 매출에 적은 몫이고, 블록체인 수는 2025년 말 값이에요.',
 ['2026년 3분기 분기보고서','https://www.sec.gov/Archives/edgar/data/1876042/000187604226000311/crcl-20260930.htm'])
