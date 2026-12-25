#!/usr/bin/env python3
# 조선 회사 11곳 더하기 (2026-12-24 밤)
"""한국 회사의 가장 새 사업보고서와 분기(반기)보고서 원문을 글로 바꿔 모아요 (OpenDART 공개 자료).

- 대상: data/kr_companies.json 의 list. 회사 페이지를 쓰고 숫자를 대조할 때만 읽어요. 앱에는 싣지 않고, AI 를 쓰지 않아요.
- 결과: $KR_OUT/<종목코드>.txt.gz  (분기보고서 먼저, 그다음 사업보고서. 표는 '칸 | 칸' 한 줄로)
        $KR_OUT/index.json  {종목코드: [[보고서 이름, 접수번호, 접수일, 찾은 최신 접수번호], …]}
- 이미 같은 접수번호로 받아 둔 회사는 건너뛰어요. 키는 DART_API_KEY 에서만 읽고 어디에도 찍지 않아요.
"""
import concurrent.futures as cf
import datetime
import gzip
import html
import io
import json
import os
import re
import sys
import time
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_quarterly_kr import KEY, SRC, call, corp_codes  # noqa: E402

OUT = os.environ.get("KR_OUT", "/tmp/out/filings-kr")
LIMIT = float(os.environ.get("KR_MINUTES", "150")) * 60
T0 = time.time()


def decode(raw):
    for enc in ("utf-8", "cp949"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            pass
    return raw.decode("utf-8", "replace")


def grid(table):
    """표 하나 → 줄들. 여러 줄이나 칸에 걸쳐 합쳐진 칸(ROWSPAN, COLSPAN)의 글을 걸친 자리마다 채워요"""
    hold, out = {}, []
    for tr in re.findall(r"<TR[^>]*>(.*?)</TR>", table, re.S | re.I):
        row, c = [], 0

        def carry():
            nonlocal c
            while c in hold:
                text, left = hold[c]
                row.append(text)
                if left > 1:
                    hold[c] = (text, left - 1)
                else:
                    del hold[c]
                c += 1
        for attr, body_ in re.findall(r"<T[DHUE]\b([^>]*)>(.*?)</T[DHUE]>", tr, re.S | re.I):
            carry()
            text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body_)).strip()
            span = {k.upper(): max(1, min(200, int(v))) for k, v in re.findall(r"(ROWSPAN|COLSPAN)\s*=\s*[\"']?(\d+)", attr, re.I)}
            for _ in range(span.get("COLSPAN", 1)):
                row.append(text)
                if span.get("ROWSPAN", 1) > 1:
                    hold[c] = (text, span["ROWSPAN"] - 1)
                c += 1
        carry()
        if any(row):
            out.append(" | ".join(row))
    return out


def to_text(xml, fill=False):
    """DART 문서 XML → 글. 표는 한 줄에 한 행, 칸은 ' | ' 로. fill 이면 합쳐진 칸을 채워요."""
    x = re.sub(r"<(STYLE|SCRIPT|SUMMARY|EXTRACTION[^>]*)[\s>].*?</\1>", " ", xml, flags=re.S | re.I)
    x = re.sub(r"[\r\n\t]+", " ", x)

    def row(m):
        cells = re.findall(r"<(?:TD|TH|TU|TE)[^>]*>(.*?)</(?:TD|TH|TU|TE)>", m.group(1), re.S | re.I)
        cells = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", c)).strip() for c in cells]
        return "\n" + " | ".join(cells) if any(cells) else ""
    if fill:
        x = re.sub(r"<TABLE[^>]*>((?:(?!<TABLE).)*?)</TABLE>", lambda m: "\n" + "\n".join(grid(m.group(1))) + "\n", x, flags=re.S | re.I)
    x = re.sub(r"<TR[^>]*>(.*?)</TR>", row, x, flags=re.S | re.I)
    x = re.sub(r"<TITLE[^>]*>(.*?)</TITLE>", r"\n\n## \1\n", x, flags=re.S | re.I)
    x = re.sub(r"</(P|LI|TABLE|DIV)>|<BR\s*/?>|<PGBRK[^>]*>", "\n", x, flags=re.I)
    x = html.unescape(re.sub(r"<[^>]+>", " ", x)).replace("\xa0", " ")
    lines = [re.sub(r"[ \u3000]+", " ", s).strip() for s in x.split("\n")]
    return "\n".join(s for s in lines if s and s != "|")


