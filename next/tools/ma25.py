#!/usr/bin/env python3
"""지난해(2025년)에 산 큰 회사 → src/ma25.json {종목: [[이름, 산 날, 접수번호, 금액(억)]]}. 올해 산 회사는 newco.json 이 맡는다
1년 전 숫자에 산 뒤의 몇 달만 들어 있거나 아예 없는데 '많이 팔린 것입니까'라고 묻지 않으려고 쓴다 (웅진: 2025년 6월 13일 프리드라이프)
믿는 조건: 취득 공시가 끝났고(끝나는 날이 지났고 거둬들이지 않음), 값이 자기자본의 10% 이상, 올해 3분기보고서에 그 이름과 날(같은 달)이 함께 적힌 줄이 있거나 종속회사 목록에 이름이 있을 것
python3 -B tools/ma25.py <보고서 폴더>"""
import gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); EVX = H + '/../public/evx'
nm = lambda s: re.sub(r'\((?:주|유)\)|㈜|주식회사|\s|\(.*?\)', '', s or '')
SHOW = '--show' in sys.argv
def main(fl):
    s = open(H + '/../public/prokr.js', encoding='utf8').read(); P = json.JSONDecoder().raw_decode(s[s.index('{'):])[0]; O = {}; ie = P['cols'].index('eq'); q = P['Q'].index('2025Q3'); OV = json.load(open(H + '/../src/live.json', encoding='utf8'))['over']; Z = json.load(open(H + '/../src/newco.json', encoding='utf8'))['co']
    for f in sorted(os.listdir(EVX)):
        c = f[:-3]
        if c not in P['co'] or not os.path.exists(f'{fl}/{c}.txt.gz'): continue
        s = open(f'{EVX}/{f}', encoding='utf8').read(); X = json.JSONDecoder().raw_decode(s[s.index(']=') + 2:])[0]; o = P['co'][c]; j = q - o[6]; r = o[7][j] if 0 <= j < len(o[7]) else None; eq = r and r[ie]
        L = [i for i in X['i'] if i['ty'] == 'ma' and not i.get('off') and i['no'] not in OV and '20250101' <= (i.get('end') or '') <= '20251231' and i.get('amt') and eq and i['amt'] / 1e8 >= eq * .1 and '지분 취득' in i['t']]
        if not L: continue
        T = gzip.open(f'{fl}/{c}.txt.gz', 'rt', errors='replace').read().split('\n== ')[0].split('\n'); had = {nm(z['n']) for z in Z.get(c, {}).get('in', [])}; got = {}
        for i in sorted(L, key=lambda i: -i['amt']):
            n = nm(i['t'].split(' 지분')[0]); e = i['end']; own = next((float(m[0]) for k in i.get('raw', []) if len(k) > 1 and k[0] == '거래 뒤 지분율' and (m := re.search(r'[\d.]+', k[1]))), None)
            if len(n) < 3 or n in had or own is not None and own < 40 or re.search(r'홀딩스$|조합|펀드|사모|제\d+호|제[일이삼사]차$', n): continue
            d = re.compile(rf'2025[.\-년/ ]+0?{int(e[4:6])}[.\-월/ ]'); hit = next((l for l in T if n[:3] in l and len(l) < 1500 and n in nm(l) and d.search(l) and re.search('취득|편입|인수|결합', l) and not re.search('증자|추가 ?취득|출자전환|추가로|장내|신탁|설립하', l)), None)
            if hit and SHOW: print(c, n, e, '|', hit[max(0, hit.find(n[:3]) - 60):][:150])
            if hit and n not in got: got[n] = [i['t'].split(' 지분')[0].strip(), e, i['no'], round(i['amt'] / 1e8, 1)]
        if got: O[c] = list(got.values())[:2]
    json.dump(O, open(H + '/../src/ma25.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print('지난해 산 큰 회사', len(O), '곳')
if __name__ == '__main__': main(sys.argv[1])
