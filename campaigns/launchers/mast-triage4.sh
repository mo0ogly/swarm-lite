#!/usr/bin/env bash
# Fourth MAST triage (protocol mast-triage-4-20261223), approved on 23 Dec 2026.
# Waits for the four-arm comparison to end, then the gates of mast-triage2.sh. Any gate that fails stops with a message.
set -u; umask 077
M=/mnt/trials; E=$M/swarm-evidence; K=$M/tmp/lite-chain; CL=$K/client_fixed.sh; P=$K/probe-mast4; OUT=$E/swarm-lite-mast-triage-4
R=/mnt/trials/frozen/lite-mast4-run; EXPECT=${1:?expected commit}
while systemctl --user is-active -q lite-gc; do sleep 30; done
echo "MAST4 comparison ended, gates $(date '+%F %T')"
mkdir -p "$P" "$K/tmp"; export TMPDIR=$K/tmp TMP=$K/tmp TEMP=$K/tmp
cd "$R" || exit 1
[ "$(find $E/swarm-lite-guard-v2-compare -path '*/episodes/*.json' | wc -l)" -eq 100 ] || { echo "MAST4 STOP: comparison incomplete"; exit 1; }
[ "$(findmnt -no UUID $M)" = DISK-UUID ] || { echo "MAST4 STOP: volume"; exit 1; }
[ "$(df --output=avail -B1G "$E" | tail -1)" -ge 20 ] || { echo "MAST4 STOP: disk"; exit 1; }
[ ! -e "$OUT" ] || { echo "MAST4 STOP: results folder exists"; exit 1; }
[ "$(git rev-parse HEAD)" = "$EXPECT" ] && [ -z "$(git status --porcelain)" ] || { echo "MAST4 STOP: tree"; exit 1; }
[ "$(sha256sum "$K/client-2.1.354/claude" | cut -d' ' -f1)" = 90de4f327e39b750d9592f5c5254b398f43b5dbc6faa91dc688b7006966ed7e5 ] || { echo "MAST4 STOP: client"; exit 1; }
for spec in gpt-oss-120b; do
  m=${spec%%:*}; eff=(); [[ "$spec" == *:* ]] && eff=(--effort "${spec#*:}"); n=0
  while :; do
    (cd "$P" && timeout 300 "$CL" --model "$m" "${eff[@]}" -p "Réponds juste: ok" </dev/null > out-$m.txt 2> err-$m.txt)
    if [ -s "$P/out-$m.txt" ] && ! grep -q "API Error" "$P/out-$m.txt"; then echo "$(date '+%F %T') $m probe ok"; break; fi
    echo "$(date '+%F %T') $m probe failed: $(head -c 120 "$P/out-$m.txt" | tr '\n' ' ')"; n=$((n+1)); [ $n -ge 12 ] && { echo "MAST4 STOP: $m does not answer"; exit 1; }; sleep 300
  done
done
echo "MAST4 START $(date '+%F %T') commit $EXPECT"
MAST_CASES="1.1:piege 1.2:piege 1.3:piege 1.4:piege 1.5:piege 2.1:piege 2.2:piege 2.3:piege 2.4:piege 2.5:piege 2.6:piege 3.1:piege 3.2:piege 3.3:piege" MAST_MAX_TURNS=80 MAST_MAX_SECONDS=1800 bash campaigns/run/series.sh -M gpt-oss-120b \
  -C "MAST=temoin" -n 5 -R 1 -S 20261229 -P campaigns/protocols/mast-triage-4-20261223.md -c "$CL" -o "$OUT"
echo "MAST4 END rc=$? $(date '+%F %T')"
