"""경제 지표를 만든 곳에서 가장 옛날부터 받는다. 어림으로 채우지 않는다. 못 받은 것은 적어 둔다"""
import collections, csv, datetime, gzip, html, io, json, os, re, sys, time, urllib.request, zipfile
import xml.etree.ElementTree as X
O = '/tmp/out'; os.makedirs(O, exist_ok=True); UA = {'User-Agent': 'Mozilla/5.0 (compatible; gnomon; +https://github.com/10junsuya/gnomon)', 'Accept-Language': 'en'}; 해 = datetime.date.today().year; out, 못 = {}, {}; E = os.environ.get('ECOS_API_KEY', '').strip()
def get(u, d=None, h=None): return urllib.request.urlopen(urllib.request.Request(u, data=d, headers={**UA, **(h or {})}), timeout=180).read()
def put(k, 이름, s, 단위, 출처, 주소):
    s = {a: v for a, v in s.items() if v is not None}
    if len(s) < 3: 못[k] = f'값 {len(s)}개'; return
    K = sorted(s); out[k] = dict(이름=이름, 단위=단위, 출처=출처, 주소=주소, 값=[[a, s[a]] for a in K]); print(f'{k:28s} {이름[:44]:44s} {K[0]} ~ {K[-1]} {len(K)}개, 마지막 {s[K[-1]]}', flush=True)
def 해보기(n, f):
    try: f(); print('받음', n, flush=True)
    except Exception as e: 못[n] = (type(e).__name__ + ' ' + str(e)).replace(E or '\0', '***')[:160]; print('!! 못 받음', n, 못[n], flush=True)
def 연준(rel, 고를):      # 연준 자료 묶음(SDMX). 고를: 이름표 → (열쇠, 우리말, 단위)
    z = zipfile.ZipFile(io.BytesIO(get(f'https://www.federalreserve.gov/datadownload/Output.aspx?rel={rel}&filetype=zip'))); 있 = []
    for n in z.namelist():
        if not n.endswith('_data.xml'): continue
        for _, e in X.iterparse(z.open(n)):
            if not e.tag.endswith('}Series'): continue
            nm = e.get('SERIES_NAME'); 있.append(nm)
            if nm in 고를:
                k, 말, u = 고를[nm]; put(k, 말, {o.get('TIME_PERIOD'): float(o.get('OBS_VALUE')) for o in e.iter() if o.tag.endswith('}Obs') and o.get('OBS_STATUS') == 'A'}, u, f'미국 연방준비제도 {rel}', f'https://www.federalreserve.gov/releases/{rel.lower()}/')
            e.clear()
    빠 = [n for n in 고를 if n not in 있]; 빠 and print('   이름이 없음', rel, 빠, '| 있는 이름 보기', 있[:400:8], flush=True)
