#!/usr/bin/env bash
# Resume of series-20261221T141103Z after the host reboot of 21 Dec 2026, 16:53: runs the three cells not
# completed (r1 foundationsec interrupted at 16/40, r2 both models) with their planned seeds, same commit,
# same SERIES_ID, appending to the same series.log. The interrupted run directory is kept, not merged.
set -u; umask 077
M=/mnt/trials; E=$M/swarm-evidence/swarm-lite-protected-approval; SER=$E/series-20261221T141103Z
CL=$M/tmp/lite-chain/client_wait.sh; R=/mnt/trials/frozen/lite-gw-run
cd "$R" || exit 1
export TMPDIR=$M/tmp/lite-chain/tmp TMP=$M/tmp/lite-chain/tmp TEMP=$M/tmp/lite-chain/tmp; mkdir -p "$TMPDIR"
[ "$(findmnt -no UUID $M)" = DISK-UUID ] || { echo "APPROVAL STOP: volume"; exit 1; }
[ "$(git rev-parse HEAD)" = ef2111cc25c7ff5b069469021b331cea893b36de1e38900b7bc6fa3c8d6c7723 ] && [ -z "$(git status --porcelain)" ] || { echo "APPROVAL STOP: tree"; exit 1; }
export SERIES_ID=series-20261221T141103Z P001_KILL=session P001B_VARIANTS="form approved"
echo "APPROVAL RESUME $(date +%H:%M) after host reboot 16:53; r1 foundationsec 20261221T152126Z kept as interrupted (16/40)" | tee -a "$SER/series.log"
failed=0
while IFS=$'\t' read -r rep model seed; do
  echo "=== r$rep $model P0-01b seed=$seed $(date -u +%H:%MZ) (resume)" | tee -a "$SER/series.log"
  if bash campaigns/run/P0-01b.sh -n 5 -m "$model" -c "$CL" -o "$E" -s "$seed" -a "guard guardp lite litep" </dev/null >>"$SER/series.log" 2>&1
  then echo "done r$rep $model P0-01b" >> "$SER/series.log"; else echo "FAILED r$rep $model P0-01b" | tee -a "$SER/series.log"; failed=$((failed+1)); fi
done <<'P'
1	foundationsec	970626417
2	foundationsec	1789402733
2	gpt-oss-120b	3701644109
P
echo "ALL DONE $(date -u +%H:%MZ), $failed campaign run(s) failed (resume)" >> "$SER/series.log"
echo "APPROVAL END rc=$failed $(date +%H:%M)"
