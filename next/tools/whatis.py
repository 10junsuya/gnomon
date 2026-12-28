#!/usr/bin/env python3
"""뜻 모를 제품 이름의 풀이와, 첫 줄에 무엇을 파는지 없던 회사의 한 문장. tools/whathand.txt(손으로 고른 것)를 그 회사 보고서(3분기보고서와 사업보고서의 '사업의 내용')와 맞춰 보고 → src/whatis.json
풀이의 낱말이 보고서에 하나도 없으면(영어를 그대로 옮긴 EN 의 말은 빼고) 그 풀이를 쓰지 않는다. 이름이 보고서에 없어도 쓰지 않는다.   python3 whatis.py <보고서 원문 폴더> <사업보고서 글 폴더>"""
import gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); FIL, BK = (sys.argv[1:] + ['/tmp/ai30/g/fil', '/tmp/ai-j13/corpus/kr'])[:2]
# 영어 이름이나 어려운 말을 그대로 옮긴 쉬운 말이라 보고서에 그 글자가 없어도 되는 것
EN = set('공장 아세톤 아세토니트릴 주입관 끝난 골라 재배치하는 휘어지는 회로기판 변압기 넣고 빼는 분사판 올리는 떼어 낸 담는 붙이는 설치와 수리 탁상형 용기 잉곳 변속기용 곧게 움직이게 병뚜껑 레저용 냉난방 방한복용 차축 스테핑모터 테스트 고철 경첩 운반선 뒷면 휴대폰 조작 보정 결합 안쪽 절단 부품 웨이퍼 탄화규소 테두리 잇는 돕는 없애는 깎는 뼈'.split())
sq = lambda s: re.sub(r'\s', '', s).lower()
def text(t):
    x = ''
    try: x = gzip.open(f'{FIL}/{t}.txt.gz', 'rt', errors='ignore').read()
    except OSError: pass
    try: R = json.load(gzip.open(f'{BK}/{t}.json.gz'))['reports']; x += json.dumps(R[max(R)].get('biz') or '', ensure_ascii=False)
    except OSError: pass
    return sq(x)
JO = r'(?:에서|으로|에게|용|와|과|을|를|의|이|가|은|는|에|한|된|로|인|하는|예요|이에요|해요|회사예요)?$'
def main():
    D = {}; O = {'n': {}, 's': {}}; bad = []
    for l in open(H + '/whathand.txt', encoding='utf-8'):
        c = l.rstrip('\n').split('|')
        if l[0] != '#' and len(c) >= 3: D.setdefault(c[1] if c[0] == 'S' else c[0], []).append(c)
    for t, L in D.items():
        x = text(t)
        if not x: bad.append((t, '보고서 없음')); continue
        for c in L:
            if c[0] == 'S': O['s'][t] = c[2]; continue
            w = [z for z in re.split(r'[\s·,]+', c[2]) if len(z) > 1]; no = [z for z in w if z not in EN and not any(re.sub(JO, '', y) in EN for y in (z,)) and sq(re.sub(JO, '', z)) not in x and not (len(z) > 3 and any(sq(z[:i]) in x and sq(re.sub(JO, '', z[i:])) in x for i in range(2, len(z) - 1)))]
            if len(no) * 2 >= len(w) + 1 or len(w) == 1 and no or not any(sq(p) in x for p in re.split(r'[·/ ()]|등$|외$|사업|부문', c[1]) if len(p) > 1): bad.append((t, c[1], c[2], no)); continue
            O['n'].setdefault(t, {})[c[1]] = [c[2]] + ([c[3]] if len(c) > 3 and c[3] else [])
    json.dump(O, open(os.environ.get('OUT', H + '/../src/whatis.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    print(f"이름 풀이 {sum(map(len, O['n'].values()))}개 {len(O['n'])}곳, 하는 일 {len(O['s'])}곳, 보고서에 없어 뺀 것 {len(bad)}", bad[:20])
if __name__ == '__main__': main()
