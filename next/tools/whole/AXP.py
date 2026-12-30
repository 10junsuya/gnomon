# 아메리칸익스프레스: 회전 초밥집처럼 한 바퀴 도는 탁자. 카드도 내주고 망도 돌려서 가게와 회원 양쪽에서 접시가 옴.
# 탁자 둘레를 나눈 길이와 접시 수 = 2026년 3분기 매출 (접시 하나 약 2억 달러)
from parts import *
W,H=560,274
V=[('가게',101.69),('이자',49.40),('연회비',29.69),('그 밖',19.8)]; T=200.62; assert abs(sum(v for _,v in V)-T)<.05
N=[round(v/2) for _,v in V]; assert N==[51,25,15,10] and sum(N)==101
CX1,CX2,CY,RR=84,476,150,52
ST=CX2-CX1; LN=2*ST+2*math.pi*RR
def pos(s,d=0):  # 왼쪽 위 모서리에서 시계 방향. d 바깥으로
    s%=LN; r=RR+d
    if s<ST: return CX1+s,CY-r
    s-=ST
    if s<math.pi*RR: a=s/RR; return CX2+r*math.sin(a),CY-r*math.cos(a)
    s-=math.pi*RR
    if s<ST: return CX2-s,CY+r
    s-=ST; a=s/RR; return CX1-r*math.sin(a),CY+r*math.cos(a)
def stad(r,dy=0,c='k'): L(f'M{CX1} {CY-r+dy}H{CX2}A{r} {r} 0 0 1 {CX2} {CY+r+dy}H{CX1}A{r} {r} 0 0 1 {CX1} {CY-r+dy}Z',c)
BW=11; FD=22; FL=H-14
# ---- 위: 돈을 내는 가게들. 가림막 하나 아래에 다섯
R(30,9,500,5,'f'); [ln(x,14,x,150,'l') for x in(34,526)]; ln(34,94,526,94,'l')
for i in range(25): x=34+i*19.68; L(f'M{x:.1f} 14v8q9.84 9 19.68 0v-8','k')
for x in(132,230,330,428): ln(x,30,x,94,'t')
def shelf(x,y,w): R(x,y,w,2,'k')
# 식당: 요리사와 냄비, 접시 뚜껑
shelf(42,54,82); [ (R(48+i*15,46,9,8,'k'),L(f'M{49+i*15} 46v-2h7v2','l')) for i in range(3)]; L('M97 54q0 -9 9 -9q9 0 9 9zM104.4 45a1.6 1.6 0 0 1 3.2 0','k')
[L(f'M{52+i*9} 54v7M{50+i*9} 61h4v5h-4z','t') for i in range(8)]
Y=90; stand(62,Y+4,28,1,'fwd'); L('M58 69q-3 -7 4 -7q7 0 4 7z','k'); stand(106,Y+4,28,-1,'fwd'); L('M84 86q0 -8 8 -8q8 0 8 8zM90.6 78a1.4 1.4 0 0 1 2.8 0','k')
# 호텔: 열쇠판, 종, 짐수레
R(140,34,46,30,'k'); [[(R(143+i*8.6,37+j*9,6.4,7,'t'),) for i in range(5)] for j in range(3)]; [C(146.2+i*8.6,40+j*9,1.1,'l') for i,j in((0,0),(2,0),(3,1),(1,2),(4,2))]
stand(160,Y+4,28,1); L('M194 92v-34q0 -7 9 -7q9 0 9 7v34M190 86h26','l'); R(195,72,16,14,'k'); R(197,62,12,10,'k'); ln(203,72,203,86,'t'); C(194,Y+3,2,'k'); C(212,Y+3,2,'k'); stand(221,Y+4,28,-1)
# 항공사: 비행기 모형과 여행 가방
L('M262 45l-7 -9h5l11 9h22q7 0 9 4q-2 3 -9 3h-32q-6 0 -8 -4zM274 49l-10 10h6l16 -10','k'); [C(276+i*5,47.4,.7,'t') for i in range(5)]; shelf(246,59,72)
stand(262,Y+4,28,1,'fwd'); L('M257.6 71.4h8.8M259 71q3 -5 6.4 0','k'); R(290,72,17,20,'k',2); L('M294.6 72v-6h7.6v6M294 76v12M298.6 76v12M303 76v12','t'); 
# 옷가게
L('M342 44H418M346 44V92M414 44V92','l')
for i,x in enumerate((352,364,376)): L(f'M{x} 47v-3M{x-5} 51l5 -4l5 4v17h-10z','k'); ln(x,52,x,68,'t')
L('M388 47v-3M382 51l6 -4l6 4l1 12l3 8h-20l3 -8z','k'); stand(405,Y+4,28,-1,'fwd'); [R(354+i*12,82-i%2*3,10,10+i%2*3,'k') for i in range(3)]; [L(f'M{357+i*12} {82-i%2*3}v-2.4h4v2.4','t') for i in range(3)]
# 동네 가게: 계산기와 병
shelf(436,46,84); shelf(436,62,84); [(L(f'M{440+i*9} 46v-6l1.6 -2.4v-3h2v3l1.6 2.4v6z','k')) for i in range(9)]; [R(439+i*11,54,7.6,8,'k') for i in range(7)]; [ln(439+i*11,57,446.6+i*11,57,'t') for i in range(7)]
stand(456,Y+4,28,1,'fwd'); R(474,80,20,12,'k'); L('M477 80l2.4 -8h11l2.4 8z','k'); L('M478 84h12M478 87h12','t'); stand(508,Y+4,28,-1,'up')
# ---- 탁자 몸통
ln(4,FL,W-4,FL,'b'); hatch(0,W,FL)
L(f'M{CX1-RR-BW} {CY}V{CY+FD}A{RR+BW} {RR+BW} 0 0 0 {CX1} {CY+FD+RR+BW}H{CX2}A{RR+BW} {RR+BW} 0 0 0 {CX2+RR+BW} {CY+FD}V{CY}Z','k b')
for i in range(-1,26):
    x=CX1+i*15.6
    if x<CX2+4: ln(x,CY+RR+BW+2,x,CY+RR+BW+FD-2,'t')
