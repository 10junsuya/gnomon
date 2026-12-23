#!/usr/bin/env python3
"""Pro '같은 제품끼리' 시안: 카메라 모듈을 만드는 한국 회사 다섯 곳. 2025년 사업보고서의 줄을 원문과 대조한다."""
import gzip, json, os, sys
def text(t):
    if t in ('011070', '009150'): return gzip.open(f'/tmp/filings-kr/{t}.txt.gz', 'rt').read()
    return json.loads(gzip.open(f'/tmp/bizkr/{t}.json.gz', 'rt').read())['F']
def line(t, s, i, unit=''):      # s = 원문 한 줄, i = 짚을 칸
    if s not in text(t): sys.exit(f'원문에 없음 {t}: {s}')
    a = [x.strip() for x in s.split(' | ')]; return [a[0], a[1:], i - 1, unit]
n = lambda s: float(s.replace(',', ''))
C = [
 dict(t='009150', n='삼성전기', no='20260310003071', scope='광학솔루션 부문', rev=('합계 | 3,814,204 | 3,797,396 | 3,272,012', 1, 2, 100), op=('영업손익 | 609,359 | 66.72% | 135,226 | 14.80% | 168,746 | 18.48% | 913,331', 5), out=('광학솔루션(백만개) | 카메라모듈 | 98 | 114 | 121', 2, 1e6),
      use=('광학솔루션(백만개) | 카메라모듈 | 149 | 98 | 66%', [77, 72, 66], '2024년과 2023년은 만든 수를 만들 수 있는 수로 나눈 값이에요 (114 ÷ 158, 121 ÷ 158).'), per=1,
      cis=('센서 IC | 센서 | 1,293,843 | 49.4% | 삼성전자(*), SONY', 4, ['삼성전자', '소니']), lens=None, act=('ACTUATOR | 구동장치 | 553,712 | 21.1% | ', None, ['해성옵틱스', '액트로'])),
 dict(t='011070', n='LG이노텍', no='20260312001270', scope='광학솔루션 부문', rev=('광학솔루션 | 제품/상품/기타 등 | Camera Module 등 | 18,318,459 | 83.6% | 17,800,120 | 84.0% | 17,294,789 | 83.9%', 3, 5, 100), op=('Ⅱ. 영업이익 | 482,238 | 128,875 | 53,894 | 665,007', 1), out=('광학솔루션 | Camera Module | 구미, 중국, 베트남 | 천 개 | 483,093 | 441,631 | 432,791', 4, 1e3),
      use=('광학솔루션 | Camera Module | 구미, 중국, 베트남 | 천 개 | 591,411 | 483,093 | 81.7%', [67, 71, 82], '2024년과 2023년은 만든 수를 만들 수 있는 수로 나눈 값이에요 (441,631 ÷ 623,513, 432,791 ÷ 646,927).'), per=1,
      cis=('광학솔루션 | Image Sensor | 6,436,276 | 41% | 5,705,637 | 39% | 5,430,680 | 40% | Sony, ST Micro 등', 8, ['소니', 'ST마이크로']), lens=('Lens | 1,948,453 | 13% | 1,654,985 | 11% | 1,451,602 | 11% | Largan, Genius 등', 7, ['라간', '지니어스']), act=('Actuator | 3,785,760 | 24% | 4,205,984 | 29% | 3,769,120 | 28% | Alps, Mitsumi 등', 7, ['알프스', '미쓰미'])),
 dict(t='097520', n='엠씨넥스', no='20260318001219', scope='폰과 자동차 카메라. 이익은 회사 전체', rev2=[('제품 매출 | 모바일 | 카메라모듈 | 716,310 | 56.00 | 620,024 | 58.66 | 493,578 | 52.93', 3, 5), ('제품 매출 | 자동차 | 카메라모듈 | 304,886 | 23.83 | 270,145 | 25.56 | 252,700 | 27.10', 3, 5)], tot=(12792, 520.2), out=('합 계 | 합 계 | 153,462,112 | 131,553,548 | 123,937,200', 2, 1),
      use=('휴대폰용 부품 | 한국/베트남 | 72.57% | 61.89% | 58.17%', [58, 62, 73], '휴대폰용이에요. 자동차용은 90.18%예요.'), per=1,
      cis=('전부문 | 원부자재 | SENSOR | 제품생산 | 416,648 | 48.3% | SAMT SG PTE.LTD, 소니세미컨덕터솔루션코리아', 6, ['에스에이엠티', '소니']), lens=('전부문 | 원부자재 | LENS | 제품생산 | 126,032 | 14.6% | LARGAN PRECISION CO., LTD. , JIANGXI LIAN CHUANG ELECTRONIC CO.,LTD', 6, ['라간', '장시 롄촹']), act=('전부문 | 원부자재 | ACTUATOR | 제품생산 | 84,749 | 9.8% | 재영솔루텍, 거성정밀', 6, ['재영솔루텍', '거성정밀'])),
 dict(t='190510', n='나무가', no='20260318000744', scope='카메라 모듈. 이익은 회사 전체', rev=('CCM | 카메라모듈 | 합 계 | 459,188 | 449,825 | 363,704', 3, 4, 100), tot=(4598.5, 281.9), out=('CCM | NAMUGA PHUTHO Co.,Ltd | 83.6 | 79.4 | 52.6', 2, 1e6),
      use=('Compact Camera Module | 120.0 | 83.6 | 69.69%', [None, None, 70], '앞 두 해의 만들 수 있는 수는 이 보고서에 없어요.'), per=1,
      cis=('원부자재 | SENSOR | 소니코리아 외 13개 | 223,532 | 235,668 | 170,942', 2, ['소니']), lens=('원부자재 | LENS | Sunny Optics외 8개 | 62,844 | 45,610 | 22,309', 2, ['써니옵틱스']), act=('원부자재 | VCM | Henan Hozel Electronics외 1개 | 472 | 272 | 1', 2, ['허난 호젤'])),
 dict(t='091700', n='파트론', no='20260702000296', scope='구동장치, 렌즈, 모터 포함. 이익은 회사 전체', rev=('광메카사업부 | - 카메라모듈, Actuator, Lens, 모터 | 903,831 | 67.0% | 992,102 | 66.7% | 683,131 | 58.3%', 2, 4, 100), tot=(13496, 447.5), out=('모바일용 카메라모듈 | 70,920 | 109,253 | 77,036', 1, 1e3),
      use=('모바일용 카메라모듈 | 70,920 | 109,253 | 77,036', [32, 46, 30], '폰 카메라만이에요. 보고서 가동률 표에 2024년이 빠져 있어, 만든 수 1억 925만 개를 만들 수 있는 수 2억 4,000만 개로 나눠 채웠어요.'), per=0,
      cis=('전부문 | 원재료 | 제품생산 | SENSOR | 카메라 | 437,997 | 36.3% | 에스에이엠티, 소니세미컨덕터솔루션코리아', 7, ['에스에이엠티', '소니']), lens=('전부문 | 원재료 | 제품생산 | LENS | LENS | 129,810 | 10.8% | LARGAN PRECISION, 엘컴텍', 7, ['라간', '엘컴텍']), act=('전부문 | 원재료 | 제품생산 | 기타 | 기타 | 331,683 | 27.5% | MACNICA CYTECH, Bestechnic, 재영솔루텍, 자화전자 등', 7, ['재영솔루텍', '자화전자']))]
