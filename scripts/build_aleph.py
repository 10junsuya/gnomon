#!/usr/bin/env python3
"""새 화면 미리 보기(aleph.html)를 만들어요.

aleph/template.html 에 데이터를 넣어 파일 하나로 만들어요. 지금 앱(index.html)은 건드리지 않아요.
- 회사 정보: data/companies.json
- 분기 실적: data/quarterly.json, 한국 회사는 data/quarterly_kr.json
- 새 화면에만 들어가는 회사: data/companies_aleph.json
- 제품 그림(ART)과 회사 한글 이름: index.html 에서 그대로 읽어 와요 (복사만 하고 고치지 않아요)
- 산업 지도·관계 상세·계약 장부 화면 조각: aleph/parts/*.html
- 국가·민간 프로젝트: data/aimap.json

쓰는 법: python3 scripts/build_aleph.py
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8") as f:
        return f.read()


def js_object(src, start):
    """src[start] 의 '{' 부터 짝이 맞는 '}' 까지 잘라요. 문자열 안의 괄호는 세지 않아요."""
    depth, i, quote = 0, start, None
    while i < len(src):
        c = src[i]
        if quote:
            if c == "\\":
                i += 1
            elif c == quote:
                quote = None
        elif c in "\"'`":
            quote = c
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return src[start:i + 1]
        i += 1
    raise ValueError("괄호 짝이 안 맞아요")


def map_struct(frag):
    """지형도 조각에서 묶음 > 세부 > 회사 구조를 읽어요 (기준을 바꿔 다시 그릴 때 써요)."""
    out = []
    for seg in frag.split('<b style="font-size: 17px')[1:]:
        name = re.match(r'[^>]*>([^<]+)</b>', seg).group(1).strip()
        seg = seg.split('<div style="position: absolute')[0]
        stage = {"name": name, "subs": []}
        for m in re.finditer(r'border-bottom: 1px solid #15171A">([^<]+)</span>|<span style="([^"]*white-space: nowrap)">([^<]+)', seg):
            if m.group(1):
                stage["subs"].append({"name": m.group(1).strip(), "cos": []})
            elif stage["subs"] and not m.group(3).strip().startswith("["):
                stage["subs"][-1]["cos"].append([m.group(3).strip(), 1 if "#A04A00" in m.group(2) else 0])
        out.append(stage)
    return out


def embed(obj):
    """<script type=application/json> 안에 넣어도 안전하게."""
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def similar(co, top=6, floor=0.14):
    """사업 설명 글이 비슷한 회사. 글자 두 개 묶음과 낱말의 TF-IDF 코사인 유사도 (계산값).
    회사 이름이나 거래 상대 이름에 끌려가지 않게 설명 글(한 줄 소개, 하는 일, 돈 버는 곳, 이름표)만 써요."""
    import math
    names = {(c.get("ko") or "").lower() for c in co.values()} | {t.lower() for t in co}
    groups = {"현대", "삼성", "한화", "두산", "롯데", "포스"}
    docs = {}
    for t, c in co.items():
        if c.get("cat") in ("다른 ETF", None):
            continue
        text = " ".join([c.get("tag", ""), c.get("one", ""), " ".join(c.get("does") or []), c.get("money", "")])
        toks = []
        for w in re.findall(r"[가-힣A-Za-z0-9]+", text):
            w = w.lower()
            if w.endswith("그룹") or w in names or w[:2] in groups:      # 같은 그룹이라는 이유로 묶이지 않게
                continue
            if re.fullmatch(r"[a-z0-9]+", w):
                if len(w) >= 2:
                    toks.append(w)
            else:
                toks += [w[i:i + 2] for i in range(len(w) - 1)]
        if len(toks) >= 20:
            docs[t] = toks
    n = len(docs)
    dfc = {}
    for toks in docs.values():
        for k in set(toks):
            dfc[k] = dfc.get(k, 0) + 1
    vec = {}
    for t, toks in docs.items():
        tf = {}
        for k in toks:
            tf[k] = tf.get(k, 0) + 1
        v = {k: (1 + math.log(c)) * math.log(n / dfc[k]) for k, c in tf.items() if 1 < dfc[k] < n * 0.5}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        vec[t] = {k: x / norm for k, x in v.items()}
    out = {}
    keys = sorted(vec)
    for a in keys:
        va = vec[a]
        sc = []
        for b in keys:
            if a == b:
                continue
            vb = vec[b]
            if len(vb) < len(va):
                s_ = sum(x * va.get(k, 0.0) for k, x in vb.items())
            else:
                s_ = sum(x * vb.get(k, 0.0) for k, x in va.items())
            same = co[a].get("cat") == co[b].get("cat")
            if s_ >= (floor * 0.5 if same else floor * 1.2):       # 같은 분야면 문턱을 낮추고, 다른 분야면 높여요
                sc.append((s_ + (0.08 if same else 0.0), s_, b))
        sc.sort(reverse=True)
        if sc:
            out[a] = [[b, round(s_, 2)] for _, s_, b in sc[:top]]
    return out


# 공시 요약 숫자와 사업보고서가 어긋나는데, 표준 계정 번호로도 확인이 안 되는 분기는 순이익을 비워요 (이 분기부터)
NI_HIDE = {"277810": "2024Q2"}   # 레인보우로보틱스: 네 분기 합이 사업보고서의 연간 순이익과 달라요


def fix_kr_net_income(co, kidx):
    """한국 회사의 순이익은 전체 재무제표에서 표준 계정 번호로 찾은 값(data/kr/detail-*.json)을 먼저 써요.
    요약 공시는 회사가 이름을 달리 적으면 다른 줄(총포괄이익 등)을 집는 일이 있어요."""
    import glob
    good = {}
    for f in glob.glob(os.path.join(ROOT, "data", "kr", "detail-[0-9]*.json")):
        d = json.load(open(f, encoding="utf-8"))
        i = d["cols"].index("ni") + 1
        for t, e in d.get("co", {}).items():
            if t in co:
                good[t] = {r[0]: r[i] for r in e["q"] if r[i] is not None}
    n = 0
    for t, e in co.items():
        if e.get("src") != "DART":
            continue
        for r in e["q"]:
            v = good.get(t, {}).get(r[0])
            if v is not None and r[3] is not None and abs(v - r[3]) > 1e6:
                r[3] = v
                n += 1
            elif v is None and t in NI_HIDE and r[0] >= NI_HIDE[t]:
                r[3] = None
    print("한국 회사 순이익을 표준 계정으로 바로잡은 분기 %d개" % n)


def main():
    app = read("index.html")
    m = re.search(r"const ART\s*=\s*\{", app)
    if not m:
        print("index.html 에서 제품 그림(ART)을 못 찾았어요.")
        return 1
    art = js_object(app, m.end() - 1)
    if "</script" in art.lower():
        print("제품 그림 안에 </script 가 있어서 멈춰요.")
        return 1

    data = json.loads(read("data", "companies.json"))
    tickers = set(data["co"])
    # 한글 이름: index.html 의  NVDA:["엔비디아", 가격, 등락]  꼴에서 이름만
    names = {}
    for t, n in re.findall(r'(?<![A-Za-z0-9_"])([A-Z][A-Z0-9]{0,5}):\["([^"\\]{1,40})",', app):
        if t in tickers:
            names.setdefault(t, n)
    slim = {k: data[k] for k in ("co", "products", "px", "chain", "news")}
    quarterly = json.loads(read("data", "quarterly.json"))
    # 새 화면에만 들어가는 회사(한국 상장사·비상장 회사)와, 한국 회사의 분기 숫자(전자공시)
    extra = json.loads(read("data", "companies_aleph.json"))
    for t, v in extra["co"].items():
        if t in slim["co"]:
            print("companies_aleph.json 의 %s 는 이미 companies.json 에 있어요." % t)
            return 1
        slim["co"][t] = v
        if v.get("ko"):
            names[t] = v["ko"]
    for sec in ("chain", "products", "px"):
        slim[sec].update(extra.get(sec, {}))
    # 예전 앱 목록(companies.json)에 있는 회사의 소개 글을 새 화면에서만 바꿔요. companies.json 과 index.html 은 그대로예요
    for t, v in extra.get("co_over", {}).items():
        if t not in slim["co"]:
            print("co_over 의 %s 는 회사 목록에 없어요." % t)
            return 1
        slim["co"][t] = dict(slim["co"][t], **v)
    kr = json.loads(read("data", "quarterly_kr.json"))
    for t, e in kr.get("co", {}).items():
        if t in extra["co"] and t not in quarterly["co"]:
            quarterly["co"][t] = dict(e, src="DART")
    # 분기 실적 목록에 아직 없는 한국 회사는 전체 상장사 숫자(data/kr)에서 채워요
    try:
        kidx = json.loads(read("data", "kr", "index.json")).get("co", {})
    except OSError:
        kidx = {}
    kq_cache = {}
    for t in extra["co"]:
        if t in quarterly["co"] or t not in kidx:
            continue
        key = (str(kidx[t].get("k") or "")[:2] or "00")
        if key not in kq_cache:
            try:
                kq_cache[key] = json.loads(read("data", "kr", "q-%s.json" % key)).get("co", {})
            except OSError:
                kq_cache[key] = {}
        rows = kq_cache[key].get(t)
        if rows:
            quarterly["co"][t] = {"name": kidx[t].get("n", ""), "cur": "KRW", "fs": kidx[t].get("f", ""), "src": "DART",
                                  "q": [[r[0], r[1], r[2], r[3], 1 if (r[-1] or 0) & 1 else 0] for r in rows]}
    # 새 화면에만 있는 미국 · 외국 회사: SEC 재무제표 묶음(sec_to_aleph.py)과, SEC 에 분기 숫자가 없는 회사의 발표 자료에서 채워요
    for f in ("quarterly_hand.json", "quarterly_us.json"):
        try:
            more = json.loads(read("data", f))["co"]
        except OSError:
            continue
        for t, e in more.items():
            if (t in extra["co"] or e.get("old")) and t not in quarterly["co"]:
                quarterly["co"][t] = {k: v for k, v in e.items() if k not in ("from", "old")}
    # 공시에 있지만 SEC 항목 이름이 달라 빠진 값: 빈칸만 채우고, 이미 있는 값은 덮지 않아요
    for t, e in json.loads(read("data", "quarterly_hand.json")).get("fill", {}).items():
        x = quarterly["co"].get(t)
        if not x:
            continue
        rows = {r[0]: r for r in x["q"]}
        for q, v in e["rows"].items():
            if q in rows:
                for i, w in enumerate(v):
                    if w is not None and rows[q][i + 1] is None:
                        rows[q][i + 1] = w
            else:
                rows[q] = [q] + v + [0]
        x["q"] = [rows[q] for q in sorted(rows)]
        if e.get("note") and not x.get("note"):
            x["note"] = e["note"]
    fix_kr_net_income(quarterly["co"], kidx)
    tickers = set(slim["co"])
    # Pro 회사 화면과 비교에 쓰는 재무 항목: 화면에 있는 회사의 모든 분기
    FCOLS = ["cogs", "gp", "sga", "rnd", "cfo", "capex", "assets", "ca", "cash", "ar", "inv", "ppe", "liab", "cl", "ltd", "eq"]
    fund = {"cols": FCOLS, "co": {}}

    def pick(cols, rows):
        ix = [cols.index(c) + 1 if c in cols else None for c in FCOLS]
        return [[r[0]] + [r[i] if i else None for i in ix] for r in rows]
    try:
        us = json.loads(read("data", "fundamentals.json"))
        for t, e in us["co"].items():
            if t in tickers and e.get("q"):
                fund["co"][t] = pick(us["cols"], e["q"])
    except (OSError, ValueError):
        pass
    try:
        us = json.loads(read("data", "fundamentals_us.json"))
        for t, e in us["co"].items():
            if t in tickers and t not in fund["co"]:
                fund["co"][t] = pick(us["cols"], e["q"])
    except OSError:
        pass
    for t in extra["co"]:
        if not re.fullmatch(r"[0-9A-Z]{6}", t):
            continue
        try:
            dd = json.loads(read("data", "kr", "detail-%s.json" % t[:2]))
        except OSError:
            continue
        e = dd.get("co", {}).get(t)
        if e and e.get("q"):
            fund["co"][t] = pick(dd["cols"], e["q"])

    # 배당 (있으면): 화면에 있는 회사만
    try:
        dv = json.loads(read("data", "kr_div.json")).get("co", {})
        fund["div"] = {t: e["y"] for t, e in dv.items() if t in tickers and e.get("y")}
    except (OSError, ValueError):
        fund["div"] = {}

    # 예상 질문 (비공개 엔진이 만든 결과만), 계정 이름 사전, 사업 설명이 비슷한 회사
    try:
        cq = json.loads(read("data", "callq.json")).get("co", {})
        fund["callq"] = {t: e for t, e in cq.items() if t in tickers}
    except (OSError, ValueError):
        fund["callq"] = {}
    try:
        sl = json.loads(read("data", "kr", "slotnames.json")).get("slot", {})
        fund["slots"] = {n: k for k, names in sl.items() for n in names}
    except (OSError, ValueError):
        fund["slots"] = {}
    fund["sim"] = similar(slim["co"])
    try:
        tx = json.loads(read("data", "kr_textdiff.json")).get("co", {})
        fund["txt"] = {t: e for t, e in tx.items() if t in tickers}
    except (OSError, ValueError):
        fund["txt"] = {}

    html = read("aleph", "template.html")
    parts = []
    for key, name in (("__P_MAP__", "map"), ("__P_PROMAP__", "promap"), ("__P_REL__", "rel"), ("__P_LEDGER__", "ledger")):
        frag = read("aleph", "parts", name + ".html")
        if "<script" in frag.lower() or "</template" in frag.lower():
            print("화면 조각 %s 에 넣으면 안 되는 태그가 있어요." % name)
            return 1
        # 글꼴은 앱과 같은 것 하나만 써요 (고정폭 글꼴·넓은 자간은 빼요)
        frag = frag.replace("font-family: 'IBM Plex Mono', monospace", "font-family: inherit")
        frag = frag.replace("font-family: 'IBM Plex Sans KR', system-ui, sans-serif", "font-family: inherit")
        frag = re.sub(r"letter-spacing: 0\.0[4-8]em;?\s*", "", frag)
        parts.append((key, frag))
    # 국가·민간 프로젝트: data/aimap.json 에서 화면에 쓰는 것만 추려요
    am = json.loads(read("data", "aimap.json"))
    proj = []
    for key, label, _desc, state in am.get("industries", []):
        if state != "open":
            continue
        node = am.get(key) or {}
        plist = am.get("projects", []) if key == "ai" else node.get("projects", [])
        layers = am.get("layers") if key == "ai" else node.get("layers") or am.get("layers")
        tk = {n: (v.get("tk") or [""])[0] for n, v in (node.get("co") or {}).items() if isinstance(v, dict)}
        for pr in plist:
            x = pr.get("x") or {}
            cos = {c for v in pr.get("L", {}).values() for c in v.get("co", [])}
            edges = [[e["a"], e["b"], e.get("t", ""), e.get("ev", "")] for e in (node.get("e") or [])
                     if e.get("a") in cos and e.get("b") in cos and e["a"] != e["b"]]
            proj.append({
                "id": pr["id"], "ind": key, "indn": label, "r": pr.get("r", ""), "n": pr["n"], "d": pr.get("d", ""),
                "st": pr.get("st", ""), "chk": pr.get("chk", ""), "w": 1 if pr.get("w") else 0, "kind": pr.get("kind") or "국가",
                "L": [[lab[2] if len(lab) > 2 else lab[1], (pr["L"][lab[0]].get("t") or ""), (pr["L"][lab[0]].get("ev") or ""),
                       [[c, tk.get(c, "")] for c in pr["L"][lab[0]].get("co", [])]] for lab in layers if lab[0] in pr.get("L", {})],
                "src": pr.get("src", []) + (x.get("src") or []),
                "loc": x.get("loc", ""), "lead": x.get("lead", ""), "size": x.get("size", ""), "money": x.get("money", ""),
                "with": x.get("with", ""), "about": x.get("about", ""), "steps": x.get("steps", []),
                "sites": x.get("sites") or [], "sitesNote": x.get("sitesNote", ""),
                "sitesTitle": x.get("sitesTitle", ""), "sitesK": x.get("sitesK"), "sitesUnit": x.get("sitesUnit", ""), "sitesL": x.get("sitesL"),
                "art": x.get("art", ""), "img": x.get("img"), "bars": x.get("bars"), "fabs": x.get("fabs") or [], "country": x.get("country", ""),
                "lay": x.get("lay"), "fig": x.get("fig", ""), "figT": x.get("figT", ""), "figU": x.get("figU", ""), "rounds": x.get("rounds"),
                "E": edges, "fl": x.get("fl") or [], "flT": x.get("flT", ""), "flU": x.get("flU", ""), "flEv": x.get("flEv", ""),
            })
    parts.append(("__PROJECTS__", embed(proj)))
    # 프로젝트 그림·지도·단계 이름: 원래 앱에서 그대로 읽어 와요 (복사만)
    for key, name in (("__AM_ART__", "AM_ART"), ("__AM_PATH__", "AM_PATH"), ("__AM_STG__", "AM_STG"), ("__FIG__", "FIG")):
        mm = re.search(r"const %s\s*=\s*\{" % name, app)
        if not mm:
            print("index.html 에서 %s 를 못 찾았어요." % name)
            return 1
        obj = js_object(app, mm.end() - 1)
        if "</script" in obj.lower():
            print("%s 안에 </script 가 있어서 멈춰요." % name)
            return 1
        if name == "FIG":   # 나중에 FIG.이름 = {...} 로 덧붙인 그림도 함께
            extra = []
            for m2 in re.finditer(r"\bFIG(?:\.([A-Za-z0-9_]+)|\[\"([A-Za-z0-9_]+)\"\])\s*=\s*\{", app):
                extra.append("%s: %s" % (json.dumps(m2.group(1) or m2.group(2)), js_object(app, m2.end() - 1)))
            if extra:
                obj = "Object.assign(%s, {%s})" % (obj, ", ".join(extra))
        parts.append((key, obj))
    mm = re.search(r'const AM_US_DOTS\s*=\s*"([^"]*)"', app)
    parts.append(("__AM_US_DOTS__", json.dumps(mm.group(1) if mm else "")))
    struct = map_struct(read("aleph", "parts", "promap.html"))
    parts.append(("__MAPDATA__", embed(struct)))
    # 새 화면에만 쓰는 제품 그림. 선 그림만 받아요 (스크립트·링크·바깥 주소가 들어 있으면 멈춰요)
    ax = json.loads(read("aleph", "parts", "art_extra.json"))
    for k, v in ax["art"].items():
        if not re.fullmatch(r"[a-z0-9]+", k) or re.search(r"<(?!/?(path|circle|ellipse|rect|line)\b)|\bon\w+=|href|url\(|javascript:|`|\$\{", v):
            print("제품 그림 %s 에 넣으면 안 되는 내용이 있어요." % k)
            return 1
    for t, p in slim["products"].items():
        for c in p.get("cats", []):
            for item in c.get("items", []):
                only = ax.get("only", {}).get(item.get("art"))
                if only and t not in only:
                    print("%s 의 '%s' 그림은 %s 전용이에요." % (t, item.get("art"), only))
                    return 1
    art_extra = json.dumps(ax["art"], ensure_ascii=False).replace("</", "<\\/")
    for key, val in [("__DATA__", embed(slim)), ("__FUND__", embed(fund)), ("__QUARTERLY__", embed(quarterly)), ("__NAMES__", embed(names)), ("__ART__", art), ("__ART_X__", art_extra)] + parts:
        if html.count(key) != 1:
            print("틀 파일에 %s 자리가 하나가 아니에요." % key)
            return 1
        html = html.replace(key, val)
    out = os.path.join(ROOT, "aleph.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    print("aleph.html %.0f KB · 회사 %d곳 · 한글 이름 %d곳 · 실적 %d곳" % (
        len(html.encode("utf-8")) / 1024, len(tickers), len(names), len(quarterly.get("co", {}))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