stad(RR+BW,0,'k b'); stad(RR+BW-2.6,0,'t'); stad(RR-BW+2.6,0,'t'); stad(RR-BW,0,'k')
# 접시. 묶음 경계는 띠를 가로지르는 줄
s=ST/2-V[0][1]/T*LN/2; cuts=[]
for (nm,v),n in zip(V,N):
    seg=v/sum(q for _,q in V)*LN; cuts.append(s); hot=' a' if nm=='연회비' else ''
    for i in range(n):
        x,y=pos(s+(i+.5)*seg/n); o.append(f'<ellipse class="k{hot}" cx="{x:.1f}" cy="{y:.1f}" rx="4.7" ry="3.5"/>')
        if nm=='가게': o.append(f'<ellipse class="k" cx="{x:.1f}" cy="{y-1.3:.1f}" rx="2.6" ry="1.9"/>'); L(f'M{x-2.6:.1f} {y-1.3:.1f}v1.2M{x+2.6:.1f} {y-1.3:.1f}v1.2','t')
        elif nm=='이자': R(x-2.6,y-3.6,5.2,5.4,'k'); L(f'M{x-1.4:.1f} {y-2:.1f}h2.8M{x-1.4:.1f} {y-.4:.1f}h2.8','t')
        elif nm=='연회비': P([(x-3.4,y+1),(x-2,y-3.4),(x+3.8,y-3.4),(x+2.4,y+1)],'k a',1); ln(x-2.4,y-2,x+3.2,y-2,'a')
        else: L(f'M{x-2.6:.1f} {y+1.2:.1f}l2.6 -4.8l2.6 4.8z','k')
    s+=seg