out = []
for c in C:
    t = c['t']; m = {}
    rs = [c['rev'][:3]] if 'rev' in c else c['rev2']; raws = [line(t, s, i, '백만 원') for s, i, _ in rs]
    now, was = (sum(n([x.strip() for x in s.split(' | ')][k]) for s, *k2 in rs for k in [k2[w]]) for w in (0, 1))
    m['rev'] = dict(v=now / 100, raw=raws); m['g'] = dict(v=(now / was - 1) * 100, raw=raws, how=f'{now:,.0f} ÷ {was:,.0f} − 1')
    if 'op' in c:
        s, i = c['op']; L = line(t, s, i, '백만 원'); v = n([x.strip() for x in s.split(' | ')][i]); m['opm'] = dict(v=v / now * 100, raw=[L, *raws], how=f'{v:,.0f} ÷ {now:,.0f}')
    else: a, b = c['tot']; m['opm'] = dict(v=b / a * 100, raw=[], how=f'{b:,.0f}억 ÷ {a:,.0f}억', d='이 회사는 카메라만의 이익을 따로 밝히지 않아 회사 전체로 셈했어요. 네 분기 공시를 더한 값이에요.', whole=1)
    s, i, k = c['out']; q = n([x.strip() for x in s.split(' | ')][i]) * k; m['out'] = dict(v=q / 1e8, raw=[line(t, s, i)])
    s, a, d = c['use']; m['use'] = dict(v=a[2], b=a, d=d, raw=[line(t, s, 1 if t == '091700' else 2 if t == '097520' else len(s.split(' | ')) - 1)])
    m['per'] = dict(v=now * 1e6 / q, raw=[*raws, *m['out']['raw']], how=f'{now / 100:,.0f}억 원 ÷ {q / 1e8:.2f}억 개', d='만든 수로 나눈 어림값이에요. 판 수나 진짜 판매값과는 달라요.') if c['per'] else dict(v=None, raw=[], d='매출에 구동장치와 렌즈, 모터가 섞여 있고 만든 수는 폰 카메라만 적어서 셈하지 않았어요.')
    for k in ('cis', 'lens', 'act'):
        x = c[k]
        if not x: m[k] = dict(v=[], raw=[], d='사 오는 곳을 보고서에 적지 않았어요.'); continue
        s, i, nm = x
        if i is None: s = next(l for l in text(t).split('\n') if s in l); s = s[s.index('ACTUATOR'):]; i = len(s.split(' | ')) - 1
        m[k] = dict(v=nm, raw=[line(t, s, i)])
    out.append(dict(t=t, n=c['n'], no=c['no'], scope=c['scope'], m=m)); print(c['n'], {k: (round(v['v'], 1) if isinstance(v['v'], (int, float)) else v['v']) for k, v in m.items()})
p = os.path.join(os.path.dirname(__file__), '..', 'src', 'protwin.json'); json.dump(out, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
