#!/usr/bin/env python3
"""한국 회사 사업보고서의 '사업의 내용' 글이 한 해 전과 어디가 달라졌는지 찾아요.

- 대상: data/kr_companies.json 의 list (화면에 페이지가 있는 한국 회사)
- 출처: OpenDART 공시검색(list.json)으로 최근 사업보고서 두 개를 찾고, 공시서류원본파일(document.xml)로 본문을 받아요.
- 방법: '사업의 내용' 장의 문단만 문장으로 나눠요(표는 빼요). 숫자만 바뀐 문장은 같은 문장으로 봐요.
        새로 생긴 문장, 사라진 문장, 고쳐 쓴 문장(비슷한 옛 문장이 있는 것)으로 나눠요. AI 를 쓰지 않아요.
- 결과: data/kr_textdiff.json   co[종목코드] = {"y": [옛 접수일, 새 접수일], "r": [옛 접수번호, 새 접수번호], "n": [옛 문장 수, 새 문장 수],
        "add": [새 문장...], "cut": [사라진 문장...], "chg": [[옛 문장, 새 문장]...]}
- 키: GitHub 비밀값 DART_API_KEY. 키는 화면이나 기록에 찍지 않아요.
- 이미 같은 두 보고서로 만든 결과가 있으면 다시 받지 않아요. 못 받은 회사는 건너뛰고 예전 결과를 그대로 둬요.
"""
import datetime
import difflib
import io
import json
import os
import re
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_quarterly_kr import KEY, SRC, call, corp_codes  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "kr_textdiff.json")
TOP = {"add": 14, "cut": 8, "chg": 10}
WORDS = ("수주", "계약", "증설", "투자", "경쟁", "위험", "규제", "환율", "가격", "원재료", "점유율", "신규", "중단", "철수", "인수", "매각", "소송", "수출", "공급", "양산", "개발", "고객")


