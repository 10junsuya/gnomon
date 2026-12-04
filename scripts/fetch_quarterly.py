#!/usr/bin/env python3
"""회사별 분기 실적(매출·영업이익·순이익)을 미국 증권거래위원회(SEC) 공시 데이터에서 받아와요.

- 대상: data/companies.json 의 co 에 있는 모든 종목
- 출처: SEC XBRL "company facts" (무료, 키 없음). 회사가 공시에 적어 낸 숫자 그대로예요.
- 결과: data/quarterly.json (앱 화면은 아직 이 파일을 쓰지 않아요)

읽는 법
  co[종목].q = [[분기, 매출, 영업이익, 순이익, 계산값표시], ...]  오래된 분기부터
  분기는 "2024Q3"처럼 달력 분기예요. 회계연도가 달력과 다른 회사는 가장 가까운 달력 분기에 맞춰요.
  계산값표시가 1이면 그 분기(대개 4분기)는 회사가 따로 적지 않아서 "연간 − 앞 세 분기"로 구한 값이에요.
  값이 null이면 공시 데이터에 없는 거예요. 지어내지 않아요.

SEC는 접속하는 프로그램이 연락처를 밝히길 요구해요. 연락처는 GitHub 비밀값 SEC_CONTACT 에 넣어 둬요.
"""
import datetime
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "companies.json")
OUT = os.path.join(ROOT, "data", "quarterly.json")
# 연락처는 저장소에 적지 않고 GitHub 비밀값 SEC_CONTACT 에서 읽어요. 없으면 저장소 주소를 대신 적어요.
CONTACT = os.environ.get("SEC_CONTACT", "").strip() or "+https://github.com/10junsuya/gnomon"
UA = {"User-Agent": "Gnomon " + CONTACT, "Accept-Encoding": "identity"}
PAUSE = 0.2  # SEC 한도는 1초에 10번. 넉넉히 1초에 5번만 요청해요.

