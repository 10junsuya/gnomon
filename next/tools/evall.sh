#!/bin/bash
# 공시 원문이 새로 왔을 때 명령 하나로: 시험 → 계약 → 회사마다 공시 → 오늘 → (보고서 글) → 문지기 → 바꿔 끼우기. AI 없음, 2분쯤.
# 쓰기: bash tools/evall.sh <git 폴더 또는 events-kr, events-doc-kr 이 든 폴더> [보고서 글 폴더 corpus/kr]
#   git 폴더면 origin/data-events-kr, origin/data-events-doc-kr 를 풀어서 써요. git fetch 는 먼저 해 두세요.
# 걸리면 지금 화면 자료를 그대로 둬요. 끝난 뒤 계약이 바뀌었으니 tools/factall.sh 와 회사 찾기(profind.py)도 돌리세요.
set -euo pipefail
SRC=$(realpath "$1"); TX=${2:+$(realpath "$2")}; cd "$(dirname "$0")"; PUB=$(realpath ../public); W=$(mktemp -d "$PUB/.ev.XXXX"); trap 'rm -rf "$W"' EXIT
if [ ! -d "$SRC/events-kr" ]; then
  mkdir "$W/raw"; for r in events-kr events-doc-kr; do git -C "$SRC" archive "origin/data-$r" "$r" | tar -x -C "$W/raw"; done; SRC=$W/raw
fi
python3 -B test_prodeal.py; python3 -B test_proev.py
python3 -B prodeal.py "$SRC/events-doc-kr" "$W/deal.json.gz"
python3 -B proevx.py "$SRC/events-kr" "$SRC/events-doc-kr" "$W/evx"
python3 -B evdup.py "$W/evx" | cut -c1-200   # 한 일을 고쳐 낸 두 줄을 하나로
python3 -B evmiss.py "$SRC" "$W/evx"   # 본문이 없어 버리던 갈래: 해산, 자본잠식, 자산재평가, 연체, 회계처리 위반, 주식 계약 해제
python3 -B protoday.py "$SRC" "$W/deal.json.gz" "$W/today.js"
[ -z "$TX" ] || python3 -B prodiff.py "$TX" - "$W/txd"
node test_evline.mjs "$W/evx" | tail -2
python3 -B proevgate.py "$PUB" "$W" || { echo "지금 자료를 그대로 뒀어요"; exit 1; }
swap() { [ -e "$W/$1" ] || return 0; rm -rf "$W/old"; [ ! -e "$PUB/$1" ] || mv "$PUB/$1" "$W/old"; mv "$W/$1" "$PUB/$1"; }
swap evx; swap txd; swap today.js; mv "$W/deal.json.gz" deal.json.gz; python3 -B evlink.py; python3 -B evright.py "$SRC"; python3 -B todaysub.py deal.json.gz; python3 -B evbiz.py "$SRC/events-doc-kr" | tail -1; python3 -B evmore.py "$SRC/events-doc-kr"; python3 -B evamt.py "$SRC/events-doc-kr"; python3 -B pledge.py "$SRC/events-doc-kr"; python3 -B people.py "$SRC/events-doc-kr" | head -1; python3 -B evfix4.py "$SRC"; python3 -B capeq.py "$SRC" | head -1; python3 -B evwho.py "$SRC"; python3 -B take.py "$SRC"; python3 -B evpast.py "$SRC"; python3 -B was.py --test; python3 -B was.py; python3 -B evlate.py --test; python3 -B evlate.py "$SRC/events-doc-kr"; python3 -B rumor.py "$SRC/events-doc-kr"; echo "바꿔 끼웠어요"
