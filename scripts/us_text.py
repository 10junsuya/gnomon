#!/usr/bin/env python3
"""미국 상장사 전부의 8-K(수시 공시) 원문 글을 받아요 (2026-12-31). 받은 데까지 이어서, 여러 번 나눠 받아요.

- 대상: data-us 가지의 filings-XX.jsonl.gz 에 있는 8-K, 8-K/A (2022년 이후). 새것부터.
- 나오는 것 (OUT/): text-XX.jsonl.gz — 한 줄에 {cik, acc, form, filed, items, doc, text}. cik 로 SHARDS 조각.
  앞에 받은 조각(PREV/)이 있으면 그 접수번호는 건너뛰고, 새 줄을 그 조각 뒤에 붙여요(gzip 은 이어 붙여도 읽혀요).
- 글: 첫 문서(HTML)를 글로 바꾸고 표 칸은 ' | '. 너무 긴 것은 CUT 글자에서 자름.
- AI 를 쓰지 않아요. SEC 규칙대로 1초에 10번보다 적게(sec_text.get 이 0.15초 쉼) 불러요. MINUTES 가 다 되면 저장하고 멈춰요.
"""
import gzip, html, json, os, re, shutil, signal, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sec_text import get

SRC = os.environ.get("US_SRC", "/tmp/us")            # data-us 가지
PREV = os.environ.get("US_PREV", "/tmp/prev")        # data-us-text 가지(있으면)
OUT = os.environ.get("US_OUT", "/tmp/out/text")
MINUTES = float(os.environ.get("US_MINUTES", "300"))
SHARDS = 16
CUT = 60000
FORMS = {"8-K", "8-K/A"}


TAGBR = re.compile(r"(?i)</?(?:p|div|tr|table|br|h[1-6]|li|ul|ol|hr)\b[^>]*>")


def clean(raw):
    """HTML → 글. 줄마다 따로 정리해요(12-31: 빈 칸이 아주 긴 표에서 여러 줄에 걸친 정규식이 몇 시간씩 맴돌아 하나도 저장하지 못했음)."""
    s = raw.decode("utf-8", "replace")
    s = re.sub(r"(?is)<(script|style|ix:header)\b.*?</\1>", " ", s)
    s = re.sub(r"(?i)</t[dh]>", " | ", s)
    s = re.sub(r"<[^>]+>", "", TAGBR.sub("\n", s))
    out = []
    for l in html.unescape(s).replace("\xa0", " ").replace("\u200b", "").split("\n"):
        c = [" ".join(x.split()) for x in l.split("|")]
        l = " | ".join(x for x in c if x)
        if l:
            out.append(l)
    return "\n".join(out)


def late(*_):
    raise TimeoutError("한 공시에 너무 오래 걸림")


def todo():
    rows = []
    for k in range(64):
        f = os.path.join(SRC, "filings-%02d.jsonl.gz" % k)
        if not os.path.exists(f):
            continue
        for line in gzip.open(f, "rt", encoding="utf-8"):
            d = json.loads(line)
            for form, filed, rep, acc, items, doc, size in d["f"]:
                if form in FORMS and doc:
                    rows.append((filed, d["cik"], acc, form, items, doc))
    rows.sort(reverse=True)
    return rows


def done_set():
    s = set()
    for k in range(SHARDS):
        f = os.path.join(PREV, "text-%02d.jsonl.gz" % k)
        if os.path.exists(f):
            for line in gzip.open(f, "rt", encoding="utf-8"):
                s.add(json.loads(line)["acc"])
    return s


def main():
    t0 = time.time(); os.makedirs(OUT, exist_ok=True)
    for k in range(SHARDS):                      # 앞에 받은 조각을 그대로 옮겨 두고 뒤에 붙임
        p = os.path.join(PREV, "text-%02d.jsonl.gz" % k)
        if os.path.exists(p):
            shutil.copy(p, os.path.join(OUT, "text-%02d.jsonl.gz" % k))
    rows, done = todo(), done_set()
    left = [r for r in rows if r[2] not in done]
    print("8-K 전체", len(rows), "받은 것", len(done), "남은 것", len(left), flush=True)
    F = [gzip.open(os.path.join(OUT, "text-%02d.jsonl.gz" % k), "at", encoding="utf-8") for k in range(SHARDS)]
    n = bad = 0; signal.signal(signal.SIGALRM, late)
    for filed, cik, acc, form, items, doc in left:
        if time.time() - t0 > MINUTES * 60:
            break
        url = "https://www.sec.gov/Archives/edgar/data/%d/%s/%s" % (cik, acc.replace("-", ""), doc)
        signal.alarm(120)                        # 하나가 2분을 넘으면 건너뜀(다음 번에 다시)
        try:
            raw = get(url)
            s = clean(raw)[:CUT] if raw else ""
        except Exception:
            bad += 1; signal.alarm(0); continue
        signal.alarm(0)
        F[cik % SHARDS].write(json.dumps({"cik": cik, "acc": acc, "form": form, "filed": filed, "items": items, "doc": doc, "text": s}, ensure_ascii=False) + "\n")
        n += 1
        if n % 2000 == 0:
            print("받음", n, "실패", bad, "%.0f분" % ((time.time() - t0) / 60), flush=True)
    for f in F:
        f.close()
    json.dump({"8-K 전체": len(rows), "받은 것": len(done) + n, "이번에": n, "실패": bad, "asof": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime())},
              open(os.path.join(OUT, "state.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print("이번에 받음", n, "실패", bad, "모두", len(done) + n, "/", len(rows))


def selftest():
    assert clean(b"<table><tr><td>Revenue</td><td>$ 10</td></tr></table><p>Item 1.01 Entry</p>").count("Revenue") == 1
    t = time.time(); assert clean((b"<tr>" + b"<td>&nbsp;</td>" * 6 + b"</tr>\n") * 20000) == "" and time.time() - t < 10
    assert clean(b"<tr><td>Net sales</td><td>$</td><td>1,234</td></tr>") == "Net sales | $ | 1,234"
    print("selftest ok")


if __name__ == "__main__":
    selftest() if "--selftest" in sys.argv else main()
