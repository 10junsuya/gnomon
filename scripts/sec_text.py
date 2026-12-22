#!/usr/bin/env python3
"""미국 상장사 연간 보고서(10-K Item 1 · 20-F Item 4)의 사업 설명 앞부분을 SEC EDGAR 에서 받아요.

- 대상: scripts/sec_text_ciks.json (회사 번호 목록)
- 나오는 것: SEC_OUT/biz.jsonl.gz — 회사마다 {cik, ticker, name, form, filed, acc, sic, biz(12,000자까지)}
- SEC 공개 자료예요. AI 를 쓰지 않아요. SEC 규칙대로 1초에 10번보다 적게 불러요.
"""
import gzip, html, json, os, re, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("SEC_OUT", "/tmp/out/sectext")
UA = {"User-Agent": "Gnomon " + (os.environ.get("SEC_CONTACT", "").strip() or "+https://github.com/10junsuya/gnomon"), "Accept-Encoding": "gzip"}
BLOCK = re.compile(r"</?(p|div|tr|table|br|h[1-6]|li|ul|ol|section)\b[^>]*>", re.I)
HEAD = {"10-K": (r"^\W*items?\s*1\.?(\s*(and|&|,)\s*2\.?)?[\s|.:\-–—]*(description\s*of\s*)?(the\s*)?business", r"^\W*items?\s*(1a|1b|1c|2|3)\b[\s|.:\-–—]*(risk|unresolved|cyber|propert|legal)"),
        "20-F": (r"^\W*item\s*4[\s|.:\-–—]*information\s*(on|about)", r"^\W*item\s*(4a|5)\b[\s|.:\-–—]*(unresolved|operating)")}


def get(url, tries=4):
    for k in range(tries):
        time.sleep(0.15)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                b = r.read()
                return gzip.decompress(b) if r.headers.get("Content-Encoding") == "gzip" else b
        except Exception:
            if k == tries - 1:
                raise
            time.sleep(3 * (k + 1))


def text_of(raw):
    s = raw.decode("utf-8", "replace")
    s = re.sub(r"(?is)<(script|style|ix:header)\b.*?</\1>", " ", s)
    s = BLOCK.sub("\n", s)
    s = html.unescape(re.sub(r"<[^>]+>", "", s)).replace("\xa0", " ").replace("\u200b", "")
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r"(?im)^\W*(items?)\s*\n+\s*(\d+[ab]?)", r"\1 \2", s)
    s = re.sub(r"(?im)^(\W*items?\s*\d+[abc]?\.?)\s*\n+\s*", r"\1 ", s)
    return re.sub(r"\n\s*\n+", "\n", s)


def business(t, form):
    """Item 1 제목들 가운데 다음 Item 제목까지 가장 긴 곳 (목차는 짧아서 저절로 빠짐)"""
    a, b = HEAD[form]
    ends = [m.start() for m in re.finditer(b, t, re.I | re.M)]
    best = ""
    for m in re.finditer(a, t, re.I | re.M):
        e = next((x for x in ends if x > m.end()), None)
        part = t[m.end():e] if e else t[m.end():m.end() + 60000]
        if len(part) > len(best):
            best = part
    return best.strip()


def one(cik):
    j = json.loads(get("https://data.sec.gov/submissions/CIK%010d.json" % cik))
    r = j["filings"]["recent"]
    for form, acc, doc, d in zip(r["form"], r["accessionNumber"], r["primaryDocument"], r["filingDate"]):
        if form in HEAD and doc:
            t = text_of(get("https://www.sec.gov/Archives/edgar/data/%d/%s/%s" % (cik, acc.replace("-", ""), doc)))
            return {"cik": cik, "ticker": (j.get("tickers") or [""])[0], "name": j["name"], "form": form, "filed": d, "acc": acc,
                    "sic": j.get("sic"), "sicd": j.get("sicDescription"), "biz": business(t, form)[:12000]}
    return {"cik": cik, "name": j["name"], "biz": "", "why": "10-K · 20-F 없음"}


def selftest():
    t = text_of(b"<div>Item 1.</div><div>Business</div><div>Item 1A. Risk Factors</div><p>PART I</p><p>Item 1. Business</p><p>" + b"We make pumps. " * 60 + b"</p><p>Item 1A. Risk Factors</p><p>x</p>")
    b = business(t, "10-K")
    assert b.startswith("We make pumps") and "Risk" not in b, b[:80]
    print("시험 통과")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest(); sys.exit()
    os.makedirs(OUT, exist_ok=True)
    ciks, rows, bad = json.load(open(os.path.join(HERE, "sec_text_ciks.json"))), [], []
    for i, c in enumerate(ciks):
        try:
            rows.append(one(c))
        except Exception as e:
            bad.append([c, str(e)[:120]])
        if i % 50 == 0:
            print(i, "/", len(ciks), "실패", len(bad), flush=True)
    with gzip.open(os.path.join(OUT, "biz.jsonl.gz"), "wt", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    ok = sum(len(r["biz"]) > 1500 for r in rows)
    json.dump({"asof": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "want": len(ciks), "got": len(rows), "ok": ok, "bad": bad}, open(os.path.join(OUT, "status.json"), "w"), ensure_ascii=False, indent=1)
    print("받음", len(rows), "쓸 만함", ok, "실패", len(bad))
    if ok < len(ciks) * 0.5:
        sys.exit("절반도 못 받음")