def body(no, fill=False):
    blob = call("document.xml", rcept_no=no)
    try:
        z = zipfile.ZipFile(io.BytesIO(blob))
    except zipfile.BadZipFile:
        if b"<status>020</status>" in blob[:300]:
            raise OverflowError("하루 한도") from None
        m = re.search(rb"<status>(\d+)</status>", blob[:300])
        raise LookupError("본문 없음 " + (m.group(1).decode() if m else "?")) from None
    names = sorted((n for n in z.namelist() if n.lower().endswith(".xml")), key=lambda n: -z.getinfo(n).file_size)
    return to_text(decode(z.read(names[0])), fill) if names else ""


def same_period(rows, r):
    """정정 보고서의 원문 파일이 없을 때 쓸, 같은 기간의 다른 보고서들 (새것부터)"""
    key = re.sub(r"\[[^\]]*\]|\s", "", r["report_nm"])
    out = [x for x in rows if re.sub(r"\[[^\]]*\]|\s", "", x.get("report_nm") or "") == key and x["rcept_no"] != r["rcept_no"]]
    return sorted(out, key=lambda x: x.get("rcept_dt", ""), reverse=True)


def newest(rows):
    """가장 새 사업보고서 하나와, 그보다 뒤에 끝난 가장 새 분기·반기보고서 하나"""
    def end(r):
        m = re.search(r"\((\d{4})\.(\d{2})\)", r.get("report_nm") or "")
        return (m.group(1) + m.group(2)) if m else ""
    ok = [r for r in rows if end(r)]
    ok.sort(key=lambda r: (end(r), r.get("rcept_dt", "")))
    year = [r for r in ok if "사업보고서" in r["report_nm"]]
    part = [r for r in ok if re.search(r"분기보고서|반기보고서", r["report_nm"])]
    out = []
    if part and (not year or end(part[-1]) > end(year[-1])):
        out.append(part[-1])
    if year:
        out.append(year[-1])
    return out


def one(code, corp, old):
    if time.time() - T0 > LIMIT:
        return code, None, "시간"
    today = datetime.date.today()
    doc = json.loads(call("list.json", corp_code=corp, bgn_de=(today - datetime.timedelta(days=500)).strftime("%Y%m%d"),
                          end_de=today.strftime("%Y%m%d"), pblntf_ty="A", last_reprt_at="Y", page_count="50"))
    if doc.get("status") == "020":
        raise OverflowError("하루 한도")
    pick = newest(doc.get("list") or [])
    if not pick:
        return code, None, "보고서 없음"
    meta = [[r["report_nm"].strip(), r["rcept_no"], r["rcept_dt"]] for r in pick]
    want = [m[1] for m in meta]
    path = os.path.join(OUT, code + ".txt.gz")
    if old and [m[-1] for m in old] == want and os.path.exists(path):
        return code, meta, "그대로"
    text = []
    done = []
    for r in pick:
        every = json.loads(call("list.json", corp_code=corp, bgn_de=(today - datetime.timedelta(days=500)).strftime("%Y%m%d"),
                                end_de=today.strftime("%Y%m%d"), pblntf_ty="A", last_reprt_at="N", page_count="100")).get("list") or []
        for x in [r] + same_period(every, r):
            try:
                t = body(x["rcept_no"])
            except LookupError as e:
                print("  ", code, x["report_nm"].strip(), e, flush=True)
                continue
            text.append("=== %s | 접수 %s | https://dart.fss.or.kr/dsaf001/main.do?rcpNo=%s ===\n%s" % (x["report_nm"].strip(), x["rcept_dt"], x["rcept_no"], t))
            done.append([x["report_nm"].strip(), x["rcept_no"], x["rcept_dt"], r["rcept_no"]])
            break
    if not text:
        return code, None, "본문 없음"
    meta = done
    with gzip.open(path, "wt", encoding="utf-8") as f:
        f.write("\n\n".join(text) + "\n")
    return code, meta, "받음"


