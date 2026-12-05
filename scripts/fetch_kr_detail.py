#!/usr/bin/env python3
"""한국 회사의 자세한 분기 재무 항목(원가·판관비·현금흐름·재무상태표)을 금융감독원 전자공시(OpenDART)에서 받아와요.

- 대상: data/kr_companies.json 의 list + data/kr/ 에서 매출이 큰 순서로 KR_DETAIL_TOP 곳 (기본 150)
- 출처: OpenDART "단일회사 전체 재무제표". 한 회사·한 보고서마다 한 번씩 불러야 해서 전체 상장사에는 쓰지 않아요.
- 결과: data/kr/detail.json, data/kr/accounts.json (회사들이 실제로 쓴 계정 이름과 표준 계정 ID 의 짝)
- 키: GitHub 비밀값 DART_API_KEY. 키는 화면이나 기록에 찍지 않아요.
- 앱 화면은 아직 이 파일을 쓰지 않아요.

읽는 법
  cols = 항목 이름 순서. co[종목코드].q = [[분기, 항목 값들..., 계산값표시], ...]  단위는 원
  흐름 항목(매출·원가·비용·이익)은 석 달 값. 1~3분기는 보고서에 적힌 값, 4분기는 "연간 − 3분기까지 누적"이에요.
  현금흐름은 보고서에 연초부터 누적으로만 적혀 있어서, 누적에서 앞 누적을 빼서 석 달 값을 구해요.
  잔액 항목(자산·부채·자본 등)은 그 분기 마지막 날 값이에요.
  계산값표시는 숫자 하나예요. n번째 항목(0부터)이 계산값이면 2의 n제곱이 더해져 있어요.
  연결 재무제표가 있으면 연결, 없으면 개별 숫자를 써요(fs 에 적어요). 값이 null이면 공시 데이터에 없는 거예요.

처음 받는 회사는 KR_DETAIL_FIRST_YEAR(기본 2021)부터, 이미 받은 회사는 올해와 작년만 다시 받아요.
"""
import datetime
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_quarterly_kr import KEY, REPORTS, SRC, corp_codes, num  # noqa: E402
import fetch_kr_all as A  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(A.DIR, "detail.json")
ACC = os.path.join(A.DIR, "accounts.json")
FIRST_YEAR = int(os.environ.get("KR_DETAIL_FIRST_YEAR", "2021"))
TOP = int(os.environ.get("KR_DETAIL_TOP", "150"))
MAX_CALLS = int(os.environ.get("KR_DETAIL_MAX_CALLS", "9000"))

# (열 이름, 한글 이름, 종류, 표준 계정 ID 들, 계정 이름이 이렇게 시작하면 인정)
#   종류: is = 손익(석 달 값 + 누적), cf = 현금흐름(누적만), bs = 재무상태표(분기 말 잔액)
ITEMS = [
    ("rev", "매출", "is", ("ifrs-full_Revenue",), ("매출액", "수익(매출액)", "영업수익")),
    ("cogs", "매출원가", "is", ("ifrs-full_CostOfSales",), ("매출원가",)),
    ("gp", "매출총이익", "is", ("ifrs-full_GrossProfit",), ("매출총이익",)),
    ("sga", "판매비와관리비", "is", ("dart_TotalSellingGeneralAdministrativeExpenses",), ("판매비와관리비",)),
    ("op", "영업이익", "is", ("dart_OperatingIncomeLoss",), ("영업이익",)),
    ("ni", "순이익", "is", ("ifrs-full_ProfitLoss",), ("당기순이익", "분기순이익", "반기순이익")),
    ("cfo", "영업활동 현금흐름", "cf", ("ifrs-full_CashFlowsFromUsedInOperatingActivities",), ("영업활동현금흐름", "영업활동으로인한현금흐름")),
    ("capex", "유형자산 취득", "cf", ("ifrs-full_PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities",), ("유형자산의취득",)),
    ("assets", "자산총계", "bs", ("ifrs-full_Assets",), ("자산총계",)),
    ("ca", "유동자산", "bs", ("ifrs-full_CurrentAssets",), ("유동자산",)),
    ("cash", "현금및현금성자산", "bs", ("ifrs-full_CashAndCashEquivalents",), ("현금및현금성자산",)),
    ("ar", "매출채권", "bs", ("ifrs-full_TradeAndOtherCurrentReceivables", "dart_ShortTermTradeReceivable"), ("매출채권",)),
    ("inv", "재고자산", "bs", ("ifrs-full_Inventories",), ("재고자산",)),
    ("ppe", "유형자산", "bs", ("ifrs-full_PropertyPlantAndEquipment",), ("유형자산",)),
    ("liab", "부채총계", "bs", ("ifrs-full_Liabilities",), ("부채총계",)),
    ("cl", "유동부채", "bs", ("ifrs-full_CurrentLiabilities",), ("유동부채",)),
    ("eq", "자본총계", "bs", ("ifrs-full_Equity",), ("자본총계",)),
]
COLS = [x[0] for x in ITEMS]
NAMES = {x[0]: x[1] for x in ITEMS}
SJ = {"is": ("IS", "CIS"), "cf": ("CF",), "bs": ("BS",)}


