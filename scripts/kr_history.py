#!/usr/bin/env python3
"""정한 한국 회사의 지난 사업·반기·분기보고서 원문을 기간마다 모아요 (OpenDART 공개 자료). 분기마다 사업별 숫자를 잇는 데 써요. AI 를 쓰지 않고 앱에도 싣지 않아요.
대상: data/kr_history_codes.txt. 결과: $KR_OUT/<종목코드>.json.gz  {"2026.09": [접수번호, 보고서 이름, 글]}. 이미 받은 접수번호는 건너뛰어요. 키는 DART_API_KEY 에서만 읽고 찍지 않아요."""
import concurrent.futures as cf, datetime, gzip, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_quarterly_kr import KEY, call, corp_codes  # noqa: E402
from kr_filings import body  # noqa: E402

OUT, SINCE = os.environ.get("KR_OUT", "/tmp/out/history-kr"), "2023.03"


def main():
    if not KEY:
        print("DART_API_KEY 가 없어요."); return 1
    os.makedirs(OUT, exist_ok=True)
    codes = open(os.path.join(os.path.dirname(__file__), "..", "data", "kr_history_codes.txt")).read().split()
    corp, old, todo = corp_codes(), {}, []
    for c in codes:
        p = os.path.join(OUT, c + ".json.gz")
        old[c] = json.load(gzip.open(p)) if os.path.exists(p) else {}
        doc = json.loads(call("list.json", corp_code=corp[c][0], bgn_de="20230401", end_de=datetime.date.today().strftime("%Y%m%d"), pblntf_ty="A", last_reprt_at="Y", page_count="100"))
        for r in doc.get("list") or []:
            m = re.search(r"(사업|반기|분기)보고서.*\((\d{4}\.\d{2})\)", r["report_nm"])
            if m and m[2] >= SINCE and old[c].get(m[2], [""])[0] != r["rcept_no"]:
                todo.append((c, m[2], r["rcept_no"], r["report_nm"].strip()))
    n = {}

    def one(t):
        try:
            old[t[0]][t[1]] = [t[2], t[3], body(t[2], True)]; return "받음"
        except Exception as e:                           # 주소에 키가 들어 있을 수 있어서 종류만 적어요
            return "실패 " + type(e).__name__
    with cf.ThreadPoolExecutor(3) as ex:
        for how in ex.map(one, todo):
            n[how] = n.get(how, 0) + 1
    for c, d in old.items():
        with gzip.open(os.path.join(OUT, c + ".json.gz"), "wt") as f:
            json.dump(dict(sorted(d.items())), f, ensure_ascii=False)
        print(c, len(d), " ".join(sorted(d)))
    print(n)
    return 0


if __name__ == "__main__":
    sys.exit(main())
