#!/usr/bin/env python3
"""표에서 글자 사이를 벌려 적은 이름("사 망", "임 대 료")을 붙인다. public/fact, findp.js 의 통째로 그런 글만. 다시만들기의 제품 자료 다음에 돈다."""
import glob,os,re
H=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../public');KEEP={'판 것','천 원','억 원','조 원','김 등'}
R=re.compile(r'"([가-힣](?: [가-힣]){1,6})"');n=0
def f(m):
    global n
    if m[1] in KEEP: return m[0]
    n+=1;return '"'+m[1].replace(' ','')+'"'
for p in glob.glob(H+'/fact/*.js')+[H+'/findp.js']:
    s=open(p).read();t=R.sub(f,s)
    if t!=s: open(p+'.새','w').write(t);os.replace(p+'.새',p)
print('띄어 적은 이름 붙임',n)