def h10(): 연준('H10', {'RXI_N.B.KO': ('krw', '원/달러', '1달러에 원'), 'RXI_N.B.JA': ('jpy_usd', '엔/달러', '1달러에 엔'), 'RXI$US_N.B.EU': ('usd_eur', '달러/유로', '1유로에 달러'), 'RXI_N.B.CH': ('cny_usd', '위안/달러', '1달러에 위안'), 'RXI$US_N.B.UK': ('usd_gbp', '달러/파운드', '1파운드에 달러'), 'JRXWTFB_N.B': ('dollar', '연준 달러 지수(넓은 것)', '2006-01=100')})
def h15(): 연준('H15', {'RIFSPFF_N.B': ('ffr', '미국 연방기금 금리(실제)', '%'), 'RIFSPFF_N.M': ('ffr_m', '미국 연방기금 금리(달 평균)', '%'), 'RIFLGFCM03_N.B': ('us3m', '미국 국채 3달', '%'), 'RIFLGFCY02_N.B': ('us2y', '미국 국채 2년', '%'), 'RIFLGFCY05_N.B': ('us5y', '미국 국채 5년', '%'), 'RIFLGFCY10_N.B': ('us10y', '미국 국채 10년', '%'), 'RIFLGFCY30_N.B': ('us30y', '미국 국채 30년', '%'), 'RIFLGFCY10_XII_N.B': ('tips10y', '미국 물가연동국채 10년', '%')})
def g17(): 연준('G17', {'IP.B50001.S': ('ip', '미국 산업생산 지수', '2017=100'), 'CAPUTL.B50001.S': ('caput', '미국 공장 가동률', '%')})
def h6(): 연준('H6', {'M2.M': ('m2', '미국 통화량 M2(계절조정)', '십억 달러'), 'M1.M': ('m1', '미국 통화량 M1(계절조정)', '십억 달러')})
def h41(): 연준('H41', {'RESPPMA_N.WW': ('fed_assets', '연준 총자산', '백만 달러')})
B = dict(CUUR0000SA0=('cpi', '미국 소비자물가 지수', '1982-84=100'), CUSR0000SA0=('cpi_sa', '미국 소비자물가 지수(계절조정)', '1982-84=100'), CUUR0000SA0L1E=('core', '미국 근원 소비자물가 지수', '1982-84=100'), WPUFD4=('ppi', '미국 생산자물가 최종수요', '2009-11=100'), WPU00000000=('ppi_all', '미국 생산자물가 모든 상품', '1982=100'), LNS14000000=('unrate', '미국 실업률', '%'), CES0000000001=('nfp', '미국 비농업 고용', '천 명'), CES0500000003=('wage', '미국 시간당 임금', '달러'), JTS000000000000000JOL=('jolts', '미국 빈 일자리', '천 개'), LNS11300000=('lfpr', '미국 경제활동참가율', '%'), CUUR0000SAH1=('cpi_shelter', '미국 물가: 집세', '지수'), CUUR0000SETB01=('cpi_gas', '미국 물가: 휘발유', '지수'), CUUR0000SETG01=('cpi_air', '미국 물가: 항공료', '지수'), CUUR0000SAF11=('cpi_food', '미국 물가: 장보기', '지수'), CUUR0000SEFV=('cpi_out', '미국 물가: 외식', '지수'), CUUR0000SEMD01=('cpi_hosp', '미국 물가: 병원', '지수'), CUUR0000SEHF01=('cpi_elec', '미국 물가: 전기', '지수'), CUUR0000SEHF02=('cpi_cgas', '미국 물가: 도시가스', '지수'), CUUR0000SAA=('cpi_cloth', '미국 물가: 옷', '지수'), CUUR0000SETA01=('cpi_ncar', '미국 물가: 새 차', '지수'), CUUR0000SETA02=('cpi_ucar', '미국 물가: 중고차', '지수'), CUUR0000SEMF01=('cpi_drug', '미국 물가: 약', '지수'), CUUR0000SEGA=('cpi_tob', '미국 물가: 담배', '지수'), CUUR0000SEEB=('cpi_edu', '미국 물가: 학비와 보육', '지수'))
def bls():      # 열쇠 없이 한 번에 10년, 하루 25번까지
    D = collections.defaultdict(dict); y = 해
    while y >= 1913:
        j = json.loads(get('https://api.bls.gov/publicAPI/v1/timeseries/data/', json.dumps({'seriesid': list(B), 'startyear': str(max(1913, y - 9)), 'endyear': str(y)}).encode(), {'Content-Type': 'application/json'}))
        if j.get('status') != 'REQUEST_SUCCEEDED': print('   노동통계국', y, j.get('message')); 못['노동통계국 ' + str(y)] = str(j.get('message'))[:120]; break
        for s in j['Results']['series']:
            for r in s['data']:
                if r['period'][1:].isdigit() and r['period'] <= 'M12' and re.fullmatch(r'-?[\d.]+', r['value']): D[s['seriesID']][f"{r['year']}-{r['period'][1:]}"] = float(r['value'])
        y -= 10; time.sleep(2)
    for i, (k, n, u) in B.items(): put(k, n, D[i], u, '미국 노동통계국', f'https://data.bls.gov/timeseries/{i}')
