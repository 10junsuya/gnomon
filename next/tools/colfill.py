#!/usr/bin/env python3
"""셈하거나 같은 줄에서 읽을 수 있는데 빈 손익 칸 → tools/colfill.json (prokr.py 가 acctfill 다음에 읽는다. 빈칸에만 넣는다). AI 없음
① 1년 전 석 달(과 이번 석 달)의 원가, 매출총이익, 판관비: 3분기보고서 손익계산서의 같은 줄. 그 줄의 다른 칸이나 매출, 영업이익의 두 칸이 이미 화면 숫자와 같아 단위와 기준이 증명된 것만 (이니텍 원가, 한화투자증권 판관비 792억)
② 2025년 4분기 매출, 영업이익, 순이익 = 한 해 − 1~9월. 한 해와 1~9월이 같은 보고서(3분기보고서)에서 왔고, 1~9월이 지난해에 낸 숫자의 합과 같거나(다시 적지 않음), 한 해가 사업보고서와 같을 때만 (인터플렉스 1,484억, 125억)
python3 -B tools/colfill.py <보고서 글 폴더>"""
import json, os, re, sys, collections
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/audit'); os.environ['FILINGS'] = sys.argv[1] if len(sys.argv) > 1 else os.environ.get('FILINGS', '/tmp/ai30/g/fil'); import base as B
NM = {'cogs': r'(?:매출|영업)원가', 'gp': r'매출총(?:이익|손익|손실)(?:\(손실\)|\(이익\))?', 'sga': r'판매비와(?:일반)?관리비|판매비및(?:일반)?관리비|판매관리비|판매비와관리비등|일반관리비'}; TOP = {'rev': r'(?:매출액?|영업수익|수익|수익\(매출액\)|매출액\(수익\)|매출\(영업수익\))', 'op': r'영업(?:이익|손익|손실)(?:\((?:손실|이익)\))?', 'ni': r'(?:분기|당기)?순(?:이익|손익|손실)(?:\((?:손실|이익)\))?|(?:연결)?(?:당기|분기)순(?:이익|손익|손실)(?:\((?:손실|이익)\))?'}
sq = lambda n: re.sub(r'\s|^[ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩIVX\d]+\.|\((?:주석?|\*)[^)]*\)|,?주석?[\d,]+$', '', n)
near = lambda a, b: a is not None and b is not None and abs(a - b) <= max(.06, .0006 * abs(b))
def main():
    F = B.Fin(); P = F.P; O, st = {}, collections.Counter()
    SKIP = {'041020', '067000'}   # 판관비 칸에 영업비용 모두가 든 회사: 한 칸만 채우면 다른 분기와 뜻이 달라진다
    for t, v in F.co.items():
        if t in SKIP: continue
        r26, r25 = F.row(t, '2026Q3'), F.row(t, '2025Q3')
        if not r26 or v[4] != '12': continue
        x = B.text(t); SX = ''; con = v[3] == '연결'; no = (re.search(r'rcpNo=(\d{14})', x[:600]) or [0, ''])[1]; I = B.income(x, con); at = {}
        for k, p in {**NM, **TOP}.items():
            L = [z for n, z in I if re.fullmatch(p, sq(n))]; at[k] = L[0] if len(L) == 1 else None
        g = lambda r, k: r[F.C[k]] if r else None
        # ① 바탕: 영업이익의 두 칸과, 매출의 두 칸(금융사는 매출 자리가 달라 영업이익만)이 화면과 같다
        fin = bool(re.search('|'.join(B.FINW), v[2])); ok = lambda j, r: r and at['op'] and near(abs(at['op'][j]), abs(g(r, 'op') or 0)) and (fin or at['rev'] and near(at['rev'][j], g(r, 'rev')))
        now, was = ok(0, r26), ok(2, r25)
        if now and was:
            for k in NM:
                z = at[k]
                if not z: continue
                for j, r, q in ((0, r26, '2026Q3'), (2, r25, '2025Q3')):
                    o, o_ = (r25, 2) if j == 0 else (r26, 0)
                    if g(r, k) is None and (g(o, k) is not None and near(abs(z[o_]), abs(g(o, k))) or k != 'sga' or at['gp'] and near(at['gp'][j] - abs(z[j]), at['op'][j])):
                        val = z[j] if k == 'gp' else abs(z[j]) if z[1 if j == 0 else 3] and abs(z[j]) == z[j] or z[j] < 0 and z[j ^ 1] < 0 else z[j]
                        if k == 'gp' and at['cogs'] and at['rev'] and not near(at['rev'][j] - abs(at['cogs'][j]), z[j]): continue
                        if at['gp'] and at['rev'] and near(at['gp'][j], at['rev'][j]): continue   # 매출총이익이 매출과 같은 회사는 비워 둔다
                        if k in ('gp', 'sga') and at['gp'] and at['sga'] and not near(at['gp'][j] - abs(at['sga'][j]), at['op'][j]): continue   # 그 사이에 다른 비용 줄이 있다
                        if k == 'cogs' and at['rev'] and at['gp'] and not near(at['rev'][j] - abs(z[j]), at['gp'][j]): continue
                        if k == 'cogs' and not at['gp'] and not (at['sga'] and at['rev'] and near(at['rev'][j] - abs(z[j]) - abs(at['sga'][j]), at['op'][j])): continue
                        nm = next(n for n, y in I if y is z); SX = SX or B.sect(x, rf"{'2' if con else '4'}-\d+\. [^\n]*손익계산서"); row = next((l for l in SX.split('\n') if l.split('|')[0].strip() == nm and '|' in l), ''); u9 = {1e-8: '원', 1e-5: '천 원', 1e-2: '백만 원', 1: '억 원'}.get(B.unit(SX) or 1e-8); raw = re.sub(r'[^\d,.]', '', row.split('|')[1 + j]) if row.count('|') > j else ''
                        if not raw or not u9: continue
                        O.setdefault(t, []).append({'q': q, 'k': k, 'v': round(val, 4), 'nm': nm, 'row': row.strip()[:300], 'chk': '같은 줄의 다른 칸이나 표의 셈과 맞음', 't': ('−' if val < 0 else '') + raw + u9, 'no': no, 'n9': [round(z[i] if k == 'gp' else abs(z[i]), 4) for i in (1, 3)]}); st[k + ' ' + q] += 1
        # ② 4분기 = 한 해 − 1~9월
        r4 = F.row(t, '2025Q4')
        if r4 and any(g(r4, k) is None for k in ('rev', 'op', 'ni')) and not fin and I:
            S = B.summary(x, con); i = x.find('=== 사업보고서 (2025.12)'); A = B.summary(x[i:], con) if i > 0 else {}; got = {}
            for k in ('rev', 'op', 'ni'):
                q = [F.g(t, f'2025Q{n}', k) for n in (1, 2, 3)]; s3 = sum(q) if None not in q else None; p9 = at[k][3] if at[k] else None; fy = (S.get(k) or [None] * 2)[1]; fa = (A.get(k) or [None])[0]
                if fy is None or p9 is None: continue
                if not (near(s3, p9) or s3 is None and (near(fa, fy) or fa is None and not re.search('재작성|소급 ?(?:적용|재작성)|중단영업', x[:x.find('## 6. ') if x.find('## 6. ') > 0 else 400000]))): continue   # 올해 상장해 사업보고서가 없는 곳: 같은 보고서 안의 두 숫자, 다시 적었다는 말이 없을 때만
                if s3 is not None and fa is not None and not near(fa, fy): continue
                got[k] = (fy - p9, fy, p9)
            if 'rev' in got and 'op' in got:
                rv = got['rev'][0]; m = got['rev'][2] / 3
                if rv > .2 * m and rv < 4 * m and got['op'][0] < rv:
                    for k, z in got.items():
                        if g(r4, k) is None: O.setdefault(t, []).append({'q': '2025Q4', 'k': k, 'v': round(z[0], 4), 'nm': '2025년 한 해에서 1~9월을 뺀 값', 't': f'{z[1]:,.2f}억원 − {z[2]:,.2f}억원', 'no': no, 'q4': 1}); st[k + ' 2025Q4'] += 1
    if '--count' in sys.argv: print('셈할 수 있는데 빈 칸', sum(map(len, O.values())), [[t, [e['q'] + e['k'] for e in L]] for t, L in O.items()][:20]); return
    json.dump(O, open(H + '/colfill.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print('채울 칸', sum(map(len, O.values())), '회사', len(O), dict(st))
if __name__ == '__main__': main()
