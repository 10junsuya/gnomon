#!/usr/bin/env python3
"""한국 상장사 전체의 분기 주요 숫자를 금융감독원 전자공시(OpenDART)에서 받아와요.

- 대상: OpenDART 회사 목록에서 종목코드가 있는 회사 가운데, 최근 2년 안에 보고서 숫자가 있는 곳
        (기업인수목적회사는 빼요)
- 출처: OpenDART "다중회사 주요계정" (한 번에 100곳씩). 회사 소개는 "기업개황".
- 결과: data/kr/index.json      회사 목록 (이름·시장·업종코드·결산월)
        data/kr/q-<업종 앞 두 자리>.json   업종별 분기 숫자
- 키: GitHub 비밀값 DART_API_KEY. 키는 화면이나 기록에 찍지 않아요.
- 앱 화면은 아직 이 파일들을 쓰지 않아요.

읽는 법
  q-*.json 의 co[종목코드] = [[분기, 매출, 영업이익, 순이익, 자산총계, 부채총계, 자본총계, 계산값표시], ...]  단위는 원
  1~3분기 매출·이익은 보고서에 적힌 석 달 숫자, 4분기는 "연간 − 3분기까지 누적"(계산값표시 1).
  자산·부채·자본은 그 분기 마지막 날 값이에요.
  분기 이름은 회사의 사업연도 기준이에요. 결산월(index 의 fy)이 12가 아닌 회사는 달력 분기와 어긋나요.
  값이 null이면 공시 데이터에 없는 거예요. 지어내지 않아요.

처음 돌릴 때는 KR_FIRST_YEAR(기본 2015)부터 다 받고, 그다음부터는 올해와 작년만 다시 받아요.
"""
import datetime
import glob
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_quarterly_kr import KEY, PAUSE, REPORTS, ROWS, call, corp_codes, num  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, "data", "kr")
INDEX = os.path.join(DIR, "index.json")
FIRST_YEAR = int(os.environ.get("KR_FIRST_YEAR", "2015"))
LIMIT = int(os.environ.get("KR_LIMIT", "0"))          # 시험용: 앞에서 N곳만
MAX_META = int(os.environ.get("KR_MAX_META", "4000"))  # 한 번에 받을 기업개황 수
BS = {"assets": ("자산총계",), "liab": ("부채총계",), "eq": ("자본총계",)}
COLS = ["rev", "op", "ni", "assets", "liab", "eq"]
MARKET = {"Y": "유가증권", "K": "코스닥", "N": "코넥스", "E": "기타"}
SKIP_NAMES = ("기업인수목적", "스팩")


class Quota(Exception):
    """하루 요청 한도를 넘었거나 정해 둔 시간이 다 됐어요. 이번에는 더 받지 않고, 받은 데까지 저장해요."""


# 이 시간(분)이 지나면 그만 받고 받은 데까지 저장해요. 0 이면 시간 제한이 없어요.
# 자동 작업의 제한 시간에 걸려 통째로 끊기면 받은 것도 저장되지 않아서, 그 전에 스스로 멈추려고 둬요.
DEADLINE_MIN = float(os.environ.get("KR_DEADLINE_MIN", "0"))
T0 = time.time()


def out_of_time(now=None):
    return DEADLINE_MIN > 0 and ((now or time.time()) - T0) / 60 >= DEADLINE_MIN


def api(path, **params):
    if out_of_time():
        raise Quota("time")
    time.sleep(PAUSE)
    doc = json.loads(call(path, **params))
    st = doc.get("status")
    if st == "020":
        raise Quota("limit")
    if st == "013":
        return None
    if st != "000":
        raise RuntimeError("OpenDART 응답 %s: %s" % (st, doc.get("message")))
    return doc


def pick(rows, names):
    """연결(CFS) 먼저, 없으면 개별(OFS). (당기 값, 누적 값, 재무제표 구분)"""
    for fs in ("CFS", "OFS"):
        for r in rows:
            if r.get("fs_div") != fs:
                continue
            name = (r.get("account_nm") or "").replace(" ", "")
            if any(name.startswith(n) for n in names):
                return num(r.get("thstrm_amount")), num(r.get("thstrm_add_amount")), fs
    return None, None, None


def parse_report(rows):
    """한 회사·한 보고서의 행들 → {항목: (당기, 누적)}, 재무제표 구분"""
    out, fs_used = {}, None
    for key, names in list(ROWS.items()) + list(BS.items()):
        a, c, fs = pick(rows, names)
        out[key] = (a, c)
        fs_used = fs_used or fs
    return out, fs_used


