#!/usr/bin/env python3
"""회사별 분기 재무 항목(원가·판관비·연구개발비·현금흐름·재무상태표)을 미국 증권거래위원회(SEC) 공시 데이터에서 받아와요.

- 대상: data/companies.json 의 co 에 있는 모든 종목
- 출처: SEC XBRL "company facts" (무료, 키 없음). 회사가 공시에 적어 낸 숫자 그대로예요.
- 결과: data/fundamentals.json (매출·영업이익·순이익은 data/quarterly.json 에 따로 있어요. 앱 화면은 아직 이 파일을 쓰지 않아요)

읽는 법
  cols = 항목 이름 순서. co[종목].q = [[분기, 항목 값들..., 계산값표시], ...]  오래된 분기부터
  분기는 "2024Q3"처럼 달력 분기예요 (data/quarterly.json 과 같은 규칙).
  흐름 항목(원가·비용·현금흐름)은 그 석 달 동안의 값이에요.
    현금흐름처럼 회사가 "연초부터 누적"으로만 적는 항목은 누적에서 앞 누적을 빼서 석 달 값을 구해요.
  잔액 항목(자산·부채·자본 등)은 그 분기 마지막 날의 값이에요.
  계산값표시는 숫자 하나예요. n번째 항목(0부터)이 계산값이면 2의 n제곱이 더해져 있어요.
  값이 null이면 공시 데이터에 없는 거예요. 지어내지 않아요.
"""
import datetime
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_quarterly import CONCEPTS, PAUSE, SRC, by_label, cik_for, day, end_labels, get, pick_unit, quarter_periods, rev_names  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "fundamentals.json")

