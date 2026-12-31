#!/usr/bin/env python3
"""SEC 직원이 회사에 보낸 질문 편지(EDGAR 문서 종류 UPLOAD) 글을 받아요 (2026-12-31). 두뇌가 그 회사에만 던지는 질문을 배우는 교재.

- 목록: EDGAR 분기 색인(form.idx). 새것부터 YEARS 해.
- 나오는 것 (OUT/): letters-YYYY.jsonl.gz — {cik, name, filed, acc, form(검토한 문서), text}. 앞에 받은 것(PREV/)은 건너뛰고 뒤에 붙여요.
- 받는 사람 이름과 주소, 직원 이름과 전화번호는 빼고 본문만 남겨요 ("Dear …:" 뒤부터 끝인사 앞까지).
- 회사가 쓴 답장(CORRESP)은 회사 글이라 받지 않아요. AI 를 쓰지 않아요.
"""
import binascii, collections, gzip, html, json, os, re, shutil, signal, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sec_text import get

PREV, OUT = os.environ.get("US_PREV", "/tmp/prev"), os.environ.get("US_OUT", "/tmp/out/letters")
MINUTES, YEARS = float(os.environ.get("US_MINUTES", "300")), int(os.environ.get("US_YEARS", "12"))


def index_rows(t):
    for l in t.splitlines():
        if l.startswith("UPLOAD"):
            m = re.match(r"UPLOAD\s+(.*?)\s+(\d{1,10})\s+(\d{4}-?\d\d-?\d\d)\s+(edgar/data/\S+\.txt)\s*$", l)
            if m:
                yield m.group(1).strip(), int(m.group(2)), m.group(3).replace("-", ""), m.group(4)