ABS_KEYS = ("capex",)


def parse_report(rows):
    """한 보고서의 행들 → {항목: (당기 값, 누적 값)}. 표준 계정 ID 로 먼저 찾고, 없으면 계정 이름으로 찾아요."""
    out = {}
    for key, _, kind, ids, names in ITEMS:
        hit = None
        for sj in SJ[kind]:
            mine = [r for r in rows if r.get("sj_div") == sj]
            hit = next((r for r in mine if r.get("account_id") in ids), None)
            if not hit:
                hit = next((r for r in mine if any((r.get("account_nm") or "").replace(" ", "").startswith(n) for n in names)), None)
            if hit:
                break
        out[key] = (num(hit.get("thstrm_amount")), num(hit.get("thstrm_add_amount"))) if hit else (None, None)
        if key in ABS_KEYS:   # 나간 돈을 마이너스로 적는 회사가 있어서 크기만 써요
            out[key] = tuple(abs(v) if v is not None else None for v in out[key])
    return out


def note_accounts(rows, code, seen):
    """보고서에 적힌 (재무제표 종류, 계정 이름, 표준 계정 ID) 를 모아요. seen = {(종류, 이름, ID): 그렇게 적은 회사들}
    회사마다 같은 항목을 다른 이름으로 적어서, 이 짝이 계정 이름을 알아보는 데 쓰는 재료예요. 숫자는 담지 않아요."""
    for r in rows:
        sj, nm, aid = r.get("sj_div"), " ".join((r.get("account_nm") or "").split()), (r.get("account_id") or "").strip()
        if sj in ("BS", "IS", "CIS", "CF") and nm and len(nm) <= 60:
            seen.setdefault((sj, nm, aid), set()).add(code)


