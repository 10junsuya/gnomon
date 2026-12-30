#!/usr/bin/env python3
"""공시 줄(public/evx)을 원문의 말대로 바로잡는다. 회사마다 손으로 고치지 않고 온 회사를 같은 자로 본다. 여러 번 돌려도 같다. 다른 도구가 줄을 고친 뒤 맨 끝에, was.py 와 live.py 앞에 돌린다
  1 깨진 것   : 최대주주 계약 '해제ㆍ취소' 공시는 맺은 것이 아니다(t 가 '… 계약 해제'). 사고팔기로 한 계약이 깨졌다고 고친 것은 off (판정은 proevx.gone 한 자리)
  2 끝난 거래 : 판 돈의 마일스톤을 다 받을 날을 '넘기는 날'로 고친 것은 이미 끝난 거래다. end 를 지우고 fin 에 그날 (GC녹십자 Curevo)
  4 자회사가 낸 신종자본증권: '기타경영사항'에 글로만 적힌 발행금액을 읽어 자본으로 치는 빚(coco)으로 (이수건설 750억 두 번)
  3 빈 금액   : 본문에 계약금액이 숫자로 있는데 빈 계약(con). 자료에 없으면 그 칸을 다시 읽는다. 검산은 '최근 매출액 대비'
python3 -B tools/evright.py <공시 폴더(events-doc-kr 가 있는 곳)> [--dry] [--show]"""
import collections, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import proevx as V
EVX = H + '/../public/evx'; sq = V.sq; MS = re.compile(r'마일스톤|Mile ?stone|Earn[- ]?out', re.I)
def cells(x): return [[c.strip() for c in l.split('|')] for l in x.split('\n') if '|' in l]
def body(x):
    """정정표를 뺀 본문(마지막에 다시 적은 온전한 양식)"""
    j = [m.start() for m in re.finditer(r'\n(?:##[^\n]*|단일판매ㆍ공급계약체결[^\n]*|단일판매[ㆍ·]?\s?공급계약[^\n]*)\n', x)]; return x[j[-1]:] if j else x
def one(ty, i, v, L):
    """한 줄 → 고칠 칸 {이름: 값 또는 None(지움)}"""
    title, x = v[1], v[2]; o = {}
    if ty == 'own' and '양수도계약해제' in sq(title) and not re.search('해제$', i['t']):
        r = V.from_doc(ty, title, x)
        if r: o.update({k: r.get(k) or None for k in ('t', 'who', 'raw')}, amt=int(r['amt']) if r.get('amt') else None, end=None, e0=None, pct=None, of=None)
    if ty in ('sell', 'ma', 'inv', 'own') and not i.get('off') and V.isfix(title):
        rs, _, why, _ = V.split(x)
        if V.gone(ty, title, why, V.fixes(rs)) == '철회': o['off'] = '철회'
    if ty in ('sell', 'ma') and i.get('e0') and i.get('end') and int(i['end'][:4]) - int(i['e0'][:4]) >= 3 and MS.search(x):
        f = next((f for f in i.get('fix', []) if any(len(r) > 2 and re.sub(r'\D', '', r[2])[:8] == i['end'] for r in (f[2] if len(f) > 2 and f[2] else []))), None); w = ' '.join(r[0] for z in i.get('fix', []) for r in (z[2] if len(z) > 2 and z[2] else [])) + ' '.join(str(z[3]) for z in i.get('fix', []) if len(z) > 3)
        if f and re.search(r'종결|Upfront|선급금|계약금', w): o.update(end=None, e0=None, fin=f[0])
    if ty == 'con' and re.search('공시 ?유보|비밀 ?유지|비공개', i.get('who') or '') and len(i['who']) > 8: o['who'] = None   # 상대를 숨긴 까닭을 상대 이름으로 읽은 것 (민테크)
    if ty == 'con' and i.get('amt') and i.get('u'): o['u'] = None
    if ty == 'con' and not i.get('amt') and not i.get('off') and not i.get('bad'):
        r = amount(x)
        if r: o['amt'] = r[0]; o['u'] = None; r[1] and o.update(pct=r[1], of='최근 매출'); o['fl'] = None; r[2] and o.update(fix9=r[2])
    return {k: z for k, z in o.items() if i.get(k) != z}
N_ = lambda s: (lambda m: float(m[0].replace(',', '')) if m else None)(re.search(r'\d[\d,]*(?:\.\d+)?', s or ''))
def amount(x):
    """(금액, 매출 대비 %, 0) 또는 None. 확정 계약금액, 없으면 계약금액 총액. 매출액과 비율이 있으면 셈이 맞아야 한다"""
    b = body(x); C = cells(b); g = lambda *k: next((c[-1] for c in C if any(re.fullmatch(z, sq(re.sub(r'^[\d.\-\s]+', '', q))) for q in c[:-1] for z in k) and re.search(r'\d', c[-1])), '')
    a = N_(g(r'계약금액총액\(원\)', r'계약금액\(원\)', r'계약금액')) or N_(g(r'확정계약금액(?:\(원\))?')); r, p = N_(g(r'최근매출액\(원\)', r'최근매출액')), N_(g(r'매출액대비\(%\)', r'매출액대비'))
    if not a or a < 1e6: return None
    if r and p and abs(a / r * 100 - p) > max(.6, p * .02):   # 비율 칸이 셈과 다르다(AP위성은 30.8%를 '30'으로, 어떤 곳은 매출을 한 자리 빼고 적음). 확정 금액과 총액이 같으면 금액만 믿는다
        f, t = N_(g(r'확정계약금액(?:\(원\))?')), N_(g(r'계약금액총액\(원\)'))
        return (int(a), p if int(a / r * 100) == p else None, 0) if f and f == t and 1 / 12 < a / r * 100 / p < 12 else None
    return int(a), p if r and p else None, 0
