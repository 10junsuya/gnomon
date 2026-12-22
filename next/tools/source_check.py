#!/usr/bin/env python3
"""회사 개요의 숫자를 공시 원문과 대조해요. 검사하는 사람은 '못 찾음'부터 봐요.

  python3 tools/source_check.py NVDA AVGO      맡은 회사만 (맞은 숫자는 원문 줄도 보여 줘요: -v)
원문은 공개 저장소 data-filings 가지의 <기호>.txt.gz (scripts/sec_filings.py 가 모음). 폴더는 FILINGS 로 바꿀 수 있어요.
'찾음'은 같은 크기의 숫자가 원문에 있다는 뜻이지 뜻까지 맞다는 말이 아니에요. 노몬이 셈한 값과 보도 값은 못 찾는 게 맞아요.
"""
import glob, gzip, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); DIR = os.environ.get("FILINGS", "/tmp/filings")
UNIT = {"조": 1e12, "억": 1e8, "만": 1e4, "천": 1e3}
CUR = r"달러|유로|원|엔|위안|주|곳|명|대|개|MW|GW"
KO = re.compile(r"(?<![\d.,A-Za-z])((?:\d[\d,]*(?:\.\d+)?\s?(?:조|억|만)\s?)+(?:\d[\d,]*)?|\d[\d,]*(?:\.\d+)?)\s?(%포인트|%p|%|배|" + CUR + r")?")
EN = re.compile(r"(?<![\w.])\(?\$?\s?(\d[\d,]*(?:\.\d+)?)\)?\s*(%|percent|billion|million|thousand|trillion|bn|mm)?", re.I)
MUL = {"billion": 1e9, "bn": 1e9, "million": 1e6, "mm": 1e6, "thousand": 1e3, "trillion": 1e12}


def ko_value(s):
    """'86억 5,000만' → (8650000000, 끝자리 크기)"""
    v, step = 0.0, 1.0
    for n, u in re.findall(r"(\d[\d,]*(?:\.\d+)?)\s?(조|억|만)?", s):
        k = UNIT.get(u, 1); x = n.replace(",", "")
        v += float(x) * k
        step = k * 10 ** -(len(x.split(".")[1]) if "." in x else 0)
        if "." not in x and k > 1:
            z = len(x) - len(x.rstrip("0")); step *= 10 ** min(z, max(0, len(x) - 2))
    return v, step


def claims(line):
    t = re.sub(r"https?://\S+", "", line)
    t = re.sub(r"\d{4}(?:[~–-]\d{2,4})?\s?(?:년|회계연도)|\d{1,2}(?:[~–-]\d{1,2})?\s?(?:월|일|분기|개월|주 분기|세대|나노)", " ", t)
    for m in KO.finditer(t):
        s, u = m.group(1).strip(), m.group(2) or ""
        v, step = ko_value(s)
        big = bool(re.search("조|억|만", s))
        if not (big or u.startswith("%") or (u and v >= 100)):
            continue
        yield (s + u), v, step, u.startswith("%")


def load(t):
    p = os.path.join(DIR, t + ".txt.gz")
    if not os.path.exists(p):
        return None
    P, N, src = [], [], ""
    for l in gzip.open(p, "rt", encoding="utf-8"):
        if l.startswith("#### "):
            src = " ".join(l[5:].split(" | ")[:2]); continue
        for m in EN.finditer(l):
            v = float(m.group(1).replace(",", "")); w = (m.group(2) or "").lower()
            (P if w in ("%", "percent") else N).append((v, MUL.get(w, 0), src, l.strip()[:170]))
    return P, N


def find(v, step, pct, S):
    P, N = S; tol = step * 0.51 + 1e-9
    if pct:
        return next((x for x in P if abs(x[0] - v) <= tol), None) or next((x for x in N if x[1] == 0 and abs(x[0] - v) <= tol), None)
    for x in N:
        for k in ((x[1],) if x[1] else (1e6, 1e3, 1)):
            if x[0] * k >= v * 0.9 and abs(x[0] * k - v) <= tol:
                return x


def blocks():
    out = {}
    for f in sorted(glob.glob(os.path.join(HERE, "invest", "*.txt"))):
        cur = None
        for i, l in enumerate(open(f, encoding="utf-8"), 1):
            m = re.match(r"=(\S+)", l)
            if m:
                cur = m.group(1); out[cur] = []
            elif cur and l.strip():
                out[cur].append((os.path.basename(f), i, l.rstrip("\n")))
    return out


def main(a):
    v = "-v" in a; B = blocks(); T = [x for x in a if x != "-v"] or list(B)
    for t in T:
        S = load(t)
        if not S:
            print(f"{t}: 원문 없음"); continue
        ok, miss, seen = 0, [], set()
        for f, i, l in B.get(t, []):
            for s, val, step, pct in claims(l):
                if (s, i) in seen:
                    continue
                seen.add((s, i)); h = find(val, step, pct, S)
                if h:
                    ok += 1
                    if v:
                        print(f"  찾음 {i}: {s}  ←  [{h[2]}] {h[3]}")
                else:
                    miss.append((f, i, s, l))
        print(f"{t}: 숫자 {ok + len(miss)}개 가운데 원문에서 찾음 {ok}, 못 찾음 {len(miss)}")
        for f, i, s, l in miss:
            print(f"  못 찾음 {f}:{i}  {s}  |  {l[:110]}")


def selftest():
    assert ko_value("86억 5,000만")[0] == 8.65e9 and ko_value("1.2조")[1] == 1e11
    S = ([(38.5, 0, "", "")], [(8650.0, 0, "", ""), (1.86, 1e11, "", ""), (58970907.0, 0, "", "")])
    assert find(8.65e9, 1e7, False, S) and find(38.5, .1, True, S) and not find(9.9e9, 1e8, False, S)
    c = [x[0] for x in claims("2026년 3분기 매출 86억 5,000만 달러, 38.5% 증가 https://a.b/12345")]
    assert c == ["86억 5,000만달러", "38.5%"], c
    print("시험 통과")


if __name__ == "__main__":
    selftest() if "--selftest" in sys.argv else main(sys.argv[1:])