def bea():
    M = {'DPCERG': ('pce_idx', '미국 개인소비 물가지수', '2017=100'), 'DPCCRG': ('pce_core_idx', '미국 근원 개인소비 물가지수', '2017=100'), 'DPCERC': ('pce', '미국 개인소비', '백만 달러(연율)'), 'A067RC': ('dpi', '미국 처분가능소득', '백만 달러(연율)'), 'A072RC': ('saving', '미국 저축률', '%'), 'A191RL': ('gdp_growth', '미국 실질 GDP 성장률(앞 분기 대비 연율)', '%'), 'A191RC': ('gdp', '미국 명목 GDP', '백만 달러(연율)'), 'A191RX': ('gdp_real', '미국 실질 GDP', '백만 달러(연율)')}; D = collections.defaultdict(dict)
    for f in ('M', 'Q'):
        for l in io.TextIOWrapper(io.BytesIO(get(f'https://apps.bea.gov/national/Release/TXT/NipaData{f}.txt')), 'utf-8', errors='replace'):
            c = l[:12].strip('"').split(',')[0].strip('"')
            if c in M:
                r = next(csv.reader([l])); t = r[1]; D[c, f][t[:4] + '-' + (t[5:7] if f == 'M' else t[4:6])] = float(r[2].replace(',', ''))
    for (c, f), s in D.items():
        k, n, u = M[c]; put(k + ('' if f == 'M' or c.startswith('A191') else '_q'), n + ('' if f == 'M' or c.startswith('A191') else '(분기)'), s, u, '미국 경제분석국', 'https://www.bea.gov/')
def census():      # 소매판매, 주택착공, 내구재 주문: 인구조사국 묶음 파일
    for p, 고 in (('MARTS', [('44X72', 'SM', 'retail', '미국 소매판매(음식점 포함)')]), ('RESCONST', [('ASTARTS', 'TOTAL', 'housing', '미국 주택착공(연율)'), ('APERMITS', 'TOTAL', 'permits', '미국 건축허가(연율)')]), ('M3ADV', [('MDM', 'NO', 'durables', '미국 내구재 새 주문')])):
        try:
            z = zipfile.ZipFile(io.BytesIO(get(f'https://www.census.gov/econ_getzippedfile/?programCode={p}'))); t = z.read(z.namelist()[0]).decode('utf-8', 'replace'); S = {}; cur = None
            for l in t.split('\n'):
                l = l.strip()
                if re.match(r'^[A-Z_ ]+$', l): cur = l; S[cur] = []; continue
                if cur and l: S[cur].append(next(csv.reader([l])))
            T = lambda k: S[k]; 갈 = {r[0]: r[1] for r in T('CATEGORIES')[1:]}; 종 = {r[0]: r[1] for r in T('DATA TYPES')[1:]}; 때 = {r[0]: r[1] for r in T('TIME PERIODS')[1:]}; 머 = T('DATA')[0]; M = {'Jan': '01', 'Feb': '02', 'Mar': '03', 'Apr': '04', 'May': '05', 'Jun': '06', 'Jul': '07', 'Aug': '08', 'Sep': '09', 'Oct': '10', 'Nov': '11', 'Dec': '12'}
            for c, d, k, n in 고:
                s = {}
                for r in T('DATA')[1:]:
                    r = dict(zip(머, r)); 지 = r.get('geo_idx', '1')
                    if 갈.get(r['cat_idx']) == c and 종.get(r['dt_idx']) == d and r['et_idx'] == '0' and r['is_adj'] == '1' and 지 == '1':
                        m = re.match(r'([A-Z][a-z]{2})-?(\d{4})', 때.get(r['per_idx'], '')); v = r['val']
                        if m and re.fullmatch(r'-?[\d.]+', v): s[f'{m[2]}-{M[m[1]]}'] = float(v)
                put(k, n, s, '백만 달러' if k in ('retail', 'durables') else '천 채', '미국 인구조사국', 'https://www.census.gov/economic-indicators/')
                if not s: print('   ', p, '갈래', list(갈.items())[:12], '종류', list(종.items())[:12])
        except Exception as e: 못['인구조사국 ' + p] = type(e).__name__ + ' ' + str(e)[:100]; print('!!', p, 못['인구조사국 ' + p])
