#!/usr/bin/env python3
"""SEC 회계·감사 제재문(AAER)과 은행 검사역 안내서, 정부 분석 입문서를 글로 받아요 (2027-01-01). 두뇌가 '멀쩡해 보이는 숫자에서 무엇이 이상했나'를 배우는 교재.

- 나오는 것 (OUT/): aaer-YYYY.jsonl.gz — {date, rel, firms, url, text}, guide.jsonl.gz — {id, url, text}. 앞에 받은 것은 건너뛰어요.
- 미국 정부 글이에요. sec.gov 는 글을 복사하고 나눠도 된다고 안내해요. AI 를 쓰지 않아요.
- 사람 이름은 [person] 으로 바꿔요. 회사가 하나도 없는 제재문(개인 자격 정지)은 받지 않아요.
"""
import collections, gzip, html, json, os, re, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sec_text import get, text_of

PREV, OUT, MINUTES = os.environ.get("US_PREV", "/tmp/prev"), os.environ.get("US_OUT", "/tmp/out/cases"), float(os.environ.get("US_MINUTES", "150"))
LIST = "https://www.sec.gov/enforcement-litigation/accounting-auditing-enforcement-releases?page=%d"
FIRM = re.compile(r"\b(inc|corp|corporation|co|company|companies|llc|llp|lp|ltd|limited|plc|group|holdings?|partners|bank|n\.?v|s\.?a|s\.?p\.?a|a\.?g|trust|associates|international|technologies|systems|industries|p\.?c|p\.?a|enterprises|pharmaceuticals?|energy|financial|capital|networks?|software|communications?)\b\.?", re.I)
OCC = "https://www.occ.gov/publications-and-resources/publications/comptrollers-handbook/files/%s/pub-ch-%s.pdf"
GUIDE = {"occ-" + k: OCC % (k, k) for k in ("rating-credit-risk", "commercial-loans", "liquidity", "allowances-for-credit-losses", "asset-based-lending", "commercial-real-estate-lending", "leveraged-lending", "lease-financing", "accounts-receivable-inventory-financing", "concentrations-of-credit", "oil-gas-exploration-production-lending", "agricultural-lending", "problem-asset")}
GUIDE["primer"] = "https://www.cia.gov/resources/csi/static/955180a45afe3f5013772c313b16face/Tradecraft-Primer-apr09.pdf"
strip = lambda s: " ".join(html.unescape(re.sub(r"<[^>]+>", " ", s)).split())


def rows(page):
    """목록 한 쪽 → (날짜, 이름, 번호, 주소)"""
    for tr in re.findall(r"(?is)<tr\b.*?</tr>", page):
        d = re.search(r'datetime="(\d{4}-\d\d-\d\d)', tr); a = re.findall(r'(?is)<a\b[^>]*href="([^"]+)"[^>]*>(.*?)</a>', tr); n = re.search(r"AAER-\d+", tr)
        a = [(u, strip(t)) for u, t in a if re.search(r"/litigation/admin/|/litigation-releases/", u)]
        if d and a and n:
            u = a[0][0]; yield d.group(1), a[0][1], n.group(0), u if u.startswith("http") else "https://www.sec.gov" + u


def people(names):
    out = []
    for x in re.split(r";|,(?!\s*(?:CPA|Jr|Sr|Inc|LLC|LLP|Ltd|L\.|P\.|Corp|Co\b|CA\b|PLC|N\.V|S\.A))|\band\b", names):
        x = re.sub(r",?\s*\(?(CPA|CA|Esq|Jr|Sr|et al)\b\.?\)?", "", x).strip(" .,()")
        if x and not FIRM.search(x) and 2 <= len(x.split()) <= 5 and x[0].isupper():
            out.append(x)
    return out


def firms(names):
    return FIRM.search(re.sub(r"\bCPA\b", "", names)) is not None


def hide(t, names):
    """사람 이름을 가려요"""
    W = "[A-Z][a-zA-Z'’\\-]+"
    P = set(people(names))
    P |= {re.sub(r"\s+", " ", m) for m in re.findall(r"\b(%s(?:\s+[A-Z]\.)?(?:\s+%s){1,2}),?\s+(?:CPA\b|\(?age\s+\d|\d\d,\s+(?:of|is|was|resid))" % (W, W), t)}
    last = {re.sub(r"[^\w'’\-]", "", p.split()[-1]) for p in P} | set(re.findall(r"\b(?:Mr|Ms|Mrs|Dr)\.\s+(%s)" % W, t))
    for p in sorted(P, key=len, reverse=True):
        t = re.sub(re.escape(p).replace(r"\ ", r"\s+"), "[person]", t)
    for l in sorted(last, key=len, reverse=True):
        if len(l) > 2 and not FIRM.fullmatch(l):
            t = re.sub(r"\b(?:(?:Mr|Ms|Mrs|Dr)\.\s+)?%s\b(?:['’]s)?" % re.escape(l), "[person]", t)
    t = re.sub(r"\[person\](?:,?\s*(?:Jr|Sr|II|III)\.?)?", "[person]", t)
    return re.sub(r"\S+@\S+|\(?\d{3}\)?[ \-]\d{3}-\d{4}", "", t)


