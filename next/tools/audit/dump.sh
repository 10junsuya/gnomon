#!/bin/bash
# 화면 글 뽑기: bash tools/audit/dump.sh <나갈 파일.gz> [종목…]
cd "$(dirname "$0")/../.."; export AOUT=${AOUT:-/tmp/ai30/w51/b}; [ -n "$KEEP" ] || { rm -f $AOUT/*.js; nice npx vite build --config tools/audit/vite.config.mjs 2>&1 | grep -iE "error|unexpected|built"; }; ls $AOUT/*.js >/dev/null || exit 1; echo '{"type":"module"}' > $AOUT/package.json; F=$(ls $AOUT/*.js | head -1); nice node --max-old-space-size=2600 tools/audit/dump.mjs $F "$@"