KD = {'일': 1, '이': 2, '삼': 3, '사': 4, '오': 5, '육': 6, '칠': 7, '팔': 8, '구': 9}
def kor(s):
    """'칠백오십억' → 75000000000"""
    m = re.fullmatch(r'([일이삼사오육칠팔구십백천]+)(억|조)', s); t = n = 0
    if not m: return None
    for c in m[1]:
        if c in KD: n = KD[c]
        else: t += (n or 1) * {'십': 10, '백': 100, '천': 1000}[c]; n = 0
    return (t + n) * (10 ** 8 if m[2] == '억' else 10 ** 12)
def perp(i, v, L):
    old = dict(r[:2] for r in i.get('raw', []) if len(r) > 1).get('공시 제목', ''); t0 = old or i['t']   # 앞서 바꾼 줄도 원문에서 다시 읽는다
    if i['ty'] not in ('etc', 'coco') or i['ty'] == 'coco' and not old or not re.search('자본으로 ?인정|신종 ?자본 ?증권', t0) or not re.search('발행', t0) or re.search('철회|상환|조기', t0): return {}
    b = v[2]; j = b.rfind('2. 주요내용 | 2. 주요내용'); b = re.sub(r'\s+', ' ', b[j:] if j >= 0 else b)[:3000]; m = re.search(r'(?:발행가액|전자등록 ?총액|발행 ?금액|(?:권면|발행)[^:：|]{0,12}총액|사채 ?총액)\)?[^:：|\-가-힣0-9]{0,14}[:：\-]?(.{4,150}?)(?= [2-9]\. | ○ |$)', b)
    if not m: return {}
    A = [float(z.replace(',', '')) for z in re.findall(r'\d{1,3}(?:,\d{3}){3,}', m[1])] or [float(z.replace(',', '')) * 1e8 for z in re.findall(r'([\d,]+(?:\.\d+)?) ?억', m[1])] or [z for z in map(kor, re.findall(r'[일이삼사오육칠팔구십백천]+[억조]', m[1])) if z]
    a = sum(A) if len(A) > 1 and len(re.findall(r'제\s?\d+-\d+\s?회', m[1])) == len(A) else A[0] if A else 0
    if not 1e9 <= a <= 5e12: return {}
    h = re.search(r'제\s?(\d+)(?:-\d+)?\s?회', b); k = re.search(r'영구 ?(전환사채|신주인수권부 ?사채|교환사채)', b[:700])
    o = {'ty': 'coco', 'amt': int(a), 't': (f'영구 {k[1]}' if k else '신종자본증권') + (f' 제{h[1]}회' if h else ''), 'raw': [['공시 제목', t0], *[r for r in i.get('raw', []) if r[0] != '공시 제목']]}
    return {q: z for q, z in o.items() if i.get(q) != z}
def main(src, dry, show):
    n = collections.Counter(); E = []
    for f in sorted(os.listdir(EVX)):
        if not f.endswith('.js'): continue
        c = f[:-3]; s = open(f'{EVX}/{f}', encoding='utf8').read(); a = s.index(']=') + 2; X, e = json.JSONDecoder().raw_decode(s[a:]); D = None; k = 0
        for i in X['i']:
            if i['ty'] not in ('own', 'sell', 'ma', 'inv') and not (i['ty'] == 'etc' and re.search('자본으로 ?인정|신종 ?자본', i['t']) or i['ty'] == 'coco' and any(r[0] == '공시 제목' for r in i.get('raw', []))) and not (i['ty'] == 'con' and (not i.get('amt') or i.get('u') or re.search('유보|비밀|비공개', i.get('who') or ''))): continue
            if D is None: D = V.docs(src + '/events-doc-kr', c)
            v = D.get(i['no'])
            if not v or len(v[2]) < 100: continue
            o = one(i['ty'], i, v, X['i']) if i['ty'] not in ('etc', 'coco') else perp(i, v, X['i'])
            if not o: continue
            k += 1; E.append((c, i['no'], i['ty'], i['t'][:40], o)); w = '신종자본증권' if i['ty'] in ('etc', 'coco') else '깨진 계약' if 't' in o else '거둬들임' if 'off' in o else '끝난 거래' if 'fin' in o else '계약금액'; n[w] += 1; n[w + ' 2026'] += max(i['d'], i['no'][:8]) >= '20260101'
            for q, z in o.items(): i.pop(q, 0) if z is None else i.__setitem__(q, z)
            i.pop('fix9', 0)
        C = [i for i in X['i'] if i['ty'] == 'coco' and re.match('(?:신종자본증권|영구 .*) 제', i['t'])]
        for i in [i for i in C if i.get('old') == 1]:   # 처음 것과 못 이은 고친 공시: 같은 회차면 하나로
            j = next((j for j in C if j is not i and j['t'] == i['t'] and j.get('sub') == i.get('sub') and j.get('old') != 1 and j['d'] <= i['d']), None)
            if j: j.setdefault('no0', j['no']); j.setdefault('fix', []).append([i['d'], i['no'], []]); j['no'] = i['no']; X['i'].remove(i); k += 1; n['고친 공시를 이음'] += 1
        if k and not dry: open(f'{EVX}/{f}.n', 'w', encoding='utf8').write(s[:a] + json.dumps(X, ensure_ascii=False, separators=(',', ':')) + s[a + e:]); os.replace(f'{EVX}/{f}.n', f'{EVX}/{f}')
    print('바로잡은 공시', sum(v for k, v in n.items() if '2026' not in k), dict(n)); show and [print(*z) for z in E]
if __name__ == '__main__': main(sys.argv[1].rstrip('/'), '--dry' in sys.argv, '--show' in sys.argv)
