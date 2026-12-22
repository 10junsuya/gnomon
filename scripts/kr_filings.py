#!/usr/bin/env python3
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


def to_text(xml):
    """DART 문서 XML → 글. 표는 한 줄에 한 행, 칸은 ' | ' 로."""
    x = re.sub(r"<(STYLE|SCRIPT|SUMMARY|EXTRACTION[^>]*)[\s>].*?</\1>", " ", xml, flags=re.S | re.I)
    x = re.sub(r"[\r\n\t]+", " ", x)

    def row(m):
        cells = re.findall(r"<(?:TD|TH|TU|TE)[^>]*>(.*?)</(?:TD|TH|TU|TE)>", m.group(1), re.S | re.I)
        cells = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", c)).strip() for c in cells]
        return "\n" + " | ".join(cells) if any(cells) else ""
    x = re.sub(r"<TR[^>]*>(.*?)</TR>", row, x, flags=re.S | re.I)
    x = re.sub(r"<TITLE[^>]*>(.*?)</TITLE>", r"\n\n## \1\n", x, flags=re.S | re.I)
    x = re.sub(r"</(P|LI|TABLE|DIV)>|<BR\s*/?>|<PGBRK[^>]*>", "\n", x, flags=re.I)
    x = html.unescape(re.sub(r"<[^>]+>", " ", x)).replace("\xa0", " ")
    lines = [re.sub(r"[ \u3000]+", " ", s).strip() for s in x.split("\n")]
    return "\n".join(s for s in lines if s and s != "|")


def body(no):
    blob = call("document.xml", rcept_no=no)
    try:
        z = zipfile.ZipFile(io.BytesIO(blob))
    except zipfile.BadZipFile:
        if b"<status>020</status>" in blob[:300]:
            raise OverflowError("하루 한도") from None
        m = re.search(rb"<status>(\d+)</status>", blob[:300])
        raise LookupError("본문 없음 " + (m.group(1).decode() if m else "?")) from None
    names = sorted((n for n in z.namelist() if n.lower().endswith(".xml")), key=lambda n: -z.getinfo(n).file_size)
    return to_text(decode(z.read(names[0]))) if names else ""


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


def selftest():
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
