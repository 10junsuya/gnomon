#!/usr/bin/env python3
"""받은 자료에 2026년 3분기 줄이 없는 회사를 보고서 원문에서 채우고, 원이 아닌 돈으로 적는 회사를 찾는다 → last3.json {co: {종목코드: {v: {칸: 억 원}, fs: 구분, no: 접수번호}}, cur: {종목코드: 통화}, fx: {종목코드: {칸: 억 원}} 석 달 칸에 1월부터 쌓인 숫자가 들어온 곳}
python3 tools/last3.py <보고서 원문 폴더>   자회사가 없어져 연결 재무제표를 안 내게 된 회사가 대부분이에요. 결산 달이 다른 회사는 fiscal.py 가 맡아요."""
import glob, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import fiscal, prioryear as Y; PATH = H + '/last3.json'
load = lambda: json.load(open(PATH, encoding='utf8')) if os.path.exists(PATH) else {'co': {}, 'cur': {}, 'fx': {}}
if __name__ == '__main__':
    FL = sys.argv[1] if len(sys.argv) > 1 else '/tmp/qkr/quarter-kr'; FY = fiscal.load(); out = {'co': {}, 'cur': {}, 'fx': {}}
    for g in sorted(glob.glob(H + '/../../data/kr/detail-*.json')):
        for c, v in json.load(open(g)).get('co', {}).items():
            f = f'{FL}/{c}.txt.gz'
            if 'q' not in v or c[0] == '9' or not os.path.exists(f): continue
            t = gzip.open(f, 'rt', errors='replace').read(); u = re.search(r'(?m)^## [24]-1\. .*재무상태표.*$', t)
            u = u and re.search(r'단위\s*[:：]?\s*([^)\n|]{1,12})', t[u.end():u.end() + 600])
            if u and re.search('USD|달러|JPY|엔|CNY|위안|EUR|유로', u[1]): out['cur'][c] = re.sub('[^A-Z가-힣]', '', u[1]).replace('천', '')
            if c not in FY and v['q'][-1][0] == '2026Q3' and c not in out['cur']:
                z = Y.filing(t, v.get('fs') == '연결')[0].get('Q3', {}); near = lambda a, b: abs(a - b) <= max(.06, abs(b) * .002)
                x = {k: z[k][0] for i, k in enumerate(Y.IS) if len(z.get(k) or []) >= 4 and None not in z[k][:2] and v['q'][-1][1 + i] is not None and near(v['q'][-1][1 + i] / 1e8, z[k][1]) and not near(z[k][0], z[k][1])}
                a = {k: None if y is None else y / 1e8 for k, y in zip(Y.IS, v['q'][-1][1:7])}; b = {k: (z.get(k) or [None])[0] for k in Y.IS}   # 판관비만 다른 줄(대손상각비를 뺀 것)이 들어온 곳: 원문의 셈은 맞고 받은 자료의 셈은 안 맞을 때만 (SFA)
                if not x and None not in (*[a[k] for k in ('gp', 'sga', 'op')], *[b[k] for k in ('gp', 'sga', 'op')]) and near(a['gp'], b['gp']) and near(a['op'], b['op']) and abs(b['gp'] - b['sga'] - b['op']) < .1 and abs(a['gp'] - a['sga'] - a['op']) > 1: x = {'sga': b['sga']}
                if x: out['fx'][c] = x
            if c in FY or max(r[0] for r in v['q']) >= '2026Q3' or c in out['cur']: continue
            for fs in ('연결', '개별'):
                R, no = Y.filing(t, fs == '연결'); a = {k: [x for x in z if x is not None] for k, z in R.get('Q3', {}).items()}
                if a.get('assets') and len(a.get('rev') or a.get('op') or a.get('ni') or []) == 4: break
            else: continue
            z = {k: x[0] for k, x in a.items() if x and (k not in Y.IS or len(x) == 4)}
            for k in ('cogs', 'sga'):
                if z.get(k, 0) < 0: z[k] = -z[k]
            if None not in (z.get('assets'), z.get('liab'), z.get('eq')) and abs(z['assets'] - z['liab'] - z['eq']) > max(1, .002 * z['assets']): continue
            out['co'][c] = {'v': z, 'fs': fs, 'was': v.get('fs'), 'no': no.get('Q3')}
    json.dump(out, open(PATH, 'w'), ensure_ascii=False, separators=(',', ':')); print('원문에서 채운 3분기', len(out['co']), '구분이 바뀐 곳', sum(z['fs'] != z['was'] for z in out['co'].values()), '다른 돈', out['cur'], '누적이 들어온 곳', out['fx'])
