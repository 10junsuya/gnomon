"""블루 오리진 개요에 들어가는 그림 넷 → figs/BLUEORIGIN.json (개요의 @그림:이름 자리에 들어가요)   python3 tools/figs/blueorigin.py
when 발사와 사고의 실제 날짜 간격, orbit 어디서 실패했나, cut 로켓의 짜임, money 나사가 확정한 돈의 누적"""
import datetime as dt, json, pathlib, sys
H = pathlib.Path(__file__).parent; sys.path.insert(0, str(H.parent/'art3d'))
def fly_time():
    D=dt.date; a,b=D(2025,1,1),D(2027,2,1); W,H,L,R=1020,150,0,0; x=lambda d:(d-a).days/(b-a).days*W; Y=78
    ev=[(D(2025,1,16),'1호','성공','ok'),(D(2025,11,13),'2호','성공','ok'),(D(2026,4,19),'3호','위성 잃음','no'),(D(2026,5,28),'시험 점화','폭발','no')]; now=D(2026,12,25)
    g=''.join(f'<line class="yr" x1="{x(D(k,q,1)):.1f}" x2="{x(D(k,q,1)):.1f}" y1="{Y-4 if q>1 else Y-10}" y2="{Y+4 if q>1 else Y+66}"/>'+(f'<text class="ax" x="{x(D(k,q,1))+6:.1f}" y="{Y+64}">{k}년</text>' if q==1 else '') for k in (2025,2026,2027) for q in ((1,4,7,10) if k<2027 else (1,)))
    g+=f'<line class="base" x1="0" x2="{W}" y1="{Y}" y2="{Y}"/><rect class="stop" x="{x(ev[3][0]):.1f}" y="{Y-5}" width="{x(now)-x(ev[3][0]):.1f}" height="10"/>'
    for i,(d,n,r,c) in enumerate(ev):
        an='start' if i==0 else 'end' if i==2 else 'start' if i==3 else 'middle'; dx={0:-6,2:6,3:-6}.get(i,0)
        g+=f'<circle class="{c}" cx="{x(d):.1f}" cy="{Y}" r="7"/><text class="lb" x="{x(d)+dx:.1f}" y="{Y-38}" text-anchor="{an}">{n}</text><text class="ax {c}t" x="{x(d)+dx:.1f}" y="{Y-19}" text-anchor="{an}">{d.month}월 {d.day}일, {r}</text>'
    seg=[(ev[0][0],ev[1][0]),(ev[1][0],ev[2][0]),(ev[3][0],now)]
    g+=''.join(f'<text class="ax gap" x="{(x(p)+x(q))/2:.1f}" y="{Y+28}" text-anchor="middle">{"멈춘 지 " if k==2 else ""}{(q-p).days}일</text>' for k,(p,q) in enumerate(seg))
    return f'<svg class="gx" viewBox="0 0 {W} {H}" role="img" aria-label="뉴 글렌 발사와 사고를 실제 날짜 간격으로 놓은 줄">{g}</svg>'
PH = '<ol class="flm">'+''.join(f'<li class="{k}"><b>{a}</b><span>{b}</span><small>{d}</small></li>' for a,b,d,k in [('1호','2025년 1월 16일, 성공','',''),('2호','2025년 11월 13일, 성공','301일 뒤',''),('3호','2026년 4월 19일, 위성 잃음','157일 뒤','no'),('시험 점화','2026년 5월 28일, 폭발','39일 뒤. 그 뒤로 멈춤','no')])+'</ol>'
def T(x,y,t,c='',a='start'):
    return ''.join(f'<text class="{c if i==0 else "ax"+(" red" if "red" in c else "")}" x="{x}" y="{y}" dy="{i*1.2}em" text-anchor="{a}">{s}</text>' for i,s in enumerate(t))
