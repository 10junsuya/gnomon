#!/usr/bin/env python3
"""한국 회사의 자세한 분기 재무 항목(원가·판관비·현금흐름·재무상태표)을 금융감독원 전자공시(OpenDART)에서 받아와요.

- 대상: KR_DETAIL_ALL=1 이면 한국 상장사 전체(data/kr/index.json). 아니면 data/kr_companies.json 의 list + 매출 상위 KR_DETAIL_TOP 곳.
- 출처: OpenDART "단일회사 전체 재무제표". 한 회사·한 해마다 보고서 네 번을 불러야 해서, 매일 조금씩 나눠 받아요.
- 결과: data/kr/detail-<종목코드 앞 두 자리>.json (회사가 많아 나눠 담아요), data/kr/detail-state.json (언제 확인했는지),
        data/kr/accounts.json (회사들이 실제로 쓴 계정 이름과 표준 계정 ID 의 짝)
- 키: GitHub 비밀값 DART_API_KEY. 키는 화면이나 기록에 찍지 않아요.

한 번 돌 때 하는 순서 (요청 수 KR_DETAIL_MAX_CALLS, 시간 KR_DEADLINE_MIN 안에서)
  1) 새 분기 보고서가 나올 때가 지났는데 아직 못 받은 회사: 그 분기까지 받아요 (같은 회사는 6일에 한 번만 다시 봐요)
  2) 아직 한 번도 못 받은 회사: 작년과 올해를 받아요
  3) 이미 받은 회사: KR_DETAIL_FIRST_YEAR(기본 2021)까지 한 해씩 거슬러 받아요

읽는 법
  cols = 항목 이름 순서. co[종목코드].q = [[분기, 항목 값들..., 계산값표시], ...]  단위는 원
  흐름 항목(매출·원가·비용·이익)은 석 달 값. 1~3분기는 보고서에 적힌 값, 4분기는 "연간 − 3분기까지 누적"이에요.
  현금흐름은 보고서에 연초부터 누적으로만 적혀 있어서, 누적에서 앞 누적을 빼서 석 달 값을 구해요.
  잔액 항목(자산·부채·자본 등)은 그 분기 마지막 날 값이에요.
  계산값표시는 숫자 하나예요. n번째 항목(0부터)이 계산값이면 2의 n제곱이 더해져 있어요.
  연결 재무제표가 있으면 연결, 없으면 개별 숫자를 써요(fs 에 적어요). 값이 null이면 공시 데이터에 없는 거예요.
"""
import datetime
import glob
import json
import os
import re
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
ALL = os.environ.get("KR_DETAIL_ALL", "") == "1"
STATE = os.path.join(A.DIR, "detail-state.json")
RECHECK_DAYS = 6      # 새 분기를 기다리는 회사는 이만큼 지나야 다시 봐요
EMPTY_DAYS = 30       # 공시가 하나도 없던 회사는 이만큼 지나야 다시 봐요

