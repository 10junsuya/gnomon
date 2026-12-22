"""국제 정세(EWHAS) 실시간 자료 → out/ewhas/*.json (data-live 가지로 올라가요)

키 없이 받을 수 있는 공개 자료만 모아요.
  - 뉴스 사건: GDELT 2.0 (15분마다 나오는 사건 파일, 무력 충돌 계열만)
  - 위성 열 감지: NASA FIRMS (VIIRS 24시간 파일, 관심 지역만)
  - 길목 통항: IMF PortWatch (하루 단위)
  - 군용기: adsb.lol (지금 떠 있는 것의 한 장면)
  - 인공위성 궤도: CelesTrak (6시간에 한 번)
  - 광물 생산 · 매장: USGS 광물 요약 2026 데이터 공개본 (퍼블릭 도메인, 30일에 한 번)
  - 정부 발표: 대만 국방부(중국군 일일 활동 수치), 일본 통합막료감부(보도 발표 목록), 영국 국방부 소식 — 3시간에 한 번

원칙
  - 지어내지 않아요. 받은 값만 넣고, 실패한 출처는 지난 자료를 그대로 두고 status.json에 오류를 적어요.
  - 뉴스 사건은 기계가 기사에서 뽑은 것이라 틀릴 수 있어요. 앱에서는 '보도 기준'으로 표시해요.
  - 자주 바뀌는 큰 파일이라 main이 아니라 data-live 가지에 한 번에 덮어써요(기록이 쌓이지 않게).
"""
import csv
import datetime as dt
import email.utils
import time
import html
import re
import io
import json
import sys
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out" / "ewhas"
PREV = ROOT / "prev" / "ewhas"
UA = {"User-Agent": "gnomon/0.1 (+github.com/10junsuya/gnomon)"}
UTC = dt.timezone.utc

# 사안별 관심 구역 [서, 남, 동, 북]
BOX = {
    "ukr": [22, 44, 41, 53],
    "lev": [33.5, 29, 37, 34.5],     # 가자 · 레바논 국경 · 서안
    "irn": [44, 23, 64, 40],
    "red": [32, 10, 50, 22],          # 홍해 · 예멘
    "sdn": [21, 8, 39, 23],
    "twn": [116, 20, 124, 27],
    "kor": [123, 33, 132, 43],
    "scs": [105, 4, 122, 22],
}
# 위성 열 감지를 볼 구역 (앞에 있는 구역이 먼저 잡혀요)
FIRE_BOX = {
    "ukr": BOX["ukr"],
    "lev": [33.5, 29, 37.5, 37.5],    # 이스라엘 · 가자 · 서안 · 레바논 · 시리아 서부
    "sdn": [21, 10.5, 39, 23],         # 수단 (남쪽은 건기 화전이 섞여요)
    "me": [37.5, 12, 64, 40],          # 이라크 · 이란 · 걸프 · 아라비아반도 · 예멘
}
# 같은 자리에서 여러 날 계속 잡히는 열은 유전 불꽃 · 공장일 가능성이 커요. 지우지 않고 '며칠 잡혔는지'를 붙여요.
PERSIST_DAYS = 4

EVENTS_V = 2
EVENT_HOURS = 48
FIRE_DAYS = 7
MAX_EVENTS = 6000
MAX_FIRES = 30000


def now():
    return dt.datetime.now(UTC)


def raw(url, timeout=60, tries=1):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(10)


def load(name, default):
    p = PREV / name
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return default


def save(name, obj):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def which_box(lon, lat, boxes=None):
    boxes = boxes or BOX
    for k in boxes:
        w, s, e, n = boxes[k]
        if w <= lon <= e and s <= lat <= n:
            return k
    return ""


# ---------------------------------------------------------------- GDELT
# GDELT 2.0 사건 파일 칸 번호 (61칸, 탭 구분)
G_A1, G_A2 = 6, 16
G_ROOT, G_NMENT, G_NART = 28, 31, 33
G_GEOTYPE, G_GEONAME, G_GEOCC, G_LAT, G_LON = 51, 52, 53, 56, 57
G_ADDED, G_URL = 59, 60
ROOTS = {"18", "19", "20"}            # 폭행 · 교전 · 대량 폭력
ROOT_KO = {"18": "공격", "19": "교전", "20": "대량 폭력"}


def gdelt_rows(blob):
    """zip 안의 CSV에서 무력 충돌 계열 · 도시 단위 위치만 꺼내요."""
    out = []
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        name = z.namelist()[0]
        text = z.read(name).decode("utf-8", "replace")
    for line in text.splitlines():
        c = line.split("\t")
        if len(c) < 61 or c[G_ROOT] not in ROOTS:
            continue
        if c[G_GEOTYPE] not in ("3", "4"):   # 도시 단위만 (나라 · 주 중심점은 버려요)
            continue
        try:
            lat, lon = float(c[G_LAT]), float(c[G_LON])
            nart, nment = int(c[G_NART] or 0), int(c[G_NMENT] or 0)
        except ValueError:
            continue
        out.append({"lat": lat, "lon": lon, "root": c[G_ROOT], "a1": c[G_A1][:40], "a2": c[G_A2][:40],
                    "place": c[G_GEONAME][:60], "cc": c[G_GEOCC], "t": c[G_ADDED][:12], "n": nart, "m": nment,
                    "url": c[G_URL][:300]})
    return out


def slots(n):
    t = now().replace(second=0, microsecond=0)
    t -= dt.timedelta(minutes=t.minute % 15 + 15)   # 방금 끝난 칸은 아직 안 올라왔을 수 있어요
    return [(t - dt.timedelta(minutes=15 * i)).strftime("%Y%m%d%H%M%S") for i in range(n)]


