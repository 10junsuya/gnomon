#!/usr/bin/env python3
"""증권신고서(지분증권) 가운데 금융감독원 요구로 고친 것의 "정정 전 / 정정 후" 글을 받아요 (OpenDART 공개 자료, 2026-12-31).
두뇌가 "이 글에서 무엇을 더 물어야 하나"를 배우는 교재. AI 를 쓰지 않아요.
- 목록: 발행공시 C001 가운데 이름에 "정정"이 든 것 모두. 결과 OUT/list.json (건수 포함)
- 글: OUT/YYYY.jsonl.gz — {no, corp, code, date, name, asked, items}. items 는 고친 항목마다 {항목, 요구, 사유, 앞, 더함}: 앞 = 고치기 전 글(3,500자까지), 더함 = 새로 쓰거나 바꾼 줄만(5,000자까지).
  통째로 두면 700MB 를 넘어서 달라진 줄만 남겨요.
- 키는 DART_API_KEY 에서만 읽고 찍지 않아요. 하루 한도(020)에 닿으면 저장하고 멈춰요."""
import collections, concurrent.futures as cf, datetime, difflib, gzip, json, os, re, shutil, sys, time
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


MARK = re.compile(r"[(<\[【]?\s*주\s*(\d{1,3})\s*[)>\]】]?\s*\)?\s*정\s*정\s*(전|후)")
YES = re.compile(r"^(예|여|Y|YES|O|○|해당)$", re.I)


def items(t):
    """정정표의 줄(항목, 요구인지, 사유, 주 번호)과 주마다 앞뒤 글을 맞춰, 달라진 줄만"""
    h = re.search(r"(?m)^.*항\s*목.*정\s*정\s*(요구|사유).*$", t)
    if not h:
        return []
    col = [re.sub(r"\s", "", c) for c in h.group(0).split("|")]; ask = next((i for i, c in enumerate(col) if "요구" in c or "명령" in c), None); why = next((i for i, c in enumerate(col) if "사유" in c), None)
    first = next((m.start() for m in MARK.finditer(t, h.end()) if t[max(0, t.rfind("\n", 0, m.start())):m.start()].count("|") == 0), len(t))
    notes, rows = {}, []
    ms = [m for m in MARK.finditer(t, first)]
    for i, m in enumerate(ms):
        notes.setdefault((int(m.group(1)), m.group(2)), t[m.end():ms[i + 1].start() if i + 1 < len(ms) else len(t)].strip())
    for l in t[h.end():first].split("\n"):
        c = [x.strip() for x in l.split("|")]
        if len(c) < 3 or len(set(c)) == 1:
            continue
        if len(c) != len(col) and not re.search(r"주\s*\d", l):      # 정정표 줄이 아님
            continue
        reason = c[why] if why is not None and why < len(c) else ""; yes = bool(ask is not None and ask < len(c) and YES.match(c[ask])) or bool(re.search(r"정정\s*(요구|명령)|감독원", reason)) and not re.search(r"자진", reason)
        n = re.search(r"주\s*(\d{1,3})", c[-1]) or re.search(r"주\s*(\d{1,3})", l)
        a, b = (notes.get((int(n.group(1)), "전"), ""), notes.get((int(n.group(1)), "후"), "")) if n else (c[-2], c[-1])
        A = [x.strip() for x in a.split("\n") if x.strip()]; B = [x.strip() for x in b.split("\n") if x.strip()]; key = lambda x: re.sub(r"\s", "", x); old = {key(x) for x in A}; add = []
        for x in B:                                   # 줄 하나가 긴 문단이면 문장마다 견줌
            if key(x) in old: continue
            p = re.split(r"(?<=다\.)\s*", x); q = [y for y in p if y and key(y) not in key(a)] if len(p) > 1 else [x]
            add += [" ".join(q)] if q else []
        add = "\n".join(add)
        if not yes and not (n and re.search(r"위험|의견|목적|사업", c[0])):
            continue
        if len(add) >= 40: rows.append({"항목": c[0][:200], "요구": yes, "사유": reason[:200], "앞": "\n".join(A)[:3000], "더함": add[:4000]})
    return rows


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
                if "정정" in r["report_nm"] and "증권신고서" in r["report_nm"]: rows[r["rcept_no"]] = r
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
            it = items(t); asked = sum(x["요구"] for x in it); how["항목"] += len(it); how["요구 항목"] += asked; how["요구가 든 신고서"] += asked > 0; how["항목 못 읽음"] += not it
            if y not in F: F[y] = gzip.open(os.path.join(OUT, y + ".jsonl.gz"), "at", encoding="utf-8")
            F[y].write(json.dumps({"no": n, "corp": r["corp_name"], "code": r.get("stock_code", "").strip(), "date": r["rcept_dt"], "name": r["report_nm"].strip(), "asked": asked, "doc_asked": bool(re.search(r"금융감독원의?\s*정정\s*요구|정정신고서\s*제출\s*요구", t[:6000])), "items": it}, ensure_ascii=False) + "\n")
            if how["받음"] in (10, 100) or how["받음"] % 500 == 0: print(dict(how), flush=True)
    for f in F.values(): f.close()
    json.dump({"증권신고서": every, "고친 것": len(rows), "받은 것": len(done) + how["받음"], "이번": dict(how)}, open(os.path.join(OUT, "state.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print(dict(how)); return 0


if __name__ == "__main__":
    sys.exit(main())