def quarters_of_year(year, got):
    """got = {분기 번호: {항목: (당기, 누적)}} → {분기 이름: [매출, 영업이익, 순이익, 자산, 부채, 자본, 계산값표시]}"""
    q = {}
    for n in (1, 2, 3):
        if n in got:
            vals = [got[n][k][0] for k in COLS]
            if any(v is not None for v in vals):
                q["%dQ%d" % (year, n)] = vals + [0]
    if 4 in got:
        vals = []
        for k in ("rev", "op", "ni"):
            annual = got[4][k][0]
            cum9 = got.get(3, {}).get(k, (None, None))[1]
            if cum9 is None and all(n in got and got[n][k][0] is not None for n in (1, 2, 3)):
                cum9 = sum(got[n][k][0] for n in (1, 2, 3))  # 누적이 없으면 세 분기를 더해요
            vals.append(annual - cum9 if annual is not None and cum9 is not None else None)
        vals += [got[4][k][0] for k in ("assets", "liab", "eq")]
        if any(v is not None for v in vals):
            q["%dQ4" % year] = vals + [1 if any(v is not None for v in vals[:3]) else 0]
    return q


def load_old():
    try:
        index = json.load(open(INDEX, encoding="utf-8"))
    except Exception:
        index = {"co": {}}
    data = {}
    for path in glob.glob(os.path.join(DIR, "q-*.json")):
        try:
            for code, rows in json.load(open(path, encoding="utf-8")).get("co", {}).items():
                data[code] = {r[0]: r[1:] for r in rows}
        except Exception:
            pass
    return index, data


