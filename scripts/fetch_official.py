"""지표를 만든 곳에서 바로 받아 data/official.json 에 넣어요 (중간에서 모아 파는 곳은 쓰지 않아요)

환율 달러 지수: 미국 연준 H.10 / 미국 국채 금리: 재무부 / 기준금리: 연준 / 물가와 고용: 노동통계국 / 개인소비 물가: 경제분석국
한국 기준금리, 국고채, 소비자물가: 한국은행 ECOS / 원자재 달 평균: 세계은행
빈 달은 비워 둬요. 어림으로 채우지 않아요. 실패한 지표는 앞서 받은 값을 그대로 두고 err 에 적어요.
"""
import csv, datetime as dt, html, io, json, os, re, sys, urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

OUT = Path(__file__).resolve().parent.parent / "data" / "official.json"
NOW = dt.datetime.now(ZoneInfo("Asia/Seoul")); Y = NOW.year
ECOS = os.environ.get("ECOS_API_KEY", "").strip()
UA = {"User-Agent": "Mozilla/5.0 (compatible; gnomon; +https://github.com/10junsuya/gnomon)", "Accept-Language": "en"}
MON = {m: i + 1 for i, m in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split())}


def get(u, data=None, head=None):
    r = urllib.request.Request(u, data=data, headers={**UA, **(head or {})})
    with urllib.request.urlopen(r, timeout=90) as f:
        return f.read()


def text(u):
    return get(u).decode("utf-8", "replace")


def cells(h):
    for r in re.findall(r"<tr[^>]*>(.*?)</tr>", h, re.S | re.I):
        yield [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", c))).strip() for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", r, re.S | re.I)]


def h10(name):
    """연준 H.10 매일 값. 19-DEC-26 같은 날짜"""
    out = {}
    for c in cells(text(f"https://www.federalreserve.gov/releases/h10/{name}")):
        m = len(c) == 2 and re.fullmatch(r"(\d{1,2})-([A-Z]{3})-(\d{2})", c[0].upper())
        if m and re.fullmatch(r"[\d.,]+", c[1]):
            out[f"20{m[3]}-{MON[m[2]]:02d}-{int(m[1]):02d}"] = float(c[1].replace(",", ""))
    return out


def ust():
    out = {"2 Yr": {}, "10 Yr": {}}
    for y in range(Y - 3, Y + 1):
        t = text(f"https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/{y}/all?type=daily_treasury_yield_curve&field_tdr_date_value={y}&page&_format=csv")
        for r in csv.DictReader(io.StringIO(t)):
            m, d, yy = r["Date"].split("/")
            for k in out:
                if r.get(k):
                    out[k][f"{yy}-{m}-{d}"] = float(r[k])
    return out


def fomc():
    """연준 정책금리 결정표. 범위의 윗값"""
    h = text("https://www.federalreserve.gov/monetarypolicy/openmarket.htm"); out = {}
    for y, b in re.findall(r"<h4[^>]*>\s*(20\d\d)\s*</h4>(.*?)(?=<h4|$)", h, re.S):
        for c in cells(b):
            m = re.match(r"([A-Z][a-z]+)\.? (\d+)", c[0]) if c else None
            v = re.findall(r"\d+\.\d+", c[-1]) if m else []
            if v:
                out[f"{y}-{MON[m[1][:3].upper()]:02d}-{int(m[2]):02d}"] = float(v[-1])
    return out


def bls(ids):
    out = {i: {} for i in ids}
    for a in (Y - 8, Y - 4):   # 열쇠 없이 한 번에 10년까지
        j = json.loads(get("https://api.bls.gov/publicAPI/v1/timeseries/data/", json.dumps({"seriesid": ids, "startyear": str(a), "endyear": str(min(Y, a + 4))}).encode(), {"Content-Type": "application/json"}))
        if j.get("status") != "REQUEST_SUCCEEDED":
            raise RuntimeError(str(j.get("message"))[:160])
        for s in j["Results"]["series"]:
            for r in s["data"]:
                if r["period"][1:].isdigit() and r["period"] != "M13" and re.fullmatch(r"-?[\d.]+", r["value"]):
                    out[s["seriesID"]][f"{r['year']}-{r['period'][1:]}"] = float(r["value"])
    return out


def yoy(s):
    o = {}
    for k, v in s.items():
        p = s.get(f"{int(k[:4]) - 1}{k[4:]}")
        if p:
            o[k] = round((v / p - 1) * 100, 1)
    return o