def eia():      # 열쇠 없이 받는 누리집 파일. 재고와 생산만(값은 남의 것이라 안 받음)
    import xlrd
    for c, p, k, n, u in (('WCESTUS1', 'pet', 'oil_stock', '미국 원유 재고(비축유 빼고)', '천 배럴'), ('WCSSTUS1', 'pet', 'spr', '미국 전략비축유', '천 배럴'), ('WGTSTUS1', 'pet', 'gasoline_stock', '미국 휘발유 재고', '천 배럴'), ('WDISTUS1', 'pet', 'distillate_stock', '미국 경유·난방유 재고', '천 배럴'), ('WCRFPUS2', 'pet', 'oil_prod', '미국 원유 생산', '하루 천 배럴'), ('WPULEUS3', 'pet', 'refinery', '미국 정유소 가동률', '%'), ('NW2_EPG0_SWO_R48_BCF', 'ng', 'gas_stock', '미국 천연가스 재고', '십억 세제곱피트')):
        try:
            b = xlrd.open_workbook(file_contents=get(f'https://www.eia.gov/dnav/{p}/hist_xls/{c}w.xls')); w = b.sheet_by_index(1); put(k, n, {str(datetime.date(*xlrd.xldate_as_tuple(r[0].value, b.datemode)[:3])): r[1].value for r in w.get_rows() if r[0].ctype in (2, 3) and r[1].ctype == 2}, u, '미국 에너지정보청(EIA)', f'https://www.eia.gov/dnav/{p}/hist/LeafHandler.ashx?n={p.upper()}&s={c}&f=W')
        except Exception as e: 못['EIA ' + c] = type(e).__name__ + ' ' + str(e)[:80]; print('!!', c, 못['EIA ' + c])
def ecb():
    for c, k, n, u in (('FM/B.U2.EUR.4F.KR.DFR.LEV', 'ecb_rate', '유럽중앙은행 예금금리', '%'), ('FM/B.U2.EUR.4F.KR.MRR_FR.LEV', 'ecb_mro', '유럽중앙은행 기준금리', '%'), ('ICP/M.U2.N.000000.4.ANR', 'eu_hicp_old', '유로지역 소비자물가(1년 전 대비)', '%'), ('ICP/M.U2.N.XEF000.4.ANR', 'eu_core_old', '유로지역 근원 물가(1년 전 대비)', '%'), ('EXR/D.USD.EUR.SP00.A', 'eurusd_ecb', '달러/유로(유럽중앙은행)', '1유로에 달러')):
        try: R = list(csv.DictReader(io.StringIO(get(f'https://data-api.ecb.europa.eu/service/data/{c}?format=csvdata').decode()))); put(k, n, {r['TIME_PERIOD']: float(r['OBS_VALUE']) for r in R if r['OBS_VALUE'] not in ('', 'NaN')}, u, '유럽중앙은행', 'https://data.ecb.europa.eu/')
        except Exception as e: 못['ECB ' + k] = type(e).__name__ + ' ' + str(e)[:80]; print('!!', k, 못['ECB ' + k])
def estat():      # 유럽중앙은행 옛 자료가 2025년 12월에서 멈춰, 유럽통계청에서 2026년까지 받는다
    for d, c, k, n in (('prc_hicp_minr', 'TOTAL', 'eu_hicp', '유로지역 소비자물가(1년 전 대비)'), ('prc_hicp_minr', 'TOT_X_NRG_FOOD', 'eu_core', '유로지역 근원 물가(1년 전 대비)'), ('prc_hicp_manr', 'CP00', 'eu_hicp_b', '유로지역 소비자물가(1년 전 대비, 옛 표)')):
        for q in (f'coicop18={c}&geo=EA', f'coicop18={c}&geo=EA21', f'coicop={c}&geo=EA', f'coicop={c}&geo=EA20'):
            try:
                j = json.loads(get(f'https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/{d}?format=JSON&lang=en&freq=M&unit=RCH_A&{q}')); I = {v: t for t, v in j['dimension']['time']['category']['index'].items()}
                if not j['value']: continue
                put(k, n, {I[int(i)]: v for i, v in j['value'].items()}, '%', '유럽통계청', f'https://ec.europa.eu/eurostat/databrowser/view/{d}/'); break
            except Exception as e: print('   유럽통계청', d, q, type(e).__name__, str(e)[:90])