# 흐름 항목: (열 이름, 한글 이름, 음수면 버릴지, 찾을 이름들). 앞에 있는 이름부터 찾아요.
FLOW = [
    ("cogs", "매출원가", True, [
        ("us-gaap", "CostOfRevenue"), ("us-gaap", "CostOfGoodsAndServicesSold"), ("us-gaap", "CostOfGoodsSold"),
        ("ifrs-full", "CostOfSales")]),
    ("gp", "매출총이익", False, [("us-gaap", "GrossProfit"), ("ifrs-full", "GrossProfit")]),
    ("sga", "판매비와관리비", True, [
        ("us-gaap", "SellingGeneralAndAdministrativeExpense"),
        ("ifrs-full", "SellingGeneralAndAdministrativeExpense")]),
    ("ga", "일반관리비", True, [("us-gaap", "GeneralAndAdministrativeExpense"), ("ifrs-full", "AdministrativeExpense")]),
    ("sm", "판매·마케팅비", True, [
        ("us-gaap", "SellingAndMarketingExpense"), ("us-gaap", "SellingExpense"), ("us-gaap", "MarketingExpense"),
        ("ifrs-full", "SellingExpense")]),
    ("rnd", "연구개발비", True, [
        ("us-gaap", "ResearchAndDevelopmentExpense"),
        ("us-gaap", "ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost"),
        ("ifrs-full", "ResearchAndDevelopmentExpense")]),
    ("da", "감가상각비", True, [
        ("us-gaap", "DepreciationDepletionAndAmortization"), ("us-gaap", "DepreciationAndAmortization"),
        ("us-gaap", "DepreciationAmortizationAndAccretionNet"),
        ("ifrs-full", "DepreciationAndAmortisationExpense")]),
    ("tax", "법인세비용", False, [("us-gaap", "IncomeTaxExpenseBenefit"), ("ifrs-full", "IncomeTaxExpenseContinuingOperations")]),
    ("cfo", "영업활동 현금흐름", False, [
        ("us-gaap", "NetCashProvidedByUsedInOperatingActivities"),
        ("us-gaap", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"),
        ("ifrs-full", "CashFlowsFromUsedInOperatingActivities")]),
    ("capex", "유형자산 취득", True, [
        ("us-gaap", "PaymentsToAcquirePropertyPlantAndEquipment"), ("us-gaap", "PaymentsToAcquireProductiveAssets"),
        ("ifrs-full", "PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities")]),
]
# 잔액 항목: (열 이름, 한글 이름, 찾을 이름들)
STOCK = [
    ("assets", "자산총계", [("us-gaap", "Assets"), ("ifrs-full", "Assets")]),
    ("ca", "유동자산", [("us-gaap", "AssetsCurrent"), ("ifrs-full", "CurrentAssets")]),
    ("cash", "현금및현금성자산", [
        ("us-gaap", "CashAndCashEquivalentsAtCarryingValue"), ("ifrs-full", "CashAndCashEquivalents")]),
    ("ar", "매출채권", [("us-gaap", "AccountsReceivableNetCurrent"), ("ifrs-full", "TradeAndOtherCurrentReceivables")]),
    ("inv", "재고자산", [("us-gaap", "InventoryNet"), ("ifrs-full", "Inventories")]),
    ("ppe", "유형자산", [("us-gaap", "PropertyPlantAndEquipmentNet"), ("ifrs-full", "PropertyPlantAndEquipment")]),
    ("liab", "부채총계", [("us-gaap", "Liabilities"), ("ifrs-full", "Liabilities")]),
    ("cl", "유동부채", [("us-gaap", "LiabilitiesCurrent"), ("ifrs-full", "CurrentLiabilities")]),
    ("ltd", "장기차입금", [("us-gaap", "LongTermDebtNoncurrent"), ("us-gaap", "LongTermDebt")]),
    ("eq", "자본총계", [
        ("us-gaap", "StockholdersEquity"),
        ("us-gaap", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"),
        ("ifrs-full", "EquityAttributableToOwnersOfParent"), ("ifrs-full", "Equity")]),
]
COLS = [c[0] for c in FLOW] + [c[0] for c in STOCK]
NAMES = {c[0]: c[1] for c in FLOW}
NAMES.update({c[0]: c[1] for c in STOCK})


def instants(facts, names, cur=None):
    """잔액 항목 한 개의 {기준일: 값} 과 통화."""
    box = {}  # {기준일: (값, 제출일)}
    for tax, name in names:
        node = (facts.get(tax) or {}).get(name)
        if not node:
            continue
        unit, rows = pick_unit(node.get("units") or {})
        if not rows or (cur and unit != cur):
            continue
        cur = cur or unit
        mine = {}
        for x in rows:
            if x.get("start") or not x.get("end") or x.get("val") is None:
                continue
            e = day(x["end"])
            filed = x.get("filed") or ""
            if e not in mine or filed > mine[e][1]:
                mine[e] = (x["val"], filed)
        for k, v in mine.items():
            box.setdefault(k, v)
    return {e: v for e, (v, _) in box.items()}, cur


# 한 항목을 여러 이름으로 쪼개 적어, 받은 값이 일부뿐인 회사. 틀린 숫자를 보이느니 비워 둬요 (SEC 회사 번호)
PART_ONLY = {1878848: ("capex",)}  # 아이렌: 컴퓨터 장비 값을 따로 적어서 시설 투자가 절반도 안 되게 나와요


def build(facts_doc):
    facts = facts_doc.get("facts") or {}
    per, cur = {}, None
    # 분기 이름은 매출·영업이익·순이익과 같은 기준으로 붙여요 (data/quarterly.json 과 어긋나지 않게)
    base = []
    for key in ("rev", "op", "ni"):
        p, c = quarter_periods(facts, rev_names(facts_doc) if key == "rev" else CONCEPTS[key], drop_negative=(key == "rev"), cur=cur)
        cur = cur or c
        base += list(p)
    skip = PART_ONLY.get(int(facts_doc.get("cik") or 0), ())
    for key, _, neg, names in FLOW:
        if key in skip:
            per[key] = {}
            continue
        per[key], c = quarter_periods(facts, names, neg, cur)
        cur = cur or c
    labels = end_labels(base + [k for v in per.values() for k in v])
    cols = {key: by_label(per[key], labels) for key in per}
    for key, _, names in STOCK:
        box, c = instants(facts, names, cur)
        cur = cur or c
        cols[key] = {labels[e]: (v, 0) for e, v in sorted(box.items()) if e in labels}  # 분기 마지막 날 값만 써요
    quarters = sorted(set().union(*[set(v) for v in cols.values()]))
    rows = []
    for k in quarters:
        vals, mask = [], 0
        for i, key in enumerate(COLS):
            v = cols[key].get(k)
            vals.append(v[0] if v else None)
            if v and v[1]:
                mask |= 1 << i
        rows.append([k] + vals + [mask])
    return rows, cur


def main():
    syms = list(json.load(open(SRC, encoding="utf-8"))["co"].keys())
    try:  # 새 화면에만 있는 미국 · 미국 상장 외국 회사도 받아요 (한국 회사와 비상장 회사는 빼고)
        more = json.load(open(os.path.join(ROOT, "data", "companies_aleph.json"), encoding="utf-8"))["co"]
        syms += [t for t, v in more.items() if v.get("form") in ("10-K", "20-F") and t not in syms]
    except OSError:
        pass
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
        cik, _title = hit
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
            miss[sym] = "재무 항목을 못 찾음"
            continue
        co[sym] = {"cik": cik, "cur": cur, "q": rows}
        last = rows[-1]
        have = [COLS[i] for i in range(len(COLS)) if last[1 + i] is not None]
        print("%-6s %3d분기  %s ~ %s  최근 분기 항목 %d/%d개" % (sym, len(rows), rows[0][0], last[0], len(have), len(COLS)))

    print("\n받음 %d곳 · 못 받음 %d곳 (그중 접속 실패 %d곳)" % (len(co), len(miss), fail))
    for s, why in miss.items():
        print("  - %s: %s" % (s, why))
    for i, key in enumerate(COLS):  # 항목마다 몇 곳이 최근 분기 값을 갖고 있는지
        n = sum(1 for v in co.values() if any(r[1 + i] is not None for r in v["q"][-4:]))
        print("  %-7s %-14s 최근 1년에 값 있는 회사 %d곳" % (key, NAMES[key], n))
    if syms and fail > len(syms) * 0.3:
        print("접속 실패가 너무 많아서 저장하지 않아요.")
        return 1
    if len(sys.argv) > 1:  # 일부 종목만 시험할 때는 기존 데이터에 덮어써요
        merged = dict(old.get("co", {}))
        merged.update(co)
        co = merged
    out = {
        "about": "분기 재무 항목. q = [분기, cols 순서대로 값들, 계산값표시]. 달력 분기 기준, 통화는 cur. "
                 "흐름 항목은 석 달 값, 잔액 항목은 분기 말 값. 계산값표시는 n번째 항목이 계산값이면 2의 n제곱을 더한 수.",
        "asof": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ"),
        "src": "SEC EDGAR XBRL company facts (data.sec.gov)",
        "cols": COLS,
        "names": NAMES,
        "flow": [c[0] for c in FLOW],
        "co": co,
        "miss": miss,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
