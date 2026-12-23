#!/usr/bin/env python3
"""수집기의 분기 계산을 가짜 자료로 시험해요. 인터넷과 키가 필요 없어요.  python scripts/test_collectors.py"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("DART_API_KEY", "")
import fetch_fundamentals as F  # noqa: E402
import fetch_kr_all as KA  # noqa: E402
import fetch_kr_detail as KD  # noqa: E402
import fetch_quarterly as Q  # noqa: E402


def f(s, e, v):
    return {"start": s, "end": e, "val": v, "filed": "2026-01-01"}


def i(e, v, filed="2026-01-01"):
    return {"end": e, "val": v, "filed": filed}


def usd(rows):
    return {"units": {"USD": rows}}


def test_us_52_week_year():
    """회계연도가 2월에 시작하는 회사: 현금흐름은 누적으로만, 원가는 석 달 + 연간"""
    facts = {"us-gaap": {
        "Revenues": usd([f("2024-01-29", "2024-04-28", 50), f("2024-04-29", "2024-07-28", 60), f("2024-07-29", "2024-10-27", 70),
                         f("2024-01-29", "2025-01-26", 260)]),
        "NetCashProvidedByUsedInOperatingActivities": usd([
            f("2024-01-29", "2024-04-28", 100), f("2024-01-29", "2024-07-28", 250), f("2024-01-29", "2024-10-27", 450),
            f("2024-01-29", "2025-01-26", 700)]),
        "CostOfRevenue": usd([f("2024-01-29", "2024-04-28", 10), f("2024-04-29", "2024-07-28", 12), f("2024-07-29", "2024-10-27", 14),
                              f("2024-01-29", "2025-01-26", 52)]),
        "SellingGeneralAndAdministrativeExpense": usd([   # 연간이 세 분기 합보다 작게 적힌 경우 → 4분기는 비워요
            f("2024-01-29", "2024-04-28", 5), f("2024-04-29", "2024-07-28", 5), f("2024-07-29", "2024-10-27", 5),
            f("2024-01-29", "2025-01-26", 12)]),
        "Assets": usd([i("2024-04-28", 1000), i("2024-07-28", 1100), i("2025-01-26", 1300), i("2025-01-26", 1310, "2026-06-01"),
                       i("2024-06-01", 999)]),   # 분기 마지막 날이 아닌 값은 쓰지 않아요
    }}
    rows, cur = Q.build({"facts": facts})
    assert cur == "USD" and [r[:2] for r in rows] == [["2024Q1", 50], ["2024Q2", 60], ["2024Q3", 70], ["2024Q4", 80]], rows
    assert rows[3][-1] == 1 and rows[0][-1] == 0
    rows, _ = F.build({"facts": facts})
    C = F.COLS
    g = lambda lab, k: [r for r in rows if r[0] == lab][0][1 + C.index(k)]
    m = lambda lab, k: bool([r for r in rows if r[0] == lab][0][-1] & (1 << C.index(k)))
    labs = ["2024Q1", "2024Q2", "2024Q3", "2024Q4"]
    assert [g(q, "cfo") for q in labs] == [100, 150, 200, 250] and not m("2024Q1", "cfo") and m("2024Q2", "cfo")
    assert [g(q, "cogs") for q in labs] == [10, 12, 14, 16] and m("2024Q4", "cogs") and not m("2024Q2", "cogs")
    assert g("2024Q3", "sga") == 5 and g("2024Q4", "sga") is None
    assert g("2024Q1", "assets") == 1000 and g("2024Q4", "assets") == 1310 and g("2024Q3", "assets") is None


def test_us_12_and_16_week_quarters():
    """12주·12주·12주·16주 분기를 쓰는 회사(9월에 회계연도 시작): 네 분기가 서로 다른 이름을 가져야 해요"""
    facts = {"us-gaap": {"Revenues": usd([
        f("2024-09-02", "2024-11-24", 62), f("2024-11-25", "2025-02-16", 64), f("2025-02-17", "2025-05-11", 63),
        f("2024-09-02", "2025-02-16", 126), f("2024-09-02", "2025-05-11", 189), f("2024-09-02", "2025-08-31", 275),
        f("2025-09-01", "2025-11-23", 67)])}}
    rows, _ = Q.build({"facts": facts})
    assert [r[:2] for r in rows] == [["2024Q4", 62], ["2025Q1", 64], ["2025Q2", 63], ["2025Q3", 86], ["2025Q4", 67]], rows
    assert [r[-1] for r in rows] == [0, 0, 0, 1, 0]


def test_right_unit():
    from fetch_quarterly import right_unit
    assert right_unit(3511, 2555600000) == 3511e6          # 백만 단위로 적힌 연간 (아리스타)
    assert right_unit(53859, -50071000) == -53859000       # 천 단위에 부호까지 빠짐 (블랙스카이)
    assert right_unit(1448, -29658000) == 1448000          # 천 단위, 한 해는 흑자 (에너지퓨얼스)
    assert right_unit(-1150000, -1039931000) is None       # 어림해 적은 값은 쓰지 않아요 (루브릭)
    assert right_unit(-500000, 154100000) == -500000       # 한 해가 본전에 가까운 것은 그대로 (마이크로칩)
    assert right_unit(3400000000, 2555600000) == 3400000000


def test_rev_names():
    from fetch_quarterly import build, rev_names
    f = lambda name, v: {name: {"units": {"USD": [{"start": "2026-07-01", "end": "2026-09-30", "val": v, "filed": "2026-10-20"}]}}}
    bank = {"cik": 4962, "facts": {"us-gaap": {**f("Revenues", 11), **f("RevenuesNetOfInterestExpense", 20)}}}
    assert build(bank)[0][0][1] == 20                      # 아멕스: 이자 비용을 뺀 전체 매출
    part = {**f("Revenues", 21), **f("RevenueFromContractWithCustomerExcludingAssessedTax", 23)}
    assert build({"cik": 1002047, "facts": {"us-gaap": part}})[0][0][1] == 23   # 넷앱: 부문이 아니라 전체
    assert build({"cik": 1, "facts": {"us-gaap": part}})[0][0][1] == 21         # 다른 회사는 하던 대로
    import fetch_fundamentals as F
    cap = {"us-gaap": {**f("Revenues", 21), **f("PaymentsToAcquirePropertyPlantAndEquipment", 7), **f("NetCashProvidedByUsedInOperatingActivities", 9)}}
    i = [k for k, *_ in F.FLOW].index("capex")
    assert F.build({"cik": 1, "facts": cap})[0][0][1 + i] == 7 and F.build({"cik": 1878848, "facts": cap})[0][0][1 + i] is None


def test_kr_all():
    got = {n: {"rev": (100 * n, sum(100 * k for k in range(1, n + 1))), "op": (10, 10 * n), "ni": (None, None),
               "assets": (5000 + n, None), "liab": (2000, None), "eq": (3000, None)} for n in (1, 2, 3)}
    got[4] = {"rev": (1000, 1000), "op": (100, 100), "ni": (None, None), "assets": (5004, None), "liab": (2000, None), "eq": (3000, None)}
    q = KA.quarters_of_year(2025, got)
    assert q["2025Q2"] == [200, 10, None, 5002, 2000, 3000, 0]
    assert q["2025Q4"] == [400, 70, None, 5004, 2000, 3000, 1], q["2025Q4"]
    rows = [{"fs_div": "OFS", "account_nm": "매출액", "thstrm_amount": "1"}, {"fs_div": "CFS", "account_nm": "수익(매출액)", "thstrm_amount": "1,234", "thstrm_add_amount": "-"},
            {"fs_div": "CFS", "account_nm": "자산총계", "thstrm_amount": "9"}]
    parsed, fs = KA.parse_report(rows)
    assert parsed["rev"] == (1234, None) and parsed["assets"] == (9, None) and fs == "CFS"


def test_kr_detail():
    def r(sj, aid, nm, a, add=None):
        return {"sj_div": sj, "account_id": aid, "account_nm": nm, "thstrm_amount": a, "thstrm_add_amount": add}
    got = {}
    for n in (1, 2, 3, 4):
        ann = n == 4
        got[n] = KD.parse_report([
            r("CIS", "ifrs-full_Revenue", "수익(매출액)", "1,000" if ann else str(100 * n), "1,000" if ann else str(sum(100 * k for k in range(1, n + 1)))),
            r("CIS", "-표준계정코드 미사용-", "판매비와 관리비", "200" if ann else "20", "200" if ann else str(20 * n)),
            r("CF", "ifrs-full_ProfitLoss", "당기순이익", "999"),   # 현금흐름표에 나오는 순이익은 쓰지 않아요
            r("CF", "ifrs-full_CashFlowsFromUsedInOperatingActivities", "영업활동현금흐름", str({1: 30, 2: 70, 3: 120, 4: 200}[n]), ""),
            r("SCE", "ifrs-full_Equity", "자본총계", "1"), r("BS", "ifrs-full_Equity", "자본총계", "4,000")])
    q = KD.quarters_of_year(2025, got)
    C = KD.COLS
    g = lambda lab, k: q[lab][C.index(k)]
    m = lambda lab, k: bool(q[lab][-1] & (1 << C.index(k)))
    labs = ["2025Q1", "2025Q2", "2025Q3", "2025Q4"]
    assert [g(x, "rev") for x in labs] == [100, 200, 300, 400] and m("2025Q4", "rev") and not m("2025Q2", "rev")
    assert [g(x, "sga") for x in labs] == [20, 20, 20, 140]
    assert [g(x, "cfo") for x in labs] == [30, 40, 50, 80] and m("2025Q2", "cfo") and not m("2025Q1", "cfo")
    assert g("2025Q3", "ni") is None and g("2025Q1", "eq") == 4000


def test_kr_account_pairs():
    """계정 이름 짝 모으기: 종류·이름·ID 별로 회사 수를 세고, 예전 파일과 합칠 때 큰 쪽을 써요"""
    import tempfile
    seen = {}
    rows = [{"sj_div": "IS", "account_id": "ifrs-full_Revenue", "account_nm": "매출액"},
            {"sj_div": "IS", "account_id": "-표준계정코드 미사용-", "account_nm": "  기타  영업수익 "},
            {"sj_div": "SCE", "account_id": "ifrs-full_Equity", "account_nm": "자본총계"},
            {"sj_div": "BS", "account_id": "x", "account_nm": ""}]
    KD.note_accounts(rows, "000001", seen)
    KD.note_accounts(rows[:1], "000002", seen)
    assert seen[("IS", "매출액", "ifrs-full_Revenue")] == {"000001", "000002"}
    assert ("IS", "기타 영업수익", "-표준계정코드 미사용-") in seen and len(seen) == 2   # 자본변동표와 빈 이름은 빼요
    keep = KD.ACC
    try:
        with tempfile.TemporaryDirectory() as d:
            KD.ACC = os.path.join(d, "accounts.json")
            json.dump({"pairs": [["IS", "매출액", "ifrs-full_Revenue", 9], ["BS", "자산총계", "ifrs-full_Assets", 3]]}, open(KD.ACC, "w", encoding="utf-8"))
            assert KD.save_accounts(seen) == 3
            got = {tuple(p[:3]): p[3] for p in json.load(open(KD.ACC, encoding="utf-8"))["pairs"]}
            assert got[("IS", "매출액", "ifrs-full_Revenue")] == 9 and got[("BS", "자산총계", "ifrs-full_Assets")] == 3
    finally:
        KD.ACC = keep


def test_kr_deadline():
    """정해 둔 시간이 지나면 요청을 보내기 전에 멈춰요 (한도 초과와 같은 길로 저장까지 가요)"""
    keep = (KA.DEADLINE_MIN, KA.T0)
    try:
        KA.DEADLINE_MIN, KA.T0 = 0, 0
        assert not KA.out_of_time(10 ** 9)                 # 0 이면 제한 없음
        KA.DEADLINE_MIN, KA.T0 = 10, 1000
        assert not KA.out_of_time(1000 + 9 * 60) and KA.out_of_time(1000 + 10 * 60)
        KA.T0 = -10 ** 9
        try:
            KA.api("company.json", corp_code="0")
            raise AssertionError("멈추지 않았어요")
        except KA.Quota as e:
            assert str(e) == "time"
    finally:
        KA.DEADLINE_MIN, KA.T0 = keep


def test_kr_capex_sign():
    """설비투자를 마이너스로 적은 회사도 크기로 받아요"""
    rows = [{"sj_div": "CF", "account_id": "ifrs-full_PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities",
             "account_nm": "유형자산의 취득", "thstrm_amount": "-1,000", "thstrm_add_amount": "-3,000"}]
    assert KD.parse_report(rows)["capex"] == (1000, 3000)


def test_kr_detail_plan():
    """매일 조금씩: 새 분기 → 처음 받기 → 거슬러 받기 순서, 다시 보는 간격"""
    import datetime as dt
    d = dt.date
    assert KD.due_quarter(d(2026, 12, 5)) == "2026Q3"
    assert KD.due_quarter(d(2026, 11, 14)) == "2026Q2"
    assert KD.due_quarter(d(2027, 4, 1)) == "2026Q4"
    assert KD.due_quarter(d(2027, 2, 1)) == "2026Q3"
    today = d(2026, 12, 5)
    todo = [("000001", "c1", "가"), ("000002", "c2", "나"), ("000003", "c3", "다"), ("000004", "c4", "라"), ("000005", "c5", "마")]
    co = {"000001": {"q": [["2025Q1"], ["2026Q2"]]},     # 3분기가 나올 때가 지났는데 아직 → 새 분기
          "000003": {"q": [["2023Q1"], ["2026Q3"]]},     # 최신 → 거슬러 받기 2022
          "000004": {"q": [["2021Q1"], ["2026Q3"]]}}     # 다 받음 → 할 일 없음
    state = {"000005": {"chk": "2026-12-01", "none": True}}   # 공시가 없던 회사, 한 달 안 지남 → 건너뜀
    p = KD.plan(todo, co, state, today)
    assert [(k, c, y) for k, c, _, _, y in p] == [(1, "000001", [2026]), (2, "000002", [2025, 2026]), (3, "000003", [2022])]
    state["000001"] = {"chk": "2026-12-03"}                   # 이틀 전에 봤으면 새 분기는 기다리고, 거슬러 받기만 해요
    assert [(k, c, y) for k, c, _, _, y in KD.plan(todo, co, state, today)] == [(2, "000002", [2025, 2026]), (3, "000001", [2024]), (3, "000003", [2022])]
    assert KD.shard_of("005930").endswith("detail-00.json") and KD.shard_of("373220").endswith("detail-37.json")


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn()
            print("통과:", name)