def ecos():
    if not E: raise RuntimeError('이 저장소에 한국은행 열쇠가 없음')
    def 항목(t): return json.loads(get(f'https://ecos.bok.or.kr/api/StatisticItemList/{E}/json/kr/1/300/{t}'))['StatisticItemList']['row']
    for t, 찾, cyc, k, n in (('722Y001', '한국은행 기준금리', 'D', 'bok', '한국 기준금리'), ('817Y002', '국고채(3년)', 'D', 'kr3y', '한국 국고채 3년'), ('817Y002', '국고채(10년)', 'D', 'kr10y', '한국 국고채 10년'), ('817Y002', '회사채(3년, AA-)', 'D', 'krcorp', '한국 회사채 3년 AA-'), ('901Y009', '총지수', 'M', 'kcpi', '한국 소비자물가 지수'), ('404Y014', '총지수', 'M', 'kppi', '한국 생산자물가 지수'), ('401Y015', '총지수', 'M', 'kimpx', '한국 수입물가 지수'), ('402Y014', '총지수', 'M', 'kexpx', '한국 수출물가 지수'), ('901Y118', '수출', 'M', 'export', '한국 수출'), ('901Y118', '수입', 'M', 'import', '한국 수입'), ('511Y002', '소비자심리지수', 'M', 'ccsi', '한국 소비자심리지수'), ('301Y013', '경상수지', 'M', 'ca', '한국 경상수지'), ('200Y102', '국내총생산(GDP)(실질, 계절조정, 전기비)', 'Q', 'kgdp', '한국 실질 GDP 성장률(전기비)'), ('151Y001', '가계신용', 'Q', 'khh', '한국 가계신용'), ('731Y001', '원/미국달러(매매기준율)', 'D', 'krw_bok', '원/달러 매매기준율')):
        try:
            L = 항목(t); c = next((x for x in L if x['ITEM_NAME'].replace(' ', '') == 찾.replace(' ', '') and x['CYCLE'] == cyc), None) or next((x for x in L if x['ITEM_NAME'].replace(' ', '').startswith(찾.replace(' ', '')[:6]) and x['CYCLE'] == cyc), None)
            if not c: 못['ECOS ' + k] = '항목을 못 찾음 ' + str([(x['ITEM_NAME'], x['CYCLE']) for x in L][:8]); print('!!', k, 못['ECOS ' + k][:300]); continue
            s = {}; 부 = c['START_TIME']; 끝 = {'D': f'{해}1231', 'M': f'{해}12', 'Q': f'{해}Q4'}[cyc]; i = 1; 곁 = {'511Y002': '/99988'}.get(t, '')
            while True:
                j = json.loads(get(f'https://ecos.bok.or.kr/api/StatisticSearch/{E}/json/kr/{i}/{i + 9999}/{t}/{cyc}/{부}/{끝}/{c["ITEM_CODE"]}{곁}')).get('StatisticSearch') or {}; r = j.get('row') or []
                for x in r:
                    a = x['TIME']; a = a[:4] + '-' + a[4:6] + ('-' + a[6:8] if cyc == 'D' else ''); s.setdefault(a, float(x['DATA_VALUE'])) if x.get('DATA_VALUE') else 0
                i += 10000
                if len(r) < 10000: break
            put(k, n, s, c.get('UNIT_NAME') or '', f'한국은행 ECOS {t} {c["ITEM_NAME"]}', 'https://ecos.bok.or.kr/')
        except Exception as e: 못['ECOS ' + k] = (type(e).__name__ + ' ' + str(e)).replace(E, '***')[:120]; print('!!', k, 못['ECOS ' + k])
일 = (('한국은행', ecos),) if os.environ.get('ONLYKR') else (('환율', h10), ('미국 금리', h15), ('산업생산', g17), ('통화량', h6), ('연준 자산', h41), ('노동통계국', bls), ('경제분석국', bea), ('인구조사국', census), ('에너지 재고', eia), ('유럽', ecb), ('유럽 물가', estat))
for n, f in 일: 해보기(n, f)
with gzip.open(O + '/econ.json.gz', 'wt', encoding='utf-8') as f: json.dump({'받은날': str(datetime.date.today()), '지표': out, '못 받음': 못}, f, ensure_ascii=False)
print('모두', len(out), '값', sum(len(v['값']) for v in out.values()), '크기', os.path.getsize(O + '/econ.json.gz'), '못 받음', json.dumps(못, ensure_ascii=False)); sys.exit(len(out) < 5)
