#!/usr/bin/env python3
"""고객과 매입처의 옛 이름, 한글로 풀어 적은 이름을 지금 이름과 종목코드로 잇는다. custwas.py 와 같은 자리에서 돌린다 (public/fact/*.js 를 고쳐 쓴다)
① 코드가 빈 상장사(한국항공우주산업 → 047810)에 코드를 넣어 그 회사 화면으로 갈 수 있게 ② 같은 곳을 옛 이름과 새 이름으로 두 번 적은 줄(현대삼호중공업, HD현대삼호)을 하나로 ③ 자기 옛 이름(LIG디펜스앤에어로스페이스의 LIG넥스원)을 고객에서 뺀다
python3 -B tools/custname.py [--dry]"""
import collections, glob, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); PUB = H + '/../public'; dec = json.JSONDecoder().raw_decode
nk = lambda n: re.sub(r'\(주\)|㈜|주식회사|\(.*?\)|[\s.,]', '', n).lower()
# 이름을 바꿨거나 앱의 이름과 다르게 적는 상장사
CO = {'047810': '한국항공우주산업 한국항공우주 KAI 한국항공우주산업(KAI)', '079550': 'LIG넥스원 엘아이지넥스원 LIG디펜스앤에어로스페이스 엘아이지디펜스앤에어로스페이스 LIGD&A 엘아이지디펜스앤드에어로스페이스', '028050': '삼성엔지니어링 삼성이앤에이 삼성E&A', '042660': '대우조선해양 한화오션', '329180': '현대중공업 HD현대중공업 에이치디현대중공업', '006400': '삼성에스디아이 삼성SDI', '035420': '네이버 NAVER', '010950': '에쓰-오일 에쓰오일 S-OIL', '375500': '디엘이앤씨 디엘이엔씨 DL이앤씨', '014790': '에이치엘디앤아이한라 한라건설 HL디앤아이한라 HLD&I한라', '000660': 'SKhynix SK하이닉스 에스케이하이닉스', '052690': '한국전력기술 한전기술', '012450': '한화에어로스페이스 한화디펜스 한화테크윈', '034020': '두산중공업 두산에너빌리티', '003670': '포스코케미칼 포스코퓨처엠', '047050': '포스코대우 포스코인터내셔널 대우인터내셔널', '022100': '포스코ICT 포스코DX 포스코아이씨티', '066570': '엘지전자 LG전자', '034220': '엘지디스플레이 LG디스플레이', '011070': '엘지이노텍 LG이노텍', '051910': '엘지화학 LG화학', '373220': '엘지에너지솔루션 LG에너지솔루션', '032640': '엘지유플러스 LG유플러스', '017670': '에스케이텔레콤 SK텔레콤', '011790': '에스케이씨 SKC', '047040': '대우건설', '006360': '지에스건설 GS건설', '030200': '케이티 KT', '015760': '한국전력공사 한국전력 한전', '036460': '한국가스공사 가스공사', '005380': '현대자동차 현대차', '000270': '기아 기아자동차', '012330': '현대모비스', '005930': '삼성전자', '009150': '삼성전기', '064350': '현대로템', '267260': '현대일렉트릭앤에너지시스템 현대일렉트릭 HD현대일렉트릭', '010620': '현대미포조선 HD현대미포', '042670': '두산인프라코어 현대두산인프라코어 HD현대인프라코어', '018260': '삼성에스디에스 삼성SDS', '272210': '한화시스템', '009830': '한화솔루션 한화케미칼', '021240': '코웨이 웅진코웨이', '282330': '비지에프리테일 BGF리테일', '139480': '이마트', '302440': '에스케이바이오사이언스 SK바이오사이언스', '096770': '에스케이이노베이션 SK이노베이션'}
# 상장하지 않은 곳의 옛 이름 → 지금 이름
OFF = {'HD현대삼호': '현대삼호중공업 HD현대삼호 에이치디현대삼호', '포스코이앤씨': '포스코건설 포스코이앤씨', '국가철도공단': '한국철도시설공단 국가철도공단', 'SK온': 'SK온 에스케이온', 'SK에코플랜트': '에스케이에코플랜트 SK에코플랜트 SK건설 에스케이건설', '서울주택도시개발공사': '서울주택도시공사 서울주택도시개발공사', '한국지엠': '한국지엠 한국GM', 'SK실트론': 'SK실트론 에스케이실트론', 'GS칼텍스': 'GS칼텍스 지에스칼텍스', 'GS파워': 'GS파워 지에스파워', 'SK쉴더스': '에스케이쉴더스 SK쉴더스'}
OLD = {'lig넥스원', '엘아이지넥스원', '대우조선해양', '현대중공업', '현대삼호중공업', '포스코건설', '한국철도시설공단', '삼성엔지니어링', '한화디펜스', '한화테크윈', '두산중공업', '포스코케미칼', '포스코대우', '포스코ict', '서울주택도시공사', '현대미포조선', '두산인프라코어', '현대두산인프라코어', 'sk건설', '에스케이건설', '현대일렉트릭앤에너지시스템', '대우인터내셔널'}
A = {nk(w): (c, None) for c, s in CO.items() for w in s.split(' ')}; A.update({nk(w): ('', c) for c, s in OFF.items() for w in s.split(' ')})
def main(dry):
    s = open(PUB + '/prokr.js', encoding='utf8').read(); P = dec(s[s.index('{'):])[0]; NAME = {nk(v[0]): t for t, v in P['co'].items()}; n = collections.Counter()
    def look(name, code):
        k = nk(name) + ''.join(re.findall(r'\([^)]*(?:중국|China|상해|북경|미국|인도|베트남|America|Vietnam|India)[^)]*\)', name)); a = A.get(k); c = code or (a and a[0]) or NAME.get(k) or ''; c = c if c in P['co'] else code
        return c, (c or (a and a[1]) or k), k in OLD, (P['co'][c][0] if c in P['co'] else a and a[1])
    for f in sorted(glob.glob(PUB + '/fact/*.js')):
        t = os.path.basename(f)[:-3]; x = open(f, encoding='utf8').read(); a = x.index(']=') + 2; F, e = dec(x[a:]); old = json.dumps(F); G = collections.OrderedDict()
        for c in F.get('cust') or []:
            code, key, was, new = look(c[0], c[1])
            if code == t: n['자기 이름을 뺌'] += 1; dry and print('자기', t, c[0]); continue
            if code and not c[1]: n['고객에 코드를 넣음'] += 1; c[1] = code
            if key in G:
                g, w0 = G[key]; n['고객 두 줄을 한 줄로'] += 1; dry and print('합침', t, g[0], '+', c[0])
                for i in (2, 3, 4): g[i] = (g[i] or []) + [z for z in (c[i] or []) if z not in (g[i] or [])]
                if len(c) > 5 and len(g) < 6: g.append(c[5])
                if w0 and not was: g[0] = c[0]; G[key][1] = False
            else: G[key] = [c, was]
        for c, was in G.values():
            if was: c[0] = look(c[0], c[1])[3] or c[0]
        if F.get('cust'): F['cust'] = [c for c, _ in G.values()]
        for B in (F.get('buy') or [], (F.get('bq') or {}).get('r') or []):
            for b in B:
                for z in b.get('s') or []:
                    if not z[1] and (c := look(z[0], '')[0]) and c != t: z[1] = c; n['매입처에 코드를 넣음'] += 1
        for k in ('tu', 'tc', 'kc'):
            for z in (F.get(k) or {}).get('r') or []:
                if z[1] == '' and (c := look(z[0], '')[0]) and c != t: z[1] = c; n['글에 적힌 이름에 코드를 넣음'] += 1
        if F.get('tc'): F['tc']['r'] = [z for z in F['tc']['r'] if z[1] != t and look(z[0], '')[0] != t]; F['tc']['r'] or F.pop('tc')
        if not dry and json.dumps(F) != old: open(f, 'w', encoding='utf8').write(x[:a] + json.dumps(F, ensure_ascii=False, separators=(',', ':')) + x[a + e:])
    print(dict(n))
if __name__ == '__main__': main('--dry' in sys.argv)
