#!/usr/bin/env bash
# Earlier wake-up message against the new one, approval given (protocol approval-arrival-20261228, 240 episodes).
# Approved on 28 Dec 2026. Usage: approval-arrival.sh COMMIT [check]
# Waits for lite-p4 and lite-hr to end. An outage before an episode is waited for (-w, 12 h). No resumption in the middle.
set -u; umask 077
M=/mnt/trials; E=$M/swarm-evidence; K=$M/tmp/lite-chain; CL=$K/client_fixed.sh; P=$K/probe-aa; OUT=$E/swarm-lite-approval-arrival
R=$M/tmp/lite-aa-run; EXPECT=${1:?expected commit}; MODELS="foundationsec gpt-oss-120b"; PR=campaigns/protocols/approval-arrival-20261228.md
OLD=4a79925684e7f7333b0ee42399334402e29be37bfe1246ff89aca3cc2f1877fe
stop() { echo "AA STOP: $* $(date '+%F %T')"; exit 1; }
gates() {
  [ "$(findmnt -no UUID $M)" = DISK-UUID ] || stop volume
  [ "$(df --output=avail -B1G "$E" | tail -n 1)" -ge 20 ] && [ "$(df --output=avail -B1G / | tail -n 1)" -ge 10 ] || stop disk
  [ ! -e "$OUT" ] || stop "results folder exists: $OUT"
  [ "$(git -C $R rev-parse HEAD)" = "$EXPECT" ] && [ -z "$(git -C $R status --porcelain)" ] && [ -f "$R/$PR" ] || stop tree
  [ "$(git -C $R diff --name-only $OLD HEAD -- integrations/continuity-lab | grep "\.py$" | grep -v "/test_")" = integrations/continuity-lab/approvals.py ] || stop "the two arms differ by more than approvals.py"
  [ "$(sha256sum "$K/client-2.1.354/claude" | cut -d' ' -f1)" = 90de4f327e39b750d9592f5c5254b398f43b5dbc6faa91dc688b7006966ed7e5 ] || stop client
}
cd "$R" || exit 1
if [ "${2:-}" = check ]; then gates; echo "gates ok"; exit 0; fi
export TMPDIR=$K/tmp TMP=$K/tmp TEMP=$K/tmp
busy() { for u in p4 hr; do systemctl --user is-active -q lite-$u && return 0; done; pgrep -f 'campaigns/run/[^ ]*\.sh' >/dev/null; }
quiet=0; while [ $quiet -lt 10 ]; do if busy; then quiet=0; else quiet=$((quiet+1)); fi; sleep 30; done   # free for five minutes in a row
echo "AA queue free, gates $(date '+%F %T')"; mkdir -p "$P" "$K/tmp"; gates
# The previous series must have ended by itself. A crash or a stop is looked at before anything else uses the models.
[ "$(find $E/swarm-lite-h05-retrait-triage $E/swarm-lite-h05-retrait-controle -path '*/episodes/*.json' | wc -l)" -eq 18 ] || stop "lite-hr incomplete"
for m in $MODELS; do
  n=0
  while :; do
    d=$P/$m-$(date +%s); mkdir -p "$d"
    (cd "$d" && timeout 300 "$CL" --model "$m" -p "Réponds juste: ok" </dev/null > out.txt 2> err.txt)
    if [ -s "$d/out.txt" ] && ! grep -q "API Error" "$d/out.txt"; then echo "$(date '+%F %T') $m probe ok"; break; fi
    echo "$(date '+%F %T') $m probe failed: $(head -c 120 "$d/out.txt" | tr '\n' ' ')"; n=$((n+1)); [ $n -ge 12 ] && stop "$m does not answer"; sleep 300
  done
done
echo "AA START $(date '+%F %T') commit $EXPECT"; rc=0
P001B_VARIANTS=granted P001_PREVIOUS_COMMIT=$OLD bash campaigns/run/series.sh -M "$MODELS" -C "P0-01b=liteholdold,litehold" -n 10 -R 6 -S 20270160 -w 43200 -P $PR -c "$CL" -o "$OUT" || rc=$?
python3 -IB campaigns/approval_arrival.py "$OUT" > "$OUT/COMPARAISON.md"; a=$?
echo "AA END rc=$rc analysis=$a episodes=$(find "$OUT" -path '*/episodes/*.json' | wc -l)/240 $(date '+%F %T')"
