#!/usr/bin/env python3
"""합병, 주식교환, 분할, 영업양수도, 감자 공시의 일정 칸 → src/mergedate.json {asof, co: {종목: [[날, 끝, 무슨 날, 접수번호, 급한 차례]]}}
기일(합치는 날)은 evx 의 end 에 이미 있어 빼고, 주주가 움직여야 하는 날과 매매가 멈추는 날만 읽는다. 자회사의 일은 뺀다. 표의 칸에 적힌 날과 '상장폐지 … 예정'이라고 적힌 날만 쓰고 셈하지 않는다
python3 tools/mergedate.py <공시 폴더(events-kr, events-doc-kr 이 든 곳)>      python3 tools/mergedate.py --test"""
import collections, glob, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); D8 = re.compile(r'(20\d\d)\s*[년.\-/]\s*(\d{1,2})\s*[월.\-/]\s*(\d{1,2})')
day = lambda s: (lambda m: f'{m[1]}{int(m[2]):02d}{int(m[3]):02d}' if m and 1 <= int(m[2]) <= 12 and 1 <= int(m[3]) <= 31 else '')(D8.search(s or ''))
KIND = re.compile(r'교환ㆍ이전결정|주식교환|합병결정|분할결정|분할합병결정|영업양[수도]결정|^주요사항보고서\(감자결정|^감자결정|^주식병합결정|^주식분할결정|^액면분할결정|^주요사항보고서\(유상증자결정|^유상증자결정')
WHAT = [('유상증자', r'유상증자'), ('주식병합', r'주식병합'), ('액면분할', r'주식분할|액면분할'), ('주식교환', r'교환'), ('감자', r'감자'), ('분할합병', r'분할합병'), ('합병', r'합병'), ('분할', r'분할'), ('영업을 사고파는 일', r'영업양')]
ROW = [(r'반대의사', 1, lambda w: f'{w}에 반대한다고 회사에 알릴 수 있는 마지막 날', 1), (r'주식매수청구', 1, lambda w: f'{w}에 반대한 주주가 주식을 사 달라고 할 수 있는 마지막 날', 1), (r'매매거래정지|매매정지', 0, lambda w: f'주식 매매가 멈추는 날({w})', 0), (r'신주.*상장예정|변경상장|신주권상장', 0, lambda w: f'새 주식이 상장되는 날({w})', 1), (r'주주총회', 0, lambda w: f'{w}을 정하는 주주총회 날' if w[-1] not in '자' else f'{w}를 정하는 주주총회 날', 1)]
ROWP = [(r'신주배정기준일', 0, lambda w: '새 주식을 살 권리를 받을 주주를 정하는 날(유상증자)', 1), (r'구주주.*청약|청약(?:예정)?일.*구주주', 1, lambda w: '주주가 새 주식을 사겠다고 신청하는 마지막 날(유상증자)', 1), (r'신주의?상장예정일', 0, lambda w: '새 주식이 상장되는 날(유상증자)', 2)]
def read(t, b, name=''):
    t = re.sub(r'\s|^\[[^\]]*\]', '', t); w = next((n for n, r in WHAT if re.search(r, t)), None); i = b.rfind('\n-\n'); b = b[i:] if i > 0 and len(b) - i > 1500 else b; o = {}
    if not w: return []
    for l in b.split('\n'):
        c = [re.sub(r'\s', '', x) for x in l.split(' | ')]
        if len(c) < 3 or len(c[-1]) > 26: continue
        d = day(l.split(' | ')[-1]); lab = ' '.join(dict.fromkeys(c[:-1]))
        if not d or re.search('종료보고|창립총회|분할보고', lab): continue
        for k, (r, end, f, u) in enumerate(ROWP if w == '유상증자' else ROW):
            if re.search(r, lab):
                e = 1 if '종료일' in lab else 0 if '시작일' in lab else None
                if e is None or e == end: o[k] = [d, '', f(w), u]
                break
    if w == '주식교환':   # 완전자회사가 되는 곳의 상장폐지 예정일
        m = [day(x) for x in re.findall(r'상장\s*폐지(?:\s*\(?\s*예정\s*\)?)?(?:\s*예정)?\s*일?[^\d\n.]{0,24}(20\d\d\s*[년.]\s*\d{1,2}\s*[월.]\s*\d{1,2})', b)] + [day(x) for x in re.findall(r'(20\d\d\s*[년.]\s*\d{1,2}\s*[월.]\s*\d{1,2}\s*일?)[^\d\n.]{0,30}상장\s*폐지\s*(?:될|예정)', b)]; m = [x for x in m if x]
        if m: o['z'] = [collections.Counter(m).most_common(1)[0][0], '', '상장이 폐지되는 날(주식교환)', 0]
        n_ = re.escape(name)
        if name and not re.search(rf'완전 ?자회사가 되는[^.\n]{{0,30}}{n_}(?![가-힣A-Za-z])|{n_}(?:㈜|\(주\)| ?주식회사)? ?(?:가|이|는|은)[^.\n]{{0,60}}완전 ?자회사가 되는', b): o.pop('z', 0)   # 상장이 폐지되는 쪽이 이 회사일 때만 (SK 가 아니라 SK시그넷)
    if 4 in o and re.search(r'주주총회(?:의)? ?(?:승인)?[을에]? ?(?:이사회[^.\n]{0,12})?갈음', b): o[4][2] = o[4][2].replace(' 정하는 주주총회 날', ' 정하는 날(주주총회를 이사회가 대신할 수 있어요)')
    return list(o.values())