# (열 이름, 한글 이름, 종류, 표준 계정 ID 들, 계정 이름이 이렇게 시작하면 인정)
#   종류: is = 손익(석 달 값 + 누적), cf = 현금흐름(누적만), bs = 재무상태표(분기 말 잔액)
ITEMS = [
    ("rev", "매출", "is", ("ifrs-full_Revenue",), ("매출액", "수익(매출액)", "영업수익")),
    ("cogs", "매출원가", "is", ("ifrs-full_CostOfSales",), ("매출원가",)),
    ("gp", "매출총이익", "is", ("ifrs-full_GrossProfit",), ("매출총이익",)),
    ("sga", "판매비와관리비", "is", ("dart_TotalSellingGeneralAdministrativeExpenses",), ("판매비와관리비",)),
    ("op", "영업이익", "is", ("dart_OperatingIncomeLoss",), ("영업이익",)),
    ("ni", "순이익", "is", ("ifrs-full_ProfitLoss",), ("당기순이익", "분기순이익", "반기순이익", "당기순손익", "분기순손익", "반기순손익", "당기순손실", "분기순손실", "반기순손실")),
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


LEAD = re.compile(r"^[\(\[]?(?:[IVXLivxl]+|[\u2160-\u217f]+|\d+|[가-하])[\)\].]+")   # 'XI. 당기순손실', '(3) ...' 의 앞 번호


def plain(name):
    """계정 이름에서 빈칸, 앞 번호, '연결' 을 떼요"""
    n = LEAD.sub("", (name or "").replace(" ", ""))
    return n[2:] if n.startswith("연결") else n.replace("기연결순", "기순", 1)


def parse_report(rows):
    """한 보고서의 행들 → {항목: (당기 값, 누적 값)}. 표준 계정 ID 로 먼저 찾고, 없으면 계정 이름으로 찾아요."""
    out = {}
    for key, _, kind, ids, names in ITEMS:
        hit = None
        for sj in SJ[kind]:
            mine = [r for r in rows if r.get("sj_div") == sj]
            hit = next((r for r in mine if r.get("account_id") in ids), None)
            if not hit:
                hit = next((r for r in mine if any(plain(r.get("account_nm")).startswith(n) for n in names)), None)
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
    for _, code in sorted(size, reverse=True)[:(len(size) if ALL else TOP)]:
        if code not in seen and code in table:
            out.append((code, table[code][0], table[code][1]))
            seen.add(code)
    if ALL:   # 매출 숫자가 없는 상장사도 뒤에 붙여요
        try:
            for code in sorted(json.load(open(A.INDEX, encoding="utf-8")).get("co", {})):
                if code not in seen and code in table:
                    out.append((code, table[code][0], table[code][1]))
                    seen.add(code)
        except Exception:
            pass
    return out


def due_quarter(today):
    """보고서 제출 기한이 지난 가장 최근 분기 (12월 결산 기준): 1분기 5/15, 반기 8/14, 3분기 11/14, 사업보고서 3/31"""
    y = today.year
    marks = [(datetime.date(y, 3, 31), "%dQ4" % (y - 1)), (datetime.date(y, 5, 15), "%dQ1" % y),
             (datetime.date(y, 8, 14), "%dQ2" % y), (datetime.date(y, 11, 14), "%dQ3" % y)]
    due = "%dQ3" % (y - 1)
    for d, label in marks:
        if today > d:
            due = label
    return due


def picked_codes():
    """회사 페이지에 있는 한국 회사 (data/kr_companies.json)"""
    try:
        return {x["code"] for x in json.load(open(SRC, encoding="utf-8"))["list"]}
    except Exception:
        return set()


def plan(todo, co, state, today):
    """[(순서, 종목코드, 고유번호, 이름, [받을 해])] — 1 새 분기, 2 처음, 3 거슬러 받기"""
    due = due_quarter(today)
    picked = picked_codes()   # 회사 페이지가 있는 곳: 보고서 번호가 없으면 최근 세 해를 다시 받아 채워요
    fresh = lambda code, days: (today - datetime.date.fromisoformat(state.get(code, {}).get("chk", "2000-01-01"))).days < days
    out = []
    for code, corp, name in todo:
        q = [r[0] for r in co.get(code, {}).get("q", [])]
        if not q:
            if not fresh(code, EMPTY_DAYS if state.get(code, {}).get("none") else 0):
                out.append((2, code, corp, name, [today.year - 1, today.year]))
            continue
        newest, oldest = max(q), min(q)
        if newest < due and not fresh(code, RECHECK_DAYS):
            out.append((1, code, corp, name, list(range(int(newest[:4]), int(due[:4]) + 1))))
        elif int(oldest[:4]) > FIRST_YEAR:
            out.append((3, code, corp, name, [int(oldest[:4]) - 1]))
        elif code in picked and not co[code].get("r"):
            out.append((3, code, corp, name, [today.year - 2, today.year - 1, today.year]))
    return sorted(out, key=lambda x: x[0])


def load_detail():
    """나눠 담은 파일과 예전 한 파일(detail.json)을 모두 읽어요"""
    co, cols = {}, None
    for path in sorted(glob.glob(os.path.join(A.DIR, "detail*.json"))):
        if path.endswith("detail-state.json"):
            continue
        try:
            d = json.load(open(path, encoding="utf-8"))
        except Exception:
            continue
        if d.get("cols") not in (None, COLS):   # 항목 구성이 바뀐 파일은 버려요
            continue
        co.update(d.get("co", {}))
    return co


def shard_of(code):
    return os.path.join(A.DIR, "detail-%s.json" % code[:2])


def main():
    if not KEY:
        print("DART_API_KEY 가 없어요. GitHub 비밀값을 확인해 주세요.")
        return 1
    os.makedirs(A.DIR, exist_ok=True)
    co = load_detail()
    before = json.dumps(co, sort_keys=True)
    try:
        state = json.load(open(STATE, encoding="utf-8"))
    except Exception:
        state = {}
    try:
        table = corp_codes()
    except Exception as e:
        print("회사 고유번호 목록을 못 받았어요: %s" % e)
        return 1
    todo = targets(table)
    today = datetime.date.today()
    ci = [COLS.index(k) + 1 for k in ABS_KEYS if k in COLS]
    for v in co.values():   # 예전에 받은 값도 부호를 맞춰요
        for r in v.get("q", []):
            for i in ci:
                if isinstance(r[i], (int, float)):
                    r[i] = abs(r[i])
    work = plan(todo, co, state, today)
    kinds = {1: 0, 2: 0, 3: 0}
    for w in work:
        kinds[w[0]] += 1
    print("대상 %d곳 · 할 일: 새 분기 %d곳, 처음 받기 %d곳, 거슬러 받기 %d곳 (한 번에 요청 %d번까지)" % (len(todo), kinds[1], kinds[2], kinds[3], MAX_CALLS))
    calls, stopped, done, miss = 0, False, {1: 0, 2: 0, 3: 0}, {}
    why = ""   # 멈춘 까닭: limit 하루 한도 · time 시간 · calls 정해 둔 요청 수
    seen = {}
    for kind, code, corp, name, years in work:
        if calls + 4 * len(years) > MAX_CALLS:
            stopped, why = True, "calls"
            break
        have = {r[0]: r[1:] for r in co.get(code, {}).get("q", [])}
        nos = dict(co.get(code, {}).get("r", {}))   # 분기 → 보고서 접수번호. 숫자에서 전자공시 원문으로 바로 가는 데 써요
        fs = {"연결": "CFS", "개별": "OFS"}.get(co.get(code, {}).get("fs"))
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
                        no = ((doc.get("list") or [{}])[0].get("rcept_no") or "").strip()
                        if no:
                            nos["%dQ%d" % (year, n)] = no
                        note_accounts(doc.get("list") or [], code, seen)
                have.update(quarters_of_year(year, got))
        except A.Quota as e:
            stopped, why = True, (str(e) or "limit")
            print("%s 받은 데까지만 저장하고, 다음에 이어서 받아요." % ("하루 요청 한도에 걸렸어요." if why == "limit" else "정해 둔 시간이 다 됐어요."))
            break
        except RuntimeError as e:
            miss[code] = "%s: %s" % (name, e)
            continue
        state[code] = {"chk": today.isoformat()}
        if have:
            co[code] = {"name": name, "fs": "연결" if fs == "CFS" else "개별" if fs == "OFS" else "", "q": [[k] + have[k] for k in sorted(have)], **({"r": {k: nos[k] for k in sorted(nos)}} if nos else {})}
        else:
            state[code]["none"] = True   # 공시가 없던 회사 (금융회사·새 상장 등). 한 달 뒤에 다시 봐요
        done[kind] += 1
    want = {c for c, _, _ in todo}
    co = {c: co[c] for c in sorted(co) if c in want}
    changed = json.dumps(co, sort_keys=True) != before
    stamp = datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ")
    about = ("한국 회사 자세한 분기 재무 항목. q = [분기, cols 순서대로 값들, 계산값표시]. 단위 원. "
             "흐름 항목은 석 달 값, 잔액 항목은 분기 말 값. 계산값표시는 n번째 항목이 계산값이면 2의 n제곱을 더한 수. 분기 이름은 회사 사업연도 기준. "
             "회사가 많아 종목코드 앞 두 자리로 파일을 나눠 담아요.")
    shards = {}
    for c, v in co.items():
        shards.setdefault(shard_of(c), {})[c] = v
    for path, part in shards.items():
        try:
            old_part = json.load(open(path, encoding="utf-8"))
        except Exception:
            old_part = {}
        if old_part.get("co") == part and old_part.get("cols") == COLS:
            continue   # 바뀐 게 없는 파일은 그대로 둬요
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"about": about, "asof": stamp, "src": "금융감독원 전자공시 OpenDART 단일회사 전체 재무제표",
                       "cols": COLS, "names": NAMES, "flow": [x[0] for x in ITEMS if x[2] != "bs"], "co": part},
                      f, ensure_ascii=False, separators=(",", ":"))
            f.write("\n")
    for path in glob.glob(os.path.join(A.DIR, "detail*.json")):
        if path != STATE and path not in shards:
            os.remove(path)   # 예전 한 파일(detail.json)이나 빈 묶음은 지워요
    with open(STATE, "w", encoding="utf-8") as f:
        json.dump({c: state[c] for c in sorted(state)}, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    if seen:
        print("계정 이름 짝 %d개 저장 (data/kr/accounts.json)" % save_accounts(seen))
    print("\n저장: 회사 %d곳 · 이번에 새 분기 %d곳, 처음 받기 %d곳, 거슬러 받기 %d곳 · 요청 %d번%s%s" % (
        len(co), done[1], done[2], done[3], calls, " · 남은 건 다음에 이어서 받아요" if stopped else "", "" if changed else " · 바뀐 숫자 없음"))
    for c, m in miss.items():
        print("  - %s %s" % (c, m))
    # 자동 작업이 다음 번을 바로 이어서 돌릴지 정하는 표시: more 이어서 · limit 내일 · done 다 받음
    left = len(work) - sum(done.values())
    status = "done" if not stopped and left <= 0 else ("limit" if why == "limit" else "more")
    with open(os.environ.get("KR_DETAIL_STATUS", os.devnull), "w") as f:
        f.write(status)
    print("다음: %s (남은 할 일 %d곳)" % ({"done": "다 받았어요", "limit": "내일 이어서", "more": "바로 이어서"}[status], max(left, 0)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