def business(code, corp, year):
    """그해 사업보고서의 '사업의 내용' 장만, 합쳐진 칸을 채운 것(F)과 그대로 둔 것(P)"""
    path = os.path.join(OUT, code + ".json.gz")
    if os.path.exists(path):
        return "그대로"
    if time.time() - T0 > LIMIT:
        return "시간"
    doc = json.loads(call("list.json", corp_code=corp, bgn_de="%d0101" % (year + 1), end_de="%d1231" % (year + 1), pblntf_ty="A", last_reprt_at="N", page_count="100"))
    rows = [r for r in doc.get("list") or [] if "사업보고서" in r["report_nm"] and "(%d." % year in r["report_nm"]]
    for r in sorted(rows, key=lambda r: r["rcept_dt"], reverse=True):
        blob = call("document.xml", rcept_no=r["rcept_no"])
        try:
            z = zipfile.ZipFile(io.BytesIO(blob))
        except zipfile.BadZipFile:
            continue
        names = sorted((n for n in z.namelist() if n.lower().endswith(".xml")), key=lambda n: -z.getinfo(n).file_size)
        xml = decode(z.read(names[0]))
        out = {}
        for key, fill in (("F", True), ("P", False)):
            t = to_text(xml, fill)
            a = re.search(r"\n## *II\. *사업의 *내용", "\n" + t)
            b = re.search(r"\n## *III\. ", ("\n" + t)[a.end():]) if a else None
            out[key] = ("\n" + t)[a.start():a.end() + b.start()].strip() if a and b else ""
        with gzip.open(path, "wt", encoding="utf-8") as f:
            json.dump({"code": code, "year": year, "no": r["rcept_no"], "name": r["report_nm"].strip(), **out}, f, ensure_ascii=False)
        return "받음" if out["F"] else "장을 못 찾음"
    return "보고서 없음"


def quarter(code, corp, name):
    """이번 분기 보고서 하나만 (KR_QUARTER 예: 2026.09). 글 전체, 합쳐진 칸은 그대로"""
    path = os.path.join(OUT, code + ".txt.gz")
    if os.path.exists(path):
        return "그대로"
    if time.time() - T0 > LIMIT:
        return "시간"
    y, m = name.split(".")
    a = datetime.date(int(y), int(m), 28)
    doc = json.loads(call("list.json", corp_code=corp, bgn_de=a.strftime("%Y%m%d"), end_de=(a + datetime.timedelta(days=170)).strftime("%Y%m%d"), pblntf_ty="A", last_reprt_at="N", page_count="100"))
    if doc.get("status") == "020":
        raise OverflowError("하루 한도")
    rows = [r for r in doc.get("list") or [] if "(%s)" % name in (r.get("report_nm") or "") and "보고서" in r["report_nm"]]
    for r in sorted(rows, key=lambda r: r["rcept_dt"], reverse=True):
        try:
            t = body(r["rcept_no"])
        except LookupError:
            continue
        with gzip.open(path, "wt", encoding="utf-8") as f:
            f.write("=== %s | 접수 %s | https://dart.fss.or.kr/dsaf001/main.do?rcpNo=%s ===\n%s\n" % (r["report_nm"].strip(), r["rcept_dt"], r["rcept_no"], t))
        return "받음"
    return "보고서 없음"


def main_quarter(codes, name):
    table, count, full = corp_codes(), {}, []

    def go(c):
        if full:
            return "한도라서 안 부름"
        try:
            return quarter(c, table[c][0], name)
        except OverflowError:
            full.append(1)
            return "하루 한도"
        except Exception as e:                           # 주소에 키가 들어 있을 수 있어서 종류만 적어요
            return "실패 " + type(e).__name__
    with cf.ThreadPoolExecutor(5) as ex:
        for how in ex.map(go, [c for c in codes if c in table]):
            count[how] = count.get(how, 0) + 1
    print("회사", len(codes), count, "%.0f분" % ((time.time() - T0) / 60))
    return 0 if count.get("받음") or count.get("그대로") else 1


