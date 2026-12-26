#!/usr/bin/env python3
"""칸 안에서 숨겨져 잘린 숫자와 날짜, 말줄임(…)으로 줄어든 짧은 말을 센다 (겹침 검사는 overflow:hidden 인 칸을 못 봐요). 브라우저로 봄.
24자가 넘는 말줄임은 긴 계약 이름 따위라 수만 적는다. 핵심 지표 표에서는 무엇이든 잘리면 떨어진다.
python3 tools/test_cut.py <dist 폴더> [종목코드들]"""
import http.server, threading, functools, sys, re
from playwright.sync_api import sync_playwright
H = functools.partial(type('Q', (http.server.SimpleHTTPRequestHandler,), {'log_message': lambda *x: None}), directory=sys.argv[1])
S = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=S.serve_forever, daemon=True).start(); B = f'http://127.0.0.1:{S.server_port}/index.html?s=pro&p=co'
C = sys.argv[2:] or ['005930', '000660', '042660', '105560', '017390', '004980', '430690', '052220', '112610', '099750', '036420']
JS = '''()=>{const o=[];for(const e of document.querySelectorAll('.tmid *')){const st=getComputedStyle(e);if(st.overflowX=='visible'||!e.clientWidth||e.scrollWidth<=e.clientWidth+1||st.overflowX=='auto'||st.overflowX=='scroll')continue;const dots=st.textOverflow=='ellipsis';if(!dots&&!e.closest('td,th'))continue;o.push([e.textContent.trim(),dots,!!e.closest('.sn')])}return o}'''
NUM = re.compile(r'^(최대 )?[−+(-]?[\d,.]+\)?(조|억|만|%p?|배|일|건|곳)?( [\d,.]+(억|만))?( 원)?$|^\d+월 \d+일$|^\d{2,4}[.\-]\d+')
bad = n = long = 0
with sync_playwright() as p:
    b = p.chromium.launch()
    for w in (1200, 1440, 1920):
        g = b.new_page(viewport={'width': w, 'height': 900})
        for u in ['&v=day'] + [f'#t={c}&v={v}' for c in C for v in ('sum', 'num', 'ev', 'vs')]:
            g.goto('about:blank'); g.goto(B + u); g.wait_for_selector('.tmid table', timeout=20000); g.wait_for_timeout(900); n += 1
            R = g.evaluate(JS); x = [t[:40] for t, d, k in R if NUM.match(t) or k or d and len(t) <= 24]; long += sum(d and len(t) > 24 for t, d, k in R)
            if x: bad += 1; print('떨어짐', w, u, x[:4])
    b.close()
print('화면', n, '긴 말줄임', long, '떨어짐', bad); sys.exit(bad > 0)
