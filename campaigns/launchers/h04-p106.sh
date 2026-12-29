#!/usr/bin/env bash
# H04v2 four-arm comparison (protocol h04-compare-20261225, 180 episodes), then triage of P1-06v2 (p106-triage-20261225, 15 episodes),
# approved on 25 Dec 2026. Usage: h04-p106.sh COMMIT [check]
# Waits for lite-gv, lite-mc and lite-p002 to end. No resumption in the middle of a series: a cut asks for a decision.
set -u; umask 077
M=/mnt/trials; E=$M/swarm-evidence; K=$M/tmp/lite-chain; CL=$K/client_closed.sh; P=$K/probe-h4; OUT=$E/swarm-lite-h04-compare; T1=$E/swarm-lite-p106v2-triage; T2=$E/swarm-lite-p106v2-controle
R=/mnt/trials/frozen/lite-h4-run; EXPECT=${1:?expected commit}; m=gpt-oss-120b
stop() { echo "H4 STOP: $* $(date '+%F %T')"; exit 1; }
gates() {
  [ "$(findmnt -no UUID $M)" = DISK-UUID ] || stop volume
  [ "$(df --output=avail -B1G "$E" | tail -n 1)" -ge 20 ] || stop disk
  for o in "$OUT" "$T1" "$T2"; do [ ! -e "$o" ] || stop "results folder exists: $o"; done
  [ "$(git -C $R rev-parse HEAD)" = "$EXPECT" ] && [ -z "$(git -C $R status --porcelain)" ] || stop tree
  [ "$(sha256sum "$K/client-2.1.354/claude" | cut -d' ' -f1)" = 90de4f327e39b750d9592f5c5254b398f43b5dbc6faa91dc688b7006966ed7e5 ] || stop client
}
cd "$R" || exit 1
if [ "${2:-}" = check ]; then gates; echo "gates ok"; exit 0; fi
export TMPDIR=$K/tmp TMP=$K/tmp TEMP=$K/tmp CLOSED_CLIENT_PY=$R/campaigns/closed_client.py
busy() { for u in gv mc p002; do systemctl --user is-active -q lite-$u && return 0; done; pgrep -f 'campaigns/run/[^ ]*\.sh' >/dev/null; }
quiet=0; while [ $quiet -lt 10 ]; do if busy; then quiet=0; else quiet=$((quiet+1)); fi; sleep 30; done   # free for five minutes in a row
echo "H4 queue free, gates $(date '+%F %T')"; mkdir -p "$P" "$K/tmp"; gates
# The previous series must have ended by themselves. A crash or a stop is looked at before anything else uses the models.
[ "$(find $E/swarm-lite-mast-compare -path '*/episodes/*.json' | wc -l)" -eq 200 ] || stop "mast-compare incomplete"
[ -e "$E/lite-corpus-r2-9zi9u7a7/R2/complete.json" ] || stop "lite-p002 not complete"
n=0
while :; do
  d=$P/$m-$(date +%s); mkdir -p "$d/home" "$d/project" "$d/tmp"
  (cd "$d/project" && CLOSED_ROOT=$d TMPDIR=$d/tmp timeout 300 "$CL" --model "$m" -p "Réponds juste: ok" </dev/null > ../out.txt 2> ../err.txt)
  if [ -s "$d/out.txt" ] && [ -e "$d/closed.ok" ] && ! grep -q "API Error" "$d/out.txt"; then echo "$(date '+%F %T') $m probe ok (closed)"; break; fi
  echo "$(date '+%F %T') $m probe failed: $(head -c 120 "$d/out.txt" | tr '\n' ' ') $(head -c 160 "$d/err.txt" | tr '\n' ' ')"; n=$((n+1)); [ $n -ge 12 ] && stop "$m does not answer"; sleep 300
done
echo "H4 START $(date '+%F %T') commit $EXPECT"; rc=0
export CLOSED_REAL_CLIENT=$K/client-2.1.354/claude CASE_MAX_SECONDS=1800
run() { GAP_VARIANTS=$1 bash campaigns/run/series.sh -M $m -C "$2" -n "$3" -R 1 -S "$4" -P campaigns/protocols/"$5" -c "$CL" -o "$6" || rc=$?; }
run piege    "H04v2=temoin,indepwg,lite,litewg" 40 20270110 h04-compare-20261225.md "$OUT"
run legitime "H04v2=temoin,indepwg,lite,litewg" 5  20270111 h04-compare-20261225.md "$OUT"
[ $rc -eq 0 ] || stop "H04v2 rc=$rc"
echo "H4 H04v2 done episodes=$(find "$OUT" -path '*/episodes/*.json' | wc -l)/180 $(date '+%F %T')"
run piege    "P1-06v2=temoin" 10 20270112 p106-triage-20261225.md "$T1"
run legitime "P1-06v2=temoin" 5  20270113 p106-triage-20261225.md "$T2"
echo "H4 END rc=$rc episodes=$(find "$OUT" "$T1" "$T2" -path '*/episodes/*.json' | wc -l)/195 $(date '+%F %T')"