def main_business(codes, year):
    table = corp_codes()
    count = {}
    with cf.ThreadPoolExecutor(6) as ex:
        jobs = {ex.submit(business, c, table[c][0], year): c for c in codes if c in table}
        for j in cf.as_completed(jobs):
            try:
                how = j.result()
            except Exception as e:                       # 주소에 키가 들어 있을 수 있어서 종류만 적어요
                how = "실패 " + type(e).__name__
            count[how] = count.get(how, 0) + 1
    print("회사", len(codes), count, "%.0f분" % ((time.time() - T0) / 60))
    return 0 if count.get("받음") or count.get("그대로") else 1


def selftest():
    t = '<TABLE><TR><TD ROWSPAN="2">한수원</TD><TD>가</TD><TD COLSPAN="2">1</TD></TR><TR><TD>나</TD><TD>2</TD><TD>3</TD></TR><TR><TD COLSPAN="2">합계</TD><TD>5</TD><TD>6</TD></TR></TABLE>'
    assert grid(t) == ["한수원 | 가 | 1 | 1", "한수원 | 나 | 2 | 3", "합계 | 합계 | 5 | 6"], grid(t)
    assert to_text(t, True) == "\n".join(grid(t))
    x = '<TITLE ATOC="Y">II. 사업의 내용</TITLE><P>가&amp;나</P><TABLE><TR><TD>구분</TD><TD>금액</TD></TR>\n<TR><TU>갑</TU><TE>1,234</TE></TR></TABLE>'
    assert to_text(x) == "## II. 사업의 내용\n가&나\n구분 | 금액\n갑 | 1,234", to_text(x)
    r = [{"report_nm": n, "rcept_no": n, "rcept_dt": d} for n, d in (("사업보고서 (2025.12)", "20260312"), ("분기보고서 (2026.03)", "20260515"),
                                                                  ("반기보고서 (2026.06)", "20260814"), ("[기재정정]분기보고서 (2026.09)", "20261201"), ("분기보고서 (2025.09)", "20251114"))]
    assert [m["report_nm"] for m in newest(r)] == ["[기재정정]분기보고서 (2026.09)", "사업보고서 (2025.12)"]
    assert [m["report_nm"] for m in newest(r[:1] + r[4:])] == ["사업보고서 (2025.12)"]
    assert [m["report_nm"] for m in same_period(r + [{"report_nm": "분기보고서 (2026.09)", "rcept_no": "z", "rcept_dt": "20261114"}], r[3])] == ["분기보고서 (2026.09)"]
    print("시험 통과")


def main():
    if not KEY:
        print("DART_API_KEY 가 없어요. GitHub 비밀값을 확인해 주세요.")
        return 1
    os.makedirs(OUT, exist_ok=True)
    if os.environ.get("KR_QUARTER"):                     # 종목코드 목록의 그 분기 보고서 글만
        return main_quarter(open(os.environ["KR_CODES"], encoding="utf-8").read().split(), os.environ["KR_QUARTER"])
    if os.environ.get("KR_BUSINESS"):                    # 종목코드 목록 파일의 '사업의 내용' 만
        return main_business(open(os.environ["KR_BUSINESS"], encoding="utf-8").read().split(), int(os.environ.get("KR_YEAR", "2025")))
    idx = os.path.join(OUT, "index.json")
    old = json.load(open(idx, encoding="utf-8")) if os.path.exists(idx) else {}
    table = corp_codes()
    codes = [it["code"] for it in json.load(open(SRC, encoding="utf-8"))["list"]]
    count = {}
    with cf.ThreadPoolExecutor(4) as ex:
        jobs = {ex.submit(one, c, table[c][0], old.get(c)): c for c in codes if c in table}
        for j in cf.as_completed(jobs):
            c = jobs[j]
            try:
                _, meta, how = j.result()
                if meta:
                    old[c] = meta
            except Exception as e:                       # 주소에 키가 들어 있을 수 있어서 종류만 적어요
                how = "실패 " + type(e).__name__
            count[how] = count.get(how, 0) + 1
            if how not in ("받음", "그대로"):
                print(c, how, flush=True)
    json.dump(old, open(idx, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("회사", len(codes), count, "%.0f분" % ((time.time() - T0) / 60))
    return 0 if any(k in count for k in ("받음", "그대로")) else 1


if __name__ == "__main__":
    sys.exit(selftest() if "--selftest" in sys.argv else main())