def decode(raw):
    for enc in ("utf-8", "cp949"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", "replace")


def main_doc(blob):
    """document.xml 이 준 zip 에서 본문 XML 을 꺼내요. zip 이 아니면(오류 응답) None."""
    try:
        z = zipfile.ZipFile(io.BytesIO(blob))
    except zipfile.BadZipFile:
        return None
    names = [n for n in z.namelist() if n.lower().endswith(".xml")]
    if not names:
        return None
    names.sort(key=lambda n: (-z.getinfo(n).file_size))          # 본문이 가장 커요
    return decode(z.read(names[0]))


def business_section(xml):
    """'사업의 내용' 장의 글만. 표는 숫자가 해마다 바뀌어서 빼요."""
    titles = [(m.start(), m.end(), re.sub(r"<[^>]+>|\s+", "", m.group(1))) for m in re.finditer(r"<TITLE[^>]*>(.*?)</TITLE>", xml, re.S | re.I)]
    start = end = None
    for i, (s, e, t) in enumerate(titles):
        if start is None and re.search(r"사업의내용", t) and len(t) <= 14:
            start = e
            continue
        if start is not None and re.search(r"재무에관한사항|이사의경영진단", t) and len(t) <= 22:
            end = s
            break
    if start is None:
        return ""
    body = xml[start:end if end else len(xml)]
    body = re.sub(r"<TABLE[\s>].*?</TABLE>", " ", body, flags=re.S | re.I)
    body = re.sub(r"</(P|TITLE|TD|TR|LI)>|<BR\s*/?>", "\n", body, flags=re.I)
    body = re.sub(r"<[^>]+>", " ", body)
    return body.replace("&nbsp;", " ").replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")


def sentences(text):
    out = []
    for line in text.split("\n"):
        line = re.sub(r"\s+", " ", line).strip()
        for s in re.split(r"(?<=[다요음임함됨])\.\s+|(?<=\.)\s{2,}", line):
            s = s.strip(" .·-※*")
            if 25 <= len(s) <= 320 and re.search(r"[가-힣]{2}", s):
                out.append(s)
    return out


def mask(s):
    """숫자와 공백, 문장부호 차이는 같은 문장으로 봐요."""
    return re.sub(r"[\d,.\s%()\[\]·‘’'\"“”-]+", "", s)


def diff(old, new):
    mo, mn = {mask(s): s for s in old}, {mask(s): s for s in new}
    add = [s for k, s in mn.items() if k not in mo]
    cut = [s for k, s in mo.items() if k not in mn]
    chg, left_cut = [], list(cut)
    plain_add = []
    grams = lambda k: {k[i:i + 3] for i in range(len(k) - 2)}  # noqa: E731
    cut_g = [grams(mask(o)) for o in left_cut]
    used = set()
    for s in add:
        ms = mask(s)
        gs = grams(ms)
        cand = []
        for i, g in enumerate(cut_g):                              # 세 글자 묶음이 절반 넘게 겹치는 옛 문장만 자세히 견줘요
            if i in used or not g or not gs:
                continue
            ov = len(g & gs) / min(len(g), len(gs))
            if ov >= 0.5:
                cand.append((ov, i))
        best, bi = 0.0, -1
        for _, i in sorted(cand, reverse=True)[:5]:
            r = difflib.SequenceMatcher(None, mask(left_cut[i]), ms, autojunk=False).ratio()
            if r > best:
                best, bi = r, i
        if bi >= 0 and best >= 0.6:
            used.add(bi)
            chg.append([left_cut[bi], s])
        else:
            plain_add.append(s)
    left_cut = [o for i, o in enumerate(left_cut) if i not in used]
    score = lambda s: sum(w in s for w in WORDS) * 10 + min(len(s), 160) / 40  # noqa: E731
    plain_add.sort(key=score, reverse=True)
    left_cut.sort(key=score, reverse=True)
    chg.sort(key=lambda p: score(p[1]), reverse=True)
    return {"n": [len(old), len(new)], "nadd": len(plain_add), "ncut": len(left_cut), "nchg": len(chg),
            "add": plain_add[:TOP["add"]], "cut": left_cut[:TOP["cut"]], "chg": chg[:TOP["chg"]]}


def two_reports(corp):
    today = datetime.date.today()
    doc = json.loads(call("list.json", corp_code=corp, bgn_de=(today - datetime.timedelta(days=900)).strftime("%Y%m%d"), end_de=today.strftime("%Y%m%d"),
                          pblntf_ty="A", pblntf_detail_ty="A001", last_reprt_at="Y", page_count="20"))
    if doc.get("status") == "020":
        raise OverflowError
    rows = [r for r in doc.get("list") or [] if "사업보고서" in (r.get("report_nm") or "")]
    rows.sort(key=lambda r: r.get("rcept_dt", ""))
    by_year = {}
    for r in rows:                                                # 같은 사업연도의 정정본은 마지막 것만
        m = re.search(r"\((\d{4})\.\d{2}\)", r.get("report_nm") or "")
        by_year[m.group(1) if m else r.get("rcept_dt", "")[:4]] = r
    last = [by_year[k] for k in sorted(by_year)][-2:]
    return last if len(last) == 2 else None


def main():
    if not KEY:
        print("DART_API_KEY 가 없어요. GitHub 비밀값을 확인해 주세요.")
        return 1
    try:
        old = json.load(open(OUT, encoding="utf-8"))
    except (OSError, ValueError):
        old = {}
    co = dict(old.get("co") or {})
    table = corp_codes()
    got = same = miss = 0
    t0 = datetime.datetime.now()
    for it in json.load(open(SRC, encoding="utf-8"))["list"]:
        code = it["code"]
        hit = table.get(code)
        if not hit:
            miss += 1
            continue
        if (datetime.datetime.now() - t0).total_seconds() > 14 * 60:   # 시간 안에 끝난 데까지만 저장하고, 다음 실행이 이어서 해요
            print("시간이 다 돼서 여기까지만 저장해요.")
            break
        try:
            pair = two_reports(hit[0])
            if not pair:
                miss += 1
                continue
            r = [pair[0]["rcept_no"], pair[1]["rcept_no"]]
            if co.get(code, {}).get("r") == r:
                same += 1
                continue
            texts = []
            for no in r:
                blob = call("document.xml", rcept_no=no)
                xml = main_doc(blob)
                if xml is None:
                    if b"<status>020</status>" in blob[:300]:
                        raise OverflowError
                    raise RuntimeError("본문 zip 이 아님")
                texts.append(sentences(business_section(xml)))
            if min(len(t) for t in texts) < 20:
                print("  %s 건너뜀 ('사업의 내용'을 못 찾음: 문장 %d / %d)" % (code, len(texts[0]), len(texts[1])))
                miss += 1
                continue
            d = diff(texts[0], texts[1])
            d.update({"y": [pair[0].get("rcept_dt", ""), pair[1].get("rcept_dt", "")], "r": r})
            co[code] = d
            got += 1
        except OverflowError:
            print("하루 요청 한도에 걸렸어요. 받은 데까지만 저장해요.")
            break
        except (RuntimeError, ValueError, KeyError) as e:
            print("  %s 건너뜀 (%s)" % (code, e))
            miss += 1
    new = {"about": "한국 회사 사업보고서 '사업의 내용' 글이 한 해 전 보고서와 달라진 곳. co[종목코드]: y 접수일 [옛, 새], r 접수번호, n 문장 수, add 새로 생긴 문장, cut 사라진 문장, chg [옛 문장, 고쳐 쓴 문장]. nadd·ncut·nchg 는 전체 개수. 숫자만 바뀐 문장은 세지 않아요. 계산값 (문장 비교).",
           "asof": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ") if got else old.get("asof", ""),
           "src": "금융감독원 전자공시 OpenDART 공시서류원본파일 (사업보고서)", "co": co}
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("{\n" + ",\n".join(' %s: %s' % (json.dumps(k, ensure_ascii=False), json.dumps(new[k], ensure_ascii=False)) for k in ("about", "asof", "src"))
                + ',\n "co": {\n' + ",\n".join('  %s: %s' % (json.dumps(k), json.dumps(co[k], ensure_ascii=False)) for k in sorted(co)) + "\n }\n}\n")
    print("공시 글 변화: 새로 만든 회사 %d곳 · 그대로 %d곳 · 못 만든 회사 %d곳 · 모두 %d곳" % (got, same, miss, len(co)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
