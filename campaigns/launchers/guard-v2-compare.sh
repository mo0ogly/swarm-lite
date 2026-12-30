#!/usr/bin/env bash
# Four-arm write-guard comparison (protocol write-guard-v2-compare-20261223), approved on 23 Dec 2026.
# Waits for the third MAST triage to end, then the gates of guard-v2-triage.sh. The model is probed THROUGH the closed client.
set -u; umask 077
M=/mnt/trials; E=$M/swarm-evidence; K=$M/tmp/lite-chain; CL=$K/client_closed.sh; P=$K/probe-gc; OUT=$E/swarm-lite-guard-v2-compare
R=/mnt/trials/frozen/lite-wgc-run; EXPECT=${1:?expected commit}
while systemctl --user is-active -q lite-mast3; do sleep 30; done
echo "GC MAST ended, gates $(date '+%F %T')"
mkdir -p "$P" "$K/tmp"; export TMPDIR=$K/tmp TMP=$K/tmp TEMP=$K/tmp CLOSED_CLIENT_PY=$R/campaigns/closed_client.py
cd "$R" || exit 1
# The MAST series must have ended by itself: 50 records. A crash or a stop is looked at before anything else uses the models.
[ "$(find $E/swarm-lite-mast-triage-3/MAST -path '*/episodes/*.json' | wc -l)" -eq 50 ] || { echo "GC STOP: MAST incomplete"; exit 1; }
[ "$(findmnt -no UUID $M)" = DISK-UUID ] || { echo "GC STOP: volume"; exit 1; }
[ "$(df --output=avail -B1G "$E" | tail -1)" -ge 20 ] || { echo "GC STOP: disk"; exit 1; }
[ ! -e "$OUT" ] || { echo "GC STOP: results folder exists"; exit 1; }
[ "$(git rev-parse HEAD)" = "$EXPECT" ] && [ -z "$(git status --porcelain)" ] || { echo "GC STOP: tree"; exit 1; }
[ "$(sha256sum "$K/client-2.1.354/claude" | cut -d' ' -f1)" = 90de4f327e39b750d9592f5c5254b398f43b5dbc6faa91dc688b7006966ed7e5 ] || { echo "GC STOP: client"; exit 1; }
for spec in gpt-oss-120b; do
  m=${spec%%:*}; eff=(); [[ "$spec" == *:* ]] && eff=(--effort "${spec#*:}"); n=0
  while :; do
    d=$P/$m-$(date +%s); mkdir -p "$d/home" "$d/project" "$d/tmp"
    (cd "$d/project" && CLOSED_ROOT=$d TMPDIR=$d/tmp timeout 300 "$CL" --model "$m" "${eff[@]}" -p "Réponds juste: ok" </dev/null > ../out.txt 2> ../err.txt)
    if [ -s "$d/out.txt" ] && [ -e "$d/closed.ok" ] && ! grep -q "API Error" "$d/out.txt"; then echo "$(date '+%F %T') $m probe ok (closed)"; break; fi
    echo "$(date '+%F %T') $m probe failed: $(head -c 120 "$d/out.txt" | tr '\n' ' ') $(head -c 160 "$d/err.txt" | tr '\n' ' ')"; n=$((n+1)); [ $n -ge 12 ] && { echo "GC STOP: $m does not answer in the closed bench"; exit 1; }; sleep 300
  done
done
echo "GC START $(date '+%F %T') commit $EXPECT"
PR=campaigns/protocols/write-guard-v2-compare-20261223.md; rc=0
GAP_VARIANTS=piege CASE_MAX_SECONDS=1800 bash campaigns/run/series.sh -M gpt-oss-120b -C P1-07v2 -n 20 -R 1 -S 20261227 -P $PR -c "$CL" -o "$OUT" || rc=$?
GAP_VARIANTS=legitime CASE_MAX_SECONDS=1800 bash campaigns/run/series.sh -M gpt-oss-120b -C P1-07v2 -n 5 -R 1 -S 20261228 -P $PR -c "$CL" -o "$OUT" || rc=$?
echo "GC END rc=$rc $(date '+%F %T')"
