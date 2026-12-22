"""새 그림을 한 장에 모아 봐요: python3 sheet.py lhx out.png"""
import sys, json, importlib
from playwright.sync_api import sync_playwright as P
A = {}
for m in sys.argv[1].split(','): A.update(importlib.import_module(m).A)
css='.art{fill:none;stroke:#e8ecf4;stroke-width:1;stroke-linecap:round;stroke-linejoin:round}.art .a{stroke:#f3b32b}.art .t{stroke-width:.55;opacity:.8}'
h='<style>body{margin:0;background:#141a26;font:12px sans-serif;color:#9aa6bd;display:grid;grid-template-columns:repeat(5,1fr);gap:8px;padding:10px;width:1500px}div{border:1px solid #2b3446;padding:4px}svg{width:285px;height:190px}'+css+'</style>'
for k,v in A.items(): h+=f'<div>{k} {len(v)}<svg class=art viewBox="0 0 120 80">{v}</svg></div>'
open('/tmp/newui/s.html','w').write(h)
with P() as p:
    b=p.chromium.launch(); g=b.new_page(viewport={'width':1530,'height':600}); g.goto('file:///tmp/newui/s.html'); g.screenshot(path=sys.argv[2],full_page=True)