def collect_events():
    prev = load("events.json", {})
    if prev.get("v") != EVENTS_V:          # 저장 형식이 바뀌면 지난 것을 버리고 하루치를 다시 받아요
        prev = {}
    done = set(prev.get("done", []))
    ev = {tuple(e[:4]): e for e in prev.get("events", []) if len(e) >= 12}   # (lat, lon, 날짜, 종류) → 줄
    daily = prev.get("daily", {})                             # 사안 → 날짜 → 건수
    want = [s for s in slots(12 if done else 96) if s not in done]
    got = miss = 0
    for s in reversed(want):
        try:
            rows = gdelt_rows(raw(f"http://data.gdeltproject.org/gdeltv2/{s}.export.CSV.zip"))
        except Exception:
            miss += 1
            continue
        got += 1
        done.add(s)
        for r in rows:
            b = which_box(r["lon"], r["lat"])
            if not b:                      # 관심 구역 밖의 '싸움'은 정치 기사 등 잡음이 대부분이라 버려요
                continue
            day = r["t"][:8]
            key = (round(r["lat"], 2), round(r["lon"], 2), day, r["root"])
            e = ev.get(key)
            if e is None:
                # [lat, lon, 날짜, 종류, 시각, 기사 수, 장소, 주체1, 주체2, 대표 기사, 대표 기사의 기사 수]
                ev[key] = [key[0], key[1], day, r["root"], r["t"], r["n"], r["place"], r["a1"], r["a2"], r["url"], r["n"], b]
            else:
                e[5] += r["n"]
                e[4] = max(e[4], r["t"])
                if r["n"] > e[10]:
                    e[9], e[10], e[7], e[8] = r["url"], r["n"], r["a1"], r["a2"]
            daily.setdefault(b, {})
            daily[b][day] = daily[b].get(day, 0) + 1
    cut = (now() - dt.timedelta(hours=EVENT_HOURS)).strftime("%Y%m%d%H%M")
    keep = [e for e in ev.values() if e[4] >= cut]
    keep.sort(key=lambda e: -e[5])
    keep = keep[:MAX_EVENTS]
    dcut = (now() - dt.timedelta(days=8)).strftime("%Y%m%d")
    daily = {k: {d: n for d, n in v.items() if d >= dcut} for k, v in daily.items()}
    save("events.json", {
        "v": EVENTS_V, "asof": now().isoformat(timespec="seconds"),
        "source": "GDELT 2.0 Event Database (gdeltproject.org)",
        "note": "기사에서 기계가 뽑은 사건이에요. 보도 기준이며, 비유로 쓴 '싸움' 같은 잘못 뽑힌 것도 섞여 있어요.",
        "window_hours": EVENT_HOURS, "kinds": ROOT_KO,
        "cols": ["lat", "lon", "day", "kind", "last", "articles", "place", "actor1", "actor2", "url", "_top", "box"],
        "boxes": BOX,
        "events": keep, "daily": daily, "done": sorted(done)[-400:],
    })
    if not got and want:
        raise RuntimeError(f"새 파일 {len(want)}개를 하나도 못 받았어요")
    return {"new_files": got, "missed": miss, "events": len(keep)}


# ---------------------------------------------------------------- FIRMS
FIRMS_BASE = "https://firms.modaps.eosdis.nasa.gov/data/active_fire/"
FIRMS = [("N20", FIRMS_BASE + "noaa-20-viirs-c2/csv/J1_VIIRS_C2_Global_{w}.csv"),
         ("N21", FIRMS_BASE + "noaa-21-viirs-c2/csv/J2_VIIRS_C2_Global_{w}.csv")]
FIRES_V = 2


def collect_fires():
    prev = load("fires.json", {})
    if prev.get("v") != FIRES_V:
        prev = {}
    fires = {tuple(f[:4]): f for f in prev.get("fires", [])}
    # 쌓인 날이 모자라면(처음이거나 구역을 넓힌 직후) 7일치 파일로 한 번에 채워요
    window = "24h" if len({f[2] for f in fires.values()}) >= 5 else "7d"
    n = total = 0
    errs = []
    for sat, url in FIRMS:
        try:
            text = raw(url.format(w=window), timeout=240).decode("utf-8", "replace")
        except Exception as e:
            errs.append(f"{sat}: {type(e).__name__}")
            continue
        for r in csv.DictReader(io.StringIO(text)):
            total += 1
            try:
                lat, lon = float(r["latitude"]), float(r["longitude"])
            except (KeyError, ValueError):
                continue
            b = which_box(lon, lat, FIRE_BOX)
            if not b or r.get("confidence", "") in ("low", "l"):
                continue
            key = (round(lat, 3), round(lon, 3), r.get("acq_date", ""), r.get("acq_time", ""))
            try:
                frp = round(float(r.get("frp") or 0), 1)
            except ValueError:
                frp = 0
            fires[key] = [key[0], key[1], key[2], key[3], frp, r.get("daynight", ""), b, sat, 1]
            n += 1
    if not total:
        raise RuntimeError("받은 줄이 없어요 " + ", ".join(errs))
    cut = (now() - dt.timedelta(days=FIRE_DAYS)).strftime("%Y-%m-%d")
    keep = [f for f in fires.values() if f[2] >= cut]
    cells = {}
    for f in keep:                       # 약 1km 칸마다 며칠 잡혔는지 세요
        cells.setdefault((round(f[0], 2), round(f[1], 2)), set()).add(f[2])
    for f in keep:
        f[8:] = [len(cells[(round(f[0], 2), round(f[1], 2))])]
    if len(keep) > MAX_FIRES:            # 넘치면 계속 타는 곳의 약한 것부터 덜어요
        keep.sort(key=lambda f: (f[8] >= PERSIST_DAYS, -f[4]))
        keep = keep[:MAX_FIRES]
    keep.sort(key=lambda f: (f[2], f[3]))
    by_box = {}
    for f in keep:
        by_box[f[6]] = by_box.get(f[6], 0) + 1
    save("fires.json", {
        "v": FIRES_V, "asof": now().isoformat(timespec="seconds"),
        "source": "NASA FIRMS, VIIRS 375m (NOAA-20 · NOAA-21)",
        "note": "위성이 잡은 열이에요. 전투와 무관한 화재(농지 · 산불 · 공장 · 유전 불꽃)도 섞여 있어요. days는 같은 자리에서 잡힌 날 수예요.",
        "boxes": FIRE_BOX, "persist_days": PERSIST_DAYS,
        "window_days": FIRE_DAYS, "cols": ["lat", "lon", "date", "time_utc", "frp", "daynight", "box", "sat", "days"],
        "fires": keep,
    })
    steady = sum(1 for f in keep if f[8] >= PERSIST_DAYS)
    return {"file": window, "rows_read": total, "matched": n, "fires": len(keep), "by_box": by_box, "steady": steady, "errors": errs}


