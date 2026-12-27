#!/bin/bash
# 사업보고서 원문이 새로 왔을 때 명령 하나로: 시험 → 읽기 → 묶기 → 문지기 → 바꿔 끼우기. AI 없음, 3분쯤.
# 쓰기: bash tools/factall.sh <보고서 폴더(corpus/kr)>      재무(prokr.js)와 계약(deal.json.gz)을 먼저 새로 만들어 두세요
# 걸리면 지금 화면 자료는 그대로 둬요. 줄 수가 일부러 달라진 날은 fact-넘김.json 에 까닭을 적고 다시 돌려요
set -euo pipefail
SRC=$(realpath "$1"); SRC0=$SRC; cd "$(dirname "$0")"; NOW=$PWD; PUB=$(realpath ../public); W=$(mktemp -d "$PUB/.fact.XXXX"); trap 'rm -rf "$W"' EXIT
[ "$(ls "$SRC" | wc -l)" -gt 2000 ] || { echo "보고서가 2,000곳도 안 돼요: $SRC"; exit 1; }
export PROKR=$PUB/prokr.js; mkdir "$W/t" "$W/fact"; cp ./*.py ./*.json.gz "$W/t/"; [ -f prorev.json ] && cp prorev.json "$W/t/"; cp 생산-고침.json 다른회사.json 큰고객-손.json 매입-손.json 매출-손.json 점유율-손.json 붙은이름.json 매입-이어.json "$W/t/"; cd "$W/t"
python3 -B newannual.py "$SRC" "${FILINGS:-/tmp/filings-kr}" "$W/src"; SRC=$W/src; python3 -B newannual.py --stub "${FILINGS:-/tmp/filings-kr}" "$W/src"   # 사업보고서를 새로 낸 회사는 새것으로
python3 -B test_prochk.py
python3 -B promake.py "$SRC" make.json.gz; python3 -B probuy.py "$SRC" deal.json.gz buy.json.gz
python3 -B procust.py "$SRC" deal.json.gz cust.json.gz buy.json.gz; python3 -B procomp.py "$SRC" deal.json.gz cust.json.gz comp.json.gz
python3 -B prosaleq.py "${FILINGS:-/tmp/filings-kr}" saleq.json.gz   # 올해 1~9월 제품 표
python3 -B buyq.py "${FILINGS:-/tmp/filings-kr}" deal.json.gz buyq.json.gz   # 올해 1~9월 매입처와 산 금액
python3 -B prokey.py "${FILINGS:-/tmp/filings-kr}" key.json.gz   # 6. 주요계약 표의 상대 (사고파는 계약만)
python3 -B prosale.py "$SRC" sale.json.gz   # 매출 구성과 판매 경로
python3 -B prochsay.py "$SRC" deal.json.gz chsay.json.gz; python3 -B proq3.py q3.json.gz   # 공급망의 빈칸(10% 고객, 글에 적힌 이름, 안 밝힌다는 말)과 올해 1~9월 가동률. FILINGS 의 분기보고서를 읽어요
python3 -B procomp3.py "$SRC" deal.json.gz cust.json.gz comp3.json.gz chsay.json.gz   # 점유율과 경쟁사: 사업보고서 글이 잘려 못 읽은 것을 3분기보고서에서
FACT=$W/fact python3 -B profact.py "$SRC"
python3 -B linecheck.py "$SRC" "$W/fact" --hide || { echo "걸린 줄이 3%를 넘어 지금 자료를 그대로 뒀어요"; exit 1; }
python3 -B progate.py "$PUB/fact" "$W/fact" "$NOW/fact-넘김.json" || { echo "지금 자료를 그대로 뒀어요"; exit 1; }
python3 -B linecheck.py "$SRC" "$W/fact" "$PUB/ask" "${FILINGS:-/tmp/filings-kr}" || { echo "그 줄이 그 말을 하는지 보는 시험에 걸려 지금 자료를 그대로 뒀어요"; exit 1; }
python3 -B test_custago.py "$W/fact" || { echo "큰 고객의 1년 전 값이 다른 고객의 값이거나 한 해 값이라 지금 자료를 그대로 뒀어요"; exit 1; }
cp "$W/fact-감춘줄.json" "$NOW/생산-감춘줄.json"; cp make.json.gz buy.json.gz buyq.json.gz key.json.gz cust.json.gz comp.json.gz chsay.json.gz q3.json.gz sale.json.gz saleq.json.gz comp3.json.gz "$NOW/"; rm -rf "$PUB/.fact.old"; mv "$PUB/fact" "$PUB/.fact.old"; mv "$W/fact" "$PUB/fact"
mkdir -p "${KEEP:-/tmp/fact-앞판}"; tar -czf "${KEEP:-/tmp/fact-앞판}/$(date +%Y%m%d-%H%M).tgz" -C "$PUB/.fact.old" .; rm -rf "$PUB/.fact.old"; ls -1t "${KEEP:-/tmp/fact-앞판}"/*.tgz | tail -n +4 | xargs -r rm --
cd "$NOW"; python3 -B namefix.py; python3 -B onefill.py   # 개요의 빈 매출 비중을 제품 탭의 표로. prointro.py 를 새로 돌린 날도 뒤에 한 번
python3 -B topcust.py   # 가장 큰 고객의 몫 표(topcust.json). 찾기와 질문이 같이 써요
python3 -B profind.py --fact
python3 -B oldco.py "$SRC0"   # 상장이 끝난 회사의 이름표
echo "바꿔 끼웠어요. 앞 판은 ${KEEP:-/tmp/fact-앞판} 에 셋까지. 공시 목록까지 새로 왔으면 profind.py, prosub.py 도 돌려요"
