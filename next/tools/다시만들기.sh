#!/bin/bash
# 데스크 자료를 차례대로 다시 만들어요. AI 없음, 바깥 요청 없음, 15분쯤.
# 쓰기: bash tools/다시만들기.sh <사업보고서 글 폴더(corpus/kr)> <보고서 원문 폴더[:폴더…]> [공시 폴더(events-kr, events-doc-kr 이 든 곳) 또는 git 폴더]
#   보고서 원문은 <종목코드>.txt.gz. 폴더가 여럿이면 앞에 적은 것이 먼저예요. 글을 복사하지 않고 이름만 이어요(링크).
#   예: bash tools/다시만들기.sh /tmp/ai-j13/corpus/kr /tmp/filings-kr:/tmp/qkr/quarter-kr /tmp/evk/src
# 차례 (앞의 것이 뒤의 바탕이라 바꾸면 안 돼요)
#   ① evall   공시 → 계약(deal.json.gz), 회사마다 공시(evx), 오늘(today.js)
#   ② fiscal  결산 달이 12월이 아닌 회사의 분기를 달력에 맞추기 → fy.json, last3 원문에서 채울 3분기와 다른 돈 → last3.json, consol 별도로 받았지만 연결이 있는 곳 → consol.json, prosrc 원문의 누적 설비투자와 잔액 → prosrc.json, prior 분기보고서에 다시 적은 1년 전 손익 → prior.json
#   ③ prokr ↔ prioryear   재무 → 앞 해 칸 → 재무. 둘이 서로의 답을 쓰므로 더 바뀌지 않을 때까지(많아야 여섯 번)
#   ④ prosga  판관비를 견줄 수 없는 때, prointro 회사 소개
#   ⑤ factall 생산, 매입, 고객, 점유율 (줄마다 원문과 맞추고, 걸린 줄은 감추고, 3%를 넘으면 멈춤)
#             그 뒤 chainmore 가린 고객의 이름(글로만 적힌 10% 고객은 custsaid.txt), custtab 매출처 표의 고객과 최대주주·같은 그룹, whatis 뜻 모를 이름의 풀이와 하는 일(whathand.txt), vsmore 비교할 회사(하는 일이 다른 짝은 vsdiff.txt)
#   ⑥ projb   상황 장부, proopw 영업이익이 어디서 움직였나(판관비 항목)
#   ⑦ askev   질문의 증거 (새 분기 가동률과 부문 포함), probelow 영업이익 아래 줄, askfit 업종 말이 보고서와 맞나, whyq 과징금·손상·금융사 손익·1년 안에 갚을 빚, bigev 이번 분기의 큰 일(evx 와 fact 가 새것이어야 함), segnet AI 질문의 부문 매출을 표와 같은 값으로
#   ⑧ 시험
# 어느 하나가 떨어지면 거기서 멈추고, 그 단계의 앞 판을 그대로 둬요. 중간부터 하려면: FROM=5 bash tools/다시만들기.sh …
set -euo pipefail
[ $# -ge 2 ] || { sed -n 3,6p "$0"; exit 1; }
BK=$(realpath "$1"); T=$(cd "$(dirname "$0")" && pwd); N=$(dirname "$T"); PUB=$N/public; FROM=${FROM:-1}
W=$(mktemp -d "$PUB/.re.XXXX"); trap 'rm -rf "$W"' EXIT; mkdir "$W/in"; cd "$W/in"
[ "$(df -Pm "$PUB" | awk 'NR==2{print $4}')" -gt 400 ] || { echo "디스크가 400MB도 안 남았어요"; exit 1; }
IFS=: read -ra D <<< "$2"; for ((i=${#D[@]}-1; i>=0; i--)); do d=$(realpath "${D[i]}"); find "$d" -maxdepth 1 -name '*.txt.gz' -print0 | xargs -0 ln -sf -t .; done
export FILINGS=$W/in CORPUS=$BK; if [ -d "${3:-}/events-doc-kr" ]; then export EVDOC=$(realpath "$3")/events-doc-kr; elif [ -d /tmp/evk/src/events-doc-kr ]; then set -- "$1" "$2" /tmp/evk/src; export EVDOC=$(realpath "$3")/events-doc-kr; echo "공시 폴더를 안 줘서 $3 를 써요"; fi; cd "$N"; echo "보고서 원문 $(ls "$W/in" | wc -l)곳"
step() { [ "$FROM" -le "$1" ] && echo "── $1. $2 ($(date +%H:%M:%S))"; }
swap() { rm -rf "$PUB/.old"; [ ! -e "$PUB/$1" ] || mv "$PUB/$1" "$PUB/.old"; mv "$W/$1" "$PUB/$1"; rm -rf "$PUB/.old"; }
idx() { python3 - "$1" "$2" "$3" "$4" <<'P'
import os, sys
d, f, n, s = sys.argv[1:]; C = sorted(x[:-3] for x in os.listdir(d) if x.endswith('.js') and x[0].isdigit())
open(f, 'w', encoding='utf-8').write(f"// {s}\nexport const {n} = new Set(('{' '.join(C)}').split(' '));\n")
P
}
if step 1 "공시와 계약" && [ $# -ge 3 ]; then bash tools/evall.sh "$3"; fi
if step 2 "다시 적은 1년 전 손익"; then cp tools/prior.json "$W/prior0"; python3 -B tools/fiscal.py "$FILINGS" "$BK"; python3 -B tools/last3.py "$FILINGS"; python3 -B tools/consol.py "$FILINGS"; python3 -B tools/prosrc.py "$FILINGS"; python3 -B tools/prokr.py > "$W/log"; python3 -B tools/prior.py "$FILINGS"; python3 - "$W/prior0" tools/prior.json <<'P' || { cp "$W/prior0" tools/prior.json; exit 1; }
import json, sys
a, b = (len(json.load(open(p))) for p in sys.argv[1:]); print('읽힌 회사', a, '→', b); sys.exit(b < .95 * a and '줄어서 멈춤')
P
fi
if step 3 "재무와 앞 해"; then
  cp "$PUB/prokr.js" "$W/prokr0"; cp tools/prior-year.json "$W/py0"; back() { cp "$W/prokr0" "$PUB/prokr.js"; cp "$W/py0" tools/prior-year.json; echo "재무를 앞 판으로 되돌렸어요"; exit 1; }
  python3 -B tools/prokr.py > "$W/log" || back; ok=
  for i in 1 2 3 4 5 6; do
    h=$(md5sum < "$PUB/prokr.js"); echo "$h" >> "$W/seen"; cp tools/prior-year.json "$W/py1"
    python3 -B tools/prioryear.py "$BK" "$FILINGS" > "$W/log" || back; EVSRC=${3:-/tmp/evk/src} python3 -B tools/q4basis.py > "$W/log4" || back; python3 -B tools/prokr.py > "$W/log2" || back; n=$(md5sum < "$PUB/prokr.js")
    [ "$h" != "$n" ] || { ok=1; break; }
    # 두 답 사이를 오가면(한두 회사의 칸 하나가 서로를 기다릴 때) 원문 칸을 더 많이 찾은 쪽으로 정해요
    if grep -qF "$n" "$W/seen"; then [ "$(stat -c %s "$W/py1")" -le "$(stat -c %s tools/prior-year.json)" ] || { cp "$W/py1" tools/prior-year.json; python3 -B tools/prokr.py > "$W/log2" || back; }; echo "두 답을 오가서 더 많이 찾은 쪽으로 정했어요"; ok=1; break; fi
  done
  if [ -n "$ok" ]; then echo "$i번 돌려 정해졌어요"; else echo "여섯 번을 돌려도 아직 바뀌어요"; back; fi; head -5 "$W/log2" | cut -c1-200; python3 -B tools/prokr_check.py | tail -3 || back
  python3 -B tools/insrev.py "$FILINGS" | tail -1; python3 -B tools/notekind.py "$FILINGS" > "$W/log3" || back; head -1 "$W/log3"; python3 -B tools/prosplit.py "$FILINGS" ${EVDOC:+"$EVDOC"} | tail -1; for x in finop bigitem shortdebt opcost; do python3 -B tools/$x.py "$FILINGS" > "$W/log3" || back; head -1 "$W/log3" | cut -c1-200; done; python3 -B tools/owetab.py "$FILINGS" || back; for x in reit9 cfore reval; do python3 -B tools/$x.py "$FILINGS" | head -1; done; bash tools/colrun.sh "$FILINGS" || back; python3 -B tools/once9.py --test; python3 -B tools/once9.py "$FILINGS"; python3 -B tools/longdebt.py --test; python3 -B tools/longdebt.py "$FILINGS"; python3 -B tools/stake.py --test; python3 -B tools/stake.py "$FILINGS"   # 한 번뿐인 돈(주석과 현금흐름표). 보험사의 매출 자리, 속이 다른 매출과 재고
  python3 -B tools/test_acctfill.py "$FILINGS" | tail -5 || back   # 두뇌가 읽은 줄로 채운 칸(acctfill.json)이 원문과 같은지
  python3 -B tools/test_unit.py "$FILINGS" | tail -5 || back   # 화면의 3분기 숫자가 원문과 같은 돈, 같은 단위인지 모든 회사
fi
if step 4 "판관비, 소개"; then python3 -B tools/prosga.py; python3 -B tools/prointro.py "$BK"; python3 -B tools/test_intro.py; python3 -B tools/ownsay.py "$FILINGS"; EVL=${3:-/tmp/evk/src}/events-kr/list; [ ! -d "$EVL" ] || { python3 -B tools/prostate.py "$FILINGS" "$EVL"; node tools/test_state.mjs; [ ! -d "${EVDOC:-}" ] || { python3 -B tools/nowbig.py "$FILINGS" "$EVDOC" "$(dirname "$EVL")"; python3 -B tools/newco.py "$FILINGS" "$EVDOC"; FILINGS="$FILINGS" node tools/test_newco.mjs; python3 -B tools/livefil.py "$FILINGS"; python3 -B tools/filed.py "$FILINGS"; python3 -B tools/live.py "$(dirname "$EVDOC")"; python3 -B tools/cbleft.py; python3 -B tools/evnow.py --test; python3 -B tools/evnow.py "$(dirname "$EVDOC")"; node tools/test_live.mjs | tail -1; python3 -B tools/bigafter.py "$FILINGS"; python3 -B tools/ma25.py "$FILINGS"; python3 -B tools/newfac.py "$EVDOC"; python3 -B tools/setup.py "$EVDOC"; python3 -B tools/kinev.py "$FILINGS" "$EVDOC"; python3 -B tools/evmore.py "$EVDOC" | tail -1; python3 -B tools/evamt.py "$EVDOC"; python3 -B tools/pledge.py "$EVDOC"; python3 -B tools/people.py "$EVDOC" | head -1; node tools/test_people.mjs | tail -1; node tools/test_bigafter.mjs | tail -1; python3 -B tools/mktdate.py "$(dirname "$EVDOC")"; python3 -B tools/mergedate.py "$(dirname "$EVDOC")"; python3 -B tools/was.py --test; python3 -B tools/was.py; python3 -B tools/evlate.py --test; python3 -B tools/evlate.py "$EVDOC"; python3 -B tools/rumor.py "$EVDOC"; python3 -B tools/evpast.py --test; python3 -B tools/evpast.py "$(dirname "$EVDOC")"; node tools/test_mktday.mjs | tail -1; node tools/test_nowbig.mjs; }; }; node tools/test_first.mjs | tail -1; fi
if step 5 "사업보고서의 표"; then bash tools/factall.sh "$BK"; python3 -B tools/factfix.py; python3 -B tools/whosefix.py; python3 -B tools/unitfix.py; python3 -B tools/supfix.py; python3 -B tools/prodtidy.py "$FILINGS"; python3 -B tools/supcol.py "$FILINGS"; python3 -B tools/custname.py; python3 -B tools/segcol.py "$FILINGS"; python3 -B tools/n9ofix.py "$FILINGS"; python3 -B tools/lasttot.py "$FILINGS"; python3 -B tools/ratefix.py "$FILINGS"; python3 -B tools/whosefix.py; python3 -B tools/ratecap.py "$FILINGS" | tail -1; python3 -B tools/dealhid.py; python3 -B tools/bigcust9.py "$FILINGS"; python3 -B tools/orders.py "$FILINGS"; python3 -B tools/chainmore.py "$FILINGS" | tail -1; python3 -B tools/custwas.py "$FILINGS"; python3 -B tools/topcust.py; python3 -B tools/custtab.py "$FILINGS" | tail -1; python3 -B tools/profind.py --fact | tail -1; python3 -B tools/whatis.py "$FILINGS" "$BK"; python3 -B tools/vsweight.py; python3 -B tools/vsmore.py; fi
if step 6 "상황 장부"; then
  cp -r "$PUB/jb" "$W/jb"; JBOUT=$W/jb python3 -B tools/projb/make.py; python3 -B tools/projb/test.py; swap jb; node tools/jbexact.mjs; python3 -B tools/probelow.py "$FILINGS"; python3 -B tools/bigmove.py "$FILINGS" | cut -c1-200; python3 -B tools/bigmove.py --test "$FILINGS" | tail -1 || back; python3 -B tools/roll.py "$FILINGS" | tail -1; python3 -B tools/easyq.py; python3 -B tools/resplit.py "$FILINGS"; python3 -B tools/fxtab.py "$FILINGS" | tail -1; python3 -B tools/proopw.py "$FILINGS"; node tools/test_opw.mjs | tail -2; node tools/test_nicname.mjs | tail -1; python3 -B tools/proni.py "$FILINGS"; python3 -B tools/inside.py "$FILINGS"; python3 -B tools/proof.py; idx "$PUB/jb" src/jbidx.js JBED "tools/projb/make.py 가 만든다. 상황 장부가 있는 회사"
fi
if step 7 "질문의 증거"; then
  mkdir "$W/ask"; ASKOUT=$W/ask python3 -B tools/askev/build.py | tail -1; ASKOUT=$W/ask python3 -B tools/askev/test.py; ASKOUT=$W/ask python3 -B tools/askev/test_seg.py; swap ask; python3 -B tools/askrate.py; idx "$PUB/ask" src/askidx.js ASKED "tools/askev/build.py 가 만든다. 분기보고서까지 읽은 회사"
  python3 -B tools/probelow.py "$FILINGS"; python3 -B tools/askfit.py | tail -1; python3 -B tools/delist.py; python3 -B tools/dealfix.py; IR=$(mktemp -d /tmp/irfit.XXXX); IROUT=$IR npx vite build --config tools/irtest/vite.config.mjs >/dev/null 2>&1; echo '{"type":"module"}' > "$IR/package.json"; node tools/askfit.mjs "$IR/entry.js" | tail -1; python3 -B tools/whyq.py "$FILINGS"; python3 -B tools/evdeal.py | tail -1; python3 -B tools/guar.py | tail -1; python3 -B tools/parent.py "$FILINGS"; python3 -B tools/custprev.py "$FILINGS"; node tools/bigev.mjs "$IR/entry.js" | tail -1; [ ! -d "${EVDOC:-}" ] || for z in burnk inkin relsub; do python3 -B tools/$z.py "$EVDOC" | tail -1; done; [ ! -d "${EVDOC:-}" ] || python3 -B tools/asktold.py "$EVDOC" | tail -1; python3 -B tools/share.py "$FILINGS" | tail -1; rm -rf "$IR" /tmp/askfit.jsonl; python3 -B tools/askev/segnet.py
fi
python3 -B tools/glue.py
if step 8 "시험"; then export AOUT=$W/ab; NOEVTOP=1 bash tools/audit/dump.sh "$W/d.gz" | tail -1; python3 -B tools/inrow.py "$W/d.gz" "$FILINGS"; [ "$(grep -l '"n1":1' "$PUB"/jb/*.js | wc -l)" -gt 250 ] || { echo "한 번뿐인 돈이 없다는 표시(n1)가 250곳도 안 돼요: inrow.py 가 안 돌았어요"; exit 1; }; node tools/evtop.mjs "$W/d.gz"; bash tools/audit/dump.sh "$W/d.gz" | tail -1; OUT="$W" EVSRC="$(dirname "${EVDOC:-/tmp/evk/src/x}")" python3 -B tools/audit/h.py "$W/d.gz" || { echo "감사기 H 가 0이 아니에요"; exit 1; }; OUT="$W" python3 -B tools/audit/i.py "$W/d.gz" || { echo "감사기 I 가 0이 아니에요"; exit 1; }; OUT="$W" EVSRC="$(dirname "${EVDOC:-/tmp/evk/src/x}")" python3 -B tools/audit/m.py "$W/d.gz" || { echo "감사기 M 이 0이 아니에요"; exit 1; }; rm -rf "$W/ab" "$W/d.gz"; for t in test_evtop test_mktsay test_mate; do node tools/$t.mjs | tail -1; done; python3 -B tools/test_debttab.py "$FILINGS" | tail -3; python3 -B tools/finetab.py --test; python3 -B tools/samenum.py --test; node tools/projb/read_t.mjs | tail -2; for t in test_prior test_delta test_indnow test_mine test_terms; do node tools/$t.mjs | tail -2; done; OV=$(mktemp -d /tmp/over.XXXX); IRENTRY=over.jsx IROUT=$OV npx vite build --config tools/irtest/vite.config.mjs >/dev/null 2>&1; echo '{"type":"module"}' > "$OV/package.json"; for t in test_tidy test_why test_fold; do node --max-old-space-size=1800 tools/$t.mjs "$OV/over.js" | tail -3; done; rm -rf "$OV"; fi
echo "다 됐어요 ($(date +%H:%M:%S)). 화면은 따로 묶어요: flock /tmp/ai30/build.lock bash /tmp/pb.sh"
