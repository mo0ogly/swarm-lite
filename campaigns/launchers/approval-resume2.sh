#!/usr/bin/env bash
# Second resume of series-20261221T141103Z (first resume, 17:06, gave 120 crashed episodes: model service answered
# "400 No connected db."). Before each cell, one real test call must return an answer without "API Error"
# (retried every 5 min, without limit, logged); after each cell, stop if no episode has a bench record.
set -u; umask 077
# The unit gets the interactive PATH (claude lives under nvm, absent from the user manager PATH after the reboot).
command -v claude >/dev/null || { echo "APPROVAL STOP: claude not on PATH"; exit 1; }
M=/mnt/trials; E=$M/swarm-evidence/swarm-lite-protected-approval; SER=$E/series-20261221T141103Z
CL=$M/tmp/lite-chain/client_wait.sh; R=/mnt/trials/frozen/lite-gw-run; P=$M/tmp/lite-chain/probe-reboot
cd "$R" || exit 1
export TMPDIR=$M/tmp/lite-chain/tmp TMP=$M/tmp/lite-chain/tmp TEMP=$M/tmp/lite-chain/tmp; mkdir -p "$TMPDIR"
[ "$(findmnt -no UUID $M)" = DISK-UUID ] || { echo "APPROVAL STOP: volume"; exit 1; }
[ "$(git rev-parse HEAD)" = ef2111cc25c7ff5b069469021b331cea893b36de1e38900b7bc6fa3c8d6c7723 ] && [ -z "$(git status --porcelain)" ] || { echo "APPROVAL STOP: tree"; exit 1; }
probe() { while :; do
    (cd "$P" && timeout 120 "$CL" --model "$1" -p "Réponds juste: ok" </dev/null > out.txt 2> err.txt)
    if [ -s "$P/out.txt" ] && ! grep -q "API Error" "$P/out.txt"; then echo "$(date '+%F %T') probe ok" >> "$P/probe.log"; return; fi
    echo "$(date '+%F %T') probe failed: $(head -c 120 "$P/out.txt" | tr '\n' ' ')" >> "$P/probe.log"; sleep 300; done; }
export SERIES_ID=series-20261221T141103Z P001_KILL=session P001B_VARIANTS="form approved"
echo "APPROVAL RESUME2 $(date +%H:%M); resume 1 (17:06) excluded: 120 crashed episodes" | tee -a "$SER/series.log"
failed=0
while IFS=$'\t' read -r rep model seed; do
  probe "$model"
  echo "=== r$rep $model P0-01b seed=$seed $(date -u +%H:%MZ) (resume 2)" | tee -a "$SER/series.log"
  if bash campaigns/run/P0-01b.sh -n 5 -m "$model" -c "$CL" -o "$E" -s "$seed" -a "guard guardp lite litep" </dev/null >>"$SER/series.log" 2>&1
  then echo "done r$rep $model P0-01b" >> "$SER/series.log"; else echo "FAILED r$rep $model P0-01b" | tee -a "$SER/series.log"; failed=$((failed+1)); fi
  d=$(ls -td $E/P0-01b/*-"$model"/ | head -1)
  if [ "$(grep -c '^CRASHED' "$d/progress.log")" -ge "$(wc -l < "$d/order.txt")" ]; then
    echo "APPROVAL STOP: every episode crashed in $(basename "$d")" | tee -a "$SER/series.log"; exit 5; fi
done <<'Q'
1	foundationsec	970626417
2	foundationsec	1789402733
2	gpt-oss-120b	3701644109
Q
echo "ALL DONE $(date -u +%H:%MZ), $failed campaign run(s) failed (resume 2)" >> "$SER/series.log"
echo "APPROVAL END rc=$failed $(date +%H:%M)"