assert abs(s-cuts[0]-LN)<1e-6
for c in cuts: (a,b),(e,f)=pos(c,-BW),pos(c,BW); ln(a,b,e,f,'b')
# ---- 가운데: 회사가 혼자 다 하는 일. 카드 찍기, 망, 빌려주기
Y=CY+RR-BW-7
R(96,Y-10,66,3,'k'); [C(101+i*11.2,Y-5.4,1.7,'t') for i in range(6)]; L(f'M{100} {Y-3.6}V{Y}M{158} {Y-3.6}V{Y}','l')
[L(f'M{100+i*16} {Y-10.6}l2 -5h10l-2 5z','k') for i in range(4)]; R(116,Y-37,24,17,'k'); R(120,Y-33,10,6,'t'); C(135,Y-30,1.6,'t'); R(124,Y-20,8,4,'k'); stand(84,Y,28,1,'fwd'); stand(176,Y,28,-1,'fwd')
# 망: 전산 벽과 지키는 사람
for i in range(5): x=204+i*18; R(x,Y-46,16,46,'k'); [(R(x+2,Y-43+j*7,12,5,'t'),C(x+11.6,Y-40.5+j*7,.8,'l')) for j in range(6)]
R(212,Y-66,74,17,'k'); [C(222+i*18,Y-57.5,2.2,'k') for i in range(4)]; [ln(224.2+i*18,Y-57.5,237.8+i*18,Y-57.5) for i in range(3)]
stand(306,Y,28,-1,'fwd'); sit(326,Y,28,1); desk(334,Y,30,12); mon(337,Y-12,11,8,'l',1); mon(350,Y-12,11,8,'l',1)
# 빌려주는 자리: 금고와 창구
R(384,Y-40,38,40,'k'); C(403,Y-20,14,'k'); C(403,Y-20,4.6,'k'); [ln(403+4.6*math.cos(a),Y-20+4.6*math.sin(a),403+10*math.cos(a),Y-20+10*math.sin(a)) for a in(0,1.047,2.094,3.142,4.189,5.236)]
[ (R(430,Y-5-j*4,16,4,'k')) for j in range(4)]; stand(458,Y,28,1,'fwd'); R(464,Y-17,8,6,'k')
# ---- 아래: 카드 회원. 등받이 없는 의자에 앉은 뒷모습
def bsit(x,y,arm=0,bag=0):
    ln(x,y-14,x,y-1.4); L(f'M{x-5} {y-.6}h10','l'); L(f'M{x-3.4} {y-6}h6.8','t'); R(x-6,y-15.4,12,2.4,'k',1)
    if arm!=2: L(f'M{x+4} {y-26}q4.4 2 3 -5.6','l')
    if arm!=1: L(f'M{x-4} {y-26}q-4.4 2 -3 -5.6','l')
    if arm==1: L(f'M{x-4.2} {y-26}q-2.6 5 -.6 9','l')
    if arm==2: L(f'M{x+4.2} {y-26}q2.6 5 .6 9','l')
    L(f'M{x-4.6} {y-15.4}L{x-5} {y-26}Q{x-4.6} {y-29.4} {x} {y-29.4}Q{x+4.6} {y-29.4} {x+5} {y-26}L{x+4.6} {y-15.4}Z','p'); C(x,y-33,3.3,'p')
    if bag: R(x+9,y-13,9,13,'k',1.4); L(f'M{x+11} {y-13}v-5h5v5M{x+12} {y-10}v7M{x+15} {y-10}v7','t')
for i,x in enumerate((104,132,164,192,226,254,288,316,350,378,412,440)): bsit(x,FL,(0,2,1,0,2,0,1,0,0,2,1,0)[i],i in(1,5,9))
stand(30,FL,29,1,'phone'); stand(50,FL,29,1,'down',1); stand(484,FL,29,1); kid(499,FL,19); stand(526,FL,29,-1,'phone')
save('AXP',(W,H),'아메리칸익스프레스. 한 바퀴 도는 탁자 위쪽에는 가게들이, 아래쪽에는 카드 회원들이 접시를 올려요. 가운데서는 회사가 카드를 찍고 결제망을 돌리고 돈을 빌려줘요.',
 [(50,[['가게가 낸 수수료','102억 달러',0]]),(140,[['직접 내준 카드','8,750만 장',0]]),(190,[['빌려주고 남긴 이자','49억 달러',0]]),(217,[['연회비','30억 달러',1]]),(244,[['그 밖의 수수료','20억 달러',0]])],
 '탁자에서 차지한 길이가 2026년 3분기 매출이고, 접시 하나가 약 2억 달러예요. 위쪽은 가게가 낸 돈이고, 파란 회비와 그 오른쪽 이자는 카드 회원이 낸 돈이에요. 사람과 가게 수는 값과 상관없어요.',
 ['2026년 3분기 실적 발표','https://www.sec.gov/Archives/edgar/data/4962/000000496226000405/'])
