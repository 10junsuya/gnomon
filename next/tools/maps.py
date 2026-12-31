"""산업 지도: maps/<이름>.html (한 장짜리 지도) → public/maps/<이름>.js (앱이 읽는 꼴), src/mapindex.json (첫 화면과 회사 자리)

지도는 앱의 글꼴, 메뉴와 섞이지 않게 따로 담아 붙인다(src/MapView.jsx). 회사 자리는 실제 화면을 열어 뽑는다.
쓰는 법: cd next && python3 tools/maps.py
회사 명단에 없는 기호가 지도에 있거나, 한 회사에 하는 일이 비어 있으면 멈춘다. 자리가 없는 회사는 이름을 적어 준다."""
import json, pathlib, re, sys
from playwright.sync_api import sync_playwright
R = pathlib.Path(__file__).resolve().parent.parent
GROUPS = [['기술', [['semi', '반도체'], ['ai', 'AI'], ['dc', '데이터센터'], ['software', '소프트웨어와 보안'], ['platform', '플랫폼과 콘텐츠'], ['telecom', '통신'], ['robot', '로봇']]],
          ['만들고 나르고', [['car', '자동차와 배터리'], ['ship', '조선'], ['aviation', '항공'], ['space', '우주'], ['def', '방산']]],
          ['에너지와 재료', [['power', '전력'], ['energy', '에너지와 화학'], ['construction', '건설']]],
          ['생활과 돈', [['consumer', '소비재'], ['bio', '바이오와 제약'], ['finance', '금융']]]]
HEAD = {'space': '땅에서 달까지, 높이마다 맡은 회사가 달라요', 'semi': 'AI 칩 하나에 열두 갈래의 회사가 들어가요', 'finance': '같은 100원도 은행, 증권, 보험, 카드가 다르게 벌어요', 'telecom': '요금은 한 회사에 내도 신호는 여러 회사를 지나요', 'power': '발전소에서 집까지 전기가 오는 길'}
PULL = """()=>[...document.querySelectorAll('[data-t]')].map(e=>{const s=e.closest('section,.wy,.lf,.gr'),h=s&&s.querySelector('h2,h3,h4,p>b');const i=e.querySelector('i');return [e.dataset.t,(h?h.childNodes[0].textContent:'').trim(),(i&&!/^매출 /.test(i.textContent)?i.textContent:'').trim(),e.closest('#ways')?1:0]})"""


def css(s):
    s = s.replace(':root', ':host')
    s = re.sub(r'(?<![\w.#-])html(?=[\s{,.])', ':host', s)
    s = re.sub(r'(?<![\w.#-])body(?=[\s{,.:>])', '.mb', s)
    return re.sub(r'(?<![\w.#-])main(?=[\s{,.:>])', '.mm', s)


def js(s):
    s = re.sub(r"(['\"`])main(?=[>\s'\"`])", r'\1.mm', s)
    return s.replace('window.pick=', 'window.pick=')


def main():
    names = {c[0]: c[1] for c in json.loads((R / 'src/coindex.json').read_text())}
    out = R / 'public/maps'; out.mkdir(parents=True, exist_ok=True)
    idx, bad, seat = {}, [], {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        for _, L in GROUPS:
            for k, n in L:
                f = R / 'maps' / f'{k}.html'; h = f.read_text()
                g = b.new_page(viewport={'width': 1440, 'height': 900}); g.route(re.compile('^https'), lambda r: r.abort()); g.goto(f'file://{f}'); g.wait_for_timeout(400)
                rows = g.evaluate(PULL)
                for i in range(g.locator('[role=tab]').count()): g.locator('[role=tab]').nth(i).click(force=True); g.wait_for_timeout(80); rows += g.evaluate(PULL)
                if k == 'semi':  # 접힌 회사까지 자료에서 바로
                    D, _ = json.JSONDecoder().raw_decode(h[h.index('window.DATA=') + 12:]); rows = [[t, gn, D['c'][t]['d'], 1] for gn, L2 in D['g'].items() for t in L2]
                rows.sort(key=lambda r: -r[3])
                HEAD.setdefault(k, g.evaluate("(document.querySelector('.sheet h2')||{innerText:''}).innerText.trim()"))
                g.close(); co = {}
                for t, s, d, _n in rows:
                    if t not in names: bad.append(f'{n}: {t} 는 회사 명단에 없어요'); continue
                    if d and (t not in co or not co[t][1]): co[t] = [s, d]
                    co.setdefault(t, [s, d])
                idx[k] = {'n': n, 'h': HEAD[k], 'co': [[t, *v] for t, v in co.items()]}
                for t, v in co.items(): seat.setdefault(t, []).append(k)
                m = re.search(r'<style>(.*?)</style>', h, re.S); body = re.search(r'<body[^>]*?(?:class="([^"]*)")?>(.*?)</body>', h, re.S)
                sc = re.findall(r'<script>(.*?)</script>', body[2], re.S); html = re.sub(r'<script>.*?</script>', '', body[2], flags=re.S)
                html = re.sub(r'<main(?=[ >])', '<div class="mm"', html).replace('</main>', '</div>')
                (out / f'{k}.js').write_text(f'/* tools/maps.py 가 만든 파일 */\nwindow.GMAP={{css:{json.dumps(css(m[1]), ensure_ascii=False)},html:{json.dumps(html, ensure_ascii=False)},cls:{json.dumps(body[1] or "")},run:function(document,addEventListener){{' + ';\n'.join(js(x) for x in sc) + '\n}}')
    (R / 'src/mapindex.json').write_text(json.dumps({'groups': GROUPS, 'maps': idx}, ensure_ascii=False, separators=(',', ':')))
    for k in idx:
        for t, a, d in idx[k]['co']:
            if not d: print('하는 일이 빈 자리', idx[k]['n'], names[t])
    off = [names[t] for t in names if t not in seat]
    print(f'지도 {len(idx)}장, 자리가 있는 회사 {len(seat)}곳 / {len(names)}곳'); print('자리 없음', len(off), ', '.join(off))
    if bad: print('\n'.join(sorted(set(bad)))); sys.exit(1)


if __name__ == '__main__': main()
