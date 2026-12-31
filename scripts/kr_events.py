#!/usr/bin/env python3
"""한국 상장사에 생긴 일(공시)을 모아요 (OpenDART 공개 자료). AI 를 쓰지 않아요.

1단계 목록: 주요사항보고(B) · 거래소공시(I) · 정기공시(A) 를 한 달씩 통째로.  $KR_OUT/list/<유형>-<연월>.json.gz
        한 줄 = [종목코드, 접수일, 접수번호, 보고서 이름, 비고]
2단계 내용: 주요사항보고가 있던 회사만 종류별로 (전환사채 금액, 소송 상대와 금액 등).  $KR_OUT/detail/<주소>.json.gz
이미 받은 달과 회사는 건너뛰고, 정해 둔 요청 수나 시간이 되면 저장하고 멈춰요. 키는 DART_API_KEY 에서만 읽고 찍지 않아요."""
import calendar, concurrent.futures as cf, datetime, gzip, json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_quarterly_kr import KEY, call, corp_codes  # noqa: E402

OUT = os.environ.get("KR_OUT", "/tmp/out/events-kr")
MAX = int(os.environ.get("KR_CALLS", "9000"))
LIMIT = float(os.environ.get("KR_MINUTES", "150")) * 60
FROM = int(os.environ.get("KR_FROM", "2021"))
T0, N = time.time(), 0
# 보고서 이름에 든 말 → (주소, 우리말 이름). 긴 말을 먼저 봐요
KINDS = [
    ("유무상증자", "pifricDecsn", "유무상증자"), ("유상증자", "piicDecsn", "유상증자"), ("무상증자", "fricDecsn", "무상증자"), ("감자", "crDecsn", "감자"),
    ("자기전환사채만기전취득", "", "자기 전환사채 되사들임"), ("자기전환사채매도", "", "자기 전환사채 되팖"), ("전환사채매수선택권", "", "전환사채 살 권리"), ("전환사채", "cvbdIsDecsn", "전환사채"), ("신주인수권부사채", "bdwtIsDecsn", "신주인수권부사채"), ("교환사채", "exbdIsDecsn", "교환사채"),
    ("상각형조건부자본증권", "wdCocobdIsDecsn", "상각형 조건부자본증권"),
    ("소송", "lwstLg", "소송"), ("영업정지", "bsnSp", "영업정지"), ("부도", "dfOcr", "부도"), ("회생절차", "ctrcvsBgrq", "회생절차"), ("해산", "dsRsOcr", "해산"),
    ("채권은행등의관리절차개시", "bnkMngtPcbg", "채권은행 관리 시작"), ("채권은행등의관리절차중단", "bnkMngtPcsp", "채권은행 관리 끝"),
    ("분할합병", "cmpDvmgDecsn", "분할합병"), ("합병", "cmpMgDecsn", "합병"), ("분할", "cmpDvDecsn", "분할"), ("주식교환", "stkExtrDecsn", "주식교환·이전"),
    ("신탁계약체결", "tsstkAqTrctrCnsDecsn", "자사주 신탁 체결"), ("신탁계약해지", "tsstkAqTrctrCcDecsn", "자사주 신탁 해지"),
    ("자기주식취득", "tsstkAqDecsn", "자사주 사들임"), ("자기주식처분", "tsstkDpDecsn", "자사주 처분"),
    ("영업양수", "bsnInhDecsn", "영업 양수"), ("영업양도", "bsnTrfDecsn", "영업 양도"), ("유형자산양수", "tgastInhDecsn", "유형자산 양수"), ("유형자산양도", "tgastTrfDecsn", "유형자산 양도"),
    ("타법인주식및출자증권양수", "otcprStkInvscrInhDecsn", "다른 회사 주식 양수"), ("타법인주식및출자증권양도", "otcprStkInvscrTrfDecsn", "다른 회사 주식 양도"),
]


class Stop(Exception):
    pass


def kind(name):
    s = re.sub(r"\s", "", name)
    for w, path, ko in KINDS:
        if w in s:
            return path, ko
    return "", ""


def get(path, **p):
    global N
    if N >= MAX:
        raise Stop("정해 둔 요청 수")
    if time.time() - T0 > LIMIT:
        raise Stop("정해 둔 시간")
    N += 1
    time.sleep(0.08)
    d = json.loads(call(path, **p))
    st = d.get("status")
    if st == "000":
        return d
    if st == "013":
        return None      # 조회된 자료 없음
    if st == "020":
        raise Stop("하루 요청 한도")
    raise RuntimeError("%s 상태 %s" % (path, st))


