#!/usr/bin/env python3
"""소문이나 보도에 대한 회사의 답 가운데 인수, 매각이 어디까지 왔는지 적은 문장 → src/rumor.json {접수번호: [문장, 1 이면 이미 한 일(양해각서, 인수의향서, 우선협상, 추진 중, 중단)이 있음]}. 같은 일의 답은 가장 새것 하나만
회사가 적은 말을 그대로 옮긴다(200자 안). 읽는 곳: src/topev.js, src/over2.js (한국카본 케이조선)
python3 -B tools/rumor.py <events-doc-kr>    시험: --test"""
import glob, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__))
ACT = re.compile(r'인수의향서|양해각서|우선협상|본입찰|예비입찰|주식매매계약|컨소시엄|인수를? ?(?:추진|검토|중단)|매각을? ?(?:추진|검토|중단)|인수에|매각에'); HARD = re.compile(r'종료하고|인수의향서|양해각서|우선협상|주식매매계약|추진 ?중에? ?있|중단하|종료|철회|체결')
def say(x):
    b = re.sub(r'\s+', ' ', x.split('|')[-1] if False else x); k = max(b.find('해명내용'), b.find('2. 내용')); b = b[max(k, 0):]; out = []
    for s in re.split(r'(?<=[다음함임])\.\s?|\s\|\s', b):
        s = re.sub(r'^(?:4\. 풍문[^|]*|[-\s]+|\d\)?\.? )+', '', s.strip()).strip(' -')
        if re.search(r'당사|동사|확인하였|(?:하였|했)습니다$', s) and not re.search(r'본 공시는|재공시|보도한|보도된 내용에 대한|보도내용|기사에 따르면|기사가|^\[|이에 따라|이러한 방안|^다만', s) and ACT.search(s) and 20 < len(s) <= 200 and s not in out: out.append(s)
    out.sort(key=lambda s: not HARD.search(s)); return [out[0], int(bool(HARD.search(out[0])) and not re.search('하지 않기로|검토하였으나|검토한 바|중단하기로', out[0]))] if out else None
if '--test' in sys.argv:
    z = say("4. 풍문 또는 보도의 내용에 대한 해명내용\n본 공시는 보도에 대한 해명공시(미확정)입니다. 당사는 태광산업과 컨소시엄을 구성하여 인수의향서(LOI)를 매각주관사에 제출하였으며, 양해각서를 체결하였습니다. 확정되는 시점에 재공시하겠습니다."); assert z and z[1] == 1 and z[0].startswith('당사는 태광산업'), z
    print('보도에 대한 답 시험 맞음'); sys.exit()
O = {}
for p in sorted(glob.glob(sys.argv[1] + '/*.json.gz')):
    f = f'{H}/../public/evx/{os.path.basename(p)[:6]}.js'
    if not os.path.exists(f): continue
    s = open(f, encoding='utf8').read(); L = [i for i in json.JSONDecoder().raw_decode(s[s.index(']={') + 2:])[0]['i'] if i['ty'] == 'etc' and re.search(r'(?:보도|풍문|물음)[^,]{0,12}(?:대한|답)', i['t']) and i['d'] >= '20260701' and not i.get('off')]
    if not L: continue
    D = json.load(gzip.open(p)); had = set()
    for i in sorted(L, key=lambda i: (i['d'], i['no']), reverse=True):
        k = re.sub(r'[^가-힣A-Za-z0-9]', '', i['t'].split(',', 1)[-1])[:12]
        if k in had: continue
        z = say(D[i['no']][2]) if i['no'] in D and D[i['no']][2] else None
        if z: O[i['no']] = z; had.add(k)
json.dump(O, open(H + '/../src/rumor.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print('보도에 대한 답', len(O), '이미 한 일', sum(z[1] for z in O.values()))
