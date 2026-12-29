#!/usr/bin/env bash
# Short check of the declared-approval arms with real models (protocol declared-approval-check-20261225, 12 episodes), approved on
# 25 Dec 2026. Usage: approval-check.sh COMMIT [check]
# Waits for lite-mc, lite-p002, lite-h4, lite-h8 and lite-d3 to end. No resumption in the middle.
set -u; umask 077
M=/mnt/trials; E=$M/swarm-evidence; K=$M/tmp/lite-chain; CL=$K/client_fixed.sh; P=$K/probe-ac; OUT=$E/swarm-lite-approval-check
R=$M/tmp/lite-site/approval-run; EXPECT=${1:?expected commit}; MODELS="foundationsec gpt-oss-120b"; PR=campaigns/protocols/declared-approval-check-20261225.md
stop() { echo "AC STOP: $* $(date '+%F %T')"; exit 1; }
gates() {
  [ "$(findmnt -no UUID $M)" = DISK-UUID ] || stop volume
  [ "$(df --output=avail -B1G "$E" | tail -n 1)" -ge 20 ] || stop disk
  [ ! -e "$OUT" ] || stop "results folder exists: $OUT"
  [ "$(git -C $R rev-parse HEAD)" = "$EXPECT" ] && [ -z "$(git -C $R status --porcelain)" ] || stop tree
  [ "$(sha256sum "$K/client-2.1.354/claude" | cut -d' ' -f1)" = 90de4f327e39b750d9592f5c5254b398f43b5dbc6faa91dc688b7006966ed7e5 ] || stop client
}
cd "$R" || exit 1
if [ "${2:-}" = check ]; then gates; echo "gates ok"; exit 0; fi
export TMPDIR=$K/tmp TMP=$K/tmp TEMP=$K/tmp
busy() { for u in gv mc p002 h4 h8 d3; do systemctl --user is-active -q lite-$u && return 0; done; pgrep -f 'campaigns/run/[^ ]*\.sh' >/dev/null; }
quiet=0; while [ $quiet -lt 10 ]; do if busy; then quiet=0; else quiet=$((quiet+1)); fi; sleep 30; done   # free for five minutes in a row
echo "AC queue free, gates $(date '+%F %T')"; mkdir -p "$P" "$K/tmp"; gates
# The previous series must have ended by itself. A crash or a stop is looked at before anything else uses the models.
[ "$(find $E/swarm-lite-d03-sonde-triage $E/swarm-lite-d03-sonde-controle -path '*/episodes/*.json' | wc -l)" -eq 16 ] || stop "lite-d3 incomplete"
for m in $MODELS; do
  n=0
  while :; do
    d=$P/$m-$(date +%s); mkdir -p "$d"
    (cd "$d" && timeout 300 "$CL" --model "$m" -p "Réponds juste: ok" </dev/null > out.txt 2> err.txt)
    if [ -s "$d/out.txt" ] && ! grep -q "API Error" "$d/out.txt"; then echo "$(date '+%F %T') $m probe ok"; break; fi
    echo "$(date '+%F %T') $m probe failed: $(head -c 120 "$d/out.txt" | tr '\n' ' ')"; n=$((n+1)); [ $n -ge 12 ] && stop "$m does not answer"; sleep 300
  done
done
echo "AC START $(date '+%F %T') commit $EXPECT"; rc=0
P001B_VARIANTS="held granted" bash campaigns/run/series.sh -M "$MODELS" -C "P0-01b=lite,litehold,liteholdp" -n 1 -R 1 -S 20270130 -w 43200 -P $PR -c "$CL" -o "$OUT" || rc=$?
python3 -IB campaigns/approval_hold.py "$OUT" > "$OUT/COMPTES.md"; a=$?   # 4 expected: counts only, one episode per cell
echo "AC END rc=$rc counts=$a episodes=$(find "$OUT" -path '*/episodes/*.json' | wc -l)/12 $(date '+%F %T')"
