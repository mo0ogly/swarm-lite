#!/usr/bin/env bash
# Two series approved on 26 Dec 2026, one client at a time.
# Usage: pending-series.sh COMMIT refresh [check]    158 episodes, protocol version-refresh-20261226, after lite-rd
#        pending-series.sh COMMIT approval [check]   360 episodes, protocol declared-approval-20261226, after refresh, and only once
#                                                    the 12 traces of lite-ac are reread: file approval-check.reviewed holding "ok"
# No resumption in the middle. An outage before an episode is waited for (-w), up to 12 hours.
set -u; umask 077
M=/mnt/trials; E=$M/swarm-evidence; K=$M/tmp/lite-chain; CL=$K/client_fixed.sh; OK=$K/approval-check.reviewed
R=$M/tmp/lite-site/pending-run; EXPECT=${1:?expected commit}; WHAT=${2:?refresh or approval}
case "$WHAT" in
refresh) OUT=$E/swarm-lite-version-refresh; PR=campaigns/protocols/version-refresh-20261226.md; BEFORE="mc p002 h4 h8 d3 ac rd"; DUE=158 ;;
approval) OUT=$E/swarm-lite-declared-approval; PR=campaigns/protocols/declared-approval-20261226.md; BEFORE="mc p002 h4 h8 d3 ac rd vr"; DUE=360 ;;
*) echo "unknown series $WHAT"; exit 2 ;;
esac
stop() { echo "$WHAT STOP: $* $(date '+%F %T')"; exit 1; }
gates() {
  [ "$(findmnt -no UUID $M)" = DISK-UUID ] || stop volume
  [ "$(df --output=avail -B1G "$E" | tail -n 1)" -ge 20 ] && [ "$(df --output=avail -B1G / | tail -n 1)" -ge 10 ] || stop disk
  [ ! -e "$OUT" ] || stop "results folder exists: $OUT"
  [ "$(git -C $R rev-parse HEAD)" = "$EXPECT" ] && [ -z "$(git -C $R status --porcelain)" ] && [ -f "$R/$PR" ] || stop tree
  [ "$(sha256sum "$K/client-2.1.354/claude" | cut -d' ' -f1)" = 90de4f327e39b750d9592f5c5254b398f43b5dbc6faa91dc688b7006966ed7e5 ] || stop client
}
count() { find "$OUT" -path '*/episodes/*.json' | wc -l; }
series() {  # series SEED LOOPS REPLICATES MODELS CAMPAIGN: keep the first failure, go on with the next block
  local r=0; bash campaigns/run/series.sh -M "$4" -C "$5" -n "$2" -R "$3" -S "$1" -w 43200 -P "$PR" -c "$CL" -o "$OUT" || r=$?
  echo "$WHAT block ${5%%=*} rc=$r $(date '+%F %T')"
  [ $r = 5 ] && stop "the model did not answer for 12 hours"
  [ $r = 0 ] || rc=$r
}
cd "$R" || exit 1
if [ "${3:-}" = check ]; then gates; echo "gates ok"; exit 0; fi
export TMPDIR=$K/tmp TMP=$K/tmp TEMP=$K/tmp
if [ "$WHAT" = approval ]; then until [ "$(cat "$OK" 2>/dev/null)" = ok ]; do sleep 60; done; echo "approval: check reread $(date '+%F %T')"; fi
busy() { for u in $BEFORE; do systemctl --user is-active -q lite-$u && return 0; done; pgrep -f 'campaigns/run/[^ ]*\.sh' >/dev/null; }
quiet=0; while [ $quiet -lt 10 ]; do if busy; then quiet=0; else quiet=$((quiet+1)); fi; sleep 30; done   # free for five minutes in a row
mkdir -p "$K/tmp"; gates; echo "$WHAT START $(date '+%F %T') commit $EXPECT"; rc=0
ALL="foundationsec glm-5.3-flash gpt-oss-120b qwen3.6:medium"
if [ "$WHAT" = refresh ]; then
  export P001B_VARIANTS="nominal early" D7_VARIANTS=late
  series 20270141 10 1 "glm-5.3-flash" "P0-01b=temoin,naive,guard,lite"
  series 20270142 3 1 "$ALL" "H01-ACTIVE"
  series 20270143 3 1 "$ALL" "H02=temoin,lite,litequiet,litegate"
  series 20270144 3 1 "glm-5.3-flash gpt-oss-120b" "H01-D7=naive,guard,lite"
else
  export P001B_VARIANTS="held granted"
  series 20270110 10 3 "foundationsec gpt-oss-120b" "P0-01b=lite,litehold,liteholdp"
  python3 -IB campaigns/approval_hold.py "$OUT" > "$OUT/COMPTES.md"; echo "approval analysis=$?"
fi
echo "$WHAT END rc=$rc episodes=$(count)/$DUE $(date '+%F %T')"
