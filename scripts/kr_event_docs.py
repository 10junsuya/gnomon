#!/usr/bin/env python3
"""한국 상장사 공시(주요사항보고 · 거래소공시)의 원문을 글로 받아요 (OpenDART 공개 자료). AI 를 쓰지 않아요.

공급계약 · 시설투자 · 다른 회사 주식 취득 같은 거래소공시는 금액과 상대가 자료로 따로 오지 않아서 원문이 필요해요.
- 모든 회사는 공급계약과 시설투자만(data/kr_event_wide_codes.txt), data/kr_event_doc_codes.txt 의 회사는 알림 말고 모두.
- 대상: $KR_LIST/list/{B,I}-*.json.gz 에 있는 공시. 설명회 안내 같은 알림은 빼요.
- 결과: $KR_OUT/<종목코드>.json.gz  {접수번호: [접수일, 보고서 이름, 글]}. 이미 받은 것은 건너뛰어요. 키는 DART_API_KEY 에서만 읽고 찍지 않아요."""
import concurrent.futures as cf, glob, gzip, json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kr_filings import KEY, body  # noqa: E402

OUT, LIST = os.environ.get("KR_OUT", "/tmp/out/events-doc-kr"), os.environ.get("KR_LIST", "/tmp/out/events-kr")
MAX = int(os.environ.get("KR_CALLS", "2500"))
SKIP = re.compile(r"기업설명회|결산실적공시예고|최대주주등소유주식변동|주주명부폐쇄|주주총회|감사보고서|지배구조보고서|지속가능경영|공정거래자율|기타시장안내|집중일|소속부")


WIDE = re.compile(r"단일판매.?공급계약|신규시설투자")   # 모든 회사에서 가장 먼저 받을 것
MORE = re.compile(r"배당결정|채무보증결정|최대주주.?변경|소각결정|소송등의|전환사채권발행결정|신주인수권부사채권발행|교환사채권발행|유상증자결정|합병결정|분할결정|타법인주식및출자증권(취득|처분|양수|양도)결정|자기주식(취득|처분)|영업정지|유형자산(취득|처분|양수|양도)결정|금전대여|주식교환")   # 그다음, 2025년부터


def wanted(title):
    return not SKIP.search(re.sub(r"\s", "", title))


def main():
    if not KEY:
        print("DART_API_KEY 가 없어요."); return 1
    os.makedirs(OUT, exist_ok=True)
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"); deep = set(open(os.path.join(here, "kr_event_doc_codes.txt")).read().split())
    codes = sorted(deep | set(open(os.path.join(here, "kr_event_wide_codes.txt")).read().split()))
    old = {c: (json.load(gzip.open(p)) if os.path.exists(p := os.path.join(OUT, c + ".json.gz")) else {}) for c in codes}
    first = {}   # 먼저 받을 접수번호(위에서부터). 갈래에 없는 공시도 여기 있으면 받아요
    if os.path.exists(q := os.path.join(here, "kr_event_first.txt")):
        first = {x: i for i, x in enumerate(open(q).read().split())}
    np = os.path.join(OUT, "none.txt"); none = set(open(np).read().split()) if os.path.exists(np) else set()   # OpenDART 에 본문이 없다고 한 접수번호. 두 주 지난 것은 다시 부르지 않아요
    todo = []
    for f in glob.glob(os.path.join(LIST, "list", "[BI]-*.json.gz")):
        todo += [(r[0], r[1], r[2], r[3]) for r in json.load(gzip.open(f)) if r[0] in old and r[2] not in old[r[0]] and r[2] not in none and (r[2] in first or (wanted(r[3]) if r[0] in deep else WIDE.search(t := re.sub(r"\s", "", r[3])) or r[1] >= "2025" and MORE.search(t) and not SKIP.search(t)))]
    todo = sorted(todo, key=lambda r: (-first.get(r[2], 1 << 30), bool(WIDE.search(re.sub(r"\s", "", r[3]))) or r[0] in deep, r[1]), reverse=True); print("남은 공시", len(todo), "이번에", min(MAX, len(todo)), flush=True); todo = todo[:MAX]
    n = {}; full = []; AGO = time.strftime("%Y%m%d", time.gmtime(time.time() - 14 * 86400))

    def one(r):
        if full:                                         # 하루 한도에 닿으면 더 부르지 않아요
            return "한도라서 안 부름"
        try:
            old[r[0]][r[2]] = [r[1], r[3], body(r[2], True)]; return "받음"
        except OverflowError:
            full.append(1); return "하루 한도"
        except LookupError as e:
            if r[1].replace("-", "") < AGO and re.search(r"본문 없음 01[34]", str(e)):
                none.add(r[2])
            return str(e)[:20]
        except Exception as e:                           # 주소에 키가 들어 있을 수 있어서 종류만 적어요
            return "실패 " + type(e).__name__
    with cf.ThreadPoolExecutor(3) as ex:
        for how in ex.map(one, todo):
            n[how] = n.get(how, 0) + 1
    for c, d in old.items():
        if not d:
            continue
        with gzip.open(os.path.join(OUT, c + ".json.gz"), "wt", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False)
    if none:
        open(np, "w").write("\n".join(sorted(none)) + "\n")
    print("공시", len(todo), n, "본문 없음으로 적은 것", len(none))
    return 3 if full else 0 if n.get("받음") or not todo else 1


if __name__ == "__main__":
    sys.exit(main())
