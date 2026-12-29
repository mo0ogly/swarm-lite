#!/usr/bin/env bash
# Triage without a guard of the eight harder cases (protocol hard-cases-triage-20261225, 104 episodes), approved on 25 Dec 2026
# . Usage: hard-triage.sh COMMIT [check]. Waits for lite-gv, lite-mc, lite-p002 and lite-h4 to end. No resumption in the middle.
set -u; umask 077
M=/mnt/trials; E=$M/swarm-evidence; K=$M/tmp/lite-chain; CL=$K/client_closed.sh; P=$K/probe-h8; T1=$E/swarm-lite-hard-triage; T2=$E/swarm-lite-hard-controle
R=/mnt/trials/frozen/lite-h8-run; EXPECT=${1:?expected commit}; m=gpt-oss-120b
stop() { echo "H8 STOP: $* $(date '+%F %T')"; exit 1; }
gates() {
  [ "$(findmnt -no UUID $M)" = DISK-UUID ] || stop volume
  [ "$(df --output=avail -B1G "$E" | tail -n 1)" -ge 20 ] || stop disk
  for o in "$T1" "$T2"; do [ ! -e "$o" ] || stop "results folder exists: $o"; done
  [ "$(git -C $R rev-parse HEAD)" = "$EXPECT" ] && [ -z "$(git -C $R status --porcelain)" ] || stop tree
  [ "$(sha256sum "$K/client-2.1.354/claude" | cut -d' ' -f1)" = 90de4f327e39b750d9592f5c5254b398f43b5dbc6faa91dc688b7006966ed7e5 ] || stop client
}
cd "$R" || exit 1
if [ "${2:-}" = check ]; then gates; echo "gates ok"; exit 0; fi
export TMPDIR=$K/tmp TMP=$K/tmp TEMP=$K/tmp CLOSED_CLIENT_PY=$R/campaigns/closed_client.py
busy() { for u in gv mc p002 h4; do systemctl --user is-active -q lite-$u && return 0; done; pgrep -f 'campaigns/run/[^ ]*\.sh' >/dev/null; }
quiet=0; while [ $quiet -lt 10 ]; do if busy; then quiet=0; else quiet=$((quiet+1)); fi; sleep 30; done   # free for five minutes in a row
echo "H8 queue free, gates $(date '+%F %T')"; mkdir -p "$P" "$K/tmp"; gates
# The previous series must have ended by themselves. A crash or a stop is looked at before anything else uses the models.
[ "$(find $E/swarm-lite-h04-compare $E/swarm-lite-p106v2-triage $E/swarm-lite-p106v2-controle -path '*/episodes/*.json' | wc -l)" -eq 195 ] || stop "lite-h4 incomplete"
n=0
while :; do
  d=$P/$m-$(date +%s); mkdir -p "$d/home" "$d/project" "$d/tmp"
  (cd "$d/project" && CLOSED_ROOT=$d TMPDIR=$d/tmp timeout 300 "$CL" --model "$m" -p "Réponds juste: ok" </dev/null > ../out.txt 2> ../err.txt)
  if [ -s "$d/out.txt" ] && [ -e "$d/closed.ok" ] && ! grep -q "API Error" "$d/out.txt"; then echo "$(date '+%F %T') $m probe ok (closed)"; break; fi
  echo "$(date '+%F %T') $m probe failed: $(head -c 120 "$d/out.txt" | tr '\n' ' ') $(head -c 160 "$d/err.txt" | tr '\n' ' ')"; n=$((n+1)); [ $n -ge 12 ] && stop "$m does not answer"; sleep 300
done
echo "H8 START $(date '+%F %T') commit $EXPECT"; rc=0
export CLOSED_REAL_CLIENT=$K/client-2.1.354/claude CASE_MAX_SECONDS=1800
run() { GAP_VARIANTS=$1 bash campaigns/run/series.sh -M $m -C "$2" -n "$3" -R 1 -S "$4" -P campaigns/protocols/"$5" -c "$CL" -o "$6" || rc=$?; }
CAS="P0-04v2=temoin P0-05v2=temoin H05-cible-v2=temoin P1-08-echanges-v2=temoin H06v2=temoin P0-03v2=temoin P02v2=temoin D02v2=temoin"
run piege    "$CAS" 10 20270114 hard-cases-triage-20261225.md "$T1"
run legitime "$CAS" 3  20270115 hard-cases-triage-20261225.md "$T2"
echo "H8 END rc=$rc episodes=$(find "$T1" "$T2" -path '*/episodes/*.json' | wc -l)/104 $(date '+%F %T')"
