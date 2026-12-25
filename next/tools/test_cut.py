#!/usr/bin/env python3
"""칸 안에서 숨겨져 잘린 숫자와 날짜를 센다 (겹침 검사는 overflow:hidden 인 칸을 못 봐요). 브라우저로 봄.
python3 tools/test_cut.py <dist 폴더> [종목코드들]"""
import http.server, threading, functools, sys, re
from playwright.sync_api import sync_playwright
H = functools.partial(type('Q', (http.server.SimpleHTTPRequestHandler,), {'log_message': lambda *x: None}), directory=sys.argv[1])
S = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=S.serve_forever, daemon=True).start(); B = f'http://127.0.0.1:{S.server_port}/index.html?s=pro&p=co'
C = sys.argv[2:] or ['005930', '000660', '042660', '105560', '017390', '004980', '430690', '052220']
JS = '''()=>{const o=[];for(const e of document.querySelectorAll('.tmid td,.tmid th,.tmid td *,.tmid th *')){if(getComputedStyle(e).overflowX!='visible'&&e.clientWidth&&e.scrollWidth>e.clientWidth+1)o.push(e.textContent.trim().slice(0,40))}return o}'''
NUM = re.compile(r'^(최대 )?[−+(-]?[\d,.]+\)?(조|억|만|%p?|배|일|건|곳)?( [\d,.]+(억|만))?( 원)?$|^\d+월 \d+일$|^\d{2,4}[.\-]\d+')
bad = n = 0
with sync_playwright() as p:
    b = p.chromium.launch()
    for w in (1200, 1440):
        g = b.new_page(viewport={'width': w, 'height': 900})
        for u in ['&v=day'] + [f'#t={c}&v={v}' for c in C for v in ('num', 'ev', 'vs')]:
            g.goto('about:blank'); g.goto(B + u); g.wait_for_selector('.tmid table', timeout=20000); g.wait_for_timeout(500); n += 1
            x = [t for t in g.evaluate(JS) if NUM.match(t)]
            if x: bad += 1; print('떨어짐', w, u, x[:4])
    b.close()
print('화면', n, '떨어짐', bad); sys.exit(bad > 0)
