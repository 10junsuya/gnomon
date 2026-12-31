#!/usr/bin/env python3
"""관세청 품목별 국가별 수출입실적(공공데이터포털 15100475)에서 달마다 수출 금액과 무게를 받아요.
이용허락범위 제한 없음. 열쇠는 환경변수 DATA_GO_KR_KEY 로만 받고 어디에도 적지 않아요.
나오는 것: data/kr_export.json {품목코드: {n, m: {'202611': [수출 달러, 수출 kg]}, c: {나라: {달: [달러, kg]}}}}"""
import functools
print = functools.partial(print, flush=True)
import datetime, json, os, pathlib, sys, time, urllib.error, urllib.parse, urllib.request, xml.etree.ElementTree as ET
KEY = urllib.parse.unquote(os.environ.get('DATA_GO_KR_KEY', '').strip()); URL = 'https://apis.data.go.kr/1220000/nitemtrade/getNitemtradeList'; OUT = pathlib.Path('data/kr_export.json')
HS = {'8542321010': 'D램', '8542321030': '플래시 메모리', '8542323000': '복합구조칩(HBM 포함)', '852351': 'SSD 등 저장장치', '854231': '프로세서와 컨트롤러', '8542': '집적회로 전체', '8486': '반도체 제조 장비'}
CN = {'US': '미국', 'CN': '중국', 'TW': '대만', 'HK': '홍콩', 'VN': '베트남', 'SG': '싱가포르', 'MY': '말레이시아', 'JP': '일본', 'IN': '인도', 'PH': '필리핀', 'NL': '네덜란드', 'DE': '독일'}
hide = lambda s: str(s).replace(KEY, '***').replace(urllib.parse.quote(KEY, safe=''), '***') if KEY else str(s)
T = []; BEG = time.time()
def call(a, b, hs, cc=''):
    q = {'serviceKey': KEY, 'strtYymm': a, 'endYymm': b, 'hsSgn': hs}
    if cc: q['cntyCd'] = cc
    for i in range(4):
        try:
            t0 = time.time(); t = urllib.request.urlopen(URL + '?' + urllib.parse.urlencode(q), timeout=30).read().decode('utf-8', 'replace'); T.append(time.time() - t0); r = ET.fromstring(t)
            code = r.findtext('.//resultCode') or r.findtext('.//returnReasonCode') or '?'
            if code not in ('00', '0'): raise RuntimeError(f"코드 {code} {r.findtext('.//resultMsg') or r.findtext('.//returnAuthMsg') or r.findtext('.//errMsg')}")
            return [{c.tag: (c.text or '').strip() for c in x} for x in r.iter('item')]
        except urllib.error.HTTPError as e: err = f'HTTP {e.code} {e.read()[:160]!r}'
        except Exception as e: err = f'{type(e).__name__} {e}'
        time.sleep(3 * (i + 1))
    raise SystemExit(f'받지 못함 {hs} {cc} {a}~{b}: {hide(err)}')
def add(D, rows, hs):
    """달마다 더한다. 합계 줄(총계)은 견주는 데만 쓴다"""
    s = {}; tot = None
    for x in rows:
        m = x.get('year', '').replace('.', '')
        if not (m.isdigit() and len(m) == 6): tot = [int(x.get('expDlr') or 0), int(x.get('expWgt') or 0)]; continue
        if not x.get('hsCd', '').startswith(hs): raise SystemExit(f'다른 품목이 옴 {hs} {x.get("hsCd")}')
        v = s.setdefault(m, [0, 0]); v[0] += int(x.get('expDlr') or 0); v[1] += int(x.get('expWgt') or 0)
    if tot and s and abs(sum(v[0] for v in s.values()) - tot[0]) > max(5, tot[0] * 1e-6): raise SystemExit(f'합계가 안 맞음 {hs} {tot} {sum(v[0] for v in s.values())}')
    D.update(s)
def main():
    if not KEY: raise SystemExit('DATA_GO_KR_KEY 가 없어요')
    now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))); last = (now.replace(day=1) - datetime.timedelta(days=1)); y0 = int(os.environ.get('FROM', '2022'))
    old = json.loads(OUT.read_text()) if OUT.exists() else {}
    if old: y0 = max(y0, last.year - 1)   # 지난해부터 다시 받아 고친 값을 반영한다
    x = call(f'{last.year}01', f'{last.year}{last.month:02d}', '8542321010', 'US'); print('시험 한 줄', x[:1], len(x))
    try: every = call(f'{last.year}01', f'{last.year}{last.month:02d}', '8542321010'); print('나라를 비우면', len(every), every[:2])
    except SystemExit as e: every = []; print('나라를 비우면 안 됨:', e)
    O = {'src': '관세청 품목별 국가별 수출입실적', 'asof': now.strftime('%Y-%m-%d'), 'hs': {}}
    for hs, n in HS.items():
        o = old.get('hs', {}).get(hs, {'n': n, 'm': {}, 'c': {}}); o['n'] = n
        for y in range(y0, last.year + 1):
            a, b = f'{y}01', f'{y}12' if y < last.year else f'{y}{last.month:02d}'
            if every: add(o['m'], call(a, b, hs), hs)
        O['hs'][hs] = o; OUT.write_text(json.dumps(O, ensure_ascii=False, separators=(',', ':')))
        print(n, '전체', len(o['m']), '달', sorted(o['m'].items())[-1:], '부른 수', len(T), '평균', round(sum(T) / max(1, len(T)), 1), '초')
    miss = 0
    for hs, n in HS.items():
        o = O['hs'][hs]
        for y in range(max(y0, last.year - 1), last.year + 1):
            a, b = f'{y}01', f'{y}12' if y < last.year else f'{y}{last.month:02d}'
            for cc, cn in CN.items():
                if time.time() - BEG > 1100: print('시간이 다 되어 나라별은 여기까지', n, y, cn); OUT.write_text(json.dumps(O, ensure_ascii=False, separators=(',', ':'))); return
                try: add(o['c'].setdefault(cn, {}), call(a, b, hs, cc), hs)
                except SystemExit as e: print('나라별 하나 못 받음', e); miss += 1
        OUT.write_text(json.dumps(O, ensure_ascii=False, separators=(',', ':'))); print(n, '나라별 끝', round(time.time() - BEG), '초')
    OUT.write_text(json.dumps(O, ensure_ascii=False, separators=(',', ':')))
main()