dot=lambda x,y,c='pt':f'<circle class="{c}" cx="{x}" cy="{y}" r="4.5"/>'
X=lambda x,y:f'<path class="xx" d="M{x-8} {y-8}L{x+8} {y+8}M{x+8} {y-8}L{x-8} {y+8}"/>'
EARTH='<path class="earth" d="M0 262Q250 240 500 262V300H0Z"/><path class="gdl" d="M0 262Q250 240 500 262"/>'
PAD='<path class="dv" d="M26 259V222M34 258V222M26 222H34M26 232H34M26 242H34M26 252H34M26 232L34 222M26 242L34 232M26 252L34 242M20 260H60"/>'
def rocket(x,y,r,s=1,parts='12'):
    g=''
    if '1' in parts: g+='<path class="bd" d="M-4 0V-22H4V0ZM-4 0L-7 4H-3.4M4 0L7 4H3.4M-2 0L-3 4M2 0L3 4"/>'
    if '2' in parts: g+='<path class="bd" d="M-4 -23V-31H4V-23ZM-4 -31V-37Q-3 -43 0 -45Q3 -43 4 -37V-31"/>'
    return f'<g transform="translate({x} {y}) rotate({r}) scale({s})">{g}</g>'
SHIP='<path class="bd" d="M306 247H362L356 256H312ZM346 247V240H354V247"/>'
SAT=lambda x,y,c='':f'<g class="st {c}" transform="translate({x} {y})"><path d="M-4 -4H4V4H-4ZM-6 -3H-18V3H-6ZM6 -3H18V3H6ZM-10 -3V3M-14 -3V3M10 -3V3M14 -3V3"/></g>'
UP='M48 257C50 200 66 162 104 138'; S2='M104 138C160 104 230 84 300 76'; B1='M104 138C150 108 212 112 252 150'; B2='M252 150C276 172 320 200 334 236'
def panel(h,date,load,svg,res,al):
    return f'<li><header><h3>{h}</h3><p>{date}. {load}</p></header><svg viewBox="0 0 500 300" role="img" aria-label="{al}">{EARTH}{PAD}{svg}</svg><dl>'+''.join(f'<div class="{"bad" if b else ""}"><dt>{a}</dt><dd>{t}</dd></div>' for a,t,b in res)+'</dl></li>'
sep=dot(104,138)+T(92,126,['3분','1단 떼기'],'lb','end').replace('y="144"','y="144"')
base=f'<path class="p1" d="{UP}"/>'
orb=lambda c:f'<path class="{c}" d="M300 76C350 71 420 72 488 84"/>'
def flight(k):
    g=base
    if k==1: g+=f'<path class="p1" d="{S2}"/>{orb("p1")}<path class="p2" d="{B1}"/><path class="plan" d="{B2}"/>'+dot(300,76)+dot(404,73)+X(252,150)+SHIP+rocket(226,117,118,.8,'1')+SAT(468,81)+T(300,34,['13분','궤도에 들어감'],'lb','middle')+T(404,34,['약 1시간','다시 점화'],'lb','middle')+T(268,146,['속도를 줄인 뒤','신호가 끊김'],'lb red')+T(372,240,['착륙하려던 배'],'ax')
    if k==2: g+=f'<path class="p1" d="{S2}"/>{orb("p1")}<path class="p2" d="{B1}"/><path class="p2" d="{B2}"/>'+dot(404,73)+dot(252,150)+SHIP+rocket(334,243,0,.9,'1')+SAT(468,81)+T(404,34,['33분','탐사선 놓음'],'lb','middle')+T(268,146,['7분','다시 점화해 감속'],'lb')+T(372,216,['10분','배에 착륙'],'lb')
    if k==3: g+=f'<path class="p1" d="{S2}"/>{orb("plan")}<path class="low" d="M300 76C340 78 420 96 488 120"/><path class="p2" d="{B1}"/><path class="p2" d="{B2}"/>'+X(300,76)+dot(252,150)+SHIP+rocket(334,243,0,.9,'1')+SAT(462,111,'red')+T(290,34,['다시 점화할 때','엔진 한 대의 힘이 모자람'],'lb red','middle')+T(494,48,['가려던 궤도','460km'],'ax','end')+T(494,142,['더 낮게 놓여 잃음'],'lb red','end')+T(268,168,['다시 점화해 감속'],'lb')+T(372,216,['약 9분','배에 착륙'],'lb')
    return g+sep
