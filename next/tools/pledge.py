#!/usr/bin/env python3
"""최대주주가 이 회사 주식을 담보로 맡긴 것('최대주주 변경을 수반하는 주식 담보제공 계약') → src/pledge.json
{co: {종목: {no, d 처음, l 마지막에 고친 날, w 맡긴 이, n 맡긴 주식, h 지금 지분율, z 담보를 다 잃으면, b 빌린 돈(억), e [[끝나는 날, 주식 수]…], o 날이 아닌 끝(원문)}}}
회사마다 가장 새 공시 하나. 거둔 것, 담보가 풀렸다고 적은 것, 뒤에 최대주주가 바뀐 곳은 뺀다. 판단하지 않고 공시의 칸만 옮긴다
python3 -B tools/pledge.py <events-doc-kr> [--show]"""
import gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); PUB = H + '/../public/evx/'
def num(s): z = re.sub(r'[^\d.]', '', s or ''); return float(z) if re.search(r'\d', z) else None
def day(s): m = re.search(r'(20\d\d)[-.년 ]+(\d{1,2})[-.월 ]+(\d{1,2})', s or ''); return f'{m[1]}{int(m[2]):02d}{int(m[3]):02d}' if m else ''
def read(t):
    i = max(m.start() for m in re.finditer(r'1\. 담보제공자', t)) if '1. 담보제공자' in t else 0; r = {'e': [], 'o': ''}
    # 같은 이름의 줄이 정정 칸에도 있으므로 마지막 '1. 담보제공자' 뒤만
    j = t.find('1. 담보제공자', max(0, t.rfind('주식 담보제공 계약 체결', 0, i))); x = t[j if j >= 0 else i:]; C = [[c.strip() for c in l.split('|')] for l in x.split('\n') if '|' in l]
    for c in C:
        k = ' '.join(c[:-1]); v = c[-1]
        if '명칭(성명' in k and 'w' not in r: r['w'] = re.sub(r'\((?:주|유)\)|㈜|주식회사', '', v).strip()
        if '공시일 현재' in k and '지분율' in k and 'h' not in r: r['h'] = num(v)
        if re.search('담보권 전부 실행', k) and '지분율' in k and 'z' not in r: r['z'] = num(v)
        if '채무(차입)금액 총액' in k and 'b' not in r: r['b'] = round((num(v) or 0) / 1e8, 1)
        if '누적 담보제공 주식 총수' in k and 'n' not in r: r['n'] = int(num(v) or 0)
    m = t.rfind('[개별 담보제공 계약에 관한 사항]'); col = None
    for l in t[m:].split('\n')[1:] if m >= 0 else []:
        c = [z.strip() for z in l.split('|')]
        if l.startswith('['): break
        if '종료일' in c: col = (c.index('종료일'), next((a for a, z in enumerate(c) if '담보제공주식수' in z.replace(' ', '')), None)); continue
        if col and len(c) > col[0] and re.fullmatch(r'\d+(?:-\d+)?', c[0]):
            d = day(c[col[0]]); s = int(num(c[col[1]]) or 0) if col[1] is not None else 0
            if d: r['e'].append([d, s])
            elif c[col[0]] not in ('', '-'): r['o'] = c[col[0]][:30]
    r['e'].sort(); return r
def main(dc, show=0):
    O, asof = {}, ''
    for f in sorted(os.listdir(PUB)):
        t = f[:-3]; s = open(PUB + f, encoding='utf8').read(); X = json.JSONDecoder().raw_decode(s[s.index(']=') + 2:])[0]; asof = X['d']; last = lambda i: (i.get('fix') or [[i['d']]])[-1][0]
        L = sorted([i for i in X['i'] if i['ty'] == 'pledge' and not i.get('off') and not i.get('u')], key=lambda i: max(last(i), i['d']))
        if not L: continue
        i = L[-1]; own = max([max(last(j), j['d']) for j in X['i'] if j['ty'] == 'own' and re.match('최대주주 변경$', j['t'])] or ['']); p = f'{dc}/{t}.json.gz'
        if own > max(last(i), i['d']) or not os.path.exists(p): continue
        d = json.loads(gzip.open(p).read()).get(i['no'])
        if not d: continue
        h = re.split(r'\n1\. 담보제공자', d[2])[0]
        if re.search(r'정정사유[^\n]*(?:해지|해제|상환|종료(?!일)|소멸)', h): continue
        r = read(d[2]); F = [(k, v) for k, v in json.loads(gzip.open(p).read()).items() if '담보제공계약해제' in re.sub(r'\s', '', v[1]) and k > i['no']]
        if F: continue   # 뒤에 담보를 풀거나 줄여 최대주주가 바뀔 까닭이 없어졌다고 알렸다 (2026-12-30: 19곳)
        if not r.get('h') or r.get('z') is None or r['z'] > r['h'] or not r.get('n'): continue
        O[t] = {'no': i['no'], 'd': i['old'] if len(str(i.get('old') or '')) == 8 else i['d'], 'l': max(last(i), i['d']), **r}; show and print(t, O[t])
    json.dump({'asof': asof, 'co': O}, open(H + '/../src/pledge.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print('최대주주 주식 담보', len(O), '곳, 끝나는 날이 앞에 있는 곳', sum(any(e[0] >= asof for e in r['e']) for r in O.values()))
if __name__ == '__main__': main(sys.argv[1].rstrip('/'), '--show' in sys.argv)
