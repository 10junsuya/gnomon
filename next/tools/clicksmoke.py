#!/usr/bin/env python3
"""눌러 보는 검사: python3 tools/clicksmoke.py [dist]   화면마다 누를 것(단추, 줄, 칸)을 골고루 눌러 보고, 화면이 비거나 오류가 나면 멈춘다. 묶은 뒤 꼭 돌린다"""
import http.server, threading, functools, sys, os, random
from playwright.sync_api import sync_playwright as PW
D = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else 'dist'); N = int(os.environ.get('N', 14)); random.seed(int(os.environ.get('SEED', 7)))
H = functools.partial(type('Q', (http.server.SimpleHTTPRequestHandler,), {'log_message': lambda *x: None}), directory=D); S = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=S.serve_forever, daemon=True).start()
B = f'http://127.0.0.1:{S.server_port}/index.html'
U = ['?s=pro&p=co&v=day', '?s=pro&p=co&v=find'] + [f'?s=pro&p=co#t={t}&v={v}' for t in ('009150', '055550', '317870') for v in ('sum', 'prod', 'num', 'chain', 'ev', 'vs', 'ask')] + ['?s=pro&p=ind', '?s=pro&p=ind&i=ship', '?s=pro&p=ind&i=bank']
SEL = 'main button, main td, main li, main tr, section button, section td, aside button, .term button, .term td'
bad = 0; n = 0
with PW() as p:
    b = p.chromium.launch()
    for u in U:
        g = b.new_page(viewport={'width': 1440, 'height': 900}); err = []; g.on('pageerror', lambda x: err.append(str(x)[:160])); g.goto(B + u); g.wait_for_timeout(1800)
        k = g.evaluate("s=>{let i=0;document.querySelectorAll(s).forEach(e=>{const r=e.getBoundingClientRect();if(r.width>8&&r.height>8&&r.top<4000&&!/엑셀|다시 열기|파일/.test(e.innerText))e.dataset.ck=i++});return i}", SEL)
        for i in (range(min(60, k)) if 'v=day' in u else random.sample(range(k), min(N, k))):
            t = g.evaluate("i=>{const e=document.querySelector('[data-ck=\"'+i+'\"]');if(!e)return null;const t=(e.innerText||e.ariaLabel||'').slice(0,30);e.scrollIntoView({block:'center'});e.click();return t}", i)
            if t is None: continue
            n += 1; g.wait_for_timeout(120); L = g.evaluate("[document.body.innerText.trim().length,!!document.querySelector('.safe')]")
            if err or L[0] < 60 or L[1]: bad += 1; print('멈춤', u, repr(t), err[:1], L); g.goto('about:blank'); g.goto(B + u); g.wait_for_timeout(1500); err.clear(); g.evaluate("s=>{let i=0;document.querySelectorAll(s).forEach(e=>{const r=e.getBoundingClientRect();if(r.width>8&&r.height>8&&r.top<4000)e.dataset.ck=i++})}", SEL)
        g.close()
print(f'눌러 본 것 {n}, 멈춘 것 {bad}'); sys.exit(1 if bad else 0)
