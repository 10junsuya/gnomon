#!/usr/bin/env python3
"""보고서 원문의 재무제표에서 유형자산 취득(한 해, 9개월)과 매출채권, 재고, 유형자산(분기 말)을 읽어 둔다 → prosrc.json (원 단위). proguard.source 가 받은 자료와 견줘 고칠 때 둘째 근거로 쓴다.
python3 prosrc.py [보고서 글 폴더]   표의 기간 칸이 셋(사업보고서) 또는 둘(분기보고서)일 때만 읽는다"""
import collections, json, os, re, sys, zlib
H = os.path.dirname(os.path.abspath(__file__)); D = sys.argv[1] if len(sys.argv) > 1 else '/tmp/filings-kr'
def raw(f):
    b = open(f, 'rb').read(); return zlib.decompressobj(31).decompress(b).decode('utf8', 'ignore').split('\n') if b[:2] == b'\x1f\x8b' else []
def num(z):
    z = z.replace(',', '').strip(); n = z[:1] in '(-△'; z = z.strip('()-△ '); return (-1 if n else 1) * float(z) if re.fullmatch(r'\d+(\.\d+)?', z) else None
BS = {'ar': ('유동매출채권', '매출채권', '매출채권및기타채권', '매출채권및기타유동채권'), 'inv': ('재고자산', '유동재고자산'), 'ppe': ('유형자산',)}; CX = ('유형자산의취득', '유형자산취득', '투자활동으로분류된유형자산의취득', '유형자산의증가', '유형자산증가')
CFO = re.compile(r'영업활동(?:으로인한|으로부터의|으로|에서창출된)?(?:순)?현금(?:흐름|유입|유출)')
name = lambda x: re.sub(r'\(주[^)]*\)|\s|^[ⅠⅡⅢⅣⅤⅥIVX\d]+\.|^\(\d+\)', '', x)
if __name__ == '__main__':
    out = {}
    for f in sorted(os.listdir(D)):
        t = raw(f'{D}/{f}') if f.endswith('.gz') else []; c = f[:6]; cut = [i for i, l in enumerate(t) if l.startswith('=== ')] + [len(t)]
        for a, b in zip(cut, cut[1:]):
            kind = '분기' if '2026.09' in t[a] else '사업' if '사업보고서' in t[a] and '2025.12' in t[a] else None
            if not kind: continue
            hs = [i for i in range(a, b) if t[i].startswith('## ')] + [b]
            for i, e in zip(hs, hs[1:]):
                m = re.search(r'##(2|4)-\d+\.(?:연결)?(재무상태표|현금흐름표)', re.sub(r'\s', '', t[i]))
                if not m: continue
                R = [[y.strip() for y in x.split('|')] for x in t[i + 1:min(e, i + 170)] if x.strip()]; h = ' '.join(map(str, R[:9])); u = 1e6 if '백만' in h else 1e3 if re.search(r'천\s?원', h) else 1
                if 'USD' in h or '달러' in h: continue
                got = {}
                for r in R:
                    z = [num(y) for y in r[1:]]; z = [y for y in z if y is not None]; n = name(r[0]); w = 3 if kind == '사업' else 2
                    if m[2] == '현금흐름표':
                        if n in CX and 'capex' not in got and z: got['capex'] = z
                        if CFO.match(n) and 'cfo' not in got and z: got['cfo'] = z
                    else:
                        for k, L in BS.items():
                            if n in L and len(z) == w and (k not in got or L.index(n) < got[k][0]) : got[k] = (L.index(n), z)
                o = out.setdefault(c, {}).setdefault('연결' if m[1] == '2' else '개별', {})
                for k, z in got.items():
                    if k in ('capex', 'cfo'): per = ['2026N', '2025N'] if kind == '분기' else ['2025', '2024', '2023']; z = (z if len(z) == 2 else z[:1]) if kind == '분기' else z if len(z) == 3 else []
                    else: per = ['2026Q3', '2025Q4'] if kind == '분기' else ['2025Q4', '2024Q4', '2023Q4']; z = z[1]
                    for p, v in zip(per, z):
                        if p == '2025Q4' and kind == '분기' and p in o.get(k, {}): continue
                        o.setdefault(k, {})[p] = round((v if k == 'cfo' else abs(v)) * u)
    json.dump(out, open(H + '/prosrc.json', 'w'), ensure_ascii=False, separators=(',', ':')); print(len(out), '곳', os.path.getsize(H + '/prosrc.json') // 1000, 'KB', collections.Counter(k for c in out.values() for d in c.values() for k in d))
