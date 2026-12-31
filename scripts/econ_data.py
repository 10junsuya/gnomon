#!/usr/bin/env python3
"""원자재 화면에 쓸 공식 자료를 받아요: 세계은행 원자재 값(달 평균, CC BY 4.0), CFTC 큰손 포지션(매주, 미국 정부), EIA 원유 재고(매주, 미국 정부). AI 를 쓰지 않아요."""
import csv, io, json, os, re, sys, time, urllib.parse, urllib.request

OUT = os.environ.get("ECON_OUT", "/tmp/out/econ"); err = {}
def get(u, t=90):
    for k in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (Gnomon; +https://github.com/10junsuya/gnomon)"}), timeout=t).read()
        except Exception:
            if k == 2: raise
            time.sleep(3)
def wb():
    import openpyxl
    p = get("https://www.worldbank.org/en/research/commodity-markets").decode("utf-8", "replace"); u = re.search(r'https://[^"\s]+CMO-Historical-Data-Monthly\.xlsx', p)[0]
    b = openpyxl.load_workbook(io.BytesIO(get(u)), read_only=True, data_only=True); R = list(b["Monthly Prices"].iter_rows(values_only=True)); print(b.sheetnames)
    h = next(i for i, r in enumerate(R) if r[1] and "Crude oil, average" in str(r[1])); S = {}
    for j, n in enumerate(R[h]):
        if j and n: S[str(n).strip()] = {"unit": str(R[h + 1][j] or "").strip("()"), "s": [[str(r[0]).replace("M", "-"), round(float(r[j]), 4)] for r in R[h + 2:] if r[0] and re.match(r"\d{4}M\d\d", str(r[0])) and isinstance(r[j], (int, float))]}
    D = [[str(c)[:600] for c in r if c] for r in b["Description"].iter_rows(values_only=True)] if "Description" in b.sheetnames else []
    return {"url": u, "s": S, "desc": [d for d in D if d][:140]}
def cot():
    base = "https://publicreporting.cftc.gov/resource/72hh-3qpy.json?"; O = {}
    for k, c in {"copper": "085692", "wti": "067651", "gold": "088691", "silver": "084691", "gas": "023651", "corn": "002602", "soy": "005602", "wheat": "001602", "coffee": "083731", "sugar": "080732", "cocoa": "073732", "cotton": "033661"}.items():
        q = urllib.parse.urlencode({"cftc_contract_market_code": c, "$order": "report_date_as_yyyy_mm_dd DESC", "$limit": "270"}); r = json.loads(get(base + q))
        O[k] = {"name": r[0]["market_and_exchange_names"], "s": [[x["report_date_as_yyyy_mm_dd"][:10], int(x["open_interest_all"]), int(x["m_money_positions_long_all"]), int(x["m_money_positions_short_all"])] for x in r][::-1]}
    return O
def eia():
    t = get("https://ir.eia.gov/wpsr/table1.csv").decode("latin-1"); return {"url": "https://www.eia.gov/petroleum/supply/weekly/", "rows": [r for r in csv.reader(io.StringIO(t))][:40]}
def ctry():
    I = {"gdp": "NY.GDP.MKTP.CD", "grow": "NY.GDP.MKTP.KD.ZG", "cpi": "FP.CPI.TOTL.ZG", "job": "SL.UEM.TOTL.ZS", "cur": "BN.CAB.XOKA.GD.ZS", "debt": "GC.DOD.TOTL.GD.ZS", "trade": "NE.TRD.GNFS.ZS", "pop": "SP.POP.TOTL"}; O = {}
    for k, i in I.items():
        d = json.loads(get(f"https://api.worldbank.org/v2/country/USA;CHN;EMU;DEU;JPN;GBR;IND;FRA;ITA;CAN;BRA;ESP;KOR;AUS;MEX;IDN;TUR;SAU;CHE;NLD;TWN;VNM;CHL;PER/indicator/{i}?format=json&per_page=2000&date=2015:2026"))
        O[k] = {"meta": d[0].get("lastupdated"), "r": {}}
        for r in d[1] or []:
            if r["value"] is not None: O[k]["r"].setdefault(r["countryiso3code"], []).append([r["date"], round(r["value"], 4)])
    return {"c": O}
def oecd():
    import csv, io
    A = "USA+EA20+EA21+EA+DEU+FRA+ITA+GBR+JPN+CHN+IND+KOR+CAN+BRA+MEX+AUS+TUR+IDN+CHE"
    O, log = {}, []
    for f, st in (("M", "2015-01"), ("Q", "2015-Q1")):
        u = f"https://sdmx.oecd.org/public/rest/data/OECD.SDD.STES,DSD_KEI@DF_KEI,4.0/{A}.{f}.....?startPeriod={st}&dimensionAtObservation=AllDimensions&format=csvfilewithlabels"
        t = get(u)
        t = t.decode("utf-8-sig") if isinstance(t, bytes) else t
        n = 0
        for r in csv.DictReader(io.StringIO(t)):
            n += 1
            k = "|".join(r.get(c, "") for c in ("FREQ", "MEASURE", "UNIT_MEASURE", "ACTIVITY", "ADJUSTMENT", "TRANSFORMATION"))
            x = O.setdefault(k, {"n": " / ".join(r.get(c, "") for c in ("Measure", "Unit of measure", "Economic activity", "Adjustment", "Transformation")), "r": {}})
            try: x["r"].setdefault(r["REF_AREA"], []).append([r["TIME_PERIOD"], round(float(r["OBS_VALUE"]), 4)])
            except ValueError: pass
        log.append([f, n, len(t)])
    for x in O.values():
        for a in x["r"].values(): a.sort()
    return {"log": log, "k": O}
def fill():
    import csv, io
    O = {}
    def oe(n, u):
        try:
            t = get(u).decode("utf-8-sig"); R = {}
            for r in csv.DictReader(io.StringIO(t)):
                R.setdefault("|".join([r["REF_AREA"]] + [r.get(c, "") for c in ("METHODOLOGY", "MEASURE", "UNIT_MEASURE", "ADJUSTMENT", "TRANSFORMATION", "AGE", "SEX")]), []).append([r["TIME_PERIOD"], r["OBS_VALUE"]])
            for v in R.values(): v.sort()
            O[n] = R
        except Exception as e: O[n] = f"{type(e).__name__}: {e}"
    P = "https://sdmx.oecd.org/public/rest/data/"; Q = "?startPeriod=2015-01&dimensionAtObservation=AllDimensions&format=csvfilewithlabels"
    oe("cpi", P + "OECD.SDD.TPS,DSD_PRICES@DF_PRICES_ALL,1.0/JPN+EA20+EA21+EA+EU27_2020.M..CPI.PA._T..GY" + Q)
    oe("une", P + "OECD.SDD.TPS,DSD_LFS@DF_IALFS_UNE_M,1.0/EA20+EA21+EA+EU27_2020+DEU+IND+CHN+BRA.UNE_LF_M...Y._T.Y_GE15..M" + Q)
    def eu(n, u):
        try:
            d = json.loads(get("https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/" + u)); dims, size = d["id"], d["size"]; lab = [sorted(d["dimension"][k]["category"]["index"], key=d["dimension"][k]["category"]["index"].get) for k in dims]; R = {}
            for i, v in d["value"].items():
                i = int(i); c = []
                for z in reversed(size): c.append(i % z); i //= z
                c = [lab[j][q] for j, q in enumerate(reversed(c))]; g = c[dims.index("geo")]; R.setdefault(g, []).append([c[dims.index("time")], v])
            for v in R.values(): v.sort()
            O[n] = {"up": d.get("updated"), "r": R}
        except Exception as e: O[n] = f"{type(e).__name__}: {e}"
    G = "&geo=EA&geo=EA20&geo=EA21&sinceTimePeriod=2015-01&format=JSON"
    eu("hicp1", "prc_hicp_manr?coicop=CP00&unit=RCH_A" + G); eu("hicp2", "prc_hicp_minr?coicop18=TOTAL&unit=RCH_A" + G); eu("unert", "une_rt_m?s_adj=SA&age=TOTAL&unit=PC_ACT&sex=T" + G)
    return {"f": O}
def h10():
    O = {}
    for c, p in {"TWD": "ta", "DKK": "dn", "NOK": "no", "CNY": "ch", "CAD": "ca", "CHF": "sz", "GBP": "uk", "JPY": "ja", "EUR": "eu", "KRW": "ko", "INR": "in", "BRL": "bz"}.items():
        t = get(f"https://www.federalreserve.gov/releases/h10/hist/dat00_{p}.htm").decode("latin-1"); r = re.findall(r"(\d{1,2}-[A-Z]{3}-\d{2})\s*</t[hd]>\s*<td[^>]*>\s*([\d.]+|ND)", t, re.I); r = [x for x in r if x[1] != "ND"]; O[c] = r[-260:]
    return {"r": O}
os.makedirs(OUT, exist_ok=True)
for k, f in (("wb", wb), ("cot", cot), ("eia", eia), ("ctry", ctry), ("oecd", oecd), ("fill", fill), ("h10", h10)):
    try: d = f(); json.dump({"at": time.strftime("%Y-%m-%d"), **d} if k != "cot" else {"at": time.strftime("%Y-%m-%d"), "m": d}, open(f"{OUT}/{k}.json", "w"), ensure_ascii=False, separators=(",", ":")); print(k, "ok", os.path.getsize(f"{OUT}/{k}.json"))
    except Exception as e: err[k] = f"{type(e).__name__}: {e}"; print(k, err[k])
json.dump({"at": time.strftime("%Y-%m-%d %H:%M"), "err": err}, open(f"{OUT}/state.json", "w"), ensure_ascii=False); sys.exit(1 if len(err) == 7 else 0)
