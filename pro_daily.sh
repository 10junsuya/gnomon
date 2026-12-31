#!/bin/bash
# Pro 화면이 쓰는 자료(prokr, today, find, fact)를 새로 만든다. AI 없음.
# 쓰는 법: bash pro_daily.sh <공개 저장소를 받은 폴더> <일할 폴더>
# 공개 저장소에는 data-events-kr, data-events-doc-kr 가지가 origin/ 으로 받아져 있어야 한다.
set -euo pipefail
G=$(realpath "$1"); W=$2; E=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$W/next/public/fact" "$W/data" "$W/in"; W=$(realpath "$W")
cp -r "$E/pro/tools" "$W/next/"; rm -rf "$W/data/kr"; ln -s "$G/data/kr" "$W/data/kr"
git -C "$G" archive origin/data-events-doc-kr events-doc-kr | tar -x -C "$W/in"
cd "$W/next"
python3 tools/prodeal.py "$W/in/events-doc-kr" "$W/in/deal.json.gz"; cp "$W/in/deal.json.gz" tools/deal.json.gz
python3 tools/prokr.py
python3 tools/profact.py "$E/corpus/kr"
python3 tools/profind.py "$E/corpus/kr" "$G"
python3 tools/protoday.py "$G" "$W/in/deal.json.gz"
ls -la public | tail -8
