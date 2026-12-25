"""증거 파일과 틀의 시험.  python3 test.py"""
import copy,tempfile
from build import *
from kr import F as kr_F
n=0
def ok(x,m):
    global n; n+=1; assert x,m
# 글 도우미
ok(won(98765)=='9조 8,765억 원','won'); ok(won(3.25)=='3.2억 원' or won(3.25)=='3.3억 원','작은 돈'); ok(won(10000)=='1조 원','1조'); ok(won(-5000)=='−5,000억 원','음수'); ok(ro('서울')=='서울로' and ro('값')=='값으로','로'); ok(mon('20260101','20270401')==15,'달')
ok('돌아섰' in moved('가',5,-3) and '커졌' in moved('가',-5,-3) and '줄었' in moved('가',3,5),'이익 말'); ok(short('에틸렌, 프로필렌, PE, PP, PVC, 가소제, 합성고무')=='에틸렌, 프로필렌, PE, PP 등',short('에틸렌, 프로필렌, PE, PP, PVC, 가소제, 합성고무'))
ok(cap('파나마 메트로청(METRO DE PANAMA, S.A)')=='파나마 메트로청','이름'); ok(nn('LIG 넥스원')==nn('LIG넥스원'),'같은 이름')
# 부문 표: 머리의 앞 빈칸이 둘인 회사, 표가 여럿인 회사
G_=lambda c,k:{e['s']:round(e['v']) for e in graph(c)['E'] if e['kind']==k}
ok(G_('051910','seg_rev').get('석유화학')==145559 and G_('051910','seg_rev').get('LG에너지솔루션')==237586,'LG화학'); ok(G_('138040','seg_op').get('보험부문')==18450,'메리츠'); ok(G_('015760','seg_op').get('전력판매사업부문')==-990,'한국전력'); ok(not G_('105560','seg_op'),'KB: 조정 칸을 부문으로 읽지 않는다'); ok(G_('009150','seg_op').get('컴포넌트')==8677,'삼성전기')
# 되풀이: 두 번 돌려 같은 글
for c in ('009150','214150','105560','375500'): ok(json.dumps(one(c),ensure_ascii=False)==json.dumps(one(c),ensure_ascii=False),'되풀이 '+c)
# 모든 파일: 꼴, 원문 줄, 숫자가 근거와 맞는지
fs=sorted(glob.glob(OUT+'/*.js')); big=0; num_=re.compile(r'\d[\d,]*(?:\.\d+)?')
for p in fs:
    s=open(p,encoding='utf8').read(); big=max(big,len(s.encode())); o=json.loads(s[s.index(']=')+2:-1]); c=p[-9:-3]; L=None
    ok(len({q['id'] for q in o['q']})==len(o['q']),'같은 이름표 '+c)
    for q in o['q']:
        ok(q['sec'] in('gap','floor') and (q['src'] or q['id'].startswith('l:')) and q['ev'] and q['q'].endswith('?'),(c,q['id'])); ok(not re.search('None|nan|  |[{}]',q['q']+str(q['cand'])),(c,q['q']))
        ok(not re.search('사세요|파세요|추천|오를 것|내릴 것|전망됩',q['q']),'권유 '+c)
        for d,l,r in q['src']:
            if l and l>0:
                L=L or read(c).split('\n')+(lambda y:y[0].split('\n') if y else [])(year(c)); ok(r[:40].strip() in re.sub(r'\s+',' ',L[l-1]) or r[:40].strip() in L[l-1] or any(r[:30].strip() in z for z in L[l-2:l+1]),('원문 줄',c,q['id'],l,r[:60]))
ok(big<60000,('크기',big))
# 그 줄이 그 말을 하나: 가동률 칸, 부문 이름과 칸, 정정 전과 후 (tools/linecheck.py)
import linecheck
if fs: ok(linecheck.main('/없음',H+'/../../public/fact',OUT,os.path.dirname(kr_F),os.environ.get('EVDOC','/tmp/ai30/t/raw/events-doc-kr'))<=3,'그 줄이 그 말을 하지 않는 것이 3%를 넘음')
# 깨진 글, 빈 글, 표만 있는 글
import kr
with tempfile.TemporaryDirectory() as T:
    F0=kr.F; kr.F=T+'/%s.txt.gz'; src_=gzip.open(F0%'009150','rt').read()
    for k,t in dict(empty='',half=src_[:len(src_)//2],noise=src_.replace('|',' '),comma=src_.replace(',',''),upper='=== 분기보고서 (2026.09) | 접수 20261116 | https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261116001915 ===\n').items():
        with gzip.open(kr.F%'009150','wt') as h: h.write(t)
        o=one('009150'); bad(o); ok(all('None' not in q['q'] for q in o['q']),k)
    kr.F=F0
# 거르개
o=dict(q=[dict(id='a',q='None 입니까?'),dict(id='b',q='맞습니까?'),dict(id='c',q='물음 없음')]); B=bad(o); ok([q['id'] for q in o['q']]==['b'] and len(B)==2,'거르개')
# 언어 모델 답을 거르는 문
import llm
J_=dict(name='가나전자',slots={'e1':{'v':'120억 원','p':'100억 원'},'e2':{'v':'9.7%','p':'10.4%'},'e3':{'v':'50억 원'}},user='[증거]\ne1 | 손익 | 매출 (늘어남) | {e1.v}=120억 원\ne2 | 비율 | 영업이익률 (줄어듦) | {e2.v}=9.7%\ne3 | 공급계약 공시 | HBM 검사 장비, 상대 한빛 | {e3.v}=50억 원')
Z=lambda q,names=(),ev=(),**k:dict(q=q,names=list(names),ev=list(ev),why=[],**k)
for q,w in [('매출이 {e1.p}에서 {e1.v}으로 늘었는데 영업이익률은 {e2.p}에서 {e2.v}로 내린 까닭은 무엇입니까?',''),('매출이 {e1.p}에서 {e1.v}으로 줄었는데 무엇 때문입니까?','방향이 거꾸로'),('영업이익률이 {e1.p}에서 {e1.v}으로 늘었는데 무엇 때문입니까?','이름과 숫자가 어긋남'),('매출이 {e9.v}으로 늘었는데 무엇 때문입니까?','없는 자리표'),('매출이 120억 원으로 늘었는데 무엇 때문입니까?','숫자를 직접 씀'),('NVIDIA에 넣는 {e3.v} 계약은 언제 끝납니까, 다시 맺습니까?','증거에 없는 이름'),('HBM 검사 장비 {e3.v} 계약은 언제 매출로 잡힙니까?',''),('매출이 {e1.v}입니다. 지금 주가는 싼 편입니까?','투자 말'),('앞으로의 전망은 어떻게 보고 계십니까?','아무 회사나 되는 질문'),('매출이 {e1.v}으로 는 것은 값이 오른 때문입니다. 맞습니까?','까닭 단정')]:
    r_=llm.why_not(Z(q),J_['slots'],{m[1]:m[0] for m in re.finditer(r'^(e\d+) \|.*$',J_['user'],re.M)},J_['name']); ok(r_==w,(q,r_,w))
ok(llm.fill('{e1.v}로, {e2.v}이, {e1.p}는',J_['slots'])=='120억 원으로, 9.7%가, 100억 원은',llm.fill('{e1.v}로, {e2.v}이, {e1.p}는',J_['slots']))
for x in (None,[],{},{'questions':[None,3,{'q':5},{}]}): ok(llm.take(J_,x)[0]==[],'깨진 답')
print('통과',n,'가지,',len(fs),'곳, 가장 큰 파일',big)