# ---------------------------------------------------------------- PortWatch
PW = "https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Chokepoints_Data/FeatureServer/0"


PW_COLS = ["n_total", "n_tanker", "n_container", "n_dry_bulk", "capacity", "capacity_tanker"]
PW_DAYS = 400


PW_HOURS = 24      # 하루 단위 자료라 하루에 한 번만 받아요 (IMF 자동 내려받기 조건 · 부담 줄이기, 12-21)


def collect_chokepoints():
    prev = load("chokepoints.json", {})
    try:
        age = (now() - dt.datetime.fromisoformat(prev["asof"])).total_seconds() / 3600
    except Exception:
        age = 1e9
    if age < PW_HOURS and prev.get("ports"):
        save("chokepoints.json", prev)
        return {"kept": True, "age_hours": round(age, 1), "latest": prev.get("latest")}
    old = prev.get("ports") if prev.get("cols") == ["date"] + PW_COLS else None
    since = (now() - dt.timedelta(days=45 if old else PW_DAYS)).strftime("%Y-%m-%d")
    ports, offset, latest = {}, 0, ""
    for _ in range(12):
        q = urllib.parse.urlencode({"where": f"date >= DATE '{since}'", "outFields": "date,portid,portname," + ",".join(PW_COLS),
                                    "orderByFields": "date DESC", "resultOffset": offset, "resultRecordCount": 2000,
                                    "returnGeometry": "false", "f": "json"})
        for wait in (65, 125, 185, 0):       # 429 는 모두가 같이 쓰는 분당 한도 — 안내대로 1분 넘게 기다렸다 다시
            j = json.loads(raw(PW + "/query?" + q, timeout=90))
            if (j.get("error") or {}).get("code") != 429 or not wait:
                break
            time.sleep(wait)
        if "error" in j:
            raise RuntimeError(str(j["error"])[:200])
        feats = j.get("features", [])
        for f in feats:
            a = f.get("attributes", {})
            d = a.get("date")
            if isinstance(d, (int, float)):
                d = dt.datetime.fromtimestamp(d / 1000, UTC).strftime("%Y-%m-%d")
            if not d or not a.get("portname"):
                continue
            latest = max(latest, d)
            ports.setdefault(a["portname"], []).append([d] + [a.get(c) for c in PW_COLS])
        offset += len(feats)
        if not feats or not j.get("exceededTransferLimit"):
            break
    if not ports:
        raise RuntimeError("받은 줄이 없어요")
    if old:
        first = (now() - dt.timedelta(days=PW_DAYS)).strftime("%Y-%m-%d")
        for name in set(old) | set(ports):
            days = {r[0]: r for r in old.get(name, []) if r[0] >= first}
            days.update({r[0]: r for r in ports.get(name, [])})
            ports[name] = list(days.values())
    for v in ports.values():
        v.sort()
    save("chokepoints.json", {
        "asof": now().isoformat(timespec="seconds"),
        "source": "IMF PortWatch, Daily Chokepoints Data (IMF · University of Oxford)",
        "note": "선박 위치 신호로 추정한 하루 통항 수예요. 보통 5~7일 늦게 나와요.",
        "cols": ["date"] + PW_COLS, "latest": latest, "ports": ports,
    })
    return {"ports": len(ports), "rows": offset, "latest": latest}


# ---------------------------------------------------------------- 군용기
def collect_mil():
    j = json.loads(raw("https://api.adsb.lol/v2/mil"))
    ac = []
    for a in j.get("ac", []):
        lat, lon = a.get("lat"), a.get("lon")
        if lat is None or lon is None:
            continue
        ac.append([round(lat, 3), round(lon, 3), (a.get("flight") or "").strip(), a.get("t") or "", a.get("r") or "",
                   a.get("alt_baro") if isinstance(a.get("alt_baro"), (int, float)) else None,
                   a.get("gs"), a.get("track"), a.get("hex") or ""])
    save("mil.json", {
        "asof": now().isoformat(timespec="seconds"),
        "source": "adsb.lol (ODbL)",
        "note": "위치 신호를 켠 군용기만 보여요. 30분마다 찍은 한 장면이에요.",
        "cols": ["lat", "lon", "callsign", "type", "reg", "alt_ft", "speed_kt", "track", "hex"],
        "aircraft": ac,
    })
    return {"aircraft": len(ac)}


