"""노몬 앱이 날마다 받는 지표와 일정(data/macro.json, views.json, events.json)을 새 화면(src/macro.json)으로 옮긴다.
쓰는 법: next 폴더에서 python3 scripts/macro-sync.py [자료 폴더]. 이름, 풀이 글은 그대로 두고 숫자와 날짜만 바꾼다."""
import json, sys, pathlib
N = pathlib.Path(__file__).resolve().parents[1]; D = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else N.parent / 'data'
R = lambda p: json.loads(p.read_text(encoding='utf-8'))
new, ev, vw, old = R(D/'macro.json'), R(D/'events.json'), R(D/'views.json'), R(N/'src/macro.json')
for k, o in old['ind'].items():
    x = new['ind'].get(k)
    if not x: continue
    if 'now' in x: o['now'], o['chg'] = x['now'], x['chg']
    else: o['last'] = {'a': x['a'], 'f': None, 'p': x['p']}
    o['asof'] = x['asof']; o['srcSeries'] = x['src']
    if x.get('ref'): o['ref'] = x['ref']
    if x.get('next') and o.get('next'): o['next'] = [x['next'], *o['next'][1:]]
    s = (x.get('series') or [])[-36:]
    if s: o['series'] = [v for _, v in s]; o['s0'], o['s1'] = s[0][0], s[-1][0]
    v = vw['ind'].get(k)
    if v: o['view'] = {'lead': v['lead'], 'points': v['points'], 'rel': v['rel'], 'items': [[i['t'], i['src'], i['url'], i.get('d', '')] for i in v['items']]}
short = {(e['d'], e['title']): e.get('short') for e in old['events']}
def one(e):
    r = {a: e[a] for a in ('d', 't', 'type', 'title', 'when', 'q', 'what', 'watch', 'src', 'done') if e.get(a)}
    if (e.get('card') or {}).get('sum'): r['sum'] = e['card']['sum']
    if short.get((e['d'], e['title'])): r['short'] = short[(e['d'], e['title'])]
    return r
old['events'] = [one(e) for e in ev]; old['gen'] = new['generated_at_kst']; old['viewsAt'] = vw['updated_kst']
(N/'src/macro.json').write_text(json.dumps(old, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
print(old['gen'], '지표', len(old['ind']), '일정', len(old['events']))
