#!/usr/bin/env python3
"""매일 받는 자료가 정말 들어오고 있는지 봐요. 하나라도 멈췄으면 실패로 끝나서 GitHub 가 메일을 보내요.

작업이 취소되거나 실패해도 앱에는 옛 숫자가 그대로 남아 겉으로는 멀쩡해 보여요. 그래서 마지막으로 성공한 날을 따로 봐요.
한 번도 돌지 않은 작업은 '아직'으로 적고 실패로 치지 않아요."""
import datetime as dt, json, os, sys, urllib.request
from pathlib import Path
R, T, NOW = os.environ.get("GITHUB_REPOSITORY", "10junsuya/gnomon"), os.environ.get("GITHUB_TOKEN", ""), dt.datetime.now(dt.timezone.utc)
# 작업 파일 → (이름, 며칠까지 괜찮은지). 평일에만 도는 것은 주말과 연휴를 넘기게 넉넉히
JOBS = {"kr-events.yml": ("한국 공시 목록", 2), "kr-event-docs.yml": ("한국 공시 원문", 2), "kr-filings.yml": ("한국 정기보고서", 2), "kr-all.yml": ("한국 상장사 분기 숫자", 2), "kr-detail.yml": ("한국 자세한 재무", 2),
        "quarterly-kr.yml": ("한국 분기 실적", 2), "kr-text.yml": ("사업보고서 글 변화", 2), "quarterly.yml": ("미국 분기 실적", 4), "fundamentals.yml": ("미국 재무 항목", 4), "sec-fs.yml": ("미국 상장사 재무제표", 4), "sec-filings.yml": ("미국 공시 원문", 4),
        "official.yml": ("공식 지표", 2), "macro.yml": ("옛 지표", 2), "ewhas.yml": ("국제 정세", 1)}


def api(p):
    q = urllib.request.Request(f"https://api.github.com/repos/{R}/{p}", headers={"Accept": "application/vnd.github+json", **({"Authorization": "Bearer " + T} if T else {})})
    with urllib.request.urlopen(q, timeout=30) as r:
        return json.load(r)


def main():
    bad, out = [], ["| 자료 | 마지막 성공 (한국 시각) | 상태 |", "|---|---|---|"]
    for f, (name, days) in JOBS.items():
        if not (Path(".github/workflows") / f).exists():
            continue
        try:
            w = api(f"actions/workflows/{f}/runs?branch=main&status=success&per_page=1")["workflow_runs"]
        except Exception as e:  # noqa: BLE001
            w = None; why = type(e).__name__
        if w is None:
            bad.append(name); out.append(f"| {name} | 확인 못 함 ({why}) | 확인 필요 |"); continue
        if not w:
            out.append(f"| {name} | 아직 | 처음 도는 것을 기다림 |"); continue
        t = dt.datetime.fromisoformat(w[0]["updated_at"].replace("Z", "+00:00")); late = (NOW - t).total_seconds() / 86400 > days
        if late:
            bad.append(name)
        out.append(f"| {name} | {(t + dt.timedelta(hours=9)):%m-%d %H:%M} | {'**멈춤**' if late else '정상'} |")
    p = Path("data/official.json")
    if p.exists() and json.loads(p.read_text()).get("err"):
        e = json.loads(p.read_text())["err"]; bad.append("공식 지표 일부"); out.append(f"| 공식 지표 일부 | {', '.join(e)} | **못 받음** |")
    s = "\n".join(out) + (f"\n\n멈춘 자료: {', '.join(bad)}\n" if bad else "\n\n모두 정상이에요.\n"); print(s)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8").write(s)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
