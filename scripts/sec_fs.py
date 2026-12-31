#!/usr/bin/env python3
"""미국 대형 · 중형 상장사 약 1,500곳의 최근 5년 재무제표를 SEC 공개 자료에서 받아요 (2026-12-21).

- 출처: SEC 재무제표 데이터 묶음(Financial Statement Data Sets, 분기마다 하나) — 공시한 10-K · 10-Q · 20-F · 40-F 의
  XBRL 에서 뽑은 표(sub · pre · num). 미국 정부 공개 자료. 키는 필요 없고 SEC 가 연락처를 요구해요(비밀값 SEC_CONTACT).
- 회사 고르기: 10-K 를 내는 미국 회사 중 대형 · 중형 신고자(1-LAF 대형 가속 · 2-ACC 가속)를, 표지의 유통 시가총액
  (dei:EntityPublicFloat, 최근 값) 큰 순으로 1,500곳. 백지수표 회사(SIC 6770)는 뺌. 그 밖에 20-F · 40-F 를 내는 외국 대형
  가속 신고자(IFRS 영문 이름을 얻으려고)는 모두 넣음. 거래소(NYSE · Nasdaq 등) 상장 종목만.
- 남기는 것 (공개 저장소 data-sec 가지 sec/ — SEC 공개 자료만, 개인 정보 없음)
    companies.json   고른 회사: cik, 종목, 이름, 업종(SIC), 신고자 구분, 유통 시가총액, 양식
    labels.jsonl.gz  회사가 재무제표에 실제로 적은 줄 이름 ↔ 태그: [cik, 표, 줄 이름, 태그, 표준(us-gaap/ifrs) 여부, 나온 공시 수]
                     → 계정 이름 AI 의 영어 학습 자료 · 진짜 회사 시험지
    fin.jsonl.gz     회사마다 재무제표 숫자: 공시(adsh, 양식, 기간, 회계연도) 와 [표, 태그, 날짜, 분기 수, 단위, 값]
                     (회사 전체 숫자만 — 부문 · 공동 신고자 숫자는 뺌)
- AI 를 쓰지 않아요. 숫자를 만들지 않아요.
"""
import collections
import csv
import gzip
import io
import json
import os
import sys
import time
import urllib.error
import urllib.request
import zipfile

CONTACT = os.environ.get("SEC_CONTACT", "").strip()
UA = {"User-Agent": "Gnomon research " + (CONTACT or "+https://github.com/10junsuya/gnomon"), "Accept-Encoding": "identity"}
OUT = os.environ.get("SEC_OUT", "sec")
WORK = os.environ.get("SEC_WORK", "/tmp/secwork")
N_DOMESTIC = int(os.environ.get("SEC_N", "1500"))
ALL = os.environ.get("SEC_ALL", "") == "1"        # 1 이면 작은 회사까지 거래소 상장 신고자 전부(2026-12-31, 미국 전체)
SHARDS = int(os.environ.get("SEC_SHARDS", "1"))   # fin 을 cik 로 나눠 담음 (GitHub 파일 100MB 한도)
QUARTERS = os.environ.get("SEC_QUARTERS", "")          # 비면 최근 5년(20분기)
FORMS = {"10-K", "10-Q", "20-F", "40-F"}
STMTS = {"BS", "IS", "CF", "CI"}                         # 재무상태표 · 손익 · 현금흐름 · 포괄손익
csv.field_size_limit(10 ** 8)


