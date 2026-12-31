#!/usr/bin/env python3
"""한국 회사의 분기 실적(매출·영업이익·순이익)을 금융감독원 전자공시(OpenDART)에서 받아와요.

- 대상: data/kr_companies.json 의 list
- 출처: OpenDART "단일회사 주요계정" (회사가 낸 분기·반기·사업보고서의 숫자). 2015년부터 있어요.
- 결과: data/quarterly_kr.json (모양은 data/quarterly.json 과 같아요)
- 키: GitHub 비밀값 DART_API_KEY. 키는 화면이나 기록에 찍지 않아요.

읽는 법
  co[종목코드].q = [[분기, 매출, 영업이익, 순이익, 계산값표시], ...]  오래된 분기부터, 단위는 원
  1~3분기는 보고서에 적힌 석 달 숫자예요.
  4분기는 따로 보고하지 않아서 "연간 − 3분기까지 누적"으로 구하고 계산값표시를 1로 적어요.
  연결 재무제표가 있으면 연결, 없으면 개별 숫자를 써요(fs 에 적어요).
"""
import datetime
import io
import json
import os
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "kr_companies.json")
OUT = os.path.join(ROOT, "data", "quarterly_kr.json")
API = "https://opendart.fss.or.kr/api/"
KEY = os.environ.get("DART_API_KEY", "").strip()
PAUSE = 0.15  # 하루 한도 20,000건. 여유 있게 천천히 불러요.
REPORTS = (("11013", 1), ("11012", 2), ("11014", 3), ("11011", 4))  # 1분기, 반기, 3분기, 사업보고서
ROWS = {"rev": ("매출액", "수익(매출액)", "영업수익"), "op": ("영업이익",), "ni": ("당기순이익", "분기순이익", "반기순이익")}


def call(path, **params):
    """OpenDART 를 불러요. 실패해도 키가 든 주소는 밖으로 내보내지 않아요."""
    url = API + path + "?" + urllib.parse.urlencode({"crtfc_key": KEY, **params})
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "gnomon"}), timeout=40) as r:
                return r.read()
        except Exception as e:
            if i == 2:
                raise RuntimeError("접속 실패 (%s)" % type(e).__name__) from None
            time.sleep(2 + i * 3)


def corp_codes():
    """종목코드 → (고유번호, 등록된 회사 이름)"""
    z = zipfile.ZipFile(io.BytesIO(call("corpCode.xml")))
    root = ET.fromstring(z.read(z.namelist()[0]))
    out = {}
    for el in root.iter("list"):
        stock = (el.findtext("stock_code") or "").strip()
        if stock:
            out[stock] = ((el.findtext("corp_code") or "").strip(), (el.findtext("corp_name") or "").strip())
    return out


def num(x):
    x = (x or "").replace(",", "").strip()
    if not x or x == "-":
        return None
    try:
        return int(x)
    except ValueError:
        return None


def pick(rows, key):
    """연결(CFS) 먼저, 없으면 개별(OFS). (석 달 값, 누적 값, 재무제표 구분)"""
    for fs in ("CFS", "OFS"):
        for r in rows:
            if r.get("fs_div") != fs:
                continue
            name = (r.get("account_nm") or "").replace(" ", "")
            if any(name.startswith(n) for n in ROWS[key]):
                return num(r.get("thstrm_amount")), num(r.get("thstrm_add_amount")), fs
    return None, None, None