tower='<path class="dv" d="M196 256V70M216 255V70M196 70H216'+''.join(f'M196 {y}H216M196 {y+18}L216 {y}' for y in range(88,250,18))+'M216 120H236M216 170H236M170 256H330"/>'
big=f'<g transform="translate(256 246)"><path class="bd" d="M-15 0V-108H15V0ZM-15 -108V-150H15V-108ZM-15 -150V-174Q-12 -200 0 -210Q12 -200 15 -174V-150M-15 -100H15M-15 -8H15M-15 -58H15M0 -150V-208"/><path class="bd" d="M-13 0L-16 10H-8L-10 0M-4 0L-6 10H6L4 0M10 0L8 10H16L13 0"/></g>'
def pad(): return f'<li><header><h3>4호 준비</h3><p>2026년 5월 28일. 아마존 위성을 싣기 전 시험</p></header><svg viewBox="0 0 500 300" role="img" aria-label="발사대에 세워 둔 채 엔진을 켜다 1단 엔진에서 폭발">{EARTH}{tower}{big}{X(256,251)}{T(286,226,["1단 엔진 한 대의 산소 밸브","여기서 시작해 폭발"],"lb red")}{T(286,120,["떠오르기 전이에요","세워 둔 채 엔진만 켰어요"],"ax")}</svg><dl><div class="bad"><dt>로켓</dt><dd>1단과 2단 모두 잃음</dd></div><div class="bad"><dt>발사대</dt><dd>크게 부서짐</dd></div></dl></li>'
ORBIT='<ul class="orb4">'+panel('1호','2025년 1월 16일','자기 회사의 시험 장치',flight(1),[('위성','가려던 궤도에 도착',0),('1단','내려오다 잃음',1)],'1호는 위성은 궤도에 올렸고 1단은 내려오다 잃음')+panel('2호','2025년 11월 13일','나사의 화성 탐사선 두 대',flight(2),[('위성','가려던 궤도에 도착',0),('1단','배에 처음 착륙',0)],'2호는 위성과 1단 착륙 모두 성공')+panel('3호','2026년 4월 19일','AST 스페이스모바일 통신 위성',flight(3),[('위성','궤도가 낮아 잃음',1),('1단','두 번째 비행, 배에 착륙',0)],'3호는 2단이 다시 점화할 때 힘이 모자라 위성을 잃음')+pad()+'</ul><p class="note">파란 선은 2단과 위성이 간 길, 검은 선은 1단이 간 길, 옅은 선은 가려던 길이에요. 순서를 보여 주는 그림이라 높이와 거리는 실제 비율과 달라요.</p>'
DATA=H/'blueorigin-usaspending.json'
def money_step(phone=False):
    O=json.load(open(DATA)); assert abs(sum(v for _, v in O)-2591867378.80)<2; D=lambda s: dt.date.fromisoformat(s); a,b=D('2023-01-01'),D('2027-01-01'); W,H,L,R,T,B=(340,250,30,8,12,214) if phone else (1020,330,70,150,16,288)
    x=lambda d:L+(d-a).days/(b-a).days*(W-L-R); mx=45; y=lambda v:B-v/mx*(B-T); P=[]; c=0; pts=[]
    for d,v in sorted(O): c+=v/1e8; pts.append((D(d),c))
    e=D('2026-12-25'); path=f'M{x(pts[0][0]):.1f} {B}'; 
    for d,v in pts: path+=f'H{x(d):.1f}V{y(v):.1f}'
    path+=f'H{x(e):.1f}'
    g=''.join(f'<line class="gl" x1="{L}" x2="{W-R}" y1="{y(t):.1f}" y2="{y(t):.1f}"/><text class="ax" x="{L-(5 if phone else 10)}" y="{y(t)+5:.1f}" text-anchor="end">{t}</text>' for t in (0,10,20,30,40))
    g+=''.join(f'<line class="yr" x1="{x(dt.date(k,1,1)):.1f}" x2="{x(dt.date(k,1,1)):.1f}" y1="{T}" y2="{B+24}"/><text class="ax" x="{x(dt.date(k,1,1))+(3 if phone else 8):.1f}" y="{B+20}">{k}년</text>' for k in (2023,2024,2025,2026))
    big=[('2025-09-19','+5.8억'),('2024-08-12','+2.7억'),('2026-06-30','+2.5억')]; m=dict((d.isoformat(),v) for d,v in pts)
    g+=''.join(f'<text class="lb" x="{x(D(d))-8:.1f}" y="{y(m[d])-7:.1f}" text-anchor="end">{t}</text>' for d,t in (big[:1] if phone else big))
    ex=x(e); lab=lambda v,t,n,cls:f'<text class="{cls}" x="{ex+14:.1f}" y="{y(v)-1:.1f}">{t}</text><text class="ax" x="{ex+14:.1f}" y="{y(v)+16:.1f}">{n}</text>'
    g+=f'<path class="fa" d="{path}V{B}Z"/><path class="ln" d="{path}"/><line class="ref" x1="{x(D("2023-05-18")):.1f}" x2="{ex:.1f}" y1="{y(41.79):.1f}" y2="{y(41.79):.1f}"/><circle class="dot" cx="{ex:.1f}" cy="{y(13.66):.1f}" r="4.5"/><circle class="dot2" cx="{ex:.1f}" cy="{y(25.92):.1f}" r="4.5"/>'
    if not phone: g+=lab(41.79,'41.8억 달러','지금 계약 금액','v1')+lab(25.92,'25.9억 달러','주기로 확정','v2')+lab(13.66,'13.7억 달러','실제로 나간 돈','v1')
    return f'<svg class="gx" viewBox="0 0 {W} {H}" role="img" aria-label="나사가 달 착륙선 계약에 주기로 확정한 돈의 누적, 2023년 5월부터 2026년 12월까지. 지금 25.9억 달러">{g}</svg>'