def save_accounts(seen):
    """이번에 본 짝을 예전 파일과 합쳐서 저장해요. 회사 수는 둘 중 큰 쪽을 써요 (이미 받은 회사는 최근 두 해만 다시 보니까)."""
    count = {k: len(v) for k, v in seen.items()}
    try:
        for sj, nm, aid, n in json.load(open(ACC, encoding="utf-8")).get("pairs", []):
            count[(sj, nm, aid)] = max(count.get((sj, nm, aid), 0), n)
    except Exception:
        pass
    pairs = sorted(([sj, nm, aid, n] for (sj, nm, aid), n in count.items()), key=lambda p: (p[0], -p[3], p[1], p[2]))
    out = {"about": "한국 회사들이 재무제표에 실제로 적은 계정 이름과 표준 계정 ID 의 짝. pairs = [재무제표 종류, 계정 이름, 표준 계정 ID, 그렇게 적은 회사 수]. "
                    "종류: BS 재무상태표, IS 손익계산서, CIS 포괄손익계산서, CF 현금흐름표. ID 가 '-표준계정코드 미사용-' 이면 회사가 표준 코드를 안 붙인 항목이에요.",
           "src": "금융감독원 전자공시 OpenDART 단일회사 전체 재무제표", "pairs": pairs}
    with open(ACC, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    return len(pairs)


def quarters_of_year(year, got):
    """got = {분기 번호: {항목: (당기, 누적)}} → {분기 이름: [값들..., 계산값표시]}"""
    cum = {}   # 흐름 항목의 연초부터 누적 {항목: {분기 번호: 값}}
    for key, _, kind, _, _ in ITEMS:
        if kind == "bs":
            continue
        c = {}
        for n in sorted(got):
            a, add = got[n][key]
            if kind == "cf":
                c[n] = add if add is not None else a      # 현금흐름표의 당기 값은 연초부터 누적이에요
            elif n in (1, 4):
                c[n] = a                                  # 1분기와 사업보고서는 당기 값이 곧 누적
            elif add is not None:
                c[n] = add
            elif a is not None and c.get(n - 1) is not None:
                c[n] = c[n - 1] + a                       # 누적이 안 적혀 있으면 앞 누적에 석 달 값을 더해요
        cum[key] = c
    q = {}
    for n in sorted(got):
        vals, mask = [], 0
        for i, (key, _, kind, _, _) in enumerate(ITEMS):
            a, _add = got[n][key]
            if kind == "bs":
                vals.append(a)
                continue
            c = cum[key]
            if kind == "is" and n in (1, 2, 3) and a is not None:
                vals.append(a)                            # 손익계산서 1~3분기는 석 달 값이 적혀 있어요
            elif n == 1:
                vals.append(c.get(1))
            elif c.get(n) is not None and c.get(n - 1) is not None:
                vals.append(c[n] - c[n - 1])
                mask |= 1 << i
            else:
                vals.append(None)
        if any(v is not None for v in vals):
            q["%dQ%d" % (year, n)] = vals + [mask]
    return q


def targets(table):
    """받을 회사 [(종목코드, 고유번호, 이름)]: 직접 고른 목록 먼저, 그다음 매출 큰 순서"""
    out, seen = [], set()
    for item in json.load(open(SRC, encoding="utf-8"))["list"]:
        hit = table.get(item["code"])
        if hit and item["name"].replace(" ", "") in hit[1].replace(" ", "") and item["code"] not in seen:
            out.append((item["code"], hit[0], hit[1]))
            seen.add(item["code"])
    size = []
    for path in glob.glob(os.path.join(A.DIR, "q-*.json")):
        try:
            for code, rows in json.load(open(path, encoding="utf-8")).get("co", {}).items():
                last4 = [r[1] for r in rows[-4:] if r[1] is not None]
                if len(last4) == 4:
                    size.append((sum(last4), code))
        except Exception:
            pass
    for _, code in sorted(size, reverse=True)[:TOP]:
        if code not in seen and code in table:
            out.append((code, table[code][0], table[code][1]))
            seen.add(code)
    return out


def main():
    if not KEY:
        print("DART_API_KEY 가 없어요. GitHub 비밀값을 확인해 주세요.")
        return 1
    os.makedirs(A.DIR, exist_ok=True)
    try:
        old = json.load(open(OUT, encoding="utf-8"))
    except Exception:
        old = {"co": {}}
    if old.get("cols") not in (None, COLS):   # 항목 구성이 바뀌었으면 처음부터 다시 받아요
        old = {"co": {}}
    try:
        table = corp_codes()
    except Exception as e:
        print("회사 고유번호 목록을 못 받았어요: %s" % e)
        return 1
    todo = targets(table)
    this_year = datetime.date.today().year
    co = dict(old.get("co", {}))
    ci = [COLS.index(k) + 1 for k in ABS_KEYS if k in COLS]
    for v in co.values():   # 예전에 받은 값도 부호를 맞춰요
        for r in v.get("q", []):
            for i in ci:
                if isinstance(r[i], (int, float)):
                    r[i] = abs(r[i])
    calls, stopped, fresh, miss = 0, False, 0, {}
    seen = {}
    print("받을 회사 %d곳 (처음 받는 회사는 %d년부터)" % (len(todo), FIRST_YEAR))
    for code, corp, name in todo:
        if stopped or calls >= MAX_CALLS:
            stopped = True
            break
        have = {r[0]: r[1:] for r in co.get(code, {}).get("q", [])}
        fs = {"연결": "CFS", "개별": "OFS"}.get(co.get(code, {}).get("fs"))
        years = range(this_year - 1 if have else FIRST_YEAR, this_year + 1)
        try:
            for year in years:
                got = {}
                for rcode, n in REPORTS:
                    doc = None
                    for div in ([fs] if fs else ["CFS", "OFS"]):
                        doc = A.api("fnlttSinglAcntAll.json", corp_code=corp, bsns_year=str(year), reprt_code=rcode, fs_div=div)
                        calls += 1
                        if doc:
                            fs = div   # 한 번 정해지면 그 회사는 계속 같은 구분으로 받아요
                            break
                    if doc:
                        got[n] = parse_report(doc.get("list") or [])
                        note_accounts(doc.get("list") or [], code, seen)
                have.update(quarters_of_year(year, got))
        except A.Quota:
            stopped = True
            print("하루 요청 한도에 걸렸어요. 받은 데까지만 저장하고, 다음에 이어서 받아요.")
        except RuntimeError as e:
            miss[code] = "%s: %s" % (name, e)
            continue
        if have:
            co[code] = {"name": name, "fs": "연결" if fs == "CFS" else "개별" if fs == "OFS" else "", "q": [[k] + have[k] for k in sorted(have)]}
            fresh += 1
    want = {c for c, _, _ in todo}
    co = {c: co[c] for c in sorted(co) if c in want}
    changed = co != old.get("co")
    out = {
        "about": "한국 회사 자세한 분기 재무 항목. q = [분기, cols 순서대로 값들, 계산값표시]. 단위 원. "
                 "흐름 항목은 석 달 값, 잔액 항목은 분기 말 값. 계산값표시는 n번째 항목이 계산값이면 2의 n제곱을 더한 수. 분기 이름은 회사 사업연도 기준.",
        "asof": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ") if changed or not old.get("asof") else old["asof"],
        "src": "금융감독원 전자공시 OpenDART 단일회사 전체 재무제표",
        "cols": COLS,
        "names": NAMES,
        "flow": [x[0] for x in ITEMS if x[2] != "bs"],
        "co": co,
        "miss": miss,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    if seen:
        print("계정 이름 짝 %d개 저장 (data/kr/accounts.json)" % save_accounts(seen))
    print("\n저장: 회사 %d곳 (이번에 받은 곳 %d곳) · 요청 %d번%s" % (len(co), fresh, calls, " · 남은 회사는 다음에 이어서 받아요" if stopped else ""))
    for i, key in enumerate(COLS):
        n = sum(1 for v in co.values() if any(r[1 + i] is not None for r in v["q"][-4:]))
        print("  %-7s %-12s 최근 1년에 값 있는 회사 %d곳" % (key, NAMES[key], n))
    for c, why in miss.items():
        print("  - %s %s" % (c, why))
    return 0


if __name__ == "__main__":
    sys.exit(main())