def save(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with gzip.open(path + ".tmp", "wt", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    os.replace(path + ".tmp", path)


def load(path, empty):
    return json.load(gzip.open(path, "rt", encoding="utf-8")) if os.path.exists(path) else empty


def lists(today):
    months = [(y, m) for y in range(today.year, FROM - 1, -1) for m in range(12, 0, -1) if (y, m) <= (today.year, today.month)]
    for ty in "BIA":
        for y, m in months:
            path = f"{OUT}/list/{ty}-{y}{m:02d}.json.gz"
            end = datetime.date(y, m, calendar.monthrange(y, m)[1])
            if os.path.exists(path) and (today - end).days > 7:
                continue
            rows, seen = [], set()
            for cls in "YK":
                page, last = 1, 1
                while page <= last:
                    d = get("list.json", bgn_de=f"{y}{m:02d}01", end_de=end.strftime("%Y%m%d"), pblntf_ty=ty, corp_cls=cls, page_no=page, page_count=100)
                    if not d:
                        break
                    last = int(d["total_page"])
                    for r in d["list"]:
                        if r["rcept_no"] not in seen:
                            seen.add(r["rcept_no"])
                            rows.append([r["stock_code"], r["rcept_dt"], r["rcept_no"], r["report_nm"].strip(), r.get("rm", "")])
                    page += 1
            save(path, rows)
        print("목록", ty, "끝 · 요청", N)


def details(today):
    import glob
    need = {}
    for p in glob.glob(f"{OUT}/list/B-*.json.gz"):
        for code, day, no, name, _ in load(p, []):
            path, _ko = kind(name)
            if path and code:
                need.setdefault(path, {}).setdefault(code, set()).add(no)
    corps = corp_codes()
    err = {}
    for path in sorted(need, key=lambda k: len(need[k])):
        file = f"{OUT}/detail/{path}.json.gz"
        have = load(file, {})
        try:
            jobs = []
            for code, nos in sorted(need[path].items()):
                newest = max(nos)
                if code in have and have[code]["to"] >= newest and have[code].get("from", 9999) <= FROM:
                    continue
                c = corps.get(code)
                c = c[0] if isinstance(c, (list, tuple)) else c
                if c:
                    jobs.append((code, newest, c))

            def one(j):
                try:
                    return j, get(path + ".json", corp_code=j[2], bgn_de=f"{FROM}0101", end_de=today.strftime("%Y%m%d")), None
                except RuntimeError as e:
                    return j, None, str(e)
            with cf.ThreadPoolExecutor(4) as ex:
                for i in range(0, len(jobs), 40):
                    for (code, newest, _c), d, bad in ex.map(one, jobs[i:i + 40]):
                        if bad:
                            err[bad] = err.get(bad, 0) + 1
                            continue
                        have[code] = {"to": newest, "from": FROM, "list": [{k: v for k, v in r.items() if k not in ("corp_code", "corp_name", "corp_cls") and v not in ("-", "")} for r in (d or {}).get("list", [])]}
        finally:
            save(file, have)
        print("내용", path, len(have), "곳 · 요청", N)
    if err:
        print("못 받은 것", err)


def main():
    if "--selftest" in sys.argv:
        assert kind("주요사항보고서(전환사채권발행결정)")[0] == "cvbdIsDecsn"
        assert kind("[기재정정]주요사항보고서(회사분할합병결정)")[0] == "cmpDvmgDecsn"
        assert kind("주요사항보고서(유무상증자결정)")[0] == "pifricDecsn"
        assert kind("주요사항보고서(타법인주식및출자증권양수결정)")[1] == "다른 회사 주식 양수"
        assert kind("주요사항보고서(자기전환사채매도결정)") == ("", "자기 전환사채 되팖")
        assert kind("주요사항보고서(소송등의제기)")[0] == "lwstLg"
        print("자체 시험 통과")
        return
    if not KEY:
        sys.exit("DART_API_KEY 가 없어요.")
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date()
    try:
        lists(today)
        details(today)
        print("모두 끝")
    except RuntimeError as e:
        print("중간에 막혔어요. 받은 데까지 저장해요:", e, "· 요청", N)
    except Stop as e:
        print("여기까지 저장하고 멈춰요:", e, "· 요청", N)


if __name__ == "__main__":
    main()