def uu(block):
    b = bytearray()
    for l in block.split(b"\n")[1:]:
        l = l.rstrip(b"\r")
        if l.strip() == b"end":
            break
        if l:
            try:
                b += binascii.a2b_uu(l)
            except binascii.Error:           # 끝에 군더더기가 붙은 줄
                b += binascii.a2b_uu(l[:(((l[0] - 32) & 63) * 4 + 5) // 3 + 1])
    return bytes(b)


def body_of(raw):
    """제출 묶음 → 편지 글"""
    best = ""
    for d in re.findall(rb"(?s)<TEXT>(.*?)</TEXT>", raw):
        m = re.search(rb"(?m)^begin \d+ (\S+)", d)
        if m:
            if not m.group(1).lower().endswith(b".pdf"):
                continue
            r = subprocess.run(["pdftotext", "-layout", "-", "-"], input=uu(d[m.start():]), capture_output=True, timeout=60)
            t = r.stdout.decode("utf-8", "replace")
        else:
            t = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?i)</?(p|div|br|tr)\b[^>]*>", "\n", d.decode("utf-8", "replace"))))
        if len(t) > len(best):
            best = t
    return best


def trim(t):
    """이름, 주소, 전화를 뺀 본문"""
    L = [" ".join(l.split()) for l in t.replace("\x0c", "\n").split("\n")]
    a = next((i for i, l in enumerate(L) if re.match(r"(?i)dear\b.*", l)), None)
    head = " ".join(L[:a] if a else L[:40])
    if a is None:
        return "", ""
    z = next((i for i in range(a + 1, len(L)) if re.match(r"(?i)(sincerely|respectfully|very truly)", L[i])
              or re.match(r"(?i)(please|you may) contact\b", L[i]) or re.match(r"(?i)if you have (any )?questions", L[i])), len(L))
    f = re.search(r"(?i)\bForm\s+(10-K|10-Q|20-F|40-F|8-K|6-K|S-1|S-3|S-4|F-1|F-3|F-4|10-12[BG]|1-A)\b", head)
    out = [l for l in L[a + 1:z] if l and not re.fullmatch(r"(Page|\d+|Page \d+)", l)]
    return "\n".join(out), f.group(1).upper() if f else ""


def late(*_):
    raise TimeoutError("너무 오래 걸림")


def main():
    t0 = time.time(); os.makedirs(OUT, exist_ok=True); done = set()
    for f in sorted(os.listdir(PREV)) if os.path.isdir(PREV) else []:
        if f.endswith(".jsonl.gz"):
            shutil.copy(os.path.join(PREV, f), OUT)
            done |= {json.loads(l)["acc"] for l in gzip.open(os.path.join(PREV, f), "rt", encoding="utf-8")}
    y1 = time.gmtime().tm_year; rows = []
    for y in range(y1, y1 - YEARS, -1):
        for q in (4, 3, 2, 1):
            try:
                t = get("https://www.sec.gov/Archives/edgar/full-index/%d/QTR%d/form.idx" % (y, q)).decode("latin-1")
            except Exception as e:
                print("색인 없음", y, q, type(e).__name__); continue
            rows += sorted(index_rows(t), key=lambda r: r[2], reverse=True)
    seen = set(); rows = [r for r in rows if not (r[3].split("/")[-1] in seen or seen.add(r[3].split("/")[-1]))]
    acc = lambda p: p.split("/")[-1][:-4]
    left = [r for r in rows if acc(r[3]) not in done]
    print("편지 전체", len(rows), "받은 것", len(done), "남은 것", len(left), collections.Counter(r[2][:4] for r in rows).most_common(20), flush=True)
    signal.signal(signal.SIGALRM, late); F = {}; n = bad = short = 0
    for name, cik, filed, path in left:
        if time.time() - t0 > MINUTES * 60:
            break
        signal.alarm(120)
        try:
            s, form = trim(body_of(get("https://www.sec.gov/Archives/" + path)))
        except Exception as e:
            bad += 1; signal.alarm(0)
            if bad <= 5: print("실패", path, type(e).__name__, str(e)[:120], flush=True)
            continue
        signal.alarm(0); short += len(s) < 200
        y = filed[:4]
        if y not in F: F[y] = gzip.open(os.path.join(OUT, "letters-%s.jsonl.gz" % y), "at", encoding="utf-8")
        F[y].write(json.dumps({"cik": cik, "name": name, "filed": filed, "acc": acc(path), "form": form, "text": s[:40000]}, ensure_ascii=False) + "\n"); n += 1
        if n in (3, 200) or n % 2000 == 0:
            print("받음", n, "실패", bad, "글이 거의 없음", short, "%.0f분" % ((time.time() - t0) / 60), "보기:", s[:300].replace("\n", " "), flush=True)
    for f in F.values():
        f.close()
    json.dump({"편지 전체": len(rows), "받은 것": len(done) + n, "실패": bad, "글이 거의 없음": short}, open(os.path.join(OUT, "state.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print("이번에 받음", n, "실패", bad, "글이 거의 없음", short)


def selftest():
    r = list(index_rows("UPLOAD           ACME CORP /DE/                    1234567     2026-03-04  edgar/data/1234567/0000000000-26-001234.txt\nUPLOAD-X"))
    assert r == [("ACME CORP /DE/", 1234567, "20260304", "edgar/data/1234567/0000000000-26-001234.txt")], r
    p = b"%PDF-1.4 hello world, this is a test of the decoder"
    e = b"begin 644 filename1.pdf\n" + b"".join(binascii.b2a_uu(p[i:i + 45]) for i in range(0, len(p), 45)) + b"`\nend\n"
    assert uu(e) == p
    s, f = trim("John Doe\nCFO\nRe: Acme\nForm 10-K for 2025\nDear John Doe:\nWe have reviewed your filing.\n1. Please tell us why gross margin fell.\nSincerely,\nJane Roe\n202-551-0000")
    assert s == "We have reviewed your filing.\n1. Please tell us why gross margin fell." and f == "10-K", (s, f)
    print("selftest ok")


if __name__ == "__main__":
    selftest() if "--selftest" in sys.argv else main()