def one_company(corp, first_year, last_year):
    q, fs_used = {}, set()
    for year in range(first_year, last_year + 1):
        got = {}  # 분기 번호 → {항목: (석 달, 누적)}
        for code, n in REPORTS:
            time.sleep(PAUSE)
            doc = json.loads(call("fnlttSinglAcnt.json", corp_code=corp, bsns_year=str(year), reprt_code=code))
            if doc.get("status") == "013":   # 그 보고서가 없음
                continue
            if doc.get("status") != "000":
                raise RuntimeError("OpenDART 응답 %s: %s" % (doc.get("status"), doc.get("message")))
            got[n] = {}
            for key in ROWS:
                a, c, fs = pick(doc.get("list") or [], key)
                got[n][key] = (a, c)
                if fs:
                    fs_used.add(fs)
        for n in (1, 2, 3):
            if n in got:
                vals = [got[n][k][0] for k in ("rev", "op", "ni")]
                if any(v is not None for v in vals):
                    q["%dQ%d" % (year, n)] = vals + [0]
        if 4 in got:
            vals = []
            for k in ("rev", "op", "ni"):
                annual = got[4][k][0]
                third = got.get(3, {}).get(k, (None, None))
                cum9 = third[1]
                if cum9 is None and all(n in got and got[n][k][0] is not None for n in (1, 2, 3)):
                    cum9 = sum(got[n][k][0] for n in (1, 2, 3))   # 누적이 없으면 세 분기를 더해요
                vals.append(annual - cum9 if annual is not None and cum9 is not None else None)
            if any(v is not None for v in vals):
                q["%dQ4" % year] = vals + [1]
    rows = [[k] + q[k] for k in sorted(q)]
    return rows, "연결" if "CFS" in fs_used else "개별" if fs_used else ""


def main():
    if not KEY:
        print("DART_API_KEY 가 없어요. GitHub 비밀값을 확인해 주세요.")
        return 1
    todo = json.load(open(SRC, encoding="utf-8"))["list"]
    try:
        old = json.load(open(OUT, encoding="utf-8"))
    except Exception:
        old = {"co": {}}
    try:
        table = corp_codes()
    except Exception as e:
        print("회사 고유번호 목록을 못 받았어요: %s" % e)
        return 1
    this_year = datetime.date.today().year
    co, miss, fail = {}, {}, 0
    for item in todo:
        code, want = item["code"], item["name"]
        hit = table.get(code)
        if not hit:
            miss[code] = "%s: 종목코드가 OpenDART 목록에 없음" % want
            continue
        corp, real = hit
        if want.replace(" ", "") not in real.replace(" ", ""):
            miss[code] = "%s: 종목코드의 실제 이름이 '%s'라서 건너뜀 (목록 확인 필요)" % (want, real)
            continue
        try:
            had = (old.get("co", {}).get(code) or {}).get("q") or []
            first = this_year - 1 if had and had[0][0] <= "%dQ4" % (this_year - 2) else 2015   # 앞서 받은 회사는 작년과 올해만 다시 받아요
            rows, fs = one_company(corp, first, this_year)
            if rows and first > 2015:
                rows = [r for r in had if r[0] < "%dQ1" % first] + rows
        except Exception as e:
            fail += 1
            miss[code] = "%s: %s" % (real, e)
            if code in old.get("co", {}):
                co[code] = old["co"][code]
            continue
        if not rows:
            miss[code] = "%s: 받은 숫자가 없음" % real
            continue
        co[code] = {"name": real, "cur": "KRW", "fs": fs, "q": rows}
        print("%s %-12s %3d분기  %s ~ %s  (%s)" % (code, real, len(rows), rows[0][0], rows[-1][0], fs), flush=True)
    print("\n받음 %d곳 · 못 받음 %d곳" % (len(co), len(miss)))
    for c, why in miss.items():
        print("  - %s %s" % (c, why))
    if todo and fail > len(todo) * 0.5:
        print("실패가 너무 많아서 저장하지 않아요.")
        return 1
    out = {
        "about": "한국 회사 분기 실적. q = [분기, 매출, 영업이익, 순이익, 계산값표시]. 단위 원. 계산값표시 1 = 연간에서 3분기까지 누적을 뺀 4분기.",
        "asof": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ"),
        "src": "금융감독원 전자공시 OpenDART 단일회사 주요계정",
        "co": co,
        "miss": miss,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
