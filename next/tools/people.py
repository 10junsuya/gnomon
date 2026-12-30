#!/usr/bin/env python3
"""공시 줄에 나오는 사람 이름 → src/people.json {접수번호: [이름, …]} (읽는 것 src/people.js). 화면의 우리 말에는 사람 이름을 쓰지 않는다. AI 없음
대표이사 변경은 모두 사람이라 여기 없다. 나머지는 상대, 최대주주, 파는 쪽, 사는 쪽, 담보로 맡긴 이, 소송을 낸 쪽에서 성으로 시작하는 두 자에서 네 자를 찾고,
원문에서 그 이름 앞뒤에 주식회사, (주), 조합 따위가 붙거나 상장회사 이름이면 회사로 본다. 두 자 이름은 하나씩 보고 TWO 에 적은 것만
python3 -B tools/people.py <공시 글 폴더(events-doc-kr)>"""
import collections, glob, json, multiprocessing as mp, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import proevx as V
S1 = '김이박최정강조윤장임한오서신권황안송류유홍전고문양손배백허남심노하곽성차주우구나민진지엄원채천방공현함변염여추도소석선설마길연위표명기반왕금옥육인맹제모탁국어은편용'; S2 = '남궁|황보|제갈|사공|선우|서문|독고|동방'
FLD = ('누구에게', '바뀌기 전', '바뀐 뒤', '파는 쪽', '사는 쪽', '넘기는 쪽', '낸 쪽', '소송을 낸 쪽', '원고'); TY = {'own', 'pledge', 'ma', 'sell', 'inv', 'law', 'give', 'guar', 'fraud', 'paid', 'cb', 'con', 'cbback', 'etc', 'reorg'}
PAT = re.compile(rf'(?:{S2})[가-힣]{{1,2}}|[{S1}][가-힣]{{1,2}}')
NOT = set('소방청 조달청 임직원 신청인 인슐렛 원고 임원 성남시 현대차 기상청 국인청 유니램 위니아 제네스 제약사 오너브 이케이 나노스 조안나 유성사'.split())   # 사람이 아닌 것 (결과를 모두 훑고 적었다)
TWO = {'박찬', '허훈', '현민'}
def toks(z):
    z = re.sub(r'\([^)]*\)|\d+\.\s*|[外외] ?\d* ?(?:인|명)?|[\d.]+ ?%', ' ', z); return [re.sub(r'\s', '', x) if re.fullmatch(r'\s*[가-힣] [가-힣] [가-힣]\s*', x) else x.strip() for x in re.split(r'[,/;·&]| 및 |와 |과 |\s{2,}', z)]
def one(a):
    f, dc = a; t = os.path.basename(f)[:6]
    try: s = open(f, encoding='utf8').read(); I = json.JSONDecoder().raw_decode(s[s.index(']=') + 2:])[0]['i']
    except (OSError, ValueError): return {}, []
    C = []
    for i in I:
        if i['ty'] not in TY: continue
        z = [i.get('who') or ''] + [r[1] for r in i.get('raw', []) if len(r) > 1 and r[0] in FLD] + ([re.split(r'담보, ?', i['t'])[-1]] if i['ty'] == 'pledge' and '담보,' in i['t'] else [])
        z += [BUY.get(i['no'], '')]; n = {x for y in z for x in toks(y) if PAT.fullmatch(x)}; n |= {m[1] for r in i.get('raw', []) if len(r) > 1 for m in re.finditer(rf'(?<![가-힣])({PAT.pattern}) ?[外외] ?\d+ ?[인명]', str(r[1]))}; n = {x for x in n if x not in NM and x not in NOT}
        if n: C.append((i, n))
    if not C: return {}, []
    D = V.docs(dc, t); O = {}; U = []
    for i, n in C:
        x = re.sub(r'[ \t\n]+', ' ', D.get(i['no'], ['', '', ''])[2]); keep = []
        for w in n:
            q = re.escape(w)
            if re.search(rf'(?:주식회사|㈜|\(주\)|유한회사|유한책임회사|재단법인|사단법인|농업회사법인) ?{q}|{q} ?(?:주식회사|㈜|\(주\)|유한|조합|홀딩스|그룹|코퍼|투자|파트너)', x) and sum(1 for v in n if len(v) == 3) < 3: continue
            if len(re.sub(rf'^(?:{S2})', 'X', w)) >= (3 if not re.match(S2, w) else 2) or w in TWO: keep.append(w)
            else: U.append((t, i['ty'], w))
        if keep: O[i['no']] = sorted(keep)
    return O, U
NM = set(); BUY = {}
def main(dc):
    s = open(H + '/../public/prokr.js', encoding='utf8').read(); P = json.JSONDecoder().raw_decode(s[s.index('{'):])[0]['co']; NM.update(re.sub(r'\s', '', c[0]) for c in P.values()); BUY.update({k: str(v[0] or '') for k, v in json.load(open(H + '/../src/evmore.json', encoding='utf8')).get('own', {}).items() if v}); O, U = {}, []
    with mp.Pool(4) as p:
        for o, u in p.imap_unordered(one, [(f, dc) for f in sorted(glob.glob(H + '/../public/evx/*.js'))], chunksize=20): O.update(o); U += u
    for f in glob.glob(H + '/../public/evx/*.js'):   # 'Young K.Park(박영근 전 대표이사)' 처럼 괄호 속 이름
        for m in re.finditer(r'"no":"(\d{14})"(?:(?!"no":).){0,600}?"(?:who|ln)":"([^"]*\((' + PAT.pattern + r') 전 ?대표이사\))"', open(f, encoding='utf8').read()): O[m[1]] = sorted(set(O.get(m[1], []) + [m[2], m[3]]))
    json.dump(O, open(H + '/../src/people.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'), sort_keys=True)
    c = collections.Counter(w for v in O.values() for w in v); print('사람 이름이 있는 공시', len(O), '이름', len(c), '| 근거가 없어 둔 것', len(U)); '--show' in sys.argv and (print(' '.join(sorted(c))), print(collections.Counter(w for _, _, w in U).most_common(80)))
if __name__ == '__main__': main(sys.argv[1].rstrip('/'))
