#!/usr/bin/env python3
"""산업 화면의 가동률 탭: prorate.py 가 읽은 줄 가운데 반도체 일인 것만 골라 이름을 붙인다.
쓰기: python3 tools/indrate.py <공시 원문 폴더>  → tools/indrate-semi.json (proindx.py 가 읽는다)
분기보고서가 지난해 능력과 실적을 고쳐 적었으면 고친 숫자로 셈한다. 고른 줄이 없거나 원문과 다르면 멈춘다."""
import gzip, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__)); import prorate, promake as M
SEL = {'000660': [('반도체', '반도체')], '000990': [('모두', '부천·상우 합계')], '240810': [('반도체', '반도체 장비')], '232140': [('메모리 웨이퍼 테스터', '메모리 웨이퍼 테스터')],
 '005290': [('반도체 전자재료 > 발안', '반도체 전자재료, 발안')], '357780': [('반도체 > HF 외(단위:ton)', '식각액 등')],
 '074600': [('쿼츠 > 반도체용석영유리 > 한국', '쿼츠웨어, 한국'), ('쿼츠 > 반도체용석영유리 > 대만', '쿼츠웨어, 대만'), ('쿼츠 > 반도체용석영유리 > 독일', '쿼츠웨어, 독일'), ('쿼츠 > 반도체용석영유리 > 미국', '쿼츠웨어, 미국'), ('세정 > 반도체소재부품 세정 > 한국', '부품 세정, 한국'), ('세정 > 반도체소재부품 세정 > 미국', '부품 세정, 미국'), ('세정 > 반도체소재부품 세정 > 중국', '부품 세정, 중국')],
 '195870': [('Kpcs 기준', '개수 기준'), ('Kstrip 기준', '스트립 기준')], '222800': [('공 장', '전체')],
 '183300': [(f'KoMiCo{k} > {w}', f'부품 {w}, {n}') for k, n in (('Anseong', '안성'), ('Hsinchu', '대만 신주'), ('Austin', '미국 오스틴'), ('Hillsboro', '미국 힐즈버러'), ('Wuxi', '중국 우시')) for w in ('세정', '코팅')] + [('KoMiCoShenzhen > 코팅', '부품 코팅, 중국 선전'), ('MiCoCeramics > 세라믹소재 부품', '세라믹 부품, 미코세라믹스')],
 '064760': [('안성공장(Ceramic제품)', 'SiC·흑연 부품, 안성')], '104830': [('N2O 외3품목', 'N2O 외 3품목')], '101490': [('블랭크 마스크 > 본사 및 공장', '블랭크마스크')],
 '067310': [('반도체제조 > 반도체 > 천개', '반도체')], '036540': [('SFA반도체', '패키지, 천안'), ('SFA Semicon Philippines', '패키지, 필리핀')],
 '131970': [('WaferTest', '웨이퍼 테스트'), ('PKGTest', '패키지 테스트'), ('DiePreparation', '다이 준비')]}
ALL = lambda x: {r[0]: r for r in x[2]}
def caps(txt):
    """능력, 실적 표: 이름 전체가 같은 줄만"""
    R, L = M.read(txt); o = {}
    for z in R:
        if z['m'] in ('cap', 'out') and z['v'][0]: o.setdefault((z['m'], z['s'], M.key(z)), (z['v'], L[z['l']][:200]))
    return o
HOW = {('005290', '반도체 전자재료 > 발안'): '기재 없음', ('195870', 'Kpcs 기준'): '수량', ('131970', 'DiePreparation'): '금액'}   # 표를 열어 확인한 것
FIX = {('036540', 'SFA Semicon Philippines'): '반도체 제조 > 패키지 > SFA Semicon Philippines'}   # 확인한 것만 고친 숫자로 셈한다
def head(txt, q):
    """그 줄이 든 표의 머리글"""
    L = txt.split('\n'); i = next(i for i, l in enumerate(L) if l.strip()[:200] == q[:200])
    for j in range(i - 1, max(-1, i - 60), -1):
        if '|' in L[j] and re.search(r'가동 ?[률율]|가동 ?가능|생산 ?가능|20\d\d년|제 ?\d+ ?기', L[j]) and not re.search(r'\d%|\d,\d{3}', L[j]): return re.sub(r'\s+', ' ', L[j]).strip(' |')
    return ''
def main(src):
    O, no = prorate.main(src, '/tmp/rate.json', list(SEL)); out = []; assert not no, no
    for t, L in SEL.items():
        o = O[t]; a, b = ALL(o['now']), ALL(o['yr']); s = gzip.open(f'{src}/{t}.txt.gz', 'rt').read(); H = list(prorate.HEAD.finditer(s)); sec = {}
        for i, h in enumerate(H): sec.setdefault(h[6], prorate.part(s[h.end():H[i + 1].start() if i + 1 < len(H) else len(s)]))
        ca, cb = caps(sec[o['now'][1]]), caps(sec[o['yr'][1]])
        for k in ca.keys() & cb.keys():   # 지난해 숫자를 고쳐 적은 줄 알리기
            v = ca[k][0]
            if len(v) > 1 and v[1] and abs(v[1] / cb[k][0][0] - 1) > .02: print('  고쳐 적음', t, k, cb[k][0][0], '→', v[1])
        for k, n in L:
            x, y = a[k], b[k]; was, q2, no2, note = y[1], [y[3]], o['yr'][1], ''
            c = [float(v.replace(',', '')) for v in re.findall(r'\d[\d,]*\.?\d*(?=%)', x[3])]   # 한 줄에 여러 해를 적은 표: 지난해 칸이 같은지
            if len(c) >= 2 and abs(c[1] - was) > .06: raise SystemExit(f'지난해 칸이 다름 {t} {k} {c} {was}')
            if (t, k) in FIX:
                m = [(v, q) for (w, u, kk), (v, q) in ca.items() if 'Philippines'.lower() in kk]; cap = next(z for z in m if z[0][0] == 1320); act = next(z for z in m if z[0][0] == 856)
                was, q2, no2 = round(act[0][1] / cap[0][1] * 100, 1), [cap[1], act[1]], o['now'][1]; note = f'2025년 사업보고서에는 {y[1]:g}%(능력 335, 실적 133)로 적혔어요. 2026년 3분기 보고서가 2025년 능력을 1,904, 실적을 741로 고쳐 적어서, 고친 숫자로 셈했어요.'
            Hd = lambda no, qq: [head(sec[no], z) for z in qq]
            out.append([t, n, was, x[1], HOW.get((t, k), x[2]), [x[3]], o['now'][1], q2, no2, note, Hd(o['now'][1], [x[3]]), Hd(no2, q2)])
    json.dump({'now': '2026년 1~9월', 'was': '2025년', 'L': out, 'seen': sorted(os.path.basename(f)[:6] for f in os.listdir(src))}, open('tools/indrate-semi.json', 'w'), ensure_ascii=False, indent=0); return out
if __name__ == '__main__':
    r = main(sys.argv[1])
    for x in r: print(x[0], x[1], x[2], '→', x[3], x[4], x[9])
