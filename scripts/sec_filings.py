#!/usr/bin/env python3
"""회사 페이지를 쓰고 검사할 때 읽을 미국 공시 원문을 한꺼번에 받아요 (SEC EDGAR 공개 자료).

- 대상: scripts/sec_filings_tickers.json (노몬이 다루는 미국 상장사 기호)
- 나오는 것: SEC_OUT/<기호>.txt.gz — 공시마다 맨 앞에 '#### 서식 | 낸 날 | 기간 | 주소' 한 줄, 그 아래 글(표 칸은 ' | ')
  최근 실적 발표문 다섯 번(8-K 2.02 의 99 첨부), 최신 분기 보고서, 최신 연간 보고서. 외국 회사는 6-K 첨부와 20-F · 40-F.
- AI 를 쓰지 않아요. SEC 규칙대로 1초에 10번보다 적게 불러요. 앱에는 싣지 않고 글을 쓰고 대조하는 데만 써요.
"""
import gzip, json, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sec_text import get, text_of

OUT = os.environ.get("SEC_OUT", "/tmp/out/filings")
CUT = {"10-Q": 700000, "10-K": 1200000, "20-F": 1200000, "40-F": 600000}
key = lambda t: re.sub(r"[^A-Z0-9]", "", t.upper())


def clean(raw):
    """표가 읽히게: 칸은 ' | ', 줄은 줄바꿈. 빈 칸과 달러 표시만 있는 칸은 합쳐요"""
    s = re.sub(rb"(?i)</t[dh]>", b" | ", raw)
    s = text_of(s)
    s = re.sub(r"(\|\s*)+\|", "|", s)
    s = re.sub(r"\(\s*\|\s*", "(", re.sub(r"([$€£¥(])\s*\|\s*", r"\1", s))
    s = re.sub(r"\s*\|\s*([%)])", r"\1", s)
    s = "\n".join(l.strip(" |") for l in s.split("\n"))
    return re.sub(r"\n\s*\n+", "\n", s).strip()


def exhibits(cik, acc, n=3):
    base = "https://www.sec.gov/Archives/edgar/data/%d/%s/" % (cik, acc.replace("-", ""))
    names = [x["name"] for x in json.loads(get(base + "index.json"))["directory"]["item"]]
    pick = [x for x in names if re.search(r"\.html?$", x, re.I) and re.search(r"ex[\W_a-z]{0,12}99|99[\W_x]?\d|press|earn|release", x, re.I) and not re.search(r"index|^R\d", x)]
    return [base + x for x in pick[:n]]


def one(t, cik):
    r = json.loads(get("https://data.sec.gov/submissions/CIK%010d.json" % cik))["filings"]["recent"]
    rows = [dict(zip(("form", "acc", "doc", "filed", "per", "items"), x)) for x in zip(r["form"], r["accessionNumber"], r["primaryDocument"], r["filingDate"], r["reportDate"], r["items"])]
    out, got = [], []

    def add(x, url):
        s = clean(get(url))[: CUT.get(x["form"], 400000)]
        if len(s) > 1500:
            out.append("#### %s | %s | %s | %s\n%s\n" % (x["form"], x["filed"], x["per"], url, s)); got.append(x["form"])

    for x in [x for x in rows if x["form"] == "8-K" and "2.02" in x["items"]][:5]:
        for u in exhibits(cik, x["acc"]):
            add(x, u)
    six = [x for x in rows if x["form"] == "6-K"][:12] if not got else []
    for x in six:
        if len(got) >= 5:
            break
        for u in exhibits(cik, x["acc"], 2):
            add(x, u)
    for forms in (("10-Q",), ("10-K", "20-F", "40-F")):
        x = next((x for x in rows if x["form"] in forms and x["doc"]), None)
        if x:
            add(x, "https://www.sec.gov/Archives/edgar/data/%d/%s/%s" % (cik, x["acc"].replace("-", ""), x["doc"]))
    with gzip.open(os.path.join(OUT, t + ".txt.gz"), "wt", encoding="utf-8") as f:
        f.write("\n".join(out))
    return got


def selftest():
    s = clean(b"<table><tr><td>Revenue</td><td>$</td><td>1,234</td><td></td><td>(</td><td>56</td><td>)</td></tr><tr><td>Margin</td><td>12.5</td><td>%</td></tr></table>")
    assert s == "Revenue | $1,234 | (56)\nMargin | 12.5%", s
    assert key("MOG-A") == "MOGA"
    print("시험 통과")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest(); sys.exit()
    os.makedirs(OUT, exist_ok=True)
    want = json.load(open(os.path.join(HERE, "sec_filings_tickers.json")))
    ids = {}
    for v in json.loads(get("https://www.sec.gov/files/company_tickers.json")).values():
        ids.setdefault(key(v["ticker"]), v["cik_str"])
    ids.update({"SATS": 1415404})  # 기호를 다른 회사가 이어 쓰는 곳 (fetch_quarterly.py 의 MOVED 와 같게)
    st = {}
    for i, t in enumerate(want):
        try:
            st[t] = one(t, ids[key(t)]) if key(t) in ids else "번호 없음"
        except Exception as e:
            st[t] = "실패: " + str(e)[:100]
        if i % 20 == 0:
            print(i, "/", len(want), flush=True)
    ok = sum(isinstance(v, list) and len(v) >= 2 for v in st.values())
    json.dump({"asof": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "want": len(want), "ok": ok, "got": st}, open(os.path.join(OUT, "status.json"), "w"), ensure_ascii=False, indent=1)
    print("쓸 만함", ok, "/", len(want))
    if ok < len(want) * 0.5:
        sys.exit("절반도 못 받음")
