#!/usr/bin/env python3
"""회사별 분기 실적(매출·영업이익·순이익)을 미국 증권거래위원회(SEC) 공시 데이터에서 받아와요.

- 대상: data/companies.json 의 co 에 있는 모든 종목
- 출처: SEC XBRL "company facts" (무료, 키 없음). 회사가 공시에 적어 낸 숫자 그대로예요.
- 결과: data/quarterly.json (앱 화면은 아직 이 파일을 쓰지 않아요)

읽는 법
  co[종목].q = [[분기, 매출, 영업이익, 순이익, 계산값표시], ...]  오래된 분기부터
  분기는 "2024Q3"처럼 달력 분기예요. 회계연도가 달력과 다른 회사는 가장 가까운 달력 분기에 맞춰요.
  계산값표시가 1이면 그 분기는 회사가 석 달 값을 따로 적지 않아서 계산한 값이에요.
    (누적에서 앞 누적을 빼거나, 연간에서 나머지 세 분기를 뺀 값. 대개 회계연도 마지막 분기예요.)
  12주·16주짜리 분기를 쓰는 회사는 두 분기가 같은 달력 분기에 떨어질 수 있어요. 그러면 뒤의 것을 다음 분기 이름으로 밀어요.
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
        ("us-gaap", "RevenuesNetOfInterestExpense"),  # 은행 · 카드 회사가 쓰는 매출. Revenues 에는 일부만 적는 곳이 있어요 (아멕스)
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


def is_quarter(n):
    """석 달짜리 기간인지. 12주(84일)·16주(112일)·17주(119일)짜리 분기를 쓰는 회사도 있어서 넉넉히 봐요."""
    return 77 <= n <= 120


def quarter_periods(facts, names, drop_negative=False, cur=None):
    """한 항목의 분기 값 {(시작, 끝): (값, 계산값여부)} 와 통화를 돌려줘요.

    공시에 적힌 실제 시작일·종료일로 가려요. 회계연도가 달력과 다른 회사도 맞게 다루려고 날짜를 직접 봐요.
    1) 석 달짜리로 적힌 값은 그대로 써요.
    2) 같은 날 시작한 누적 값(6개월·9개월·1년)이 있으면 앞 누적을 빼서 석 달 값을 구해요.
    3) 그래도 빈 분기는 "연간 − 나머지 세 분기"로 채워요.
    """
    box = {}  # {(시작, 끝): (값, 제출일)}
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
            if not x.get("start") or not x.get("end") or x.get("val") is None:
                continue
            s, e = day(x["start"]), day(x["end"])
            if not 77 <= (e - s).days <= 380:
                continue
            filed = x.get("filed") or ""
            if (s, e) not in mine or filed > mine[(s, e)][1]:  # 같은 기간이면 가장 최근에 낸 숫자
                mine[(s, e)] = (x["val"], filed)
        for k, v in mine.items():  # 앞 이름에서 이미 찾은 기간은 그대로 둬요
            box.setdefault(k, v)

    out = {k: (v, 0) for k, (v, _) in box.items() if is_quarter((k[1] - k[0]).days)}
    direct = {k: v[0] for k, v in out.items()}
    ends = {k[1] for k in direct}

    by_start = {}
    for (s, e), (v, _) in box.items():
        by_start.setdefault(s, []).append((e, v))
    for s, items in by_start.items():
        items.sort()
        for (e0, v0), (e1, v1) in zip(items, items[1:]):
            gs = e0 + DAY
            if not is_quarter((e1 - gs).days) or e1 in ends:
                continue
            val = v1 - v0
            if drop_negative and val < 0:  # 매출·비용이 음수로 나오면 숫자가 서로 안 맞는 것. 비워 둬요.
                continue
            out[(gs, e1)] = (val, 1)
            ends.add(e1)

    week = 7 * DAY
    for (s, e), (total, _) in sorted(box.items()):
        if not 350 <= (e - s).days <= 380:
            continue
        inside = sorted(k for k in direct if k[0] >= s - week and k[1] <= e + week)
        if len(inside) != 3:
            continue
        # 세 분기가 덮지 않는 가장 긴 빈 구간이 빠진 분기예요 (대개 회계연도 마지막 분기)
        edges = [s] + [d for k in inside for d in k] + [e]
        gaps = [(edges[i + 1] - edges[i], edges[i], edges[i + 1]) for i in range(0, 8, 2)]
        n, gs, ge = max(gaps)
        if not 70 <= n.days <= 125 or any(abs((ge - x).days) <= 10 for x in ends):
            continue
        part = sum(direct[k] for k in inside)
        total = right_unit(total, part)
        if total is None:
            continue
        val = total - part
        if drop_negative and val < 0:
            continue
        out[(gs, ge)] = (val, 1)
        ends.add(ge)
    return out, cur


def right_unit(total, part):
    """연간 숫자가 천 · 백만 단위로 잘못 적힌 공시를 바로잡아요 (아리스타, 페덱스, 블랙스카이, 에너지퓨얼스).

    세 분기 합(part)의 백 분의 일도 안 되는데 천이나 백만을 곱하면 크기가 맞으면 그렇게 봐요.
    천 단위로 딱 떨어지는 값은 본문에 어림해 적은 숫자라 쓰지 않아요 (루브릭).
    """
    if not total or abs(part) < 1e7 or abs(total) > abs(part) * 0.01:
        return total
    for k in (1e6, 1e3):
        if abs(total * k) <= abs(part) * 5:
            if abs(total) % 1000 == 0:
                return None if total * part > 0 and abs(part) * 0.9 < abs(total * k) < abs(part) * 1.8 else total
            v = total * k
            # 손실인데 부호 없이 적은 곳: 크기가 세 분기 합과 비슷하고 부호만 반대면 뒤집어요
            return -v if v > 0 > part and v < abs(part) * 1.8 and v > abs(part) * 0.9 else v
    return total


def next_label(lab):
    y, q = int(lab[:4]), int(lab[5])
    return "%dQ%d" % (y + 1, 1) if q == 4 else "%dQ%d" % (y, q + 1)


def end_labels(periods):
    """분기 끝나는 날 → 분기 이름. periods 는 (시작, 끝) 들.

    기간의 한가운데가 든 달력 분기를 이름으로 써요. 12주·16주 분기를 쓰는 회사는 두 분기가 같은 달력 분기에
    떨어질 수 있는데, 그러면 뒤의 것을 다음 분기로 밀어서 한 회계연도의 네 분기가 서로 다른 이름을 갖게 해요.
    """
    out, last_lab, last_end = {}, None, None
    for s, e in sorted(set(periods), key=lambda k: (k[1], k[0])):
        if last_end is not None and (e - last_end).days < 60:  # 사실상 같은 분기 (날짜가 며칠 다르게 적힌 것)
            out[e] = last_lab
            continue
        lab = label(s, e)
        if last_lab is not None and lab <= last_lab:
            lab = next_label(last_lab)
        out[e] = lab
        last_lab, last_end = lab, e
    return out


def by_label(periods, labels):
    """{(시작, 끝): (값, 계산값여부)} → {분기 이름: (값, 계산값여부)}. 같은 분기에 둘이면 공시에 적힌 값이 먼저예요."""
    out = {}
    for (s, e) in sorted(periods, key=lambda k: (periods[k][1], k[1])):
        lab = labels.get(e)
        if lab:
            out.setdefault(lab, periods[(s, e)])
    return out


# 전체 매출을 다른 이름으로 적고 Revenues 에는 부문 매출만 적는 회사 (SEC 회사 번호)
REV_FIRST = {1002047: "RevenueFromContractWithCustomerExcludingAssessedTax"}  # 넷앱: 하이브리드 클라우드 부문만 Revenues 로 적어요


def rev_names(facts_doc):
    first = REV_FIRST.get(int(facts_doc.get("cik") or 0))
    return ([("us-gaap", first)] if first else []) + CONCEPTS["rev"]


def build(facts_doc):
    facts = facts_doc.get("facts") or {}
    per, cur = {}, None
    for key in ("rev", "op", "ni"):
        per[key], c = quarter_periods(facts, rev_names(facts_doc) if key == "rev" else CONCEPTS[key], drop_negative=(key == "rev"), cur=cur)
        cur = cur or c
    labels = end_labels([k for v in per.values() for k in v])
    cols = {key: by_label(per[key], labels) for key in per}
    quarters = sorted(set().union(*[set(v) for v in cols.values()]))
    rows = []
    for k in quarters:
        vals = [cols[key].get(k) for key in ("rev", "op", "ni")]
        calc = 1 if any(v and v[1] for v in vals) else 0
        if calc and vals[0] is None and vals[1] and vals[1][1]:  # 매출을 못 뺀 분기의 영업이익은 다른 항목이 섞인 값일 때가 많아요 (컴포트시스템즈 2025Q4)
            vals[1] = None
        rows.append([k] + [v[0] if v else None for v in vals] + [calc])
    while rows and rows[0][1] is None:  # 매출 없이 순이익만 있는 아주 옛 분기는 잘라요
        rows.pop(0)
    return rows, cur


# 기호가 다른 회사로 넘어간 곳: 우리 기호 → 회사 번호 (SATS 는 2026년 10월부터 스트라이브 우선주, 에코스타는 ECHO)
MOVED = {"SATS": (1415404, "EchoStar CORP")}


def cik_for(sym, table):
    if sym in MOVED:
        return MOVED[sym]
    for s in (sym, sym[:-1] + "-" + sym[-1] if len(sym) > 2 else sym, sym.replace(".", "-")):
        if s in table:
            return table[s]
    return None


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
        "about": "분기 실적. q = [분기, 매출, 영업이익, 순이익, 계산값표시]. 달력 분기 기준, 통화는 cur. 계산값표시 1 = 누적이나 연간에서 다른 분기를 빼서 구한 값.",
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
