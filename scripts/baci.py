"""나라별 수출 품목(프랑스 국제경제연구소 CEPII 의 BACI, Etalab 2.0: 출처를 적으면 어떤 쓰임이든 된다)을 네 자리 품목으로 줄인다."""
import urllib.request, re, zipfile, csv, io, json, collections, sys, time, os
OUT = "/tmp/out/econ"; os.makedirs(OUT, exist_ok=True)
H = {"User-Agent": "Mozilla/5.0 (Gnomon; +https://github.com/10junsuya/gnomon)"}
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=600)
p = get("https://www.cepii.fr/DATA_DOWNLOAD/baci/doc/baci_webpage.html").read().decode("utf-8", "replace")
L = sorted(set(re.findall(r'BACI_HS22_V\d+[a-z]?\.zip', p))); print(L)
v = L[-1] if L else "BACI_HS22_V202601.zip"
u = "https://www.cepii.fr/DATA_DOWNLOAD/baci/data/" + v; print(u)
with get(u) as r, open("/tmp/b.zip", "wb") as f:
    while (b := r.read(1 << 22)): f.write(b)
print(os.path.getsize("/tmp/b.zip")); z = zipfile.ZipFile("/tmp/b.zip"); N = z.namelist(); print(N)
rd = lambda n: csv.DictReader(io.TextIOWrapper(z.open(n), "utf-8", errors="replace"))
iso = {r["country_code"]: r["country_iso3"] for r in rd(next(n for n in N if "country" in n))}
W = "USA CHN DEU JPN GBR IND FRA ITA CAN BRA ESP KOR AUS MEX IDN TUR SAU CHE NLD VNM CHL PER TWN".split() + ["S19"]
Y = sorted(n for n in N if re.search(r"_Y\d{4}_", n))[-2:]; O = {}
for n in Y:
    y = re.search(r"_Y(\d{4})_", n)[1]; S = collections.defaultdict(float); T = collections.defaultdict(float)
    for r in rd(n):
        c = iso.get(r["i"])
        if c in W: k = r["k"].strip().zfill(6)[:4]; x = float(r["v"]); S[c, k] += x; T[c] += x
    for (c, k), x in S.items(): O.setdefault(c, {}).setdefault(k, {})[y] = round(x / 1000, 1)
    for c, x in T.items(): O.setdefault(c, {}).setdefault("all", {})[y] = round(x / 1000, 1)
json.dump({"at": time.strftime("%Y-%m-%d"), "file": v, "y": [re.search(r"_Y(\d{4})_", n)[1] for n in Y], "c": O}, open(f"{OUT}/baci.json", "w"), separators=(",", ":")); print(os.path.getsize(f"{OUT}/baci.json"))
