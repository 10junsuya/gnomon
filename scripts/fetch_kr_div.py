#!/usr/bin/env python3
"""한국 회사의 배당 숫자를 금융감독원 전자공시(OpenDART)에서 받아와요.

- 대상: data/kr_companies.json 의 list (화면에 페이지가 있는 한국 회사)
- 출처: OpenDART 정기보고서 주요정보 "배당에 관한 사항" (사업보고서 기준). 한 번 부르면 당기·전기·전전기 3년이 와요.
- 결과: data/kr_div.json   co[종목코드] = {"y": [[연도, 주당 현금배당금(원), 현금배당성향(%), 현금배당금총액(원)], ...]}
- 키: GitHub 비밀값 DART_API_KEY. 키는 화면이나 기록에 찍지 않아요.
- 못 받은 회사는 건너뛰고, 예전에 받은 값은 그대로 둬요. 값이 없으면 null 이에요 (지어내지 않아요).
"""
import datetime
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_quarterly_kr import KEY, SRC, call, corp_codes  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "kr_div.json")


def val(s):
    """'1,444' → 1444.0, '-' 나 빈칸 → None"""
    s = (s or "").replace(",", "").strip()
    if not s or s == "-":
        return None
    try:
        return float(s)
    except ValueError:
        return None


def parse(rows, year):
    """응답의 list 를 [[연도, 주당 배당금, 배당성향, 배당금 총액(원)], ...] 3년 치로 바꿔요. 보통주 기준."""
    dps = pay = tot = None
    for r in rows:
        se = (r.get("se") or "").replace(" ", "")
        kind = (r.get("stock_knd") or "").strip()
        trio = [val(r.get("thstrm")), val(r.get("frmtrm")), val(r.get("lwfr"))]
        if se.startswith("주당현금배당금") and kind in ("보통주", "") and dps is None:
            dps = trio
        elif "현금배당성향" in se and pay is None:
            pay = trio
        elif se.startswith("현금배당금총액") and tot is None:
            tot = [None if v is None else v * 1e6 for v in trio]   # 백만원 → 원
    out = []
    for i in range(3):
        row = [year - i, dps[i] if dps else None, pay[i] if pay else None, tot[i] if tot else None]
        if any(v is not None for v in row[1:]):
            out.append(row)
    return sorted(out)


def main():
    if not KEY:
        print("DART_API_KEY 가 없어요. GitHub 비밀값을 확인해 주세요.")
        return 1
    try:
        old = json.load(open(OUT, encoding="utf-8"))
    except (OSError, ValueError):
        old = {}
    co = dict(old.get("co") or {})
    table = corp_codes()
    items = json.load(open(SRC, encoding="utf-8"))["list"]
    year = datetime.date.today().year - 1          # 가장 최근에 끝난 사업연도
    got = miss = 0
    for it in items:
        code = it["code"]
        hit = table.get(code)
        if not hit:
            miss += 1
            continue
        rows = None
        for y in (year, year - 1):                  # 올해 사업보고서가 아직 안 나왔으면 한 해 전 것
            try:
                doc = json.loads(call("alotMatter.json", corp_code=hit[0], bsns_year=str(y), reprt_code="11011"))
            except (RuntimeError, ValueError) as e:
                print("  %s 건너뜀 (%s)" % (code, e))
                break
            if doc.get("status") == "000" and doc.get("list"):
                rows = parse(doc["list"], y)
                break
            if doc.get("status") == "020":
                print("하루 요청 한도에 걸렸어요. 받은 데까지만 저장해요.")
                items = []
                break
        if rows:
            co[code] = {"y": rows}
            got += 1
        else:
            miss += 1
        if not items:
            break
    new = {"about": "한국 회사 배당. co[종목코드].y = [[사업연도, 주당 현금배당금(원, 보통주), 현금배당성향(%), 현금배당금총액(원)], ...]. 없는 값은 null.",
           "asof": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ") if co != (old.get("co") or {}) else old.get("asof", ""),
           "src": "금융감독원 전자공시 OpenDART 정기보고서 주요정보 · 배당에 관한 사항 (사업보고서)", "co": co}
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("{\n" + ",\n".join(' %s: %s' % (json.dumps(k, ensure_ascii=False), json.dumps(new[k], ensure_ascii=False)) for k in ("about", "asof", "src"))
                + ',\n "co": {\n' + ",\n".join('  %s: %s' % (json.dumps(k), json.dumps(co[k], ensure_ascii=False)) for k in sorted(co)) + "\n }\n}\n")
    print("배당: 이번에 받은 회사 %d곳 · 못 받은 회사 %d곳 · 모두 %d곳" % (got, miss, len(co)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
