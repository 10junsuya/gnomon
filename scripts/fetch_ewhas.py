"""국제 정세(EWHAS) 실시간 자료 → out/ewhas/*.json (data-live 가지로 올라가요)

키 없이 받을 수 있는 공개 자료만 모아요.
  - 뉴스 사건: GDELT 2.0 (15분마다 나오는 사건 파일, 무력 충돌 계열만)
  - 위성 열 감지: NASA FIRMS (VIIRS 24시간 파일, 관심 지역만)
  - 길목 통항: IMF PortWatch (하루 단위)
  - 군용기: adsb.lol (지금 떠 있는 것의 한 장면)

원칙
  - 지어내지 않아요. 받은 값만 넣고, 실패한 출처는 지난 자료를 그대로 두고 status.json에 오류를 적어요.
  - 뉴스 사건은 기계가 기사에서 뽑은 것이라 틀릴 수 있어요. 앱에서는 '보도 기준'으로 표시해요.
  - 자주 바뀌는 큰 파일이라 main이 아니라 data-live 가지에 한 번에 덮어써요(기록이 쌓이지 않게).
"""
import csv
import datetime as dt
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
FIRE_BOX = ("ukr", "lev", "sdn")      # 유전 불꽃이 많은 걸프는 빼요

EVENT_HOURS = 48
FIRE_DAYS = 7
MAX_EVENTS = 6000
MAX_FIRES = 15000


def now():
    return dt.datetime.now(UTC)


def raw(url, timeout=60):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def load(name, default):
    p = PREV / name
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return default


def save(name, obj):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def which_box(lon, lat, keys=None):
    for k in (keys or BOX):
        w, s, e, n = BOX[k]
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
    done = set(prev.get("done", []))
    ev = {tuple(e[:4]): e for e in prev.get("events", [])}   # (lat, lon, 날짜, 종류) → 줄
    daily = prev.get("daily", {})                             # 사안 → 날짜 → 건수
    want = [s for s in slots(12 if done else 24) if s not in done]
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
            day = r["t"][:8]
            key = (round(r["lat"], 2), round(r["lon"], 2), day, r["root"])
            e = ev.get(key)
            if e is None:
                # [lat, lon, 날짜, 종류, 시각, 기사 수, 장소, 주체1, 주체2, 대표 기사, 대표 기사의 기사 수]
                ev[key] = [key[0], key[1], day, r["root"], r["t"], r["n"], r["place"], r["a1"], r["a2"], r["url"], r["n"]]
            else:
                e[5] += r["n"]
                e[4] = max(e[4], r["t"])
                if r["n"] > e[10]:
                    e[9], e[10], e[7], e[8] = r["url"], r["n"], r["a1"], r["a2"]
            b = which_box(r["lon"], r["lat"])
            if b:
                daily.setdefault(b, {})
                daily[b][day] = daily[b].get(day, 0) + 1
    cut = (now() - dt.timedelta(hours=EVENT_HOURS)).strftime("%Y%m%d%H%M")
    keep = [e for e in ev.values() if e[4] >= cut]
    keep.sort(key=lambda e: -e[5])
    keep = keep[:MAX_EVENTS]
    dcut = (now() - dt.timedelta(days=8)).strftime("%Y%m%d")
    daily = {k: {d: n for d, n in v.items() if d >= dcut} for k, v in daily.items()}
    save("events.json", {
        "asof": now().isoformat(timespec="seconds"),
        "source": "GDELT 2.0 Event Database (gdeltproject.org)",
        "note": "기사에서 기계가 뽑은 사건이에요. 보도 기준이며 틀릴 수 있어요.",
        "window_hours": EVENT_HOURS, "kinds": ROOT_KO,
        "cols": ["lat", "lon", "day", "kind", "last", "articles", "place", "actor1", "actor2", "url", "_top"],
        "events": keep, "daily": daily, "done": sorted(done)[-400:],
    })
    if not got and want:
        raise RuntimeError(f"새 파일 {len(want)}개를 하나도 못 받았어요")
    return {"new_files": got, "missed": miss, "events": len(keep)}


# ---------------------------------------------------------------- FIRMS
FIRMS = "https://firms.modaps.eosdis.nasa.gov/data/active_fire/suomi-npp-viirs-c2/csv/SUOMI_VIIRS_C2_Global_24h.csv"


def collect_fires():
    prev = load("fires.json", {})
    fires = {tuple(f[:4]): f for f in prev.get("fires", [])}
    text = raw(FIRMS, timeout=120).decode("utf-8", "replace")
    n = 0
    for r in csv.DictReader(io.StringIO(text)):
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
        fires[key] = [key[0], key[1], key[2], key[3], frp, r.get("daynight", ""), b]
        n += 1
    cut = (now() - dt.timedelta(days=FIRE_DAYS)).strftime("%Y-%m-%d")
    keep = sorted((f for f in fires.values() if f[2] >= cut), key=lambda f: (f[2], f[3]))[-MAX_FIRES:]
    save("fires.json", {
        "asof": now().isoformat(timespec="seconds"),
        "source": "NASA FIRMS, VIIRS (Suomi NPP) 375m",
        "note": "위성이 잡은 열이에요. 전투와 무관한 화재(농지 · 산불 · 공장)도 섞여 있어요.",
        "window_days": FIRE_DAYS, "cols": ["lat", "lon", "date", "time_utc", "frp", "daynight", "box"],
        "fires": keep,
    })
    return {"in_boxes_today": n, "fires": len(keep)}


# ---------------------------------------------------------------- PortWatch
PW = "https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Chokepoints_Data/FeatureServer/0"


def collect_chokepoints():
    meta = json.loads(raw(PW + "?f=json"))
    fields = meta.get("fields", [])
    date_f = next((f["name"] for f in fields if f.get("type") == "esriFieldTypeDate"), None)
    if not date_f:
        raise RuntimeError("날짜 칸을 못 찾았어요")
    q = urllib.parse.urlencode({"where": "1=1", "outFields": "*", "orderByFields": f"{date_f} DESC",
                                "resultRecordCount": 2000, "returnGeometry": "false", "f": "json"})
    j = json.loads(raw(PW + "/query?" + q, timeout=90))
    if "error" in j:
        raise RuntimeError(str(j["error"])[:200])
    rows = []
    for f in j.get("features", []):
        a = f.get("attributes", {})
        d = a.get(date_f)
        if isinstance(d, (int, float)):
            a[date_f] = dt.datetime.fromtimestamp(d / 1000, UTC).strftime("%Y-%m-%d")
        rows.append({k: v for k, v in a.items() if v is not None and not k.lower().startswith(("objectid", "shape"))})
    if not rows:
        raise RuntimeError("받은 줄이 없어요")
    save("chokepoints.json", {
        "asof": now().isoformat(timespec="seconds"),
        "source": "IMF PortWatch, Daily Chokepoints Data (IMF · University of Oxford)",
        "note": "선박 위치 신호로 추정한 하루 통항 수예요. 보통 5~7일 늦게 나와요.",
        "date_field": date_f, "fields": {f["name"]: f.get("alias", "") for f in fields}, "rows": rows,
    })
    return {"rows": len(rows), "latest": rows[0].get(date_f)}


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


# ---------------------------------------------------------------- 실행
SOURCES = [("events", collect_events, "events.json"), ("fires", collect_fires, "fires.json"),
           ("chokepoints", collect_chokepoints, "chokepoints.json"), ("mil", collect_mil, "mil.json")]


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