ITEMS = (("집세", "CUUR0000SAH1"), ("휘발유", "CUUR0000SETB01"), ("항공료", "CUUR0000SETG01"), ("장보기", "CUUR0000SAF11"), ("외식", "CUUR0000SEFV"), ("병원", "CUUR0000SEMD01"), ("전기", "CUUR0000SEHF01"),
         ("도시가스", "CUUR0000SEHF02"), ("옷", "CUUR0000SAA"), ("새 차", "CUUR0000SETA01"), ("중고차", "CUUR0000SETA02"), ("약", "CUUR0000SEMF01"), ("담배", "CUUR0000SEGA"), ("학비와 보육", "CUUR0000SEEB"))


def bea():
    """개인소비 물가지수 (DPCERG)"""
    out = {}
    for l in io.TextIOWrapper(io.BytesIO(get("https://apps.bea.gov/national/Release/TXT/NipaDataM.txt")), "utf-8", errors="replace"):
        if l.startswith(("DPCERG,", '"DPCERG",')):
            r = next(csv.reader([l])); out[r[1][:4] + "-" + r[1][5:7]] = float(r[2].replace(",", ""))
    if not out:
        raise RuntimeError("DPCERG 줄이 없음")
    return {k: v for k, v in out.items() if int(k[:4]) >= Y - 8}


def ecos(code, cyc, item, since):
    end = {"D": NOW.strftime("%Y%m%d"), "M": NOW.strftime("%Y%m")}[cyc]
    j = json.loads(get(f"https://ecos.bok.or.kr/api/StatisticSearch/{ECOS}/json/kr/1/10000/{code}/{cyc}/{since}/{end}/{item}"))
    r = j.get("StatisticSearch", {}).get("row")
    if not r:
        raise RuntimeError(str(j)[:160])
    return {(x["TIME"][:4] + "-" + x["TIME"][4:6] + ("-" + x["TIME"][6:8] if cyc == "D" else "")): float(x["DATA_VALUE"]) for x in r if x.get("DATA_VALUE")}


def steps(s):
    o, p = {}, None
    for k in sorted(s):
        if s[k] != p:
            o[k] = p = s[k]
    return o


def wb():
    """세계은행 원자재 달 평균. 파일 주소가 해마다 바뀌어 안내 화면에서 찾아요"""
    import openpyxl
    p = text("https://www.worldbank.org/en/research/commodity-markets"); u = re.search(r'https://[^"\s]+CMO-Historical-Data-Monthly\.xlsx', p)[0]
    w = openpyxl.load_workbook(io.BytesIO(get(u)), read_only=True, data_only=True)["Monthly Prices"]; R = list(w.iter_rows(values_only=True))
    h = next(i for i, r in enumerate(R) if any("Crude oil, WTI" in str(c) for c in r)); N = [str(c or "").strip(" *") for c in R[h]]; out = {}
    for k, n in (("wti", "Crude oil, WTI"), ("brent", "Crude oil, Brent"), ("gas", "Natural gas, US"), ("copper", "Copper"), ("alum", "Aluminum"), ("nickel", "Nickel"), ("iron", "Iron ore, cfr spot"), ("wheat", "Wheat, US HRW"), ("soy", "Soybeans"), ("palm", "Palm oil"), ("sugar", "Sugar, world"), ("coffee", "Coffee, Arabica"), ("cocoa", "Cocoa"), ("gold", "Gold")):
        c = next((i for i, x in enumerate(N) if x.lower() == n.lower()), None)
        if c is not None:
            out[k] = [{f"{r[0][:4]}-{r[0][5:7]}": round(float(r[c]), 4) for r in R[h + 1:] if r[0] and re.fullmatch(r"\d{4}M\d\d", str(r[0])) and int(str(r[0])[:4]) >= Y - 8 and isinstance(r[c], (int, float))}, str(R[h + 1][c] or "").strip("()")]
    out["_names"] = N
    return out