KEY = '<dl class="mkey"><div><dt class="r1">지금 계약 금액</dt><dd>41.8억 달러</dd></div><div><dt class="r2">주기로 확정한 돈</dt><dd>25.9억 달러</dd></div><div><dt class="r3">실제로 나간 돈</dt><dd>13.7억 달러</dd></div></dl>'
def cut():
    import priv_a as P; g=P.render(P.ROCKET[0],yaw=-26,pitch=20,w=360,h=104,pad=3,lines=P.ROCKET[1],step=.22)
    li=[('bad','1단 엔진 일곱 대','5월 폭발이 시작된 곳. 엔진 한 대의 산소 밸브'),('','1단 탱크 둘','메탄과 산소. 배에 내려 다시 써요'),('bad','2단 엔진 두 대','4월에 한 대의 힘이 모자랐던 곳'),('','2단 탱크','수소와 산소'),('','위성과 덮개','덮개 두 쪽은 올라가는 길에 떨어져요')]
    return '<figure class="cutf"><svg class="art big" viewBox="0 0 360 104" role="img" aria-label="로켓을 늘어놓아 안을 보여 주는 그림"><g class="x3">'+g+'</g></svg><figcaption><ol>'+''.join(f'<li class="{k}"><b>{a}</b>{b}</li>' for k,a,b in li)+'</ol></figcaption></figure>'
D={'when':'<div class="wd">'+fly_time()+'</div>'+PH,'orbit':ORBIT,'cut':cut(),'money':'<div class="wd">'+money_step()+'</div><div class="nw">'+money_step(True)+KEY+'</div>'}
(H/'BLUEORIGIN.json').write_text(json.dumps(D,ensure_ascii=False)); print({k:len(v) for k,v in D.items()})
