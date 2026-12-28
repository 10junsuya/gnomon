#!/usr/bin/env python3
"""이미 낸 보고서: 마감이 아직 안 왔는데 받아 둔 보고서가 그 기간의 것인 회사 → src/filed.json {종목: 'YYYYMM'}. 다가오는 날에서 뺀다 (유비온 사업보고서, 12월 18일에 냄)
python3 -B tools/filed.py <보고서 원문 폴더>"""
import calendar, datetime, glob, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); F = sys.argv[1] if len(sys.argv) > 1 else '/tmp/ai30/g/fil'; A = datetime.date(2026, 12, 24); O = {}
for f in sorted(glob.glob(F + '/*.txt.gz')):
    with gzip.open(f, 'rt', errors='ignore') as z: h = z.read(300)
    m = re.search(r'=== \S*(사업|분기|반기)보고서 \((\d{4})\.(\d\d)\)', h)
    if not m: continue
    y, mo = int(m[2]), int(m[3]); e = datetime.date(y, mo, calendar.monthrange(y, mo)[1]); d = e + datetime.timedelta(days=90 if m[1] == '사업' else 45)
    while d.weekday() > 4: d += datetime.timedelta(days=1)
    if d > A: O[os.path.basename(f)[:6]] = f'{y}{mo:02d}'
json.dump(O, open(H + '/../src/filed.json', 'w'), separators=(',', ':')); print('마감 전에 이미 낸 보고서', len(O), '곳')