# 회사마다 같은 숫자를 다른 이름으로 적어요. 앞에 있는 이름부터 찾아요.
CONCEPTS = {
    "rev": [
        ("us-gaap", "Revenues"),
        ("us-gaap", "RevenueFromContractWithCustomerExcludingAssessedTax"),
        ("us-gaap", "SalesRevenueNet"),
        ("us-gaap", "RevenueFromContractWithCustomerIncludingAssessedTax"),
        ("us-gaap", "SalesRevenueGoodsNet"),
        ("ifrs-full", "Revenue"),
    ],
    "op": [
        ("us-gaap", "OperatingIncomeLoss"),
        ("ifrs-full", "ProfitLossFromOperatingActivities"),
    ],
    "ni": [
        ("us-gaap", "NetIncomeLoss"),
        ("us-gaap", "ProfitLoss"),
        ("ifrs-full", "ProfitLossAttributableToOwnersOfParent"),
        ("ifrs-full", "ProfitLoss"),
    ],
}
def get(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if i == tries - 1:
                raise
            time.sleep(2 + i * 4)
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(2 + i * 4)
    return None


def pick_unit(units):
    """통화 단위 고르기. 달러가 있으면 달러, 없으면 가장 많이 쓰인 통화."""
    money = {k: v for k, v in units.items() if re.fullmatch(r"[A-Z]{3}", k)}
    if not money:
        return None, []
    if "USD" in money:
        return "USD", money["USD"]
    k = max(money, key=lambda x: len(money[x]))
    return k, money[k]


DAY = datetime.timedelta(days=1)


def day(x):
    return datetime.date.fromisoformat(x)


def label(start, end):
    """기간의 한가운데가 들어 있는 달력 분기 이름. 예: 2025-11 ~ 2026-01 → 2025Q4"""
    mid = start + (end - start) / 2
    return "%dQ%d" % (mid.year, (mid.month - 1) // 3 + 1)


def series(facts, key):
    """한 항목의 분기 값 {분기: (값, 계산값여부)} 와 통화를 돌려줘요.

    공시에 적힌 실제 시작일·종료일로 분기(약 석 달)와 연간(약 1년)을 가려요.
    회계연도가 달력과 다른 회사도 맞게 다루려고 날짜를 직접 봐요.
    """
    q, a, cur = {}, {}, None  # {(시작, 끝): (값, 제출일)}
    for tax, name in CONCEPTS[key]:
        node = (facts.get(tax) or {}).get(name)
        if not node:
            continue
        unit, rows = pick_unit(node.get("units") or {})
        if not rows or (cur and unit != cur):
            continue
        cur = cur or unit
        mine_q, mine_a = {}, {}
        for x in rows:
            if not x.get("start") or not x.get("end") or x.get("val") is None:
                continue
            s, e = day(x["start"]), day(x["end"])
            n = (e - s).days
            box = mine_q if 80 <= n <= 100 else mine_a if 350 <= n <= 380 else None
            if box is None:
                continue
            filed = x.get("filed") or ""
            if (s, e) not in box or filed > box[(s, e)][1]:  # 같은 기간이면 가장 최근에 낸 숫자
                box[(s, e)] = (x["val"], filed)
        for k, v in mine_q.items():  # 앞 이름에서 이미 찾은 기간은 그대로 둬요
            q.setdefault(k, v)
        for k, v in mine_a.items():
            a.setdefault(k, v)

    out = {}
    for (s, e), (v, _) in sorted(q.items()):
        out.setdefault(label(s, e), (v, 0))
    week = 7 * DAY
    for (s, e), (total, _) in sorted(a.items()):
        inside = sorted(k for k in q if k[0] >= s - week and k[1] <= e + week)
        if len(inside) != 3:
            continue
        # 세 분기가 덮지 않는 가장 긴 빈 구간이 빠진 분기예요 (대개 회계연도 마지막 분기)
        edges = [s] + [d for k in inside for d in k] + [e]
        gaps = [(edges[i + 1] - edges[i], edges[i], edges[i + 1]) for i in range(0, 8, 2)]
        n, gs, ge = max(gaps)
        if not 70 <= n.days <= 110:
            continue
        val = total - sum(q[k][0] for k in inside)
        if key == "rev" and val < 0:  # 매출이 음수로 나오면 숫자가 서로 안 맞는 것. 비워 둬요.
            continue
        out.setdefault(label(gs, ge), (val, 1))
    return out, cur


def build(facts_doc):
    facts = facts_doc.get("facts") or {}
    cols, cur = {}, None
    for key in ("rev", "op", "ni"):
        cols[key], c = series(facts, key)
        cur = cur or c
    quarters = sorted(set().union(*[set(v) for v in cols.values()]))
    rows = []
    for k in quarters:
        vals = [cols[key].get(k) for key in ("rev", "op", "ni")]
        calc = 1 if any(v and v[1] for v in vals) else 0
        rows.append([k] + [v[0] if v else None for v in vals] + [calc])
    while rows and rows[0][1] is None:  # 매출 없이 순이익만 있는 아주 옛 분기는 잘라요
        rows.pop(0)
    return rows, cur


def cik_for(sym, table):
    for s in (sym, sym[:-1] + "-" + sym[-1] if len(sym) > 2 else sym, sym.replace(".", "-")):
        if s in table:
            return table[s]
    return None


def main():
    syms = list(json.load(open(SRC, encoding="utf-8"))["co"].keys())
    if len(sys.argv) > 1:
        syms = [s for s in syms if s in sys.argv[1:]]
    try:
        old = json.load(open(OUT, encoding="utf-8"))
    except Exception:
        old = {"co": {}}

    tick = get("https://www.sec.gov/files/company_tickers.json")
    if not tick:
        print("SEC 종목 목록을 못 받았어요.")
        return 1
    table = {v["ticker"].upper(): (int(v["cik_str"]), v.get("title", "")) for v in tick.values()}

    co, miss, fail = {}, {}, 0
    for sym in syms:
        hit = cik_for(sym, table)
        if not hit:
            miss[sym] = "SEC 종목 목록에 없음"
            continue
        cik, title = hit
        time.sleep(PAUSE)
        try:
            doc = get("https://data.sec.gov/api/xbrl/companyfacts/CIK%010d.json" % cik)
        except Exception as e:
            fail += 1
            miss[sym] = "받기 실패: %s" % type(e).__name__
            if sym in old.get("co", {}):
                co[sym] = old["co"][sym]  # 이번에 실패하면 지난 데이터를 그대로 둬요
            continue
        if not doc:
            miss[sym] = "SEC에 숫자 데이터 없음"
            continue
        rows, cur = build(doc)
        if not rows:
            miss[sym] = "분기 매출 항목을 못 찾음 (연간만 내거나 다른 이름을 씀)"
            continue
        co[sym] = {"cik": cik, "name": title, "cur": cur, "q": rows}
        if rows[-1][0] < "%dQ1" % (datetime.date.today().year - 1):
            miss[sym] = "최근 분기가 없음 (마지막 %s). 분기 보고를 그만뒀을 수 있어요" % rows[-1][0]
        print("%-6s %3d분기  %s ~ %s" % (sym, len(rows), rows[0][0], rows[-1][0]))

    print("\n받음 %d곳 · 못 받음 %d곳 (그중 접속 실패 %d곳)" % (len(co), len(miss), fail))
    for s, why in miss.items():
        print("  - %s: %s" % (s, why))
    if syms and fail > len(syms) * 0.3:
        print("접속 실패가 너무 많아서 저장하지 않아요.")
        return 1
    if len(sys.argv) > 1:  # 일부 종목만 시험할 때는 기존 데이터에 덮어써요
        merged = dict(old.get("co", {}))
        merged.update(co)
        co = merged
    out = {
        "about": "분기 실적. q = [분기, 매출, 영업이익, 순이익, 계산값표시]. 달력 분기 기준, 통화는 cur. 계산값표시 1 = 연간에서 앞 세 분기를 뺀 값.",
        "asof": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ"),
        "src": "SEC EDGAR XBRL company facts (data.sec.gov)",
        "co": co,
        "miss": miss,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
