#!/bin/bash
# 상황 장부와 그것을 읽는 질문을 한 번에 다시 만들고 시험해요.  bash tools/projb/all.sh
# 원문(data-filings-kr), 공시(data-events-doc-kr), prokr.js, deal.json.gz 가 바뀌면 이것을 돌려요. 하나라도 떨어지면 멈춰요.
set -e; cd "$(dirname "$0")/../.."
python3 tools/projb/make.py            # public/jb/*.js, src/jbidx.js
python3 tools/projb/test.py            # 만드는 쪽 시험
node tools/projb/read_t.mjs            # 읽는 쪽 시험 (개요, 질문, 대본)
python3 tools/askev/build.py           # public/ask/*.js
python3 tools/askev/test.py