# ---------------------------------------------------------------- 인공위성 궤도
TLE_GROUPS = ["stations", "starlink", "gnss", "military", "resource"]
TLE_HOURS = 6      # 궤도 값은 하루 몇 번만 바뀌어요. CelesTrak에 부담을 주지 않게 6시간에 한 번만 받아요.


def sat_owners(groups, prev):
    """위성마다 소유국 부호(CelesTrak 위성 목록의 OWNER 칸). {NORAD 번호: 부호}. 못 받으면 지난번 것을 써요."""
    want = set()
    for t in groups.values():
        for line in t.splitlines():
            if line.startswith("1 "):
                want.add(line[2:7].strip().lstrip("0"))
    try:
        rows = csv.DictReader(io.StringIO(raw("https://celestrak.org/pub/satcat.csv", timeout=120).decode("utf-8", "replace")))
        out = {}
        for r in rows:
            n = (r.get("NORAD_CAT_ID") or "").strip().lstrip("0")
            if n in want and (r.get("OWNER") or "").strip():
                out[n] = r["OWNER"].strip()
        if not out:
            raise ValueError("소유국 칸을 못 찾았어요")
        return out
    except Exception:
        return prev


def collect_tle():
    prev = load("tle.json", {})
    try:
        age = (now() - dt.datetime.fromisoformat(prev["asof"])).total_seconds() / 3600
    except Exception:
        age = 1e9
    if age < TLE_HOURS and prev.get("groups"):
        save("tle.json", prev)
        return {"kept": True, "age_hours": round(age, 1), "sats": {g: t.count("\n") // 3 for g, t in prev["groups"].items()}}
    groups, errs = dict(prev.get("groups", {})), []
    for g in TLE_GROUPS:
        try:
            t = raw(f"https://celestrak.org/NORAD/elements/gp.php?GROUP={g}&FORMAT=tle", timeout=90).decode("utf-8", "replace")
            lines = [x.rstrip() for x in t.splitlines() if x.strip()]
            if len(lines) < 3 or not lines[1].startswith("1 ") or not lines[2].startswith("2 "):
                raise ValueError("궤도 값 형식이 아니에요")
            groups[g] = "\n".join(lines) + "\n"
        except Exception as e:
            errs.append(f"{g}: {type(e).__name__}")
    if not groups:
        raise RuntimeError("하나도 못 받았어요 " + ", ".join(errs))
    owners = sat_owners(groups, prev.get("owners", {}))
    save("tle.json", {
        "asof": now().isoformat(timespec="seconds"),
        "source": "CelesTrak (celestrak.org), 미국 우주군 공개 궤도 값",
        "note": "궤도 값으로 지금 위치를 계산해요. 몇 km의 오차가 있고, 기밀 위성은 없어요.",
        "groups": groups,
        "owners": owners,
    })
    return {"sats": {g: t.count("\n") // 3 for g, t in groups.items()}, "owners": len(owners), "errors": errs}



# ---------------------------------------------------------------- 정부 발표
# 숫자 · 날짜 · 제목 · 원문 링크만 모아요. 본문 글은 옮기지 않아요(앱에서는 우리 말 요약 + 원문 링크).
#   대만 국방부: 정부 자료 개방 허가(OGDL-Taiwan-1.0) — 출처 표시
#   일본 통합막료감부: 공공데이터 이용규약(PDL1.0) — 출처 표시, 가공했으면 가공했다고 표시
#   영국 국방부(gov.uk): Open Government Licence v3 — 출처 표시
GOV_HOURS = 3        # 정부 누리집에 부담을 주지 않게 3시간에 한 번만 받아요
GOV_DAYS = 120       # 이만큼 지난 기록은 버려요
GOV_V = 8            # 2: 한국 국방부 → 미국 · 영국 국방부 (출처가 바뀌면 바로 다시 받게)
TWN_RSS = "https://air.mnd.gov.tw/EN/WebInfo/RSS.aspx"
JPN_PRESS = "https://www.mod.go.jp/js/press/index.html"
# 미국 국방부(war.gov) RSS 는 GitHub 서버에서 받으면 403 으로 막혀요(12-21 확인) — 막힘을 우회하지 않고 뺐어요.
# 대신 미군 공식 배포처 DVIDS 의 공개 뉴스 RSS (최근 10건, 키 필요 없음)를 받아요.
USA_RSS = "https://www.dvidshub.net/rss/news"
# 한국 국방부 보도자료: 받아 두지만, 쓰기 전에 미국 측 정보와 대조해서 맞을 때만 씀 (12-21 준수 님 결정)
KOR_RSS = "https://www.mnd.go.kr/bbs/mnd/13000005/rssList.do?row=50"
KOR_KEYS = ("북한", "북 ", "미사일", "발사", "도발", "군사분계선", "MDL", "NLL", "침범", "합참", "합동참모", "무인기", "오물", "풍선", "포격", "사격", "방공식별구역", "KADIZ", "영공", "핵협의", "NCG", "한미 국방장관", "안보협의회의")
GBR_ATOM = "https://www.gov.uk/search/news-and-communications.atom?organisations%5B%5D=ministry-of-defence"
WATCH = ("north korea", "dprk", "china", "prc", "taiwan", "iran", "russia", "ukraine", "houthi", "red sea", "hormuz",
         "israel", "gaza", "lebanon", "syria", "strike", "missile", "drone", "sanction", "export control", "deploy", "korea", "japan", "philippine")
JPN_TAGS = [("中国", "china"), ("ロシア", "russia"), ("北朝鮮", "nk"), ("艦艇", "ship"), ("軍機", "aircraft"), ("無人機", "drone"),
            ("ミサイル", "missile"), ("緊急発進", "scramble"), ("弾道", "missile"), ("空母", "carrier"), ("海警", "coastguard")]


def _text(x):
    """HTML 조각 → 맨 글자 (태그 · 엔티티 제거, 빈칸 정리)"""
    x = html.unescape(html.unescape(x or ""))
    x = re.sub(r"<[^>]+>", " ", x)
    return re.sub(r"\s+", " ", x).strip()


def _rss_items(xml_text):
    """정부 누리집 RSS 는 형식이 들쭉날쭉해서 XML 해석기 대신 item 단위로 뽑아요."""
    out = []
    for blk in re.findall(r"<item>(.*?)</item>", xml_text, flags=re.S):
        def tag(t):
            m = re.search(rf"<{t}>(.*?)</{t}>", blk, flags=re.S)
            v = m.group(1) if m else ""
            m2 = re.match(r"\s*<!\[CDATA\[(.*)\]\]>\s*$", v, flags=re.S)
            return m2.group(1) if m2 else v
        out.append({k: tag(k) for k in ("title", "link", "description", "pubDate")})
    return out


TWN_PAT = {
    "aircraft": r"(\d+)\s+sorties?\s+of\s+PLA\s+aircraft",
    "ships": r"(\d+)\s+PLAN\s+(?:ships?|vessels?)",
    "official": r"(\d+)\s+official\s+ships?",
    "balloons": r"(\d+)\s+(?:PRC\s+)?balloons?",
}


def parse_twn(items):
    rows = []
    for it in items:
        t = _text(it["title"])
        if not t.lower().startswith("pla activities"):
            continue
        body = _text(it["description"])
        m = re.match(r"(\d{4})-(\d{2})-(\d{2})", it["pubDate"].strip())
        if not m:
            continue
        r = {"date": "-".join(m.groups())}
        for k, pat in TWN_PAT.items():
            mm = re.search(pat, body, flags=re.I)
            r[k] = int(mm.group(1)) if mm else None
        if r["aircraft"] is None and re.search(r"no\s+PLA\s+aircraft", body, flags=re.I):
            r["aircraft"] = 0
        mm = re.search(r"(\d+)\s+out\s+of\s+(?:the\s+)?(\d+)\s+sorties\s+entered", body, flags=re.I)
        ma = re.search(r"\bAll\s+(\d+)\s+sorties\s+entered", body, flags=re.I)
        r["adiz"] = int(mm.group(1)) if mm else (int(ma.group(1)) if ma else (0 if r["aircraft"] == 0 else None))
        mz = re.search(r"entered\s+Taiwan\S*\s+(.+?)\s+ADIZ", body, flags=re.I)
        r["zones"] = [re.sub(r"^and\s+", "", z.strip()) for z in re.split(r",\s*|\s+and\s+", mz.group(1)) if z.strip()] if mz else []
        rows.append(r)
    return rows


def _real_date(d):
    """달력에 있는 날짜이고 앞날(이틀 넘게)이 아닌가 — 누리집에 남은 시험용 줄을 거르려고"""
    try:
        return dt.date.fromisoformat(d) <= now().date() + dt.timedelta(days=2)
    except ValueError:
        return False


def parse_jpn(page):
    rows, seen = [], set()
    for href, text in re.findall(r'<a[^>]+href="([^"]*?/js/pdf/\d{4}/p\d{8}_\d+\.pdf)"[^>]*>(.*?)</a>', page, flags=re.S):
        m = re.search(r"/p(\d{4})(\d{2})(\d{2})_(\d+)\.pdf", href)
        url = urllib.parse.urljoin(JPN_PRESS, href)
        if url in seen or not _real_date("-".join(m.groups()[:3])):
            continue
        seen.add(url)
        title = _text(text)
        title = re.sub(r"^\s*\d{4}年\s*\d{1,2}月\s*\d{1,2}日\s*(公表)?\s*", "", title).strip()
        rows.append({"date": f"{m.group(1)}-{m.group(2)}-{m.group(3)}", "title": title, "url": url,
                     "tags": sorted({v for k, v in JPN_TAGS if k in title})})
    return rows


def _rss_date(v):
    v = (v or "").strip()
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", v)
    if m:
        return "-".join(m.groups())
    try:
        return email.utils.parsedate_to_datetime(v).astimezone(UTC).strftime("%Y-%m-%d")
    except Exception:
        return ""


def parse_feed(text, base):
    """RSS(item) 이나 Atom(entry) → 날짜 · 제목 · 링크 · 지켜볼 낱말 여부"""
    rows = []
    for it in _rss_items(text):
        rows.append((it["title"], it["link"], it["pubDate"]))
    for blk in re.findall(r"<entry>(.*?)</entry>", text, flags=re.S):
        t = re.search(r"<title[^>]*>(.*?)</title>", blk, flags=re.S)
        l = re.search(r'<link[^>]*href="([^"]+)"', blk)
        u = re.search(r"<(?:updated|published)>(.*?)</", blk, flags=re.S)
        rows.append((t.group(1) if t else "", l.group(1) if l else "", u.group(1) if u else ""))
    out = []
    for title, link, date in rows:
        t, d = _text(title), _rss_date(date)
        if not t or not d:
            continue
        out.append({"date": d, "title": t, "url": urllib.parse.urljoin(base, _text(link)), "watch": any(k in t.lower() for k in WATCH)})
    return out


def parse_kor(text):
    out = []
    for r in parse_feed(text, "https://www.mnd.go.kr/"):
        t = r["title"].rstrip("}").strip()
        out.append({"date": r["date"], "title": t, "url": r["url"], "watch": any(k in t for k in KOR_KEYS),
                    "checked": False})   # 미국 측 정보와 대조하기 전
    return out


def _merge(old, new, key):
    keep = (now() - dt.timedelta(days=GOV_DAYS)).strftime("%Y-%m-%d")
    by = {key(r): r for r in old}
    by.update({key(r): r for r in new})          # 새로 받은 값이 이겨요 (대만 수치가 고쳐지면 반영)
    return sorted((r for r in by.values() if r["date"] >= keep and _real_date(r["date"])), key=lambda r: (r["date"], key(r)), reverse=True)


def collect_gov():
    prev = load("gov.json", {})
    try:
        age = (now() - dt.datetime.fromisoformat(prev["asof"])).total_seconds() / 3600
    except Exception:
        age = 1e9
    if age < GOV_HOURS and prev.get("feeds") and prev.get("v") == GOV_V:
        save("gov.json", prev)
        return {"kept": True, "age_hours": round(age, 1)}
    feeds, errs, got = dict(prev.get("feeds", {})), [], {}
    jobs = [
        ("twn", lambda: parse_twn(_rss_items(raw(TWN_RSS).decode("utf-8", "replace"))), lambda r: r["date"]),
        ("jpn", lambda: parse_jpn(raw(JPN_PRESS).decode("utf-8", "replace")), lambda r: r["url"]),
        ("usa", lambda: parse_feed(raw(USA_RSS).decode("utf-8", "replace"), "https://www.dvidshub.net/"), lambda r: r["url"]),
        ("kor", lambda: parse_kor(raw(KOR_RSS, timeout=90, tries=3).decode("utf-8", "replace")), lambda r: r["url"]),
        ("gbr", lambda: parse_feed(raw(GBR_ATOM).decode("utf-8", "replace"), "https://www.gov.uk/"), lambda r: r["url"]),
    ]
    for name, fn, key in jobs:
        try:
            rows = fn()
            if not rows:
                raise ValueError("받은 줄이 없어요 (형식이 바뀌었을 수 있어요)")
            feeds[name] = _merge(feeds.get(name, []), rows, key)
            got[name] = len(rows)
        except Exception as e:
            errs.append(f"{name}: {type(e).__name__}: {e}"[:160])
    for r in feeds.get("kor", []):           # 이번에 못 받았어도 쌓아 둔 줄의 표시는 지금 낱말로
        r["watch"] = any(k in r["title"] for k in KOR_KEYS)
    if not got:
        raise RuntimeError("하나도 못 받았어요 " + " | ".join(errs))
    save("gov.json", {
        "v": GOV_V,
        "asof": now().isoformat(timespec="seconds"),
        "source": {"twn": "중화민국 국방부(대만) 공군사령부 RSS, PLA activities — OGDL-Taiwan-1.0",
                   "jpn": "일본 방위성 통합막료감부 보도 발표 — 公共データ利用規約(PDL1.0)",
                   "usa": "미국 국방부 DVIDS 뉴스 RSS — 미국 정부 저작물(퍼블릭 도메인)",
                   "kor": "대한민국 국방부 보도자료 RSS — 공공누리 제1유형 자료. 앱에 쓰기 전에 미국 측 정보(DVIDS · 미국 국방부)와 대조해서 맞을 때만 씀 (checked=false 는 대조 전)",
                   "gbr": "영국 국방부 gov.uk 소식 — Open Government Licence v3.0"},
        "note": "숫자 · 제목 · 날짜 · 원문 링크만이에요. 대만 수치는 그날 오전 6시까지 24시간 기준이에요.",
        "cols": {"twn": ["date", "aircraft", "adiz", "zones", "ships", "official", "balloons"],
                 "jpn": ["date", "title", "url", "tags"], "usa": ["date", "title", "url", "watch"], "kor": ["date", "title", "url", "watch", "checked"], "gbr": ["date", "title", "url", "watch"]},
        "feeds": feeds,
    })
    return {"got": got, "kept_rows": {k: len(v) for k, v in feeds.items()}, "errors": errs}


# ---------------------------------------------------------------- 광물 (USGS)
# USGS Mineral Commodity Summaries 2026 데이터 공개본 (DOI 10.5066/P1WKQ63T, 미국 정부 저작물 · 퍼블릭 도메인)
# 파일 이름 · 칸 구성을 아직 못 봐서, 먼저 CSV 를 원문 그대로 받아 두고 다음 단계에서 지도용으로 다듬어요.
USGS_ITEM = "696a75d5d4be0228872d3bf8"
USGS_DAYS = 30
USGS_MAX = 12_000_000
USGS_V = 2          # 2: 글자 깨짐 고침(cp1252) + 나라별 생산 · 매장 표(minerals.json)


def _dec(b):
    for enc in ("utf-8-sig", "cp1252"):
        try:
            return b.decode(enc)
        except UnicodeDecodeError:
            pass
    return b.decode("utf-8", "replace")


def _num(v):
    v = (v or "").strip().replace(",", "")
    try:
        return float(v)
    except ValueError:
        return None


def usgs_world(csv_text):
    """MCS 표 → {광물: {unit, prod: {해: {나라: 값}}, res: {해: {나라: 값}}}}. W(비공개) · — (없음)은 None 으로 남겨요."""
    out = {}
    for r in csv.DictReader(io.StringIO(csv_text)):
        sec, stat = (r.get("Section") or ""), (r.get("Statistics") or "")
        if not sec.startswith("World") or stat not in ("Production", "Reserves"):
            continue
        c = out.setdefault(r["Commodity"].strip(), {"unit": (r.get("Unit") or "").strip(), "detail": {}, "prod": {}, "res": {}})
        k = "prod" if stat == "Production" else "res"
        det = (r.get("Statistics_detail") or "").split(":")[0].strip()
        c["detail"].setdefault(k, det)
        if det != c["detail"][k]:
            continue        # 한 광물에 여러 종류(광산 · 정련)가 있으면 처음 것만 (섞지 않게)
        raw_v = (r.get("Value") or "").strip()
        c[k].setdefault(r["Year"].strip(), {})[r["Country"].strip()] = _num(raw_v) if raw_v not in ("W",) else "W"
    return out


def _sb(path):
    return json.loads(raw("https://www.sciencebase.gov/catalog/" + path, timeout=90))


def collect_usgs():
    prev = load("minerals_usgs.json", {})
    try:
        age = (now() - dt.datetime.fromisoformat(prev["asof"])).total_seconds() / 86400
    except Exception:
        age = 1e9
    if age < USGS_DAYS and prev.get("files") and prev.get("v") == USGS_V:
        save("minerals_usgs.json", prev)
        old = PREV / "minerals.json"
        if old.exists():
            (OUT / "minerals.json").write_bytes(old.read_bytes())
        return {"kept": True, "age_days": round(age, 1), "files": len(prev["files"])}
    items = [_sb(f"item/{USGS_ITEM}?format=json&fields=title,files,hasChildren")]
    if items[0].get("hasChildren"):
        kids = _sb(f"items?parentId={USGS_ITEM}&format=json&max=50&fields=title,files")
        items += kids.get("items", [])
    files, total, skipped = {}, 0, []
    for it in items:
        for f in it.get("files", []) or []:
            name, url = f.get("name", ""), f.get("url") or f.get("downloadUri") or ""
            if not name.lower().endswith(".csv") or not url:
                continue
            body = _dec(raw(url, timeout=120))
            if total + len(body) > USGS_MAX:
                skipped.append(name)
                continue
            files[name] = {"item": it.get("title", ""), "csv": body}
            total += len(body)
    if not files:
        raise RuntimeError("CSV 파일을 못 찾았어요 (항목 %d개)" % len(items))
    world = {}
    for name, f in files.items():
        if "Commodities_Data" in name:
            world = usgs_world(f["csv"])
    save("minerals.json", {
        "asof": now().isoformat(timespec="seconds"),
        "source": "U.S. Geological Survey, Mineral Commodity Summaries 2026 (퍼블릭 도메인)",
        "note": "나라별 생산 · 매장. 'W' 는 회사 비밀이라 USGS 가 숫자를 안 밝힌 것, null 은 값 없음이에요.",
        "commodities": world,
    })
    save("minerals_usgs.json", {
        "v": USGS_V,
        "asof": now().isoformat(timespec="seconds"),
        "source": "U.S. Geological Survey, 2026, Mineral Commodity Summaries 2026 data release, https://doi.org/10.5066/P1WKQ63T (퍼블릭 도메인)",
        "note": "CSV 원문 그대로예요. 지도에 쓰기 전에 칸을 다듬어야 해요.",
        "files": files, "skipped": skipped,
    })
    return {"files": len(files), "bytes": total, "commodities": len(world), "skipped": skipped[:5]}

# ---------------------------------------------------------------- 실행
SOURCES = [("events", collect_events, "events.json"), ("fires", collect_fires, "fires.json"),
           ("chokepoints", collect_chokepoints, "chokepoints.json"), ("mil", collect_mil, "mil.json"),
           ("tle", collect_tle, "tle.json"), ("gov", collect_gov, "gov.json"),
           ("usgs", collect_usgs, "minerals_usgs.json")]


def selftest():
    """칸 번호가 맞는지 가짜 한 줄로 확인해요 (실제 자료 아님)."""
    c = [""] * 61
    c[G_A1], c[G_A2], c[G_ROOT], c[G_NMENT], c[G_NART] = "TESTA", "TESTB", "19", "7", "3"
    c[G_GEOTYPE], c[G_GEONAME], c[G_GEOCC], c[G_LAT], c[G_LON] = "4", "Testville", "ZZ", "48.5", "35.1"
    c[G_ADDED], c[G_URL] = "20260101001500", "https://example.invalid/a"
    skip = list(c)
    skip[G_GEOTYPE] = "1"
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("x.export.CSV", "\t".join(c) + "\n" + "\t".join(skip) + "\n")
    rows = gdelt_rows(buf.getvalue())
    assert len(rows) == 1 and rows[0]["place"] == "Testville" and rows[0]["n"] == 3, rows
    assert which_box(35.1, 48.5) == "ukr" and which_box(0, 0) == ""
    assert len(slots(3)) == 3 and slots(3)[0] > slots(3)[2]
    # 정부 발표 해석 (가짜 줄, 실제 형식을 본떠서)
    twn = _rss_items('<rss><channel><item><title><![CDATA[PLA activities in the waters and airspace around Taiwan Dec. 19 2026]]></title><link></link>'
                     '<description><![CDATA[&lt;p&gt;&lt;strong&gt;2.PLA activities:&lt;/strong&gt;&lt;br /&gt; 2 sorties of PLA aircraft, 5 PLAN ships and 1 official ship '
                     'operating around Taiwan were detected as of 6 a.m. (UTC+8) today. 1 out of 2 sorties entered Taiwan&amp;rsquo;s southwestern ADIZ.&lt;/p&gt;]]></description>'
                     '<pubDate>2026-12-19 00:00</pubDate></item><item><title><![CDATA[PLA activities in the waters and airspace around Taiwan Dec. 20 2026]]></title>'
                     '<description><![CDATA[5 PLAN ships and 1 official ship operating around Taiwan were detected. Illustration of flight path is not provided due to no PLA aircraft operating]]></description>'
                     '<pubDate>2026-12-20 00:00</pubDate></item><item><title><![CDATA[ROCAF Chief Presides]]></title><description>x</description><pubDate>2026-12-19 00:00</pubDate></item></channel></rss>')
    t = parse_twn(twn)
    assert len(t) == 2 and t[0]["aircraft"] == 2 and t[0]["ships"] == 5 and t[0]["official"] == 1 and t[0]["adiz"] == 1, t
    assert parse_twn(_rss_items('<item><title>PLA activities x</title><description>All 3 sorties entered Taiwan’s northern, southwestern, and eastern ADIZ. 3 sorties of PLA aircraft</description><pubDate>2026-12-18 00:00</pubDate></item>'))[0]["zones"] == ["northern", "southwestern", "eastern"]
    assert t[0]["zones"] == ["southwestern"] and t[1]["aircraft"] == 0 and t[1]["adiz"] == 0 and t[1]["ships"] == 5, t
    j = parse_jpn('<li><a href="/js/pdf/2026/p20261217_01.pdf"><time>2026年12月17日</time><span>公表</span><h5>中国軍機の動向について（Y-9）</h5></a></li>'
                  '<li><a href="/js/pdf/2026/p20261216_01.pdf" target="_blank">2026年12月16日 公表<br>ロシア海軍艦艇の動向について</a></li>')
    assert len(j) == 2 and j[0]["date"] == "2026-12-17" and j[0]["title"].startswith("中国軍機") and j[0]["url"].startswith("https://www.mod.go.jp/js/pdf/"), j
    assert j[0]["tags"] == ["aircraft", "china"] and j[1]["tags"] == ["russia", "ship"], j
    u = parse_feed('<rss><channel><item><title>Statement on North Korea Missile Launch</title><link>https://www.war.gov/News/Releases/Release/Article/1/</link>'
                   '<pubDate>Fri, 01 May 2026 21:14:40 GMT</pubDate></item></channel></rss>', "https://www.war.gov/")
    assert u == [{"date": "2026-05-01", "title": "Statement on North Korea Missile Launch", "url": "https://www.war.gov/News/Releases/Release/Article/1/", "watch": True}], u
    assert _real_date("2026-12-21") and not _real_date("2027-01-00") and not _real_date("2999-01-01")
    assert parse_jpn('<a href="/js/pdf/2027/p20270100_01.pdf">x</a>') == []
    k = parse_kor('<rss><channel><item><title><![CDATA[합참, 북한 탄도미사일 발사 관련 발표}]]></title><link>/bbs/mnd/13000005/1.do</link>'
                  '<pubDate>Mon, 21 Dec 2026 01:00:00 GMT</pubDate></item></channel></rss>')
    assert k == [{"date": "2026-12-21", "title": "합참, 북한 탄도미사일 발사 관련 발표", "url": "https://www.mnd.go.kr/bbs/mnd/13000005/1.do", "watch": True, "checked": False}], k
    g = parse_feed('<feed xmlns="http://www.w3.org/2005/Atom"><entry><id>x</id><updated>2026-12-17T15:25:14+00:00</updated>'
                   '<link rel="alternate" type="text/html" href="https://www.gov.uk/government/news/a"/><title>New powers to defeat hostile drones</title></entry></feed>', "https://www.gov.uk/")
    assert g == [{"date": "2026-12-17", "title": "New powers to defeat hostile drones", "url": "https://www.gov.uk/government/news/a", "watch": True}], g
    w = usgs_world("MCS chapter,Section,Commodity,Country,Statistics,Statistics_detail,Unit,Year,Value,Notes\n"
                   "x,World Mine Production and Reserves,Lithium,Chile,Production,Mine production,metric tons,2025,\"56,000\",\n"
                   "x,World Mine Production and Reserves,Lithium,United States,Production,Mine production,metric tons,2025,W,\n"
                   "x,World Mine Production and Reserves,Lithium,World total,Reserves,Reserves: rounded,metric tons,2025,\"37,000,000\",\n")
    assert w["Lithium"]["prod"]["2025"] == {"Chile": 56000.0, "United States": "W"} and w["Lithium"]["res"]["2025"]["World total"] == 37e6, w
    assert _dec("–".encode("cp1252")) == "–"
    print("selftest ok")


def main():
    if "--selftest" in sys.argv:
        return selftest()
    OUT.mkdir(parents=True, exist_ok=True)
    status = {"asof": now().isoformat(timespec="seconds"), "sources": {}}
    for name, fn, fname in SOURCES:
        try:
            status["sources"][name] = {"ok": True, **fn()}
        except Exception as e:  # 한 출처가 실패해도 나머지는 계속 받아요
            status["sources"][name] = {"ok": False, "error": f"{type(e).__name__}: {e}"[:300]}
            old = PREV / fname
            if old.exists() and not (OUT / fname).exists():
                (OUT / fname).write_bytes(old.read_bytes())   # 지난 자료 유지
        print(name, status["sources"][name])
    save("status.json", status)
    if not any(s["ok"] for s in status["sources"].values()):
        sys.exit("모든 출처가 실패했어요")


if __name__ == "__main__":
    main()
