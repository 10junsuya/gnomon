"""제품별 매출 (AI 두 개가 같게 읽고, 표의 합계까지 맞은 표만). 지금은 꺼 뒀어요: prorev.json 의 on 이 true 일 때만 화면에 나가요
켜는 때: 새 시험지 Z 에서 화면에 나갈 줄이 99% 넘게 맞고, 준수 님이 켜자고 할 때.
rev.json.gz = {회사: {'y': 해, 'tab': [{'tot': 합계, 'un': 단위, 'r': [[이름, 금액, 원문], ...]}]}}   (만드는 곳: r/pod/torev.py)"""
import json, gzip, os, re, prochk
H = os.path.dirname(os.path.abspath(__file__)); W = {'원': 1, '천원': 1e3, '만원': 1e4, '백만원': 1e6, '억원': 1e8, '조원': 1e12}
def num(s):
    s = re.sub(r'\s', '', str(s)); m = re.fullmatch(r'([△▲(-]?)([\d,]+(?:\.\d+)?)\)?', s)
    return None if not m else (-1 if m[1] else 1) * float(m[2].replace(',', ''))
def on(): 
    p = os.path.join(H, 'prorev.json'); return bool(os.environ.get('REV_ON') or os.path.exists(p) and json.load(open(p)).get('on') is True)
def load(rev=None):
    """회사 → 표 목록. 여기서 합계를 다시 더해 보고, 한 줄이라도 못 읽거나 안 맞으면 표를 통째로 버려요"""
    p = os.environ.get('REV_FILE') or os.path.join(H, 'rev.json.gz')
    if not on() or not os.path.exists(p): return {}
    rev = rev or prochk.revenue(os.path.join(H, os.environ.get('PROKR', '../public/prokr.js'))); out = {}
    for c, x in json.load(gzip.open(p, 'rt', encoding='utf-8')).items():
        T = []; R0 = rev(c, str(x['y']))
        for t in x['tab']:
            u = W.get(re.sub(r'\s', '', t['un'] or '')); v = [num(r[1]) for r in t['r']]; tot = num(t['tot'])
            if not u or not tot or tot <= 0 or len(v) < 2 or None in v or abs(sum(v) - tot) > max(len(v), abs(tot) * 1e-4) or len({r[0] for r in t['r']}) < len(v): continue
            k = tot * u / R0 if R0 else None
            if k and k > 1.6: continue   # 회사 매출보다 훨씬 큰 표: 단위를 잘못 적었거나 매출표가 아님
            T.append({'b': '전체' if k and abs(k - 1) < .01 else '', 't': round(tot * u / 1e8, 2), 'r': [[r[0], round(a * u / 1e8, 2), round(a / tot * 100, 1), r[2]] for r, a in zip(t['r'], v)], 'k': k or 0})
        T.sort(key=lambda t: (t['b'] != '전체', -t['k']))
        if T: out[c] = {'y': x['y'], 'tab': [{q: t[q] for q in 'btr'} for t in T[:1 if T[0]['b'] else 3]]}
    return out