def main():
    if not KEY:
        print("DART_API_KEY 가 없어요. GitHub 비밀값을 확인해 주세요.")
        return 1
    os.makedirs(DIR, exist_ok=True)
    old_index, data = load_old()
    meta = dict(old_index.get("co", {}))
    try:
        table = corp_codes()   # 종목코드 → (고유번호, 이름)
    except Exception as e:
        print("회사 고유번호 목록을 못 받았어요: %s" % e)
        return 1
    todo = sorted((corp, code, name) for code, (corp, name) in table.items()
                  if not any(s in name for s in SKIP_NAMES))
    if LIMIT:
        todo = todo[:LIMIT]
    by_corp = {corp: (code, name) for corp, code, name in todo}
    this_year = datetime.date.today().year
    full = not old_index.get("full")   # 아직 한 번도 끝까지 받지 못했으면 전체 기간
    done_years = set(old_index.get("done_years", []))   # 지난번에 빠짐없이 받은 해 (올해·작년은 늘 다시 받아요)
    if "done_years" not in old_index:   # 이 기록이 생기기 전에 받은 해: 네 분기 모두 1,000곳 넘게 있으면 받은 것으로 봐요
        cnt = {}
        for q in data.values():
            for label in q:
                cnt[label] = cnt.get(label, 0) + 1
        done_years = {y for y in range(FIRST_YEAR, this_year - 1) if all(cnt.get("%dQ%d" % (y, k), 0) >= 1000 for k in (1, 2, 3, 4))}
    years = [y for y in range(FIRST_YEAR if full else this_year - 1, this_year + 1)
             if y >= this_year - 1 or y not in done_years]
    print("종목코드가 있는 회사 %d곳 · %d~%d년 %s" % (len(todo), years[0], years[-1], "(처음: 전체 기간)" if full else "(최근 2년만 새로)"))

    # 회사 소개(시장·업종·결산월)를 숫자보다 먼저 받아요. 아직 없는 회사만이고, 시간이 모자라도 업종은 채워지게요
    need = [code for _, code, _ in todo if code not in meta or not meta[code].get("k")]
    if need:
        print("회사 소개를 새로 받을 곳 %d곳" % len(need))
    try:
        for code in need[:MAX_META]:
            doc = api("company.json", corp_code=table[code][0])
            if not doc:
                continue
            meta[code] = {"n": (doc.get("stock_name") or table[code][1]).strip(), "m": MARKET.get(doc.get("corp_cls"), "기타"),
                          "k": (doc.get("induty_code") or "").strip(), "fy": (doc.get("acc_mt") or "").strip()}
    except Quota:
        print("회사 소개를 받다가 멈췄어요(한도 또는 시간). 받은 데까지 저장해요.")
        full = False
        years = []

    corps = [c for c, _, _ in todo]
    stopped, calls, fs_of, errors = False, 0, {}, 0
    try:
        for year in reversed(years):   # 최근 연도부터. 한도에 걸려도 최근 숫자는 남아요
            got = {}  # {고유번호: {분기 번호: {...}}}
            for rcode, n in REPORTS:
                for i in range(0, len(corps), 100):
                    try:
                        doc = api("fnlttMultiAcnt.json", corp_code=",".join(corps[i:i + 100]), bsns_year=str(year), reprt_code=rcode)
                    except RuntimeError as e:   # 한 묶음이 실패해도 나머지는 계속 받아요
                        errors += 1
                        print("  ! %d년 %s 묶음 %d: %s" % (year, rcode, i // 100, e))
                        if errors > 40:
                            raise
                        continue
                    calls += 1
                    if not doc:
                        continue
                    per = {}
                    for r in doc.get("list") or []:
                        per.setdefault(r.get("corp_code"), []).append(r)
                    for corp, rows in per.items():
                        if corp not in by_corp:
                            continue
                        parsed, fs = parse_report(rows)
                        got.setdefault(corp, {})[n] = parsed
                        if fs:
                            fs_of.setdefault(corp, fs)   # 가장 최근 보고서의 구분이 남아요
            n_co = 0
            for corp, g in got.items():
                q = quarters_of_year(year, g)
                if q:
                    n_co += 1
                    data.setdefault(by_corp[corp][0], {}).update(q)
            print("  %d년: 숫자 있는 회사 %d곳 (지금까지 요청 %d번)" % (year, n_co, calls))
            if not errors:
                done_years.add(year)
    except Quota:
        stopped = True
        print("하루 요청 한도에 걸렸어요. 받은 데까지만 저장하고, 다음에 이어서 받아요.")
    except RuntimeError as e:
        print("실패가 너무 많아서 저장하지 않아요: %s" % e)
        return 1
    if errors:
        stopped = True   # 빠진 묶음이 있으면 "끝까지 받음"으로 적지 않아요

    # 최근 2년 안에 숫자가 있는 회사만 남겨요 (상장폐지된 곳은 빠져요)
    recent = "%dQ1" % (this_year - 2)
    keep = {code: q for code, q in data.items() if q and max(q) >= recent and code in table}
    if LIMIT == 0 and len(keep) < 500 and not stopped:
        print("남은 회사가 %d곳뿐이라 이상해요. 저장하지 않아요." % len(keep))
        return 1

    for code in keep:
        m = meta.setdefault(code, {"n": table[code][1], "m": "", "k": "", "fy": ""})
        corp = table[code][0]
        if corp in fs_of:
            m["f"] = "연결" if fs_of[corp] == "CFS" else "개별"
        m["q"] = max(keep[code])   # 가장 최근 분기
    meta = {c: meta[c] for c in sorted(keep)}

    groups = {}
    for code in sorted(keep):
        g = (meta[code].get("k") or "")[:2] or "00"
        groups.setdefault(g, {})[code] = [[k] + keep[code][k] for k in sorted(keep[code])]
    about_q = ("한국 상장사 분기 숫자 (업종코드 앞 두 자리별). co[종목코드] = [[분기, 매출, 영업이익, 순이익, 자산총계, 부채총계, 자본총계, 계산값표시], ...]. "
               "단위 원. 4분기 매출·이익은 연간에서 3분기까지 누적을 뺀 값(계산값표시 1). 분기 이름은 회사 사업연도 기준.")
    wrote = set()
    for g, co in groups.items():
        path = os.path.join(DIR, "q-%s.json" % g)
        wrote.add(path)
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"about": about_q, "cols": COLS, "co": co}, f, ensure_ascii=False, separators=(",", ":"))
            f.write("\n")
    for path in glob.glob(os.path.join(DIR, "q-*.json")):
        if path not in wrote:
            os.remove(path)

    changed = meta != old_index.get("co") or bool(full and not stopped)
    index = {
        "about": "한국 상장사 목록. co[종목코드] = {n 이름, m 시장, k 업종코드(한국표준산업분류), fy 결산월, f 연결/개별, q 가장 최근 분기}. "
                 "분기 숫자는 q-<업종코드 앞 두 자리>.json 에 있어요 (업종코드가 없으면 q-00.json).",
        "asof": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ") if changed or not old_index.get("asof") else old_index["asof"],
        "src": "금융감독원 전자공시 OpenDART 다중회사 주요계정 · 기업개황",
        "full": bool(old_index.get("full") or (full and not stopped)),
        "done_years": sorted(done_years),
        "from": FIRST_YEAR,
        "co": meta,
    }
    with open(INDEX, "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    n_q = sum(len(q) for q in keep.values())
    by_m = {}
    for m in meta.values():
        by_m[m.get("m") or "모름"] = by_m.get(m.get("m") or "모름", 0) + 1
    print("\n저장: 회사 %d곳 · 분기 %d개 · 업종 파일 %d개 · 요청 %d번" % (len(keep), n_q, len(groups), calls))
    print("시장별: " + ", ".join("%s %d곳" % kv for kv in sorted(by_m.items())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
