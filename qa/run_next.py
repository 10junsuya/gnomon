#!/usr/bin/env python3
"""새 노몬 앱(next/) 검사기

빌드한 앱을 진짜 브라우저로 열어 모든 화면과 모든 회사 페이지를 보고, 화면 오류, 빈 화면, 깨진 글자(NaN 등),
옆으로 넘침, 없는 파일을 찾는다. 앱 파일은 고치지 않는다. 하나라도 있으면 실패(1)로 끝난다.

사용:  cd next && npm run build -- --outDir ../qa-dist --emptyOutDir && cd .. && python qa/run_next.py --app qa-dist --out qa-out
"""
import argparse, functools, http.server, json, pathlib, re, sys, threading, time
from playwright.sync_api import sync_playwright

SCREENS = ["", "?s=map&i=ai", "?s=map&i=semi", "?s=map&i=dc", "?s=map&i=power", "?s=map&i=cloud", "?s=map&i=space", "?s=map&i=robot", "?s=map&i=ev", "?s=map&i=quantum", "?s=map&i=bio",
           "?s=proj", "?s=watch", "?s=cal", "?s=ind", "?s=pro", "?s=pro&p=grid", "?s=pro&p=call", "?s=pro&p=vu", "?s=pro&p=cal", "?s=pro&p=find", "?s=pro&p=map", "?s=pro&p=out"]
SIZES = {"pc": (1440, 900), "phone": (390, 844)}
PROBE = """() => { const w = innerWidth, t = document.body.innerText, m = document.querySelector('main');
  return {over: Math.max(0, document.documentElement.scrollWidth - w), len: m ? m.innerText.trim().length : 0, bad: (t.match(/.{0,20}(\\bNaN\\b|\\bundefined\\b|\\bInfinity\\b|\\[object Object\\]).{0,20}/g) || []).slice(0, 3)}; }"""


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--app", default="qa-dist"); ap.add_argument("--out", default="qa-out"); a = ap.parse_args()
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    H = functools.partial(type("Q", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *x: None}), directory=a.app)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_port}/index.html"
    cos = sorted(p.stem for p in (pathlib.Path(a.app) / "co").glob("*.js"))
    jobs = [(q, s) for q in SCREENS for s in SIZES] + [(f"?s=co&t={c}", "pc") for c in cos]
    found, t0 = [], time.time()
    with sync_playwright() as p:
        b = p.chromium.launch()
        for size in SIZES:
            g = b.new_page(viewport={"width": SIZES[size][0], "height": SIZES[size][1]}); now = []
            g.on("pageerror", lambda e: now.append(f"화면 오류: {str(e)[:160]}"))
            g.on("response", lambda r: now.append(f"없는 파일: {r.url.split('/', 3)[-1]}") if r.status >= 400 and r.url.startswith("http://127.0.0.1") else None)
            g.route(re.compile(r"^https?://(?!127\.0\.0\.1)"), lambda r: r.abort())
            for q, s in jobs:
                if s != size: continue
                now.clear(); g.goto(base + q)
                try: g.wait_for_function("(document.querySelector('main')||{innerText:''}).innerText.trim().length > 60", timeout=6000)
                except Exception: pass
                g.wait_for_timeout(60); r = g.evaluate(PROBE)
                if r["len"] <= 60: now.append(f"빈 화면 (글자 {r['len']}개)")
                if r["over"] > 1: now.append(f"옆으로 {r['over']}px 넘침")
                now += [f"깨진 글자: {x.strip()}" for x in r["bad"]]
                if now:
                    found += [{"page": q or "메인", "size": s, "what": x} for x in dict.fromkeys(now)]
                    if len(list(out.glob("*.png"))) < 40: g.screenshot(path=str(out / (re.sub(r"\W+", "_", q or "main") + f"_{s}.png")))
            g.close()
        b.close()
    lines = [f"# 새 앱 검사: 화면 {len(jobs)}개, 문제 {len(found)}개 ({time.time() - t0:.0f}초)", ""] + [f"- {f['page']} ({f['size']}): {f['what']}" for f in found]
    (out / "report.md").write_text("\n".join(lines) + "\n"); (out / "report.json").write_text(json.dumps(found, ensure_ascii=False, indent=1))
    print("\n".join(lines[:60])); sys.exit(1 if found else 0)


if __name__ == "__main__":
    main()
