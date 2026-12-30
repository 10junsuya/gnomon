#!/usr/bin/env python3
"""그물(두뇌의 답을 조건으로 바로잡는 규칙) 얼린 판 → src/net/. 규칙은 한 글자도 고치지 않고, 자료와 엔진을 가져오는 줄만 앱의 것으로 바꾼다
python3 -B tools/netmake.py <얼린12 폴더> <filler 가 든 check.mjs>      시험: node tools/test_net.mjs
앱은 아직 부르지 않는다(두뇌 서버가 없음). 쓰는 법은 src/net/index.js"""
import sys, os, re, hashlib
IN, CK = sys.argv[1:3]; OUT = os.path.dirname(os.path.abspath(__file__)) + '/../src/net/'; os.makedirs(OUT, exist_ok=True)
NM = {'옮기기': 'move', '이음': 'link', '다듬기': 'trim', '살핌': 'watch', '지표말': 'metric', 'words': 'words', 'idi': 'idi', 'evid': 'evid', 'code': 'code'}; H = {}
def put(s, a, b, n=1):
    assert s.count(a) == n, (s.count(a), a[:100]); return s.replace(a, b)
def cut(s, a, b, new=''):
    i = s.index(a); j = s.index(b, i) + len(b); return s[:i] + new + s[j:]
for ko, en in NM.items():
    s = open(f'{IN}/{ko}.mjs', encoding='utf8').read(); H[en] = hashlib.sha256(s.encode()).hexdigest()[:12]
    if en == 'move':
        s = cut(s, "const W=process.env.RULE", "process.env.PROSEEK||=W+'src/proseek.js';")
        s = put(s, "S=await import(W+'src/proseek.js')", "S=await import('../proseek.js')"); s = put(s, "await import(W+'src/proseekname.js')", "await import('../proseekname.js')"); s = put(s, "await import(W+'src/proseekco.js')", "await import('../proseekco.js')")
        s = put(s, "await import('../seek2/check.mjs')", "await import('./filler.js')"); s = put(s, "await import(W+'src/proseekfact.js')", "await import('../proseekfact.js')"); s = put(s, "await import(W+'src/proseekwhy.js')", "await import('../proseekwhy.js')"); s = put(s, "namejs:W+'src/proseekname.js',", "same9:SAME9,"); s = put(s, "import {linker} from", "import {SAME9} from '../proseekname.js';import {linker} from")
        s = re.sub(r'process\.env\.\w+', 'undefined', s)
    if en == 'link':
        s = put(s, "import fs from 'fs';", ''); s = put(s, "[...(/const SAME9 = (\\[\\[[\\s\\S]*?\\]\\]);/.exec(fs.readFileSync(namejs,'utf8'))?.[1]||'').matchAll(/'([^']+)'/g)].map(m=>m[1])", 'same9.flat()'); s = s.replace('namejs', 'same9')
    if en == 'watch':
        s = put(s, "import fs from 'fs';", "import WT from './words.json' with {type: 'json'};"); s = cut(s, 'const WT=JSON.parse(', "'utf8'));"); s = re.sub(r'process\.env\.\w+', 'undefined', s)
    if en == 'evid': s = cut(s, "if(process.argv[1]?.endsWith('evid.mjs'))", '\n') if s.rstrip().count('\n') and '\n' in s[s.index("if(process.argv[1]?"):] else s[:s.index("if(process.argv[1]?")]
    if en == 'code':
        s = cut(s, "export const APP=process.env", "\n"); s = cut(s, "export const {X:XF}=await import(", "'tools/seek_load.mjs'));", "import {X as XF} from './x.js';import * as S from '../proseek.js';import * as CO from '../proseekco.js';export {XF};")
        s = cut(s, "const S=await import(APP);", "catch{}", "const NAMES9=CO.namesOf,CANON9=CO.canon,called0=CO.called,NAY9=CO.NAY||[];")
        s = cut(s, "try{const fs=await import('fs'),os=", "e.message);}"); s = cut(s, "try{const fs=await import('fs'),s=fs.readFileSync(APP", "e.message);}")
        s = re.sub(r'process\.env\.\w+', 'undefined', s)
    for k, v in NM.items(): s = s.replace(f"'./{k}.mjs'", f"'./{v}.js'")
    left = [z for z in re.findall(r"process\.\w+|readFileSync|\bfs\.|APP\b|/tmp/|\.mjs", s)]
    if left: print('남은 것', en, left)
    open(OUT + en + '.js', 'w', encoding='utf8').write(f'// 그물 {os.path.basename(IN.rstrip("/"))} 의 {ko}.mjs ({H[en]}). tools/netmake.py 가 옮겼다. 여기서 고치지 말 것\n' + s)
c = open(CK, encoding='utf8').read(); L = {k: next(l for l in c.split('\n') if l.startswith(k)) for k in ('const FILL=', 'const J=', 'export const filler=')}
open(OUT + 'filler.js', 'w', encoding='utf8').write("// 뜻이 없는 군말인가 (tools/netmake.py)\nconst N=x=>String(x||'').replace(/\\s+/g,'');\n" + '\n'.join(L.values()) + '\n')
open(OUT + 'words.json', 'w', encoding='utf8').write(open(f'{IN}/말표.json', encoding='utf8').read())
open(OUT + 'x.js', 'w', encoding='utf8').write("// 앱의 자료 {P, F, W, table}. index.js 가 그물을 받기 전에 넣는다\nexport let X = null; export const setX = x => { X = x; };\n")
open(OUT + 'index.js', 'w', encoding='utf8').write("""// 그물: 두뇌(말을 코드로 옮기는 모델)의 답을 앱의 조건으로 바로잡는다. 두뇌 서버가 아직 없어 화면은 부르지 않는다 (ON 이 false)
//   const net = await netOf(X); const r = net.answer(문장, 두뇌가 낸 글) → {c 조건, see 표, go 회사 보기, lost 못 읽은 말, nay 안내, asks 되묻기, how 알림, hold 멈춤} 또는 null(답이 깨짐: 규칙이 읽은 답을 쓴다)
//   X 는 ProSeek 이 쓰는 {P, F, W, table} 그대로. 엔진은 앱의 proseek.js 하나뿐이다
export const ON = false;
let it = null, of = null;
export async function netOf(X) { if (it && of === X.F) return it; const {setX} = await import('./x.js'), {tie} = await import('../proseek.js'); setX(tie(X)); of = X.F; const m = await import('./move.js'); return it = {answer: (q, raw) => { try { return m.brain2(q, raw); } catch { return null; } }, raw: m.brain2, S: m.S}; }
""")
print('옮김', {k: v for k, v in H.items()})