def get(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if i == tries - 1:
                raise
        except Exception:
            if i == tries - 1:
                raise
        time.sleep(5 * (i + 1))


def quarters():
    if QUARTERS:
        return QUARTERS.split(",")
    y, q = time.gmtime().tm_year, (time.gmtime().tm_mon - 1) // 3 + 1
    out = []
    for _ in range(21):                     # 이번 분기는 아직 안 나왔을 수 있어 하나 더 봄
        out.append("%dq%d" % (y, q))
        q -= 1
        if q == 0:
            y, q = y - 1, 4
    return list(reversed(out))


def rows(z, name):
    with z.open(name) as f:
        r = csv.reader(io.TextIOWrapper(f, encoding="utf-8", errors="replace", newline=""), delimiter="\t", quoting=csv.QUOTE_NONE)
        head = next(r)
        ix = {h: i for i, h in enumerate(head)}
        for row in r:
            yield ix, row


def one_quarter(qname, z, labels, floats, info):
    """한 분기 묶음: 큰 신고자 공시만 보고, 줄 이름은 labels 에 더하고, 숫자는 WORK/<분기>.jsonl.gz 에 씀"""
    keep = {}
    for ix, r in rows(z, "sub.txt"):
        form = r[ix["form"]]
        afs = r[ix["afs"]] if "afs" in ix else ""
        if form not in FORMS or not (ALL or afs.startswith(("1-", "2-"))):
            continue
        cik = int(r[ix["cik"]])
        if r[ix["sic"]] == "6770":
            continue
        keep[r[ix["adsh"]]] = (cik, form, afs, r[ix["period"]], r[ix["fy"]], r[ix["fp"]])
        if cik in info:   # 새 분기부터 보므로 처음 본 것이 최신
            continue
        info[cik] = {"name": r[ix["name"]], "sic": r[ix["sic"]], "afs": afs, "form": form, "country": r[ix.get("countryinc", ix["countryba"])]}
    st = collections.defaultdict(dict)          # adsh → {(태그, 버전): 표}
    for ix, r in rows(z, "pre.txt"):
        a = r[ix["adsh"]]
        if a not in keep:
            continue
        s = r[ix["stmt"]]
        if s not in STMTS:
            continue
        tag, ver, pl = r[ix["tag"]], r[ix["version"]], r[ix["plabel"]].strip()
        std = ver.split("/")[0] if ver.startswith(("us-gaap", "ifrs")) else ""
        st[a].setdefault((tag, ver), s)
        if pl:
            labels[(keep[a][0], s, pl, tag, std)] += 1
    n = 0
    with gzip.open(os.path.join(WORK, qname + ".jsonl.gz"), "wt", encoding="utf-8") as out:
        cur = collections.defaultdict(list)
        for ix, r in rows(z, "num.txt"):
            a = r[ix["adsh"]]
            if a not in keep:
                continue
            tag, ver = r[ix["tag"]], r[ix["version"]]
            if tag == "EntityPublicFloat" and r[ix["value"]]:
                try:
                    floats.setdefault(keep[a][0], []).append((r[ix["ddate"]], float(r[ix["value"]])))
                except ValueError:
                    pass
                continue
            s = st[a].get((tag, ver))
            if not s or not r[ix["value"]]:
                continue
            if ("segments" in ix and r[ix["segments"]]) or ("coreg" in ix and r[ix["coreg"]]):
                continue
            try:
                v = float(r[ix["value"]])
            except ValueError:
                continue
            cur[a].append([s, tag, r[ix["ddate"]], int(r[ix["qtrs"]] or 0), r[ix["uom"]], v])
        for a, vals in cur.items():
            cik, form, afs, period, fy, fp = keep[a]
            out.write(json.dumps({"cik": cik, "adsh": a, "form": form, "period": period, "fy": fy, "fp": fp, "v": vals}, ensure_ascii=False) + "\n")
            n += 1
    return len(keep), n


def frame_floats():
    """유통 시가총액: SEC frames API(dei:EntityPublicFloat) 로 한 번에. 최근 값이 앞."""
    y = time.gmtime().tm_year
    out = {}
    for yy in (y, y - 1, y - 2):
        for q in ("Q4I", "Q3I", "Q2I", "Q1I"):
            raw = get("https://data.sec.gov/api/xbrl/frames/dei/EntityPublicFloat/USD/CY%d%s.json" % (yy, q))
            if not raw:
                continue
            for r in json.loads(raw).get("data", []):
                out.setdefault(int(r["cik"]), [("%d%s" % (yy, q), float(r["val"]))])
            time.sleep(0.2)
    print("유통 시가총액 있는 회사", len(out), flush=True)
    return out


def tickers():
    raw = get("https://www.sec.gov/files/company_tickers_exchange.json")
    d = json.loads(raw)
    out = {}
    for cik, name, tk, ex in d["data"]:
        if ex and cik not in out:
            out[int(cik)] = (tk, ex)
    return out


def main():
    os.makedirs(WORK, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    labels, floats, info, done = collections.Counter(), {}, {}, []
    for q in reversed(quarters()):          # 새 분기부터, 20분기 모이면 멈춤
        t = time.time()
        raw = get("https://www.sec.gov/files/dera/data/financial-statement-data-sets/%s.zip" % q)
        if raw is None:
            print(q, "아직 없음")
            continue
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            k, n = one_quarter(q, z, labels, floats, info)
        del raw
        done.append(q)
        print(q, "큰 신고자 공시", k, "숫자 있는 공시", n, "줄 이름 누적", len(labels), "%.0f초" % (time.time() - t), flush=True)
        if len(done) >= 20:
            break
    done.sort()
    tk = tickers()
    for c, v in frame_floats().items():      # 데이터 묶음 num 에는 표지(dei) 값이 없을 수 있어서
        floats.setdefault(c, v)
    # 회사 고르기
    dom = [c for c, i in info.items() if i["form"] in ("10-K", "10-Q") and c in tk and (ALL or c in floats)]
    assets = {}                              # 단위 실수(천 배로 적은 표지 값)를 잡으려고 최근 자산총계
    for q in done:
        with gzip.open(os.path.join(WORK, q + ".jsonl.gz"), "rt", encoding="utf-8") as g:
            for line in g:
                d = json.loads(line)
                for st_, tag, dd, qt, uom, v in d["v"]:
                    if tag == "Assets" and uom == "USD" and qt == 0:
                        assets[d["cik"]] = max(assets.get(d["cik"], 0), v)
    pf, fixed = {}, 0
    for c in dom:
        if c not in floats:
            pf[c] = 0.0
            continue
        v = max(floats[c])[1]
        a = assets.get(c)
        if a and v > 300 * a and v / 1000 < 300 * a:
            v /= 1000
            fixed += 1
        pf[c] = v
    print("표지 값 천 배 실수 고침", fixed, flush=True)
    dom.sort(key=lambda c: -pf[c])
    pick = dom[:N_DOMESTIC]
    fx = [c for c, i in info.items() if i["form"] in ("20-F", "40-F") and (ALL or i["afs"].startswith("1-")) and c in tk]
    sel = set(pick) | set(fx)
    comp = []
    for c in pick + sorted(fx, key=lambda c: info[c]["name"]):
        i = info[c]
        comp.append({"cik": c, "ticker": tk[c][0], "exchange": tk[c][1], "name": i["name"], "sic": i["sic"], "afs": i["afs"],
                     "form": "20-F/40-F" if c in fx else "10-K", "public_float": pf.get(c)})
    json.dump({"about": "SEC 재무제표 데이터 묶음에서 고른 미국 대형 · 중형 상장사(유통 시가총액 순)와 외국 대형 가속 신고자. 공개 자료.",
               "quarters": done, "asof": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "co": comp},
              open(os.path.join(OUT, "companies.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    nl = 0
    with gzip.open(os.path.join(OUT, "labels.jsonl.gz"), "wt", encoding="utf-8") as f:
        for (c, s, pl, tag, std), n in labels.items():
            if c in sel:
                f.write(json.dumps([c, s, pl, tag, std, n], ensure_ascii=False) + "\n")
                nl += 1
    nf = 0
    F = [gzip.open(os.path.join(OUT, "fin.jsonl.gz" if SHARDS == 1 else "fin-%02d.jsonl.gz" % k), "wt", encoding="utf-8") for k in range(SHARDS)]
    for q in done:
        with gzip.open(os.path.join(WORK, q + ".jsonl.gz"), "rt", encoding="utf-8") as g:
            for line in g:
                c = json.loads(line)["cik"]
                if c in sel:
                    F[c % SHARDS].write(line)
                    nf += 1
    for f in F:
        f.close()
    print("분기", len(done), done[0] if done else "", "~", done[-1] if done else "")
    print("회사: 미국", len(pick), "외국", len(fx), "| 줄 이름 짝", nl, "| 공시", nf)


def selftest():
    import tempfile
    sub = "adsh\tcik\tname\tsic\tcountryba\tcountryinc\tafs\tform\tperiod\tfy\tfp\n" \
          "A1\t1\tBIG CO\t3674\tUS\tUS\t1-LAF\t10-K\t20251231\t2025\tFY\n" \
          "A2\t2\tSPAC\t6770\tUS\tUS\t1-LAF\t10-K\t20251231\t2025\tFY\n" \
          "A3\t3\tSMALL\t3674\tUS\tUS\t4-NON\t10-K\t20251231\t2025\tFY\n"
    pre = "adsh\treport\tline\tstmt\tinpth\trfile\ttag\tversion\tplabel\tnegating\n" \
          "A1\t2\t1\tIS\t0\tH\tRevenues\tus-gaap/2025\tNet sales\t0\n" \
          "A1\t2\t2\tIS\t0\tH\tCustomTag\tA1\tAdjusted thing\t0\n" \
          "A1\t3\t1\tBS\t0\tH\tAssets\tus-gaap/2025\tTotal assets\t0\n" \
          "A3\t2\t1\tIS\t0\tH\tRevenues\tus-gaap/2025\tRevenue\t0\n"
    num = "adsh\ttag\tversion\tddate\tqtrs\tuom\tsegments\tcoreg\tvalue\tfootnote\n" \
          "A1\tRevenues\tus-gaap/2025\t20251231\t4\tUSD\t\t\t1000\t\n" \
          "A1\tRevenues\tus-gaap/2025\t20251231\t4\tUSD\tProductOrService=X;\t\t300\t\n" \
          "A1\tAssets\tus-gaap/2025\t20251231\t0\tUSD\t\t\t5000\t\n" \
          "A1\tEntityPublicFloat\tdei/2025\t20250630\t0\tUSD\t\t\t9e9\t\n"
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("sub.txt", sub); z.writestr("pre.txt", pre); z.writestr("num.txt", num)
    global WORK
    WORK = tempfile.mkdtemp()
    labels, floats, info = collections.Counter(), {}, {}
    with zipfile.ZipFile(io.BytesIO(b.getvalue())) as z:
        k, n = one_quarter("t", z, labels, floats, info)
    assert k == 1 and n == 1, (k, n)
    assert labels[(1, "IS", "Net sales", "Revenues", "us-gaap")] == 1
    assert labels[(1, "IS", "Adjusted thing", "CustomTag", "")] == 1
    assert floats == {1: [("20250630", 9e9)]}
    rec = json.loads(gzip.open(os.path.join(WORK, "t.jsonl.gz"), "rt").readline())
    assert sorted(x[1] for x in rec["v"]) == ["Assets", "Revenues"] and all(x[5] != 300 for x in rec["v"]), rec
    print("selftest ok")


if __name__ == "__main__":
    selftest() if "--selftest" in sys.argv else main()
