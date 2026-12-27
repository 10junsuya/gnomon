#!/usr/bin/env python3
"""1년 안에 갚을 빌린 돈이 바로 쓸 수 있는 돈의 두 배가 넘는 곳 → shortdebt.json (prokr.py 가 public/prokr.js 의 owe 로 싣는다). 값은 모두 tools/debttab.py 의 표에서 온다. 여기서는 셈하지 않는다
{종목: [바로 쓸 돈, 갚을 돈, 지난해 말 갚을 돈(모르면 0), no, [원문 줄], [이름], 1이면 '적어도', 차입금 대신 말할 이름]} 억 원.  python3 shortdebt.py <보고서 원문 폴더>"""
import json, os, sys
import debttab
H = os.path.dirname(os.path.abspath(__file__))
if __name__ == '__main__':
    al = debttab.main(next((a for a in sys.argv[1:] if a[0] != '-'), '/tmp/qkr/quarter-kr')) if '--same' not in sys.argv else debttab.load()
    out = {t: [round(z['c'], 2), round(z['d'], 2), round(z.get('d1') or 0, 2), z['no'], [r[3] for r in sorted(z['D'], key=lambda r: -r[1])[:4] + sorted(z['C'], key=lambda r: -r[1])[:2]], [r[0] for r in z['D']], *([int(bool(z.get('m'))), *([z['w']] if z.get('w') else [])] if z.get('m') or z.get('w') else [])] for t, z in al.items() if 'x' not in z and z['d'] > 30 and z['d'] > 2 * z['c']}
    json.dump(out, open(H + '/shortdebt.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print('1년 안에 갚을 빚이 가진 돈의 두 배 넘는 곳', len(out))
    # 오늘 화면이 큰돈을 '가진 현금'에 견줄 때 쓰는 바로 쓸 돈(현금과 단기 금융자산, 억 원). 현금만 견주면 강원랜드(현금 1,046억, 단기 금융자산까지 7,959억)가 돈이 모자란 것처럼 읽혔다
    json.dump({t: round(z['c'], 1) for t, z in al.items() if z.get('c', 0) >= 1}, open(H + '/../src/liq.json', 'w', encoding='utf8'), separators=(',', ':'))