def pdf(b):
    r = subprocess.run(["pdftotext", "-", "-"], input=b, capture_output=True, timeout=90)
    L = [" ".join(l.split()) for l in r.stdout.decode("utf-8", "replace").replace("\x0c", "\n").split("\n")]
    return re.sub(r"\n{2,}", "\n", "\n".join(l for l in L if l and not re.fullmatch(r"\d{1,3}", l)))


def main():
    t0 = time.time(); os.makedirs(OUT, exist_ok=True); done = set(); why = collections.Counter()
    for f in sorted(os.listdir(PREV)) if os.path.isdir(PREV) else []:
        if f.endswith(".jsonl.gz"):
            shutil.copy(os.path.join(PREV, f), OUT); done |= {j.get("rel") or j.get("id") for j in map(json.loads, gzip.open(os.path.join(PREV, f), "rt", encoding="utf-8"))}
    with gzip.open(os.path.join(OUT, "guide.jsonl.gz"), "at", encoding="utf-8") as w:
        for k, u in GUIDE.items():
            if k in done: continue
            try: t = pdf(get(u, 2)); print(k, len(t)); why["안내서"] += 1
            except Exception as e: print("안내서 못 받음", k, type(e).__name__, str(e)[:80]); continue
            if len(t) > 5000: w.write(json.dumps({"id": k, "url": u, "text": t}, ensure_ascii=False) + "\n")
    R = []
    for p in range(0, 80):
        try: r = list(rows(get(LIST % p).decode("utf-8", "replace")))
        except Exception as e: print("목록 못 받음", p, type(e).__name__, str(e)[:80]); break
        if not r: break
        R += r
    print("목록", len(R), R[:2], R[-1:]); n = 0
    for d, name, rel, u in R:
        if (time.time() - t0) / 60 > MINUTES: print("시간이 다 됨"); break
        if rel in done: continue
        done.add(rel)
        if not firms(name): why["개인만"] += 1; continue
        try: b = get(u, 3); t = pdf(b) if b[:4] == b"%PDF" else text_of(b)
        except Exception as e: why["실패 " + type(e).__name__] += 1; continue
        if len(t) < 1500: why["짧음"] += 1; continue
        x = hide(t, name)
        with gzip.open(os.path.join(OUT, "aaer-%s.jsonl.gz" % d[:4]), "at", encoding="utf-8") as w: w.write(json.dumps({"date": d, "rel": rel, "firms": hide(name, name), "url": u, "text": x[:120000]}, ensure_ascii=False) + "\n")
        n += 1; why["받음"] += 1
        if n % 100 == 0: print(n, d, round((time.time() - t0) / 60), "분", dict(why), flush=True)
    json.dump({"at": time.strftime("%Y-%m-%d %H:%M", time.gmtime()), "목록": len(R), "이번": why}, open(os.path.join(OUT, "state.json"), "w"), ensure_ascii=False); print(dict(why))


def selftest():
    h = '<table><tr><td><time datetime="2008-09-15T00:00:00Z">Sept. 15, 2008</time></td><td><a href="/files/litigation/admin/2008/34-1.pdf">American Pasta Co., Timothy S. Webster, CPA, and Jane Q. Roe</a> Release No. 34-1, AAER-2877</td></tr><tr><td>x</td></tr></table>'
    r = list(rows(h)); assert r == [("2008-09-15", "American Pasta Co., Timothy S. Webster, CPA, and Jane Q. Roe", "AAER-2877", "https://www.sec.gov/files/litigation/admin/2008/34-1.pdf")], r
    assert people(r[0][1]) == ["Timothy S. Webster", "Jane Q. Roe"], people(r[0][1]); assert firms(r[0][1]) and not firms("David Blain, CPA")
    t = hide("American Pasta overstated revenue. Webster told Mr. Smith to book it. Timothy S. Webster, age 45, was CEO. Webster's bonus. John B. Doe, CPA, 50, resides in Ohio. Doe signed. Call (202) 551-4000.", r[0][1])
    assert not re.search(r"Webster|Smith|Doe|551", t) and "American Pasta overstated revenue" in t, t
    print("시험 통과")


if __name__ == "__main__":
    selftest() if "--selftest" in sys.argv else main()
