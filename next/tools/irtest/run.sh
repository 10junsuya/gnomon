#!/bin/bash
# 실적 발표 준비 시험 모두: bash tools/irtest/run.sh   (회사 2,568곳, 2~3분). 자료나 문장을 고친 뒤 꼭 돌린다
# test_ir 예상 질문의 앞 문장 / test_say 대본 문장 / test_say4 내 4분기 대본에 3분기보고서가 안 섞이나 / test_inside "그 안에서", "여기에는"이라고 말한 금액이 정말 그 줄의 속인가 / test_big 이번 분기의 큰 일을 놓치지 않나 / test_askai 미리 만든 질문의 금액이 표와 같나 / test_cross 같은 숫자를 두 화면이 다르게 말하지 않나 / test_prev 지난 질문 바꾸기 / test_book 엑셀 / test_xl 줄 이름 / askev/test 증거 질문의 꼴
cd "$(dirname "$0")/../.." || exit 1; export IROUT=${IROUT:-/tmp/irtest}; npx vite build --config tools/irtest/vite.config.mjs 2>&1 | grep -iE "error|built"; F=$(ls "$IROUT"/*.*js | head -1); echo '{"type":"module"}' > "$IROUT/package.json"; e=0
for t in test_ir test_guard test_say test_say4 test_inside test_prev test_big test_cross test_askai; do node tools/$t.mjs "$F" || e=1; done; node tools/test_book.mjs | tail -1; [ "${PIPESTATUS[0]}" = 0 ] || e=1; node tools/test_xl.mjs || e=1; node tools/askev/test.mjs "$F" || e=1; exit $e
