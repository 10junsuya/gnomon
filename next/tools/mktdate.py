#!/usr/bin/env python3
"""거래소 안내와 상장폐지 다툼 공시의 본문에서 날짜와 결과만 읽는다 → src/mktdate.json. AI 없음. 쓰는 곳은 src/mktday.js 하나(오늘, 공시, 개요, 회사 처지가 같이 쓴다).
{asof, no: {접수번호: 한 문장}, hurt: {접수번호: 중대재해에서 다치거나 숨진 사람}, up: {종목: [[갈래, 시작, 끝, 접수번호, 무슨 날, 낸 날]]}}
 갈래: liq 정리매매, dec 거래소가 정할 날, sub 회사가 낼 날, imp 개선기간 끝, stop 매매가 멈추는 날
틀에 맞는 것만 말하고, 못 읽으면 아무것도 적지 않는다(화면은 제목을 그대로 보인다). 뒤에 나온 공시로 뒤집힌 날(정리매매 보류)은 뺀다.
쓰는 법: python3 tools/mktdate.py <공시 폴더(events-kr 와 events-doc-kr 가 있는 곳)>, 또는 --test"""
import collections, glob, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__))
DT = r"(?:20(\d\d)\s?[년.\-/]|['’‘´`]\s?(\d\d)\s?[년.\-/]|(?<![\d.])(\d\d)\.)\s?(\d{1,2})\s?[월.\-/]\s?(\d{1,2})\s?일?\.?"
def ds(s):
    o = []
    for m in re.finditer(DT, s):
        a, b = int(m[4]), int(m[5]); y = m[1] or m[2] or m[3]
        if 1 <= a <= 12 and 1 <= b <= 31 and 20 <= int(y) <= 35: o.append((m.start(), m.end(), f'20{y}{a:02d}{b:02d}'))
    return o
def md(d, base): return f"{'' if d[:4] == base[:4] else d[:4] + '년 '}{int(d[4:6])}월 {int(d[6:])}일"
def lim(b, rx):
    """'…('26.12.30 限' 처럼 끝 날짜. rx 는 그 뒤에 와야 하는 말"""
    m = re.search(r"\(\s*(" + DT + r")\s*限[^)]*\)\s*이내에?(?:(?!限).){0,120}?" + rx, b); return ds(m[1])[0][2] if m else ''
