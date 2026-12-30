#!/bin/bash
# colfill 을 뺀 재무로 빈칸을 다시 세고(colfill.py) 재무를 다시 만든다: bash tools/colrun.sh <보고서 글 폴더>
set -e; cd "$(dirname "$0")/.."; NOCOL=1 python3 -B tools/prokr.py > /dev/null; python3 -B tools/colfill.py "$1"; NOSGA=1 python3 -B tools/prokr.py > /dev/null; python3 -B tools/sgasum.py "$1"; python3 -B tools/prokr.py | grep '같은 줄이나'
