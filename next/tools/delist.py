#!/usr/bin/env python3
"""상장폐지 결정을 멈춰 달라고 낸 가처분이 지금 어디까지 왔나 → src/delist.json. 질문과 대본이 이미 공시된 것을 다시 묻지 않게 한다
{종목: [상태 'ask' 냄 'ok' 받아들여짐 'no' 기각 'back' 거둬들임, 날(기각과 취하는 본문의 날), 접수번호, 정리매매 [첫날, 마지막 날] 또는 null, 정리매매 공시 번호]}   공시 줄(public/evx)의 제목과 본문만 읽는다. python3 -B tools/delist.py"""
import glob, json, os, re
H = os.path.dirname(os.path.abspath(__file__)); out = {}
for f in sorted(glob.glob(H + '/../public/evx/*.js')):
    s = open(f, encoding='utf8').read()
    if '상장폐지' not in s or not re.search('가처분|정리매매', s): continue
    L = json.loads(re.search(r'\]=(\{.*\});?\s*$', s, re.S)[1])['i']; A, S = [], None
    for e in L:
        if e['d'] < '20250601' or e.get('sub'): continue
        t = re.sub(r'\s', '', e['t']); raw = ' '.join(r[1] for r in e.get('raw', []))
        if re.search(r'상장폐지.*가처분', t):
            k = 'back' if '취하' in t else 'no' if '기각' in t or '각하' in t else 'ok' if '인용' in t else 'ask' if '신청' in t else ''
            if k: A.append((e['d'], {'ask': 0}.get(k, 1), k, e['no'], raw))
        m = re.search(r'정리매매\s*\(\s*(20\d\d)\.(\d\d?)\.(\d\d?)\s*~\s*(20\d\d)\.(\d\d?)\.(\d\d?)', raw)
        if m and (not S or e['d'] > S[2]): S = [f'{m[1]}{int(m[2]):02d}{int(m[3]):02d}', f'{m[4]}{int(m[5]):02d}{int(m[6]):02d}', e['d'], e['no']]
    if not A: continue
    d, _, k, no, raw = max(A); day = d
    m = re.search(r'(20\d\d)\s*[년.]\s*(\d\d?)\s*[월.]\s*(\d\d?)\s*일?[^.]{0,60}(?:취하|기각|인용)', raw) if k != 'ask' else None
    if m and f'{m[1]}{int(m[2]):02d}{int(m[3]):02d}' <= d: day = f'{m[1]}{int(m[2]):02d}{int(m[3]):02d}'
    out[os.path.basename(f)[:-3]] = [k, day, no, S[:2] if S and S[2] >= d else None, S[3] if S and S[2] >= d else '']
json.dump(out, open(H + '/../src/delist.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print(len(out), {k: sum(v[0] == k for v in out.values()) for k in ('ask', 'ok', 'no', 'back')}); print({t: v for t, v in out.items() if v[0] != 'ask'})
