#!/usr/bin/env python3
"""미국 상장사 전부의 공시 목록을 SEC 에서 받아요 (2026-12-31, 미국 전체로 넓히기).

- 출처: SEC EDGAR 의 회사별 제출 목록 묶음(submissions.zip, 매일 밤 새로 만듦)과 종목·거래소 목록(company_tickers_exchange.json).
  미국 정부 공개 자료. 키는 필요 없고 SEC 가 연락처를 요구해요(비밀값 SEC_CONTACT).
- 회사: 거래소(NYSE, Nasdaq, NYSE American, Cboe 등)에 종목이 있는 신고자 전부. 장외(OTC)는 뺌.
- 남기는 것 (OUT/)
    companies.json            cik, 종목, 거래소, 이름, 업종(SIC, 설명), 회계연도 끝, 주소 나라, 신고자 구분
    filings-XX.jsonl.gz       회사마다 최근 US_YEARS 년 공시: [양식, 접수일, 기준일, 접수번호, 8-K 항목, 첫 문서 이름, 크기]
                              (cik 로 SHARDS 개로 나눔 — GitHub 파일 100MB 한도)
- AI 를 쓰지 않아요. 숫자나 글을 만들지 않아요. 원문 주소는 접수번호와 문서 이름으로 다시 만들 수 있어요.
"""
import gzip, io, json, os, sys, time, urllib.error, urllib.request, zipfile

CONTACT = os.environ.get("SEC_CONTACT", "").strip()
UA = {"User-Agent": "Gnomon research " + (CONTACT or "+https://github.com/10junsuya/gnomon"), "Accept-Encoding": "identity"}
OUT = os.environ.get("US_OUT", "us")
YEARS = int(os.environ.get("US_YEARS", "4"))
SHARDS = int(os.environ.get("US_SHARDS", "8"))
EXCH = {"NYSE", "Nasdaq", "NYSE American", "NYSE Arca", "Cboe BZX", "CBOE"}
KEEP = {"8-K", "8-K/A", "10-K", "10-K/A", "10-Q", "10-Q/A", "20-F", "20-F/A", "40-F", "6-K", "DEF 14A", "S-1", "S-1/A", "S-3", "S-4",
        "424B4", "SC 13D", "SC 13D/A", "SC 13G", "SC TO-T", "SC 14D9", "11-K", "4", "3", "13F-HR", "DEFM14A", "425", "F-1", "F-4", "SD"}


def get(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=900) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404 or i == tries - 1:
                raise
        except Exception:
            if i == tries - 1:
                raise
        time.sleep(10 * (i + 1))


def listed():
    d = json.loads(get("https://www.sec.gov/files/company_tickers_exchange.json"))
    out = {}
    for cik, name, tk, ex in d["data"]:
        if ex in EXCH:
            out.setdefault(int(cik), []).append((tk, ex))
    return out


def pick(sub, since):
    """한 회사의 제출 목록에서 최근 공시만 줄로"""
    r = sub.get("filings", {}).get("recent", {})
    f = r.get("form", [])
    rows = []
    for i in range(len(f)):
        if f[i] not in KEEP or r["filingDate"][i] < since:
            continue
        rows.append([f[i], r["filingDate"][i], r.get("reportDate", [""] * len(f))[i], r["accessionNumber"][i],
                     r.get("items", [""] * len(f))[i], r.get("primaryDocument", [""] * len(f))[i], r.get("size", [0] * len(f))[i]])
    return rows


def run(zf, tk, since):
    os.makedirs(OUT, exist_ok=True)
    F = [gzip.open(os.path.join(OUT, "filings-%02d.jsonl.gz" % k), "wt", encoding="utf-8") for k in range(SHARDS)]
    comp, n = [], 0
    names = set(zf.namelist())
    for cik in sorted(tk):
        nm = "CIK%010d.json" % cik
        if nm not in names:
            continue
        sub = json.loads(zf.read(nm))
        rows = pick(sub, since)
        comp.append({"cik": cik, "tickers": [t for t, _ in tk[cik]], "exchange": tk[cik][0][1], "name": sub.get("name"),
                     "sic": sub.get("sic"), "sic_desc": sub.get("sicDescription"), "fye": sub.get("fiscalYearEnd"),
                     "state": (sub.get("addresses", {}).get("business") or {}).get("stateOrCountryDescription"),
                     "category": sub.get("category"), "former": [x.get("name") for x in sub.get("formerNames", [])][:3], "n": len(rows)})
        F[cik % SHARDS].write(json.dumps({"cik": cik, "f": rows}, ensure_ascii=False) + "\n"); n += len(rows)
    for f in F:
        f.close()
    json.dump({"about": "SEC EDGAR 제출 목록에서 거래소 상장 신고자 전부와 최근 공시 목록. 공개 자료.", "since": since,
               "asof": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "co": comp},
              open(os.path.join(OUT, "companies.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    return len(comp), n


def main():
    since = "%d-01-01" % (time.gmtime().tm_year - YEARS)
    tk = listed(); print("거래소 상장 신고자", len(tk), flush=True)
    t = time.time(); raw = get("https://www.sec.gov/Archives/edgar/daily-index/bulkdata/submissions.zip")
    print("제출 목록 묶음 %.0fMB %.0f초" % (len(raw) / 1e6, time.time() - t), flush=True)
    with zipfile.ZipFile(io.BytesIO(raw)) as zf:
        c, n = run(zf, tk, since)
    print("회사", c, "공시", n, "since", since)
    if c < 3000:
        sys.exit("회사가 너무 적음: 받은 목록을 확인하세요")


def selftest():
    import tempfile
    global OUT
    sub = {"name": "BIG CO", "sic": "3674", "sicDescription": "Semiconductors", "fiscalYearEnd": "1231",
           "addresses": {"business": {"stateOrCountryDescription": "CA"}}, "category": "Large accelerated filer",
           "filings": {"recent": {"form": ["8-K", "4", "10-K", "8-K"], "filingDate": ["2026-05-01", "2026-04-01", "2026-02-01", "2019-01-01"],
                                  "reportDate": ["2026-04-30", "", "2025-12-31", ""], "accessionNumber": ["a1", "a2", "a3", "a4"],
                                  "items": ["1.01,9.01", "", "", "2.02"], "primaryDocument": ["d.htm", "x.xml", "k.htm", "o.htm"], "size": [1, 2, 3, 4]}}}
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("CIK0000000001.json", json.dumps(sub))
    with tempfile.TemporaryDirectory() as d:
        OUT = d
        with zipfile.ZipFile(io.BytesIO(b.getvalue())) as z:
            c, n = run(z, {1: [("BIG", "Nasdaq")], 2: [("NONE", "NYSE")]}, "2023-01-01")
        assert (c, n) == (1, 3), (c, n)
        rows = [json.loads(l) for k in range(SHARDS) for l in gzip.open(os.path.join(d, "filings-%02d.jsonl.gz" % k), "rt")]
        assert rows[0]["f"][0][4] == "1.01,9.01" and len(rows[0]["f"]) == 3
        co = json.load(open(os.path.join(d, "companies.json")))["co"][0]
        assert co["sic_desc"] == "Semiconductors" and co["tickers"] == ["BIG"]
    print("selftest ok")


if __name__ == "__main__":
    selftest() if "--selftest" in sys.argv else main()
