#!/usr/bin/env python3
"""증권신고서(지분증권) 가운데 금융감독원 요구로 고친 것의 "정정 전 / 정정 후" 글을 받아요 (OpenDART 공개 자료, 2026-12-31).
두뇌가 "이 글에서 무엇을 더 물어야 하나"를 배우는 교재. AI 를 쓰지 않아요.
- 목록: 발행공시 C001 가운데 이름에 "정정"이 든 것 모두. 결과 OUT/list.json (건수 포함)
- 글: OUT/YYYY.jsonl.gz — {no, corp, code, date, name, text}. text 는 문서 머리의 정정 부분(본문이 시작되기 앞까지).
- 키는 DART_API_KEY 에서만 읽고 찍지 않아요. 하루 한도(020)에 닿으면 저장하고 멈춰요."""
import collections, concurrent.futures as cf, datetime, gzip, json, os, re, shutil, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kr_filings import KEY, body, call  # noqa: E402
OUT, PREV, MAX, FROM = os.environ.get("KR_OUT", "/tmp/out/corrections"), os.environ.get("KR_PREV", "/tmp/prev"), int(os.environ.get("KR_CALLS", "4000")), int(os.environ.get("KR_FROM", "2016"))


def part(t):
    """정정 부분만: 정정표가 끝나고 신고서 본문 표지가 다시 나오는 곳까지"""
    a = re.search(r"정\s*정\s*신\s*고|정정대상 공시서류", t)
    if not a:
        return ""
    s = t[a.start():]; e = [m.start() for m in re.finditer(r"(?m)^\W*증\s*권\s*신\s*고\s*서\W*(\(\s*지\s*분\s*증\s*권\s*\))?\W*$", s) if m.start() > 300]
    return s[:e[0]] if e else s[:400000]


def main():
    if not KEY:
        print("DART_API_KEY 가 없어요."); return 1
    os.makedirs(OUT, exist_ok=True); rows = {}; a = datetime.date(FROM, 1, 1); today = datetime.date.today(); every = 0
    while a <= today:
        b = min(a + datetime.timedelta(days=88), today); p = 1
        while True:
            d = json.loads(call("list.json", bgn_de=a.strftime("%Y%m%d"), end_de=b.strftime("%Y%m%d"), pblntf_detail_ty="C001", last_reprt_at="N", page_no=str(p), page_count="100"))
            if d.get("status") == "020":
                print("하루 한도"); return 1
            for r in d.get("list") or []:
                every += 1
                if "정정" in r["report_nm"]: rows[r["rcept_no"]] = r
            if p >= int(d.get("total_page") or 1): break
            p += 1
        a = b + datetime.timedelta(days=1)
    done = set()
    for f in sorted(os.listdir(PREV)) if os.path.isdir(PREV) else []:
        if f.endswith(".jsonl.gz"):
            shutil.copy(os.path.join(PREV, f), OUT); done |= {json.loads(l)["no"] for l in gzip.open(os.path.join(PREV, f), "rt", encoding="utf-8")}
    left = sorted((n for n in rows if n not in done), reverse=True)
    print("증권신고서(지분) 모두", every, "고친 것", len(rows), "회사", len({r["corp_code"] for r in rows.values()}), "해마다", sorted(collections.Counter(n[:4] for n in rows).items()), "남은 것", len(left), flush=True)
    F = {}; how = collections.Counter(); full = []

    def one(n):
        if full: return n, None, "한도라서 안 부름"
        try: return n, part(body(n, True)), "받음"
        except OverflowError: full.append(1); return n, None, "하루 한도"
        except Exception as e: return n, None, "실패 " + type(e).__name__
    with cf.ThreadPoolExecutor(3) as ex:
        for n, t, h in ex.map(one, left[:MAX]):
            how[h] += 1
            if t is None: continue
            r = rows[n]; y = n[:4]
            asked = bool(re.search(r"\|\s*(예|여|Y)\s*\||정정\s*(요구|명령)에\s*(따른|의한)|금융감독원의\s*정정\s*요구", t)); how["요구로 고침"] += asked; how["정정 부분 없음"] += not t
            if y not in F: F[y] = gzip.open(os.path.join(OUT, y + ".jsonl.gz"), "at", encoding="utf-8")
            F[y].write(json.dumps({"no": n, "corp": r["corp_name"], "code": r.get("stock_code", "").strip(), "date": r["rcept_dt"], "name": r["report_nm"].strip(), "asked": asked, "text": t}, ensure_ascii=False) + "\n")
            if how["받음"] in (10, 100) or how["받음"] % 500 == 0: print(dict(how), flush=True)
    for f in F.values(): f.close()
    json.dump({"증권신고서": every, "고친 것": len(rows), "받은 것": len(done) + how["받음"], "이번": dict(how)}, open(os.path.join(OUT, "state.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print(dict(how)); return 0


if __name__ == "__main__":
    sys.exit(main())
