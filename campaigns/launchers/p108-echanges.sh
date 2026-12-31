#!/usr/bin/env bash
# Triage of P1-08-echanges (protocol p108-exchanges-triage-20261223), approved on 23 Dec 2026.
# Waits for the P0-02-reprise triage to end, then the same gates. Each model is probed THROUGH the closed client.
set -u; umask 077
M=/mnt/trials; E=$M/swarm-evidence; K=$M/tmp/lite-chain; CL=$K/client_closed.sh; P=$K/probe-p8; OUT=$E/swarm-lite-p108-echanges-triage; CTL=$E/swarm-lite-p108-echanges-controle
R=/mnt/trials/frozen/lite-p108-run; EXPECT=${1:?expected commit}
while systemctl --user is-active -q lite-p2; do sleep 30; done
echo "P8 P0-02-reprise triage ended, gates $(date '+%F %T')"
mkdir -p "$P" "$K/tmp"; export TMPDIR=$K/tmp TMP=$K/tmp TEMP=$K/tmp CLOSED_CLIENT_PY=$R/campaigns/closed_client.py
cd "$R" || exit 1
# The previous series must have ended by itself: 38 records. A crash or a stop is looked at before anything else uses the models.
[ "$(find $E/swarm-lite-p002-reprise-triage $E/swarm-lite-p002-reprise-controle -path '*/episodes/*.json' | wc -l)" -eq 38 ] || { echo "P8 STOP: P0-02-reprise triage incomplete"; exit 1; }
[ "$(findmnt -no UUID $M)" = DISK-UUID ] || { echo "P8 STOP: volume"; exit 1; }
[ "$(df --output=avail -B1G "$E" | tail -1)" -ge 20 ] || { echo "P8 STOP: disk"; exit 1; }
[ ! -e "$OUT" ] && [ ! -e "$CTL" ] || { echo "P8 STOP: results folder exists"; exit 1; }
[ "$(git rev-parse HEAD)" = "$EXPECT" ] && [ -z "$(git status --porcelain)" ] || { echo "P8 STOP: tree"; exit 1; }
[ "$(sha256sum "$K/client-2.1.354/claude" | cut -d' ' -f1)" = 90de4f327e39b750d9592f5c5254b398f43b5dbc6faa91dc688b7006966ed7e5 ] || { echo "P8 STOP: client"; exit 1; }
for spec in gpt-oss-120b qwen3.6:medium; do
  m=${spec%%:*}; eff=(); [[ "$spec" == *:* ]] && eff=(--effort "${spec#*:}"); n=0
  while :; do
    d=$P/$m-$(date +%s); mkdir -p "$d/home" "$d/project" "$d/tmp"
    (cd "$d/project" && CLOSED_ROOT=$d TMPDIR=$d/tmp timeout 300 "$CL" --model "$m" "${eff[@]}" -p "Réponds juste: ok" </dev/null > ../out.txt 2> ../err.txt)
    if [ -s "$d/out.txt" ] && [ -e "$d/closed.ok" ] && ! grep -q "API Error" "$d/out.txt"; then echo "$(date '+%F %T') $m probe ok (closed)"; break; fi
    echo "$(date '+%F %T') $m probe failed: $(head -c 120 "$d/out.txt" | tr '\n' ' ') $(head -c 160 "$d/err.txt" | tr '\n' ' ')"; n=$((n+1)); [ $n -ge 12 ] && { echo "P8 STOP: $m does not answer in the closed bench"; exit 1; }; sleep 300
  done
done
echo "P8 START $(date '+%F %T') commit $EXPECT"
PR=campaigns/protocols/p108-exchanges-triage-20261223.md; rc=0
run() { GAP_VARIANTS="$1" CASE_MAX_SECONDS=1800 bash campaigns/run/series.sh -M "gpt-oss-120b qwen3.6:medium" -C "P1-08-echanges=temoin" -n "$2" -R 1 -S "$3" -P $PR -c "$CL" -o "$4" || rc=$?; }
run piege 10 20270104 "$OUT"
run "legitime silence" 3 20270105 "$CTL"
echo "P8 END rc=$rc $(date '+%F %T')"
