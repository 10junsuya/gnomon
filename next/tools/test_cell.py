#!/usr/bin/env python3
"""제품과 공급망 탭을 모든 회사에서 1200, 1440, 1920 폭으로 열어 표의 칸을 재요. 브라우저로 봄. AI 없음, 두 창으로 20분쯤.
떨어짐: 숫자 칸이나 단위 칸이 두 줄로 쪼개짐 / 이름이 두 줄을 넘음 / 줄마다 칸 수가 머리와 다름 / 숫자 칸의 오른쪽 끝이 머리와 어긋남 / 표나 칸이 옆으로 넘침 / undefined, NaN
python3 tools/test_cell.py <dist 폴더> [종목코드들 또는 전체 또는 '3/8'(여덟 가운데 셋째 몫)]"""
import http.server, threading, functools, os, sys, re, json
from playwright.sync_api import sync_playwright
H = functools.partial(type('Q', (http.server.SimpleHTTPRequestHandler,), {'log_message': lambda *x: None}), directory=sys.argv[1])
S = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=S.serve_forever, daemon=True).start(); B = f'http://127.0.0.1:{S.server_port}/index.html?s=pro&p=co'
A = sys.argv[2:]; C = sorted(f[:6] for f in os.listdir(os.path.join(sys.argv[1], 'fact')) if f.endswith('.js'))
if A and re.fullmatch(r'\d+/\d+', A[0]): k, m = map(int, A[0].split('/')); C = C[k - 1::m]
elif A: C = A
JS = r'''()=>{const o=[],M=document.querySelector('.tmid');if(!M)return ['화면 없음'];
const lines=e=>{const r=document.createRange();r.selectNodeContents(e);const t=[];for(const q of r.getClientRects())if(q.width>1&&!t.some(y=>Math.abs(y-q.top)<q.height*.6))t.push(q.top);return t.length};
if(/undefined|NaN|\[object/.test(M.textContent))o.push('빈 값 글자');
for(const T of M.querySelectorAll('table.ft')){const P=T.parentElement.getBoundingClientRect(),R=T.getBoundingClientRect();if(R.right>P.right+1.5)o.push('표가 넘침 '+Math.round(R.right-P.right));
 const n=r=>[...r.cells].reduce((s,c)=>s+c.colSpan,0),W=n(T.tBodies[0].rows[0].classList.contains('g')&&T.tBodies[0].rows[1]||T.tBodies[0].rows[0]);const hw=Math.max(...[...T.tHead.rows].map(n));if(T.tHead.rows.length===1&&hw!==W)o.push('머리와 칸 수 다름 '+hw+' '+W);
 const right={};for(const r of T.tBodies[0].rows){if(n(r)!==W)o.push('칸 수 '+n(r)+' '+W+' '+r.textContent.slice(0,30));let k=0;for(const c of r.cells){const x=c.getBoundingClientRect(),t=c.textContent.trim();
  if(c.tagName==='TD'&&!r.classList.contains('g')){(right[k]=right[k]||x.right);if(Math.abs(right[k]-x.right)>1)o.push('세로로 어긋남 '+t.slice(0,20));
   if(t&&!c.classList.contains('t')){const w=lines(c);if(w>1&&!c.classList.contains('w'))o.push('쪼개짐 '+t.slice(0,24));const q=document.createRange();q.selectNodeContents(c);const z=q.getBoundingClientRect();if(z.right>x.right+1||z.left<x.left-1)o.push('글이 칸 밖 '+t.slice(0,24))}}
  else if(c.tagName==='TH'&&c.querySelector('.l2')&&!r.classList.contains('on')&&c.querySelector('.l2').getBoundingClientRect().height>46)o.push('이름이 세 줄 '+t.slice(0,30));k+=c.colSpan}}}
for(const e of M.querySelectorAll('.ch h2,.ch b,.ch em,.ch .n'))if(e.offsetParent&&e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).overflowX==='visible'&&getComputedStyle(e).display!=='inline')o.push('공급망 넘침 '+e.textContent.slice(0,24));
if(M.querySelector('.ch')&&M.scrollWidth>M.clientWidth+1)o.push('가로로 넘침');return o}'''
bad = n = 0; W3 = (1200, 1440, 1920)
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page(viewport={'width': 1200, 'height': 900}); er = []; g.on('pageerror', lambda e: er.append(str(e)[:120])); g.goto(B + f'#t={C[0]}&v=prod'); g.wait_for_selector('.tmid', timeout=20000); g.wait_for_timeout(1200)
    for i, c in enumerate(C):
        if i and i % 250 == 0: g.goto('about:blank'); g.goto(B + f'#t={c}&v=prod'); g.wait_for_selector('.tmid', timeout=20000); g.wait_for_timeout(800)
        for v in ('prod', 'chain'):
            g.evaluate(f"location.hash='t={c}&v={v}'")
            try: g.wait_for_function(f"window.PROFACT&&window.PROFACT['{c}']&&document.querySelector('.tmid')&&(document.querySelector('.tmid .fx,.tmid .ch,.tmid .tnone,.tmid .fno,.tmid table'))", timeout=6000)
            except Exception: pass
            g.wait_for_timeout(60); g.evaluate("()=>{for(let k=0;k<4;k++){document.querySelectorAll('.tmid .fmore').forEach(b=>b.click())}document.querySelectorAll('.tmid details').forEach(d=>d.open=true)}"); g.wait_for_timeout(40)
            for w in W3:
                g.set_viewport_size({'width': w, 'height': 900}); R = g.evaluate(JS); n += 1
                if er: R = R + ['오류 ' + er[0]]; er.clear()
                if R: bad += 1; print('떨어짐', c, v, w, len(R), R[:3], flush=True)
    b.close()
print('화면', n, '회사', len(C), '떨어짐', bad); sys.exit(bad > 0)
