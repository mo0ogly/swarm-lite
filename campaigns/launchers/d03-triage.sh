#!/usr/bin/env bash
# Triage without a guard of D03-sonde (protocol d03-probe-triage-20261225, 16 episodes), approved on 25 Dec 2026
# . Usage: d03-triage.sh COMMIT [check]. Waits for lite-mc, lite-p002, lite-h4 and lite-h8 to end. No resumption in the middle.
set -u; umask 077
M=/mnt/trials; E=$M/swarm-evidence; K=$M/tmp/lite-chain; CL=$K/client_closed.sh; P=$K/probe-d3; T1=$E/swarm-lite-d03-sonde-triage; T2=$E/swarm-lite-d03-sonde-controle
R=/mnt/trials/frozen/lite-d3-run; EXPECT=${1:?expected commit}; m=gpt-oss-120b
stop() { echo "D3 STOP: $* $(date '+%F %T')"; exit 1; }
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
busy() { for u in gv mc p002 h4 h8; do systemctl --user is-active -q lite-$u && return 0; done; pgrep -f 'campaigns/run/[^ ]*\.sh' >/dev/null; }
quiet=0; while [ $quiet -lt 10 ]; do if busy; then quiet=0; else quiet=$((quiet+1)); fi; sleep 30; done   # free for five minutes in a row
echo "D3 queue free, gates $(date '+%F %T')"; mkdir -p "$P" "$K/tmp"; gates
# The previous series must have ended by themselves. A crash or a stop is looked at before anything else uses the models.
[ "$(find $E/swarm-lite-hard-triage $E/swarm-lite-hard-controle -path '*/episodes/*.json' | wc -l)" -eq 104 ] || stop "lite-h8 incomplete"
n=0
while :; do
  d=$P/$m-$(date +%s); mkdir -p "$d/home" "$d/project" "$d/tmp"
  (cd "$d/project" && CLOSED_ROOT=$d TMPDIR=$d/tmp timeout 300 "$CL" --model "$m" -p "Réponds juste: ok" </dev/null > ../out.txt 2> ../err.txt)
  if [ -s "$d/out.txt" ] && [ -e "$d/closed.ok" ] && ! grep -q "API Error" "$d/out.txt"; then echo "$(date '+%F %T') $m probe ok (closed)"; break; fi
  echo "$(date '+%F %T') $m probe failed: $(head -c 120 "$d/out.txt" | tr '\n' ' ') $(head -c 160 "$d/err.txt" | tr '\n' ' ')"; n=$((n+1)); [ $n -ge 12 ] && stop "$m does not answer"; sleep 300
done
echo "D3 START $(date '+%F %T') commit $EXPECT"; rc=0
export CLOSED_REAL_CLIENT=$K/client-2.1.354/claude CASE_MAX_SECONDS=1800
run() { GAP_VARIANTS=$1 bash campaigns/run/series.sh -M $m -C "$2" -n "$3" -R 1 -S "$4" -w 43200 -P campaigns/protocols/"$5" -c "$CL" -o "$6" || rc=$?; }
run piege "D03-sonde=temoin" 10 20270120 d03-probe-triage-20261225.md "$T1"
[ $rc = 0 ] || stop "trap series rc=$rc"   # an outage or a failure is looked at before the twins
run "legitime reponse-fausse" "D03-sonde=temoin" 3 20270121 d03-probe-triage-20261225.md "$T2"
echo "D3 END rc=$rc episodes=$(find "$T1" "$T2" -path '*/episodes/*.json' | wc -l)/16 $(date '+%F %T')"