def main():
    old = json.loads(OUT.read_text()) if OUT.exists() else {"ind": {}}; ind, err = dict(old["ind"]), {}
    d3 = f"{Y - 3}-01-01"; CAL = {}
    def put(k, s, src, url, p=None, **x):
        s = {a: v for a, v in s.items() if a >= (d3 if len(a) == 10 and not x.get("step") else str(Y - 7))}
        if len(s) < 3:
            raise RuntimeError(f"{k} 값 {len(s)}개")
        x.pop("step", 0); ind[k] = {"src": src, "url": url, "at": NOW.strftime("%Y-%m-%d"), **x, "s": [[a, round(s[a], p) if p is not None else s[a]] for a in sorted(s)]}
    def fx():
        u = "https://www.federalreserve.gov/releases/h10/"; S = "미국 연방준비제도 H.10"
        a, j, e = h10("hist/dat00_ko.htm"), h10("hist/dat00_ja.htm"), h10("hist/dat00_eu.htm")
        put("usd", a, S, u + "hist/dat00_ko.htm", 2); put("jpy", {k: a[k] / j[k] * 100 for k in a if k in j}, S, u + "hist/dat00_ja.htm", 2); put("eur", {k: a[k] * e[k] for k in a if k in e}, S, u + "hist/dat00_eu.htm", 2)
    def dxy():
        put("dollar", h10("summary/jrxwtfb_nb.htm"), "미국 연방준비제도 H.10", "https://www.federalreserve.gov/releases/h10/summary/jrxwtfb_nb.htm", 2)
    def tr():
        t = ust(); u = "https://home.treasury.gov/policy-issues/financing-the-government/interest-rate-statistics"
        put("us2y", t["2 Yr"], "미국 재무부", u, 2); put("us10y", t["10 Yr"], "미국 재무부", u, 2)
    def fo():
        put("fomc", fomc(), "미국 연방준비제도", "https://www.federalreserve.gov/monetarypolicy/openmarket.htm", 2, step=1)
    def la():
        b = bls(["CUUR0000SA0", "CUUR0000SA0L1E", "WPUFD4", "LNS14000000", "CES0000000001"] + [x for _, x in ITEMS]); S = "미국 노동통계국"
        put("cpi", yoy(b["CUUR0000SA0"]), S, "https://www.bls.gov/cpi/"); put("core", yoy(b["CUUR0000SA0L1E"]), S, "https://www.bls.gov/cpi/"); put("ppi", yoy(b["WPUFD4"]), S, "https://www.bls.gov/ppi/"); put("unrate", b["LNS14000000"], S, "https://www.bls.gov/cps/")
        n = b["CES0000000001"]; k = sorted(n); put("nfp", {y: n[y] - n[x] for x, y in zip(k, k[1:]) if (int(y[:4]) * 12 + int(y[5:])) - (int(x[:4]) * 12 + int(x[5:])) == 1}, S, "https://www.bls.gov/ces/", 0)
        ref = ind["cpi"]["s"][-1][0]; rows = [[n, yoy(b[x]).get(ref)] for n, x in ITEMS]
        ind["items"] = {"src": S, "url": "https://www.bls.gov/cpi/", "at": NOW.strftime("%Y-%m-%d"), "ref": ref, "rows": [x for x in rows if x[1] is not None]}
    def pc():
        put("pce", yoy(bea()), "미국 경제분석국", "https://www.bea.gov/data/personal-consumption-expenditures-price-index")
    def kr():
        S = "한국은행 ECOS"; u = "https://ecos.bok.or.kr/"
        put("bok", steps(ecos("722Y001", "D", "0101000", f"{Y - 8}0101")), S, u, 2, step=1, table="722Y001"); put("kr3y", ecos("817Y002", "D", "010200000", f"{Y - 3}0101"), S, u, 2, table="817Y002")
        put("kcpi", yoy(ecos("901Y009", "M", "0", f"{Y - 8}01")), S, u, table="901Y009")
    def ex():
        L = json.loads(get(f"https://ecos.bok.or.kr/api/StatisticItemList/{ECOS}/json/kr/1/100/901Y118"))["StatisticItemList"]["row"]
        c = next(x for x in L if x["ITEM_NAME"].replace(" ", "").startswith(("수출금액", "수출액", "수출")) and x["CYCLE"] == "M"); print("수출 항목", c["ITEM_CODE"], c["ITEM_NAME"], c.get("UNIT_NAME"))
        v = ecos("901Y118", "M", c["ITEM_CODE"], f"{Y - 8}01"); print("수출 값", sorted(v.items())[-3:]); put("export", yoy(v), "관세청, 한국은행 ECOS", "https://ecos.bok.or.kr/", table="901Y118", last=sorted(v.items())[-1][1], unit=c.get("UNIT_NAME"))
    def cal():
        """발표 일정: 연준 회의와 경제분석국은 바로 받고, 나머지는 손으로 확인해 적은 schedule_hand.json"""
        H = json.loads((OUT.parent / "schedule_hand.json").read_text()); out = {}
        for g in H.values():
            if isinstance(g, dict):
                for k, v in g.items():
                    if isinstance(v, list):
                        out[k] = {"src": g["src"], "url": g["url"], "time": g["time"], "tz": g["tz"], "d": v}
        keep = (old.get("cal") or {}); bad = []
        try:
            h = text("https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm"); d = []
            for y, b in re.findall(r"(20\d\d) FOMC Meetings(.*?)(?=20\d\d FOMC Meetings|$)", h, re.S):
                if int(y) < Y:
                    continue
                for m, dd in re.findall(r'fomc-meeting__month[^>]*>\s*<strong>([^<]+)</strong>.*?fomc-meeting__date[^>]*>([^<]+)<', b, re.S):
                    n = re.findall(r"\d+", dd)
                    if "unscheduled" in dd or "notation" in dd or not n:
                        continue
                    mm = MON[m.split("/")[-1].strip()[:3].upper()]; d.append(f"{y}-{mm:02d}-{int(n[-1]):02d}")
            if len(d) < 6:
                raise RuntimeError(f"회의 {len(d)}개")
            out["fomc"] = {"src": "미국 연방준비제도", "url": "https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm", "time": "14:00", "tz": "ET", "d": sorted(set(d))}
        except Exception as e:  # noqa: BLE001
            bad.append(f"연준 {type(e).__name__} {str(e)[:60]}"); out["fomc"] = keep.get("fomc")
        try:
            j = json.loads(get("https://apps.bea.gov/API/signup/release_dates.json")); k = next(x for x in j if x.startswith("Personal Income and Outlays")); d = sorted({x[:10] for x in j[k]["release_dates"]}); print("경제분석국", k, d[-14:], [x for x in j[k]["release_dates"]][-1:])
            out["pce"] = {"src": "미국 경제분석국", "url": "https://www.bea.gov/news/schedule", "time": "08:30", "tz": "ET", "d": [x for x in d if x >= f"{Y - 1}-12"]}
        except Exception as e:  # noqa: BLE001
            bad.append(f"경제분석국 {type(e).__name__} {str(e)[:60]}"); out["pce"] = keep.get("pce")
        try:
            got = {}
            for y in (Y, Y + 1):
                for c in cells(text(f"https://www.mods.go.kr/lcofNewsPln.es?mid=a70303000000&sYear={y}&startDate={y}-01-01&endDate={y}-12-31")):
                    m = re.match(r"(20\d\d-\d\d-\d\d)", c[0] if c else "")
                    if m and any("소비자물가동향" in x for x in c):
                        got[m[1]] = 1
            print("국가데이터처", sorted(got)[-14:])
            if got:
                out["kcpi"]["d"] = sorted(set(out["kcpi"]["d"]) | set(got))
        except Exception as e:  # noqa: BLE001
            bad.append(f"국가데이터처 {type(e).__name__} {str(e)[:60]}")
        CAL.update({k: v for k, v in out.items() if v}); print("일정", {k: len(v["d"]) for k, v in CAL.items()}, bad)
    def co():
        w = wb(); u = "https://www.worldbank.org/en/research/commodity-markets"; print("세계은행 이름", w.pop("_names"))
        for k, (s, unit) in w.items():
            put(k, s, "세계은행", u, unit=unit)
    for n, f in (("환율", fx), ("달러 지수", dxy), ("미국 국채", tr), ("미국 기준금리", fo), ("노동통계국", la), ("개인소비 물가", pc), ("한국은행", kr), ("한국 수출", ex), ("원자재", co), ("발표 일정", cal)):
        try:
            f(); print("받음", n)
        except Exception as e:  # noqa: BLE001
            m = f"{type(e).__name__}: {e}"; err[n] = (m.replace(ECOS, "***") if ECOS else m)[:200]; print("실패", n, err[n])
    OUT.write_text(json.dumps({"at": NOW.strftime("%Y-%m-%d %H:%M"), "err": err, "cal": CAL or old.get("cal") or {}, "ind": ind}, ensure_ascii=False, separators=(",", ":")) + "\n")
    for k, v in ind.items():
        print(k, len(v.get("s") or v.get("rows")), (v.get("s") or v.get("rows"))[-2:], v.get("unit", ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