def read(d, t, b):
    """제목 t(빈칸 없음), 본문 b → (한 문장, [[갈래, 시작, 끝, 무슨 날]])"""
    up = []; F = lambda x: md(x, d)
    m = re.search(r'정리매매\s*(?:기간)?\s*[:：]?\s*\(?\s*(' + DT + r')\s*[~∼\-–]\s*(' + DT + r')', b)
    if m and '보류' not in t:
        a, z = ds(m[1])[0][2], ds(m[7])[0][2]; up.append(['liq', a, z, '정리매매'])
        w = ' 회사가 가처분을 거둬들여 다시 시작해요.' if '취하' in t else ' 법원이 가처분을 받아들이지 않아 다시 시작해요.' if re.search('기각|각하', t) else ''
        return f'정리매매가 {F(a)}부터 {md(z, a)}까지예요.{w}', up
    if '정리매매보류' in t: return '정리매매가 멈췄어요. 상장폐지 결정을 멈춰 달라는 가처분의 결과를 기다려요.', up
    if '효력정지' in t and '가처분' in t:
        if '인용' in t: return '법원이 상장폐지 결정의 효력을 멈췄어요.', up
        if '취하' in t: D = ds((re.search(r'주요내용(.{0,400})', b) or ['', b])[1]); return f"상장폐지 결정을 멈춰 달라는 가처분 신청을 회사가 {F(D[0][2]) + '에 ' if D and D[0][2] <= d else ''}거둬들였어요.", up
        if re.search('기각|각하', t): return '상장폐지 결정을 멈춰 달라는 가처분을 법원이 받아들이지 않았어요.', up
        if '주주총회' not in t: return '상장폐지 결정을 멈춰 달라고 회사가 법원에 가처분을 신청했어요.', up
    if '대상결정기한' in t:
        x = lim(b, '실질심사 ?대상'); 
        if x: up.append(['dec', x, '', '상장폐지 심사를 할지 정하는 날']); return f'상장폐지 심사를 할지 거래소가 {F(x)}까지 정해요.', up
        return '', up
    if '실질심사대상결정' in t and '기한' not in t:
        x = lim(b, '기업심사위원회'); y = lim(b, '경영개선계획서')
        if x: up.append(['dec', x, '', '상장폐지를 심사하는 위원회를 여는 날'])
        if y: up.append(['sub', y, '', '회사가 개선계획서를 내는 날'])
        return f"상장을 이어 가도 되는지 거래소가 심사하기로 했어요.{f' {F(x)}까지 심사 위원회를 열어요.' if x else ''}", up
    if '이의신청서접수' in t or '이의신청서제출' in t:
        x = lim(b, '(?:시장위원회|상장공시위원회|상장·공시위원회)')
        if x: up.append(['dec', x, '', '상장폐지를 다시 정하는 위원회를 여는 날']); return f'상장폐지에 회사가 이의를 신청했어요. {F(x)}까지 위원회를 열어 다시 정해요.', up
    if '개선기간종료' in t:
        x = lim(b, '개선계획 ?이행내역서')
        if x: up.append(['sub', x, '', '회사가 고친 내용을 내는 날']); return f'고칠 기간이 끝났어요. 회사가 {F(x)}까지 무엇을 고쳤는지 내면 상장폐지를 할지 다시 정해요.', up
    if '주요개선계획' in t or '개선기간부여' in t:
        m = re.search(r'개월\s*\(\s*(' + DT + r')\s*(?:限|까지)?[^)]*\)\s*의? ?개선기간', b) or re.search(r'(' + DT + r')\s*까지\s*(?:\d+개월[^가-힣]{0,6}의? ?)?개선기간', b)
        if m: x = ds(m[1])[0][2]; up.append(['imp', x, '', '고칠 기간(개선기간)이 끝나는 날']); return f'상장폐지 심사에서 고칠 기간을 {F(x)}까지 받았어요.', up
    if '심사결과' in t:
        m = re.search(r'이의신청 ?만료일\s*\(\s*(' + DT + ')', b)
        if m and '상장폐지' in b: x = ds(m[1])[0][2]; up.append(['sub', x, '', '이의신청을 할 수 있는 마지막 날']); return f'거래소가 상장폐지 기준에 해당한다고 봤어요. 회사가 {F(x)}까지 이의를 신청하지 않으면 상장폐지 절차가 시작돼요.', up
    if '미진행' in t and re.search(r'상장폐지[가를 ]*(?:이 ?|를 ?)?(?:결정|의결)', b): return f"이미 상장폐지가 결정돼 있어 이 까닭으로는 따로 심사하지 않아요.{' 정리매매는 멈춰 있어요.' if re.search('보류', b) else ''}", up
    if t.startswith('주권매매거래정지') and '해제' not in t:
        m = re.search(r'정지일시\s*\|\s*(20\d\d)-(\d\d)-(\d\d)', b)
        if m: up.append(['stop', m[1] + m[2] + m[3], '', '주식 매매가 멈추는 날'])
    return '', up
def test():
    T = [('20261221', '기타시장안내(상장폐지결정효력정지가처분신청취하에따른정리매매절차재개)', "동사 주권에 대한 정리매매(2026.12.28 ~ 2027.01.07) 등 상장폐지 절차가 재개됨", '정리매매가 12월 28일부터 2027년 1월 7일까지예요. 회사가 가처분을 거둬들여 다시 시작해요.', ['liq', '20261228', '20270107']),
      ('20261209', '기타시장안내(상장적격성실질심사대상결정기한안내)', "사유 발생일로부터 15일('26.12.30 限, 영업일 기준) 이내에 실질심사 대상 여부를 결정", '상장폐지 심사를 할지 거래소가 12월 30일까지 정해요.', ['dec', '20261230', '']),
      ('20261112', '상장적격성실질심사관련주요개선계획(자율공시)', "의결을 통하여 9개월('27.08.11)의 개선기간을 부여받은 바", '상장폐지 심사에서 고칠 기간을 2027년 8월 11일까지 받았어요.', ['imp', '20270811', '']), ('20261215', '기타시장안내(정리매매보류관련)', '정리매매(2026.12.16 ~ 2026.12.24)', '정리매매가 멈췄어요. 상장폐지 결정을 멈춰 달라는 가처분의 결과를 기다려요.', None), ('20261201', '기타시장안내(알수없음)', '아무 말', '', None)]
    for d, t, b, s, u in T: r = read(d, t, b); assert r[0] == s and (r[1][0][:3] == u if u else not r[1]), (t, r)
    assert read('20261201', '기타시장안내(상장적격성실질심사대상결정기한안내)', '') == ('', []); print('mktdate 시험 통과')