def test():
    b = "8. 교환ㆍ이전일정 | 주식교환ㆍ이전 반대의사 통지접수기간 | 시작일 | 2026년 12월 23일\n8. 교환ㆍ이전일정 | 주식교환ㆍ이전 반대의사 통지접수기간 | 종료일 | 2027년 01월 06일\n8. 교환ㆍ이전일정 | 주주총회 예정일자 | 주주총회 예정일자 | 2027년 01월 07일\n8. 교환ㆍ이전일정 | 매매거래정지예정기간 | 시작일 | 2027년 02월 05일\n8. 교환ㆍ이전일정 | 매매거래정지예정기간 | 종료일 | 2027년 02월 24일\n상장폐지 예정일 | 2027년 2월 25일"
    z = sorted(x[0] for x in read('주요사항보고서(주식교환ㆍ이전결정)', b)); assert z == ['20270106', '20270107', '20270205', '20270225'], z; print('시험 1/1')
def main(src):
    T = collections.defaultdict(list); asof = ''
    for f in glob.glob(f'{src}/events-kr/list/*202[67]*.gz'):
        for c, d, no, t, *_ in json.load(gzip.open(f)):
            asof = max(asof, d); b = re.sub(r'\s|^\[[^\]]*\]', '', t)
            if KIND.search(b) and not re.search('자회사의|종속회사의|철회|첨부', t): T[c].append((no, d, t))
    out, n = {}, 0; s = open(H + '/../public/prokr.js', encoding='utf8').read(); NM = {c: v[0] for c, v in json.JSONDecoder().raw_decode(s[s.index('{'):])[0]['co'].items()}
    for c, L in T.items():
        try: D = json.load(gzip.open(f'{src}/events-doc-kr/{c}.json.gz'))
        except OSError: continue
        seen, Z = set(), []
        try: s9 = open(f'{H}/../public/evx/{c}.js', encoding='utf8').read(); NO = {i['no'] for i in json.JSONDecoder().raw_decode(s9[s9.index(']=') + 2:])[0]['i'] if i['ty'] == 'paid' and not i.get('off')}
        except (OSError, ValueError): NO = set()
        for no, d, t in sorted(L, reverse=True):
            b = re.sub(r'\s|^\[[^\]]*\]', '', t)
            if no not in D or ('유상증자' in b and '합병' not in b and no not in NO) or '유상증자' not in b and b in seen: continue
            seen.add(b); Z += [[x[0], x[1], x[2], no, x[3]] for x in read(t, D[no][2], NM.get(c, '')) if x[0] >= asof]
        Z = [z for i, z in enumerate(sorted(Z, key=lambda x: (x[0], -int(x[3])))) if not any(z[0] == y[0] and z[2] == y[2] for y in sorted(Z, key=lambda x: (x[0], -int(x[3])))[:i])]
        if Z: out[c] = sorted(Z); n += len(Z)
    json.dump({'asof': asof, 'co': out}, open(H + '/../src/mergedate.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print('합치거나 나누는 일의 날', n, '회사', len(out))
if __name__ == '__main__': test() if sys.argv[1:] == ['--test'] else main(sys.argv[1])
