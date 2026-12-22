#!/usr/bin/env python3
"""새 화면에만 있는 미국 회사의 분기 실적 · 재무 항목을, 이미 받아 둔 SEC 재무제표 묶음(data-sec 가지)에서 만들어요 (2026-12-22).

- 읽는 것: sec/companies.json · sec/fin.jsonl.gz (scripts/sec_fs.py 가 만든 것. SEC 공개 자료)
- 쓰는 것: data/quarterly_us.json · data/fundamentals_us.json (build_aleph.py 가 quarterly.json 에 없는 회사만 여기서 채움)
- 계산은 fetch_quarterly.py · fetch_fundamentals.py 와 같은 함수를 그대로 써요. 숫자를 만들지 않아요.
- 묶음에 없는 외국 회사(에어버스 등)는 data/quarterly_hand.json 에 회사 발표 자료 숫자와 주소를 적어 둬요.

    python3 scripts/sec_to_aleph.py <sec 폴더>
"""
import datetime
import gzip
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import fetch_fundamentals as FF  # noqa: E402
import fetch_quarterly as FQ  # noqa: E402


def start_of(end, quarters):
    """분기 수로 시작일 구하기. 묶음의 날짜는 달의 마지막 날로 맞춰져 있어요."""
    m = end.year * 12 + end.month - quarters * 3
    return datetime.date(m // 12, m % 12 + 1, 1)


def facts_of(filings):
    facts = {"us-gaap": {}, "ifrs-full": {}}
    for f in filings:
        # 연간 값을 '한 분기'로 잘못 적은 10-K 가 있어요 (L3해리스). 같은 값이 연간으로도 있으면 그 공시의 그 날짜는 모두 연간으로 봐요
        year = {(x[1], x[2], x[5]) for x in f["v"] if x[3] == 4}
        wrong = {x[2] for x in f["v"] if x[3] == 1 and (x[1], x[2], x[5]) in year and f["form"] in ("10-K", "20-F") and x[5]}
        for _st, tag, d, nq, unit, val in f["v"]:
            if nq == 1 and d in wrong:
                nq = 4
            end = datetime.date(int(d[:4]), int(d[4:6]), int(d[6:]))
            x = {"end": end.isoformat(), "val": val, "filed": f["period"] + f["adsh"][11:13]}
            if nq:
                x["start"] = start_of(end, nq).isoformat()
            for tax in facts:
                facts[tax].setdefault(tag, {"units": {}})["units"].setdefault(unit, []).append(x)
    return {"facts": facts}


# 앞뒤와 크게 달라도 맞는 값 (2020년 여행 급감, 전기차 첫 출고). 실제로 급하게 변한 분기예요
KEEP = {("BKNG", "2020Q4"), ("BKNG", "2021Q4"), ("DAL", "2020Q4"), ("VLO", "2020Q4"), ("LCID", "2021Q4"), ("LCID", "2022Q4"), ("LCID", "2025Q4"), ("RIVN", "2024Q4")}


NOTE = {"HON": "2026년 2분기까지는 2026년 6월 29일에 떼어 낸 항공 사업이 들어 있는 숫자예요."}


def drop_broken(t, rows):
    """연간에서 세 분기를 뺀 값인데 앞뒤 분기와 크게 어긋나면 비워요. 사업을 떼어 내 연간만 새 기준으로 고쳐 쓴 회사(옥시덴탈 · J&J 등)에서 생겨요."""
    out = []
    for i, r in enumerate(rows):
        near = sorted(x[1] for x in rows[max(0, i - 3):i] + rows[i + 1:i + 4] if x[1])
        mid = near[len(near) // 2] if near else None
        # 앞뒤 분기로도, 다른 해의 같은 철로도 어긋나야 비워요 (세금 신고처럼 철을 타는 회사를 지키려고요)
        same = [x[1] for x in rows if x[0] in ("%dQ%s" % (int(r[0][:4]) - 1, r[0][5]), "%dQ%s" % (int(r[0][:4]) + 1, r[0][5])) and x[1]]
        off = r[1] is not None and mid and not .7 < r[1] / mid < 1.45 and not any(.75 < r[1] / v < 1.35 for v in same)
        # 옥시덴탈처럼 해마다 같은 까닭으로 어긋나면 같은 철끼리도 닮아 보여서, 아주 크게 어긋나면 그것만으로 비워요
        if r[-1] and off or (r[-1] and r[1] is not None and mid and not .45 < r[1] / mid < 2.2):
            if (t, r[0]) in KEEP:
                out.append(r)
                continue
            print("  계산값이 안 맞아 비움", r[0], r[1])
            r = [r[0], None, None, None, 0]
        out.append(r)
    return out


def main():
    src = sys.argv[1]
    have = set(json.load(open(os.path.join(ROOT, "data", "quarterly.json"), encoding="utf-8"))["co"])
    co = json.load(open(os.path.join(ROOT, "data", "companies_aleph.json"), encoding="utf-8"))["co"]
    want = {x["cik"]: x["ticker"] for x in json.load(open(os.path.join(src, "companies.json"), encoding="utf-8"))["co"]
            if x["ticker"] in co and x["ticker"] not in have}
    box = {}
    with gzip.open(os.path.join(src, "fin.jsonl.gz"), "rt", encoding="utf-8") as f:
        for line in f:
            if int(line[8:line.index(",")]) in want:
                r = json.loads(line)
                box.setdefault(r["cik"], []).append(r)
    q, fu = {}, {}
    for cik, t in sorted(want.items(), key=lambda x: x[1]):
        doc = facts_of(box.get(cik, []))
        rows, cur = FQ.build(doc)
        rows = drop_broken(t, rows)
        if rows and any(r[1] is not None for r in rows[-6:]):
            q[t] = {"cik": cik, "name": co[t].get("ko", t), "cur": cur, "q": rows}
            if t in NOTE:
                q[t]["note"] = NOTE[t]
        rows2, cur2 = FF.build(doc)
        if rows2 and t in q:
            fu[t] = {"cik": cik, "cur": cur2, "q": rows2}
        print("%-6s %s" % (t, "%d분기 %s~%s" % (len(rows), rows[0][0], rows[-1][0]) if t in q else "분기 숫자 없음"))
    asof = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    s = "SEC Financial Statement Data Sets (sec.gov/dera)"
    for name, body in (("quarterly_us.json", {"about": "새 화면에만 있는 미국 회사의 분기 실적. 꼴은 quarterly.json 과 같아요.", "asof": asof, "src": s, "co": q}),
                       ("fundamentals_us.json", {"about": "새 화면에만 있는 미국 회사의 재무 항목. 꼴은 fundamentals.json 과 같아요.", "asof": asof, "src": s, "cols": FF.COLS, "co": fu})):
        with open(os.path.join(ROOT, "data", name), "w", encoding="utf-8") as f:
            json.dump(body, f, ensure_ascii=False, separators=(",", ":"))
            f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