def main(src):
    P = open(H + '/../public/prokr.js', encoding='utf8').read(); CO = json.loads(P[P.index('{'):P.rindex('}') + 1])['co']; R = {}; asof = ''
    for f in sorted(glob.glob(src + '/events-kr/list/*.json.gz')):
        if (re.search(r'(\d{6})\.json', f) or ['', '209912'])[1] < '202507': continue
        for r in json.load(gzip.open(f)): asof = max(asof, r[1]); (r[0] in CO and r[1] >= '20250701') and R.__setitem__(r[2] + r[0], r)
    by = collections.defaultdict(list); [by[r[0]].append(r) for r in R.values()]; N, UP, c = {}, {}, collections.Counter()
    for co, L in by.items():
        L = [(r[1], r[2], re.sub(r'\s', '', re.sub(r'^(?:\[[^\]]*\])+', '', r[3].strip()))) for r in L]; L = sorted(x for x in L if re.search('정리매매|상장폐지|실질심사|개선기간|거래정지', x[2]) and not re.search('자회사|종속회사|우선주', x[2]))
        if not L: continue
        f = f'{src}/events-doc-kr/{co}.json.gz'; D = json.load(gzip.open(f)) if os.path.exists(f) else {}; U = []
        for d, no, t in L:
            c['공시'] += 1; x = D.get(no); b = re.sub(r'\s+', ' ', x[2]) if x and len(x) > 2 and isinstance(x[2], str) else ''; c['본문'] += bool(b); s, u = read(d, t, b)
            if s: N[no] = s; c['한 문장'] += 1
            if '정리매매보류' in t or '효력정지' in t and '인용' in t: U = [z for z in U if z[0] != 'liq']
            if re.search('상장유지|심사대상제외|사유해소', t): U = [z for z in U if z[0] not in ('dec', 'sub', 'imp')]
            if any(z[0] in ('dec', 'sub', 'imp', 'liq') for z in u) or re.search('개최결과|상장폐지결정', t) and '가처분' not in t: U = [z for z in U if z[0] not in ('dec', 'sub', 'imp')]   # 다음 단계로 가면 앞 단계의 날은 지난 일
            if '거래정지해제' in t: U = [z for z in U if z[0] != 'stop']
            U += [[k, a, z, no, w, d] for k, a, z, w in u]
        U = [z for z in U if (z[2] or z[1]) >= asof]
        if U: UP[co] = sorted({(z[0], z[1]): z for z in U}.values(), key=lambda z: z[1]); c['다가올 날이 있는 회사'] += 1
    HU = {}   # 중대재해: 다치거나 숨진 사람. 회사 공시 파일(evx)에 이미 읽어 둔 칸
    for f in glob.glob(H + '/../public/evx/*.js'):
        s = open(f, encoding='utf8').read()
        if '중대재해' not in s: continue
        for i in json.JSONDecoder().raw_decode(s[s.index(']=') + 2:])[0]['i']:
            w = next((b for a, b in i.get('raw') or [] if a == '다치거나 숨진 사람'), '')
            if w and i['d'] >= '20260901': HU[i['no']] = w
    json.dump({'asof': asof, 'no': N, 'hurt': HU, 'up': UP}, open(H + '/../src/mktdate.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print(dict(c), collections.Counter(z[0] for L in UP.values() for z in L), asof)
if __name__ == '__main__': test() if sys.argv[1:] == ['--test'] else main(sys.argv[1])
